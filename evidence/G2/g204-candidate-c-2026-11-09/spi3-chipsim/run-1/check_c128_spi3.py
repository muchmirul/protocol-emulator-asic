#!/usr/bin/env python3
"""Independent checker: G2.04 C128 SPI mode 3 (CPOL=1, CPHA=1) full-duplex, 1 MHz.

Evidence: native.log (CAP k=xx / RXREAD k=xx / TERMINAL / REJECT) +
trace.vcd (tb.raw_pins: 8 pins, 50 ns tick, timescale 1ps).
Pin contract (G1.02 baseline): SCLK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3.
Pass = 16/16 CAP == TX pattern, 16/16 RXREAD == MISO pattern, TERMINAL
done=1 fault=0 reason=01 tx=16 rx=16, no REJECT lines, and VCD shows 128
SCK falling edges at 20 ticks/bit (plus 128 rising edges) inside 16
CSn-Low windows with SCK idle High between bytes (byte period 331 ticks:
8 rows x 19 + 160 PHASE ticks; CSn-Low span 255).
"""
import re, sys, os

EV = os.path.dirname(os.path.abspath(__file__))
TX = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]
MISO = [0x80+k for k in range(16)]
TICK_PS = 50000

def parse_vcd(path):
    vcd = open(path, errors="replace").read()
    sym = {}
    for m in re.finditer(r"\$var \w+ (\d+) (\S+) (\S+)(?: \[[^\]]*\])? \$end", vcd):
        sym[m.group(2)] = (int(m.group(1)), m.group(3))
    events = []
    cur_t = 0
    for line in vcd.splitlines():
        if line.startswith("#"):
            cur_t = int(line[1:])
            continue
        if not line or line[0] == "$" or line[0].isspace():
            continue
        if " " in line:
            v, id_ = line.strip().split(None, 1)
        else:
            if line[0] == "b":
                m2 = re.match(r"^b([01xz]+)(.*)$", line)
            elif line[0] in "hd":
                m2 = re.match(r"^[bd]([0-9a-fA-FxXzZ]+)(.*)$", line)
            else:
                m2 = re.match(r"^([01xz])(.*)$", line)
            if m2 is None:
                continue
            v, id_ = line[0] + m2.group(1), m2.group(2)
        events.append((cur_t, v, id_))
    return sym, events

def main():
    fails = []
    log = open(os.path.join(EV, "native.log")).read()
    lines = log.splitlines()

    caps, rxreads = {}, {}
    for l in lines:
        m = re.match(r"CAP (\d+)=(\S+)", l)
        if m:
            caps[int(m.group(1))] = int(m.group(2), 16)
        m = re.match(r"RXREAD (\d+)=(\S+) valid=(\d)", l)
        if m:
            rxreads[int(m.group(1))] = (int(m.group(2), 16) if m.group(2) != "X" else None, m.group(3) == "1")
    if len(caps) != 16:
        fails.append(f"expected 16 CAP lines, got {len(caps)}")
    for k in range(16):
        if caps.get(k) != TX[k]:
            fails.append(f"CAP {k}: got {caps.get(k):#04x} want {TX[k]:#04x}")
    if len(rxreads) != 16:
        fails.append(f"expected 16 RXREAD lines, got {len(rxreads)}")
    for k in range(16):
        got, valid = rxreads.get(k, (None, False))
        if not valid:
            fails.append(f"RXREAD {k}: valid=0")
        if got != MISO[k]:
            fails.append(f"RXREAD {k}: got {got:#04x} want {MISO[k]:#04x}")

    rejects = [l for l in lines if l.startswith("REJECT")]
    if rejects:
        fails.append(f"REJECT lines present: {rejects[:3]}")
    term = [l for l in lines if l.startswith("TERMINAL")]
    if len(term) != 1:
        fails.append(f"expected 1 TERMINAL line, got {len(term)}")
    else:
        ok = (re.search(r"done=1", term[0]) and re.search(r"fault=0", term[0])
              and re.search(r"reason=01", term[0]) and re.search(r"tx=16", term[0])
              and re.search(r"rx=16", term[0]))
        if not ok:
            fails.append(f"TERMINAL not as expected: {term[0]}")

    sym, events = parse_vcd(os.path.join(EV, "trace.vcd"))
    ks = {k for k, v in sym.items() if v[1] == "raw_pins"}
    pins = [(t // TICK_PS, v) for (t, v, i) in events if i in ks]
    # collapse to unique (tick, value)
    seq = []
    for t, v in pins:
        if not seq or seq[-1][0] != t:
            seq.append([t, v])
        else:
            seq[-1][1] = v
    def bit(v, b):
        return v[-1-b]
    # SCK falling edges with CSn Low (mode 3: sample edge) + rising edges (drive edge)
    falls, rises = [], []
    cs_windows = []
    prev_sck, prev_cs = None, None
    for t, v in seq:
        s, c = bit(v, 0), bit(v, 3)
        if prev_sck is not None and c == "0":
            if s == "0" and prev_sck == "1":
                falls.append(t)
            if s == "1" and prev_sck == "0":
                rises.append(t)
        if prev_cs is not None and c == "0" and prev_cs == "1":
            cs_windows.append(t)
        prev_sck, prev_cs = s, c
    if len(falls) != 128:
        fails.append(f"expected 128 SCK falling edges in CSn-Low, got {len(falls)}")
    if len(rises) != 128:
        fails.append(f"expected 128 SCK rising edges in CSn-Low, got {len(rises)}")
    if len(cs_windows) != 16:
        fails.append(f"expected 16 CSn-Low windows, got {len(cs_windows)}")
    # intra-byte fall gap must be 20 ticks (1 MHz); inter-byte gap 191 (SCK idle High)
    bad_gap = 0
    for i in range(1, len(falls)):
        d = falls[i] - falls[i-1]
        within = (i % 8) != 0
        if (within and d != 20) or (not within and d != 191):
            bad_gap += 1
    if bad_gap:
        fails.append(f"{bad_gap} unexpected SCK fall gaps")
    spans = []
    if cs_windows:
        cs_high_times = []
        prev_cs = None
        for t, v in seq:
            c = bit(v, 3)
            if prev_cs is not None and c == "1" and prev_cs == "0":
                cs_high_times.append(t)
            prev_cs = c
        for a, b in zip(cs_windows, cs_high_times):
            spans.append(b - a)
        if any(s != 255 for s in spans):
            fails.append(f"CSn-Low window spans not 255: {sorted(set(spans))}")
    print(f"SCK falls: {len(falls)}, rises: {len(rises)}, CS windows: {len(cs_windows)}, spans: {sorted(set(spans)) if spans else None}, bad gaps: {bad_gap}")
    if fails:
        print("FAIL")
        for f in fails[:20]:
            print(" -", f)
        sys.exit(1)
    print("PASS")

if __name__ == "__main__":
    main()
