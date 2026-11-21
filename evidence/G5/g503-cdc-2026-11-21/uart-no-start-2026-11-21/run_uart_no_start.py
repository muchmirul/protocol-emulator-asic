#!/usr/bin/env python3
"""Observe the retained UART RX load at the no-start deadlines on B17."""
import binascii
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
FIXTURE = ROOT / 'evidence/G5/g501-adversarial-seeded-2026-11-19/out/h3-peer-pause/scenario.json'
GOLDEN = ROOT / 'evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_rx/image.bin'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def crc(data):
    return binascii.crc_hqx(data, 0xffff)


def make_includes(out):
    frames = [item for item in json.loads(FIXTURE.read_text())['items'] if item['type']=='frame'][2:22]
    ops = [f['op'] for f in frames]
    assert ops == [16]+[17]*16+[18,32,33]
    meta = bytes(frames[0]['payload'])
    assert frames[-2]['payload']==[0,16] and frames[-1]['payload']==[195,60]
    writes = [bytes(f['payload']) for f in frames[1:17]]
    assert [int.from_bytes(w[:2],'little') for w in writes] == list(range(0,256,16))
    image = b''.join(w[2:] for w in writes)
    assert len(image) == int.from_bytes(meta[3:5],'little') == 256
    assert image == GOLDEN.read_bytes() and crc(image)==int.from_bytes(meta[7:9],'little')==0xd57a
    rows = [('f'+str(i),f['op'],f['payload']) for i,f in enumerate(frames)]
    def sv(rows):
        lines=[]
        for label,op,payload in rows:
            raw=bytes([op,len(payload),*payload])
            wire=raw+crc(raw).to_bytes(2,'little')
            lines.extend((' '.join(f"begin_frame(8'h{n:02x});" for n in wire),f'reply("{label}");'))
        return '\n'.join(lines)+'\n'
    (out/'load_start.svh').write_text(sv(rows))
    (out/'status.svh').write_text(sv([('tail_status',1,[])]))
    return [(label,op) for label,op,_ in rows]+[('tail_status',1)]


def replay(out, cmds, stem, seconds):
    with (out/(stem+'.log')).open('w') as f:
        subprocess.run(['timeout',str(seconds),'prlimit','--as=536870912','--',*map(str,cmds)],
                       check=True,stdout=f,stderr=subprocess.STDOUT)


def decode(log, frames):
    replies=[]
    for line in log.splitlines():
        if line.startswith('REPLY '):
            _,label,*hexes=line.split()
            b=bytes(int(n,16) for n in hexes)
            index=len(replies)
            assert (label,b[0]&127)==frames[index] and b[0]&128 and b[2]==0
            assert len(b)==b[1]+5 and crc(b[:-2])==int.from_bytes(b[-2:],'little')
            replies.append(b)
    assert len(replies)==len(frames) and replies[-2][1]==0 and replies[-1][1]==16
    s=int.from_bytes(replies[-1][3:-2],'little')
    status={'state':s&15,'flags':(s>>4)&255,'reason':(s>>12)&255,
            'rx_count':(s>>75)&31,'run_ticks':(s>>80)&0x1fffff}
    assert status['state']==5 and status['flags']==1 and status['reason']==status['rx_count']==0
    assert 240025 < status['run_ticks'] < 241000
    start, = re.findall(r'^START_ACCEPT (\d+) run=0 start=1$',log,re.M)
    entry, = re.findall(r'^RUN_ENTRY (\d+) ticks=0$',log,re.M)
    assert int(entry)==int(start)+1
    keys=('ticks','since_start_ok','run','done','fault','reason','rx_count','oe','pc','limit_valid','limit')
    bounds=[]
    for line in log.splitlines():
        if line.startswith('BOUND '):
            targets,*fields=line.split()[1:]
            row=dict(zip(keys,[int(targets)]+[int(v.split('=')[1]) for v in fields],strict=True))
            assert row['since_start_ok']==row['ticks']+1
            assert (row['run'],row['done'],row['fault'],row['reason'],row['rx_count'],row['oe'])==(1,0,0,0,0,0)
            assert (row['pc'],row['limit_valid'],row['limit'])==(48,1,1048574)
            bounds.append(row)
    assert [row['ticks'] for row in bounds]==[201999,202000,239999,240000,240025]
    return {'start_ok_edge':int(start),'run_entry_edge':int(entry),'boundaries':bounds,
            'wire_status':status,'validated_frames':len(replies)}


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(FIXTURE)=='fb2b45365296fba3e97394ef9c3bb360492500c573ab709dbd5aa9568446b0ca'
    assert sha(GOLDEN)=='b7f6bbb9b2cb6b65c45a64b2109956cbea5771d64e7ad205fa6aa2fa5c017396'
    frozen=json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    expected={s['name']:s['sha256'] for s in frozen}
    def hashes():
        return {s['name']:sha(Path(s['path'])) for s in frozen}
    assert len(frozen)==7 and hashes()==expected
    sources=out/'sources'
    sources.mkdir()
    for s in frozen:
        shutil.copyfile(s['path'],sources/s['name'])
    actual={n:sha(sources/n) for n in expected}
    assert actual==expected
    frames=make_includes(out)
    exe=out/'test.vvp'
    replay(out,['iverilog','-g2012','-I',out,'-s','tb_uart_no_start','-o',exe,
                HERE/'tb_uart_no_start.sv',*(sources/name for name in actual)],'compile',8)
    replay(out,['vvp',exe],'native',20)
    status=decode((out/'native.log').read_text(),frames)
    assert hashes()==actual
    result={'observed':status,'image_sha256':sha(GOLDEN),'source_sha256':actual,
            'bench_sha256':sha(HERE/'tb_uart_no_start.sv'),'fixture_sha256':sha(FIXTURE)}
    (out/'observations.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(status,indent=2))


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
