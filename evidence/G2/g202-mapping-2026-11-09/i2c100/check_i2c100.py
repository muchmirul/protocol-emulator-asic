#!/usr/bin/env python3
"""Independent checker for the I2C 100 kHz mapping (evidence/G2/g202-mapping-2026-11-09/i2c100).
Recomputes the full expected FIRE schedule from the A32 timing model
(row cost 7 ticks; WAIT N cost 7+N with condition true at arrival) and the
program structure, then verifies: exact FIRE ticks, peer-captured bytes,
START/STOP, TERMINAL state, and the 200-tick SCL period (100 kHz)."""
import re, sys

LOG = sys.argv[1] if len(sys.argv) > 1 else "native.log"
TX = [0x00,0xFF,0xA5,0x5A,0x0F,0xF0,0x81,0x7E,0x3C,0xC3,0x55,0xAA,0x01,0xFE,0x2D,0xD2]
BIT = 200                      # ticks per SCL cycle
P = 28 + 9*BIT                   # byte period (21 overhead + 9 SCL cycles + 7 LOOP)
RUN = 42 + 15*P + P + 35         # END tick
WAITCOST = 7 + (BIT - 35)        # WAIT row cost (N = BIT-35)

text = open(LOG).read()
fires = [(int(m.group(1)), int(m.group(2)), int(m.group(3),16))
         for m in re.finditer(r"^FIRE now=(\d+) row=(\d+) op=([0-9a-f]+)$", text, re.M)]
caps = [(int(m.group(1)), int(m.group(2),16)) for m in re.finditer(r"^CAP (\d+)=([0-9a-f]{2})$", text, re.M)]
terminal = re.search(r"^TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) run_ticks=(\d+) consumed_tx=(\d+) rx_count=(\d+)", text, re.M)
assert "PEER START" in text, "no PEER START"
assert "PEER STOP" in text, "no PEER STOP"

# --- expected schedule -------------------------------------------------
exp = []
for r, t in [(0,7),(1,14),(2,21),(3,28),(4,35)]:
    exp.append((t, r, {0:0x11,1:0x0c,2:0x01,3:0x01,4:0x02}[r]))
for k in range(16):
    B = 42 + P*k
    exp += [(B,5,0x04),(B+7,6,0x00),(B+14,7,0x05)]
    for j in range(8):
        base = B+21+BIT*j
        exp += [(base,8+5*j,0x06),(base+7,9+5*j,0x07),(base+14,10+5*j,0x01),
                (base+14+WAITCOST,11+5*j,0x14),(base+14+WAITCOST+7,12+5*j,0x01)]
    a = B+21+8*BIT
    exp += [(a,48,0x03),(a+7,49,0x06),(a+14,50,0x01),(a+14+WAITCOST,51,0x14),(a+14+WAITCOST+7,52,0x01)]
    exp.append((B+P-7,53,0x0d))
B15 = 42+P*15
for m, r in enumerate([(54,0x03),(55,0x06),(56,0x01),(57,0x03),(58,0x06),(59,0x15)]):
    exp.append((B15+P-7+7*(m+1), r[0], r[1]))

assert len(exp)==len(fires)==795, f"fire count {len(fires)} != 795 or exp {len(exp)}"
bad = [(i,e,f) for i,(e,f) in enumerate(zip(exp,fires)) if e!=f]
assert not bad, f"schedule mismatch: {bad[:5]}"

# --- peer capture ------------------------------------------------------
assert len(caps)==16, f"CAP count {len(caps)}"
assert [n for n,_ in caps]==list(range(16)), "CAP indices not 0..15"
mism = [(i,hex(c),hex(TX[i])) for i,(n,c) in enumerate(caps) if c!=TX[i]]
assert not mism, f"CAP mismatches: {mism}"

# --- SCL period --------------------------------------------------------
scl_hi = [t for t,r,o in fires if o==0x01 and r in (10,15,20,25,30,35,40,45,50)]
gapseq = [b-a for a,b in zip(scl_hi, scl_hi[1:])]
# 8 within-byte gaps of BIT per byte, plus 15 byte-boundary gaps (BIT + 28 overhead)
assert gapseq.count(BIT)==16*8 and gapseq.count(BIT+28)==15 and set(gapseq)=={BIT,BIT+28}, f"SCL gaps {set(gapseq)}"

# --- terminal ----------------------------------------------------------
d,f,rs,rt,ct,rc = map(int, terminal.groups())
assert (d,f,ct,rc)==(1,0,16,0), f"terminal {d} {f} {ct} {rc}"
assert rt==RUN, f"run_ticks {rt} != {RUN}"
assert not re.search(r"^FATAL", text, re.M), "FATAL in log"
print(f"PASS fires=795 caps=16/16 scl_period={BIT} baud={20000000//BIT} run_ticks={rt}")
