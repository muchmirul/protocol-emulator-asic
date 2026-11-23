"""Summarize saved cell WIDTH constraints and assumed clock waveform; no EDA run."""
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

here = Path(__file__).resolve().parent
receipt = json.loads((here.parent / 'host-output-budget/inputs.json').read_text())
step = Path(receipt['run_step'])
state_file = step / 'state_out.json'
assert hashlib.sha256(state_file.read_bytes()).hexdigest() == receipt['archived_state_out_sha256']
state = json.loads(state_file.read_text())
out = {}
for corner, path in sorted(state['sdf'].items()):
    sdf = Path(path)
    parent = sdf.parent
    assert parent == step / corner
    clocks = (parent / 'clock.rpt').read_text()
    period, rise, fall = map(Decimal, re.search(r'^clk\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)$', clocks, re.M).groups())
    lat = re.findall(r'([\d.]+)\s+network latency (\S+)', clocks)
    assert len(lat) == 4 and clocks.index('rise -> rise') < clocks.index('fall -> fall')
    rmin, rmax, fmin, fmax = (Decimal(v) for v, _ in lat)
    count = Counter()
    limits = {}
    sinks = {}
    sdf_hash = hashlib.sha256()
    ns = False
    with sdf.open('rb') as f:
        for n, line in enumerate(f, 1):
            sdf_hash.update(line)
            s = line.strip()
            if s == b'(TIMESCALE 1ns)':
                ns = True
            if s.startswith(b'(INSTANCE '):
                inst = s[10:-1].decode()
            if s.startswith(b'(CELLTYPE '):
                cell = s.split(b'"')[1].decode()
            if not s.startswith(b'(WIDTH '):
                continue
            m = re.fullmatch(rb'\(WIDTH \((posedge|negedge) (CLK|RESET_B)\) \(([\d.:]+)\)\)', s)
            assert m
            key = m[1].decode() + ' ' + m[2].decode()
            triplet = list(map(Decimal, m[3].decode().split(':')))
            assert len(triplet) == 3
            limit = max(triplet)
            seen = sinks.setdefault(key, set())
            assert inst not in seen
            seen.add(inst)
            count[key] += 1
            if key not in limits or Decimal(limits[key]['max_ns']) < limit:
                limits[key] = dict(max_ns=str(limit), example=inst, cell=cell, line=n, triplet=m[3].decode())
    assert ns and sinks['posedge CLK'] == sinks['negedge CLK'] == sinks['negedge RESET_B']
    assert set(limits) == {'posedge CLK', 'negedge CLK', 'negedge RESET_B'}
    checks = (parent / 'checks.rpt').read_text()
    report_cmds = [s.strip() for s in checks.splitlines() if s.strip().startswith('report_check_types ')]
    out[corner] = dict(sdf_sha256=sdf_hash.hexdigest(), waveform_ns=list(map(str, (period, rise, fall))),
                       source_high_low_ns=list(map(str, (fall-rise, period-fall+rise))), counts=count,
                       largest_requirements=limits, latency_extrema_ns_pin=lat,
                       assumed_sink_bounds_ns=list(map(str, (fall-rise+fmin-rmax, period-fall+rise+rmin-fmax))),
                       conditional_20ns_sink_bounds_ns=list(map(str, (20+fmin-rmax, 20+rmin-fmax))),
                       report_check_types=report_cmds)
assert len(out) == 3
print(json.dumps(out, indent=2, sort_keys=True))
