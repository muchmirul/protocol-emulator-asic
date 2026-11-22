#!/usr/bin/env python3
"""Replay the 6 archived G4.04 benches. No checkout writes. See README.md."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import time

HERE = Path(__file__).resolve().parent
CASES = 's1-forward-sweep s2-reverse-sweep s3-full-baseline s4-invalid-requests s5-interrupted-loads s6-busy-run'.split()
COMMIT = 'ffe5f64e50abe89df5508f5fe8ece600c89cee1c'
ARCHIVE = Path('evidence/G4/g404-switching-2026-11-17')
V1 = Path('evidence/G5/d07-candidate-v1')
V2 = Path('evidence/G5/d07-candidate-v2')
SRC = Path('candidates/d07-v2/src')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def dump(p, obj):
    p.write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')

def need(test, msg):
    if not test:
        raise ValueError(msg)

def run_case(repo, out, n):
    # Already under flock, one 20 s timeout (compile + sim), 512 MiB hard/soft AS.
    spec = json.loads((repo/ARCHIVE/'out'/n/'scenario.json').read_text())
    tb = (repo/ARCHIVE/'out'/n/'tb.sv').read_text()
    tb, count = re.subn(r'^ *\$dumpfile\([^\n]+\$dumpvars\([^\n]+;\n','',tb,flags=re.M)
    need(count==1, 'unexpected dump lines')
    # Print the two received checksum bytes and opcode alongside archived FRAME.
    tb, count = re.subn(r'^( +)(\$display\("FRAME (\d+) )', r'\1$display("WIRE \3 opcode=%02x crc_lo=%02x crc_hi=%02x", rb0, byt2, byt3);\n\1\2', tb, flags=re.M)
    need(count==sum(it['type']=='frame' for it in spec['items']), 'print count')
    (out/'tb.sv').write_text(tb)
    rtl = sorted(repo/SRC/f for f in json.loads((repo/V2/'candidate-source-sha256.json').read_text()))
    env = dict(os.environ, TMPDIR=str(out))
    commands = []
    for log, args in [('compile.log',['iverilog','-g2012','-s','tb','-o','sim.vvp','tb.sv',*map(str,rtl)]),('native.log',['vvp','sim.vvp'])]:
        start = time.monotonic()
        with (out/log).open('wb') as f:
            ret = sp.run(args,cwd=out,env=env,stdout=f,stderr=sp.STDOUT).returncode
        commands.append(dict(args=args,rc=ret,seconds=round(time.monotonic()-start,4),log=log,sha256=sha(out/log)))
        dump(out/'native-jobs.json',dict(bench_sha256=sha(out/'tb.sv'),jobs=commands))
        if ret:
            sys.exit(ret)
    (out/'tb.sv').unlink(); (out/'sim.vvp').unlink()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('repo',type=Path); ap.add_argument('out',type=Path)
    ap.add_argument('--lock',type=Path,required=True,help='common host-wide lock path shared by all replay workers')
    ap.add_argument('--native-case',choices=CASES,help=argparse.SUPPRESS)
    a=ap.parse_args(); repo=a.repo.resolve(); out=a.out.resolve(); lock=a.lock.resolve()
    if a.native_case:
        return run_case(repo,out,a.native_case)
    # Pin the legacy stimuli/checker/logs and candidate bytes, not the checkout HEAD.
    pins=json.loads((HERE/'inputs.json').read_text())
    for rel,h in pins.items(): need(sha(repo/rel)==h, f'input SHA256: {rel}')
    for name,h in json.loads((repo/V2/'candidate-source-sha256.json').read_text()).items():
        p=SRC/name
        committed=sp.check_output(['git','-C',str(repo),'show',f'{COMMIT}:{p}'])
        need(hashlib.sha256(committed).hexdigest()==h==sha(repo/p), f'candidate at {COMMIT}: {p}')
    out.mkdir(parents=True,exist_ok=False)
    versions={}
    for t in ['iverilog','vvp','flock','prlimit','timeout']:
        ver=sp.run([t,'-V' if t in ('iverilog','vvp') else '--version'],stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
        versions[t]=dict(path=shutil.which(t),version=ver.stdout.splitlines()[0])
    dump(out/'environment.json',dict(commit=COMMIT,source_hashes=json.loads((repo/V2/'candidate-source-sha256.json').read_text()),tools=versions,python=sys.version,lock=str(lock),limits='20s wall and 512MiB address space per compile+simulation pair; serial; exclusive flock'))
    jobs=[]
    for n in CASES:
        d=out/n; d.mkdir()
        # Timeout begins *after* acquiring the shared lock; budget includes compile and simulate.
        cmd=['flock','--exclusive',str(lock),'timeout','--signal=KILL','20s','prlimit','--as=536870912:536870912','--',sys.executable,'-B',str(HERE/'replay.py'),str(repo),str(d),'--lock',str(lock),'--native-case',n]
        ret=sp.run(cmd).returncode; jobs.append(dict(case=n,args=cmd,rc=ret));dump(out/'jobs.json',jobs)
        if ret: sys.exit(f'{n} native rc {ret}')
        check=[sys.executable,'-B',str(repo/ARCHIVE/'tb/check_g404.py'),str(repo/ARCHIVE/'out'/n/'scenario.json'),str(d)]
        with (d/'check.log').open('wb') as f:
            sp.run(check,cwd=d,check=True,stdout=f,stderr=sp.STDOUT)
    sp.run([sys.executable,'-B',str(HERE/'audit.py'),str(repo),str(out)],check=True)

if __name__=='__main__': main()
