#!/usr/bin/env python3
"""Reproducible hash/consistency audit for the D07-v2 adoption record (2026-11-30).

Read-only against the repository, except for the check-rerun results.json written
by B/check.py inside the adoption directory copy. No HDL is compiled or run here.
"""
import json, hashlib, subprocess, sys
from pathlib import Path

REPO = Path('/home/dev/protocol-emulator-asic-qwen')
V2 = REPO / 'evidence/G5/d07-candidate-v2'
ADOPT = V2 / 'adoption-2026-11-25'
G504 = REPO / 'evidence/G5/g504-sensitivity-2026-11-21/integrated-row-bounds'
B17_RTL = REPO / 'evidence/G5/g501-adversarial-seeded-2026-11-19/rtl'

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

EMPTY = hashlib.sha256(b'').hexdigest()
checks = []   # (section, name, ok, detail)

def rec(section, name, ok, detail=''):
    checks.append({'section': section, 'name': name, 'ok': bool(ok), 'detail': detail})

# ---- A. B17 frozen baseline vs G4.07 freeze manifest ----
fm = json.loads((REPO / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json').read_text())
expected = {e['name']: e['sha256'] for e in fm['sets']['rtl_and_reviewed_semantics']['files']}
b17 = {
 'g303_nibble_host.sv': B17_RTL / 'g303_nibble_host.sv',
 'g2_c128.sv': B17_RTL / 'dut/g2_c128.sv',
 'g2_record_fetch.sv': B17_RTL / 'dut/g2_record_fetch.sv',
 'g2_ac_scalar_decode.sv': B17_RTL / 'dut/g2_ac_scalar_decode.sv',
 'g2_ac_serial_payload.sv': B17_RTL / 'dut/g2_ac_serial_payload.sv',
 'g2_ac_pins.sv': B17_RTL / 'dut/g2_ac_pins.sv',
 'tt_um_g3_c128_256.v': REPO / 'candidates/d07-v1/src/tt_um_g3_c128_256.v',
}
for name, p in b17.items():
    rec('b17-baseline', name, p.exists() and sha(p) == expected[name], sha(p) if p.exists() else 'missing')

# ---- B. D07-v2 candidate sources vs candidate-source-sha256.json ----
cand = json.loads((V2 / 'candidate-source-sha256.json').read_text())
for name, want in cand.items():
    p = REPO / 'candidates/d07-v2/src' / name
    rec('candidate-d07-v2', name, p.exists() and sha(p) == want, sha(p) if p.exists() else 'missing')

# ---- C. wire-regression (v2) ----
wr = json.loads((V2 / 'wire-regression/summary.json').read_text())
rec('wire-regression', 'bench wire_tb.sv',
    wr['sha256']['wire_tb.sv'] == sha(REPO / 'evidence/G5/d07-candidate-v1/wire-regression/wire_tb.sv'))
rec('wire-regression', 'bench run.py',
    wr['sha256']['run.py'] == sha(REPO / 'evidence/G5/d07-candidate-v1/wire-regression/run.py'))
for name, r in wr['results'].items():
    if name == 'compile':
        rec('wire-regression', f'log {name}', r['log_sha256'] == EMPTY)
    else:
        p = V2 / 'wire-regression' / f'{name}.log'
        rec('wire-regression', f'log {name}', p.exists() and sha(p) == r['log_sha256'])

# ---- D. load-reload (v2) ----
lr = V2 / 'broader-replays/load-reload'
man = json.loads((lr / 'results/manifest.json').read_text())
for k in list(man['bench_sha256'].keys()):
    if k.startswith('evidence/'):
        p = REPO / k
    else:
        p = lr / k
    rec('load-reload', f'bench {k.split("/")[-1]}', p.exists() and sha(p) == man['bench_sha256'][k])
rec('load-reload', 'source hashes == candidate manifest',
    man['source_sha256'] == cand)
for name, r in man['runs'].items():
    if name.endswith('-compile'):
        rec('load-reload', f'log {name}', r['log_sha256'] == EMPTY)
    else:
        p = lr / 'results' / f'{name}.log'
        rec('load-reload', f'log {name}', p.exists() and sha(p) == r['log_sha256'])

# ---- E. prefix-verification (v2) ----
pv = V2 / 'prefix-verification'
pman = json.loads((pv / 'replay/manifest.json').read_text())
for k in ['prefix_tb.sv', 'fault_monitor.svh', 'run.py']:
    rec('prefix-verification', f'tool {k}', sha(pv / k) == pman['sha256'][k])
for k in cand:
    rec('prefix-verification', f'source {k}', sha(REPO / 'candidates/d07-v2/src' / k) == pman['sha256'][k])
for inv in pman['invocations']:
    if inv['name'] == 'compile':
        rec('prefix-verification', f"log {inv['name']}", inv['log_sha256'] == EMPTY)
    else:
        p = pv / 'replay' / inv['log']
        rec('prefix-verification', f"log {inv['name']}", p.exists() and sha(p) == inv['log_sha256'])

# ---- F. address-bounds (v2) ----
ab = V2 / 'address-bounds'
prov = json.loads((ab / 'captures/provenance.json').read_text())
rec('address-bounds', 'bench bounds_tb.sv (v2 variant incl. monitor)', sha(ab / 'bounds_tb.sv') == prov['bench_sha256'])
rec('address-bounds', 'source hashes == candidate manifest', prov['sources_sha256'] == cand)
for cmd in prov['commands']:
    if cmd['argv'][0] == 'iverilog':
        rec('address-bounds', 'compile.log', cmd['log_sha256'] == EMPTY and cmd['exit'] == 0)
    else:
        case = cmd['argv'][-1].split('=')[-1]
        p = ab / 'captures' / case / 'run.log'
        rec('address-bounds', f'run.log case {case}', p.exists() and sha(p) == cmd['log_sha256'] and cmd['exit'] == 0)
res = json.loads((ab / 'captures/results.json').read_text())
rec('address-bounds', 'results.json FAULT invalidation true (cases 3,5)',
    res['3']['fault_revokes_permissions'] is True and res['5']['fault_revokes_permissions'] is True)
for c in ['0', '1', '3', '4', '5']:
    vcd = ab / 'captures' / c / f'bounds_{c}.vcd'
    log = (ab / 'captures' / c / 'run.log').read_text()
    mon = all(s in log for s in ('GRANT cycle=', 'RUN cycle='))
    extra = ('FIRST_FAULT cycle=' in log and 'FAULT_OBS samples=' in log) if c in ('3', '5') else True
    rec('address-bounds', f'case {c} vcd+monitor lines', vcd.exists() and mon and extra)

# ---- G. reset/edge/stop controls (v2) ----
ctl = V2 / 'reset-stop-switching/controls'
cres = json.loads((ctl / 'captures/results.json').read_text())
rec('controls', 'candidate == candidate manifest', cres['candidate'] == cand)
for b in ['reset_tb.sv', 'edge_tb.sv', 'stop_tb.sv']:
    rec('controls', f'bench {b}', sha(REPO / f'evidence/G5/d07-candidate-v1/{b}') == cres['benches'][b])
for t, td in cres['tests'].items():
    for cmd in td['commands']:
        if cmd['argv'][0] == 'iverilog':
            rec('controls', f'{t} compile', cmd['log_sha256'] == EMPTY and cmd['exit'] == 0)
        else:
            p = ctl / 'captures' / f'{t}-run.log'
            rec('controls', f'{t} run.log', p.exists() and sha(p) == cmd['log_sha256'] and cmd['exit'] == 0)
    rec('controls', f'{t} transcript identical to v1 reference',
        td.get('same_transcript') is True and
        sha(REPO / f'evidence/G5/d07-candidate-v1/{td["reference"]}') == td['reference_sha256'])

# ---- H. switch s1-s6 (v2) ----
sw = V2 / 'broader-replays/switch'
s = json.loads((sw / 'results/summary.json').read_text())
for c in s['cases']:
    d = sw / 'results' / c['case']
    rec('switch', f"{c['case']} native.log sha", sha(d / 'native.log') == c['native_sha256'])
    rec('switch', f"{c['case']} check.log sha", sha(d / 'check.log') == c['check_sha256'])
    rec('switch', f"{c['case']} verdict PASS + all reply CRCs",
        c['verdict'] == 'PASS' and c['response_crc_pass'] == c['frames'])

# ---- I. interrupted fixtures (v2) ----
it = V2 / 'broader-replays/interrupted'
s2 = json.loads((it / 'results/summary.json').read_text())
rec('interrupted', 'overall_pass', s2['overall_pass'] is True)
for name, c in s2['cases'].items():
    v = c['verdict']
    rec('interrupted', f'{name} verdict pass', (v.get('pass') is True) or (v.get('overall_pass') is True))
    rec('interrupted', f'{name} request/reply CRCs', c['request_crcs_ok'] == c['reply_crcs_ok'] > 0)
n_input = 0
for k, v in s2['input_sha256'].items():
    p = REPO / k
    if p.exists():
        rec('interrupted', f'input {k}', sha(p) == v)
        n_input += 1
    else:
        rec('interrupted', f'input {k}', False, 'file absent locally')
rec('interrupted', f'all {len(s2["input_sha256"])} input hashes present+verified',
    n_input == len(s2['input_sha256']))

# ---- J. v2 top-level manifest.sha256 ----
bad = 0
n_ent = 0
for line in (V2 / 'manifest.sha256').read_text().splitlines():
    if not line.strip():
        continue
    h, path = line.split('  ', 1)
    n_ent += 1
    p = V2 / path
    if not (p.exists() and sha(p) == h):
        bad += 1
        rec('v2-manifest', path, False)
rec('v2-manifest', f'{n_ent} entries verified', bad == 0, f'{bad} bad')

# ---- K. fresh B/check.py rerun on the adoption copy ----
chk = json.loads((ADOPT / 'check-rerun/check-rerun-result.json').read_text()) if (ADOPT / 'check-rerun/check-rerun-result.json').exists() else None
rec('check-rerun', 'B/check.py --require-invalidate exit 0 on copy', chk is not None and chk['exit'] == 0)
rec('check-rerun', 'regenerated results.json identical to original capture',
    chk is not None and sha(ADOPT / 'check-rerun/captures-copy/results.json') == sha(ab / 'captures/results.json'))


# --- read-only gate (advisor qualification fix, 2026-11-30) -------------------
# Differences from the original verify.py (retained above, unmodified):
#   * writes NO file at a retained path; the re-run report goes to a FRESH
#     destination: verify-ro/hash-verification-ro-20261130.json
#   * inspects the retained hash-verification.json and reports any drift
#   * exits NONZERO when any check fails or the re-run drifts from the retained summary
import sys

RETAINED = ADOPT / 'hash-verification.json'
FRESH_OUT = ADOPT / 'verify-ro' / 'hash-verification-ro-20261130.json'

passed = sum(1 for c in checks if c['ok'])
failed = sum(1 for c in checks if not c['ok'])
report = {
 'date': '2026-11-30',
 'mode': 'read-only re-verification (advisor-qualified gate); fresh output only; retained evidence untouched',
 'scope': ('D07-v2 adoption record: READ-ONLY inventory/consistency audit (hash/manifest '
           'inventory, not simulation tests) of the D07-v2 directed-validation evidence plus the '
           'recorded pure-Python B/check.py rerun on the adoption copy. No HDL compiled or run; '
           'no retained file modified.'),
 'summary': {'total': len(checks), 'passed': passed, 'failed': failed},
 'retained': {},
 'checks': checks,
}

drift = []
if RETAINED.exists():
    ret = json.loads(RETAINED.read_text())
    ret_checks = [(c['section'], c['name'], bool(c['ok'])) for c in ret.get('checks', [])]
    new_checks = [(c['section'], c['name'], bool(c['ok'])) for c in checks]
    if ret.get('summary') != report['summary']:
        drift.append(f"summary differs: retained={ret.get('summary')} rerun={report['summary']}")
    if len(ret_checks) != len(new_checks):
        drift.append(f"check count differs: retained={len(ret_checks)} rerun={len(new_checks)}")
    for i, (a, b) in enumerate(zip(ret_checks, new_checks)):
        if a != b:
            drift.append(f"check {i} differs: retained={a} rerun={b}")
    report['retained'] = {
        'path': 'hash-verification.json',
        'sha256': hashlib.sha256(RETAINED.read_bytes()).hexdigest(),
        'summary_match': ret.get('summary') == report['summary'],
        'checks_match': ret_checks == new_checks,
    }
else:
    drift.append('retained hash-verification.json missing')

FRESH_OUT.parent.mkdir(exist_ok=True)
FRESH_OUT.write_text(json.dumps(report, indent=2) + '\n')

print(f"rerun: {passed}/{len(checks)} checks passed, {failed} failed")
print(f"retained summary match: {report['retained'].get('summary_match')}, checks match: {report['retained'].get('checks_match')}")
print(f"fresh output: {FRESH_OUT.relative_to(REPO)}")
if drift:
    print('DRIFT vs retained summary:')
    for d in drift:
        print('  -', d)
for c in checks:
    if not c['ok']:
        print('FAIL:', c['section'], c['name'], c['detail'])
sys.exit(0 if (failed == 0 and not drift) else 1)
