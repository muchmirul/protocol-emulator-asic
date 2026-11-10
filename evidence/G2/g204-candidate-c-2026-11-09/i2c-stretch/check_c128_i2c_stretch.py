#!/usr/bin/env python3
"""Independent checker for G2.04 C128 I2C clock-stretch test (tb_c128_i2c_stretch).

Wire protocol (400 kHz): START (pin-init) -> byte 0x05 (8 bits @50t) -> ACK
cycle where the SLAVE stretches: holds SCL Low for 500 ticks on the ACK fall
(the DUT parks on a WAIT row until SCL rises) -> byte 0xA4 (8 bits, then
STOP without an ACK cycle).
Verifies from trace.vcd (raw bus) + native.log:
 1. DUT terminal: done=1 fault=0 reason=01 tx=2 rx=0 (WAIT completed, no
    limit fault despite LIMITABS 100000).
 2. Peer: CAP 0=05, CAP 1=a4; PEER OK bytes=2 starts=1 stops=1; peer
    stretched byte 0 for 500 ticks.
 3. Wire: SCL-Low stretch window of exactly 500t between byte 0's 8th data
    rise and its F10; byte 0's ACK SCL-High window 21t (normal 19t + WAIT
    success offset); data cycles 50t start-to-start (25t SCL High).
 4. Wire: exactly 2 SDA edges while SCL High & stable (pin-init START +
    final STOP); wire bytes == pattern; SDA stable inside data windows.
"""
import re, sys

ev = sys.argv[1] if len(sys.argv) > 1 else "."
TX = [0x05, 0xa4]
STRETCH_TICKS = 500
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
chk("peer stretched byte 0 for 500t", "PEER STRETCH byte=0 ticks=500" in log)
chk("peer ok", "PEER OK bytes=2 starts=1 stops=1" in log)

events = parse_wire(ev + "/trace.vcd")
prev_s, prev_d = "1", "1"
starts = stops = sclhi_sda = 0
ssd = []
for i, (tk, s, d) in enumerate(events):
    if d != prev_d and prev_s == "1" and s == "1":
        sclhi_sda += 1
        ssd.append((tk, "S" if d == "0" else "P"))
        if d == "0": starts += 1
        else: stops += 1
    prev_s, prev_d = s, d
chk("sda edges while scl high/stable == 2", sclhi_sda == 2, str(ssd))
chk("starts == 1 (pin-init), stops == 1 (final)", starts == 1 and stops == 1)
chk("edge order START then STOP", [x[1] for x in ssd] == ["S","P"], str(ssd))

lo_wins = []
scl = "1"; lo_start = 0
for tk, s, d in events:
    if scl == "1" and s == "0": lo_start = tk
    elif scl == "0" and s == "1": lo_wins.append((lo_start, tk))
    scl = s
stretch = [w for w in lo_wins if w[1]-w[0] == STRETCH_TICKS]
chk("scl-low stretch window of exactly 500t", len(stretch) == 1, str(stretch))

hi_wins = []
scl = "1"; hi_start = 0
for tk, s, d in events:
    if scl == "0" and s == "1": hi_start = tk
    elif scl == "1" and s == "0": hi_wins.append((hi_start, tk))
    scl = s
data_w = [w for w in hi_wins if w[1]-w[0] in (25, 44) and w[0] > 300]
data_w.sort()
n44 = len([w for w in data_w if w[1]-w[0] == 44])
chk("15 bounded data windows (14x25t + byte0-last 44t)", len(data_w) == 15 and n44 == 1, f"total={len(data_w)} n44={n44}")
ack_w = [w for w in hi_wins if w[1]-w[0] == 21 and w[0] > 700]
chk("1 ack scl-high window of 21t (stretched cycle)", len(ack_w) == 1, str(ack_w))
if stretch and data_w:
    r8_b0 = data_w[7][0]
    chk("stretch between byte0 r8 and byte1 r1",
        data_w[7][1] <= stretch[0][0] and stretch[0][1] < data_w[8][0],
        f"r8={data_w[7]} stretch={stretch[0]} byte1r1={data_w[8][0]}")
    chk("byte0 r8 window 44t (25t + 19t ack-fall row)", data_w[7][1]-data_w[7][0] == 44)
starts15 = [w[0] for w in data_w]
gaps = [starts15[j+1]-starts15[j] for j in range(len(starts15)-1)]
intra = gaps[:7] + gaps[8:]
chk("50t start-to-start within each byte (14 gaps)", all(x == 50 for x in intra), str(intra))
rise_t = starts15
level = "1"
def sda_at(tq):
    lv = "1"
    for tk, s, d in events:
        if tk > tq: break
        lv = d
    return lv
scl_rises = [events[i][0] for i in range(1, len(events)) if events[i][1]=="1" and events[i-1][1]=="0" and events[i][0] > 300]
scl_rises = [rk for rk in scl_rises if rk != ack_w[0][0]]
chk("16 data scl rises (ack rise excluded)", len(scl_rises) == 16, str(len(scl_rises)))
b0 = int("".join(sda_at(tq) for tq in scl_rises[0:8]), 2)
b1 = int("".join(sda_at(tq) for tq in scl_rises[8:16]), 2)
chk("wire bytes == TX pattern", (b0, b1) == tuple(TX), f"got=({b0:#04x},{b1:#04x})")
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
