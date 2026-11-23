"""Score a saved STATUS, then derive alternative dispatch-edge snapshots. No DUT run."""
import argparse
from binascii import crc_hqx
import csv
import hashlib
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[3]
inputs=json.loads((here/'inputs.json').read_text())
paths={k: root/v['path'] for k,v in inputs.items()}
for k,p in paths.items():
    assert hashlib.sha256(p.read_bytes()).hexdigest()==inputs[k]['sha256']
frozen=json.loads(paths['freeze'].read_text())['sets']['rtl_and_reviewed_semantics']['files']
for k in ('host','core'):
    assert [r['sha256'] for r in frozen if r['name']==paths[k].name]==[inputs[k]['sha256']]
mf=paths['archive_manifest'].read_text().splitlines()
for k in ('transcript','edges','bench'):
    p=paths[k]
    assert f"{inputs[k]['sha256']}  {p.relative_to(paths['archive_manifest'].parent)}" in mf
with paths['edges'].open() as stream:
    data={(int(r['edge']),int(r['phase'])):r for r in csv.DictReader(stream)}
frames=json.loads(paths['transcript'].read_text())

def wire(b):
    return b+crc_hqx(b,65535).to_bytes(2,'little')

def transferred(edges, valid, ready, nib):
    rows=[data[e,0] for e in edges]
    assert all(r[valid]==r[ready]=='1' for r in rows)
    n=[int(r[nib]) for r in rows]
    assert len(n)%2==0 and all(0<=v<16 for v in n)
    return bytes(a+b*16 for a,b in zip(n[::2],n[1::2]))

def state(row):
    return {k:int(row[k]) for k in ('host_state','running','done','fault','reason','ticks','consumed','rx')}

def decode(b):
    assert b[:3]==bytes.fromhex('811000') and len(b)==21 and wire(b[:-2])==b
    val=int.from_bytes(b[3:-2],'little')
    return {k:(val>>lo)&((1<<w)-1) for k,lo,w in (
        ('host_state',0,4),('reason',12,8),('ticks',80,21),('consumed',65,5),('rx',75,5))}

def alternative(b,s):
    # Other fields of the late STATUS stay fixed: no command/flag or buffer
    # metadata changes in this interval. Counts checked against taps below.
    val=int.from_bytes(b[3:-2],'little')
    for k,lo,w in (('host_state',0,4),('reason',12,8),('ticks',80,21)):
        val=(val&~(((1<<w)-1)<<lo))|(s[k]<<lo)
    return wire(b[:3]+val.to_bytes(16,'little'))

runs=[]
for fi in (21,25):
    f=frames[fi]; before=frames[fi-1]; assert before['request'].startswith('2102')
    q=transferred(f['request_accepted_edges'],'hv','hr','hn')
    b=transferred(f['response_accepted_edges'],'rv','rr','rn')
    assert q==wire(bytes([1,0])) and q.hex()==f['request'] and b.hex()==f['response']
    real=decode(b); T=f['T']
    end,=[e for e in range(before['response_accepted_edges'][-1]+1,T) if data[e,0]['running']=='1' and data[e,1]['done']=='1' and data[e,1]['running']=='0']
    assert T==end+10 and all(real[k]==state(data[T,0])[k] for k in real)
    alternatives=[]
    for offset in (-1,0,1,2):
        t=end+offset; s=state(data[t,0]); assumed_edges=list(range(t-7,t+1))
        assert all(data[e,0]['hr']=='1' and data[e,0]['hv']=='0' and data[e,0]['rv']=='0' for e in assumed_edges)
        assert (s['rx'],s['consumed'])==(real['rx'],real['consumed'])
        derived_bytes=alternative(b,s)  # calculated serialization only
        visible=decode(derived_bytes)
        assert all(visible[k]==s[k] for k in visible)
        alternatives.append(dict(dispatch_offset=offset,request_edges=[assumed_edges[0],t],derived_reply=derived_bytes.hex(),fields=visible,terminal_required=offset>=0,meets_terminal_order=(offset<0 or visible==real)))
    runs.append(dict(archived_status_frame=fi,completion_edge=end,observed={f'{e}:{p}':state(data[e,p]) for e in (end,end+1,end+2) for p in (0,1)},actual_dispatch=T,request=q.hex(),actual_response=b.hex(),actual_fields=real,derived_alternatives=alternatives))
arg=argparse.ArgumentParser();arg.add_argument('--require-terminal-order',action='store_true');opts=arg.parse_args()
print(json.dumps(runs,indent=2))
if opts.require_terminal_order and not all(a['meets_terminal_order'] for r in runs for a in r['derived_alternatives']):
    exit(2)
