#!/usr/bin/env python3
"""Check a selected UART receive-sample shift at the frozen B17 wrapper."""
import binascii
import difflib
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FREEZE = ROOT / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
FIXTURE = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19/out/f1-clean/scenario.json'
CORE = 'g2_c128.sv'
BEFORE = "     if((selected_phase[23:16]!=255)&&(Now==selected_origin+{14'd0,selected_phase[23:16]})) begin"
AFTER = "     if((selected_phase[23:16]!=255)&&(Now==selected_origin+{14'd0,selected_phase[23:16]}+((pc==8'h40) ? 22'd86 : 22'd0))) begin"
PATTERN = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def crc(data):
    return binascii.crc_hqx(data, 0xffff)


def capped(out, name, *args):
    with (out / (name + '.log')).open('w') as file:
        subprocess.run(['timeout','8s','prlimit','--as=536870912','--',*map(str,args)],
                       stdout=file,stderr=subprocess.STDOUT,check=True)


def stimulus(out):
    fixture = json.loads(FIXTURE.read_text())
    frames = [i for i in fixture['items'] if i['type']=='frame'][2:23]
    assert [i['op'] for i in frames] == [16]+[17]*16+[18,32,33,34]
    image = bytes(b for i in frames if i['op']==17 for b in i['payload'][2:])
    assert len(image)==256 and crc(image)==int.from_bytes(bytes(frames[0]['payload'][7:9]),'little')==0xd57a
    assert fixture['peers'][0]['data']==PATTERN
    frames.append({'op':1,'payload':[]})
    lines=[]
    for ix, frame in enumerate(frames):
        if frame['op']==34:
            lines.append('tick(28200);')
        packet=bytes([frame['op'],len(frame['payload']),*frame['payload']])
        wire=packet+crc(packet).to_bytes(2,'little')
        lines += [' '.join(f"begin_frame(8'h{b:02x});" for b in wire), f'reply("f{ix}");']
    (out/'frames.svh').write_text('\n'.join(lines)+'\n')
    (out/'peer.svh').write_text(''.join(f"sent[{i}]=8'h{v:02x};\n" for i,v in enumerate(PATTERN)))
    return [f['op'] for f in frames], hashlib.sha256(image).hexdigest()


def octet(bits):
    return int(''.join(map(str,bits)),2)


def rows(log, token, n):
    result = [list(map(int,l.split()[1:])) for l in log.splitlines() if l.startswith(token+' ')]
    assert result and all(len(row)==n for row in result)
    return result


def observe(log, ops):
    reply=[]
    for line in log.splitlines():
        if line.startswith('REPLY '):
            _,label,*data=line.split()
            b=bytes(int(v,16) for v in data)
            assert label==f'f{len(reply)}' and b[0]==ops[len(reply)]|0x80
            assert len(b)==b[1]+5 and b[2]==0 and crc(b[:-2])==int.from_bytes(b[-2:],'little')
            reply.append(b)
    assert len(reply)==len(ops) and reply[-2][1]==reply[-1][1]==16
    rx=list(reply[-2][3:-2])
    s=int.from_bytes(reply[-1][3:-2],'little')
    terminal=(s&15,(s>>12)&255,(s>>65)&31,(s>>75)&31,(s>>80)&0x1fffff)
    assert terminal==(6,1,0,16,27932), terminal
    cells=rows(log,'CELL',4)
    shift=rows(log,'SHIFT',3)
    assert len(cells)==160 and len(shift)==128
    def level(t):
        # CELL records are at negedge after tick t. A posedge with that
        # tick number therefore still saw the previous cell.
        return next(value for boundary,_,_,value in reversed(cells) if boundary<t)
    center=[]
    for i in range(16):
        start=299+1730*i
        local=cells[10*i:10*i+10]
        assert [r[:3] for r in local]==[[start+173*j,i,j] for j in range(10)], local
        assert level(start+86)==0 and level(start+9*173+86)==1
        center.append(octet([level(start+j*173+86) for j in range(1,9)]))
        sbyte=shift[8*i:8*i+8]
        assert [r[0] for r in sbyte]==[sbyte[0][0]+174*j for j in range(8)]
        assert all(pin==used==level(t) for t,pin,used in sbyte)
        assert rx[i]==octet([r[-1] for r in sbyte])
    assert center==PATTERN
    return {'validated_frames':len(reply),'terminal':terminal,'cells':cells,'shift':shift,
            'host_rx':rx,'center_rx':center}


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(FIXTURE)=='f18fcde9da93ad278447367065603177cd9a9eb358d6dbd8f43acc44447b170a'
    sources=json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    expected={s['name']:s['sha256'] for s in sources}
    def originals():
        return {s['name']:sha(Path(s['path'])) for s in sources}
    assert len(sources)==7 and originals()==expected
    ops,image=stimulus(out)
    results={}
    for variant in ('clean','mutant','restored'):
        d=out/variant
        d.mkdir()
        for s in sources:
            shutil.copyfile(s['path'],d/s['name'])
        if variant=='mutant':
            core=d/CORE
            before=core.read_text()
            assert before.count(BEFORE)==1
            after=before.replace(BEFORE, AFTER)
            core.write_text(after)
            (out/'sample-shift.patch').write_text(''.join(difflib.unified_diff(
                before.splitlines(True),after.splitlines(True),CORE,CORE+'.mutant',n=0)))
        compiled={s:sha(d/s) for s in expected}
        assert [s for s in expected if compiled[s]!=expected[s]]==([CORE] if variant=='mutant' else [])
        exe=d/'uart.vvp'
        capped(d,'compile','iverilog','-g2012','-I',out,'-s','tb_uart_sample_shift','-o',exe,
               HERE/'tb_uart_sample_shift.sv',*(d/s for s in expected))
        capped(d,'native','vvp',exe)
        obs=observe((d/'native.log').read_text(),ops)
        matches=obs['host_rx']==obs['center_rx']
        assert matches==(variant!='mutant'), obs['host_rx']
        if variant=='mutant':
            assert obs['host_rx']==[((b<<1)&255)|1 for b in PATTERN]
        results[variant]={'observed':obs,'source_sha256':compiled,'center_oracle_match':matches}
        print(variant, 'first shift ticks:',[v[0] for v in obs['shift'][:8]],
              'host RX:',bytes(obs['host_rx']).hex(), 'center oracle match:',matches,flush=True)
    assert results['clean']==results['restored'] and originals()==expected
    c,m=(results[v]['observed'] for v in ('clean','mutant'))
    assert all(c[k]==m[k] for k in ('validated_frames','terminal','cells','center_rx'))
    assert [t+86 for t,*_ in c['shift']]==[t for t,*_ in m['shift']]
    (out/'observations.json').write_text(json.dumps({'bench_sha256':sha(HERE/'tb_uart_sample_shift.sv'),
        'frames_sha256':sha(out/'frames.svh'),'peer_sha256':sha(out/'peer.svh'),
        'image_sha256':image,'variants':results},indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
