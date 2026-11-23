#!/usr/bin/env python3
"""Score four archived B16 raw_pins VCDs, never a new simulation."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--strict', action='store_true', help='exit 2 when any peer waveform fails')
args = ap.parse_args()
here = Path(__file__).resolve().parent
repo = here.parents[3]
g4 = repo/'evidence/G4/g402-spi-2026-11-16'
for rel, sha in json.loads((here/'inputs.json').read_text()).items():
    assert hashlib.sha256((repo/rel).read_bytes()).hexdigest() == sha, rel


def raw_changes(path):
    header, body = path.read_text().split('$enddefinitions $end', 1)
    assert re.search(r'\$timescale\s+1ps\s+\$end', header)
    symbol, = re.findall(r'\$var wire 8 (\S+) raw_pins \[7:0\] \$end', header)
    samples = {}
    for line in body.splitlines():
        if line.startswith('#'):
            t = int(line[1:])
        elif line.startswith('b') and line.endswith(' '+symbol):
            bits = line.split()[0][1:]
            samples[t] = int(bits, 2) if set(bits) <= {'0','1'} else None
    return samples


def score(mode):
    folder = g4/'out'/f's{mode+1}-mode{mode}-16'
    want = json.loads((folder/'scenario.json').read_text())['expect']
    old = json.loads((folder/'verdict.json').read_text())
    cpol, cpha = mode >> 1, mode & 1
    sample_to = cpol if cpha else 1-cpol
    selected = []
    prev = start = None
    for t, pins in raw_changes(folder/'trace.vcd').items():
        if pins is None or prev is None:
            assert start is None
        else:
            cs, sck = (pins >> 3) & 1, pins & 1
            if (pins ^ prev) & 8:
                assert not ((pins ^ prev) & 1), 'coincident CS/SCK'
                if not cs:
                    assert start is None
                    start, idle, edges = t, sck, []
                else:
                    assert start is not None and edges
                    active = [e for e in edges if e[1] == sample_to]
                    widths = [b[0]-a[0] for a,b in zip(edges,edges[1:])]
                    periods = [b[0]-a[0] for a,b in zip(active,active[1:])]
                    data = {n: int(''.join(str((v >> mask) & 1) for _,_,v in active), 2)
                            for n,mask in [('mosi',1),('miso',2)]}
                    selected.append(dict(assert_ps=start, release_ps=t, idle_at_assert=idle,
                        idle_at_release=sck, first_transition_to=edges[0][1], rises=sum(e[1] for e in edges),
                        falls=sum(1-e[1] for e in edges), lead_ps=edges[0][0]-start,
                        lag_ps=t-edges[-1][0], half_ps=widths, sample_period_ps=periods, **data))
                    start = None
            elif not cs and (pins ^ prev) & 1:
                assert start is not None
                edges.append((t,sck,pins))
        prev = pins
    assert start is None and selected
    gaps = [b['assert_ps']-a['release_ps'] for a,b in zip(selected,selected[1:])]
    w = selected
    checks = dict(data_match=[v['mosi'] for v in w]==want['cap']['bytes'] and
                             [v['miso'] for v in w]==want['reads'][0],
                  single_selected_transaction=len(w)==1 and w[0]['rises']==128 and w[0]['falls']==128,
                  cpol_at_cs=all(v['idle_at_assert']==cpol==v['idle_at_release'] for v in w),
                  lead_lag=all(500000<=v[k]<=600000 for v in w for k in ('lead_ps','lag_ps')),
                  observed_half_widths=all(450000<=x<=550000 for v in w for x in v['half_ps']))
    # For fragmented captures only: if interpreted as distinct transactions.
    return dict(mode=mode, prior_checker_pass=old['pass'], windows=w, cs_high_ps=gaps,
                interpreted_transaction_gaps_ok=all(2000000<=x<=3000000 for x in gaps), checks=checks)

out = [score(i) for i in range(4)]
print(json.dumps(out, indent=2))
if args.strict and not all(all(x['checks'].values()) for x in out):
    raise SystemExit(2)
