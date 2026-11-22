"""Decode top-level pin handshakes from pre-rising-edge VCD values (1 ps)."""
from pathlib import Path
import binascii, re

def decode(path):
    signals=('clk','rst_n','hv','rr','nib','uo','out','oe','pc','consumed','stored_oe','stored_value','held','bounds','rejected','intent','fire','pin_fire','why')
    ids={}; scopes=[]; body=False; old={}; state={}; req=[]; rep=[]; driven=[]; runs=[]; held_edges=[]; pc_seen=set(); storage_seen=set(); consumed_edges=[]; t=0
    def finish():
        if state.get('rst_n')!=1:return
        assert all(state.get(n) is not None for n in ('oe','out','uo','pc','stored_oe','stored_value','consumed'))
        pc_seen.add(state['pc']); storage_seen.add((state['stored_oe'],state['stored_value']))
        if old.get('clk')==0 and state.get('clk')==1:
            if state['consumed']: consumed_edges.append(t)
            if old.get('uo',0)&64 and old.get('held')==1:
                keys=('pc','bounds','rejected','intent','fire','pin_fire','why'); held_edges.append([old[n] for n in keys])
        if state.get('oe') not in (0,None) and (not driven or not old.get('oe') or old.get('oe')!=state['oe'] or old.get('out')!=state['out']): driven.append([t,state['oe'],state['out']])
        if old.get('oe',0) and state.get('oe')==0: driven.append([t,0,state.get('out')])
        if state.get('uo') is not None and (state['uo']>>6)&1 != ((old.get('uo') or 0)>>6)&1: runs.append([t,(state['uo']>>6)&1])
        if old.get('clk')!=0 or state.get('clk')!=1 or old.get('rst_n')!=1:return
        u=old.get('uo');assert u is not None and old.get('oe') is not None
        if old.get('hv')==1 and u&16: req.append(old['nib'])
        if old.get('rr')==1 and u&32: rep.append(u&15)
    for s in path.read_text().splitlines():
        if not body:
            if s.startswith('$scope '):scopes.append(s.split()[2])
            elif s.startswith('$upscope'):scopes.pop()
            elif s.startswith('$var ') and scopes==['bounds_tb']:
                _,_,width,code,name,*_=s.split()
                if name in signals: ids.setdefault(code,[]).append(name)
            elif s.startswith('$enddefinitions'):body=True; assert set(sum(ids.values(),[]))==set(signals),ids
        elif s.startswith('#'):
            finish();old=state.copy();t=int(s[1:])
        elif s[:1] in ('0','1','z','x','b'):
            if s[0]=='b':v,code=s[1:].split()
            else:v,code=s[0],s[1:]
            for n in ids.get(code,()):state[n]=int(v,2) if not(set(v)-set('01')) else None
    finish()
    def frames(nib,reply):
        assert len(nib)%2==0
        data=bytes(nib[i]+16*nib[i+1] for i in range(0,len(nib),2)); out=[]
        while data:
            n=data[1]+4+int(reply);f=data[:n];data=data[n:]; assert len(f)==n and binascii.crc_hqx(f[:-2],65535)==int.from_bytes(f[-2:],'little'),f.hex();out.append(f.hex())
        return out
    a,b=frames(req,False),frames(rep,True); assert len(a)==len(b) and all((int(m[:2],16)|128)==int(n[:2],16) for m,n in zip(a,b));return dict(requests=a,replies=b,drive=driven,run=runs,held_edges=held_edges,pc_seen=sorted(pc_seen),storage_seen=sorted(storage_seen),consumed=consumed_edges)
