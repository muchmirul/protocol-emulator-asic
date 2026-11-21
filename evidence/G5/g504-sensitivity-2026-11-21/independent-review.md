# Independent G5.04 checker review (2026-11-21)

Scope: offline replay of retained observations, not DUT/loader inputs, RTL mutation, simulation, or formal verification. The four single-field controls test the named checker assertions, not whether a corresponding hardware fault is reachable. `crcok=1` stays unchanged deliberately to isolate payload/state checks; these are synthetic log fixtures, not raw wire captures. No repository/Git/Notion writes.

| Control | Retained `out/<case>/native.log` anchor | One edit | Required diagnostic |
|---|---|---|---|
| Timing | G4.04 `s3-full-baseline:1650`, FRAME 264 (STOPPED I²C ACK STATUS) | ticks low byte `a4→a5` (676→677); leave WAITEND unchanged | `run_i2cack: STATUS ticks=677 expected=676 (B17 wire check)` |
| Branch outcome | G4.04 `s3-full-baseline:1644`, WAITEND `run_i2cack` (compare NACK at :1713) | reason `01→02`, no tick or payload change | `run_i2cack reason: actual=02 expected=01` |
| Data | G4.04 `s3-full-baseline:1640`, `CAP i2cack=0 sr=05` | captured byte `05→04` | `run_i2cack CAP:` |
| Loader-valid | G5.01 `h4-seal-zero:15`, FRAME 4 (FAULT after incomplete COMMIT, :12) | first result byte `48→58`, sets only image-valid while preserving sticky and state | `status frame 4: state=08 flags=05 expected state=08 flags=04` |

## Checker-only replay

Run the Python block with the repository's documented `python3 -B` (stdin or as a scratch script); all checker outputs go to temporary directories. The G5.01 checker writes a D05 run-record and queries `iverilog -V`; an empty PATH forces its documented `unknown` fallback so no executable is launched by either checker. Do not use `run_g501.py`.

```python
import json, os, sys, tempfile
from pathlib import Path

r = Path('/home/dev/protocol-emulator-asic-qwen/evidence')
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
```

**Observed:** Python exit 0; both unmodified controls passed (G4.04 332 frames/15 runs, G5.01 8 frames/0 runs); each of the four edits caused exactly the expected rejection. Both raw-budget edits were missed, the clean F2 test with the negative-control flag passed incorrectly, and the G4.05 interior delta recomputation detected +1 at index 4. Exact rerun command (runs just the single fenced Python block):

```sh
cd /home/dev/protocol-emulator-asic-qwen
sed -n '/^```python$/,/^```$/p' /tmp/g5-d07-scope-2dxpedfl/checker-review.md | sed '1d;$d' | python3 -B
```

## Blind spots and recommended checks

- **P0 checker verdict defect (reproduced):** `G5.01 tb/check_g501.py:231–235,266–268,287–295` uses the same error list to report “NOT detected” and to pass whenever any error exists. The tested F2 clean log, with only a scratch `must_detect` annotation, produces `pass: true` + `NOT detected`; unrelated errors can also satisfy a negative control. Keep clean and mutated verdicts separate; require the named property to fail, an explicit clean A/B PASS, and no evidence/provenance errors. Retained `f1-shift`, `f2-mut`, and `f3-mut` verdicts contain specific substantive diagnostics, not only this false-positive sentinel; this defect alone does not invalidate those observations.
- **Budget/provenance (reproduced):** both `tb/check_g*.py:20–21,39–55,126–139` trust TB `ok` and `crcok`, discard `cyc/lim`, and count BUDGET rows without checking indices. Recompute budget from numeric fields + scenario opcode, pair exactly one ordered budget per frame; for CRC claims beyond the monitor, retain/recompute from raw captured nibbles. G4.05 `response-budgets.md:3–16,24–28` reports a separate aggregate opcode cross-check, so distinguish that from per-scenario checker behavior.
- **Timing/branch coverage:** terminal reason discrimination is not branch-PC or per-row timing coverage. Both checkers compare selected aggregate WAITEND/STOPPED values (G4.04 :167–227; G5.01 :168–248) and count RUNSTART, but do not use per-row commits, check WAITEND `wt/running`, or match RUNSTART timestamps to a calendar. G4.05 `reconciliation.md:5–31`, `recon-i2c-ack.json`, and `fire-timelines.json` document separately retained internal timing. The 499→500 offline contrast preserves 676, illustrating why a terminal-only pass cannot establish interior timing. Neither arbitrary PHASE durations nor peer-uncontrollable SPI CS timing is covered (`G5.01 coverage-holes.md:3–12`); label as deferred/limited rather than unreachable DUT behavior.
- **Wire/data/load coverage:** PEERSTART/STOP are parsed but not asserted (G4.04 :242, G5.01 :265); STRETCH is only peer-label membership, not required count/byte/ticks/END (:257–260/:283–286). READRX checks a byte prefix, not `len` (:228–241/:249–264); G5 CAP uses slices, so extra captures can escape (:242–248). STATUS decodes more fields than snapshots compare (:96–113, :150–165/:151–166), only selected frames assert state/image-valid, and RESPEND witnesses are not parsed. Add required event counts/order, exact successful READRX length and capture attribution, and test-specific STATUS snapshots of valid and accepted length at BEGIN/WRITE/COMMIT/clear/recovery. Compare retained wire and debug witnesses without silently treating either as exhaustive.

Existing offline controls: `G4.04 tb/selftest_check_g404.py:39–77` checks 3 retained clean cases and four mutations (READRX, PIN, RUNSTART, RESETMID); no need to rerun a simulator. This review adds four observation-level assertions and identifies checker corrections. It does not fulfill the separate G5.04 mutant-implementation/restore evidence or authorize a stage transition.
