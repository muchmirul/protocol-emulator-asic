#!/usr/bin/env python3
"""Independent checker for the B64 UART TX mapping (G2.03).
Verifies: 16/16 peer-captured bytes (8N1 LSB-first), all stop bits, TERMINAL
state, and the 174-tick bit period within each byte from the ACT fire log."""
import re, sys
LOG = sys.argv[1] if len(sys.argv)>1 else "native.log"
TX=[0x00,0xFF,0xA5,0x5A,0x0F,0xF0,0x81,0x7E,0x3C,0xC3,0x55,0xAA,0x01,0xFE,0x2D,0xD2]
BIT=174
text=open(LOG).read()
caps=[(int(m.group(1)),int(m.group(2),16),int(m.group(3)))
      for m in re.finditer(r"^CAP (\d+)=([0-9a-f]{2}) stop=(\d)",text,re.M)]
term=re.search(r"^TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) peer=(\d)",text,re.M)
assert not re.search(r"REJECT|FATAL",text,re.M), "REJECT/FATAL in log"
# captures
assert [c[0] for c in caps]==list(range(16)), f"CAP indices {[c[0] for c in caps]}"
mism=[(i,hex(c[1]),hex(TX[i])) for i in range(16) if caps[i][1]!=TX[i]]
assert not mism, f"byte mismatches {mism}"
assert all(c[2]==1 for c in caps), "a stop bit was not 1"
# terminal
d,f,rs,rt,tx,peer=map(int,term.groups())
assert (d,f,tx,peer)==(1,0,16,1), f"terminal {d} {f} {tx} {peer}"
# bit timing from ACT log: bit rows start=4, data 6..13, stop=15
acts=[(int(m.group(1)),int(m.group(2))) for m in re.finditer(r"^ACT (\d+) pc=(\d+)",text,re.M)]
bitpcs={4,6,7,8,9,10,11,12,13,15}
bitseq=[t for t,pc in acts if pc in bitpcs]
# 16 bytes x 10 bits = 160 bit events
assert len(bitseq)==160, f"bit events {len(bitseq)} != 160"
for b in range(16):
    seg=bitseq[b*10:(b+1)*10]
    gaps=[y-x for x,y in zip(seg,seg[1:])]
    assert gaps==[BIT]*9, f"byte {b} gaps {gaps}"
print(f"PASS bytes=16/16 stops=16/16 bit_period={BIT} run_ticks={rt}")
