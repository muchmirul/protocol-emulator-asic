#!/usr/bin/env python3
"""Independent wire, terminal, switch-sequence and v1 delta checks. No simulator."""
import binascii
from collections import Counter
import json
from pathlib import Path
import re
import sys
from replay import ARCHIVE, CASES, HERE, V1, dump, need, sha

# Full-byte v1->v2 expected STATUS changes, not don't-care masks.
EMPTY='01'+'00'*22
DELTAS={
    (CASES[2],243): ('0100000000000020000000000000000000000000000000', EMPTY, 'RECOVER clears armed TX 2->0'),
    (CASES[3],32): ('0100000000000000010400000000000000000000000000', EMPTY, 'RECOVER clears armed TX and RX 16->0'),
    (CASES[4],15): ('4800700000000200000000000000000000000000000000','4890710000000200000000000000000000000000000000','incomplete COMMIT: reason 00->19, sticky 07 retained')}

FR=r'FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=1'
WR=r'WIRE (\d+) opcode=([0-9a-f]{2}) crc_lo=([0-9a-f]{2}) crc_hi=([0-9a-f]{2})'

def select(lines,tag): return [l for l in lines if l.startswith(tag+' ')]
def fields(text): return dict(f.split('=',1) for f in text.split() if '=' in f)

def audit(repo,out,n):
    source=repo/ARCHIVE/'out'/n
    spec=json.loads((source/'scenario.json').read_text()); tb=(source/'tb.sv').read_text()
    case=out/n
    checks=(case/'check.log').read_text().strip()
    need(checks=='PASS', n+' legacy checks')
    oracle=repo/V1/('switch-s1-native.log' if n==CASES[0] else 'g404-replay/'+n+'/native.log')
    base=oracle.read_text().splitlines(); got=(case/'native.log').read_text().splitlines()
    items=[x for x in spec['items'] if x['type']=='frame']; N=len(items)
    fr=select(got,'FRAME'); old=select(base,'FRAME'); wire=select(got,'WIRE')
    data=re.findall(r"^ *fdata\[(\d+)\]=224'h([0-9a-f]+);$",tb,re.M)
    lengths=re.findall(r"^ *fcnt\[(\d+)\]=(\d+);$",tb,re.M)
    need(all(len(seq)==N for seq in (fr,old,wire,data,lengths)),n+' frame count')
    deltas=[]; badrequests=0
    for i,(it,fl,bl,wl,(di,rq),(li,leng)) in enumerate(zip(items,fr,old,wire,data,lengths)):
        f=re.fullmatch(FR,fl); b=re.fullmatch(FR,bl); r=re.fullmatch(WR,wl)
        need(f and b and r and all(int(x)==i for x in (f[1],b[1],r[1],di,li)), f'{n} frame {i} index/format')
        req=bytes.fromhex(rq)[:int(leng)]; op=it['op']; payload=bytes(it['payload']); context=f'{n}#{i}'
        need(req[:-2]==bytes([op,len(payload)])+payload, context+' stimulus')
        bad=binascii.crc_hqx(req[:-2],0xffff)!=int.from_bytes(req[-2:],'little')
        need(bad==it.get('corrupt_crc',False), context+' stimulus CRC'); badrequests+=bad
        opc,c0,c1=(int(r[j],16) for j in (2,3,4)); length=int(f[3],16); status=int(f[2],16)
        need(opc==op|128 and length<=23 and status==spec['expect'].get('frames',{}).get(str(i),0),context+' reply header')
        body=bytes([opc,length,status])+bytes.fromhex(f[4])[:length]
        need(binascii.crc_hqx(body,0xffff)==c0+(c1<<8), context+' reply CRC')
        need(f.groups()[0:3]==b.groups()[0:3],context+' unexpected header change')
        exp=DELTAS.get((n,i))
        if exp:
            need(op==1 and length==16 and (b[4],f[4])==exp[:2],context+' expected STATUS delta')
            deltas.append(dict(frame=i,v1=b[4],v2=f[4],change=exp[2]))
        else: need(bl==fl,context+' unexpected wire delta')
    # Check the exact order and contents of budgets, START/terminal markers,
    # cap/peer bytes, pin samples, resets and all remaining legacy events vs v1.
    def events(lines):
        return [x for x in lines if not x.startswith(('FRAME ','RESPEND ','WIRE ')) and '$finish' not in x]
    need(events(base)==events(got),n+' legacy event sequence')
    need(len([x for x in got if '$finish' in x])==1 and got[-1].split('$finish')[1]==base[-1].split('$finish')[1],n+' finish')
    segments=spec['expect']['segments']; terminals=[]
    we=select(got,'WAITEND'); need(len(select(got,'RUNSTART'))==len(we)==len(segments),n+' switch run count')
    for seg,line in zip(segments,we):
        d=fields(line);need(line.split()[1]==seg['label'] and d['running']=='0' and (d['done'],d['fault']) in [('1','0'),('0','1')], n+' terminal/order')
        terminals.append(dict(kind=seg['kind'],label=seg['label'],**d))
    pins=[it['label'] for it in spec['items'] if it['type']=='pin_probe'];pl=select(got,'PIN');need(pins==[l.split()[1] for l in pl],n+' pin order')
    for l in pl:
        d=fields(l);need((d['oe'],d['raw'],d['run'])==('00','11111111','0'),n+' pins not released')
    # Internal end-of-response diagnostics can retain the same intended changes until next ARM/RECOVER.
    og=select(base,'RESPEND'); ng=select(got,'RESPEND');need(len(og)==len(ng)==N,n+' diagnostic count'); ndiag=0
    for i,(bl,gl) in enumerate(zip(og,ng)):
        a=fields(bl);b=fields(gl);diff={k:(a[k],b[k]) for k in a if a[k]!=b[k]};expected={}
        if n==CASES[2] and 242<=i<=260: expected={'atx':('2','0')}
        if n==CASES[3] and 31<=i<=50: expected={'atx':('16','0'),'arx':('16','0')}
        if n==CASES[4] and 14<=i<=15: expected={'reason':('00','19')}
        need(a.keys()==b.keys() and diff==expected, f'{n} diagnostic {i}');ndiag+=bool(diff)
    return dict(case=n,verdict='PASS',frames=N,response_crc_pass=N,stimulus_frames=N,intentionally_bad_request_crc=badrequests,deltas=deltas,terminals=terminals,released_pin_probes=pins,v1_equal_nonframe_events=len(events(got)),expected_internal_respend_deltas=ndiag,v1_native_sha256=sha(oracle),native_sha256=sha(case/'native.log'),compile_sha256=sha(case/'compile.log'),check_sha256=sha(case/'check.log'))

if __name__=='__main__':
    repo,out=map(Path,sys.argv[1:]); pins=json.loads((HERE/'inputs.json').read_text())
    for rel,want in pins.items():need(sha(repo/rel)==want,rel+' input hash')
    cases=[audit(repo,out,n) for n in CASES]
    summary=dict(verdict='PASS',passed=len(cases),frames=sum(x['frames'] for x in cases),response_crc_pass=sum(x['response_crc_pass'] for x in cases),intentionally_bad_request_crc=sum(x['intentionally_bad_request_crc'] for x in cases),terminals=sum(len(x['terminals']) for x in cases),released_pin_probes=sum(len(x['released_pin_probes']) for x in cases),expected_frame_deltas=sum(len(x['deltas']) for x in cases),cases=cases)
    dump(out/'summary.json',summary); print(json.dumps({k:v for k,v in summary.items() if k!='cases'}))
