#!/usr/bin/env python3
"""Check reported response budgets for the 149 retained G5.01 runs."""
import hashlib
import json

from run_checker_sensitivity import G501, budget_crosscheck


def main():
    rows = []
    # The seeds directory contains a generator fixture, not a completed run.
    for scenario in sorted((G501 / 'out').glob('*/scenario.json')):
        if scenario.parent.name == 'seeds':
            continue
        raw_spec = scenario.read_bytes()
        raw_log = scenario.with_name('native.log').read_bytes()
        spec = json.loads(raw_spec)
        rows.append({
            'case': scenario.parent.name,
            'frames': sum(item['type'] == 'frame' for item in spec['items']),
            'scenario_sha256': hashlib.sha256(raw_spec).hexdigest(),
            'log_sha256': hashlib.sha256(raw_log).hexdigest(),
            'errors': budget_crosscheck(spec, raw_log.decode()),
        })
    result = {
        'scope': 'Retained numeric budget rows only; not raw-pad or RTL qualification.',
        'cases': len(rows), 'frames': sum(row['frames'] for row in rows),
        'cases_with_errors': sum(bool(row['errors']) for row in rows), 'rows': rows,
    }
    print(json.dumps(result, indent=2))
    return int(len(rows) != 149 or bool(result['cases_with_errors']))


if __name__ == '__main__':
    raise SystemExit(main())
