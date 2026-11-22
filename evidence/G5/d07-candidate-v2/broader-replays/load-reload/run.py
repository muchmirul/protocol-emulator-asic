#!/usr/bin/env python3
"""Run the load/reload subset against the hashed v2 sources. Never overwrite evidence."""
import argparse, fcntl, hashlib, json, os, resource, signal, subprocess, tempfile, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
V1=Path('evidence/G5/d07-candidate-v1')
V2=Path('evidence/G5/d07-candidate-v2')
SOURCES=Path('candidates/d07-v2/src')

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path); parser.add_argument('output', type=Path)
    parser.add_argument('--lock', type=Path, required=True, help='shared native.lock; use same path across all workers')
    a=parser.parse_args(); repo=a.repo.resolve(); out=a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    old=repo/V1; hashes=json.loads((repo/V2/'candidate-source-sha256.json').read_text())
    srcs=[repo/SOURCES/name for name in hashes]; actual={p.name:digest(p) for p in srcs}
    if actual!=hashes or len(hashes)!=7: raise SystemExit('source hash mismatch; not the seven v2 inputs')
    def cases(n): return [(['+CASE='+str(i)],str(i)) for i in range(n)]
    tests=[(old/'image-buffer-boundaries/image_tb.sv',cases(4)),
           (old/'image-buffer-boundaries/write_tb.sv',[([], 'one-past')]),
           (old/'commit-priority/commit_tb.sv',cases(7)),
           (old/'rx-overflow-prefix/clean-recovery/clean_recovery_tb.sv',
            [(['+MODE=2','+CAP='+str(c)],str(c)) for c in (15,16)]),
           (HERE/'strict_image_tb.sv',cases(9)),
           (HERE/'fresh_tx_tb.sv',[(['+CAP='+str(c)],str(c)) for c in (15,16)])]
    report={'candidate':'ffe5f64e50abe89df5508f5fe8ece600c89cee1c','source_sha256':actual,
            'bench_sha256':{str(p.relative_to(repo)) if p not in (HERE/'strict_image_tb.sv', HERE/'fresh_tx_tb.sv', HERE/'wire_helpers.svh', Path(__file__).resolve()) else p.name:digest(p) for p in [*(b for b,c in tests),HERE/'wire_helpers.svh',Path(__file__).resolve()]},
            'limits':{'seconds':20,'RLIMIT_AS_bytes':512*1024**2,'lock':str(a.lock.resolve())},'runs':{}}
    def limit(): resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2))
    def record(label,argv,lock,tmp):
        args=list(map(str,argv)); log=out/(label+'.log')
        with log.open('wb') as f:
            fcntl.flock(lock,fcntl.LOCK_EX)
            try:
                child=subprocess.Popen(args,cwd=tmp,env={**os.environ,'TMPDIR':str(tmp)},stdout=f,stderr=subprocess.STDOUT,
                    preexec_fn=limit,start_new_session=True)
                try: rc=child.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid,signal.SIGKILL);child.wait();rc=124
            finally: fcntl.flock(lock,fcntl.LOCK_UN)
        report['runs'][label]={'argv':args,'exit':rc,'log_sha256':digest(log)}
        (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
        print(label,rc,flush=True);return rc
    with a.lock.open('a') as lock, tempfile.TemporaryDirectory(dir=out) as tmpdir:
        tmp=Path(tmpdir)
        for bench,trials in tests:
            exe=tmp/(bench.stem+'.vvp')
            if not record(bench.stem+'-compile',['iverilog','-g2012','-I',HERE,'-s',bench.stem,'-o',exe,bench,*srcs],lock,tmp):
                for args,name in trials: record(bench.stem+'-'+name,['vvp',exe,*args],lock,tmp)
    return int(any(r['exit'] for r in report['runs'].values()))
if __name__=='__main__': sys.exit(main())
