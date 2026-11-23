"""Decode only pad handshakes for the transcript. Independently audit both action paths."""
from pathlib import Path
import csv, json, sys
from binascii import crc_hqx
from collections import defaultdict
s=Path(sys.argv[1]); img=(s/'input/img.bin').read_bytes(); vec=json.loads((s/'input/vector.json').read_text())
frames=[bytes.fromhex(f) for f in Path('sequence.hex').read_text().splitlines()]
assert 'COMPLETE frames=%d'%len(frames) in Path('native.stdout').read_text()
pre={}; post={}; by=defaultdict(list)
with Path('edges.csv').open() as f:
    for raw in csv.DictReader(f):
        r={k:int(v) if v.lstrip('-').isdigit() else None for k,v in raw.items()}; e=r['edge']; phase=r['phase']; (post if phase else pre)[e]=r
        if phase==0: by[r['frame']].append(e)
assert pre.keys()==post.keys() and list(pre)==list(range(1,len(pre)+1))

def pack(n):
    assert len(n)%2==0
    return bytes(l|(h<<4) for l,h in zip(n[::2],n[1::2]))
transcript=[]; arms=[]; stats=[]; rxs=[]; tx=None
for fi,f in enumerate(frames):
    edges=by[fi]; op=f[0]; req=[e for e in edges if pre[e]['hv']==pre[e]['hr']==1]; acc=[e for e in edges if pre[e]['rv']==pre[e]['rr']==1]
    assert pack([pre[e]['hn'] for e in req])==f and len(acc)>=10,(fi,'request/reply')
    T=req[-1]; ack=acc[-1]; assert [e for e in edges if pre[e]['disp']==1]==[T],(fi,'dispatch')
    assert post[T]['rv']==1 and acc[0]==T+1 and pre[T]['rv']==0,(fi,'first valid/accept')
    assert all(pre[e]['rr']==post[e]['rr']==1 and pre[e]['rst_n']==1 for e in edges)
    assert all(post[e]['hr']==0 and post[e]['active']==1 for e in range(T,ack)) and pre[ack]['hr']==0 and post[ack]['hr']==1 and post[ack]['active']==0 and pre[ack+1]['hr']==1,(fi,'ready turnaround')
    assert all(pre[e]['reject']==post[e]['reject']==0 and pre[e]['fault']==post[e]['fault']==0 for e in edges),(fi,'core fault/reject')
    r=pack([pre[e]['rn'] for e in acc]); assert len(r)==5+r[1] and r[0]==op|0x80 and r[2]==0 and crc_hqx(r[:-2],65535)==int.from_bytes(r[-2:],'little'),(fi,'reply',r.hex()); payload=r[3:-2]
    ad=next(e for e in range(T,ack+1) if post[e]['ad']==1)
    transcript.append(dict(frame=fi,request=f.hex(),response=r.hex(),T=T,first_valid_post_edge=T,accept_offsets=[e-T for e in acc],first_done_post=ad-T,H_READY_high_post=ack-T))
    if op==0x20:
        reload=(len(arms)==1); tx=f[4:-2]; assert post[T]['a_op']==(4 if reload else 3) and pre[T]['host_state']==(6 if reload else 3) and len(tx)==16
        assert pre[T]['loaded']==256 and (not reload or pre[T]['done']==1)
        # Sample at the core input *before* the edge: these are commands consumed by the core.
        cmds=[]; seen=[]
        for e in range(T,ack+1):
            row=pre[e]; sel=[k for k in ('begin_load','iwe','txwe','seal','arm','start') if row[k]==1]; assert len(sel)<=1
            for k in sel:
                data=({'iwe':(row['ia'],row['idata']),'txwe':(row['ta'],row['tdata']),'arm':(row['atx'],row['arx'])}).get(k,()); cmds.append((k,*data)); seen.append(e-T)
                if k=='iwe': assert post[e]['loaded']==row['ia']+1 and row['loading']==1,(fi,e,'image acceptance')
                if k=='txwe': assert post[e]['init_tx']==row['ta']+1 and row['loading']==1,(fi,e,'TX acceptance')
                if k=='arm': assert post[e]['carmed']==1 and row['carmed']==0
        exp=([('begin_load',)]+[('iwe',a,b) for a,b in enumerate(img)] if reload else [])+[('txwe',a,b) for a,b in enumerate(tx)]+[('seal',),('arm',16,16)]
        assert cmds==exp,(fi,'ordered commands',next(((i,a,b) for i,(a,b) in enumerate(zip(cmds,exp)) if a!=b),('length',len(cmds),len(exp))))
        assert post[T]['ad']==0 and pre[ad]['ad']==0
        ranges={k:[min(e for cmd,e in zip(cmds,seen) if cmd[0]==k),max(e for cmd,e in zip(cmds,seen) if cmd[0]==k)] for k in dict.fromkeys(c[0] for c in cmds)}
        arms.append(dict(frame=fi,path=('A_ARMR' if reload else 'A_ARMF'),T=T,input_state=pre[T]['host_state'],tx=tx.hex(),response=r.hex(),core_pre_accept_offsets=ranges,action_done_post=ad-T,action_done_first_pre=ad-T+1,first_R_VALID_post=0,first_R_VALID_pre=acc[0]-T,accept_offsets=[e-T for e in acc],final_ACK=ack-T,H_READY_high_post=ack-T,H_READY_first_high_pre=ack-T+1))
    if op==0x01:
        v=int.from_bytes(payload,'little'); field=lambda lo,w: (v>>lo)&((1<<w)-1)
        st=dict(state=field(0,4),reason=field(12,8),sticky=field(6,1),accepted=field(44,16),declared=field(28,16),tx=field(65,5),rx=field(75,5),ticks=field(80,21)); stats.append(st)
        assert len(payload)==16 and (st['state'],st['reason'],st['sticky'],st['accepted'],st['declared'],st['tx'],st['rx'],st['ticks'])==(6,1,0,256,256,16,16,5049),st
        assert tuple(pre[T][k] for k in ('done','fault','running','reason','ticks','consumed','rx'))==(1,0,0,1,5049,16,16)
    if op==0x22: assert payload==tx,(fi,'RX',payload,tx); rxs.append(payload.hex())
assert len(stats)==len(rxs)==len(arms)==2
Path('transcript.json').write_text(json.dumps(transcript,indent=2)+'\n'); result=dict(verdict='PASS',requests=len(frames),edges=len(pre),arms=arms,STATUS=stats,READ_RX=rxs,all_request_and_reply_CRCs_valid=True)
Path('result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))
