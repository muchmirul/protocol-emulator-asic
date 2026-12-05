#!/usr/bin/env python3
"""DIAGNOSTIC (not the record) - 2026-12-05.

Measures the natural vvp wall time for the 14 G5.01 first-failure seeds
outside the 20 s project envelope (120 s safety timeout only), keeping the
512 MiB vmem limit and the shared non-blocking lock. Purpose: determine
whether attempt-1's 14x rc=124 is caused by the 20 s envelope being below
these scenarios' natural runtime, and capture the full-run verdicts/waveforms
under a clearly labeled directory. The attempt-1 record is NOT touched.
"""
import json, subprocess, sys, time, hashlib, shutil, datetime
from pathlib import Path

ROOT = Path('/home/dev/protocol-emulator-asic-qwen')
EV = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19'
REPRO = EV / 'g501-first-failure-repro-2026-12-04'
TB = EV / 'tb'
SCRATCH = Path('/tmp/g501-natmeas-20261205')
DIAGDIR = REPRO / 'natural-runtime-diagnostic-2026-12-05'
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
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()

rec = json.loads((REPRO/'recorded-fails.json').read_text())
out = {'started_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'seeds': []}
for seed in SEEDS:
    d = SCRATCH/seed
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    spec = json.loads((REPRO/'originals'/f'{seed}.json').read_text())
    spec = dict(spec); spec['vcd'] = str(d/'trace.vcd')
    (d/'scenario.json').write_text(json.dumps(spec, indent=1))
    gen.build(spec, d/'tb.sv')
    cmd = (f'cd {EV} && ( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 120 '
           f'iverilog -g2012 -s tb -o {d}/sim.vvp ' + ' '.join(RTL) + f' {d}/tb.sv ) 9>../native.lock 2>{d}/compile.stderr')
    rc_b = subprocess.run(cmd, shell=True, executable='/bin/bash').returncode
    t0 = time.monotonic()
    cmd = (f'cd {EV} && ( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 120 '
           f'/usr/bin/time -v vvp {d}/sim.vvp ) 9>../native.lock 1>{d}/native.log 2>{d}/time.stderr')
    rc_c = subprocess.run(cmd, shell=True, executable='/bin/bash').returncode
    wall = time.monotonic() - t0
    tstats = {}
    for line in (d/'time.stderr').read_text().splitlines():
        if line.startswith(('Maximum resident','Elapsed','User time','System time')):
            tstats[line.split('(')[0].strip().rstrip(':')] = line.split(':')[-1].strip()
    verdict = chk.check(spec, d)
    if rc_c != 0:
        verdict['errors'].append(f'simulator exited {rc_c}'); verdict['pass'] = False
    (d/'verdict.json').write_text(json.dumps(verdict, indent=1))
    r = rec.get(seed, {})
    new6 = verdict['errors'][:6]
    if r.get('errors') is not None:
        match = 'exact' if new6 == r['errors'] else ('paraphrase' if new6 and r['errors'] and new6[0]==r['errors'][0] else 'mismatch')
    else:
        match = 'no-record'
    row = {'seed': seed, 'compile_rc': rc_b, 'sim_rc': rc_c, 'wall_s': round(wall,3),
           'time_stats': tstats, 'verdict_pass': verdict['pass'], 'errors': verdict['errors'],
           'match_status': match, 'vcd_sha256': sha256(d/'trace.vcd') if (d/'trace.vcd').exists() else None,
           'vcd_bytes': (d/'trace.vcd').stat().st_size if (d/'trace.vcd').exists() else None}
    out['seeds'].append(row)
    print(f"{seed}: rc={rc_c} wall={wall:.2f}s rss={tstats.get('Maximum resident set size','?')} pass={verdict['pass']} match={match} nerr={len(verdict['errors'])}", flush=True)
out['finished_utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
DIAGDIR.mkdir(parents=True, exist_ok=True)
for seed in SEEDS:
    src = SCRATCH/seed; dst = DIAGDIR/seed
    if src.exists():
        if dst.exists(): shutil.rmtree(dst)
        shutil.copytree(src, dst)
(DIAGDIR/'diagnostic-summary.json').write_text(json.dumps(out, indent=1))
readme = """# Natural-runtime diagnostic (2026-12-05) - NOT an envelope-conforming attempt

Diagnostic measurement run, clearly separated from the attempt-1 record.
Purpose: attempt-1 (2026-12-05, envelope 20 s / 512 MiB) produced rc=124
(timeout) for all 14 seeds at exactly 20.00 s. This diagnostic re-measures the
same 14 original pre-fix scenarios on the same frozen B17 DUT with the 20 s
limit removed (120 s safety timeout only), keeping the 512 MiB vmem limit and
the shared non-blocking lock, to establish the natural vvp runtime and capture
the full-run verdicts and waveforms.

- Per-seed dir: scenario.json, tb.sv, sim.vvp, native.log, time.stderr (GNU
  time stats incl. max RSS), verdict.json (canonical tb/check_g501.py),
  trace.vcd (full waveform of the first-failure behavior).
- Envelope delta vs attempt-1: timeout 20 s -> 120 s (safety valve only).
  ulimit -v 524288 and flock -n evidence/G5/native.lock unchanged.
- The attempt-1 record (attempt-1/s1b-*/) is the record of the
  envelope-conforming first attempt and is not modified by this diagnostic.
"""
(DIAGDIR/'README.md').write_text(readme)
n = lambda k: sum(1 for s in out['seeds'] if s.get('match_status')==k)
print('MATCH TALLY:', {k: n(k) for k in ('exact','paraphrase','mismatch','no-record')})
print('all sim rc:', sorted(set(s['sim_rc'] for s in out['seeds'])))
