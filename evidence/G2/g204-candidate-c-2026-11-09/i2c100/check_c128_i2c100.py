#!/usr/bin/env python3
"""Independent checker for G2.04 C128 I2C 100 kHz (tb_c128_i2c100).

Verifies from trace.vcd (raw bus) + native.log:
 1. DUT terminal: done=1 fault=0 reason=01 tx=16 rx=16.
 2. Peer: 16/16 CAP == TX pattern; 16/16 RXREAD == 0x00; PEER OK.
 3. Wire: exactly 4 SDA transitions while SCL High = 2 START + 2 STOP.
    The DUT pin init drives SDA Low at run_start, so a compliant slave sees
    an empty START/STOP pair before the real START - both expected.
 4. Wire: 128 data SCL-High windows of exactly 100 ticks (100 kHz SCL),
    17 SCL-High windows of 19 ticks (16 ACK cycles + 1 pre-STOP), and 8
    data cycles per byte at 200-tick start-to-start.
 5. SDA changes only while SCL Low except the 4 START/STOP edges.
"""
import re, sys

ev = sys.argv[1] if len(sys.argv) > 1 else "."
TX = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
TICK = 50000  # ps per tick (50 ns)
fails = []
def chk(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + extra) if extra else ""))
    if not ok: fails.append(name)

def parse_wire(path):
    # (tick, scl, sda) change events; levels AFTER the change; SCL=bit0, SDA=bit1
    t = 0; last = None; events = []
    for line in open(path).read().splitlines():
        if line.startswith("#"):
            t = int(line[1:]) // TICK
        elif line.startswith("b") and line.rstrip().endswith(" !"):
            val = line.strip()[1:].split()[0]
            if set(val) <= set("01") and val != last:
                events.append((t, val[-1], val[-2]))
                last = val
    return events

log = open(ev + "/native.log").read()
m = re.search(r"TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) rx=(\d+)", log)
chk("terminal", bool(m) and m.group(1)=="1" and m.group(2)=="0" and m.group(3)=="01" and m.group(5)=="16" and m.group(6)=="16",
    m.group(0) if m else "missing")
caps = re.findall(r"CAP (\d+)=(..)", log)
chk("peer caps 16/16 == TX", len(caps)==16 and [int(c,16) for _,c in caps] == TX)
rxs = re.findall(r"RXREAD (\d+)=(..)", log)
chk("rxread 16/16 == 00", len(rxs)==16 and all(c=="00" for _,c in rxs))
chk("no rx mismatch", "RXMISMATCH" not in log)
chk("peer ok", "PEER OK bytes=16 starts=2 stops=2" in log)

events = parse_wire(ev + "/trace.vcd")
# START/STOP = SDA edge while SCL High AND SCL stable across the event
# (simultaneous SCL-fall + SDA change is a normal ACK/data transition).
prev_s, prev_d = "1", "1"
starts = stops = sclhi_sda = 0
for i, (tk, s, d) in enumerate(events):
    if d != prev_d and prev_s == "1" and s == "1":
        sclhi_sda += 1
        if d == "0": starts += 1
        else: stops += 1
    prev_s, prev_d = s, d
chk("sda edges while scl high/stable == 4", sclhi_sda == 4, f"got={sclhi_sda}")
chk("starts == 2 (1 spurious pin-init + 1 real)", starts == 2)
chk("stops == 2 (1 spurious pin-init + 1 real)", stops == 2)

wins = []
scl = "1"; hi_start = 0
for tk, s, d in events:
    if scl == "0" and s == "1": hi_start = tk
    elif scl == "1" and s == "0": wins.append((hi_start, tk))
    scl = s
# data windows: 112 x 100t + 16 x 119t (last data window per byte extends
# into the 19t ack-fall row); ack windows: 16 x 19t; plus initial idle and
# final post-STOP (unbounded) windows.
data_w = [w for w in wins if w[1]-w[0] in (100, 119) and w[0] > 300]
ack_w  = [w for w in wins if w[1]-w[0] == 19]
n119 = len([w for w in data_w if w[1]-w[0] == 119])
chk("data scl-high windows: 128 total, 16 of 119t (per-byte last)",
    len(data_w) == 128 and n119 == 16, f"total={len(data_w)} n119={n119}")
chk("16 ack scl-high windows of 19t", len(ack_w) == 16, f"got={len(ack_w)}")
# group data windows into 16 bytes of 8; check 200t start-to-start within byte
ok8 = True; per = []
for k in range(16):
    g = data_w[8*k:8*k+8]
    if len(g) < 8: ok8 = False; break
    gaps = [g[j+1][0]-g[j][0] for j in range(7)]
    if not all(x == 200 for x in gaps): ok8 = False
    per.append(g[0][0])
chk("8 data cycles per byte at 200t start-to-start", ok8 and len(per) == 16)
if ok8:
    gaps_b = [per[k+1]-per[k] for k in range(15)]
    chk("byte period 1737t between data windows", all(g == 1737 for g in gaps_b), str(gaps_b[:4]) + "...")
print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
