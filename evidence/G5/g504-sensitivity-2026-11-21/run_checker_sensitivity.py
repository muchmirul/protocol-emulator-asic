#!/usr/bin/env python3
"""Replay frozen evidence and inject single changes into isolated log copies."""
import difflib
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
G501 = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19'
G403 = ROOT / 'evidence/G4/g403-i2c-2026-11-17'
sys.path[:0] = [str(G501 / 'tb'), str(G403 / 'tb')]
from check_g501 import check as g501_check
from check_g403 import check as g403_check


def budget_crosscheck(spec, log):
    """Read the raw number, derive the allowed limit from the request, and check IDs."""
    ops = [item['op'] for item in spec['items'] if item['type'] == 'frame']
    records = [line for line in log.splitlines() if line.startswith('BUDGET ')]
    if len(records) != len(ops):
        return [f'budget record count {len(records)} != {len(ops)}']
    errors = []
    for idx, (op, record) in enumerate(zip(ops, records)):
        row = re.fullmatch(r'BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=([01])', record)
        if not row:
            errors.append(f'budget row {idx}: malformed')
            continue
        reported_id, cycles, limit, ok = map(int, row.groups())
        allowed = {0x11: 256, 0x12: 512}.get(op, 16)
        if reported_id != idx:
            errors.append(f'budget row {idx}: reported index {reported_id}')
        if cycles > allowed:
            errors.append(f'budget {idx}: {cycles} additional edges exceed {allowed}')
        if limit != allowed:
            errors.append(f'budget {idx}: reported limit {limit}, expected {allowed}')
        if ok != int(cycles <= limit):
            errors.append(f'budget {idx}: inconsistent ok bit')
    return errors


# id, case, old line, substituted line, expected legacy error substring, new error substring.
# These are changes to observer evidence, never production RTL or a protocol stimulus.
CASES = [
    ('timing-flag', 'seal', 'BUDGET 0 cyc=0 lim=16 ok=1',
     'BUDGET 0 cyc=17 lim=16 ok=0', 'budget 0: exceeded', 'exceed 16'),
    ('timing-stale-ok', 'seal', 'BUDGET 0 cyc=0 lim=16 ok=1',
     'BUDGET 0 cyc=17 lim=16 ok=1', None, 'inconsistent ok'),
    ('timing-wrong-limit', 'seal', 'BUDGET 0 cyc=0 lim=16 ok=1',
     'BUDGET 0 cyc=17 lim=256 ok=1', None, 'reported limit 256'),
    ('timing-duplicate-index', 'seal', 'BUDGET 1 cyc=0 lim=16 ok=1',
     'BUDGET 0 cyc=0 lim=16 ok=1', None, 'reported index 0'),
    ('branch-terminal', 'nack',
     'WAITEND run wt=598 running=0 done=1 fault=0 ticks=596 tx=1 rx=0 reason=02',
     'WAITEND run wt=598 running=0 done=1 fault=0 ticks=596 tx=1 rx=0 reason=01', 'reason', None),
    ('branch-peer-witness', 'nack', 'ACKS i2c=0 resp=1', 'ACKS i2c=0 resp=0', 'ACKS byte 0', None),
    ('data-peer', 'nack', 'CAP i2c=0 sr=05', 'CAP i2c=0 sr=04', 'CAP', None),
    ('loader-post-seal', 'seal',
     'FRAME 4 status=00 len=10 result=4800700000000000000000000000000000000000000000 crcok=1',
     'FRAME 4 status=00 len=10 result=5800700000000000000000000000000000000000000000 crcok=1', 'status frame 4', None),
]
SOURCES = {'seal': (G501 / 'out/h4-seal-zero', g501_check),
           'nack': (G403 / 'out/s3-i2c-nack', g403_check)}


def replace_one(log, old, new):
    lines = log.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.rstrip('\r\n') == old]
    if len(matches) != 1:
        raise ValueError(f'expected one line: {old!r}, found {len(matches)}')
    i = matches[0]
    lines[i] = new + lines[i][len(old):]
    return ''.join(lines)


def evaluate(spec, checker, source, text):
    with tempfile.TemporaryDirectory(prefix='g504-checker-') as temp:
        target = Path(temp)
        (target / 'native.log').write_text(text)
        if checker is g403_check:
            shutil.copyfile(HERE / 'fixtures/s3-i2c-nack.vcd.txt', target / 'trace.vcd')
        return checker(spec, target)


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    (output / 'mutants').mkdir(exist_ok=True)
    evidence = {'scope': 'Checker-input sensitivity only; no RTL fault injection or new simulation.',
                'sources': {}, 'controls': {}, 'mutations': {}}
    inputs = {}
    for key, (source, checker) in SOURCES.items():
        spec = json.loads((source / 'scenario.json').read_text())
        log = (source / 'native.log').read_text()
        files = [source / 'scenario.json', source / 'native.log', Path(sys.modules[checker.__module__].__file__)]
        files.extend([HERE / 'fixtures/s3-i2c-nack.vcd.txt'] if checker is g403_check else [G501 / 'tb/build_g501.py'])
        evidence['sources'][key] = {str(file.relative_to(ROOT)): hashlib.sha256(file.read_bytes()).hexdigest() for file in files}
        inputs[key] = (spec, checker, source, log)
        assert not spec.get('expect', {}).get('must_detect'), (key, 'requires ordinary pass polarity')
        evidence['controls'][key] = {'legacy': evaluate(spec, checker, source, log), 'budget_crosscheck_errors': budget_crosscheck(spec, log)}
    for name, key, old, new, want, want_b in CASES:
        spec, checker, source, log = inputs[key]
        modified = replace_one(log, old, new)
        label = str((source / 'native.log').relative_to(ROOT))
        patch = difflib.unified_diff(log.splitlines(True), modified.splitlines(True), 'a/' + label, 'b/' + label, n=0)
        (output / 'mutants' / f'{name}.patch').write_text(''.join(patch))
        result = evaluate(spec, checker, source, modified)
        budget_errors = budget_crosscheck(spec, modified)
        match_l = (result['pass'] and not result['errors']) if want is None else (not result['pass'] and any(want in s for s in result['errors']))
        match_b = (not budget_errors) if want_b is None else any(want_b in s for s in budget_errors)
        evidence['mutations'][name] = {'case': key, 'legacy': result, 'budget_crosscheck_errors': budget_errors,
                                      'expected_outcomes_observed': match_l and match_b}
    pairs = [
        ('timing-peer', 'f1-clean', 'f1-shift', ('run_f1shift ticks: actual=28865 expected=28084',)),
        ('loader-trap', 'f2-clean', 'f2-mut', ('status frame 4: state=02 flags=04 expected state=08 flags=04',)),
        ('start-dispatch', 'f3-clean', 'f3-mut', ('run count: starts=0 terminals=1 expected=1', 'run_f3mut done: actual=0 expected=1')),
    ]
    retained = {}

    def replay_g501(name, polarity=None):
        source = G501 / 'out' / name
        inputs = [source / 'scenario.json', source / 'native.log']
        spec = json.loads(inputs[0].read_text())
        if polarity is not None:
            spec['expect']['must_detect'] = polarity
        verdict = evaluate(spec, g501_check, source, inputs[1].read_text())
        retained[name] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
        return verdict

    def named_detection(clean, mutant, needles):
        return clean['pass'] and not clean['errors'] and all(
            any(needle in error for error in mutant['errors']) for needle in needles)

    evidence['retained_pairs'] = {}
    for label, clean_name, mutant_name, needles in pairs:
        clean, mutant = replay_g501(clean_name), replay_g501(mutant_name)
        evidence['retained_pairs'][label] = {'clean': clean, 'mutated': mutant,
                                             'named_diagnostics': needles,
                                             'detected': named_detection(clean, mutant, needles)}
    clean = replay_g501('f2-clean')
    false_pass = replay_g501('f2-clean', ['f2-mut'])
    unrelated = {'pass': True, 'errors': ['frame count: missing evidence']}
    f2_targets = pairs[1][3]
    evidence['negative_control_qualification'] = {
        'legacy_clean_log_marked_as_mutation': false_pass,
        'named_detector_detects_clean': named_detection(clean, false_pass, f2_targets),
        'named_detector_detects_unrelated_error': named_detection(clean, unrelated, f2_targets),
        'source_hashes': retained,
    }
    (output / 'results.json').write_text(json.dumps(evidence, indent=2) + '\n')
    failed = [k for k, r in evidence['controls'].items() if not r['legacy']['pass'] or r['legacy']['errors'] or r['budget_crosscheck_errors']]
    failed += [k for k, r in evidence['mutations'].items() if not r['expected_outcomes_observed']]
    failed += [k for k, r in evidence['retained_pairs'].items() if not r['detected']]
    if not false_pass['pass'] or not any('NOT detected' in e for e in false_pass['errors']):
        failed.append('legacy false-pass reproduction')
    control = evidence['negative_control_qualification']
    if control['named_detector_detects_clean'] or control['named_detector_detects_unrelated_error']:
        failed.append('named mutation detector false positive')
    print('Unexpected outcomes:', failed)
    print('Retained named-diagnostic pairs:', {k: v['detected'] for k,v in evidence['retained_pairs'].items()})
    print('Legacy false pass reproduced; named detector rejected both clean and unrelated-error controls.')
    for k, r in evidence['mutations'].items():
        print(k, 'legacy:', 'accept' if r['legacy']['pass'] else 'reject', 'budget:', r['budget_crosscheck_errors'])
    return int(bool(failed))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    sys.exit(main(args.output))
