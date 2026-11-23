"""Decode the saved B17 DISCOVER exchange and compare two response framings."""
import argparse
import binascii
import csv
import hashlib
import json
import re
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[3]
inputs = json.loads((here/'inputs.json').read_text())
paths = {k: root/item['path'] for k,item in inputs.items()}
for k,p in paths.items():
    assert hashlib.sha256(p.read_bytes()).hexdigest() == inputs[k]['sha256']
manifest = paths['archive_manifest'].read_text().splitlines()
for k in ('edges','transcript'):
    assert f"{inputs[k]['sha256']}  capture/{paths[k].name}" in manifest
frozen = json.loads(paths['freeze'].read_text())['sets']['rtl_and_reviewed_semantics']['files']
assert [r['sha256'] for r in frozen if r['name']==paths['host'].name] == [inputs['host']['sha256']]

# Only pre-edge transfers. The raw bench prints nibble taps in decimal.
with paths['edges'].open() as f:
    samples=[r for r in csv.DictReader(f) if r['frame']=='0' and r['phase']=='0']

def stream(valid,ready,data):
    take=[r for r in samples if r[valid]==r[ready]=='1']
    n=[int(r[data]) for r in take]
    assert len(n)%2==0 and all(0<=v<16 for v in n)
    return bytes(a+16*b for a,b in zip(n[::2],n[1::2])), [int(r['edge']) for r in take]

q,qe=stream('hv','hr','hn')
r,re_=stream('rv','rr','rn')
frame=json.loads(paths['transcript'].read_text())[0]
assert (q.hex(),r.hex(),qe,re_)==(frame['request'],frame['response'],frame['request_accepted_edges'],frame['response_accepted_edges'])
crc=lambda b: binascii.crc_hqx(b,65535)
le=lambda b: int.from_bytes(b,'little')
assert q[:2]==bytes(2) and r[0]==0x80 and len(q)==4
assert crc(q[:-2])==le(q[-2:]) and crc(r[:-2])==le(r[-2:])
payload=r[2:-2]  # includes status, per docs/interfaces.md payload offsets
assert len(payload)==24 and r[1]==len(payload)-1 and payload[0]==0
# Same result bytes from HDL concatenation (leftmost is most significant).
lit=paths['host'].read_text().split('d_len = 5\'d23;',1)[1].split('d_result = {',1)[1].split('};',1)[0]
assert bytes(reversed([int(b,16) for b in re.findall(r"8'h([0-9a-fA-F]{2})",lit)]))==payload[1:]
fields={name:le(payload[start:stop]) for name,start,stop in (
    ('status',0,1),('wire_revision',1,2),('architecture',2,4),('format',4,5),
    ('capacity',5,7),('tx',7,8),('rx',8,9),('max_payload',9,10),('clock_hz',10,14),
    ('watchdog_cycles',14,18),('short_wait_cycles',18,20),('gap_cycles',20,24))}
hz=fields['clock_hz']; nominal=20_000_000
# What a decoder using the documented LEN would consume, no replay.
end=2+r[1]
score=dict(request=q.hex(),response=r.hex(),request_edges=[qe[0],qe[-1]],
           reply_edges=[re_[0],re_[-1]],accepted_reply_nibbles=len(re_),
           len_on_wire=r[1],status_and_result_bytes=len(payload),actual_crc=hex(crc(r[:-2])),
           spec_parser=dict(body=r[:end].hex(),crc_read=hex(le(r[end:end+2])),crc_calculated=hex(crc(r[:end])),remaining=r[end+2:].hex()),
           fields=fields,clock_le_bytes=payload[10:14].hex(),specified_clock_le=nominal.to_bytes(4,'little').hex(),
           nominal_hz=nominal,frequency_error_hz=hz-nominal,error_ppm=(hz-nominal)*1e6/nominal,
           timing_ms=[dict(cycles=n,at_nominal=n*1000/nominal,if_using_field=n*1000/hz) for n in (fields['gap_cycles'],fields['watchdog_cycles'],4259840)])
arg=argparse.ArgumentParser();arg.add_argument('--require-contract',action='store_true');opts=arg.parse_args()
print(json.dumps(score,indent=2))
if opts.require_contract and (r[1]!=len(payload) or hz!=nominal):
    exit(2)
