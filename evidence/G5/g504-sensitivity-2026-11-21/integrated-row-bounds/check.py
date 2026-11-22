#!/usr/bin/env python3
"""Verify safety observations separately from the post-fault invalidation requirement."""
from pathlib import Path
import sys,json,re,binascii,hashlib
from decode_wire import decode

def assess(root,require_invalidate):
    rows={}
    for case,(length,entry) in {0:(256,240),1:(240,224),3:(32,0),4:(32,0),5:(32,0)}.items():
        d=root/str(case); log=(d/'run.log').read_text().splitlines(); w=decode(d/f'bounds_{case}.vcd')
        req=[bytes.fromhex(x) for x in w['requests']]; rep=[bytes.fromhex(x) for x in w['replies']]; tags=[x.split()[1] for x in log if x.startswith('REPLY ')]
        for prefix,frames in [('REQUEST',req),('REPLY',rep)]: assert frames==[bytes.fromhex(x.split(None,2)[2]) for x in log if x.startswith(prefix+' ')]
        bad=case in (3,5); attempt='denied_arm' if case==3 else 'denied_start'; assert tags==['empty','begin']+['write']*(length//16)+['commit','sealed','arm','start','settled']+([attempt,'after_denial'] if bad else [])+['recover','recovered']
        assert [x[2] for x in rep]==[4 if tag.startswith('denied_') else 0 for tag in tags]
        payload=req[1][2:-2]; assert int.from_bytes(payload[3:5],'little')==length and int.from_bytes(payload[5:7],'little')==entry
        image=b''; reads=[]
        for i in range(2,2+length//16):
            assert req[i][:2]==bytes([17,18]) and int.from_bytes(req[i][2:4],'little')==len(image); image+=req[i][4:-2]
        assert len(image)==length and binascii.crc_hqx(image,65535)==int.from_bytes(payload[7:9],'little')
        (d/'image.bin').write_bytes(image)
        for line in log:
            if line.startswith('READ '): reads.append(int(line.split('addr=')[1],16))
        assert reads==list(range(entry,entry+(32 if case==4 else 16)))
        held=[x for x in log if x.startswith('HELD ')]; expiry=38 if case==4 else 19
        assert len(held)==(2 if case==4 else 1)
        if bad:
            assert w['held_edges']==[[0,1,1,1,0,0,20]] and w['pc_seen']==[0]
            assert w['storage_seen']==[(0,0)] and not w['consumed']
        if case==4:
            assert w['held_edges'][0]==[0,0,0,1,1,1,0] and w['pc_seen']==[0,16]
            assert (1,1) in w['storage_seen'] and len(w['consumed'])==1
        if bad: assert held[0]=='HELD pc=00 bounds=1 reject=1 reason=14 gpio=1 fire=0 pin_fire=0 reg_oe=00 reg_value=00'
        if case==4: assert held[0]=='HELD pc=00 bounds=0 reject=0 reason=00 gpio=1 fire=1 pin_fire=1 reg_oe=00 reg_value=00'
        assert [level for t,level in w['run']]==[1,0] and w['run'][1][0]-w['run'][0][0]==expiry*50000
        if case==4: assert w['drive']==[[w['run'][0][0]+19*50000,1,1],[w['run'][1][0],0,0]]
        else: assert w['drive']==[]
        def status(tag):
            idx=tags.index(tag); f=rep[idx]; assert req[idx][0]==1 and f[1:3]==bytes([16,0]); n=int.from_bytes(f[3:19],'little'); line=next(x for x in log if x.startswith('STATUS '+tag+' ')); assert int(re.search(r'bits=(\w+)',line)[1],16)==n
            return dict(state=n&15,valid=n>>4&1,arm=n>>5&1,sticky=n>>6&1,partial=n>>7&1,reason=n>>12&255,sticky_reason=n>>20&255,accepted=n>>44&65535,ticks=n>>80&2097151,exec_valid=int(re.search(r'exec_valid=(\d+)',line)[1]),core_loaded=int(re.search(r'loaded=(\d+)',line)[1]),host_valid=int(re.search(r'host_valid=(\d+)',line)[1]))
        snapshots={t:status(t) for t in tags if t in ('empty','settled','after_denial','recovered','sealed')}; s=snapshots['settled']; r=snapshots['recovered']; assert s['valid']==s['host_valid']
        assert (s['state'],s['reason'],s['arm'],s['sticky'],s['partial'],s['accepted'],s['ticks'])==((8,20,0,0,1,length,expiry) if bad else (6,1,0,0,0,length,expiry))
        if bad:
            a=snapshots['after_denial'];assert (a['state'],a['arm'],a['sticky'],a['reason'],a['sticky_reason'],a['ticks'])==(8,0,1,20,4,expiry)
        assert (r['state'],r['valid'],r['exec_valid'],r['core_loaded'],r['arm'],r['reason'],r['ticks'],r['sticky'])==(1,0,0,0,0,0,0,0)
        rows[str(case)]={'frames':len(req),'sha256':hashlib.sha256(image).hexdigest(),'addresses':reads,'held':held,'held_edges':w['held_edges'],'pc_seen':w['pc_seen'],'storage_seen':w['storage_seen'],'consume_edges':w['consumed'],'drive':w['drive'],'run':w['run'],'snapshots':snapshots,'fault_revokes_permissions':not (s['valid'] or s['exec_valid']) if bad else None}
    (root/'results.json').write_text(json.dumps(rows,indent=2)+'\n'); print('5 directed observations match; FAULT invalidation:',{k:v['fault_revokes_permissions'] for k,v in rows.items() if v['fault_revokes_permissions'] is not None}); return int(require_invalidate and any(r['fault_revokes_permissions'] is False for r in rows.values()))
if __name__=='__main__':sys.exit(assess(Path(sys.argv[1]),'--require-invalidate' in sys.argv[2:]))
