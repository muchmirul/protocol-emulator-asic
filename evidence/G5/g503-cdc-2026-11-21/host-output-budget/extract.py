"""Extract only clock-to-host-output delays from the three archived B17 models."""
from pathlib import Path
import hashlib
import json
import re

D = Path(__file__).resolve().parent
inputs = json.loads((D / 'inputs.json').read_text())
loads_pf = [0.001, 0.0234, 0.039, 0.0648, 0.108, 0.180, 0.300]
rows = []
for name, expected_hash in sorted(inputs['model_sha256'].items()):
    raw = (D / 'models' / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected_hash
    text = raw.decode()
    assert re.search(r'time_unit\s*:\s*"1ns";', text)
    assert 'capacitive_load_unit (1,pF);' in text
    assert 'variable_1 : total_output_net_capacitance;' in text
    pins = re.findall(r'pin\("uo_out\[(\d)\]"\) \{(.*?)^    \}', text, re.S | re.M)
    assert sorted(int(b) for b, _ in pins) == list(range(8))
    corner = name.split('__')[1].removesuffix('.lib')
    for bit, body in pins:
        arcs = re.findall(r'timing\(\) \{(.*?)^      \}', body, re.S | re.M)
        clk, = [arc for arc in arcs if 'related_pin : "clk";' in arc
                and 'timing_type : rising_edge;' in arc]
        for edge in ('cell_rise', 'cell_fall'):
            table, = re.findall(edge + r'\(template_1\) \{([^}]+)\}', clk)
            grid, = re.findall(r'index_1\("([^"]+)"\)', table)
            values, = re.findall(r'values\("([^"]+)"\)', table)
            assert [float(c) for c in grid.split(',')] == loads_pf
            for cap, delay in zip(loads_pf, values.split(','), strict=True):
                rows.append(dict(corner=corner, bit=int(bit), edge=edge,
                                 load_pf=cap, delay_ns=float(delay)))
assert len(rows) == 3 * 8 * 2 * 7
print(json.dumps({'threshold_ns': 15, 'points': len(rows),
                  'within_15_ns': sum(r['delay_ns'] <= 15 for r in rows),
                  'worst_per_corner': [max((r for r in rows if r['corner'] == c),
                                           key=lambda r: r['delay_ns'])
                                       for c in sorted({r['corner'] for r in rows})],
                  'rows': rows}, indent=2))
