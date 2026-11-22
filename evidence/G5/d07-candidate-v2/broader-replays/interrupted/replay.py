#!/usr/bin/env python3
"""Re-run the six interrupted-command fixtures using only pinned Git objects."""
import argparse, binascii, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

REV = 'ffe5f64e50abe89df5508f5fe8ece600c89cee1c'
G5 = 'evidence/G5/'
V1 = G5+'d07-candidate-v1/g501-reset-stop/'
V2 = G5+'d07-candidate-v2/'
ARCH = G5+'g501-adversarial-seeded-2026-11-19/'
CASES = ['h1-midload','h1-spi-midrun','h1-uart-midrun','h1-i2c-midrun','h5-afterstop','post-start']

def require(condition, message):
    if not condition: raise ValueError(message)

def sha(b): return hashlib.sha256(b).hexdigest()
def save(p, obj): p.write_text(json.dumps(obj, indent=2)+'\n')
def crc(b): return binascii.crc_hqx(b, 0xffff).to_bytes(2, 'little')

def trace_bench(s, post):
    # Add displays only to the bench's existing transfer tasks. No new events/delays.
    if post:
        pairs = [('    @(posedge clk); #1; hv=0;', '    $display("REQ_N %x",n);\n'),
                 ('    @(posedge clk); #1; rr=0;', '    $display("RSP_N %x",n);\n'),
                 ('    #1; rr=0;', '    $display("RSP_N %x",uo[3:0]);\n')]
    else:
        pairs = [('  @(posedge clk); hvalid=0;', '  $display("REQ_N %x",hnib);\n'),
                 ('  rbyte_out={hi,lo};', '  $display("RSP_N %x",lo); $display("RSP_N %x",hi);\n')]
    for anchor, insertion in pairs:
        require(s.count(anchor) == 1, 'unknown bench shape: '+anchor)
        s=s.replace(anchor,insertion+anchor)
    return s

def audit_wire(path, expected, decoded):
    # Reassemble the complete nibble stream. Require one request followed by one reply,
    # exact scenario bytes, response opcode, full byte length, both little-endian CRCs.
    events=[]
    for s in path.read_text().splitlines():
        if s.startswith(('REQ_N ', 'RSP_N ')):
            m=re.fullmatch(r'(REQ|RSP)_N ([0-9a-f])',s)
            require(m is not None,'unknown nibble: '+s)
            events.append((m[1],int(m[2],16)))
    pos=0; records=[]
    for i,(op,payload) in enumerate(expected):
        pair={}
        for channel in ('REQ','RSP'):
            n=[]
            while pos<len(events) and events[pos][0]==channel:
                n.append(events[pos][1]);pos+=1
            require(n and len(n)%2==0, f'{channel} frame {i} nibble count')
            wire=bytes(a+(b<<4) for a,b in zip(n[::2],n[1::2])); hdr=2 if channel=='REQ' else 3
            require(len(wire)>=hdr+2 and len(wire)==hdr+wire[1]+2, f'{channel} frame {i} wire length')
            require(wire[:1]==bytes([op if channel=='REQ' else op|128]), f'{channel} frame {i} opcode')
            require(crc(wire[:-2])==wire[-2:], f'{channel} frame {i} CRC')
            if channel=='REQ': require(wire[2:-2]==bytes(payload),f'{channel} frame {i} payload')
            pair[channel]=wire.hex()
        records.append(pair)
    require(pos==len(events),'extra wire events')
    save(decoded, records)
    return len(records)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--lock',type=Path,required=True,help='shared flock lockfile (all native jobs)')
    a=ap.parse_args(); repo=a.repo.resolve(); work=a.out.resolve(); lock=a.lock.resolve()
    work.mkdir(parents=True,exist_ok=False);os.chdir(work);(work/'tmp').mkdir()
    env=dict(os.environ,TMPDIR=str(work/'tmp'),PYTHONDONTWRITEBYTECODE='1')
    summary={'revision':REV,'overall_pass':False,'timeout_s':20,'RLIMIT_AS_bytes':536870912,
             'lock':str(lock),'input_sha256':{},'derived_sha256':{},'commands':[],'cases':{}}
    def load(path,want=None):
        b=subprocess.check_output(['git','-C',str(repo),'show',REV+':'+path],env=env)
        h=sha(b)
        require(want is None or h==want,'hash mismatch '+path); summary['input_sha256'][path]=h; return b
    def run(cmd,log):
        argv=['flock','-x',str(lock),'prlimit','--as=536870912:536870912','--','timeout','-s','KILL','20s',*map(str,cmd)]
        t=time.monotonic()
        with Path(log).open('wb') as fp: rc=subprocess.run(argv,stdout=fp,stderr=subprocess.STDOUT,env=env).returncode
        summary['commands'].append(dict(argv=argv,rc=rc,seconds_including_lock_wait=round(time.monotonic()-t,4),log=str(log),sha256=sha(Path(log).read_bytes())))
        require(rc==0,f'{log}: rc={rc}')
    try:
        hashes=json.loads(load(V2+'candidate-source-sha256.json','00244a397881247d89d1f3442f63959c99be377939786b998abca916327cbe1c'))
        legacy=json.loads(load(V1+'run-artifacts.json','b0d7a2aa316b1eb8df90f8d4975ee20322445cefe26ab802cbf21da29e5486c1'))
        rtl=Path('rtl'); tb=Path('tb');rtl.mkdir();tb.mkdir()
        for name,h in hashes.items(): (rtl/name).write_bytes(load('candidates/d07-v2/src/'+name,h))
        for name,h in legacy['checkers_sha256'].items():
            (tb/name).write_bytes(load((V1 if name=='check_wrapper.py' else ARCH+'tb/')+name,h))
        run(['iverilog','-V'],'iverilog-version.log');run(['vvp','-V'],'vvp-version.log')
        for name in CASES:
            d=Path(name); d.mkdir(); post=name=='post-start'; src=d/'bench.sv'
            modules=[rtl/f for f in hashes if post or not f.endswith('.v')]
            if post:
                text=load(V1+'post_start_tb.sv',legacy['post_start_tb_sha256']).decode()
                frames=[bytes.fromhex(h) for h in re.findall(r"frame\[\d+\] = 224'h([0-9a-f]{56});",text)]
                require(len(frames)==22,'post-START frame set'); expected=[(f[0],f[2:2+f[1]]) for f in frames]*2
            else:
                inp=legacy['inputs'][name];raw=load(inp['archived_tb'],inp['sha256'])
                text=b''.join(l for l in raw.splitlines(True) if b'$dumpfile' not in l)
                require(sha(text)==inp['without_dump_sha256'],'unexpected no-dump bench: '+name)
                text=text.decode(); (d/'scenario.json').write_bytes(load(inp['scenario'],inp['scenario_sha256']))
                spec=json.loads((d/'scenario.json').read_text());expected=[(it['op'],it['payload']) for it in spec['items'] if it['type']=='frame']
            src.write_text(trace_bench(text,post));summary['derived_sha256'][str(src)]=sha(src.read_bytes())
            sim=d/'sim.vvp';log=d/'native.log';run(['iverilog','-g2012','-s','post_start_tb' if post else 'tb','-o',sim,src,*modules],d/'compile.log')
            run(['vvp',sim],log);sim.unlink()
            n=audit_wire(log,expected,d/'wire.json'); lines=log.read_text().splitlines()
            if post:
                witnesses=[s for s in lines if s.startswith(('collide=','physical STOP sampled:','no STOP:','D07 post_start_tb'))]
                require(witnesses==['collide=0 last START nibble transferred; host=5 core_start=1 running=0 RX=0',
                  'no STOP: host=5 running=1 OE=0b ticks=1 fetch_accepted=1','collide=1 last START nibble transferred; host=5 core_start=1 running=0 RX=0',
                  'physical STOP sampled: host=7 reason=03 partial=1 RX=0 running=0 OE=00 ticks=0',
                  'D07 post_start_tb PASS (paired RTL handoff only)'],'missing post-START witnesses')
                verdict=dict(overall_pass=True,witnesses=witnesses);save(d/'verdict.json',verdict)
            else:
                run([sys.executable,'-B',tb/'check_wrapper.py',d/'scenario.json',d],d/'verdict.json');verdict=json.loads((d/'verdict.json').read_text())
                require(verdict['overall_pass'] and not verdict['errors'] and verdict['frames']==n,'checker mismatch')
            summary['cases'][name]=dict(request_crcs_ok=n,reply_crcs_ok=n,verdict=verdict,terminal_witnesses=[s for s in lines if s.startswith(('RUNWAIT ','WAITEND ','RESETMID '))]); print(name,'PASS',n,'wire pairs',flush=True)
        summary['overall_pass']=True
    finally:
        save(Path('summary.json'),summary)

if __name__=='__main__': main()
