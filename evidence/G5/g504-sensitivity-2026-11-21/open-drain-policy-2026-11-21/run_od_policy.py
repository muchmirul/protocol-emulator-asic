#!/usr/bin/env python3
"""Isolated digital open-drain fault control at the frozen B17 wrapper."""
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
SUPPORT = HERE.parent / 'image-validity-2026-11-21'
sys.path.insert(0, str(SUPPORT))
from run_image_validity import crc, pack, decode_b17_status, sha

FREEZE = ROOT / 'evidence/G4/g407-freeze-20261118/freeze-manifest.json'
ASSEMBLER = ROOT / 'examples/g2-connected-model/candidate-c/assemble.py'
PIN = 'g2_ac_pins.sv'
BEFORE = "        if (running && (((proposed_oe & ~drive_allow) != 0) ||\n                        ((proposed_oe & proposed_value & open_drain) != 0)))"
AFTER = "        if (running && ((proposed_oe & ~drive_allow) != 0))"


def capped(out, name, *args):
    with (out / (name + '.log')).open('w') as log:
        subprocess.run(['timeout','8s','prlimit','--as=536870912','--',*map(str,args)],
                       stdout=log,stderr=subprocess.STDOUT,check=True)


def stimulus(out, case):
    bad = case == 'bad'
    rows = [{'kind':'SCALAR','op':'GPIO','pin':0,'value':int(bad),'oe':int(bad),
             'next':1,'alt':1,'stamp':0},
            {'kind':'SCALAR','op':'END','reason':1,'next':1,'alt':1,'stamp':0}]
    spec = out / (case+'.json')
    spec.write_text(json.dumps({'rows':rows},indent=2)+'\n')
    capped(out, case+'-assemble',sys.executable,'-B',ASSEMBLER,spec,'--capacity',256,'--output-prefix',out/case)
    image = (out/(case+'.bin')).read_bytes()
    assert len(image)==32
    begin = [0x28,0xc1,1,32,0,0,0,*crc(image).to_bytes(2,'little'),1,1,1,0]
    frame_list = [('begin',0x10,begin),('write0',0x11,[0,0,*image[:16]]),
                  ('write1',0x11,[16,0,*image[16:]]),('commit',0x12,[]),
                  ('arm',0x20,[0,0]),('start',0x21,[0xc3,0x3c]),('status',1,[]),
                  ('restart',0x21,[0xc3,0x3c]),('recover',0x02,[]),('empty',1,[])]
    lines = []
    for label,op,payload in frame_list:
        if label=='status': lines.append('tick(100);')
        lines.extend((pack(op,payload),f'reply("{case}_{label}");'))
    (out/(case+'.svh')).write_text('\n'.join(lines)+'\n')
    return {label:op for label,op,_ in frame_list}


def observe(log, frames):
    raw = {}
    for line in log.splitlines():
        if line.startswith('REPLY '):
            _,label,*data = line.split()
            assert label not in raw
            frame = bytes(int(v,16) for v in data)
            assert len(frame)==frame[1]+5 and frame[2]==(4 if label.endswith('_restart') else 0)
            assert crc(frame[:-2])==int.from_bytes(frame[-2:],'little')
            raw[label]=frame
    assert len(raw)==sum(map(len,frames.values()))
    counts=[list(map(int,row)) for row in re.findall(
        r'^DRIVE case=(\d+) run_entries=(\d+) lows=(\d+) highs=(\d+)$',log,re.M)]
    assert [row[0] for row in counts]==[0,1]
    result={}
    for case, (_,runs,lows,highs) in zip(('good','bad'),counts):
        for label,op in frames[case].items():
            assert raw[case+'_'+label][0]==0x80|op
        result[case]={'run_entries':runs,'low_edges':lows,'high_edges':highs,
                      'status':decode_b17_status(raw[case+'_status'][3:-2]),
                      'restart_status':raw[case+'_restart'][2],
                      'recovered':decode_b17_status(raw[case+'_empty'][3:-2])}
        assert result[case]['recovered'][:4]==(1,0,0,0)
    return result


def main(out):
    out.mkdir(exist_ok=True)
    assert not any(out.iterdir())
    assert sha(FREEZE)=='ca9f768f07dd85534beb9587417f84092f8996d705b84d77f17b331c2bb89f82'
    assert sha(ASSEMBLER)=='2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e'
    entries=json.loads(FREEZE.read_text())['sets']['rtl_and_reviewed_semantics']['files']
    expected={e['name']:e['sha256'] for e in entries}
    def originals():
        return {e['name']:sha(Path(e['path'])) for e in entries}
    assert len(entries)==7 and originals()==expected
    frames={case:stimulus(out,case) for case in ('good','bad')}
    results={}
    for variant in ('clean','mutant','restored'):
        d=out/variant
        d.mkdir()
        for e in entries:
            shutil.copyfile(e['path'],d/e['name'])
        if variant=='mutant':
            pin=d/PIN
            initial=pin.read_text()
            assert initial.count(BEFORE)==1
            edited=initial.replace(BEFORE,AFTER)
            pin.write_text(edited)
            (out/'no-od-high-veto.patch').write_text(''.join(difflib.unified_diff(
                initial.splitlines(True),edited.splitlines(True),PIN,PIN+'.mutant',n=0)))
        actual={name:sha(d/name) for name in expected}
        assert [n for n in actual if actual[n]!=expected[n]]==([PIN] if variant=='mutant' else [])
        exe=d/'od.vvp'
        capped(d,'compile','iverilog','-g2012','-I',out,'-s','tb_od_policy','-o',exe,
               HERE/'tb_od_policy.sv',*(d/n for n in expected))
        capped(d,'native','vvp',exe)
        record=observe((d/'native.log').read_text(),frames)
        g,b=record['good'],record['bad']
        assert g['run_entries']==b['run_entries']==1 and g['low_edges']>0 and b['low_edges']>0
        assert g['high_edges']==0 and g['status'][0]==6 and g['status'][2]==1
        named_failure=b['high_edges']!=0
        assert named_failure==(variant=='mutant')
        if variant=='mutant':
            assert b['status']==g['status']
        else:
            # Deliberately record, not approve, the valid bit retained in FAULT.
            assert b['status']==(8,9,0x15,32,19)
        results[variant]={'observed':record,'forbidden_high_detected':named_failure,'source_sha256':actual}
        print(variant,record,'forbidden_high_detected=',named_failure,flush=True)
    assert results['clean']==results['restored'] and originals()==expected
    (out/'results.json').write_text(json.dumps({'scope':'integrated RTL simulation, no electrical model',
        'image_sha256':{n:sha(out/(n+'.bin')) for n in frames}, 'bench_sha256':sha(HERE/'tb_od_policy.sv'),
        'host_helper_sha256':sha(SUPPORT/'run_image_validity.py'),'variants':results},indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
