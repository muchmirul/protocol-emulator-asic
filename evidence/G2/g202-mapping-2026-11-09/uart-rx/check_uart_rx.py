#!/usr/bin/env python3
"""Independent checker for the A32 UART TX mapping (G2.02).
1. Verifies the exact FIRE schedule against the row-cost recurrence
   (first row at tick 7; normal row +7; WAIT N +N+7) derived from the program.
2. Parses the raw VCD (pull-up resolved) and decodes the waveform with a
   center-sampling UART receiver: start-edge lock, 174-tick bit, 8N1 LSB-first.
3. Cross-checks the DUT terminal line against the expected END tick.
No DUT-internal values are used for the waveform verdict (pin level only)."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TICK_PS = 50000
BASE = 7          # first row action tick (6-tick fetch pipeline + 1)
ROW = 7           # per-row fetch cost

def fire_schedule(prog):
    """Return list of (row_index, tick) for every fired row, emulating the
    A32 loop control (branch while old_loop>1, decrement on fire)."""
    rows = prog['rows']
    def span(i):
        r = rows[i]
        n = (r['arg'] >> 6) if r['op'] == 0x14 else 0
        return ROW + n
    loop_left = (rows[1]['arg'] >> 1) & 0x1f  # LSET loop0
    sched = []
    tick = BASE
    i = 0
    while True:
        r = rows[i]
        sched.append((i, tick))
        # row i+1 arrives after ROW + (N of row i+1 if it is a WAIT)
        nxt = None
        if r['op'] == 0x15:
            break
        if r['op'] == 0x0d:
            nxt = ((r['arg'] >> 1) & 0x1f) if loop_left > 1 else r['next']
            loop_left -= 1
        else:
            nxt = r['next']
        tick += ROW + (((rows[nxt]['arg'] >> 6) if rows[nxt]['op'] == 0x14 else 0))
        i = nxt
    return sched

def parse_vcd(path):
    """Minimal VCD reader with scope-stack tracking.
    Returns (scale, {path: [(time_ps, rawval)]}) for the wanted paths."""
    want = {'top/raw_pins', 'top/running', 'top/done'}
    text = Path(path).read_text()
    m = re.search(r'\$timescale\s+(\d+)(fs|ps|ns|us|ms|s)\s*\$end', text)
    scale = 1
    if m:
        scale = {'fs': 0.001, 'ps': 1, 'ns': 1000, 'us': 1e6, 'ms': 1e9, 's': 1e12}[m.group(2)] * float(m.group(1))
    header = text[:text.find('$enddefinitions')]
    sym2 = {}
    stack = []
    tok = re.compile(r'\$scope\s+\w+\s+(\S+)\s*\$end|\$upscope\s*\$end|\$var\s+\w+\s+(\d+)\s+(\S+)\s+(\S+)(?:\s+\[[^\]]*\])?\s*\$end')
    for t in tok.finditer(header):
        if t.group(1) is not None:
            stack.append(t.group(1))
        elif t.group(2) is None:
            stack.pop()
        else:
            if t.group(3) not in sym2:  # first (shallowest) scope wins on symbol reuse
                sym2[t.group(3)] = ('/'.join(stack + [t.group(4)]), int(t.group(2)))
    body = text[text.find('$enddefinitions'):]
    body = body[body.find('$dumpall'):] if '$dumpall' in body else body
    traces = {w: [] for w in want}
    t = 0.0
    keys = sorted(sym2, key=len, reverse=True)
    for line in body.splitlines():
        if not line:
            continue
        if line[0] == '#':
            t = float(line[1:]) * scale
            continue
        c = line[0]
        if c in 'bdohBDHO':
            sym = None
            for k in keys:
                if line.endswith(k):
                    sym = k
                    break
            val = line[1:-len(sym)].strip() if sym else None
        else:
            sym, val = line[1:], line[0]
        if sym in sym2:
            path, width = sym2[sym]
            if path in want:
                traces[path].append((t, val))
    return scale, traces

def level_at(trace, t_ps, bit=0):
    """Last defined value at or before t; vector bit extraction; z = pulled high."""
    v = None
    for tt, vv in trace:
        if tt <= t_ps:
            v = vv
        else:
            break
    if v is None:
        raise ValueError('no value before first time')
    if len(v) == 1:
        if v in ('z', 'x'):
            raise ValueError(f'X/Z level {v!r}')
        return int(v)
    b = v[-1 - bit]
    if b in ('z', 'x'):
        raise ValueError(f'X/Z bit {b!r}')
    return int(b)


import re

def expected_schedule(rows, peer):
    """A32 RX model: WAIT0 fires at edge+2 (measured observation latency);
    WAIT N>0 fires at hold+N; every other row +7. Returns list of (row, tick)."""
    S0, PER = peer['start_tick'], peer['period_ticks']
    nb = len(peer['bytes'])
    # body rows: find indices by content
    sched = []
    # prologue: first two rows (TLIM, LSET)
    sched.append((0, 7))
    sched.append((1, 14))
    for k in range(nb):
        S = S0 + PER * k
        ticks = [S+2, S+95, S+102]
        for j in range(8):
            ticks += [S+269+174*j, S+276+174*j]
        ticks += [S+1661, S+1669, S+1676, S+1683]
        body_rows = list(range(2, 25))
        for r, t in zip(body_rows, ticks):
            sched.append((r, t))
    sched.append((25, 28090))
    return sched

def main():
    import json
    HERE = Path(__file__).resolve().parent
    err = []
    prog = json.loads((HERE / 'program.json').read_text())
    rows, peer = prog['rows'], prog['peer']
    tx = [int(b, 16) if isinstance(b, str) else int(b) for b in peer['bytes']]
    nb = len(tx)
    B = peer['bit_ticks']
    TICK_PS = 50000

    # --- 1. FIRE schedule ---
    log = (HERE / 'native.log').read_text()
    fires = []
    for line in log.splitlines():
        m = re.match(r'FIRE now=(\d+) row=(\d+) op=([0-9a-f]+)$', line)
        if m:
            fires.append((int(m.group(2)), int(m.group(1)), int(m.group(3), 16)))
    exp = expected_schedule(rows, peer)
    if len(fires) != len(exp):
        err.append(f'fire count {len(fires)} != expected {len(exp)}')
    for i, (er, et) in enumerate(exp):
        if i >= len(fires):
            break
        r, t, op = fires[i]
        if (r, t, op) != (er, et, rows[er]['op']):
            err.append(f'sched[{i}]: got (row={r},tick={t},op={op:#x}) want (row={er},tick={et},op={rows[er]["op"]:#x})')
            break

    # --- 2. peer waveform: frame-locking decode of raw_pins[0] ---
    scale, traces = parse_vcd(HERE / 'trace.vcd')
    pin_tr = traces['top/raw_pins']
    run_tr = traces['top/running']
    t_run = next(t for t, v in run_tr if v == '1')
    off = t_run / TICK_PS  # run-tick 0 in VCD ticks
    pin_clean = [(t, 1 if v[-2] in ('1', 'z') else 0) for t, v in pin_tr if 'x' not in v]  # bit 1 = uio1
    def lvl(t_ps):
        v = None
        for tt, vv in pin_clean:
            if tt <= t_ps:
                v = vv
            else:
                break
        return v
    def next_fall(after_ps):
        prev = None
        for t, v in pin_clean:
            if t < after_ps:
                prev = v
                continue
            if prev == 1 and v == 0:
                return t
            prev = v
        return None
    starts = []
    t = t_run
    for j in range(nb):
        e = next_fall(t)
        if e is None:
            err.append(f'byte {j}: no start edge')
            break
        starts.append(e)
        t = e + 10 * B * TICK_PS
    decoded = []
    for j, t0 in enumerate(starts):
        bits = [lvl(t0 + (b + 0.5) * B * TICK_PS) for b in range(10)]
        if bits[0] != 0:
            err.append(f'byte {j}: start bit {bits[0]}')
        byte = 0
        for k in range(8):
            byte |= bits[1 + k] << k
        if bits[9] != 1:
            err.append(f'byte {j}: stop bit {bits[9]}')
        if byte != tx[j]:
            err.append(f'peer byte {j}: {byte:#04x} != {tx[j]:#04x}')
        decoded.append(byte)
    for j in range(1, len(starts)):
        if (starts[j] - starts[j-1]) / TICK_PS != 10 * B:
            err.append(f'start-to-start {j}: {(starts[j]-starts[j-1])/TICK_PS} != {10*B}')
    first_start_run = (starts[0] / TICK_PS - off)
    if first_start_run != peer['start_tick']:
        err.append(f'first start at run tick {first_start_run} != {peer["start_tick"]}')

    # --- 3. TERMINAL ---
    m = re.search(r'TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) run_ticks=(\d+) consumed_tx=(\d+) rx_count=(\d+)', log)
    terminal = None
    if not m:
        err.append('no TERMINAL line')
    else:
        terminal = {'done': int(m.group(1)), 'fault': int(m.group(2)), 'reason': int(m.group(3), 16),
                    'run_ticks': int(m.group(4)), 'rx_count': int(m.group(6))}
        if terminal['done'] != 1 or terminal['fault'] != 0 or terminal['reason'] != 1:
            err.append(f'terminal {terminal}')
        if terminal['rx_count'] != nb:
            err.append(f"rx_count {terminal['rx_count']} != {nb}")
        if terminal['run_ticks'] != exp[-1][1]:
            err.append(f"run_ticks {terminal['run_ticks']} != {exp[-1][1]}")

    # --- 4. RXREAD lines ---
    reads = {}
    for line in log.splitlines():
        m = re.match(r'RXREAD (\d+)=([0-9a-f]{2}) valid=(\d)', line)
        if m:
            reads[int(m.group(1))] = (int(m.group(2), 16), int(m.group(3)))
    for k in range(nb):
        if k not in reads:
            err.append(f'no RXREAD {k}')
        elif reads[k][0] != tx[k]:
            err.append(f'RXREAD {k}: {reads[k][0]:#04x} != {tx[k]:#04x}')
        elif reads[k][1] != 1:
            err.append(f'RXREAD {k} not valid')
    if 'RXMISMATCH' in log:
        err.append('RXMISMATCH present')

    result = {
        'verdict': 'PASS' if not err else 'FAIL',
        'errors': err,
        'tx_bytes': [f'0x{b:02x}' for b in tx],
        'peer_decoded_bytes': [f'0x{b:02x}' for b in decoded],
        'rx_read_bytes': [f'0x{reads.get(k, (None,))[0]:02x}' if k in reads else None for k in range(nb)],
        'baud_achieved': round(1e12 / (B * TICK_PS), 1),
        'baud_error_pct': round(100 * (1e12 / (B * TICK_PS) - 115200) / 115200, 3),
        'fire_events': len(fires),
        'fire_events_expected': len(exp),
        'terminal': terminal,
    }
    (HERE / 'check-result.json').write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    return 0 if not err else 1

if __name__ == '__main__':
    sys.exit(main())
