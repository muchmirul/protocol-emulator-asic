#!/usr/bin/env python3
"""Decode the retained B17 TX run as nominal 115200 8N1, not with the fixture's peer."""
from bisect import bisect_right
from fractions import Fraction
from pathlib import Path
import binascii
import hashlib
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CASE = ROOT/'evidence/G5/g501-adversarial-seeded-2026-11-19/out/h1-uart-midrun'
for path, digest in json.loads((HERE/'inputs.json').read_text()).items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest

# Decode the generated host frames, including CRCs and the fresh image after reset.
tb = (CASE/'tb.sv').read_text()
frames = [bytes.fromhex(h) for h in re.findall(r"fdata\[\d+\]=224'h([0-9a-f]{56})",tb)]
images = []; arms = []; img = bytearray()
for f in frames:
    end = 2+f[1]
    assert binascii.crc_hqx(f[:end],65535) == int.from_bytes(f[end:end+2],'little')
    if f[0]==16: img = bytearray()
    if f[0]==17:
        assert int.from_bytes(f[2:4],'little') == len(img)
        img.extend(f[4:end])
    if f[0]==18: images.append(bytes(img))
    if f[0]==32: arms.append(f[4:end])
golden = ROOT/'evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_tx/image.bin'
assert images==[golden.read_bytes()]*2 and len(arms)==2 and arms[0]==arms[1]
expected = arms[-1]
head,body = (CASE/'trace.vcd').read_text().split('$enddefinitions $end',1)
assert re.search(r'\$timescale\s+1ps\s+\$end',head)
def request_stream(head, body):
    names = {'hnib', 'hvalid', 'hready'}
    ids = {s[3]:s[4] for s in (l.split() for l in head.splitlines())
           if s and s[0]=='$var' and s[4] in names}
    assert set(ids.values()) == names
    updates = {}; t = 0
    for line in body.splitlines():
        if line.startswith('#'): t = int(line[1:]); continue
        if line.startswith('b'): bits, sym = line[1:].split()
        elif line[:1] in ('0','1','x','z'): bits, sym = line[0], line[1:]
        else: continue
        if sym in ids: updates.setdefault(t,{})[ids[sym]] = int(bits,2) if not set(bits)-{'0','1'} else None
    # The TB clock starts low and toggles every 25 ns. Sample *before* each rising edge.
    state = {}; it = iter(updates.items()); item = next(it,None); nibs = []
    for clk in range(25000,max(updates)+50001,50000):
        while item and item[0]<clk:
            state.update(item[1]); item = next(it,None)
        if state.get('hvalid') and state.get('hready'): nibs.append(state['hnib'])
    assert len(nibs)%2==0
    return bytes(lo | (hi<<4) for lo,hi in zip(nibs[::2],nibs[1::2]))

wire_requests = request_stream(head,body)
assert wire_requests == b''.join(f[:4+f[1]] for f in frames)

ids = {s[3]:s[4] for s in (l.split() for l in head.splitlines()) if s and s[0]=='$var' and s[4] in ('raw_pins','uo','pin_oe','peer_oe','pin_value')}
assert len(ids)==5
changes={}
for line in body.splitlines():
    if line.startswith('#'): t = int(line[1:])
    elif line.startswith('b'):
        bits,sym=line[1:].split()
        if sym in ids: changes.setdefault(t,{})[ids[sym]]=int(bits,2) if not set(bits)-{'0','1'} else None
state={}; runs=[]; run=None
for t,update in changes.items():
    old=state.copy(); state.update(update)
    on=bool((state.get('uo') or 0)&64)
    if on and run is None: run={'begin':t,'edges':[]}
    if run is None: continue
    if on:
        assert state['pin_oe']==1 and state['peer_oe']==0 and state['raw_pins']&1==state['pin_value']&1
        if (state['raw_pins']^old['raw_pins'])&1: run['edges'].append((t,state['raw_pins']&1))
    else:
        run.update(end=t,final_oe=state['pin_oe']); runs.append(run); run=None
assert len(runs)==2 and run is None
r=runs[1]; edge=r['edges']; times=[t for t,b in edge]; T=Fraction(10**12,115200)
def sample(t):
    return edge[bisect_right(times,t)-1][1]
starts=[]; data=[]; stops=[]
# Arm for the next falling edge only after sampling the previous stop at 9.5T.
for t,b in edge:
    if b!=0 or (starts and t<=starts[-1]+19*T/2): continue
    assert sample(t+T/2)==0
    starts.append(t)
    data.append(sum(sample(t+(3+2*k)*T/2)<<k for k in range(8)))
    stops.append(sample(t+19*T/2))
log=(CASE/'native.log').read_text()
cap=bytes(int(s,16) for s in re.findall(r'^CAP uart_tx=\d+ sr=([0-9a-f]{2}) stop=1$',log,re.M))
assert cap==expected and len(starts)==len(expected)==16
assert 'WAITEND rerun_run_uart_tx wt=29115 running=0 done=1 fault=0 ticks=29113 tx=16 rx=0 reason=01' in log
assert edge[-1][1]==1 and r['final_oe']==0
# Bound adjacent starts generously: slowest selected local baud, plus 0.04T
# differential displacement (each of the two start edges can be off its grid by 0.02T).
max_adjacent = Fraction(1004,100) * T / Fraction(995,1000)
intervals = [b-a for a,b in zip(starts,starts[1:])]
driven_high = r['end']-edge[-1][0]
span = r['end']-starts[0]
# With final wire bit low here, the last rise marks the beginning of stop.
assert sample(starts[-1]+17*T/2)==0 and starts[-1]+17*T/2 < edge[-1][0] < starts[-1]+19*T/2
checks = dict(payload=bytes(data)==expected, stop_samples=all(stops),
              full_final_stop=driven_high >= T, first_start_to_release=span <= 1_500_000_000,
              adjacent_starts=all(dt<=max_adjacent for dt in intervals))
out = dict(baud=115200, unit='ps', interrupted_run=[runs[0]['begin'],runs[0]['end']],
           run_start=r['begin'], first_start=starts[0], last_start=starts[-1],
           last_stop_rise=edge[-1][0], run_end_oe_release=r['end'], driven_final_high=driven_high,
           first_start_to_release=span, starts=starts, frame_intervals=intervals,
           expected_hex=expected.hex(), legacy_cap_hex=cap.hex(), nominal_lsb_hex=bytes(data).hex(),
           stop_samples=stops, mismatch_indices=[i for i,(a,b) in enumerate(zip(data,expected)) if a!=b],
           accepted_request_bytes=len(wire_requests), input_crc_frames=len(frames),
           image_sha256=hashlib.sha256(images[-1]).hexdigest(), checks=checks)
print(json.dumps(out,indent=2))
if '--strict' in sys.argv and not all(checks.values()): sys.exit(2)
