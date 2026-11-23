#!/usr/bin/env python3
"""Check actual accepted host nibbles, P0 transition log, write commits and epochs.
Returns 1 on any directed deadline/fixture/retention assertion. Returns 2 on raw wire/RAM/readback inequality. Requires every case.
"""
from pathlib import Path
import hashlib, json, sys
from fractions import Fraction

EXPECTED='9e2181390f3ecd264d3fd2b88d89fc379cd0a133ec973b0e35c37084b222d9ee'
PER=50_005_000 # femtoseconds (19.998 MHz rounded to nearest fs); all event timestamps integral fs
CELL=174*PER
FSLOW=19_998_000
PEER=bytes.fromhex('00 18 24 3c 42 5a 66 7e 81 96 a5 bd c3 db e7 ff')
hexes=lambda b:b.hex(' ')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
le=lambda x:int.from_bytes(x,'little')
pos=lambda edge:(2*edge-1)*(PER//2)
def crc16(b): # bitwise CCITT-FALSE, independent of generator's library call
    c=65535
    for x in b:
        c^=x<<8
        for _ in range(8): c=((c<<1)^(0x1021 if c&0x8000 else 0))&65535
    return c

def frames(lines):
    rows=[]; req=[]; resp=[]; last=-1
    for line in lines:
        if line.startswith(('REQUEST ','RESPONSE ')):
            stream,e,n=line.split(); e=int(e); assert e>last; last=e
            if stream=='REQUEST': assert not resp
            else: assert req
            (req if stream=='REQUEST' else resp).append((e,int(n,16)))
        if line.startswith('RESPONSE_END '):
            _,label,e=line.split(); assert int(e)==resp[-1][0]
            def decoded(ns):
                b=bytes(a[1]|h[1]<<4 for a,h in zip(ns[::2],ns[1::2],strict=True)); assert crc16(b[:-2])==le(b[-2:]); return b
            a=decoded(req); b=decoded(resp); assert (a[1]+4,b[1]+5,b[0],b[2])==(len(a),len(b),a[0]|128,0)
            rows.append((label,a,b,req[0][0],req[-1][0],resp[-1][0])); req=[]; resp=[]
    assert not req and not resp; return rows

def score(root,mode):
    assert int((root/(mode+'.exit')).read_text())==0
    log=(root/(mode+'.log')).read_text().splitlines(); fr=frames(log); image=(root/'image.bin').read_bytes(); assert sha(root/'image.bin')==EXPECTED
    def vals(tag): return [line.split()[1:] for line in log if line.startswith(tag+' ')]
    def row(tag): r,=vals(tag); return r
    one=mode=='one'; neg=mode in ('idle','one'); packet=b'' if mode=='idle' else bytes([0xa5]) if one else bytes.fromhex('01 02 04 08 10 20 40 80 fe fd fb f7 ef df bf 7f') if mode=='asymmetric' else PEER; N=len(packet)
    assert [r[1][0] for r in fr]==[16]+[17]*16+[18,32,33,1]+([34] if N else [])
    assert all(r[2][1]==0 for r in fr[:20]); meta=fr[0][1][2:-2]; assert meta==bytes.fromhex('28 c1 01 00 01 00 00 b9 70 00 00 00 00')
    writes=[r[1][2:-2] for r in fr[1:17]]; assert [le(w[:2]) for w in writes]==list(range(0,256,16)) and all(len(w)==18 for w in writes)
    assert image==b''.join(w[2:] for w in writes) and crc16(image)==le(meta[7:9]); assert fr[17][1][2:-2]==b'' and fr[18][1][2:-2]==bytes([0,16]) and fr[19][1][2:-2]==bytes.fromhex('c3 3c')
    st0,*fields=row('START_OK'); st=int(st0); assert fields=='0 1 5 0 256 256 70b9 0 0 0 0 16'.split() and fr[19][-1]==st
    run,t,cap,num=map(int,row('RUN')); assert (run,t,cap,num)==(st+1,0,16,0)
    term,t,done,fault,rs,num,hstate,err,running=row('TERMINAL'); term=int(term); t=int(t); assert t==term-run and (int(done),int(fault),int(rs,16),int(num),int(hstate),int(err),int(running))==((0,1,17,N,5,1,0) if neg else (1,0,1,N,5,0,0))
    elapsed=term-st; assert elapsed<=239976 and (mode!='idle' or elapsed<=202000)
    if mode=='late': assert elapsed>202000 and elapsed>FSLOW//100
    edge,latched,*boundary=row('BEFORE_STATUS'); edge=int(edge); assert int(latched)==t and boundary==['0',done,fault,rs,str(N)]
    if neg: assert edge==st+(202000 if mode=='idle' else 239976)
    assert fr[20][3]>edge>=term and fr[20][1][2:-2]==b'' and fr[20][2][1]==16
    s=le(fr[20][2][3:-2]); status={k:(s>>lsb)&((1<<w)-1) for k,lsb,w in [('state',0,4),('flags',4,8),('reason',12,8),('sticky_reason',20,8),('declared',28,16),('accepted',44,16),('armed_tx',60,5),('consumed_tx',65,5),('armed_rx',70,5),('rx_count',75,5),('ticks',80,21),('reserved',101,27)]}
    assert list(status.values())==[8 if neg else 6,9 if neg else 1,int(rs,16),0,256,256,0,0,16,N,t,0]
    # Independent pin decoder: validate every transition against an exact legal
    # grid then sample all ten cells. No generator/commit data used to decode P0.
    p0=[tuple(map(int,r)) for r in vals('P0')]; assert p0[0]==(1,1) and p0[-1][1]==1; wire=[]; starts=[]; first=None
    tail,level,stored,last=map(int,row('END')); assert (level,stored,last)==(1,N,term) and tail>=fr[-1][-1]
    if N:
        first=p0[1][0]; assert first==(run+(199976 if mode=='late' else 1000))*PER
        assert first-pos(st)<=10**13 and pos(st)-1>CELL and first>pos(run)
        end=first+N*10*CELL; assert [(int(x),int(y)) for x,y in vals('PEER_END')]==[(end//PER,end)] and tail*PER>end
        assert all(first<=e<end and (e-first)%CELL==0 and v in (0,1) for e,v in p0[1:]); assert all(e>p and v!=q for (p,q),(e,v) in zip(p0,p0[1:]))
        sample=lambda z:next(v for e,v in reversed(p0) if e<=z)
        for i in range(N):
            p=first+i*10*CELL; starts.append(p); assert (p,0) in p0
            bits=[sample(p+CELL//2+j*CELL) for j in range(10)]
            assert bits[0]==0 and bits[9]==1; wire.append(sum(x<<i for i,x in enumerate(bits[1:9])))
        assert bytes(wire)==packet
    else: assert p0==[(1,1)] and not vals('PEER_END')
    w=vals('WRITE'); mem=vals('RAM'); assert len(w)==len(mem)==N
    got=[]; commits=[]
    for i,((e,a,data,old),(ee,aa,data2,new)) in enumerate(zip(w,mem,strict=True)):
        e=int(e); d=int(data,16); assert (int(ee),int(a),int(aa),int(data2,16),int(old),int(new))==(e,i,i,d,i,i+1)
        assert starts[i]+9*CELL<pos(e)<starts[i]+10*CELL and e<=term; commits.append(e); got.append(d)
    # Check against decoded P0 bytes, not predicted shifter contents.
    if N:
        assert fr[21][1][2:-2]==bytes([0,N]) and fr[21][3]>term and fr[21][2][3:-2]==bytes(got)
    bad=[i for i in range(N) if got[i]!=wire[i]]
    assert t=={'idle':201960,'one':239950,'early':28783,'late':227759,'asymmetric':28783}[mode], (mode,t)
    return {'case':mode,'start_ok_edge':st,'run_entry_edge':run,'terminal_edge':term,'terminal_run_plus':t,'terminal_start_ok_plus':elapsed,
            'ms_from_start_ok_at_exact_fmin':elapsed*1000/FSLOW,'deadline':'PASS','terminal':'FAULT' if neg else 'DONE','status':status,
            'peer_first_start_fs':first,'peer_first_start_cycles_after_start_ok':None if first is None else float(Fraction(first-pos(st),PER)),
            'peer_first_start_ms_after_start_ok_at_exact_fmin':None if first is None else float(Fraction(first-pos(st),PER)*1000/FSLOW),
            'P0_initial_and_changes_fs':p0,'wire_lsb_first':hexes(bytes(wire)),'commit_edges':commits,'stored':hexes(bytes(got)),
            'host_read_rx':hexes(fr[21][2][3:-2]) if N else None,'wire_to_host_data':('FAIL' if bad else 'PASS') if N else 'not applicable','mismatch_byte_offsets':bad,
            'snapshot_edge':edge,'status_dispatch_edge':fr[20][4],'status_response':hexes(fr[20][2]),'terminal_readback_after_status':bool(N),
            'bound_snapshots':vals('AT_BOUND'),'request_and_response_crcs_verified':2*len(fr),'host_frames':[{'label':r[0],'request':hexes(r[1]),'response':hexes(r[2]),'dispatch_edge':r[4],'last_response_edge':r[5]} for r in fr]}

def main():
    assert __debug__; out=Path(sys.argv[1]); data={m:score(out,m) for m in ('idle','one','early','late','asymmetric') }; assert data
    print(json.dumps({'clock_period_fs':PER,'fmin_hz':FSLOW,'cases':data},indent=2)); return 2 if any(s['wire_to_host_data']=='FAIL' for s in data.values()) else 0
if __name__=='__main__': sys.exit(main())
