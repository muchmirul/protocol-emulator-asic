#!/usr/bin/env python3
"""Independent checker for G2.04 C128 I2C repeated-start test (tb_c128_i2c_rs).

Wire protocol: START (pin-init) -> byte 0x05 (ACK) -> repeated START ->
byte 0xA4 (8 data bits, then STOP without an ACK cycle).
Verifies from trace.vcd (raw bus) + native.log:
 1. DUT terminal: done=1 fault=0 reason=01 tx=2 rx=0.
 2. Peer: CAP 0=05, CAP 1=a4; PEER OK bytes=2 starts=2 stops=1.
 3. Wire: exactly 3 SDA edges while SCL High & stable = 2 START (pin-init +
    repeated) + 1 STOP. The repeated START sits between byte 0's ACK cycle
    and byte 1's first data rise; no STOP between the bytes.
 4. Wire: 16 data SCL-High windows of 100t (100 kHz), 8 per byte at 200t
    start-to-start; 1 ACK window of 19t (byte 0 only); 1 repeated-START
    SCL-High window (~20t); SDA sample at each data rise == byte bits.
"""
import re, sys

ev = sys.argv[1] if len(sys.argv) > 1 else "."
TX = [0x05, 0xa4]
TICK = 50000
fails = []
def chk(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + extra) if extra else ""))
    if not ok: fails.append(name)

def parse_wire(path):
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
chk("terminal", bool(m) and m.group(1)=="1" and m.group(2)=="0" and m.group(3)=="01" and m.group(5)=="2" and m.group(6)=="0",
    m.group(0) if m else "missing")
caps = re.findall(r"CAP (\d+)=(..)", log)
chk("peer caps 2/2 == TX", len(caps)==2 and [int(c,16) for _,c in caps] == TX, str(caps))
chk("peer ok", "PEER OK bytes=2 starts=2 stops=1" in log)

events = parse_wire(ev + "/trace.vcd")
prev_s, prev_d = "1", "1"
starts = stops = sclhi_sda = 0
ssd = []  # (tick, 'S'|'P')
for i, (tk, s, d) in enumerate(events):
    if d != prev_d and prev_s == "1" and s == "1":
        sclhi_sda += 1
        ssd.append((tk, "S" if d == "0" else "P"))
        if d == "0": starts += 1
        else: stops += 1
    prev_s, prev_d = s, d
chk("sda edges while scl high/stable == 3", sclhi_sda == 3, f"got={sclhi_sda} {ssd}")
chk("starts == 2 (pin-init + repeated)", starts == 2)
chk("stops == 1 (final)", stops == 1)
chk("edge order START,START,STOP", [x[1] for x in ssd] == ["S","S","P"], str(ssd))

wins = []
scl = "1"; hi_start = 0
for tk, s, d in events:
    if scl == "0" and s == "1": hi_start = tk
    elif scl == "1" and s == "0": wins.append((hi_start, tk))
    scl = s
data_w = [w for w in wins if w[1]-w[0] in (100, 119) and w[0] > 300]
data_w.sort()
ack_w  = [w for w in wins if w[1]-w[0] == 19]
rs_w   = []
if data_w:
    for w in wins:
        if 19 < w[1]-w[0] < 60 and w[1] < data_w[-1][0]: rs_w.append(w)
n119 = len([w for w in data_w if w[1]-w[0] == 119])
chk("15 bounded data windows (14x100t + byte0-last 119t)", len(data_w) == 15 and n119 == 1, f"total={len(data_w)} n119={n119}")
# byte 1 last data window is unbounded (SCL stays High into the STOP)
last_scl_hi = max(w[0] for w in wins if w[0] > 300)
# byte 1's last data rise: SCL never falls again (run ends SCL High)
last_ev = events[-1]
chk("trace ends with SCL High (byte1 last into STOP)", last_ev[1] == "1", str(last_ev))
scl_rises = [events[i][0] for i in range(1, len(events)) if events[i][1]=="1" and events[i-1][1]=="0"]
chk("last scl rise at 3619 (byte1 r8)", scl_rises[-1] == 3619, str(scl_rises[-3:]))
chk("1 ack scl-high window of 19t (byte 0 only)", len(ack_w) == 1, f"got={len(ack_w)}")
chk("1 repeated-start scl-high window (~20t)", len(rs_w) == 1, str(rs_w))
# repeated START edge inside the rs window, after byte 0 ack, before byte 1 r1
rs_edge = [t for t,k in ssd if k=="S" and t > 300]
chk("repeated START inside rs window, between bytes",
    len(rs_edge)==1 and rs_w and rs_w[0][0] < rs_edge[0] < data_w[8][0], f"rs={rs_edge} win={rs_w}")
# byte 0 ends (ack window) before rs window; byte 1 starts after
chk("ordering byte0-ack < rs < byte1-r1",
    ack_w[0][1] < rs_w[0][0] < data_w[8][0])
# 200t start-to-start across all 15 bounded data windows
starts15 = [w[0] for w in data_w]
gaps15 = [starts15[j+1]-starts15[j] for j in range(len(starts15)-1)]
intra = gaps15[:7] + gaps15[8:]
chk("200t start-to-start within each byte (14 gaps)", all(x == 200 for x in intra), str(intra))
chk("byte-boundary gap (ack+rs) == 379t", gaps15[7] == 379, f"got={gaps15[7]}")
chk("byte period r1-to-r1 == 1779t", starts15[8]-starts15[0] == 1779, f"got={starts15[8]-starts15[0]}")
# SDA values at the 15 bounded rises + the final (unbounded) rise
rise_t = starts15 + [3619]
level = "1"
def sda_at(tq):
    lv = "1"
    for tk, s, d in events:
        if tk > tq: break
        lv = d
    return lv
bits = [sda_at(tq) for tq in rise_t]
b0 = int("".join(bits[0:8]), 2); b1 = int("".join(bits[8:16]), 2)
chk("wire bytes == TX pattern", (b0, b1) == tuple(TX), f"got=({b0:#04x},{b1:#04x}) want={TX}")
# no SDA change inside any data window (bits stable during SCL High)
bad = 0
for (a, b) in data_w:
    lv = "1"
    for tk, s, d in events:
        if tk >= b: break
        if tk > a and d != lv: bad += 1
        lv = d
chk("no sda changes inside data windows", bad == 0)
print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
