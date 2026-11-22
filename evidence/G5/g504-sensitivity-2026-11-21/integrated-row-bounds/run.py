#!/usr/bin/env python3
"""Run directed bounds cases and legal controls on the hash-verified frozen top."""
from pathlib import Path
import subprocess,resource,sys,json,hashlib
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]
RTL=REPO/'evidence/G5/glasgow-c3-planning/spi-loopback/sim/rtl'
INV=REPO/'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def limits():resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
def main(root):
    root.mkdir(parents=True,exist_ok=False)
    frozen={f['name']:f['sha256'] for f in json.loads(INV.read_text())['sets']['rtl_and_reviewed_semantics']['files']}
    files=lambda:{p.name:sha(p) for p in sorted(RTL.iterdir()) if p.is_file()}
    assert len(frozen)==7 and files()==frozen
    summary={'bench_sha256':sha(HERE/'bounds_tb.sv'),'sources_sha256':frozen,'commands':[]}
    def run(cmd,cwd,log):
        with log.open('w') as f:r=subprocess.run(list(map(str,cmd)),cwd=cwd,stdout=f,stderr=subprocess.STDOUT,timeout=20,preexec_fn=limits)
        summary['commands'].append({'argv':list(map(str,cmd)),'cwd':str(cwd),'exit':r.returncode,'log_sha256':sha(log)});return r.returncode
    exe=root/'tb.vvp'; assert run(['iverilog','-g2012','-s','bounds_tb','-o',exe,HERE/'bounds_tb.sv',*[RTL/f for f in sorted(frozen)]],root,root/'compile.log')==0
    for c in (0,1,3,4,5):
        dest=root/str(c);dest.mkdir(); rc=run(['vvp',exe,'+CASE='+str(c)],dest,dest/'run.log');print(c,'native exit',rc,flush=True);assert rc==0
    exe.unlink(); assert files()==frozen
    (root/'provenance.json').write_text(json.dumps(summary,indent=2)+'\n')
    return subprocess.call([sys.executable,'-B',HERE/'check.py',root])
if __name__=='__main__':sys.exit(main(Path(sys.argv[1]).resolve()))
