#!/usr/bin/env python3
"""Independent checker for G2.04 C128 I2C conditional NACK/ACK test, NACK run.

DUT: 1 byte (0x05), then samples the peer's ACK/NACK on the ACK SCL-High
(CMP cond=SDA -> flag; BRANCH on flag).
  ACK run:   peer drives ACK Low -> DUT takes the STOP path -> END reason=01,
             wire has a final STOP, peer CAPs the byte on the ACK F10.
  NACK run:  peer releases SDA (NACK High) -> DUT aborts -> END reason=02,
             wire has NO STOP (run ends SCL High, SDA High), peer CAPs the
             in-flight byte at finish.
Verifies from trace.vcd + native.log: terminal reason, peer CAP/START/STOP
count, SDA-edge count while SCL High, data windows (400 kHz, 25t SCL High),
ACK SCL-High window 57t (CMP+BRANCH rows), and the wire byte value.
"""
import re, sys

ev = sys.argv[1] if len(sys.argv) > 1 else "."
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
chk("terminal (reason=02)", bool(m) and m.group(1)=="1" and m.group(2)=="0" and m.group(3)=="02" and m.group(5)=="1" and m.group(6)=="0",
    m.group(0) if m else "missing")
caps = re.findall(r"CAP (\d+)=(..)", log)
chk("peer cap 0 == 05", len(caps)==1 and caps[0]==("0","05"), str(caps))
chk("peer ok line", "PEER OK-NACK bytes=1 starts=1 stops=0" in log)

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
chk("sda edges while scl high/stable == 1", sclhi_sda == 1, str(ssd))
chk("starts == 1", starts == 1)
chk("stops == 0", stops == 0)

hi_wins = []
scl = "1"; hi_start = 0
for tk, s, d in events:
    if scl == "0" and s == "1": hi_start = tk
    elif scl == "1" and s == "0": hi_wins.append((hi_start, tk))
    scl = s
data_w = [w for w in hi_wins if w[1]-w[0] in (25, 44) and w[0] > 300]
data_w.sort()
n44 = len([w for w in data_w if w[1]-w[0] == 44])
chk("8 data windows (7x25t + last 44t into ack fall)", len(data_w) == 8 and n44 == 1, f"total={len(data_w)} n44={n44}")
# NACK run: after the ack rise SCL never falls again (DUT aborts, END reason=2)
last_data_end = max(w[1] for w in data_w)
ack_rise_chk = [events[i][0] for i in range(1, len(events)) if events[i][1]=="1" and events[i-1][1]=="0" and events[i][0] > last_data_end]
chk("1 ack rise after last data window (scl stays high to run end)",
    len(ack_rise_chk) == 1 and events[-1][1] == "1" and events[-1][0] >= ack_rise_chk[0],
    f"rises={ack_rise_chk} last={events[-1]}")
ack_w = []  # no bounded ack window in the nack run
scl_rises = [events[i][0] for i in range(1, len(events)) if events[i][1]=="1" and events[i-1][1]=="0" and events[i][0] > 300]
data_rises = scl_rises[:8]
chk("8 data scl rises then an ack rise", len(scl_rises) >= 9, str(scl_rises))
ack_rise = scl_rises[8]
def sda_at(tq):
    lv = "1"
    for tk, s, d in events:
        if tk > tq: break
        lv = d
    return lv
b0 = int("".join(sda_at(tq) for tq in data_rises), 2)
chk("wire byte == 05", b0 == 0x05, f"got={b0:#04x}")
# NACK visibility: SDA level during the ack SCL-High window
lv = sda_at(ack_rise + 1)
chk("nack visible: sda High during ack high", lv == "1", f"sda during ack high = {lv}")
last_ev = events[-1]
chk("trace ends SCL High", last_ev[1] == "1", str(last_ev))
chk("trace ends SDA High (nack held, no stop)", last_ev[2] == "1", str(last_ev))
print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
