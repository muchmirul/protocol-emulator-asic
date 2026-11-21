#!/usr/bin/env python3
"""Read-only audit of retained stretch test images and digital Fast trace."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
G403 = ROOT / 'evidence/G4/g403-i2c-2026-11-17'
STRETCH = ('s6-i2c-stretch-ok', 's7-i2c-stretch-to', 's10-recovery')


def first_image(spec):
    image = bytearray()
    for item in spec['items']:
        if item['type'] == 'frame' and item['op'] == 0x12:
            return bytes(image)
        if item['type'] == 'frame' and item['op'] == 0x11:
            offset = int.from_bytes(bytes(item['payload'][:2]), 'little')
            if offset != len(image):
                raise ValueError('Unexpected image offset')
            image.extend(item['payload'][2:])
    raise ValueError('Missing COMMIT')


def fast_windows(vcd):
    # G4.03 regenerated fixture: ! is raw_pins and P0 is SCL.
    if '$var wire 8 ! raw_pins [7:0] $end' not in vcd or '$timescale\n\t1ps\n$end' not in vcd:
        raise ValueError('Unexpected VCD header')
    low_start = last_rise = None
    previous = None
    lows, periods = Counter(), Counter()
    for line in vcd.splitlines():
        if line.startswith('#'):
            instant = int(line[1:])
        elif line.startswith('b') and line.endswith(' !'):
            value = line[1:].split()[0][-1]
            if value == '0' and previous == '1':
                low_start = instant
            if value == '1' and previous == '0':
                if low_start is not None:
                    lows[instant - low_start] += 1
                if last_rise is not None:
                    periods[instant - last_rise] += 1
                last_rise = instant
            previous = value
    return lows, periods


def main():
    ref = (G403 / 'tools/goldens/i2cstretch/img.bin').read_bytes()
    fixture = Path(__file__).resolve().parent / 'fixtures/s2-i2c400-w16.vcd.txt'
    checksum = hashlib.sha256(fixture.read_bytes()).hexdigest()
    receipt = dict(line.split(maxsplit=1)[::-1] for line in
                   (G403 / 'vcd-regeneration-2026-11-18.sha256').read_text().splitlines())
    assert checksum == receipt['out/s2-i2c400-w16/trace.vcd']
    images = {}
    for case in STRETCH:
        data = first_image(json.loads((G403 / 'out' / case / 'scenario.json').read_text()))
        assert data == ref
        images[case] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    lows, periods = fast_windows(fixture.read_text())
    assert lows[25 * 50_000] > 0
    nacks = G403 / 'out/s3-i2c-nack/native.log'
    nack_events = [line for line in nacks.read_text().splitlines()
                   if line.startswith(('PEERSTART ', 'PEERSTOP ', 'WAITEND '))]
    assert sum(line.startswith('PEERSTOP ') for line in nack_events) == 0
    assert any(line.startswith('WAITEND ') and line.endswith('reason=02') for line in nack_events)
    print(json.dumps({'stretch_images': images, 'fast_fixture_sha256': checksum,
                      'raw_fast_scl_low_width_ps_counts': dict(sorted(lows.items())),
                      'raw_fast_scl_rise_interval_ps_counts': dict(sorted(periods.items())),
                      'nack_events': nack_events}, indent=2))


if __name__ == '__main__':
    main()
