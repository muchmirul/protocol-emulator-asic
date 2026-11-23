#!/usr/bin/env python3
"""Cross-check the edge-based verdict using only sampled pins, then compare epochs."""
import bisect
import csv
import hashlib
import json
import sys
from itertools import groupby
from pathlib import Path

csv_path, vcd_result = map(Path, sys.argv[1:])
sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
assert sha == '85812fb4d5b0eee55c851fbb9054c65db90936468e199bc1acca176c1d9e4626'
with csv_path.open() as f:
    rows = list(csv.DictReader(f))
times = [int(r['time_ns']) for r in rows]
assert all(b-a == 50 for a,b in zip(times,times[1:]))
mosi_edges = [times[i] for i in range(1,len(rows)) if rows[i]['mosi'] != rows[i-1]['mosi']]
reference = json.loads(vcd_result.read_text())
selected = [list(indices) for cs, indices in groupby(range(len(rows)), lambda i: rows[i]['cs_n']) if cs == '0']
windows = []
setup = []
hold = []
for ix, ref in zip(selected, reference['windows'], strict=True):
    lo = ix[0]
    hi = ix[-1] + 1
    assert rows[lo-1]['cs_n'] == rows[hi]['cs_n'] == '1'
    assert rows[lo-1]['sck'] == rows[lo]['sck'] and rows[hi-1]['sck'] == rows[hi]['sck']
    assert all(rows[i]['oe_hex'] == '0b' for i in ix)
    edges = [i for i in ix if rows[i]['sck'] != rows[i-1]['sck']]
    rises = [i for i in edges if rows[i]['sck'] == '1']
    for i in rises:
        t = times[i]
        n = bisect.bisect_left(mosi_edges, t)
        assert 0 < n < len(mosi_edges) and mosi_edges[n] != t
        setup.append(t-mosi_edges[n-1]); hold.append(mosi_edges[n]-t)
    data = {n: format(int(''.join(rows[i][n] for i in rises),2),'02x') for n in ('mosi','miso')}
    w = dict(cs_fall_ps=(times[lo]-25)*1000, cs_rise_ps=(times[hi]-25)*1000,
             sck_at_assertion=int(rows[lo]['sck']), sck_at_release=int(rows[hi]['sck']),
             first_edge=rows[edges[0]]['sck'], last_edge=rows[edges[-1]]['sck'],
             lead_ps=(times[edges[0]]-times[lo])*1000, lag_ps=(times[hi]-times[edges[-1]])*1000,
             rises=len(rises), falls=len(edges)-len(rises), **data,
             interior_half_ps=sorted({1000*(times[j]-times[i]) for i,j in zip(edges,edges[1:])}),
             rising_period_ps=sorted({1000*(times[j]-times[i]) for i,j in zip(rises,rises[1:])}))
    assert w == ref
    windows.append(w)
gaps = [(b['cs_fall_ps']-a['cs_rise_ps']) for a,b in zip(windows, windows[1:])]
assert gaps == reference['cs_high_gaps_ps']
print(json.dumps(dict(csv_sha256=sha, csv_rows=len(rows), matching_windows=len(windows),
                      observation_offset_ns=25, sample_edges=len(setup), min_mosi_setup_ns=min(setup),
                      min_mosi_hold_ns=min(hold), cs_high_gap_ns=sorted({g//1000 for g in gaps}),
                      selected_oe_hex='0b'), indent=2))
