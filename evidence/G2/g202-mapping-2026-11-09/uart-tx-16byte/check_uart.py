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

def main():
    prog = json.loads((HERE / 'program.json').read_text())
    man = json.loads((HERE / 'manifest.json').read_text())
    B = prog['bit_ticks']
    nbits_frame = 10
    tx = [b & 0xFF for b in prog['tx_bytes']]
    pin = prog['tx_pin']

    # --- 1. FIRE schedule verification ---
    fires = []
    for line in (HERE / 'native.log').read_text().splitlines():
        m = re.match(r'FIRE now=(\d+) row=(\d+) op=([0-9a-f]+)$', line)
        if m:
            fires.append((int(m.group(1)), int(m.group(2)), int(m.group(3), 16)))
    sched = fire_schedule(prog)
    sched_ops = [(t, i, prog['rows'][i]['op']) for i, t in sched]
    err = []
    if len(fires) != len(sched):
        err.append(f'fire count {len(fires)} != expected {len(sched)}')
    for k in range(min(len(fires), len(sched))):
        ft, fr, fo = fires[k]
        et, ei, eo = sched_ops[k]
        if (ft, fr, fo) != (et, ei, eo):
            err.append(f'sched[{k}]: got (tick={ft},row={fr},op={fo:#x}) want (tick={et},row={ei},op={eo:#x})')
            break

    # --- 2. VCD center-sampling decode (frame-locking receiver) ---
    scale, traces = parse_vcd(HERE / 'trace.vcd')
    pin_tr = traces['top/raw_pins']
    def next_fall(after_ps):
        prev = None
        for t, v in pin_tr:
            if t < after_ps:
                prev = level_at([(t, v)], t)
                continue
            lv = level_at([(t, v)], t)
            if prev == 1 and lv == 0:
                return t
            prev = lv
        return None
    # clean trace: drop undefined (x) samples, resolve pull-ups (z -> 1)
    pin_clean = [(t, 1 if v[-1] in ('1', 'z') else 0) for t, v in pin_tr if 'x' not in v]
    def lvl(t_ps):
        v = None
        for tt, vv in pin_clean:
            if tt <= t_ps:
                v = vv
            else:
                break
        if v is None:
            raise ValueError('no defined pin level before t')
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
    run_tr = traces['top/running']
    t_run = run_tr[0][0]
    if lvl(t_run + TICK_PS) != 1:
        err.append('pin not idle-high before first start')
    starts = []
    t = t_run
    for j in range(len(tx)):
        e = next_fall(t)
        if e is None:
            err.append(f'byte {j}: no start edge found')
            break
        starts.append(e)
        t = e + nbits_frame * B * TICK_PS  # next start searched after this frame's stop
    decoded = []
    for j, t0 in enumerate(starts):
        bits = [lvl(t0 + (b + 0.5) * B * TICK_PS) for b in range(nbits_frame)]
        if bits[0] != 0:
            err.append(f'byte {j}: start bit sampled {bits[0]}')
        byte = 0
        for k in range(8):
            byte |= bits[1 + k] << k
        if bits[9] != 1:
            err.append(f'byte {j}: stop bit sampled {bits[9]}')
        if byte != tx[j]:
            err.append(f'byte {j}: decoded {byte:#04x} != tx {tx[j]:#04x}')
        decoded.append(byte)

    # inter-byte period: exact 10*B ticks between start edges
    for j in range(1, len(starts)):
        period = (starts[j] - starts[j - 1]) / TICK_PS
        if period != 10 * B:
            err.append(f'start-to-start {period} ticks != {10*B}')

    # --- 3. terminal cross-check ---
    m = re.search(r'TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) run_ticks=(\d+) consumed_tx=(\d+)',
                  (HERE / 'native.log').read_text())
    term = None
    if m:
        term = dict(done=int(m.group(1)), fault=int(m.group(2)), reason=int(m.group(3), 16),
                    run_ticks=int(m.group(4)), consumed_tx=int(m.group(5)))
    end_tick = sched_ops[-1][0]
    tchk = []
    if term is None:
        tchk.append('no TERMINAL line')
    else:
        if term['done'] != 1 or term['fault'] != 0 or term['reason'] != 1:
            tchk.append(f'terminal {term}')
        if term['run_ticks'] != end_tick:
            tchk.append(f"run_ticks {term['run_ticks']} != END tick {end_tick}")
        if term['consumed_tx'] != len(tx):
            tchk.append(f"consumed_tx {term['consumed_tx']} != {len(tx)}")
    err += tchk

    out = {
        'schema': 'g202-a32-uart-tx-check-v1',
        'case': prog['case'],
        'verdict': 'PASS' if not err else 'FAIL',
        'errors': err,
        'tx_bytes': [hex(x) for x in tx],
        'decoded_bytes': [hex(x) for x in decoded],
        'bit_ticks': B,
        'baud_achieved': round(1e12 / (B * TICK_PS), 1),
        'baud_error_pct': round(100 * (1e12 / (B * TICK_PS) - 115200) / 115200, 3),
        'start_edge_ticks': [round(e / TICK_PS) for e in starts],
        'start_to_start_ticks': [round((starts[j] - starts[j - 1]) / TICK_PS) for j in range(1, len(starts))],
        'fire_count': len(fires),
        'expected_fire_count': len(sched),
        'end_tick_expected': end_tick,
        'terminal': term,
        'image_sha256': man['image_sha256'],
        'program_sha256': man['program_sha256'],
    }
    (HERE / 'check-result.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: out[k] for k in ('verdict', 'errors', 'tx_bytes', 'decoded_bytes',
          'baud_achieved', 'baud_error_pct', 'start_edge_ticks', 'start_to_start_ticks', 'terminal')}, indent=1))
    return 0 if not err else 1

if __name__ == '__main__':
    sys.exit(main())
