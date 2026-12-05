#!/usr/bin/env python3
"""G5.01 first-failure reproduction batch driver (attempt-1), 2026-12-04.

Owner-authorized controlled reproduction of the 14 first-sweep FAIL records
(2026-11-19). Original pre-fix scenarios (git 137f1d7, SHA-verified) are re-run
on the frozen B17 DUT. tb/run_g501.py does not enforce project limits, so its
exact two native command lines are driven externally under the 20 s / 512 MiB
envelope with the shared non-blocking lock (flock -n), per the approved smoke
pattern (smoke-2026-12-04/attempt-1/envelope.json; lock = evidence/G5/native.lock).

Phases per seed:
  A (pure python): gen_tb_g501.build -> OUTDIR/{scenario.json,tb.sv}
  B (native):      iverilog -g2012 -s tb ... under flock+ulimit+timeout
  C (native):      vvp OUTDIR/sim.vvp under flock+ulimit+timeout
  D (pure python): check_g501.check -> OUTDIR/verdict.json
First attempt per seed is the record: no retries (lock-busy rc=75 excepted,
bounded to 120 s per phase). Limit-exceeded (rc 124/137/OOM) seeds are
recorded, not retried.
"""
import json, subprocess, sys, time, hashlib, datetime
from pathlib import Path

ROOT = Path('/home/dev/protocol-emulator-asic-qwen')
EV = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19'
REPRO = EV / 'g501-first-failure-repro-2026-12-04'
TB = EV / 'tb'
LOCK_FROM_EV = '../native.lock'  # evidence/G5/native.lock, relative to cd <ev>

sys.path.insert(0, str(TB))
import gen_tb_g501 as gen
import check_g501 as chk

SEEDS = ['s1b-20261221','s1b-20261222','s1b-20261224','s1b-20261225',
         's1b-20261226','s1b-20261228','s1b-20261231','s1b-20261233',
         's1b-20261234','s1b-20261236','s1b-20261238','s1b-20261239',
         's1b-20261240','s1b-20261241']
RTL = ['rtl/g303_nibble_host.sv','rtl/dut/g2_c128.sv','rtl/dut/g2_record_fetch.sv',
       'rtl/dut/g2_ac_serial_payload.sv','rtl/dut/g2_ac_pins.sv','rtl/dut/g2_ac_scalar_decode.sv']

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()

def tool_versions():
    iv = subprocess.run(['iverilog','-V'], capture_output=True, text=True).stdout.splitlines()[0]
    vp = subprocess.run(['which','vvp'], capture_output=True, text=True).stdout.strip()
    vpv = subprocess.run(['vvp','-V'], capture_output=True, text=True).stderr.splitlines()[0]
    return {'iverilog': iv, 'vvp_path': vp, 'vvp_version': vpv}

def run_native(phase, outdir, body, err_redir):
    """One native invocation under the envelope. Returns (rc, wall_s, attempts).
    rc=75 (lock busy) -> wait 5 s, retry, bounded to 120 s total for the phase."""
    cmd = (f'cd {EV} && ( flock -n 9 || exit 75; ulimit -v 524288; '
           f'timeout -k 5 20 {body} ) 9>{LOCK_FROM_EV} {err_redir}')
    t0 = time.monotonic(); deadline = t0 + 120.0; attempts = 0
    while True:
        r = subprocess.run(cmd, shell=True, executable='/bin/bash')
        rc = r.returncode; attempts += 1
        if rc != 75:
            return rc, time.monotonic() - t0, attempts
        if time.monotonic() + 5 > deadline:
            return rc, time.monotonic() - t0, attempts  # 120 s exhausted, still lock-busy
        print(f'  [{phase}] lock busy (75), wait 5 s (attempt {attempts})', flush=True)
        time.sleep(5)

def classify(rc, err_text):
    if rc == 124: return 'limit-exceeded (timeout 20 s)'
    if rc == 137: return 'limit-exceeded (SIGKILL)'
    low = err_text.lower()
    if any(k in low for k in ('cannot allocate memory','memory allocation failed',
                              'out of memory','bad allocation')):
        return 'limit-exceeded (OOM)'
    if rc == 75: return 'lock-busy (120 s exhausted)'
    if rc == 0: return 'ok'
    return f'failed (rc={rc})'

def main():
    ext = json.loads((REPRO/'extraction-verify.json').read_text())
    rec = json.loads((REPRO/'recorded-fails.json').read_text())
    results = {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
               'tools': tool_versions(), 'seeds': []}
    for seed in SEEDS:
        e = ext['extraction'][seed]
        outdir = REPRO/'attempt-1'/seed
        row = {'seed': seed, 'outdir': str(outdir),
               'original_scenario_sha256': e['actual_sha'],
               'sha_verified': bool(e['match'])}
        print(f'== {seed} (sha {"OK" if e["match"] else "MISMATCH"})', flush=True)
        if not e['match']:
            row['status'] = 'extraction-sha-mismatch (stopped per task rule)'; results['seeds'].append(row); continue
        # ---- Phase A (pure python)
        try:
            outdir.mkdir(parents=True, exist_ok=True)
            spec = json.loads((REPRO/'originals'/f'{seed}.json').read_text())
            spec = dict(spec)
            spec['vcd'] = str(outdir/'trace.vcd')
            (outdir/'scenario.json').write_text(json.dumps(spec, indent=1))
            gen.build(spec, outdir/'tb.sv')
            row['phaseA'] = 'ok'
        except Exception as ex:
            row['phaseA'] = f'error: {ex}'; row['status'] = 'phaseA-error'
            results['seeds'].append(row); print('  phaseA ERROR', ex, flush=True); continue
        # ---- Phase B (compile)
        body_b = ('iverilog -g2012 -s tb -o ' + str(outdir/'sim.vvp') + ' '
                  + ' '.join(RTL) + ' ' + str(outdir/'tb.sv'))
        rc_b, wall_b, att_b = run_native('B', outdir, body_b, f'2>{outdir}/compile.stderr')
        err_b = (outdir/'compile.stderr').read_text() if (outdir/'compile.stderr').exists() else ''
        row['phaseB'] = {'rc': rc_b, 'wall_s': round(wall_b,3), 'attempts': att_b,
                         'status': classify(rc_b, err_b),
                         'stderr_tail': err_b.strip()[-400:] if err_b.strip() else ''}
        print(f'  B: rc={rc_b} wall={wall_b:.2f}s {row["phaseB"]["status"]}', flush=True)
        if rc_b != 0:
            row['status'] = row['phaseB']['status']; results['seeds'].append(row); continue
        # ---- Phase C (sim)
        rc_c, wall_c, att_c = run_native('C', outdir, f'vvp {outdir}/sim.vvp',
                                         f'1>{outdir}/native.log 2>{outdir}/native.stderr')
        err_c = (outdir/'native.stderr').read_text() if (outdir/'native.stderr').exists() else ''
        row['phaseC'] = {'rc': rc_c, 'wall_s': round(wall_c,3), 'attempts': att_c,
                         'status': classify(rc_c, err_c),
                         'stderr_tail': err_c.strip()[-400:] if err_c.strip() else ''}
        print(f'  C: rc={rc_c} wall={wall_c:.2f}s {row["phaseC"]["status"]}', flush=True)
        # ---- Phase D (pure python)
        try:
            verdict = chk.check(spec, outdir)
            if rc_c != 0:
                verdict['errors'].append(f'simulator exited {rc_c}')
                verdict['pass'] = False
            (outdir/'verdict.json').write_text(json.dumps(verdict, indent=1))
            row['verdict_pass'] = verdict['pass']
            row['verdict_errors'] = verdict['errors']
        except Exception as ex:
            row['phaseD'] = f'error: {ex}'; row['status'] = 'phaseD-error'
            results['seeds'].append(row); print('  phaseD ERROR', ex, flush=True); continue
        # ---- trace.vcd pin data
        vcd = outdir/'trace.vcd'
        if vcd.exists():
            row['trace_vcd'] = {'sha256': sha256(vcd), 'bytes': vcd.stat().st_size}
        else:
            row['trace_vcd'] = None
        # ---- comparison vs recorded first failure
        r = rec.get(seed)
        new6 = verdict['errors'][:6]
        if r and r['errors'] is not None:
            if new6 == r['errors']:
                row['match_status'] = 'exact'
            elif new6 and r['errors'] and new6[0] == r['errors'][0]:
                row['match_status'] = 'paraphrase'
            else:
                row['match_status'] = 'mismatch'
        else:
            row['match_status'] = 'no-record'
        row['recorded_line'] = r['line'] if r else None
        if 'status' not in row:
            row['status'] = ('limit-exceeded' if any(row.get(ph,{}).get('status','').startswith('limit-exceeded')
                             for ph in ('phaseB','phaseC'))
                             else ('pass-UNEXPECTED' if verdict['pass'] else 'fail-as-expected'))
        print(f'  D: pass={verdict["pass"]} match={row["match_status"]} nerr={len(verdict["errors"])}', flush=True)
        results['seeds'].append(row)
    results['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    (REPRO/'batch-summary.json').write_text(json.dumps(results, indent=1))
    n = lambda k: sum(1 for s in results['seeds'] if s.get('status')==k)
    print('SUMMARY:', {k: n(k) for k in ('fail-as-expected','pass-UNEXPECTED','limit-exceeded',
          'lock-busy (120 s exhausted)','extraction-sha-mismatch','phaseA-error','phaseD-error')})
    print('MATCH TALLY:', {k: sum(1 for s in results['seeds'] if s.get('match_status')==k)
          for k in ('exact','paraphrase','mismatch','no-record')})

if __name__ == '__main__':
    main()
