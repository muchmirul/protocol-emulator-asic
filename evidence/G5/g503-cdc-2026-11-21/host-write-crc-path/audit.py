"""Audit an archived WRITE at the boundary of the saved B17 slow setup path."""
import binascii
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

here = Path(__file__).resolve().parent
root = here.parents[3]
files = {}
for rel, expected in json.loads((here/'sources.json').read_text()).items():
    p = root/rel
    assert hashlib.sha256(p.read_bytes()).hexdigest() == expected, rel
    files[p.name] = p

# Decode handshakes from the pre-NBA sample. The +1 ns sample is for post-edge state only.
pre, post = {}, {}
with files['edges.csv'].open() as f:
    for row in csv.DictReader(f):
        if int(row['frame']) < 0:
            assert row['hv'] == '0' and row['rv'] == '0'
            continue
        row = {k:int(v) for k,v in row.items()}
        (pre, post)[row['phase']][row['edge']] = row
transcript = json.loads(files['transcript.json'].read_text())

def frame_bytes(rows, field):
    n = [r[field] for r in rows]
    assert len(n)%2 == 0 and all(0 <= v < 16 for v in n)
    b = bytes(lo | hi<<4 for lo,hi in zip(n[::2],n[1::2]))
    assert int.from_bytes(b[-2:], 'little') == binascii.crc_hqx(b[:-2],0xffff)
    return b

writes, matches = [], []
image = bytearray()
image_crc = declared_crc = None
for fr in transcript:
    rows = [r for r in pre.values() if r['frame'] == fr['frame']]
    h = [r for r in rows if r['hv'] and r['hr']]
    a = [r for r in rows if r['rv'] and r['rr']]
    req, ack = frame_bytes(h,'hn'), frame_bytes(a,'rn')
    assert (req.hex(),ack.hex()) == (fr['request'],fr['response'])
    assert ack[0] == (req[0]|0x80) and ack[2] == 0
    if req[0] == 0x10:
        assert image_crc is None
        declared_crc = int.from_bytes(req[9:11],'little')
        image_crc = 0xffff
    if req[0] == 0x12:
        assert image_crc == declared_crc == binascii.crc_hqx(image,0xffff)
    if req[0] != 0x11:
        continue
    off = int.from_bytes(req[2:4],'little'); data = req[4:-2]
    assert off == len(image) and len(data) == req[1]-2 == 16
    penult, last = h[-2:]; t = last['edge']
    assert last['disp'] and post[t]['a_op'] == 2 and post[t]['active']
    assert penult['edge'] == t-1 and t == fr['T']
    pulses = [r for r in rows if r['iwe']]
    assert [r['ia'] for r in pulses] == list(range(off,off+16))
    assert bytes(r['idata'] for r in pulses) == data
    before = image_crc; image_crc = binascii.crc_hqx(data,before); image.extend(data)
    witness = (not penult['hn']&1 and last['hn']&1 and before&8 and not image_crc&8)
    w = dict(frame=fr['frame'], T=t, time_ns=last['time_ns'], offset=off,
             tail_nibbles=[penult['hn'],last['hn']], frame_crc=f'{int.from_bytes(req[-2:],"little"):04x}',
             image_crc_before=f'{before:04x}', image_crc_after=f'{image_crc:04x}',
             request=req.hex(),response=ack.hex(),first_iwe=pulses[0]['edge'],last_iwe=pulses[-1]['edge'])
    writes.append(w)
    if witness:
        matches.append(fr['frame'])
assert len(writes)==16 and len(image)==256 and matches==[16]

# Data leg only, through the endpoint D pin; exclude clock tree, library setup and uncertainty.
path = files['slow-setup-path.rpt'].read_text().split('data arrival time',1)[0]
r = re.compile(r'(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+([\^v])\s+(\S+)/(\S+) \(sg13cmos5l_(\w+)\)')
cells = [m.groups() for m in r.finditer(path)]
endpoint = cells.pop(); assert endpoint[2:5] == ('v','_62661_','D')
assert len(cells)%2==0
stages=[]; groups={}
for a,b in zip(cells[::2],cells[1::2]):
    assert a[3]==b[3] and a[5]==b[5] and a[4]!=b[4]
    family=b[5].rsplit('_',1)[0]; delay=Decimal(b[0]); stages.append(b[3])
    count,total=groups.get(family,(0,Decimal(0)));groups[family]=(count+1,total+delay)
assert len(set(stages))==len(stages)
cell_sum=sum(s for n,s in groups.values()); net_sum=sum(Decimal(a[0]) for a in cells[::2])+Decimal(endpoint[0]);pin_time=Decimal(re.search(r'(\d+\.\d+) \^ ui_in\[0\] \(in\)',path).group(1));pin_to_D=Decimal(endpoint[1])-pin_time
assert abs(cell_sum + net_sum - pin_to_D)<Decimal('0.0001')
print(json.dumps(dict(frames_checked=len(transcript),writes=writes,matching_frames=matches,image_crc=f'{image_crc:04x}',
                      logic_stages=len(stages),pin_to_D_ns=str(pin_to_D),cell_arc_sum_ns=str(cell_sum),
                      net_increment_sum_ns=str(net_sum),groups={k:[n,str(s)] for k,(n,s) in sorted(groups.items())}),indent=2))
