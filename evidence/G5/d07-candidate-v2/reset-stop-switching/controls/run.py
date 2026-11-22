#!/usr/bin/env python3
"""Replay three unchanged stopped-clock and STOP benches on local D07-v2."""
from pathlib import Path
import argparse, hashlib, json, resource, subprocess
here=Path(__file__).resolve().parent
repo=here.parents[4]
v1=repo/'evidence/G5/d07-candidate-v1'; v2=repo/'evidence/G5/d07-candidate-v2'; rtl=repo/'candidates/d07-v2/src'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def cap(): resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))
p=argparse.ArgumentParser();p.add_argument('output',type=Path);args=p.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
files=sorted(rtl.glob('*.sv'))+sorted(rtl.glob('*.v')); hashes={f.name:digest(f) for f in files}; assert len(hashes)==7 and hashes==json.loads((v2/'candidate-source-sha256.json').read_text()); benches=json.loads((v1/'run-artifacts.json').read_text())['final_benches']; result={'candidate':hashes,'benches':benches,'tests':{}}
for name,ref in [('reset_tb','reset-final-run.log'),('edge_tb','edge-final-run.log'),('stop_tb','stop_tb-run.log')]:
    bench=v1/(name+'.sv'); assert digest(bench)==benches[bench.name]; exe=out/(name+'.vvp'); record=result['tests'][name]={'commands':[],'reference':ref,'reference_sha256':digest(v1/ref)}
    for phase,cmd in [('compile',['iverilog','-g2012','-s',name,'-o',exe,bench,*files]),('run',['vvp',exe])]:
        log=out/(name+'-'+phase+'.log'); cmd=list(map(str,cmd));
        with log.open('wb') as f: proc=subprocess.run(['timeout','-s','KILL','20',*cmd],stdout=f,stderr=subprocess.STDOUT,cwd=out,preexec_fn=cap)
        record['commands'].append({'argv':cmd,'exit':proc.returncode,'log_sha256':digest(log)});(out/'results.json').write_text(json.dumps(result,indent=2)+'\n'); assert proc.returncode==0,log
    # Retain termination time while normalizing only the host-specific bench path.
    norm=lambda s:[line.split(name+'.sv:',1)[-1] if name+'.sv:' in line else line for line in s.splitlines()]; actual=norm(log.read_text());expected=norm((v1/ref).read_text()); record['same_transcript']=actual==expected
    (out/'results.json').write_text(json.dumps(result,indent=2)+'\n'); assert actual==expected,(name,actual,expected)
    exe.unlink(); print(name,'PASS, complete transcript matches v1',flush=True)
