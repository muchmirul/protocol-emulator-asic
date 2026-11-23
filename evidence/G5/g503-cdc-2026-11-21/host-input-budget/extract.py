"""Score saved B17 macro input constraints against the host's offered 10/5 ns."""
import argparse
import hashlib
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--strict', action='store_true', help='return 2 if any modeled check exceeds the budget')
args = parser.parse_args()
source = Path(__file__).resolve().parent.parent / 'host-output-budget'
identities = json.loads((source / 'inputs.json').read_text())['model_sha256']
assert len(identities) == 3
checks = []
for name, sha in sorted(identities.items()):
    data = (source / 'models' / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha
    text = data.decode()
    assert re.search(r'time_unit\s*:\s*"1ns";', text)
    pins = dict(re.findall(r'pin\("ui_in\[(\d)\]"\) \{(.*?)^    \}', text, re.S | re.M))
    assert set(pins) == set('01234567') and 'timing()' not in pins['7']
    for pin in '0123456':
        arcs = re.findall(r'timing\(\) \{(.*?)^      \}', pins[pin], re.S | re.M)
        for check, offered in [('setup', 10), ('hold', 5)]:
            arc, = [a for a in arcs if 'related_pin : "clk";' in a and
                    f'timing_type : {check}_rising;' in a]
            for edge in ('rise', 'fall'):
                value, = re.findall(edge + r'_constraint\(scalar\)\s*\{\s*values\("([-\d.]+)"\);\s*\}', arc)
                delta = round(offered - float(value), 5)
                checks.append(dict(corner=name.split('__')[1][:-4], pin=int(pin),
                                   input_edge=edge, check=check, required_ns=float(value),
                                   offered_ns=offered, difference_ns=delta))
assert len(checks) == 84
failed = sum(c['difference_ns'] < 0 for c in checks)
print(json.dumps(dict(checks=checks, shortfalls=failed), indent=2))
if args.strict and failed:
    raise SystemExit(2)
