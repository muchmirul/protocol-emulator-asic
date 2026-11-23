#!/usr/bin/env python3
"""Summarize saved G2 checker stimuli; do not run the fixture or the checker."""
import hashlib
import json
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[3]
inputs = json.loads((here / 'sources.json').read_text())
for path, digest in inputs['sha256'].items():
    assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest, path
base = root / 'evidence/G2/g201-connected-model-2026-10-30/search-report-support/i2c-candidate-checker'


def widths(events):
    result = {}
    for line in ('scl', 'sda'):
        points = [e for e in events if e['line'] == line]
        assert len(points) % 2 == 0
        intervals = {'rise': Counter(), 'fall': Counter()}
        for a, b in zip(points[::2], points[1::2]):
            direction = a['direction']
            assert direction == b['direction']
            assert (a['threshold'], b['threshold']) == ((30, 70) if direction == 'rise' else (70, 30))
            intervals[direction][b['time_ps'] - a['time_ps']] += 1
        result[line] = intervals
    return result


recorder = [json.loads(l) for l in (base / 'recorder-selftest.jsonl').read_text().splitlines()]
record = {'source_kind': 'SV recorder inputs driven by a testbench; these are simulation timestamps',
          'events': recorder, 'width_histogram_ps': widths(recorder)}
fixtures = {}
traces = []
for name in ('synthetic-valid-fast-write', 'synthetic-invalid-slow-period'):
    data = json.loads((base / 'fixtures' / (name + '.json')).read_text())
    saved = json.loads((base / (name + '-result.json')).read_text())
    traces.append(data['crossings'])
    fixtures[name] = dict(source_kind=data['provenance'], crossings=len(traces[-1]),
                          width_histogram_ps=widths(traces[-1]),
                          archived_checker_pass=saved['performed_checks_pass'],
                          archived_violations=saved['violations'])
a, b = traces
assert len(a) == len(b)
ident = ('line', 'direction', 'threshold')
assert all(all(x[k] == y[k] for k in ident) for x, y in zip(a, b))
print(json.dumps(dict(recorder=record, fixtures=fixtures,
                      time_shift_histogram_ps=Counter(y['time_ps'] - x['time_ps'] for x, y in zip(a, b))), indent=2))
