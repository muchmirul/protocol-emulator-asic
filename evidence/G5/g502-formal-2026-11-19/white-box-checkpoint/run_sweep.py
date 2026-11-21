#!/usr/bin/env python3
"""G5.02 full formal sweep (detached). Safety: per-label BMC bounds 10/20/50 + k-induction 1.
Cover: per cva_* label BMC bounds 10/20/50 on the cover-assert variant (cex = reachable)."""
import json, subprocess, time, os
from pathlib import Path
EV = Path('/home/dev/protocol-emulator-asic-qwen/evidence/G5/g502-formal-2026-11-19')
PY = '/home/dev/.local/share/g502-formal/venv/bin/python'
BMAIN, PCOV = EV/'flow/design_fml.btor', EV/'properties_fml.sv'
BCOV, PCOVV = EV/'flow/design_fml_cov.btor', EV/'properties_fml_cov.sv'
LOG = EV/'white-box-checkpoint/sweep-logs'; LOG.mkdir(exist_ok=True)
LABELS = ['ab1','ab2','ab3','ab4','ab5','ao1','ao2','ao3','as1','as2','as3','as4','av1','av2','av3','sp1','sp2','sp3']
COVS = ['cva_valid','cva_bounds','cva_oe','cva_state','cva_state2','cva_state3','cva_stop','cva_watch']
BOUNDS = [10, 20, 50]
TIMEOUT = 1800000
def run(btor, props, out, bound, label, timeout=TIMEOUT):
    out.mkdir(parents=True, exist_ok=True)
    jf0 = out / (f'bmc-{bound}-{label}.json' if label else f'bmc-{bound}.json')
    if jf0.exists():
        try:
            j = json.loads(jf0.read_text())
            if j.get('status') in ('pass','cex','unknown-timeout'):
                return j
        except Exception:
            pass
    cmd = [PY, '-B', str(EV/'flow/formal_engine.py'), str(btor), str(props), str(out), str(bound), '1', str(timeout), 'bmc', label]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout/1000 + 120)
    dur = round(time.time() - t0, 1)
    jf = out / (f'bmc-{bound}-{label}.json' if label else f'bmc-{bound}.json')
    try:
        j = json.loads(jf.read_text())
    except Exception:
        j = {'status': 'engine-error', 'stderr': p.stderr[-800:]}
    j['wall_sec'] = dur
    jf.write_text(json.dumps(j, indent=1, default=str))
    return j
def main():
    results = {'safety': {}, 'cover': {}}
    for lb in LABELS:
        row = {}
        for b in BOUNDS:
            out = LOG / f'safety-{lb}-b{b}'
            j = run(BMAIN, PCOV, out, b, lb)
            row[f'b{b}'] = {'status': j.get('status'), 'frame': j.get('violation_at_frame'), 'sec': j.get('sec')}
            (LOG/f'progress.json').write_text(json.dumps(results, indent=1, default=str))
            if j.get('status') == 'cex':
                break  # first failing bound is the certificate; stop climbing
        results['safety'][lb] = row
    # k-induction on all bads
    out = LOG/'safety-ind'
    cmd = [PY, '-B', str(EV/'flow/formal_engine.py'), str(BMAIN), str(PCOV), str(out), '10', '1', str(TIMEOUT), 'ind']
    t0 = time.time(); subprocess.run(cmd, capture_output=True, text=True)
    ij = json.loads((out/'ind-all.json').read_text()) if (out/'ind-all.json').exists() else {'status':'missing'}
    results['induction'] = {'status': ij.get('status'), 'sec': ij.get('sec'), 'wall_sec': round(time.time()-t0,1)}
    (LOG/'progress.json').write_text(json.dumps(results, indent=1, default=str))
    for cv in COVS:
        row = {}
        for b in BOUNDS:
            out = LOG / f'cover-{cv}-b{b}'
            j = run(BCOV, PCOVV, out, b, cv)
            # cex = cover reachable; pass = not reached within bound
            row[f'b{b}'] = {'reachable': j.get('status') == 'cex', 'frame': j.get('violation_at_frame'), 'status': j.get('status'), 'sec': j.get('sec')}
            if j.get('status') == 'cex':
                break
        results['cover'][cv] = row
        (LOG/'progress.json').write_text(json.dumps(results, indent=1, default=str))
    (LOG/'results.json').write_text(json.dumps(results, indent=1, default=str))
    print('SWEEP DONE', flush=True)
main()
