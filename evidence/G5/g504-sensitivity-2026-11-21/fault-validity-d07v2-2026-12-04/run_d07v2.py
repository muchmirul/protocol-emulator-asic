#!/usr/bin/env python3
"""Run the same 5 directed bounds cases + oracle on the D07-v2 candidate (candidate-only validation).

Same bench (bounds_tb.sv) and same independent checker (check.py) as the frozen-B17
run in ../ (integrated-row-bounds); only the source list changes to
candidates/d07-v2/src (7 hash-verified files, candidate ffe5f64 — no install, no re-freeze).
Envelope: 20 s / 512 MiB per native invocation (RLIMIT_AS + timeout) + shared nonblocking
evidence/G5/native.lock per invocation (flock LOCK_NB, bounded retry).
"""
from pathlib import Path
import subprocess, resource, sys, json, hashlib, time, fcntl, os
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RTL = REPO / 'candidates/d07-v2/src'
IRB = REPO / 'evidence/G5/g504-sensitivity-2026-11-21/integrated-row-bounds'
CTRL = REPO / 'evidence/G5/d07-candidate-v2/reset-stop-switching/controls/captures/results.json'
LOCK = REPO / 'evidence/G5/native.lock'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def limits(): resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
def main(root):
    root.mkdir(parents=True, exist_ok=False)
    expected = json.loads(CTRL.read_text())['candidate']
    files = {p.name: sha(p) for p in sorted(RTL.iterdir()) if p.is_file()}
    assert files == expected, 'candidate source hash mismatch'
    summary = {'bench_sha256': sha(IRB / 'bounds_tb.sv'), 'sources_sha256': files, 'commands': []}
    def run(cmd, cwd, log):
        t0 = time.monotonic()
        with LOCK.open('a+') as lk:
            while True:
                try:
                    fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); break
                except OSError:
                    time.sleep(5)
                    assert time.monotonic() - t0 < 120, 'lock busy >120s'
            r = subprocess.run(list(map(str, cmd)), cwd=cwd, stdout=log.open('w'),
                               stderr=subprocess.STDOUT, timeout=20, preexec_fn=limits)
        summary['commands'].append({'argv': list(map(str, cmd)), 'cwd': str(cwd), 'exit': r.returncode, 'log_sha256': sha(log)})
        return r.returncode
    exe = root / 'tb.vvp'
    assert run(['iverilog', '-g2012', '-s', 'bounds_tb', '-o', exe, IRB / 'bounds_tb.sv', *[RTL / f for f in sorted(expected)]], root, root / 'compile.log') == 0
    for c in (0, 1, 3, 4, 5):
        dest = root / str(c); dest.mkdir()
        rc = run(['vvp', exe, '+CASE=' + str(c)], dest, dest / 'run.log')
        print(c, 'native exit', rc, flush=True)
        assert rc == 0
    exe.unlink()
    assert files == expected
    (root / 'provenance.json').write_text(json.dumps(summary, indent=2) + '\n')
    rc1 = subprocess.call([sys.executable, '-B', str(IRB / 'check.py'), str(root)])
    print('check (safety observations) rc:', rc1, flush=True)
    rc2 = subprocess.call([sys.executable, '-B', str(IRB / 'check.py'), str(root), '--require-invalidate'])
    print('check (--require-invalidate) rc:', rc2, flush=True)
    return (0 if rc1 == 0 else 1)
if __name__ == '__main__': sys.exit(main(Path(sys.argv[1]).resolve()))
