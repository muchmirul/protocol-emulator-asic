#!/usr/bin/env python3
"""Check a selected mode-0 sample-edge fault at the frozen B17 wrapper."""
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
FIXTURE = ROOT / 'evidence/G4/g404-switching-2026-11-17/scenarios/s3-full-baseline.json'
CORE = 'g2_c128.sv'
BEFORE = "     if((selected_phase[23:16]!=255)&&(Now==selected_origin+{14'd0,selected_phase[23:16]})) begin"
AFTER = "     if((pc==8'h50) ? (!phase_select && entering) : ((selected_phase[23:16]!=255)&&(Now==selected_origin+{14'd0,selected_phase[23:16]}))) begin"
TX = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
RX = list(range(0x80, 0x90))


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
    frames = [i for i in fixture['items'][59:82] if i['type']=='frame']
    ops = [i['op'] for i in frames]
    assert ops == [16]+[17]*16+[18,32,33,34]
    image = bytes(b for i in frames if i['op']==17 for b in i['payload'][2:])
    assert len(image)==256 and crc(image)==int.from_bytes(bytes(frames[0]['payload'][7:9]),'little')==0x6800
    assert frames[18]['payload']==[16,16,*TX]
    frames.append({'op':1,'payload':[]})
    lines = []
    for ix, frame in enumerate(frames):
        if ix==20:
            lines.append('tick(5100);')
        packet = bytes([frame['op'],len(frame['payload']),*frame['payload']])
        wire = packet + crc(packet).to_bytes(2,'little')
        lines += [' '.join(f"begin_frame(8'h{b:02x});" for b in wire), f'reply("f{ix}");']
    (out/'frames.svh').write_text('\n'.join(lines)+'\n')
    return [f['op'] for f in frames], hashlib.sha256(image).hexdigest()


def bits_to_octets(bits):
    assert len(bits)==128
    return [int(''.join(map(str,bits[i:i+8])),2) for i in range(0,128,8)]


def rows(log, token, n):
    result = [list(map(int,l.split()[1:])) for l in log.splitlines() if l.startswith(token+' ')]
    assert result and all(len(row)==n for row in result)
    return result


def observe(log, ops):
    replies = []
    for line in log.splitlines():
        if line.startswith('REPLY '):
            _, label, *data = line.split()
            b = bytes(int(v,16) for v in data)
            assert label==f'f{len(replies)}' and b[0]==ops[len(replies)]|0x80
            assert len(b)==b[1]+5 and b[2]==0 and crc(b[:-2])==int.from_bytes(b[-2:],'little')
            replies.append(b)
    assert len(replies)==len(ops)
    assert replies[-2][1]==16 and replies[-1][1]==16
    rx = list(replies[-2][3:-2])
    status = int.from_bytes(replies[-1][3:-2],'little')
    terminal = ((status&15), (status>>12)&255, (status>>65)&31, (status>>75)&31, (status>>80)&0x1fffff)
    assert terminal==(6,1,16,16,5049), terminal
    cs = rows(log,'CS',3)
    sck = rows(log,'SCK',4)
    launch = rows(log,'LAUNCH',4)
    shift = rows(log,'SHIFT',3)
    assert len(cs)==32 and len(launch)==128 and len(shift)==128
    assert [x[1] for x in cs]==[0,1]*16
    for i in range(16):
        start, end = cs[2*i][0],cs[2*i+1][0]
        assert start==57+312*i and end==start+236
        local = [row for row in sck if start<row[0]<end]
        assert [(t,x) for t,x,*_ in local]==([(start+57,0)] if i else [])+[
            (start+67+j*10,int(j%2==0)) for j in range(15)]
        phase_anchor=[start+57+20*j for j in range(8)]
        assert [r[:3] for r in launch[i*8:(i+1)*8]]==[[start,i,0]]+[
            [phase_anchor[j]+4,i,j] for j in range(1,8)]
    rises = [r for r in sck if r[1]==1]
    assert bits_to_octets([r[2] for r in rises])==TX
    wire_rx = bits_to_octets([r[3] for r in rises])
    assert wire_rx==RX and bits_to_octets([r[3] for r in launch])==RX
    assert all(pin==used for _,pin,used in shift)
    shift_rx = bits_to_octets([r[2] for r in shift])
    assert rx==shift_rx
    return {'validated_frames':len(ops),'terminal':terminal,'cs':cs,'sck':sck,'launch':launch,
            'shift':shift,'wire_rising_rx':wire_rx,'host_rx':rx}


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(FIXTURE)=='7d819bc2d3ed40eb4a4cb1557958dcb30085ed5612c7e970e093152adbb5a293'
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
            (out/'sample-edge.patch').write_text(''.join(difflib.unified_diff(
                before.splitlines(True),after.splitlines(True),CORE,CORE+'.mutant',n=0)))
        compiled={s:sha(d/s) for s in expected}
        assert [s for s in expected if compiled[s]!=expected[s]]==([CORE] if variant=='mutant' else [])
        exe=d/'spi.vvp'
        capped(d,'compile','iverilog','-g2012','-I',out,'-s','tb_spi_sample_edge','-o',exe,
               HERE/'tb_spi_sample_edge.sv',*(d/s for s in expected))
        capped(d,'native','vvp',exe)
        obs=observe((d/'native.log').read_text(),ops)
        shifts=[r[0] for r in obs['shift']]
        rises=[r[0] for r in obs['sck'] if r[1]==1]
        matches=obs['host_rx']==obs['wire_rising_rx']
        if variant=='mutant':
            assert not matches and shifts==[t-10 for t in rises]
            assert obs['host_rx']==[(b>>1)|(b&0x80) for b in RX]
        else:
            assert matches and shifts==rises
        results[variant]={'observed':obs,'source_sha256':compiled,'read_rx_matches_rising_edge_oracle':matches}
        print(variant, 'first shift tick:',shifts[0], 'first SCK rise:',rises[0],
              'host RX:',bytes(obs['host_rx']).hex(), 'rising edge oracle match:',matches,flush=True)
    assert results['clean']==results['restored'] and originals()==expected
    c,m=(results[v]['observed'] for v in ('clean','mutant'))
    assert all(c[k]==m[k] for k in ('validated_frames','terminal','cs','sck','launch','wire_rising_rx'))
    (out/'observations.json').write_text(json.dumps({'bench_sha256':sha(HERE/'tb_spi_sample_edge.sv'),
        'frames_sha256':sha(out/'frames.svh'),'image_sha256':image,'variants':results},indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
