"""Intersect the fixed capture-clock offset intervals at the B17 macro boundary."""
from decimal import Decimal
from pathlib import Path
import argparse
import hashlib
import json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--strict', action='store_true', help='nonzero if no single offset meets all checks across all corners')
args = parser.parse_args()
raw = (Path(__file__).resolve().parent.parent / 'host-input-budget/result.json').read_bytes()
sha = hashlib.sha256(raw).hexdigest()
assert sha == 'fadb94425e2edc0ccab074e1caab908ef2c7f0e706d279064c46e5a4d564d789'
checks = json.loads(raw, parse_float=Decimal)['checks']
bounds = {}
for row in checks:
    c, pin, edge, check = (row[k] for k in ('corner', 'pin', 'input_edge', 'check'))
    assert 0 <= pin <= 6 and edge in ('rise', 'fall') and check in ('setup', 'hold')
    assert row['offered_ns'] == {'setup':10, 'hold':5}[check]
    pair = bounds.setdefault(c, {}).setdefault((pin, edge), {})
    assert check not in pair
    pair[check] = row['required_ns']
assert len(bounds) == 3
result = {}
for c, rows in sorted(bounds.items()):
    assert len(rows) == 14 and all(set(pair) == {'setup','hold'} for pair in rows.values())
    intervals = [(p, e, pair['setup'] - 10, 5 - pair['hold']) for (p,e), pair in sorted(rows.items())]
    lower = max(intervals, key=lambda t:t[2]); upper = min(intervals, key=lambda t:t[3])
    # Physically possible isolated pulse: rises 10 ns before the edge, falls 5 ns after it.
    rise_lo = rows[0,'rise']['setup'] - 10; fall_hi = 5 - rows[0,'fall']['hold']
    result[c] = {'lower_ns': str(lower[2]), 'lower_pin_edge': lower[:2], 'upper_ns': str(upper[3]),
                 'upper_pin_edge': upper[:2], 'width_ns': str(upper[3]-lower[2]),
                 'feasible': lower[2] <= upper[3],
                 'pin0_rise_then_fall': {'lower_ns':str(rise_lo), 'upper_ns':str(fall_hi),
                                        'width_ns':str(fall_hi-rise_lo)},
                 'intervals_ns': [{'pin':p,'edge':e,'lower':str(lo),'upper':str(hi)} for p,e,lo,hi in intervals]}
lower_corner = max(result, key=lambda c: Decimal(result[c]['lower_ns']))
upper_corner = min(result, key=lambda c: Decimal(result[c]['upper_ns']))
lo = Decimal(result[lower_corner]['lower_ns']); hi = Decimal(result[upper_corner]['upper_ns'])
common = {'lower_corner':lower_corner, 'lower_ns':str(lo), 'upper_corner':upper_corner,
          'upper_ns':str(hi), 'width_ns':str(hi-lo), 'feasible':lo <= hi}
print(json.dumps({'input_sha256':sha,'offset':'capture clock delay minus input delay, ns',
                  'corners':result,'all_corners':common},indent=2))
if args.strict and not common['feasible']:
    raise SystemExit(2)
