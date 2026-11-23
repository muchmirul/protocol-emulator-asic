"""Read the clock-to-enable model for the two B17 I2C lines, not pad slew."""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import re

here = Path(__file__).resolve().parent
root = here.parents[3]
sources = json.loads((here / 'inputs.json').read_text())
for rel, expected in sources['source_sha256'].items():
    assert hashlib.sha256((root / rel).read_bytes()).hexdigest() == expected, rel
source = here / sources['models_from']
models = json.loads(source.read_text())['model_sha256']
assert len(models) == 3
grid_ff = [1, 23.4, 39, 64.8, 108, 180, 300]
rows = []
for name, expected in sorted(models.items()):
    data = (source.parent / 'models' / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, name
    text = data.decode()
    assert re.search(r'time_unit\s*:\s*"1ns";', text)
    assert 'capacitive_load_unit (1,pF);' in text
    assert 'variable_1 : total_output_net_capacitance;' in text
    for field in ('input_threshold_pct_rise', 'output_threshold_pct_rise', 'output_threshold_pct_fall'):
        assert re.findall(field + r'\s*:\s*([.\d]+);', text) == ['50']
    for bit, line in enumerate(('SCL', 'SDA')):
        term = f'uio_oe[{bit}]'
        pin, = re.findall(r'pin\("' + re.escape(term) + r'"\) \{(.*?)^    \}', text, re.M | re.S)
        arc, = re.findall(r'timing\(\) \{(.*?)^      \}', pin, re.M | re.S)
        assert 'related_pin : "clk";' in arc and 'timing_type : rising_edge;' in arc
        for edge, action in [('rise', 'request_low'), ('fall', 'release')]:
            table, = re.findall('cell_' + edge + r'\(template_1\) \{([^}]+)\}', arc)
            caps, = re.findall(r'index_1\("([^"]+)"\)', table)
            assert [Decimal(n) for n in caps.split(',')] == [Decimal(str(v)) / 1000 for v in grid_ff]
            delays, = re.findall(r'values\("([^"]+)"\)', table)
            values = [float(s) for s in delays.split(',')]
            assert len(values) == len(grid_ff)
            rows.append(dict(model=name, line=line, terminal=term, oe_edge=edge,
                             command=action, clock_to_oe_ns=values))
print(json.dumps({'clock_reference': 'rising at macro clk, 50 percent',
                  'output_reference': 'macro output enable, 50 percent', 'load_fF': grid_ff,
                  'point_count': sum(len(r['clock_to_oe_ns']) for r in rows),
                  'rows': rows}, indent=2))
