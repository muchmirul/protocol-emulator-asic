#!/usr/bin/env python3
"""Check selected frozen-evidence gaps, without running or modifying RTL."""
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
UART = ROOT / 'evidence/G4/g401-uart-2026-11-16'
G5 = ROOT / 'evidence/G5'
SPI = HERE.parent / 'spi-timing-2026-11-21/results/observations.json'
I2C = G5 / 'g503-cdc-2026-11-21/timeout-bounds-2026-11-21/i2c-retained-audit.json'
OE = G5 / 'g503-cdc-2026-11-21/release-edges.log'


def uart():
    trace = (HERE / 'fixtures/g1-base-tx.vcd.txt').read_bytes()
    rel = 'out/g1-base-tx/trace.vcd'
    receipts = {name: digest for digest, name in
                (line.split(maxsplit=1) for line in (UART / 'vcd-regeneration-2026-11-18.sha256').read_text().splitlines())}
    assert sha256(trace).hexdigest() == receipts[rel]
    text = trace.decode()
    assert '$timescale\n\t1ps\n$end' in text and '$var wire 8 ! raw_pins [7:0] $end' in text
    original_case = UART / 'out/g1-base-tx'
    log = (original_case / 'native.log').read_text()
    spec = json.loads((original_case / 'scenario.json').read_text())
    arms = [item['payload'] for item in spec['items'] if item['type'] == 'frame' and item['op'] == 0x20]
    (arm,) = arms
    data = arm[2:]
    assert len(data) == arm[0] == 16
    changes = []
    time_ps = 0
    for line in text.splitlines():
        if line.startswith('#'):
            time_ps = int(line[1:])
        elif re.fullmatch(r'b[01]+ !', line):
            bit = int(line.split()[0][-1])
            if not changes or bit != changes[-1][1]:
                changes.append((time_ps, bit))
    period = 174 * 50_000  # UART fixture ticks/bit and 20 MHz ideal sim clock.
    starts = [int(t) for t in re.findall(r'^RUNSTART tick=(\d+)', log, re.M)]
    assert len(starts) == 1
    stop_after = starts[0] * 50_000
    times = [t for t, _ in changes]
    wire_bits = []
    for t, bit in changes:
        if bit or t < stop_after:
            continue
        sample_times = [t + period * (2*i+1)//2 for i in range(10)]
        bits = [changes[bisect_right(times, u)-1][1] for u in sample_times]
        assert bits[0] == 0 and bits[-1] == 1  # start and stop
        wire_bits.append(''.join(str(b) for b in bits[1:-1]))
        stop_after = t + 10 * period
        if len(wire_bits) == len(data):
            break
    as_msb = [int(b, 2) for b in wire_bits]
    as_lsb = [int(b[::-1], 2) for b in wire_bits]
    assert as_msb == data and as_lsb != data
    return {'source': 'G4.01 B16 g1-base-tx; one retained digital TX case', 'trace_sha256': receipts[rel],
            'tx_bytes': bytes(data).hex(), 'wire_data_bits_in_time_order': wire_bits,
            'decoded_msb': bytes(as_msb).hex(), 'decoded_lsb': bytes(as_lsb).hex(),
            'lsb_mismatch_indices': [i for i, (a,b) in enumerate(zip(data,as_lsb)) if a != b]}


def main():
    spi = json.loads(SPI.read_text())['clean']
    assert len(spi['mosi']) == spi['raw']['rx'][0]['len'] == 16
    cs = spi['cs']
    assert len(cs) == 32 and [state for _, state, _ in cs] == [0, 1]*16
    i2c = json.loads(I2C.read_text())
    assert any(line.startswith('WAITEND ') and line.endswith('reason=02') for line in i2c['nack_events'])
    assert not any(line.startswith('PEERSTOP ') for line in i2c['nack_events'])
    edges = re.findall(r'^CASE (\d) .*after input=(\w+) after first edge=(\w+) after second edge=(\w+)', OE.read_text(), re.M)
    assert edges == [(str(i), '01', '01', '00') for i in range(3)]
    raw = {'scope': 'Selected retained ideal-digital fixture observations, not tests on silicon or new HDL runs.',
           'uart': uart(), 'spi_mode0_chip_select_windows': [pair for pair in zip(cs[::2], cs[1::2])],
           'i2c_retained_nack_events': i2c['nack_events'], 'b17_reset_deselect_stop_oe_events': edges}
    print(json.dumps(raw, indent=2))


if __name__ == '__main__':
    main()
