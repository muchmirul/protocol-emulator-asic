"""Read the frozen B17 STOP-to-host combinational tables; no EDA run."""
import hashlib
import json
from pathlib import Path
import re

source = Path(__file__).resolve().parents[2] / 'host-output-budget'
identities = json.loads((source / 'inputs.json').read_text())['model_sha256']
result = {}
for filename, digest in sorted(identities.items()):
    data = (source / 'models' / filename).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    text = data.decode()
    assert re.search(r'time_unit\s*:\s*"1ns";', text) and 'capacitive_load_unit (1,pF);' in text
    for end in ('input', 'output'):
        for edge in ('rise', 'fall'):
            assert f'{end}_threshold_pct_{edge} : 50;' in text
    pins = dict(re.findall(r'pin\("uo_out\[(\d)\]"\) \{(.*?)^    \}', text, re.M | re.S))
    assert sorted(pins) == list('01234567')
    rows = {}
    for bit, body in sorted(pins.items()):
        groups = re.findall(r'timing\(\) \{(.*?)^      \}', body, re.M | re.S)
        stop = [g for g in groups if 'related_pin : "ui_in[6]";' in g]
        if bit in ('6', '7'):
            assert not stop
            continue
        arc, = stop
        assert 'timing_sense : negative_unate;' in arc and 'timing_type : combinational;' in arc
        rows[bit] = {}
        for edge in ('rise', 'fall'):
            table, = re.findall(r'cell_' + edge + r'\(template_1\) \{([^}]+)\}', arc)
            grid, = re.findall(r'index_1\("([^"]+)"\)', table)
            values, = re.findall(r'values\("([^"]+)"\)', table)
            assert [float(v) for v in grid.split(',')] == [.001, .0234, .039, .0648, .108, .18, .3]
            row = [float(v) for v in values.split(',')]
            assert len(row) == 7
            rows[bit][edge] = row
    result[filename] = rows
assert len(result) == 3
print(json.dumps({'related_pin': 'ui_in[6]', 'load_fF': [1, 23.4, 39, 64.8, 108, 180, 300],
                  'delay_ns_by_output_bit_and_output_transition': result}, indent=2))
