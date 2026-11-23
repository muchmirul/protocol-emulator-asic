"""Score one A_ARMR stall. Other frames are setup or follow-through, not separate cases.
From the capture directory: python3 -B ../check.py <source-dir> [artifact-output-dir].
No simulator is invoked; without the output-dir argument, scoring is read-only.
"""
from pathlib import Path
import csv, hashlib, json, sys
from binascii import crc_hqx
from collections import defaultdict
s=Path(sys.argv[1]); img=(s/'input/img.bin').read_bytes(); vec=json.loads((s/'input/vector.json').read_text())
frames=[bytes.fromhex(f) for f in Path('sequence.hex').read_text().splitlines()]
if not __debug__: raise SystemExit('scoring requires assertions')
original=[bytes.fromhex(f) for f in (s/'requests.hex').read_text().splitlines()]; arm2body=bytes.fromhex('20121010')+bytes(range(0xb0,0xc0))
assert frames==original[:23]+[arm2body+crc_hqx(arm2body,65535).to_bytes(2,'little')]+original[20:23] and len(frames)==27
frozen=json.loads((s/'input/freeze-manifest.json').read_text())['sets']['rtl_and_reviewed_semantics']['files']
rtl_hashes={f['name']:hashlib.sha256((s/'rtl'/f['name']).read_bytes()).hexdigest() for f in frozen}; assert len(rtl_hashes)==7 and all(rtl_hashes[f['name']]==f['sha256'] for f in frozen)
assert 'COMPLETE frames=%d'%len(frames) in Path('native.stdout').read_text()
pre={}; post={}; by=defaultdict(list)
with Path('edges.csv').open() as f:
    for raw in csv.DictReader(f):
        r={k:int(v) if v.lstrip('-').isdigit() else None for k,v in raw.items()}; e=r['edge']; phase=r['phase']; table=post if phase else pre; assert phase in (0,1) and e not in table; table[e]=r
        if phase==0: by[r['frame']].append(e)
assert pre.keys()==post.keys() and list(pre)==list(range(1,len(pre)+1))

assert all(pre[e]['time_ns']==50*e-25 and post[e]['time_ns']==pre[e]['time_ns']+1 for e in pre)

def pack(n):
    assert len(n)%2==0
    return bytes(l|(h<<4) for l,h in zip(n[::2],n[1::2]))
transcript=[]; arms=[]; stats=[]; rxs=[]; tx=None
for fi,f in enumerate(frames):
    edges=by[fi]; op=f[0]; req=[e for e in edges if pre[e]['hv']==pre[e]['hr']==1]; acc=[e for e in edges if pre[e]['rv']==pre[e]['rr']==1]
    assert pack([pre[e]['hn'] for e in req])==f and len(acc)>=10,(fi,'request/reply')
    T=req[-1]; ack=acc[-1]; assert [e for e in edges if pre[e]['disp']==1]==[T],(fi,'dispatch')
    target=(fi==23); assert not target or op==0x20
    assert len(f)==4+f[1] and crc_hqx(f[:-2],65535)==int.from_bytes(f[-2:],'little'),(fi,'request CRC')
    assert post[T]['rv']==1 and pre[T+1]['rv']==1 and pre[T]['rv']==0,(fi,'first offer')
    assert all(pre[e]['rr']==post[e]['rr']==int(not (target and T<=e<=T+276)) and pre[e]['rst_n']==post[e]['rst_n']==1 for e in edges),(fi,'ready schedule')
    if target:
        assert acc==list(range(T+277,T+287)),(fi,'response transfer offsets')
        held=(1,0,0,0); offer=lambda row: tuple(row[k] for k in ('rv','rn','rbyte','rphase'))
        assert all(offer(post[e])==held for e in range(T,T+277))
        assert all(offer(pre[e])==held for e in range(T+1,T+278))
        assert all(pre[e]['hr']==0 for e in range(T+1,ack+1)) and pre[ack+1]['hr']==pre[ack+1]['hv']==1 and pre[ack+1]['frame']==24,(fi,'next request')
    else:
        assert acc[0]==T+1
    assert all(post[e]['hr']==0 and post[e]['active']==1 for e in range(T,ack)) and pre[ack]['hr']==0 and post[ack]['hr']==1 and post[ack]['active']==0 and pre[ack+1]['hr']==1,(fi,'ready turnaround')
    assert all(pre[e]['reject']==post[e]['reject']==0 and pre[e]['fault']==post[e]['fault']==0 for e in edges),(fi,'core fault/reject')
    r=pack([pre[e]['rn'] for e in acc]); assert len(r)==5+r[1] and r[0]==op|0x80 and r[2]==0 and crc_hqx(r[:-2],65535)==int.from_bytes(r[-2:],'little'),(fi,'reply',r.hex()); payload=r[3:-2]
    ad=next(e for e in range(T,ack+1) if post[e]['ad']==1)
    transcript.append(dict(frame=fi,request=f.hex(),response=r.hex(),request_accepted_edges=req,response_accepted_edges=acc,request_crc16=f'{crc_hqx(f[:-2],65535):04x}',response_crc16=f'{crc_hqx(r[:-2],65535):04x}',T=T,first_valid_post_edge=T,accept_offsets=[e-T for e in acc],first_done_post=ad-T,H_READY_high_post=ack-T))
    if op==0x20:
        tx=f[4:-2]
        if not target: continue # first ARM sets up DONE, not a second service case
        assert post[T]['a_op']==4 and pre[T]['host_state']==6 and len(tx)==16
        assert len(img)==256 and pre[T]['loaded']==256 and pre[T]['done']==1
        assert tx==bytes(range(0xb0,0xc0)) and all(x!=y for x,y in zip(tx,frames[19][4:-2]))
        assert r==bytes.fromhex('a000000071') and ad==T+276 and all(post[e]['ad']==0 for e in range(T,ad)) and all(post[e]['ad']==1 for e in range(ad,ack+1))
        assert pre[T+277]['ad']==1 and post[T+276]['rr']==0
        # Sample at the core input *before* the edge: these are commands consumed by the core.
        cmds=[]; seen=[]
        for e in range(T,ack+1):
            row=pre[e]; sel=[k for k in ('begin_load','iwe','txwe','seal','arm','start') if row[k]==1]; assert len(sel)<=1
            for k in sel:
                data=({'iwe':(row['ia'],row['idata']),'txwe':(row['ta'],row['tdata']),'arm':(row['atx'],row['arx'])}).get(k,()); cmds.append((k,*data)); seen.append(e-T)
                if k=='iwe': assert post[e]['loaded']==row['ia']+1 and row['loading']==1,(fi,e,'image acceptance')
                if k=='txwe': assert post[e]['init_tx']==row['ta']+1 and row['loading']==1,(fi,e,'TX acceptance')
                if k=='arm': assert post[e]['carmed']==1 and row['carmed']==0
        exp=[('begin_load',)]+[('iwe',a,b) for a,b in enumerate(img)]+[('txwe',a,b) for a,b in enumerate(tx)]+[('seal',),('arm',16,16)]
        assert post[T+2]['loading']==1 and post[T+2]['loaded']==0 and post[T+275]['loading']==0,(fi,'BEGIN/SEAL transitions')
        assert seen==list(range(2,277)),(fi,'unexpected core command offsets')
        assert cmds==exp,(fi,'ordered commands',next(((i,a,b) for i,(a,b) in enumerate(zip(cmds,exp)) if a!=b),('length',len(cmds),len(exp))))
        assert post[T]['ad']==0 and pre[ad]['ad']==0
        ranges={k:[min(e for cmd,e in zip(cmds,seen) if cmd[0]==k),max(e for cmd,e in zip(cmds,seen) if cmd[0]==k)] for k in dict.fromkeys(c[0] for c in cmds)}
        arms.append(dict(frame=fi,path='A_ARMR',T=T,T_ns=pre[T]['time_ns'],action_done_post_sample_ns=post[ad]['time_ns'],first_offer_nibble=post[T]['rn'],stalled_response_transfer_count=sum(pre[e]['rv']==pre[e]['rr']==1 for e in range(T,T+277)),stalled_ready_low_inclusive=[0,276],drained_nibbles=[pre[e]['rn'] for e in acc],next_START_first_request_edge=ack+1,input_state=pre[T]['host_state'],tx=tx.hex(),response=r.hex(),core_pre_accept_offsets=ranges,action_done_post=ad-T,action_done_first_pre=ad-T+1,first_R_VALID_post=0,first_R_VALID_pre=1,accept_offsets=[e-T for e in acc],final_ACK=ack-T,H_READY_high_post=ack-T,H_READY_first_high_pre=ack-T+1))
    if op==0x01:
        v=int.from_bytes(payload,'little'); field=lambda lo,w: (v>>lo)&((1<<w)-1)
        st=dict(state=field(0,4),reason=field(12,8),sticky=field(6,1),accepted=field(44,16),declared=field(28,16),tx=field(65,5),rx=field(75,5),ticks=field(80,21)); stats.append(st)
        assert len(payload)==16 and (st['state'],st['reason'],st['sticky'],st['accepted'],st['declared'],st['tx'],st['rx'],st['ticks'])==(6,1,0,256,256,16,16,5049),st
        assert tuple(pre[T][k] for k in ('done','fault','running','reason','ticks','consumed','rx'))==(1,0,0,1,5049,16,16)
    if op==0x22: assert payload==tx,(fi,'RX',payload,tx); rxs.append(payload.hex())
assert len(stats)==len(rxs)==2 and len(arms)==1 and rxs==[bytes.fromhex(vec['arm_tx_bytes_hex']).hex(),bytes(range(0xb0,0xc0)).hex()]
result=dict(verdict='PASS',case='reload-after-DONE; first R_READY high at T+277',requests=len(frames),edges=len(pre),reload=arms[0],STATUS=stats,READ_RX=rxs,all_request_and_reply_CRCs_valid=True,rtl_sha256=rtl_hashes)
if len(sys.argv)>2:
    out=Path(sys.argv[2]); (out/'transcript.json').write_text(json.dumps(transcript,indent=2)+'\n'); (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
