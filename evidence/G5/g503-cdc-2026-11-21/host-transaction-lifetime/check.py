"""Count B17 handshakes. No DUT, timing engine or device is invoked."""
import binascii
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[3]
inputs = json.loads((here/'inputs.json').read_text())
raw = {}
for key, rec in inputs.items():
    raw[key] = (root/rec['path']).read_bytes()
    assert hashlib.sha256(raw[key]).hexdigest() == rec['sha256']
frozen = json.loads(raw['freeze'])['sets']['rtl_and_reviewed_semantics']['files']
host, = [r for r in frozen if r['name']=='g303_nibble_host.sv']
assert inputs['host']['sha256']==host['sha256']
K = 65536

def nibbles(p, result):
    return 2*(p+4), 2*(result+5)

def row(name,p,result):
    q,r = nibbles(p,result)
    return dict(case=name, request_payload_bytes=p, result_bytes=result,
                request_nibbles=q, response_nibbles=r,
                remaining_intervals=q-1+r, latest_from_first=(q-1+r)*K)

# Distinct length families from frozen host :227-385; some depend on state,
# count, key, range or CRC. Rejections default to zero result bytes.
rows = [row('DISCOVER',0,23),row('STATUS',0,16),row('BEGIN',13,0),
        row('START',2,0),row('RECOVER / COMMIT / framed STOP',0,0)]
rows += [row('WRITE',p,0) for p in range(3,19)]
rows += [row('ARM',p,0) for p in range(2,19)]
rows += [row('READ_RX',2,n) for n in range(1,17)]
rows += [row('sane-length rejection',p,0) for p in range(25)]

def with_crc(body):
    return body+binascii.crc_hqx(body,0xffff).to_bytes(2,'little')

observed = []
for f in json.loads(raw['transcript']):
    q,r = bytes.fromhex(f['request']),bytes.fromhex(f['response'])
    assert with_crc(q[:-2])==q and with_crc(r[:-2])==r
    assert len(q)==q[1]+4 and len(r)==r[1]+5 and r[0]==(q[0]|0x80)
    qe,re = f['request_accepted_edges'],f['response_accepted_edges']
    assert len(qe)==2*len(q) and len(re)==2*len(r) and qe[-1]==f['T']
    edges = qe+re
    gaps = [b-a for a,b in zip(edges,edges[1:])]
    assert all(0<g<=K for g in gaps)
    observed.append(dict(frame=f['frame'],opcode=q[0],p=q[1],result=r[1],
                         first=qe[0],dispatch=qe[-1],last=re[-1],
                         intervals=len(gaps),elapsed=sum(gaps),max_gap=max(gaps)))
assert len(observed)==27
# Explicit wire bytes for the two attaining schedules, not new transfers.
requests = {'success_DISCOVER': with_crc(bytes([0,0])).hex(),
            'rejected_DISCOVER_LEN24': with_crc(bytes([0,24])+bytes(24)).hex()}
assert requests['success_DISCOVER']==json.loads(raw['transcript'])[0]['request']
print(json.dumps(dict(interval_edges=K, bound_rows=rows,
                      longest_success=max((r for r in rows if 'rejection' not in r['case']),key=lambda r:r['remaining_intervals']),
                      longest_including_rejection=max(rows,key=lambda r:r['remaining_intervals']),
                      oversize_length_latest_from_first=3*K,
                      constructed_requests=requests,
                      constructed_BAD_LENGTH_reply=with_crc(bytes([0x80,0,2])).hex(),
                      archived_exchanges=observed),indent=2))
