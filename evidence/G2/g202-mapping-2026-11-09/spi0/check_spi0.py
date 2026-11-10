#!/usr/bin/env python3
"""Independent checker for the A32 SPI mode-0 full-duplex mapping (spi0).
Verifies against program.json + peer spec: FIRE schedule (616 events),
peer MOSI capture (16 bytes), DUT RX readback (16 bytes), TERMINAL fields,
and the SCK edge grid (128 rises, 28 ticks/bit = 714,286 baud)."""
import json, re, sys, pathlib
d = pathlib.Path(__file__).resolve().parent
prog = json.load(open(d/'program.json'))
rows = prog['rows']; n = len(rows)
assert n == 46
log = open(d/'native.log').read().splitlines()
fires = [(int(m.group(1)), int(m.group(2))) for l in log
         if (m:=re.match(r'FIRE now=(\d+) row=(\d+) op=(\w+)', l))]
caps = {int(m.group(1)): int(m.group(2),16) for l in log
        if (m:=re.match(r'CAP (\d+)=(\w+)', l))}
rxs  = {int(m.group(1)): int(m.group(2),16) for l in log
        if (m:=re.match(r'RXREAD (\d+)=(\w+)', l))}
term = next((l for l in log if l.startswith('TERMINAL')), '')
tx   = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
miso = [0x80+k for k in range(16)]
errs = []
# 1) FIRE schedule
exp = [(7,0),(14,1),(21,2),(28,3),(35,4),(42,5)]
for k in range(16):
    B = 49+266*k
    exp += [(B,6),(B+7,7),(B+14,8),(B+21,9)]
    for j in range(8):
        exp += [(B+28+28*j,10+4*j),(B+35+28*j,11+4*j),(B+42+28*j,12+4*j),(B+49+28*j,13+4*j)]
    exp += [(B+252,42),(B+259,43)]
exp += [(4305,44),(4312,45)]
if fires != exp:
    i = next((i for i in range(min(len(fires),len(exp))) if fires[i]!=exp[i]), min(len(fires),len(exp)))
    errs.append(f'FIRE schedule: got {len(fires)}, want {len(exp)}; first diff at {i}: got {fires[i] if i<len(fires) else None}, want {exp[i] if i<len(exp) else None}')
# 2) fired op matches program op
oplog = [(int(m.group(1)), int(m.group(2)), int(m.group(3),16)) for l in log
         if (m:=re.match(r'FIRE now=(\d+) row=(\d+) op=(\w+)', l))]
for (tick,row,op) in oplog:
    if op != rows[row]['op']:
        errs.append(f'op mismatch at fire {tick}: row {row} op {op:#x} != program {rows[row]["op"]:#x}')
        break
# 3) peer capture == DUT TX bytes
if caps != dict(enumerate(tx)):
    errs.append(f'CAP mismatch: got {[hex(caps.get(k,0)) for k in range(16)]}, want {[hex(v) for v in tx]}')
# 4) DUT RX == peer MISO bytes
if rxs != dict(enumerate(miso)):
    errs.append(f'RXREAD mismatch: got {[hex(rxs.get(k,0)) for k in range(16)]}, want {[hex(v) for v in miso]}')
# 5) TERMINAL
want = dict(done=1,fault=0,reason=1,run_ticks=4312,consumed_tx=16,rx_count=16)
got = {k:int(v) for k,v in re.findall(r'(\w+)=([0-9]+)', term) if k in want}
for k,v in want.items():
    if got.get(k) != v:
        errs.append(f'TERMINAL {k}: got {got.get(k)}, want {v}')
# 6) SCK grid from VCD
text = open(d/'trace.vcd').read()
body = text[text.find('$enddefinitions'):]
tr=[]; t=0.0
for l in body.splitlines():
    if l.startswith('#'): t=float(l[1:])/50000
    elif re.search(r'^b[01]+ !$', l): tr.append((t,l[2:-2]))
prev=None; cs=None; rises=[]
for t,v in tr:
    b=int(v,2); sck=b&1
    if prev is not None:
        if cs is None and (prev>>3)&1 and not((b>>3)&1): cs=t
        if sck and not (prev&1): rises.append(t-cs+21)
    prev=b
exp_rises=[49+266*k+35+28*j for k in range(16) for j in range(8)]
if len(rises)!=128:
    errs.append(f'SCK rises: {len(rises)} != 128')
else:
    bad=[(round(a),b) for a,b in zip(rises,exp_rises) if abs(a-b)>0.5]
    if bad: errs.append(f'SCK rise grid off: {bad[:8]}')
    if round(rises[1]-rises[0])!=28: errs.append(f'SCK bit period != 28 ticks')
print('fires:',len(fires),'caps:',len(caps),'rxs:',len(rxs),'sck_rises:',len(rises))
print('TERMINAL:',term)
if errs:
    print('FAIL'); [print(' -',e) for e in errs]; sys.exit(1)
print('PASS: 616/616 fires on schedule; 16/16 CAP == TX bytes; 16/16 RXREAD == peer MISO bytes; '
      'TERMINAL done=1 fault=0 run_ticks=4312; SCK 128 rises on 28-tick grid '
      '(714,286 baud = candidate A maximum; 1 MHz baseline unreachable)')
