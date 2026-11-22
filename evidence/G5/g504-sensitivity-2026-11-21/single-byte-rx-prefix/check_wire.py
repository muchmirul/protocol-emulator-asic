#!/usr/bin/env python3
"""Compare the five tb pad/owner buses of the retained B17 old-boundary/0_0 run.

Usage: python3 -B check_wire.py ARCHIVE/old-boundary/0_0/trace.vcd CASE.vcd
Or call verify(reference_vcd, case_vcd). Requires Python 3 stdlib and the
unmodified archive: ../../../i2c-bus-transcript/decode.py relative to the
reference VCD directory. decode.py itself uses only the stdlib.

Inputs: ordinary Icarus text VCD, 1 ps, continuous dumping, one record/line.
Compare every recorded four-state *change* of each full tb.*[7:0] vector,
including initialization and masked owner changes. This ignores identifier
codes, unrelated signals, redundant assignments and cross-signal record order
at one timestamp; no unrecorded simulator deltas are inferred. A longer case
may add host traffic but must leave the pad/owner vectors unchanged.
"""
import hashlib
import json
import re
import runpy
import sys
from itertools import zip_longest
from pathlib import Path

NAMES = ('raw_pins', 'pin_oe', 'pin_value', 'peer_oe', 'peer_val')
REFERENCE_SHA256 = '1a2ea483c59a975b1efcae07ebef33c74ea34ea196cbb0d1da191ce5427547fc'
DECODER_SHA256 = '7121420c875ef7478bed36f4375060d5e34b63a10fb436ce4cb0f90d1bfac505'


def _header(lines):
    stack = []
    ids = {}
    timescale = None
    for line in lines:
        cmd = line.split()
        if not cmd:
            continue
        while cmd[-1] != '$end':
            try:
                cmd.extend(next(lines).split())
            except StopIteration:
                raise ValueError('unfinished VCD header directive') from None
        if cmd[0] == '$scope':
            stack.append(cmd[2])
        elif cmd[0] == '$upscope':
            stack.pop()
        elif cmd[0] == '$timescale':
            timescale = ''.join(cmd[1:-1])
        elif cmd[0] == '$var' and stack == ['tb'] and cmd[4] in NAMES:
            name = cmd[4]
            if name in ids or cmd[2] != '8' or cmd[5:-1] != ['[7:0]']:
                raise ValueError(f'ambiguous or unexpected declaration: {line.strip()}')
            ids[name] = cmd[3]
        elif cmd[0] == '$enddefinitions':
            if timescale != '1ps' or set(ids) != set(NAMES) or stack:
                raise ValueError(f'expected a 1ps VCD with tb pad/owner vectors; got {timescale}, {ids}')
            return ids
    raise ValueError('no $enddefinitions')


def _wave(path):
    events = {name: [] for name in NAMES}
    time = 0
    with path.open(encoding='ascii') as f:
        ids = _header(f)
        selected = {}
        for name, code in ids.items():
            selected.setdefault(code, []).append(name)
        for line in f:
            line = line.strip()
            if not line:
                continue
            if line.startswith('#'):
                t = int(line[1:])
                if t < time:
                    raise ValueError(f'{path}: nonmonotonic timestamp {t}')
                time = t
            elif line[0] in 'bB':
                bits, code = line[1:].split()
                if code not in selected:
                    continue
                bits = bits.lower()
                if not re.fullmatch('[01xz]{1,8}', bits):
                    raise ValueError(f'{path}:{time} ps: invalid 8-bit value {bits!r}')
                # VCD vectors omit leading zero, X or Z bits.
                value = bits.rjust(8, bits[0] if bits[0] in 'xz' else '0')
                for name in selected[code]:
                    hist = events[name]
                    if not hist or hist[-1][1] != value:
                        hist.append((time, value))
            elif line.startswith('$comment'):
                while line.split()[-1:] != ['$end']:
                    line = next(f).strip()
            elif line in ('$dumpvars', '$dumpall', '$end'):
                pass
            elif line[0] in '01xXzZ' and line[1:] not in selected:
                pass
            elif line[0] in 'rRsS' and line.split()[-1] not in selected:
                pass
            else:
                raise ValueError(f'{path}:{time} ps: unsupported VCD record {line!r}')
    return events, time


def verify(reference_vcd, case_vcd):
    reference, case = Path(reference_vcd).resolve(), Path(case_vcd)
    if hashlib.sha256(reference.read_bytes()).hexdigest() != REFERENCE_SHA256:
        raise ValueError('reference is not the archived old-boundary/0_0/trace.vcd')
    ref_events, ref_end = _wave(reference)
    case_events, case_end = _wave(case)
    for name in NAMES:
        for want, got in zip_longest(ref_events[name], case_events[name]):
            if want != got:
                raise ValueError(f'tb.{name}: expected (ps, bits) {want}, got {got}')
    if case_end < ref_end:
        raise ValueError(f'truncated case: {case_end} ps < {ref_end} ps')

    # The archived decoder expects its six unique leaf names, including uo;
    # only run it on the reference. The exact five-vector equality above
    # transfers its *wire* interpretation, not host or RUN status, to the case.
    decoder = reference.parents[3] / 'i2c-bus-transcript/decode.py'
    if hashlib.sha256(decoder.read_bytes()).hexdigest() != DECODER_SHA256:
        raise ValueError('unexpected archived decoder digest')
    transcript = runpy.run_path(str(decoder))['decode'](reference)
    w, r = transcript['segments']
    if ([e[-1] for e in transcript['events']] != ['START', 'Sr', 'STOP']
            or transcript['simultaneous_changes'] or w['bytes_hex'] != ['a4', '3c']
            or w['ninth'] != [0, 0] or r['bytes_hex'] != ['a5', 'c3']
            or r['ninth'] != [0, 1] or r['sda_low_sources'][17] != '-'):
        raise ValueError('archived decode did not give expected C3/NACK/STOP')
    return {
        'reference_sha256': REFERENCE_SHA256,
        'reference_end_ps': ref_end, 'case_end_ps': case_end,
        'unchanged_tail_beyond_reference_ps': case_end - ref_end,
        'matched_vector_events_including_initial': {
            'tb.' + name: len(ref_events[name]) for name in NAMES},
        'wire_decode_from_matched_reference': {
            'events_ps': [[t, kind] for t, _, kind in transcript['events']],
            'write_address_and_data_hex': w['bytes_hex'], 'write_ninth': w['ninth'],
            'read_address_hex': r['bytes_hex'][0], 'read_hex': r['bytes_hex'][1:],
            'read_ninth': r['ninth'], 'final_nack_ps': r['rise_times_ps'][17],
            'final_nack_sda_low_owner': 'neither',
        },
    }


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B check_wire.py REFERENCE.vcd CASE.vcd')
    print(json.dumps(verify(*sys.argv[1:]), indent=2))
