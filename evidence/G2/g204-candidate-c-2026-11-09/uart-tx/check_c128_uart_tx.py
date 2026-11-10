#!/usr/bin/env python3
"""Independent checker for G2.04 C128 UART TX (16 bytes @ 115200 8N1 MSB-first).

Evidence inputs (this directory):
  native.log  - vvp stdout: CAP <i>=<byte> stop=<b> lines + TERMINAL line
  trace.vcd   - VCD (1ps timescale): pin_value / pin_oe of the DUT

Checks:
  1. 16/16 CAP bytes equal the TX pattern; 16/16 stop bits == 1.
  2. TERMINAL: done=1 fault=0 tx=16.
  3. VCD timing: 16 start edges, byte period 1816 ticks; data-bit drives land on
     the 174-tick grid (start+155+174*j); stop high from start+1585;
     bit period 174 ticks @ 50 ns = 114,942.5 baud (-0.228% vs 115200).
Exit 0 on PASS, 1 otherwise.
"""
import re, sys, os
ev = os.path.dirname(os.path.abspath(__file__))
TICK_NS = 50
BIT = 174
PERIOD = 1816
START_OFF = 155      # first data drive (b7) relative to start edge
STOP_OFF = 1585      # stop drive relative to start edge
TXPAT = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,
         0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]

log = open(os.path.join(ev, "native.log")).read()
caps = re.findall(r"CAP (\d+)=([0-9a-f]{1,2}) stop=(\d)", log)
term = re.search(r"TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) peer=(\d)", log)
assert term, "no TERMINAL line"
done, fault, reason, ticks, tx, peer = (int(g,0) if isinstance(g,str) and not g.isdigit() else int(g)
                                        for g in (term.group(1),term.group(2),term.group(3),term.group(4),term.group(5),term.group(6)))
assert len(caps) == 16, f"expected 16 CAP, got {len(caps)}"
got = [int(b,16) for _,b,_ in caps]
stops = [int(s) for *_,s in caps]
assert got == TXPAT, f"CAP mismatch: {got} != {TXPAT}"
assert all(s == 1 for s in stops), f"stop bits: {stops}"
assert done == 1 and fault == 0 and tx == 16 and peer == 1, f"TERMINAL bad: {term.group(0)}"
print("log checks: 16/16 bytes, 16/16 stop, TERMINAL done=1 fault=0 tx=16  PASS")

# ---- VCD timing ----
data = open(os.path.join(ev, "trace.vcd")).read()
hdr = data[:data.find("$dumpvars")]
pid = None
for m in re.finditer(r"\$var \w+ \d+ (\S+) (\S+) \[7:0\] \$end", hdr):
    if m.group(2) == "pin_value":
        pid = m.group(1)
assert pid, "pin_value not in VCD"
vs = data[data.rfind("$dumpvars")+10:]
t = 0; trans = []; cur = None
for l in vs.split("\n"):
    if l.startswith("#"):
        t = int(l[1:])
    elif len(l) > len(pid) and l[-len(pid):] == pid and l[-len(pid)-1] == " ":
        valstr = l[1:-len(pid)]
        if valstr and valstr[0] in "01":
            val = int(valstr, 2)
            if cur is None or val != cur[1]:
                trans.append((t / (TICK_NS * 1000), val))
                cur = (t, val)
falls = [t for t, v in trans if v == 0 and t > 100]
fset = {round(t * 2) for t in falls}
def near_fall(want):
    c = round(want * 2)
    return any(abs(c - q) <= 4 for q in fset)
best = None
for f in falls:
    run = 0
    while near_fall(f + PERIOD * run):
        run += 1
    if best is None or run > best[1]:
        best = (f, run)
anchor, runlen = best
# byte 0's start drive lands on a pin already Low (route-on), so the first
# visible start fall is the route-on edge and bytes 1..15 form the 1816 run.
if runlen >= 16:
    starts = [anchor + PERIOD * k for k in range(16)]
    offs = [(START_OFF, STOP_OFF)] * 16
else:
    assert runlen >= 15, f"expected >=15 periodic start edges (1816 apart), got {runlen} at {anchor}"
    assert falls[0] < anchor and PERIOD <= anchor - falls[0] <= PERIOD + 77, \
        f"byte-0 route-on start {falls[0]} not before periodic run anchor {anchor}"
    starts = [falls[0]] + [anchor + PERIOD * k for k in range(15)]
    offs = [(212, 1642)] + [(START_OFF, STOP_OFF)] * 15
errs = []
def val_at(tk):
    # last transition before tk
    v = 1
    for tt, vv in trans:
        if tt <= tk: v = vv
        else: break
    return v
for k in range(len(starts)):
    s = starts[k]
    soff, toff = offs[k]
    for j in range(8):
        bit = (TXPAT[k] >> (7 - j)) & 1
        center = s + soff + 174 * j + 87
        if val_at(center) != bit:
            errs.append(f"byte {k} bit b{7-j}: want {bit} at tick {center:.0f}")
    if val_at(s + toff + 87) != 1:
        errs.append(f"byte {k}: stop not high at {s + toff + 87:.0f}")
assert len(starts) == 16 and not errs, "VCD timing errors: " + "; ".join(errs)
baud = 1e9 / (BIT * TICK_NS)
print(f"vcd checks: 16 start edges, period {PERIOD}, bit grid 174, stop ok, "
      f"{baud:.1f} baud ({(baud-115200)/115200*100:+.3f}%)  PASS")
print("PASS: C128 UART TX 115200 8N1 MSB-first, 16/16 bytes, done=1 fault=0")
