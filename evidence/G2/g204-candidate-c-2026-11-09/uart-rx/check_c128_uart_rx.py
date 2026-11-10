#!/usr/bin/env python3
"""Independent checker: G2.04 C128 UART RX 115200 8N1 (16 bytes).

Evidence: native.log (RXREAD k=xx / TERMINAL / REJECT lines) + trace.vcd
(peer frame timing on tb.observed_pins: 16 MSB-first frames on the 174-tick
bit grid, 1740-tick byte period). Pass = 16/16 bytes match, no rejects,
TERMINAL done=1 fault=0 rx=16, and peer grid verified in VCD.
"""
import re, sys, os

EV = os.path.dirname(os.path.abspath(__file__))
EXPECTED = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
BIT = 174          # ticks per bit (114942.5 baud, -0.228%)
PERIOD = 1740      # ticks per byte (10 bits)
TICK_PS = 50000    # 50 ns clock, timescale 1ps

def main():
    fails = []
    log = open(os.path.join(EV, "native.log")).read()
    lines = log.splitlines()

    rxread = {}
    for l in lines:
        m = re.match(r"RXREAD (\d+)=(\S+) valid=(\d)", l)
        if m:
            rxread[int(m.group(1))] = (int(m.group(2), 16), m.group(3) == "1")
    if len(rxread) != 16:
        fails.append(f"expected 16 RXREAD lines, got {len(rxread)}")
    for k in range(16):
        got, valid = rxread.get(k, (None, False))
        if not valid:
            fails.append(f"RXREAD {k}: valid=0")
        if got != EXPECTED[k]:
            fails.append(f"RXREAD {k}: got {got:#04x} want {EXPECTED[k]:#04x}")

    rejects = [l for l in lines if l.startswith("REJECT")]
    if rejects:
        fails.append(f"REJECT lines present: {rejects[:3]}")

    term = [l for l in lines if l.startswith("TERMINAL")]
    if len(term) != 1:
        fails.append(f"expected 1 TERMINAL line, got {len(term)}")
    else:
        m = re.match(r"TERMINAL done=(\d) fault=(\d) reason=(\S+) ticks=(\d+) rx=(\d+)", term[0])
        if not m:
            fails.append(f"TERMINAL unparseable: {term[0]}")
        else:
            done, fault, reason, ticks, rx = m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5))
            if done != "1": fails.append(f"TERMINAL done={done}")
            if fault != "0": fails.append(f"TERMINAL fault={fault} reason={reason}")
            if reason != "01": fails.append(f"TERMINAL reason={reason} != 01")
            if rx != 16: fails.append(f"TERMINAL rx={rx} != 16")

    # VCD: peer frame timing on tb.observed_pins (pin0 = observed_pins[0])
    vcd = os.path.join(EV, "trace.vcd")
    if not os.path.exists(vcd):
        fails.append("trace.vcd missing")
    else:
        symid, t0, levels = vcd_pin0(vcd)
        falls = [t for (t, v) in levels if v == 0]
        if len(falls) < 16:
            fails.append(f"VCD: expected >=16 falling edges, got {len(falls)}")
        else:
            st = falls[0]
            for k in range(16):
                e = st + PERIOD * k
                if e not in falls:
                    fails.append(f"VCD byte {k}: no start edge at {e} (grid {st}+{PERIOD}*{k})")
                    break
            else:
                for k in range(16):
                    e = st + PERIOD * k
                    bit = 1
                    for i in range(8):
                        want = (EXPECTED[k] >> (7 - i)) & 1   # MSB-first
                        t = e + BIT + BIT * i
                        lv = level_at(levels, t)
                        if lv is None:
                            fails.append(f"VCD byte {k} bit {i}: no level at {t}")
                        elif lv != want:
                            fails.append(f"VCD byte {k} bit {i} (D{i}): level {lv} want {want} at {t}")
                        bit = want
                    stop_lv = level_at(levels, e + BIT * 9)
                    if stop_lv != 1:
                        fails.append(f"VCD byte {k}: stop bit not High at {e + BIT * 9}")
                    start_lv = level_at(levels, e)
                    if start_lv != 0:
                        fails.append(f"VCD byte {k}: start bit not Low at {e}")
    if fails:
        print("FAIL")
        for f in fails:
            print(" -", f)
        return 1
    print("PASS c128-uart-rx: 16/16 RXREAD match, TERMINAL done=1 fault=0 rx=16, peer grid 174/1740 verified")
    return 0

def vcd_pin0(path):
    symid = None
    t0 = 0
    levels = []
    with open(path) as f:
        for line in f:
            if line.startswith("$var"):
                m = re.match(r'\$var \w+ \d+ (\S+) (\S+)(?: \[[^\]]*\])? \$end', line.strip())
                if m and "observed_pins" in m.group(2):
                    symid = m.group(1)
            elif line.startswith("#"):
                t0 = int(line[1:].strip()) // TICK_PS
            elif symid:
                m = re.match(r"^([bB]?[01xz]+)\s+" + re.escape(symid) + r"\s*$", line.rstrip("\n"))
                if m:
                    v = 0
                    for ch in m.group(1):
                        if ch in "01x":
                            v = (v << 1) | (1 if ch == "1" else 0)
                    levels.append((t0, v & 1))
    if symid is None:
        raise SystemExit("trace.vcd: tb.observed_pins not found")
    # dedupe: keep last value per tick
    out = []
    for t, v in levels:
        if out and out[-1][0] == t:
            out[-1] = (t, v)
        else:
            out.append((t, v))
    return symid, t0, out

def level_at(levels, t):
    """Value of the signal at tick t (level established at the transition tick)."""
    best = None
    for i, (tt, v) in enumerate(levels):
        if tt > t:
            break
        best = v
    return best

if __name__ == "__main__":
    sys.exit(main())
