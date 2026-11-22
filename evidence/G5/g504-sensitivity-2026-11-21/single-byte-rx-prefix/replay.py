#!/usr/bin/env python3
"""Replay one frozen B17 fixture, then extend only its host tail and observation. Use a new output directory."""
import argparse, difflib, hashlib, json, os, platform, re, resource, runpy, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
G5 = Path('evidence/G5/g504-sensitivity-2026-11-21')
G4 = Path('evidence/G4')
CASES = {'repeat-0-1': [(0,1,0),(0,1,0)], 'range-0-2': [(0,2,5)], 'range-255-1': [(255,1,5)]}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def save(p, obj): p.write_text(json.dumps(obj, indent=2)+'\n')

def check(condition, message):
    if not condition: raise ValueError(message)

def replace(text, old, new):
    check(text.count(old)==1, 'expected one match: '+old)
    return text.replace(old,new)

def limit(): resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20))

def native(cmd, wd, log, rc=0, outer=False):
    # baseline entrypoint already sets each native child's 20s timeout/512 MiB limit.
    with (wd/log).open('w') as stream:
        got=subprocess.run(cmd,cwd=wd,stdout=stream,stderr=subprocess.STDOUT,
                           timeout=100 if outer else 20,preexec_fn=limit).returncode
    check(got==rc, f'{cmd[0]} exited {got}, expected {rc}; see {wd/log}')

def bench(base, reads, frame_bytes):
    text=replace(base,'  integer w;\n  reg saw_run;', (HERE/'observe.svh').read_text()+'\n  integer w;\n  reg saw_run;')
    old='tb.peer_oe, tb.peer_val);'
    text=replace(text, old, old+'\n    $dumpvars(1, tb.clk, tb.rst_n, tb.hvalid, tb.rready, tb.hnib, tb.done, tb.fault,'
                 '\n              tb.running, tb.reason, tb.consumed_tx, tb.rx_count, tb.run_ticks, tb.ram_re,'
                 '\n              tb.addr, tb.rd_valid, tb.rd_data, tb.strobes, tb.checking, tb.frame_idx);')
    text=replace(text,"st!==8'h00",'st!==expected_status')
    status,=re.findall(r'^    exchange\([^\n]+ // STAT$',text,re.M)
    read,=re.findall(r'^    exchange\([^\n]+ // READRX$',text,re.M)
    a=text.index(read); b=text.index('    if (fault)',a)
    commands=[]
    for off,count,st in reads:
        req=frame_bytes(0x22,[off,count]); n=count if st==0 else 0
        commands+= [f"    read_begin(8'h{st:02x});",f"    exchange(8'h22, {len(req)}, 224'h{req[::-1].hex()}, {n}); // READRX",'    read_end();']
    return text[:a]+'\n'.join([*commands,status])+'\n'+text[b:]

def ram_check(log, reads):
    rows=[]; total=0
    for i,(off,count,st) in enumerate(reads,21):
        def snapshot(when):
            (v,)=re.findall(rf'^{when} frame={i} tx=(\d+) rx=(\d+) ticks=(\d+) strobes=(\d+)$',log,re.M)
            return dict(zip(('tx','rx','ticks','strobes'),map(int,v)))
        before=snapshot('BEFORE'); after=snapshot('AFTER')
        check(before==dict(tx=2,rx=1,ticks=8367,strobes=total),'before snapshot')
        pulses=re.findall(rf'^RAM_READ frame={i} time_ps=(\d+) addr=(\d+) valid=(\d) data=(\w+)$',log,re.M)
        check([tuple(p[1:]) for p in pulses]==([('0','1','c3')] if not st else []),'unexpected RAM port read')
        total+=len(pulses)
        check(after==dict(tx=2,rx=1,ticks=8367,strobes=total),'after snapshot')
        rows.append(dict(frame=i,offset=off,count=count,expected_status=st,before=before,after=after,
                         read_port=[dict(time_ps=int(t),address=int(a),valid=int(v),data=d) for t,a,v,d in pulses]))
    check(log.count('RAM_READ frame=')==total,'RAM read outside checked commands')
    return rows

def replay(repo,out):
    from check_wire import verify
    from check_host import check as host_check
    check(__debug__, 'do not run under python -O; upstream fixture uses assertions')
    # Refuse to mix a run with an existing capture or write into the input checkout.
    check(repo not in out.parents and repo!=out,'use scratch output outside the repo')
    out.mkdir(parents=True,exist_ok=False)
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(out),PYTHONOPTIMIZE='')
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split('  ',1); check(sha(repo/name)==digest, 'changed input: '+name)
    root=repo/G5; pos=root/'i2c-read-position'; ref=pos/'old-boundary/0_0'; fit=root/'i2c-program-fit'
    g403=repo/G4/'g403-i2c-2026-11-17'; sources=[repo/G4/'g404-switching-2026-11-17/rtl/g303_nibble_host.sv',*sorted((g403/'rtl/dut').glob('*.sv'))]
    freeze=repo/G4/'g407-freeze-20261118/freeze-manifest.json'
    expected={e['name']:e['sha256'] for e in json.loads(freeze.read_text())['sets']['rtl_and_reviewed_semantics']['files']}
    check(len(sources)==6 and all(sha(p)==expected[p.name] for p in sources),'B17 freeze mismatch')
    base=out/'original'; spec=root/'i2c-standard-retiming/program.json'; script=pos/'simulate.py'
    cmd=[sys.executable,'-B',script,base,spec,'--fit',fit,'--ppm','0','--case','nominal','--extra-ps','999999']
    native(cmd,out,'original.driver.log',rc=1,outer=True)
    # An unrelated failure is not a baseline match. Exact captured transcript includes the original fatal.
    check((base/'run.log').read_bytes()==(ref/'run.log').read_bytes(),'baseline transcript differs')
    wire_original=verify(ref/'trace.vcd',base/'trace.vcd'); save(base/'wire-check.json',wire_original)
    (base/'sim').unlink() # exited at the expected assertion; upstream success-only cleanup did not run
    image=(base/'image.bin').read_bytes(); check(image==(spec.parent/'image.bin').read_bytes() and len(image)==256,'wrong image')
    frame_bytes=runpy.run_path(str(g403/'tb/gen_tb_g403.py'))['frame_bytes']; base_tb=(base/'tb.sv').read_text()
    info=dict(input_checkout=str(repo),input_commit=subprocess.check_output(['git','-C',repo,'rev-parse','HEAD'],text=True).strip(),
              python=platform.python_version(),platform=platform.platform(),limits={'native_timeout_s':20,'address_space_MiB':512,'serial':True},
              original_argv=list(map(str,cmd)),original_expected_native_exit=1,period_ps=50000,clock_Hz=20_000_000,
              extra_read_address_ack_ps=999999,read_address_ack_ps_including_fixture_1ps=1000000,
              image_sha256=sha(base/'image.bin'),generated_peer_sha256=sha(base/'addressed_peer.sv'),
              generated_original_tb_sha256=sha(base/'tb.sv'),rtl_sha256={str(p.relative_to(repo)):sha(p) for p in sources})
    for tool in ['iverilog','vvp']:
        exe=shutil.which(tool); check(exe,'missing '+tool); native([exe,'-V'],out,tool+'-version.log')
        info[tool]=dict(path=exe,version=(out/(tool+'-version.log')).read_text().splitlines()[0])
    save(out/'provenance.json',info); results={}
    for case,reads in CASES.items():
        wd=out/case; wd.mkdir(); text=bench(base_tb,reads,frame_bytes); (wd/'tb.sv').write_text(text)
        (wd/'tb.diff').write_text(''.join(difflib.unified_diff(base_tb.splitlines(True),text.splitlines(True),'original/tb.sv',case+'/tb.sv')))
        shutil.copyfile(base/'addressed_peer.sv',wd/'addressed_peer.sv')
        cc=['iverilog','-g2012','-s','tb','-o','sim','tb.sv','addressed_peer.sv',*sources]
        save(wd/'commands.json',[list(map(str,cc)),['vvp','sim']]); native(cc,wd,'compile.log'); native(['vvp','sim'],wd,'run.log'); (wd/'sim').unlink()
        log=(wd/'run.log').read_text(); check(f'DIAG_COMPLETE frames={22+len(reads)}' in log,'incomplete log')
        wire=verify(ref/'trace.vcd',wd/'trace.vcd'); save(wd/'wire-check.json',wire)
        host=host_check(wd/'run.log',image,reads); save(wd/'host-frames.json',host)
        ram=ram_check(log,reads); results[case]=dict(frames=22+len(reads),reads=ram)
        print(case, 'PASS', 'frames',22+len(reads),'RAM strobes',ram[-1]['after']['strobes'])
    save(out/'results.json',results)
    (out/'manifest.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(out)}\n' for p in sorted(out.rglob('*')) if p.is_file()))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('out',type=Path)
    ap.add_argument('--repo',type=Path,default=Path('/home/dev/protocol-emulator-asic-qwen'))
    a=ap.parse_args(); replay(a.repo.resolve(),a.out.resolve())
