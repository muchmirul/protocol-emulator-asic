#!/usr/bin/env python3
"""Check five B17 addressed I2C fixture runs offline. No simulation or peer log oracle."""
import argparse
import re
import runpy
from pathlib import Path


# Each group is (8-bit sender, MSB-first wire byte, ninth-slot low owner).
# D = controller, T = target, - = both release. Each string is one segment.
CASES = {  # segments, consumed TX, READRX result (empty = no READRX request)
    'nominal':            (['Da4T D3cT', 'Da5T Tc3D T69-'], 2, 'c369'),
    'changed-read':       (['Da4T D3cT', 'Da5T T3cD T96-'], 2, '3c96'),
    'nack-write-address': (['Da4-'], 1, ''),
    'nack-payload':       (['Da4T D3c-'], 2, ''),
    'nack-read-address':  (['Da4T D3cT', 'Da5-'], 2, ''),
}
CLOCK_PS = 50_000  # fixture clock, not an I2C bitrate requirement


def equal(where, got, want):
    if got != want:
        raise ValueError(f'{where}: expected {want!r}, got {got!r}')


def check_wire(decoder, path, segments):
    d = decoder['decode'](path)
    (begin, end), = d['run_windows_ps']  # decoder requires one complete RUN
    events = d['events']
    equal('events', [(w, e) for t, w, e in events],
          [('run', 'START')] + [('run', 'Sr')] * (len(segments)-1) + [('run', 'STOP')])
    equal('segment count', len(d['segments']), len(segments))
    for i, (seg, spec) in enumerate(zip(d['segments'], segments)):
        groups = spec.split()
        owners = ''.join(''.join(g[0] if b == '0' else '-' for b in f'{int(g[1:3],16):08b}')
                         + g[3] for g in groups)
        tail = 0 if i == len(segments)-1 else 1  # STOP or Sr setup SCL rise
        equal(f'segment {i} bytes', seg['bytes_hex'], [g[1:3] for g in groups])
        equal(f'segment {i} ninth slots', seg['ninth'], [int(g[3] == '-') for g in groups])
        equal(f'segment {i} tail', seg['trailing_rise_samples'], [tail])
        equal(f'segment {i} SDA owners', seg['sda_low_sources'], owners + ('-' if tail else 'D'))
    for t, where, old_scl, _, scl, _ in d['simultaneous_changes']:
        equal(f'coincident change at {t} ps', (where, old_scl, scl), ('run', 1, 0))

    # Check real idle outside the transaction, including before RUN (not parsed by
    # decode). Only the DUT can make S/Sr/P; owner handoffs cannot hide on SCL high.
    event_at = {t: e for t, _, e in events}
    prev = None
    for t, bus, uo, oe, val, peer, pval in decoder['levels'](path):
        if bus is None and prev is None and t < begin:  # initial reset X
            continue
        if None in (bus, uo, oe, val, peer, pval):
            raise ValueError(f'unknown pin/driver at {t} ps')
        equal(f'drive policy at {t} ps', (oe & ~3, oe & val, peer & ~2, peer & pval), (0, 0, 0, 0))
        equal(f'resolved pins at {t} ps', bus, 255 & ~(oe | peer))
        if t < events[0][0] or t >= events[-1][0]:
            equal(f'idle at {t} ps', bus, 255)
        if t in event_at:
            old, new = (0, 2) if event_at[t] != 'STOP' else (2, 0)
            equal(f'{event_at[t]} drivers at {t} ps', (prev, (bus & 1, oe & 2, peer)),
                  ((1, old, 0), (1, new, 0)))
        elif prev and prev[0] and bus & 1:
            equal(f'high-phase ownership at {t} ps', (oe & 2, peer), prev[1:])
        prev = (bus & 1, oe & 2, peer)
    ticks, remainder = divmod(end-begin, CLOCK_PS)
    equal('partial core clock in RUN', remainder, 0)
    return ticks


def check_host(path, tx, readback, ticks):
    # This bench logs replies, not request payloads. Parse the public packed
    # STATUS result independently; neither the debug taps nor peer text proves it.
    rx = len(readback)//2
    reason = 1 if rx else 2
    status = (6 | 1 << 4 | reason << 12 | 256 << 28 | 256 << 44  # DONE, valid; declared/accepted
              | 2 << 60 | tx << 65 | 2 << 70 | rx << 75 | ticks << 80)
    packed = status.to_bytes(16, 'little').hex()
    ops = [0x10] + [0x11]*16 + [0x12, 0x20, 0x21, 0x01] + ([0x22] if rx else [])
    expect = []
    for i, op in enumerate(ops):
        if op == 1:
            expect.append(f'WAITEND run running=0 done=1 fault=0 ticks={ticks} tx={tx} rx={rx} reason={reason:02x}')
        result = packed if op == 1 else readback if op == 0x22 else ''
        expect.append(f'FRAME {i} op={op:02x} tag={op|128:02x} status=00 len={len(result)//2:02x} result={result} crcok=1')
        if op == 1:
            expect.append(f'STATUS state=6 reason={reason:02x} ticks={ticks} tx={tx} rx={rx}')
    expect.extend([f'READ_RX offset=0 count={rx} data={readback}', f'DIAG_COMPLETE frames={len(ops)}'])
    lines = path.read_text().splitlines()
    if any('fatal:' in line.lower() for line in lines):
        raise ValueError('fatal error in run.log')
    actual = [re.sub(r'^WAITEND run wt=\d+ ', 'WAITEND run ', line) for line in lines
              if line.startswith(('FRAME', 'WAITEND', 'STATUS', 'READ_RX', 'DIAG_COMPLETE'))]
    equal('host record count', len(actual), len(expect))
    for i, (a, e) in enumerate(zip(actual, expect)):
        equal(f'host record {i}', a, e)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runroot', type=Path, metavar='RUNROOT')
    root = parser.parse_args().runroot
    decoder = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'i2c-bus-transcript/decode.py'))
    for name, (segments, tx, readback) in CASES.items():
        try:
            ticks = check_wire(decoder, root/name/'trace.vcd', segments)
            check_host(root/name/'run.log', tx, readback, ticks)
        except (OSError, ValueError, AssertionError, TypeError) as e:
            raise SystemExit(f'{name}: FAIL: {e}') from e
        print(f'{name}: PASS; wire={" / ".join(segments)}; ticks={ticks}; tx={tx}; READRX={readback or "none"}')


if __name__ == '__main__':
    main()
