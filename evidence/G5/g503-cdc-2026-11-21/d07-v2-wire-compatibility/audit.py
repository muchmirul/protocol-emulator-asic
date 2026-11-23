"""Read archived transfers with both published response-length rules (no simulation)."""
import argparse
from binascii import crc_hqx
from collections import Counter
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re

here = Path(__file__).resolve().parent
root = here.parents[3]
inputs = json.loads((here/'inputs.json').read_text())
def pinned(k):
    path = root/inputs[k]['path']
    assert sha256(path.read_bytes()).hexdigest() == inputs[k]['sha256']
    return path
spec = pinned('interface')
manifest = pinned('manifest'); archive = manifest.parent
hashes = {p:h for h,p in (s.split(maxsplit=1) for s in manifest.read_text().splitlines())}
def load(name):
    b = (archive/name).read_bytes()
    assert sha256(b).hexdigest() == hashes[name]
    return b
summary = json.loads(load('results/summary.json'))
assert summary['revision'] == inputs['revision'] and summary['overall_pass']
identity = json.loads(pinned('source_hashes').read_text())
for name, h in identity.items():
    assert sha256(load('results/rtl/'+name)).hexdigest() == h == summary['input_sha256']['candidates/d07-v2/src/'+name]

def crc(b): return crc_hqx(b, 0xffff)
def packet(body): return body+crc(body).to_bytes(2,'little')
assert crc(b'123456789') == 0x29b1

def documented(reply):
    length = reply[1]
    if not 1 <= length <= 24: return dict(outcome='illegal_length')
    end = 2+length
    assert len(reply) >= end+2
    got = int.from_bytes(reply[end:end+2], 'little'); want = crc(reply[:end])
    tail = reply[end+2:]
    return dict(outcome='accepted' if got==want and not tail else 'crc_mismatch' if got!=want else 'trailing_bytes',
                received=f'{got:04x}', expected=f'{want:04x}', unread=tail.hex())

# Same OK and BAD_STATE example codes in an abstract, spec-shaped ACK. These
# two parser controls are created offline; never count them as archived replies.
controls = [packet(bytes((0xa0,1,status))) for status in (0,4)]
assert all(documented(b)['outcome']=='accepted' for b in controls)
counts, opcodes, lengths = Counter(),Counter(),Counter()
rows=[]; examples={}; clocks=Counter()
for case in sorted(summary['cases']):
    d = f'results/{case}/'
    pairs = json.loads(load(d+'wire.json'))
    events = [line.split() for line in load(d+'native.log').decode().splitlines() if line.startswith(('REQ_N ','RSP_N '))]
    groups = groupby(events, key=lambda pair:pair[0])
    local = Counter()
    for i,pair in enumerate(pairs):
        frames=[]
        for tap,field in [('REQ_N','REQ'),('RSP_N','RSP')]:
            tag,g=next(groups); assert tag==tap
            nibbles=[a for _,a in g]; assert len(nibbles)%2==0 and all(re.fullmatch('[0-9a-f]',a) for a in nibbles)
            frame=bytes(int(hi+lo,16) for lo,hi in zip(nibbles[::2],nibbles[1::2]))
            assert frame.hex()==pair[field] and frame==packet(frame[:-2]); frames.append(frame)
        q,r=frames
        assert q[1]<=24 and len(q)==4+q[1] and r[0]==q[0]|128
        assert len(r)==5+r[1] and 1<=len(r[2:-2])<=24
        scored=documented(r); verdict=scored['outcome']
        counts[verdict]+=1; local[verdict]+=1
        lengths[str(r[1])]+=1; opcodes[f'{q[0]:02x}/{r[2]:02x}']+=1
        if q[0]==0: clocks[int.from_bytes(r[12:16],'little')]+=1
        examples.setdefault(f'{q[0]:02x}/{r[2]:02x}',dict(case=case,index=i,request=q.hex(),reply=r.hex(),**scored))
    assert next(groups,None) is None
    rows.append(dict(case=case,pairs=len(pairs),documented=local))
report=dict(revision=summary['revision'], tested_sources=len(identity), crc_valid_pairs=sum(counts.values()),
            archived_outcomes=counts,wire_len_distribution=lengths,opcode_status=opcodes,discover_hz=clocks,
            cases=rows,first_example_by_opcode_status=examples,offline_positive_controls=[b.hex() for b in controls])
parser=argparse.ArgumentParser(); parser.add_argument('--require-documented',action='store_true');args=parser.parse_args()
print(json.dumps(report,indent=2,sort_keys=True))
if args.require_documented and counts['accepted']!=sum(counts.values()):
    exit(2)
