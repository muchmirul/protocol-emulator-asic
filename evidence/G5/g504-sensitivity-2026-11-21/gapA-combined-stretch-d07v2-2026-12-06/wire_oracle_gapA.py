#!/usr/bin/env python3
"""G5.04 Gap A (REQ-011/016) combined + clock-stretch wire oracle (named: wire_oracle_gapA).

Independent of the DUT self-report: decodes the raw 1 ps VCD pin trace with the
canonical i2c-bus-transcript decoder and checks, from raw pin values and driver
states only:

  1. event order: exactly START, Sr, STOP (S/Sr/P are SDA transitions while SCL
     stays high);
  2. segment content: seg0 = [a4] (write leg) with a target-only ninth-slot
     ACK; seg1 = [a5, c3] (read leg) with a target-only ninth-slot ACK on the
     read address and a both-released ninth-slot NACK on the last read byte;
     SDA low-drive ownership per rising edge (D = controller, T = target,
     B = both, - = released);
  3. the per-wait stretch: the peer SCL pull starts on the write-address ninth
     SCL fall; the controller SCL release (pin_oe[0] 1->0) precedes the peer
     SCL release; SCL stays 0 across the whole hold (the peer hold is
     effective and the DUT actually waited); the measured hold H satisfies
     0 < H < 22000 ticks (in-bound per-wait limit); the peer stretch duration
     equals the configured 2000 ticks; SCL is observed high after the peer
     release, before the DUT pulls SCL low again (the WAIT resolved);
  4. terminal host records (WAITEND / packed STATUS / READ_RX / frame CRCs):
     done=1 fault=0 reason=01 tx=1 rx=1, and the returned RX byte equals the
     wire read byte c3;
  5. pad drive policy (no push-pull-high, peer pull-low only) and resolved-bus
     consistency at every sampled instant, idle bus outside the transaction,
     and coincident-change direction (SCL fall only) on every timestamp.

PASS is attributed to this oracle, not to the simulator exit code. Peer
$display lines are a secondary cross-check only (never the wire evidence).
"""
import argparse
import json
import re
import runpy
import sys
from pathlib import Path

TICK_PS = 50_000            # 20 MHz fixture clock
PER_WAIT_BOUND = 22_000     # LIMITEVT offset in the image (ticks)
STRETCH_TICKS = 2_000       # configured peer one-shot stretch (ticks)

# Segment specs: (8-bit wire byte, ninth-slot low owner). D = controller,
# T = target, B = both, - = released. Seg0 trailing rises: stretch-resolution
# rise (SDA low: target ACK hold) then Sr-setup rise (SDA released). Seg1
# trailing rise: STOP-setup rise (controller drives SDA low).
SEG0 = dict(bytes=['a4'], ninth=[0],
            sources='-D-DD-DD' + 'T' + 'T' + '-', trailing=[0, 1])
SEG1 = dict(bytes=['a5', 'c3'], ninth=[0, 1],
            sources='-D-DD-D-' + 'T' + '--TTTT-T' + '-' + 'D', trailing=[0])
RX_WIRE = 'c3'


def equal(where, got, want):
    if got != want:
        raise ValueError(f'{where}: expected {want!r}, got {got!r}')


def check_wire(d, levels):
    (begin, end), = d['run_windows_ps']  # decoder requires one complete RUN
    events = d['events']
    equal('events', [(w, e) for t, w, e in events],
          [('run', 'START'), ('run', 'Sr'), ('run', 'STOP')])
    equal('segment count', len(d['segments']), 2)
    for i, (seg, spec) in enumerate(zip(d['segments'], (SEG0, SEG1))):
        equal(f'segment {i} bytes', seg['bytes_hex'], spec['bytes'])
        equal(f'segment {i} ninth slots', seg['ninth'], spec['ninth'])
        equal(f'segment {i} SDA owners', seg['sda_low_sources'], spec['sources'])
        equal(f'segment {i} trailing rises', seg['trailing_rise_samples'], spec['trailing'])
    for t, where, old_scl, _, scl, _ in d['simultaneous_changes']:
        equal(f'coincident change at {t} ps', (where, old_scl, scl), ('run', 1, 0))

    # Raw level scan: drive policy, resolved bus, idle, event drivers, and the
    # stretch measurement.
    prev = None
    event_at = {t: e for t, _, e in events}
    stretch = {}
    prev_peer_scl = 0
    prev_dut_scl = 0
    dut_released = False
    for t, bus, uo, oe, val, peer_oe, peer_val in levels:
        if bus is None and prev is None and t < begin:  # initial reset X
            continue
        if None in (bus, uo, oe, val, peer_oe, peer_val):
            raise ValueError(f'unknown pin/driver at {t} ps')
        equal(f'drive policy at {t} ps', (oe & ~3, oe & val, peer_oe & ~3, peer_oe & peer_val), (0, 0, 0, 0))
        equal(f'resolved pins at {t} ps', bus, 255 & ~(oe | peer_oe))
        if t < events[0][0] or t >= events[-1][0]:
            equal(f'idle at {t} ps', bus, 255)
        if t in event_at:
            old, new = (0, 2) if event_at[t] != 'STOP' else (2, 0)
            equal(f'{event_at[t]} drivers at {t} ps', (prev, (bus & 1, oe & 2, peer_oe & 2)),
                  ((1, old, 0), (1, new, 0)))
        elif prev and prev[0] and bus & 1:
            equal(f'high-phase ownership at {t} ps', (oe & 2, peer_oe & 2), prev[1:])
        prev_scl_before = prev[0] if prev else None
        prev = (bus & 1, oe & 2, peer_oe & 2)

        peer_scl = bool(peer_oe & 1)
        dut_scl = bool(oe & 1 & ~val)
        scl = bus & 1
        if peer_scl and not prev_peer_scl and t >= begin:
            equal(f'stretch arm at {t} ps must be an SCL fall',
                  (prev_scl_before is not None and prev_scl_before), True)
            stretch['arm'] = t
        if prev_peer_scl and not peer_scl and 'arm' in stretch and 'end' not in stretch:
            stretch['end'] = t
        if dut_scl and not prev_dut_scl:
            stretch.setdefault('dut_pull_start', t)
        if prev_dut_scl and not dut_scl and 'end' not in stretch and 'arm' in stretch:
            stretch['dut_release'] = t
            dut_released = True
        if 'end' in stretch and not dut_released:
            raise ValueError(f'peer SCL released at {t} ps before controller release')
        prev_peer_scl, prev_dut_scl = peer_scl, dut_scl
    for k in ('arm', 'end', 'dut_release'):
        if k not in stretch:
            raise ValueError(f'stretch: no {k} observed')
    a, e, r = stretch['arm'], stretch['end'], stretch['dut_release']
    equal('stretch arm on SCL fall with SCL low', a < r, True)
    hold_ticks = round((e - r) / TICK_PS)
    if not (0 < hold_ticks < PER_WAIT_BOUND):
        raise ValueError(f'stretch hold {hold_ticks} ticks not in-bound (0 < H < {PER_WAIT_BOUND})')
    stretch_ticks = round((e - a) / TICK_PS)
    equal('peer stretch duration', stretch_ticks, STRETCH_TICKS)
    # SCL stayed low across the whole hold and went high after the peer release.
    hold_lo = True
    saw_high_after = False
    for t, bus, uo, oe, val, peer_oe, peer_val in levels:
        if bus is None:
            continue
        if r <= t < e and (bus & 1):
            hold_lo = False
        if t >= e and (bus & 1):
            saw_high_after = True
    if not hold_lo:
        raise ValueError('SCL was high during the peer hold (stretch not effective)')
    if not saw_high_after:
        raise ValueError('SCL never high after peer release (WAIT did not resolve)')
    ticks, remainder = divmod(end - begin, TICK_PS)
    equal('partial core clock in RUN', remainder, 0)
    return ticks, hold_ticks


def check_host(path, ticks, readback):
    rx = len(readback) // 2
    reason = 1 if rx else 2
    status = (6 | 1 << 4 | reason << 12 | 256 << 28 | 256 << 44
              | 1 << 60 | 1 << 65 | 1 << 70 | rx << 75 | ticks << 80)
    packed = status.to_bytes(16, 'little').hex()
    ops = [0x10] + [0x11] * 16 + [0x12, 0x20, 0x21, 0x01, 0x22]
    expect = []
    for i, op in enumerate(ops):
        if op == 1:
            expect.append(f'WAITEND run running=0 done=1 fault=0 ticks={ticks} tx=1 rx={rx} reason={reason:02x}')
        result = packed if op == 1 else readback if op == 0x22 else ''
        expect.append(f'FRAME {i} op={op:02x} tag={op | 128:02x} status=00 len={len(result) // 2:02x} result={result} crcok=1')
        if op == 1:
            expect.append(f'STATUS state=6 reason={reason:02x} ticks={ticks} tx=1 rx={rx}')
    expect.append(f'READ_RX offset=0 count={rx} data={readback}')
    expect.append(f'DIAG_COMPLETE frames={len(ops)}')
    lines = path.read_text().splitlines()
    if any('fatal:' in line.lower() for line in lines):
        raise ValueError('fatal error in native log')
    actual = [re.sub(r'^WAITEND run wt=\d+ ', 'WAITEND run ', line) for line in lines
              if line.startswith(('FRAME', 'WAITEND', 'STATUS', 'READ_RX', 'DIAG_COMPLETE'))]
    equal('host record count', len(actual), len(expect))
    for i, (a2, e2) in enumerate(zip(actual, expect)):
        equal(f'host record {i}', a2, e2)


PEER_LOG_EXPECT = [
    'START', 'addr=52 rw=0 ACK', 'STRETCH byte=0 ticks=2000', 'STRETCHEND',
    'Sr', 'addr=52 rw=1 ACK', 'R data=c3 controller NACK (SDA=1)', 'STOP',
]


def check_peer_log(path):
    """Secondary cross-check of the peer's own $display narrative (not wire evidence)."""
    lines = [l for l in path.read_text().splitlines() if ' tb.target ' in l]
    tags = []
    for l in lines:
        for tag in PEER_LOG_EXPECT:
            if tag in l and (not tags or tags[-1] != tag):
                tags.append(tag)
                break
    equal('peer log narrative', tags, PEER_LOG_EXPECT)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('runroot', type=Path)
    ap.add_argument('--vcd', type=Path, default=None)
    ap.add_argument('--native', type=Path, default=None)
    args = ap.parse_args()
    root = args.runroot
    vcd = args.vcd or root / 'trace.vcd'
    native = args.native or root / 'native.log'
    decoder = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'i2c-bus-transcript/decode.py'))
    d = decoder['decode'](vcd)
    levels = list(decoder['levels'](vcd))
    ticks, hold = check_wire(d, levels)
    check_host(native, ticks, RX_WIRE)
    check_peer_log(native)
    out = dict(vcd_sha256=d['sha256'], run_ticks=ticks,
               stretch_hold_ticks=hold, per_wait_bound=PER_WAIT_BOUND,
               rx_wire=RX_WIRE,
               events=[(t, w, e) for t, w, e in d['events']],
               segments=[dict(bytes_hex=s['bytes_hex'], ninth=s['ninth'],
                              sda_low_sources=s['sda_low_sources'],
                              trailing_rise_samples=s['trailing_rise_samples']) for s in d['segments']])
    out['pass'] = Trueprint(json.dumps(out, indent=1))
    print('ORACLE PASS')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, AssertionError, TypeError, StopIteration) as e:
        print(json.dumps({'pass': False, 'error': str(e)}, indent=1))
        raise SystemExit(f'ORACLE FAIL: {e}')
