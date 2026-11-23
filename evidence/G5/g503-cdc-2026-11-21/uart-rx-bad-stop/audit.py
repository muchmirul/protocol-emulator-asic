#!/usr/bin/env python3
"""Score the archived B16 g6 break and inspect related images. No simulation."""
from bisect import bisect_right
from pathlib import Path
import binascii
import hashlib
import json
import re
import sys

here = Path(__file__).resolve().parent
root = here.parents[3]
g401 = root/'evidence/G4/g401-uart-2026-11-16'
case = g401/'out/g6-framing-error'
for name, digest in json.loads((here/'inputs.json').read_text()).items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest() == digest
head,body = (case/'trace.vcd').read_text().split('$enddefinitions $end')
assert re.search(r'\$timescale\s+1ps\s+\$end',head)
names = {'raw_pins','peer_oe','pin_oe','running','fault','rx_count','reason','done'}
ids = {s[3]:s[4] for s in (l.split() for l in head.splitlines()) if s and s[0]=='$var' and s[4] in names}
v = {n:{} for n in names}
for line in body.splitlines():
    if line.startswith('#'): t = int(line[1:]); continue
    if line.startswith('b'): bits,sym = line[1:].split()
    elif line[:1] in ('0','1','x','z'): bits,sym=line[0],line[1:]
    else: continue
    if sym in ids: v[ids[sym]][t] = None if set(bits)-{'0','1'} else int(bits,2)

def at(name,t):
    times=list(v[name]); idx=bisect_right(times,t)-1
    assert idx>=0
    return v[name][times[idx]]

def first(name,val,after=-1):
    return next(t for t,x in v[name].items() if t>after and x==val)

run=first('running',1); fault=first('fault',1); start=first('peer_oe',1,run)
bit=174*50000; frames=[]
for n in range(3):
    s=start+10*n*bit
    assert at('raw_pins',s-1)&1 and not at('raw_pins',s)&1
    samples=[at('raw_pins',s+(2*k+3)*bit//2)&1 for k in range(8)]
    stop=s+9*bit
    frames.append(dict(start_ps=s,data_in_time_order=''.join(map(str,samples)),
                       stop_begin_ps=stop,stop_center_ps=stop+bit//2,stop_high=at('raw_pins',stop+bit//2)&1))
assert [f['stop_high'] for f in frames]==[1,1,0]
bad=frames[-1]['stop_begin_ps']; center=frames[-1]['stop_center_ps']; release=first('peer_oe',0,bad)
assert bad in v['raw_pins'] and not at('raw_pins',bad)&1 and release>fault
assert not any(x&1 for t,x in v['raw_pins'].items() if bad<=t<release)
assert all(at('pin_oe',t)==0 for t in [run,fault,*[k for k in v['pin_oe'] if run<k<fault]])
counts=[(t,x) for t,x in v['rx_count'].items() if run<t<=fault];assert [x for t,x in counts]==[1,2]
assert at('running',fault-1)==1 and at('running',fault)==0
log=(case/'native.log').read_text()
replies={int(i):(int(st,16),int(ln,16),bytes.fromhex(data),int(crc)) for i,st,ln,data,crc in re.findall(r'^FRAME (\d+) status=(\w+) len=(\w+) result=(\w+) crcok=(\d+)$',log,re.M)}
assert len(replies)==45 and all(r[0]==0 and r[3]==1 for r in replies.values())
stat=int.from_bytes(replies[21][2][:16],'little'); reason=at('reason',fault)
assert stat>>12&255==reason and stat>>75&31==2 and stat&15==8
fdata=[bytes.fromhex(d) for d in re.findall(r"fdata\[\d+\]=224'h([0-9a-f]{56})",(case/'tb.sv').read_text())]
imgs=[];ops=[]
for f in fdata:
    op=f[0];ops.append(op);end=2+f[1]
    assert binascii.crc_hqx(f[:end],65535)==int.from_bytes(f[end:end+2],'little')
    if op==16: img=bytearray()
    if op==17:
        assert int.from_bytes(f[2:4],'little')==len(img); img.extend(f[4:end])
    if op==18: imgs.append(bytes(img))
assert ops[20:24]==[33,1,2,16] and ops[42:]==[33,34,127]
images={'g6-fast':g401/'tools/goldens/uart_rx_fastlimit/image.bin','normal':g401/'tools/goldens/uart_rx/image.bin',
        'separate-P0':here.parent/'uart-rx-first-byte-fit/image/image.bin','P1-static':here.parent/'uart-p1-mapping/image/image.bin'}
assert imgs==[images[k].read_bytes() for k in ('g6-fast','normal')]
rows={}
for name,path in images.items():
    blob=path.read_bytes(); words=[int.from_bytes(blob[i:i+16],'little') for i in range(0,len(blob),16)]
    w=words[5]; arg=(w>>90)&0xfffff; scalar=[(a>>111)&31 for a in words if a>>124==0]
    assert (w>>124,(w>>111)&31,arg>>6,arg>>5&1,w>>120&15)==(0,20,2,0,6)
    assert words[6]>>124==0 and (words[6]>>111)&31==8 and 22 not in scalar
    rows[name]=dict(row5_raw=f'{w:032x}',cond=arg&31,stable_ticks=arg>>6,row0_limit=(words[0]>>90)&0xfffff,
                    row7_op=(words[7]>>111)&31,row7_arg=(words[7]>>90)&0xfffff,programmed_fault_rows=0)
out=dict(timescale='ps',run=run,frames=frames,fault=fault,reason_hex=f'{reason:02x}',rx_count_changes=counts,
         bad_stop_to_fault=fault-bad,stop_center_to_fault=fault-center,run_ticks=(fault-run)//50000,
         peer_release=release,partial=stat>>7&1,image_valid=stat>>4&1,armed=stat>>5&1,first_run_read_rx=False,
         recovery_rx16=replies[43][2][:replies[43][1]].hex(),host_reply_crc_passes=len(replies),images=rows)
print(json.dumps(out,indent=2))
if '--strict' in sys.argv and reason!=0x18: sys.exit(2)
