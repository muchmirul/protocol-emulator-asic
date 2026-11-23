#!/usr/bin/env python3
"""Check actual accepted host nibbles, independent P1 and P0 logs, write commits and epochs.
Exit 1 on invalid capture/fixture; 2 on any directed UART failure. Each case is scored before the next.
"""
from pathlib import Path
import hashlib, json, sys
from fractions import Fraction

EXPECTED='e838c380005672ef929d7422a34c4a7c49411826b466ba8faf6c309565857960'
CRC_HEX='fa82'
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
    assert mode=='after_run'
    neg=mode in ('idle','one'); packet=b'' if mode=='idle' else b'\xa5' if mode=='one' else PEER if mode=='late' else bytes.fromhex('01 02 04 08 10 20 40 80 fe fd fb f7 ef df bf 7f')
    assert [r[1][0] for r in fr[:21]]==[16]+[17]*16+[18,32,33,1]
    assert all(r[2][1]==0 for r in fr[:20]); meta=fr[0][1][2:-2]; assert meta==bytes.fromhex('28 c1 01 00 01 00 00')+int(CRC_HEX,16).to_bytes(2,'little')+bytes(4)
    writes=[r[1][2:-2] for r in fr[1:17]]; assert [le(w[:2]) for w in writes]==list(range(0,256,16)) and all(len(w)==18 for w in writes)
    assert image==b''.join(w[2:] for w in writes) and crc16(image)==le(meta[7:9]); assert fr[17][1][2:-2]==b'' and fr[18][1][2:-2]==bytes([0,16]) and fr[19][1][2:-2]==bytes.fromhex('c3 3c')
    st0,*fields=row('START_OK'); st=int(st0); assert fields==f'0 1 5 0 256 256 {CRC_HEX} 0 0 0 0 16'.split() and fr[19][-1]==st
    run,t,cap,num=map(int,row('RUN')); assert (run,t,cap,num)==(st+1,0,16,0)
    term,t,done,fault,rs,num,hstate,err,running=row('TERMINAL'); term=int(term); t=int(t); assert t==term-run
    N=int(num); assert running=='0' and 0<=N<=16
    edge,latched,*boundary=row('BEFORE_STATUS'); edge=int(edge); assert int(latched)==t and boundary==['0',done,fault,rs,str(N)]
    assert fr[20][3]>edge>=term and fr[20][1][2:-2]==b'' and fr[20][2][1]==16
    s=le(fr[20][2][3:-2]); status={k:(s>>lsb)&((1<<w)-1) for k,lsb,w in [('state',0,4),('flags',4,8),('reason',12,8),('sticky_reason',20,8),('declared',28,16),('accepted',44,16),('armed_tx',60,5),('consumed_tx',65,5),('armed_rx',70,5),('rx_count',75,5),('ticks',80,21),('reserved',101,27)]}
    p1=[tuple(map(int,r)) for r in vals('P1')]; assert p1[0]==(1,1) and p1[-1][1]==1
    p0=[tuple(map(int,r)) for r in vals('P0')]; assert p0==[(1,1)]
    ownership=vals('OWN'); assert ownership==[[str(PER//2+2),'00','00']]
    tail,idle,level,stored,last=map(int,row('END')); assert (idle,level,stored,last)==(1,1,N,term) and tail>=fr[-1][-1]
    wire=[]; starts=[]; first=None; dr=None; ds=None; end=None
    if packet:
        first=p1[1][0]; dr=Fraction(first-pos(run),PER); ds=Fraction(first-pos(st),PER)
        assert ds-dr==1 and ds=={'after_run':1.5,'after_start_ok':0.5,'delayed':1001.5,'late':199977.5,'one':1001.5}[mode]
        assert 0<ds<=FSLOW//100 and pos(st)-1>CELL
        end=first+len(packet)*10*CELL; assert tail*PER>end
        assert [(int(x),int(y)) for x,y in vals('PEER_END')]==[(end//PER,end)]
        assert all(first<=e<end and (e-first)%CELL==0 and v in (0,1) for e,v in p1[1:]); assert all(e>p and v!=q for (p,q),(e,v) in zip(p1,p1[1:]))
        sample=lambda z:next(v for e,v in reversed(p1) if e<=z)
        for i in range(len(packet)):
            p=first+i*10*CELL; starts.append(p); assert (p,0) in p1
            bits=[sample(p+CELL//2+j*CELL) for j in range(10)]
            assert bits[0]==0 and bits[9]==1; wire.append(sum(x<<j for j,x in enumerate(bits[1:9])))
        assert bytes(wire)==packet
    else: assert p1==[(1,1)] and not vals('PEER_END')
    w=vals('WRITE'); mem=vals('RAM'); assert len(w)==len(mem)==N
    got=[]; commits=[]; ram=[]; outside_stop=[]
    for i,((e,a,x,old),(ee,aa,y,new)) in enumerate(zip(w,mem,strict=True)):
        e=int(e); assert (int(ee),int(a),int(aa),int(old),int(new))==(e,i,i,i,i+1) and e<=term and (not commits or e>commits[-1]); commits.append(e); got.append(int(x,16)); ram.append(int(y,16))
        if i>=len(starts) or not starts[i]+9*CELL<pos(e)<starts[i]+10*CELL: outside_stop.append(i)
    assert len(fr)==(22 if N else 21)
    if N:
        assert fr[21][1][0]==34 and fr[21][1][2:-2]==bytes([0,N]) and fr[21][3]>fr[20][-1] and fr[21][2][1]==N
    host=list(fr[21][2][3:-2]) if N else []
    bad=[i for i in range(N) if i>=len(wire) or not (got[i]==ram[i]==host[i]==wire[i])]
    expect=len(packet); er=17 if neg else 1
    expected_st=[8 if neg else 6,9 if neg else 1,er,0,256,256,0,0,16,expect,t,0]
    bounds=[list(map(str,r)) for r in vals('AT_BOUND')]; limit=[list(map(int,r)) for r in vals('LIMIT')]
    limit_values=[v for _,v,_,_ in limit]; first_limit=201960; later_limit=239950
    # Require absolute effective limits, not old row locations, fetch latencies, or old positive-case terminal ticks.
    guards=bool(limit) and limit_values[0]==first_limit and limit[0][3]==0 and set(limit_values)<=set([first_limit,later_limit]) and all(E==0 for _,_,E,_ in limit)
    if expect: guards=guards and later_limit in limit_values and all(n>=1 for _,v,_,n in limit if v==later_limit)
    else: guards=guards and limit_values==[first_limit]
    checks={'each_commit_in_own_stop':not outside_stop,'raw_byte_equality_including_length':got==ram==wire==host,'terminal_reason_state_count':(done,fault,int(rs,16),N,hstate,err)==(('0','1',er,expect,'5','1') if neg else ('1','0',er,expect,'5','0')),'deadline_12ms_from_START_OK':term-st<=239976,'STATUS_complete':list(status.values())==expected_st,'absolute_limits':guards}
    if neg:
        operating_bound=202000 if mode=='idle' else 239976
        checks['operating_deadline']=term-st<=operating_bound and t==(first_limit if mode=='idle' else later_limit) and edge==st+operating_bound
        checks['fault_retained_at_operating_bound']=[str(operating_bound),str(operating_bound-1),str(st+operating_bound),'0','0','1','11',str(expect),'8'] in bounds
    if mode=='late': checks['late_start_extends_past_first_limit']=term-st>202000
    # Enable direct localization of any strict failure without scheduling another run.
    shifts=[(int(e),int(bit),int(n)) for e,bit,n in vals('SHIFT')]
    shift_outside=[]
    for j,(e,bit,n) in enumerate(shifts):
        i,k=divmod(j,8)
        if i>=expect or not starts[i]+(k+1)*CELL<pos(e+run)<starts[i]+(k+2)*CELL or bit!=((wire[i]>>k)&1): shift_outside.append(j)
    checks['sampled_wire_bit_in_own_data_cell']=len(shifts)==8*expect and not shift_outside
    result={'case':mode,'expected_count':expect,'effective_limit_rows_run_plus_target_E_rxcount':limit,'shift_outside_intended_bit_offsets':shift_outside,'start_ok_edge':st,'run_entry_edge':run,'peer_first_start_fs':first,'peer_first_start_cycles_after_start_ok':None if ds is None else float(ds),'peer_first_start_cycles_after_run':None if dr is None else float(dr),'terminal_edge':term,'terminal_run_plus':t,'terminal_start_ok_plus':term-st,'terminal_ms_from_run_at_19998000_hz':t*1000/FSLOW,'terminal_ms_from_start_ok_at_19998000_hz':(term-st)*1000/FSLOW,'done':int(done),'fault':int(fault),'reason_hex':rs,'rx_count':N,'status':status,'wire_lsb_first':hexes(bytes(wire)),'commit_edges':commits,'commit_cycles_after_run':[e-run for e in commits],'write':hexes(bytes(got)),'ram':hexes(bytes(ram)),'terminal_read_rx':hexes(bytes(host)) if N else None,'missing_offsets':list(range(N,expect)),'mismatch_byte_offsets':bad,'commit_outside_intended_stop':outside_stop,'P1_initial_and_changes_fs':p1,'P0_initial_and_changes_fs':p0,'P2_7_OE_after_reset_edge':ownership,'wait_rows_run_plus_pin_cond_oldcount_success_rxcount_pc':vals('WAIT'),'shift_rows_run_plus_bit_rxcount':vals('SHIFT'),'bound_snapshots':vals('AT_BOUND'),'request_and_response_crcs_verified':2*len(fr),'host_frames':[{'label':r[0],'request':hexes(r[1]),'response':hexes(r[2]),'first_request_edge':r[3],'dispatch_edge':r[4],'last_response_edge':r[5]} for r in fr],'strict_checks':checks}
    return result
if __name__=='__main__':
    assert __debug__; result=score(Path(sys.argv[1]),sys.argv[2]); print(json.dumps(result,indent=2)); sys.exit(0 if all(result['strict_checks'].values()) else 2)
