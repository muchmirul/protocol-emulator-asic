#!/usr/bin/env python3
"""Read existing TT-top traces. No simulator, board, or external dependencies."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path


def analyze(vcd, log):
    header, data = vcd.split('$enddefinitions $end', 1)
    assert re.search(r'\$timescale\s+1ps\s+\$end', header)
    signals = {'raw_pins', 'uo', 'pin_oe', 'pin_value', 'peer_oe'}
    ids = {s[3]: s[4] for line in header.splitlines() if (s := line.split()) and s[0] == '$var' and s[4] in signals}
    assert set(ids.values()) == signals
    epochs = {}
    for line in data.splitlines():
        if line.startswith('#'):
            t = int(line[1:])
        elif line.startswith('b'):
            bits, sym = line[1:].split()
            if sym in ids:
                epochs.setdefault(t,{})[ids[sym]] = int(bits,2) if not set(bits)-{'0','1'} else None
    state = {}
    idle_since = run = first_start = None
    before_idle = None
    first_known = None
    for t, changes in epochs.items():
        old = dict(state)
        state.update(changes)
        bus = state.get('raw_pins')
        was = old.get('raw_pins')
        if bus is not None and first_known is None:
            first_known = t
        if bus is not None and bus & 3 == 3:
            assert state['pin_oe'] == state['peer_oe'] == 0
            if idle_since is None:
                idle_since = t
        elif idle_since is not None:
            before_idle = t-idle_since
            idle_since = None
        if run is None and state.get('uo',0) & 64:
            run = t
        if bus is not None and was is not None and was & 3 == 3 and bus & 3 == 1:
            first_start = t
            pins = {k:state[k] for k in ('pin_oe','pin_value','peer_oe','raw_pins')}
            break
    assert run is not None and first_start is not None and before_idle is not None
    assert pins['pin_oe'] & 3 == 2 and pins['pin_value'] & 2 == 0 and pins['peer_oe'] & 3 == 0
    peer_start = int(re.search(r'^(\d+) tb\.target START$', log, re.M)[1])
    assert first_start - before_idle == first_known and run == first_start
    assert peer_start == first_start + 1
    return dict(first_known_high_ps=first_known, run_ps=run, first_bus_start_ps=first_start, offset_ps=first_start-run,
                prior_observed_idle_ps=before_idle, peer_start_log_ps=peer_start, pins=pins)


zpath = Path(sys.argv[1]); checksum = hashlib.sha256(zpath.read_bytes()).hexdigest()
assert checksum == '215772d27a9a54f9e2c72be52cbef3414eb4d96e45652e7ac044aa781d90c308'
with zipfile.ZipFile(zpath) as z:
    cases = {}
    for name in sorted(n for n in z.namelist() if n.endswith('/trace.vcd')):
        case = name.split('/')[0]
        raw = z.read(name)
        rec = analyze(raw.decode(),z.read(case+'/run.log').decode())
        rec['trace_sha256'] = hashlib.sha256(raw).hexdigest()
        rec['image_sha256'] = hashlib.sha256(z.read(case+'/image.bin')).hexdigest()
        assert rec['image_sha256'] == 'dd9112c3fe5c25ed3e8c92a5b70cdfdc9962553d8a0b958bb9ebf74e13b058dc'
        cases[case] = rec
assert len(cases) == 45
print(json.dumps(dict(archive_sha256=checksum, cases=cases), indent=2))
