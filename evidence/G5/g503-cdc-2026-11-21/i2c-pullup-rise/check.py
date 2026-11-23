#!/usr/bin/env python3
"""Conditional I2C pull-up calculation; no RTL, pad model or hardware run."""
import argparse
import hashlib
import json
from math import exp, expm1, isclose, log
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[3]
g1 = root / 'evidence/G1/specification-2026-10-16'


def audit():
    meta = json.loads((here / 'inputs.json').read_text())
    for path, digest in meta['inputs_sha256'].items():
        assert hashlib.sha256((root / path).read_bytes()).hexdigest() == digest, path
    official = json.loads((g1 / 'timing-values.json').read_text())['i2c']
    old = json.loads((g1 / 'document-validation.json').read_text())['checks']['i2c_passive_rise_window']
    fixture = official['electrical_project']
    lo, hi = meta['threshold_fractions_of_bus_supply']
    vmax = fixture['supply_v'] * (1 + fixture['supply_tolerance_fraction'])
    vmin = fixture['supply_v'] * (1 - fixture['supply_tolerance_fraction'])
    r = fixture['pullup_ohm'] * (1 + fixture['pullup_tolerance_fraction'])
    c = max(fixture['load_pf'])
    cap_ns = c * 0.001  # ohms * pF / 1000 -> ns
    tau = r * cap_ns
    limit = max(fixture['selected_rise_ns'])
    fast_limit = official['fast']['normative']['tr_max_ns']
    imax = fixture['total_high_state_leakage_max_ua']

    def case(v, sink_ua):
        asymptote = v - r * sink_ua * 1e-6
        v0, v1 = lo * v, hi * v
        assert asymptote > v1
        t = tau * log((asymptote-v0)/(asymptote-v1))
        at_limit = asymptote - (asymptote-v0) * exp(-limit/tau)
        return dict(VDD_V=v, sink_uA=sink_ua, Vinf_V=asymptote, low_threshold_V=v0,
                    high_threshold_V=v1, voltage_after_limit_V=at_limit, rise_ns=t,
                    meets_project_rise_max=t<=limit, meets_fast_rise_max=t<=fast_limit)

    zero = case(vmin, 0)
    assert old['pass'] and isclose(old['detail']['max_ns'], .8473*tau)
    assert isclose(zero['rise_ns'], old['detail']['max_ns'], abs_tol=.001)
    slow = case(vmin, imax)
    assert slow['voltage_after_limit_V'] < slow['high_threshold_V']
    # Solve t = limit for I, keeping supply, R and C fixed. Cross-check by substitution.
    drop_fraction = (1-hi) - (hi-lo) / expm1(limit/tau)
    equality_ua = vmin*drop_fraction/r*1e6
    assert isclose(case(vmin, equality_ua)['rise_ns'], limit)
    # A static HIGH leakage does not fix the shape through the threshold interval.
    # Example second I(V): a shunt with I <= imax even at the top supply rail.
    shunt = vmax / (imax*1e-6)
    r_eq = 1/(1/r+1/shunt)
    final_v = vmin*r_eq/r
    shunt_time = r_eq*cap_ns*log((final_v-lo*vmin)/(final_v-hi*vmin))
    return dict(project_rise_max_ns=limit, fast_rise_max_ns=fast_limit, R_ohm=r,
                C_pF=c, RC_ns=tau, original_ideal_check=old, zero_sink=zero,
                constant_sink=slow, current_for_exact_limit_uA=equality_ua,
                shunt_example=dict(shunt_ohm=shunt, max_current_at_top_supply_uA=vmax/shunt*1e6,
                                   rise_ns=shunt_time, meets_project_rise_max=shunt_time<=limit))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-project-rise', action='store_true')
    result = audit()
    strict = parser.parse_args().require_project_rise
    print(json.dumps(result, indent=2))
    raise SystemExit(2 if strict and not result['constant_sink']['meets_project_rise_max'] else 0)
