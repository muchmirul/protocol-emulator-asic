#!/usr/bin/env python3
"""G5.02 sweep v2: multi-label BMC escalation (b10, b20), k-induction, cover reachability.
Single-process-per-run (subprocess), resumable, memory-guarded. Bound 50 is NOT run:
a single-process b50 UNSAT run is OOM-killed on this 15 GB host after ~18 min
(evidence: sweep-logs/safety-ab1-b50/bmc-50-ab1.json, wall 1084.1 s, SIGKILL)."""
import json, subprocess, time, os
from pathlib import Path
EV = Path('/home/dev/protocol-emulator-asic-qwen/evidence/G5/g502-formal-2026-11-19')
PY = '/home/dev/.local/share/g502-formal/venv/bin/python'
BMAIN, PMAIN = EV/'flow/design_fml.btor', EV/'properties_fml.sv'
BCOV, PCOV = EV/'flow/design_fml_cov.btor', EV/'properties_fml_cov.sv'
LOG = EV/'white-box-checkpoint/sweep2'; LOG.mkdir(exist_ok=True)
ALL18 = 'ab1,ab2,ab3,ab4,ab5,ao1,ao2,ao3,as1,as2,as3,as4,av1,av2,av3,sp1,sp2,sp3'
COVS = ['cva_valid','cva_bounds','cva_oe','cva_state','cva_state2','cva_state3','cva_stop','cva_watch']
def mem_avail_gb():
    for l in Path('/proc/meminfo').read_text().splitlines():
        if l.startswith('MemAvailable:'):
            return int(l.split()[1]) / 1048576.0
    return 99.0
def wait_mem(need=3.0, tries=30):
    for _ in range(tries):
        if mem_avail_gb() >= need:
            return True
        time.sleep(60)
    return False
def run(tag, btor, props, bound, labelarg, timeout_s):
    out = LOG / tag
    out.mkdir(parents=True, exist_ok=True)
    jf = out / (f'bmc-{bound}-{labelarg.replace(",", "+")}.json' if labelarg else f'bmc-{bound}.json')
    if jf.exists():
        try:
            j = json.loads(jf.read_text())
            if j.get('status') in ('pass','cex','unknown-timeout'):
                return j
        except Exception:
            pass
    if not wait_mem(3.0):
        j = {'status': 'aborted-memory', 'bound': bound}
        jf.write_text(json.dumps(j, indent=1))
        return j
    cmd = [PY, '-B', str(EV/'flow/formal_engine.py'), str(btor), str(props), str(out),
           str(bound), '1', str(int(timeout_s*1000)), 'bmc', labelarg] if labelarg else \
          [PY, '-B', str(EV/'flow/formal_engine.py'), str(btor), str(props), str(out),
           str(bound), '1', str(int(timeout_s*1000)), 'bmc']
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s + 300)
    dur = round(time.time() - t0, 1)
    try:
        j = json.loads(jf.read_text())
    except Exception:
        j = {'status': 'engine-error', 'exit': p.returncode, 'stderr': p.stderr[-800:]}
    j['wall_sec'] = dur
    jf.write_text(json.dumps(j, indent=1, default=str))
    return j
def save(results):
    (LOG/'progress.json').write_text(json.dumps(results, indent=1, default=str))
def main():
    results = {'safety_b10': {}, 'safety_b20': {}, 'safety_b50': {'note': 'not run: b50 UNSAT OOMs on this host (evidence safety-ab1-b50, wall 1084s SIGKILL)', 'verdicts': {}}, 'induction': {}, 'cover': {}}
    # ---- S1: all-bads b10
    j = run('S1-all-b10', BMAIN, PMAIN, 10, None, 600)
    results['safety_b10']['all'] = {'status': j['status'], 'violated': j.get('violated'), 'frame': j.get('violation_at_frame'), 'sec': j.get('sec')}
    save(results)
    if j['status'] == 'pass':
        for lb in ALL18.split(','):
            results['safety_b10'][lb] = {'status': 'pass', 'via': 'all-bads-unsat'}
        remaining = ALL18.split(',')
    else:
        remaining = []
        for lb in ALL18.split(','):
            jl = run(f'S2-{lb}-b10', BMAIN, PMAIN, 10, lb, 300)
            results['safety_b10'][lb] = {'status': jl['status'], 'frame': jl.get('violation_at_frame'), 'sec': jl.get('sec')}
            if jl['status'] != 'cex':
                remaining.append(lb)
            save(results)
    # ---- S3: b20 on remaining (multi-label)
    if remaining:
        j = run('S3-remaining-b20', BMAIN, PMAIN, 20, ','.join(remaining), 1800)
        results['safety_b20']['remaining_all'] = {'status': j['status'], 'violated': j.get('violated'), 'frame': j.get('violation_at_frame'), 'sec': j.get('sec'), 'n_labels': len(remaining)}
        save(results)
        if j['status'] == 'pass':
            for lb in remaining:
                results['safety_b20'][lb] = {'status': 'pass', 'via': 'remaining-unsat'}
        elif j['status'] == 'cex':
            for lb in remaining:
                jl = run(f'S4-{lb}-b20', BMAIN, PMAIN, 20, lb, 900)
                results['safety_b20'][lb] = {'status': jl['status'], 'frame': jl.get('violation_at_frame'), 'sec': jl.get('sec')}
                save(results)
        else:
            for lb in remaining:
                results['safety_b20'][lb] = {'status': j['status'], 'note': 'multi-label run did not terminate decisively'}
    # ---- S5: b50 verdicts (no runs)
    for lb, row in results['safety_b10'].items():
        if lb == 'all':
            continue
        if row.get('status') == 'cex':
            results['safety_b50']['verdicts'][lb] = 'cex (certificate within bound 10; bound-50 run infeasible, same trace is valid at 50)'
        else:
            r20 = results['safety_b20'].get(lb, {})
            if r20.get('status') == 'pass':
                results['safety_b50']['verdicts'][lb] = 'pass at bound 20; bound-50 UNSAT infeasible on this host (no bound-50 claim)'
            else:
                results['safety_b50']['verdicts'][lb] = 'unknown (bound-50 run infeasible on this host)'
    save(results)
    # ---- S6: k-induction
    out = LOG/'S6-ind'
    out.mkdir(parents=True, exist_ok=True)
    jf = out/'ind-all.json'
    if not (jf.exists() and json.loads(jf.read_text()).get('status') not in ('engine-error',)):
        cmd = [PY, '-B', str(EV/'flow/formal_engine.py'), str(BMAIN), str(PMAIN), str(out), '10', '1', '1800000', 'ind']
        t0 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=2100)
        try:
            j = json.loads(jf.read_text())
        except Exception:
            j = {'status': 'engine-error', 'exit': p.returncode, 'stderr': p.stderr[-800:]}
        j['wall_sec'] = round(time.time()-t0, 1)
        jf.write_text(json.dumps(j, indent=1, default=str))
    results['induction'] = json.loads(jf.read_text())
    save(results)
    # ---- C: cover reachability on cov variant
    for cv in COVS:
        row = {}
        jc = run(f'C-{cv}-b10', BCOV, PCOV, 10, cv, 300)
        row['b10'] = {'reachable': jc['status'] == 'cex', 'status': jc['status'], 'frame': jc.get('violation_at_frame')}
        if jc['status'] == 'cex':
            row['verdict'] = 'reachable (bound <= 10)'
        else:
            jc2 = run(f'C-{cv}-b20', BCOV, PCOV, 20, cv, 900)
            row['b20'] = {'reachable': jc2['status'] == 'cex', 'status': jc2['status'], 'frame': jc2.get('violation_at_frame')}
            row['verdict'] = 'reachable (bound <= 20)' if jc2['status'] == 'cex' else f'not reached within bound 20 ({jc2["status"]}); bound-50 not run (infeasible)'
        results['cover'][cv] = row
        save(results)
    (LOG/'results.json').write_text(json.dumps(results, indent=1, default=str))
    print('SWEEP2 DONE', flush=True)
main()
