#!/usr/bin/env python3
"""Read-only scorer for the archived B17 VCD. --strict exits 2 for workload violations."""
import argparse
import bisect
import hashlib
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('vcd', type=Path)
parser.add_argument('--strict', action='store_true')
args = parser.parse_args()
raw = args.vcd.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
assert sha == '09dc4d4334eb83290c1c807092df0ca14f316df82555dfbeef21437b14d46434'
header, data = raw.decode().split('$enddefinitions $end')
assert re.search(r'\$timescale\s+1ps\s+\$end', header)
names = {'sck', 'mosi', 'miso', 'cs_n'}
ids = {p[3]: p[4] for line in header.splitlines() if (p := line.split()) and p[0] == '$var' and p[4] in names}
assert set(ids.values()) == names
traces = {name: [] for name in names}
t = None
for line in data.splitlines():
    if line.startswith('#'):
        t = int(line[1:])
    elif line[1:] in ids and line[0] in '01xz':
        points = traces[ids[line[1:]]]
        if points and points[-1][0] == t:
            points.pop()  # evaluate the settled value for this timestamp
        if not points or points[-1][1] != line[0]:
            points.append((t, line[0]))

def level(name, t):
    points = traces[name]
    i = bisect.bisect_right(points, (t, 'z')) - 1
    assert i >= 0 and points[i][1] in '01'
    return int(points[i][1])

cs = traces['cs_n']
windows = []
for i, (a, low) in enumerate(cs):
    if low != '0':
        continue
    b, high = cs[i + 1]
    assert i > 0 and cs[i-1][1] == high == '1'
    edges = [(t, v) for t, v in traces['sck'] if a <= t <= b]
    assert edges and not any(t in (a,b) or v not in '01' for t,v in edges)
    rises = [t for t,v in edges if v == '1']
    widths = [t2-t1 for (t1,_),(t2,_) in zip(edges, edges[1:])]
    data_hex = {n: format(int(''.join(str(level(n,t)) for t in rises), 2), '02x') for n in ('mosi','miso')}
    windows.append(dict(cs_fall_ps=a, cs_rise_ps=b, sck_at_assertion=level('sck',a), sck_at_release=level('sck',b), first_edge=edges[0][1], last_edge=edges[-1][1], lead_ps=edges[0][0]-a, lag_ps=b-edges[-1][0], rises=len(rises), falls=len(edges)-len(rises), interior_half_ps=sorted(set(widths)), rising_period_ps=sorted({t2-t1 for t1,t2 in zip(rises,rises[1:])}), **data_hex))
# Keep data and transaction-shape oracles independent. A short aggregate span
# is not a valid CS-to-CS deadline witness for a fragmented transaction.
expected = '00ffa55a0ff0817e3cc355aa01fe2dd2'
gaps = [v['cs_fall_ps']-u['cs_rise_ps'] for u,v in zip(windows,windows[1:])]
checks = dict(loopback_bytes=all(''.join(w[n] for w in windows)==expected for n in ('mosi','miso')),
              single_cs_for_16_bytes=len(windows)==1 and windows[0]['rises']==128,
              mode0_idle_on_assert=all(w['sck_at_assertion']==0 for w in windows),
              mode0_idle_on_release=all(w['sck_at_release']==0 for w in windows),
              lead_and_lag_500_to_600_ns=all(500000<=w[f]<=600000 for w in windows for f in ('lead_ps','lag_ps')),
              observed_within_byte_half_widths=all(450000<=x<=550000 for w in windows for x in w['interior_half_ps']))
print(json.dumps(dict(input_sha256=sha, units='ps', windows=windows, cs_high_gaps_ps=gaps, elapsed_first_assert_to_last_release_ps=windows[-1]['cs_rise_ps']-windows[0]['cs_fall_ps'], checks=checks), indent=2))
if args.strict and not all(checks.values()):
    raise SystemExit(2)
