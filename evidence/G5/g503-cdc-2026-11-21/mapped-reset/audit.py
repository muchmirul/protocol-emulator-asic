"""Inspect the archived B17 netlist and SDF; never invoke EDA."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

here = Path(__file__).resolve().parent
receipt = json.loads((here.parent / 'host-output-budget/inputs.json').read_text())
step = Path(receipt['run_step'])

def sha(p):
    with p.open('rb') as f:
        return hashlib.sha256(f.read()).hexdigest()

state = step / 'state_out.json'
assert sha(state) == receipt['archived_state_out_sha256']
s = json.loads(state.read_text())
nl = Path(s['nl'])
text = nl.read_text()
assert not re.search(r'^\s*assign\s', text, re.M)
flops, ties = {}, {}
uses = Counter()
fanout = defaultdict(set)
seq = defaultdict(set)
insts = re.findall(r'^ (sg13cmos5l_\w+) (\S+) \((.*?)\);', text, re.M | re.S)
assert len(insts) == len(re.findall(r'^ sg13cmos5l_', text, re.M))
for cell, inst, args in insts:
    pins = {k: v.strip() for k, v in re.findall(r'\.(\w+)\((.*?)\)', args, re.S)}
    uses.update(pins.values())
    if 'CLK' in pins or 'RESET_B' in pins:
        assert cell == 'sg13cmos5l_dfrbpq_1' and set(pins) == {'D','Q','CLK','RESET_B'}
        flops[inst] = pins['RESET_B']
        for pin in ('D','CLK','RESET_B'):
            seq[pins[pin]].add((inst,pin))
    elif cell == 'sg13cmos5l_tiehi':
        net = pins['L_HI']
        assert net not in ties
        ties[net] = inst
    elif 'X' in pins or 'Y' in pins:
        output = 'X' if 'X' in pins else 'Y'
        for pin, net in pins.items():
            if pin != output:
                fanout[net].add(pins[output])
    else:
        clock_load = inst.startswith('clkload') and re.fullmatch(r'sg13cmos5l_(buf|inv)_\d+', cell)
        assert not pins or (set(pins) == {'A'} and (cell == 'sg13cmos5l_antennanp' or clock_load))
assert len(flops) == len(ties) == len(set(flops.values()))
assert set(flops.values()) == set(ties) and all(uses[n] == 2 for n in ties)
pairs = {(ties[n], inst) for inst,n in flops.items()}
cones = {}
for name in ('rst_n','ena'):
    todo, nets = [name], set()
    while todo:
        net = todo.pop()
        if net not in nets:
            nets.add(net)
            todo.extend(fanout[net] - nets)
    ends = {pin for net in nets for pin in seq[net]}
    cones[name] = dict(clock_pins=sum(p == 'CLK' for _,p in ends),
                       async_reset_pins=sum(p == 'RESET_B' for _,p in ends),
                       data_pins=sum(p == 'D' for _,p in ends),
                       ports=sorted(n for n in nets if re.fullmatch(r'(?:uo_out|uio_out|uio_oe)\[\d\]',n)))
corner_data = {}
for corner,path in sorted(s['sdf'].items()):
    sdf = Path(path)
    text = sdf.read_text()
    inter = re.findall(r'\(INTERCONNECT (\S+)\.L_HI (\S+)\.RESET_B ',text)
    assert len(inter) == len(pairs) and set(inter) == pairs
    matches = {k: set() for k in ('RECOVERY','REMOVAL')}
    for l in text.splitlines():
        line = l.strip()
        if line.startswith('(INSTANCE '):
            inst = line[10:-1]
        for check, names in matches.items():
            if line.startswith('('+check+' '):
                assert line.startswith('('+check+' (posedge RESET_B) (posedge CLK) ') and inst not in names
                names.add(inst)
    assert all(ids == set(flops) for ids in matches.values())
    lib = Path(s['lib'][corner]); assert sha(lib) == receipt['model_sha256'][lib.name]
    model = lib.read_text(); constraints = {}
    for name in cones:
        block, = re.findall(r'pin\("'+name+r'"\) \{(.*?)^    \}',model,re.M|re.S)
        checks = {}
        for arc in re.findall(r'timing\(\) \{(.*?)^      \}',block,re.M|re.S):
            assert 'related_pin : "clk";' in arc
            typ = re.search(r'timing_type : (\w+);',arc)[1]
            assert typ not in checks
            checks[typ] = dict(re.findall(r'(rise|fall)_constraint\(scalar\)\s*\{\s*values\("([-.\d]+)"\);',arc))
            assert len(checks[typ]) == 2
        assert set(checks) == {'setup_rising','hold_rising'}
        constraints[name] = checks
    corner_data[corner] = dict(sdf_sha256=sha(sdf),lib_sha256=sha(lib),tie_pairs=len(inter),
                               checks={k:len(ids) for k,ids in matches.items()},controls_ns=constraints)
print(json.dumps(dict(netlist=str(nl),netlist_sha256=sha(nl),cells=len(insts),
                      reset_pins=len(flops),tie_cells=len(ties),cones=cones,corners=corner_data),indent=2))
