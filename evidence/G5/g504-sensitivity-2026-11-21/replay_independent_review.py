import json, os, sys, tempfile
from pathlib import Path

r = Path(__file__).resolve().parents[3] / 'evidence'
g4 = r/'G4/g404-switching-2026-11-17'
g5 = r/'G5/g501-adversarial-seeded-2026-11-19'
b = r/'G4/g405-budgets-2026-11-17'
sys.path[:0] = [str(g4/'tb'), str(g5/'tb')]
import check_g404, check_g501
os.environ['PATH'] = ''

def replay(check, case, old=None, new=None, spec_edit=None):
    spec = json.loads((case/'scenario.json').read_text())
    text = (case/'native.log').read_text()
    if old is not None:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    if spec_edit:
        spec_edit(spec)
    with tempfile.TemporaryDirectory(dir='/tmp') as td:
        p = Path(td)
        (p/'native.log').write_text(text)
        return check(spec, p)

s3, h4 = g4/'out/s3-full-baseline', g5/'out/h4-seal-zero'
c4, c5 = check_g404.check, check_g501.check
for check, case in [(c4,s3), (c5,h4)]:
    v = replay(check, case)
    assert v['pass'] and not v['errors'], v
    print('clean', case.name, v)
for label, check, case, old, new, diag in [
    ('timing', c4, s3, '0710000000000f100200a402', '0710000000000f100200a502',
     'run_i2cack: STATUS ticks=677 expected=676 (B17 wire check)'),
    ('branch', c4, s3, 'ticks=676 tx=1 rx=0 reason=01', 'ticks=676 tx=1 rx=0 reason=02',
     'run_i2cack reason: actual=02 expected=01'),
    ('data', c4, s3, 'CAP i2cack=0 sr=05', 'CAP i2cack=0 sr=04', 'run_i2cack CAP:'),
    ('loader-valid', c5, h4, 'FRAME 4 status=00 len=10 result=48',
     'FRAME 4 status=00 len=10 result=58',
     'status frame 4: state=08 flags=05 expected state=08 flags=04'),
]:
    v = replay(check, case, old, new)
    assert not v['pass'] and len(v['errors']) == 1 and diag in v['errors'][0], (label, v)
    print(label, v['errors'][0])

# Two bounded checker self-tests for the audit findings, not hardware tests.
for check, case in [(c4,s3), (c5,h4)]:
    v = replay(check, case, 'BUDGET 0 cyc=0 lim=16 ok=1', 'BUDGET 0 cyc=17 lim=16 ok=1')
    assert v['pass'] and not v['errors'], v
    print('missed raw budget overrun:', case.name)
v = replay(c5, g5/'out/f2-clean', spec_edit=lambda s: s['expect'].update(must_detect=['f2-mut']))
assert v['pass'] and any('NOT detected' in x for x in v['errors']), v
print('must_detect false positive on clean evidence:', v['errors'])

# Retained G4.05 commit-level contrast: recompute, do not trust stored EXACT/max_abs_delta.
ack = json.loads((b/'recon-i2c-ack.json').read_text())
pred, obs = ack['predicted_commits'], ack['measured_commits']
fire = json.loads((b/'fire-timelines.json').read_text())['programs']['i2c-ack']
assert obs == [t for t,_ in fire['blocks']] and len(pred) == len(obs) == 14
assert pred == obs and obs[-1] == 676
obs_mut = obs.copy()
obs_mut[4] += 1         # 499 -> 500, terminal still 676
assert pred[-1] == obs_mut[-1] and [(i,y-x) for i,(x,y) in enumerate(zip(pred,obs_mut)) if x != y] == [(4,1)]
print('interior timing mismatch: index 4 delta +1; terminal unchanged')
