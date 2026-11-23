"""Illustrative command-to-first-threshold budget; no fixture measurements."""
import json
import math
from pathlib import Path

here = Path(__file__).resolve().parent
arcs = json.loads((here / 'arcs.json').read_text())
g1 = json.loads((here.parents[3] / 'evidence/G1/specification-2026-10-16/timing-values.json').read_text())['i2c']
e = g1['electrical_project']
r_ohm = e['pullup_ohm'] * (1 + e['pullup_tolerance_fraction'])
c_pf = max(e['load_pf'])
budget = g1['path_budget_project_ns']['output_command_to_threshold_start_max']
# Released from zero volts, ideal passive charge and no other sink.
t30_ns = -r_ohm * c_pf / 1000 * math.log1p(-0.30)
rows = []
for line in ('SCL', 'SDA'):
    delay = max(max(r['clock_to_oe_ns']) for r in arcs['rows']
                if r['line'] == line and r['command'] == 'release')
    rows.append(dict(line=line, tabulated_oe_release_ns=delay,
                     command_to_R30_with_ideal_switch_ns=round(delay + t30_ns, 6),
                     allowance_for_unmodeled_delay_in_this_example_ns=round(budget - delay - t30_ns, 6)))
print(json.dumps(dict(R_ohm=r_ohm, C_pF=c_pf, start_V=0, budget_ns=budget,
                      charge_to_30pct_of_bus_VDD_ns=round(t30_ns, 6), rows=rows), indent=2))
