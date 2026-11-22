#!/usr/bin/env python3
"""Offline Standard-mode timing checks for the B17 no-stretch combined fixture."""
import argparse
from bisect import bisect_left, bisect_right
import json
from pathlib import Path
import re
import runpy


# docs/workloads.md §6.4. Boundaries are inclusive in integer ps. For strict
# after-fall ordering, 1 ps is the first positive interval in a 1 ps VCD.
BOUNDS = {
    'period': (10_000_000, 10**12 // 95_000),
    'tLOW': (4_900_000, None), 'tHIGH': (4_200_000, None),
    'tHD_STA': (4_200_000, None), 'tSU_STA': (4_900_000, None),
    'tSU_STO': (4_200_000, None), 'controller_SDA_after_fall': (1, None),
    'tSU_DAT': (300_000, None), 'tVD_DAT': (0, 3_000_000),
    'tVD_ACK': (0, 3_000_000),
}
COVERAGE = {
    'scope': 'Digital timestamps on resolved ideal open-drain pins of one no-stretch transfer. ppm is a run label, never a scale factor.',
    'period': '95..100 kHz, checked as integer ps. 17 + 26 rise-to-rise intervals between adjacent data/ninth clocks within legs. No interval crosses Sr or uses a setup-only rise.',
    'width': 'All complete fall-to-rise lows and rise-to-fall highs from START through STOP, including Sr setup/hold inside one continuous high. Idle at trace boundaries is not a pulse.',
    'special': 'START/Sr SDA fall to next SCL fall for hold; preceding SCL rise to Sr/STOP SDA edge for setup.',
    'ordering': 'Each controller SDA low-drive/release change for a data/ninth slot, including masked handoffs: strictly after its SCL fall AND strictly before its sample rise. S/Sr/P and the two setup-only slots are excluded.',
    'data': 'For each data/ninth slot with a resolved SDA transition, use the final transition to the sampled value (either driver, including handoff glitches). tVD_DAT/ACK: SCL fall to that transition. tSU_DAT: transition to SCL sample rise. No new wire edge is attributed to a constant SDA level.',
    'not_tested': 'No STOP-to-next-START tBUF interval, acquisition, stretching, stuck-bus/timeout, input observation latency, analog thresholds/edge rates, pad/load effects, or Fast-mode qualification.',
}


def require(test, message):
    if not test:
        raise ValueError(message)


def select(times, start_exclusive, end_inclusive):
    return times[bisect_right(times, start_exclusive):bisect_right(times, end_inclusive)]


def analyze(path, decoder, report):
    with path.open() as f:
        header = ''.join(line for line in header_lines(f))
    require(re.findall(r'\$timescale\s+(.*?)\s*\$end', header, re.S) in (['1ps'], ['1 ps']),
            'expected exactly one 1 ps VCD timescale')
    d = decoder['decode'](path)
    report['trace_sha256'] = d['sha256']
    ev = d['events']
    require([(w, e) for _, w, e in ev] == [('run', 'START'), ('run', 'Sr'), ('run', 'STOP')],
            f'expected one START/Sr/STOP in RUN, got {ev}')
    start, sr, stop = [t for t, _, _ in ev]
    legs = d['segments']
    require([(s['bytes_hex'], s['ninth'], s['trailing_rise_samples']) for s in legs] == [
        (['a4', '3c'], [0, 0], [1]), (['a5', *report['read_hex']], [0, 0, 1], [0])],
        'unexpected digital transcript: unexpected payload, ACK pattern or setup rise')
    report['events_ps'] = {e: t for t, _, e in ev}

    # Change lists after reducing deltas at each timestamp to a settled state.
    scl_edges, sda_edges, dut_edges = [], [], []
    prev = None
    for t, bus, _, oe, val, peer, pval in decoder['levels'](path):
        if t > stop:
            break
        if t < start and None in (bus, oe, val, peer, pval):
            prev = None
            continue
        require(None not in (bus, oe, val, peer, pval), f'unknown pin or driver at {t} ps')
        scl, sda, dut = bus & 1, (bus >> 1) & 1, (oe >> 1) & 1
        if t >= start:
            require(prev is not None, 'missing state preceding START')
            require((oe & val & 3) == 0 and (peer & 1) == 0 and (peer & pval & 2) == 0
                    and bus & 3 == (~(oe | peer) & 3), f'not the open-drain/no-stretch fixture at {t} ps')
            if scl != prev[0]:
                scl_edges.append((t, scl))
            if sda != prev[1]:
                sda_edges.append(t)
            if dut != prev[2]:
                dut_edges.append(t)
        prev = (scl, sda, dut)
    rises = [t for t, scl in scl_edges if scl]
    falls = [t for t, scl in scl_edges if not scl]
    require(rises == legs[0]['rise_times_ps'] + legs[1]['rise_times_ps']
            and [scl for _, scl in scl_edges] == [0, 1] * 47,
            'expected 18+27 data/ninth slots and two setup-only slots, each with a fall then rise')
    require(all(t in dut_edges for t in [start, sr, stop]), 'expected controller-generated S/Sr/P')

    checks = report['checks'] = {
        k: {'min_bound_ps': lo, 'max_bound_ps': hi, 'samples': [], 'failure_count': 0, 'first_failure': None}
        for k, (lo, hi) in BOUNDS.items()}
    failures = []

    def measure(name, a, b, slot, *, before_rise=None):
        c = checks[name]
        n = b-a
        c['samples'].append([a, b, slot])
        lo, hi = BOUNDS[name]
        bad = n < lo or (hi is not None and n > hi) or (before_rise is not None and b >= before_rise)
        if bad:
            failure = {'check': name, 'slot': slot, 'reference_ps': a, 'edge_ps': b, 'measured_ps': n}
            if before_rise is not None:
                failure['must_precede_rise_ps'] = before_rise
            c['failure_count'] += 1
            if c['first_failure'] is None:
                c['first_failure'] = failure
            failures.append(failure)

    for event, edge in [('START', start), ('Sr', sr)]:
        measure('tHD_STA', edge, falls[bisect_right(falls, edge)], event)
    measure('tSU_STA', rises[bisect_left(rises, sr)-1], sr, 'Sr')
    measure('tSU_STO', rises[-1], stop, 'STOP')
    for (a, scl), (b, _) in zip(scl_edges, scl_edges[1:]):
        measure('tHIGH' if scl else 'tLOW', a, b, 'SCL')

    for leg, s in enumerate(legs, 1):
        previous = s['begin_ps']
        for i, rise in enumerate(s['rise_times_ps'][:-1]):  # strip only the setup rise
            slot = f'leg{leg}.byte{i//9+1}.' + ('ninth' if i%9 == 8 else f'bit{7-i%9}')
            (fall,) = select(falls, previous, rise)
            if i:
                measure('period', previous, rise, slot)
            for t in select(dut_edges, previous, rise):
                measure('controller_SDA_after_fall', fall, t, slot, before_rise=rise)
            changes = select(sda_edges, previous, rise)
            if changes:
                measure('tVD_ACK' if i%9 == 8 else 'tVD_DAT', fall, changes[-1], slot)
                measure('tSU_DAT', changes[-1], rise, slot)
            previous = rise

    report['sample_columns'] = ['reference_ps', 'edge_ps', 'slot_ending_here']
    for c in checks.values():
        widths = [b-a for a, b, _ in c['samples']]
        c.update(count=len(widths), min_measured_ps=min(widths, default=None),
                 max_measured_ps=max(widths, default=None))
    report['failure_count'] = len(failures)
    report['first_failure'] = min(failures, key=lambda f: f['edge_ps'], default=None)
    report['pass'] = not failures


def header_lines(stream):
    for line in stream:
        if line.lstrip().startswith('$enddefinitions'):
            return
        yield line
    raise ValueError('missing VCD header terminator')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('trace', type=Path)
    parser.add_argument('--ppm', type=int, default=0, help='label only; times are raw 1 ps VCD timestamps')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--decoder', type=Path, default=Path(__file__).resolve().parents[1] / 'i2c-bus-transcript/decode.py')
    parser.add_argument('--read-hex',choices=['c369','3c96'],default='c369')
    args = parser.parse_args()
    report = {'read_hex':[args.read_hex[:2],args.read_hex[2:]],'profile': 'docs/workloads.md §6.4 Standard, no stretch', 'ppm_label': args.ppm, 'coverage': COVERAGE}
    try:
        analyze(args.trace, runpy.run_path(str(args.decoder)), report)
    except (ValueError, TypeError, AssertionError, IndexError, OSError) as exc:
        report.update({'pass': False, 'input_error': str(exc) or type(exc).__name__})
    args.out.write_text(json.dumps(report, indent=2) + '\n')
    if 'input_error' in report:
        print('FAIL: ' + report['input_error'])
    elif not report['pass']:
        first = report['first_failure']
        print(f"FAIL: {report['failure_count']} failed measurements; first: {first['check']} "
              f"at {first['edge_ps']} ps ({first['measured_ps']} ps)")
    else:
        print('PASS: digital Standard-mode timing checks')
    return int(not report['pass'])


if __name__ == '__main__':
    raise SystemExit(main())
