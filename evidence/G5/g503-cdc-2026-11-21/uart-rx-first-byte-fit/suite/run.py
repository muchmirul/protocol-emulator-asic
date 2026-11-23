#!/usr/bin/env python3
"""Separate pinned image, six directed cases, stop on first failure.
Usage: python3 -B run.py FRESH_OUTPUT_DIRECTORY; stop on first strict failure.
"""
import binascii, fcntl, hashlib, json, os, shlex, shutil, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=Path(os.getenv('B17_REPO','/home/dev/protocol-emulator-asic-qwen'))
MAN=REPO/'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
FIX=REPO/'evidence/G5/g501-adversarial-seeded-2026-11-19/out/h3-peer-pause/scenario.json'
IM=HERE.parent/'image'
LOCK=Path('/tmp/b17-uart-deadline-image-vox5w74i/native.lock')
EXPECTED='e6c9004bc8e2e46df659433df4e24b91c8cc32ef91702ce15497e2138ba5f111'
CRC_HEX='1f6d'
PEER=[0x00,0x18,0x24,0x3c,0x42,0x5a,0x66,0x7e,0x81,0x96,0xa5,0xbd,0xc3,0xdb,0xe7,0xff]
MODES=['after_run','after_start_ok','delayed','late','idle','one']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
crc=lambda b:binascii.crc_hqx(b,0xffff)
def dump(p,o): p.write_text(json.dumps(o,indent=2)+'\n')
def prepare(out):
    assert sha(MAN)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(FIX)=='fb2b45365296fba3e97394ef9c3bb360492500c573ab709dbd5aa9568446b0ca'
    fx=json.loads(FIX.read_text()); peer,=fx['peers']; assert (peer['pin'],peer['bit'],peer['gap'],peer['start_delay'])==(0,174,0,1000)
    base=[it for it in fx['items'] if it['type']=='frame'][2:22]; assert [it['op'] for it in base]==[16]+[17]*16+[18,32,33]
    assert base[0]['payload']==[0x28,0xc1,1,0,1,0,0,0x7a,0xd5,0,0,0,0] and base[-2]['payload']==[0,16] and base[-1]['payload']==[195,60]
    data=(IM/'image.bin').read_bytes(); meta=json.loads((IM/'image.meta.json').read_text()); assert sha(IM/'image.bin')==EXPECTED==meta['image_sha256']; assert crc(data)==int(CRC_HEX,16)
    assert (meta['size_bytes'],meta['capacity_bytes'],meta['row_count'],meta['format'],meta['source_sha256'])==(256,256,16,'C128-v0',sha(IM/'program.json'))
    assert [(r['index'],r['byte_offset']) for r in meta['rows']]==[(i,16*i) for i in range(16)] and b''.join(bytes.fromhex(r['bytes_hex']) for r in meta['rows'])==data
    source_entries=json.loads(MAN.read_text())['sets']['rtl_and_reviewed_semantics']['files']; originals={Path(s['path']):s['sha256'] for s in source_entries}; expected={p.name:h for p,h in originals.items()}; assert len(expected)==7
    d=out/'sources'; d.mkdir();
    for p,h in originals.items():
        assert sha(p)==h; shutil.copyfile(p,d/p.name); assert sha(d/p.name)==h
    rows=[('begin',16,bytes(base[0]['payload'][:7])+int(CRC_HEX,16).to_bytes(2,'little')+bytes(base[0]['payload'][9:]))]+[(f'write{i}',17,bytes([i,0])+data[i:i+16]) for i in range(0,256,16)]+[('commit',18,b''),('arm',32,bytes([0,16])),('start',33,bytes.fromhex('c3 3c'))]
    def inc(name,cmds):
        lines=[]
        for label,op,payload in cmds:
            b=bytes([op,len(payload)])+payload; b+=crc(b).to_bytes(2,'little'); lines += [' '.join(f"begin_frame(8'h{v:02x});" for v in b),f'reply("{label}");']
        (out/(name+'.svh')).write_text('\n'.join(lines)+'\n')
    inc('prepare',rows); inc('status',[('status',1,b'')]); 
    for n in range(1,17): inc(f'read{n}',[(f'read{n}',34,bytes([0,n]))])
    (out/'peer.hex').write_text(''.join(f'{v:02x}\n' for v in PEER))
    (out/'asymmetric.hex').write_text(''.join(f'{v:02x}\n' for v in ([1<<i for i in range(8)]+[255^(1<<i) for i in range(8)])))
    for fn in ['tb_deadline.sv','run.py','score.py']: shutil.copyfile(HERE/fn,out/fn)
    for fn in ['image.bin','image.meta.json','program.json']: shutil.copyfile(IM/fn,out/fn)
    dump(out/'inputs.json',{'names_and_source_hashes':expected,'originals':{str(p):v for p,v in originals.items()},'image_sha256':EXPECTED,'expected_crc16':CRC_HEX,'serial_lock':str(LOCK),'ordered_cases':MODES,'freeze_sha256':sha(MAN),'fixture_sha256':sha(FIX),'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}})
    return originals,[d/n for n in expected]

def command(out,name,cmd):
    full=['/usr/bin/time','-f','exit=%x wall_s=%e peak_rss_KiB=%M','-o',name+'.time','timeout','--kill-after=1s','20s','prlimit','--as=536870912','--',*map(str,cmd)]
    cmd='cd '+shlex.quote(str(out))+' && '+shlex.join(full)+' >'+shlex.quote(name+'.log')+' 2>&1'
    (out/(name+'.cmd')).write_text(cmd+'\n'); print(cmd,flush=True)
    with (out/(name+'.log')).open('w') as f: rc=subprocess.run(full,cwd=out,stdout=f,stderr=subprocess.STDOUT).returncode
    (out/(name+'.exit')).write_text(f'{rc}\n'); print(name,rc,flush=True); return rc

def main():
    assert __debug__, 'assertions are required'; out=Path(sys.argv[1]).resolve(); out.mkdir(); assert len(sys.argv)==2
    with LOCK.open('a+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        print('lock acquired',LOCK,flush=True); originals,sources=prepare(out)
        assert command(out,'compile',['iverilog','-g2012','-s','tb_deadline','-I.','-o','test.vvp','tb_deadline.sv',*sources])==0
        for idx,mode in enumerate(MODES):
            rc=command(out,mode,['vvp','test.vvp',f'+mode={idx}'])
            assert all(sha(p)==sha(out/'sources'/p.name)==h for p,h in originals.items())
            if rc: return rc
            rc=command(out,mode+'-score',[sys.executable,'-B','score.py','.',mode])
            if rc: return rc # preserve first strict failure, no retry or next case
        print('complete: all six strict scores passed',flush=True); return 0
if __name__=='__main__':sys.exit(main())
