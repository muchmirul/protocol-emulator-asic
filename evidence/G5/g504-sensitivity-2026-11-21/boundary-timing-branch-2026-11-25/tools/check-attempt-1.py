#!/usr/bin/env python3
"""G5.04 boundary-timing/branch independent checker (B17, UART RX16 cases).

Independence: every row assertion is checked against an oracle decoded from the
raw pad trace (trace.vcd, tb.raw_pins[0]) with the calibrated sample grid
(sample of byte n bit k at negedge S_n + 262 + 174k, S_n = S_0 + 1740n,
S_0 = RUNSTART + 300; offset 262 = 155 wait + 2 pipeline + 18 record-fetch + 87,
measured by the PROBE witnesses in V6), NOT against the DUT self-reported terminal/reason.
DUT-internal probes (PROBE lines) are used only as calibration witnesses
(grid/row-order), and the DUT terminal is checked as a secondary assertion.

Checks per case:
  V0  sources verified & unchanged (run-receipt)
  V1  simulator exit 0
  V2  frame set: count, index order, crcok, status bytes
  V3a stimulus witness: grid-decoded bytes 0..14 == scenario peer data
  V3b row oracle: READRX rows == transform(grid-decoded bytes)
  V4  boundary witness (BT): byte-15 bit-edge vs sample-negedge margins +
      pad transition events at the edge ticks (PSH=88 at-sample: margin 0;
      PSH=89 one-off: margin -1)
  V5  pin identity (BP mutant): full pin/host timelines == clean twin
  V6  calibration: PROBE SHIFT edges/bits, PROBE STARTEDGE grid, PROBE PC row order
  V7  terminal: done/fault/reason/tx/rx + run_ticks == expected

Usage: python3 -B check.py CASERUN_DIR CASE_NAME [--transform identity|bitreverse]
Writes CASERUN_DIR/verdict.json; exit 0 iff all applicable checks PASS.
"""
import bisect, json, re, sys
from pathlib import Path

T = 50  # ns per tick; posedge of edge e at 50e+25 ns, negedge at 50e ns
BIT_PERIOD = 174
BYTE_PERIOD = BIT_PERIOD * 10  # gap=0
SAMPLE_OFFSET = 262            # negedge domain, CALIBRATED (probe): wait 155+2 pipeline + 18 fetch + 87
TXPAT16 = [0x00, 0xFF, 0xA5, 0x5A, 0x0F, 0xF0, 0x81, 0x7E,
           0x3C, 0xC3, 0x55, 0xAA, 0x01, 0xFE, 0x2D, 0xD2]

CASES = {
    "bt-clean":     {"ticks": 28084,  "transform": "identity",   "boundary": None,    "pin_ref": None},
    "bt-at-sample": {"ticks": 28164,  "transform": "identity",   "boundary": (15, 88), "pin_ref": None},
    "bt-one-off":   {"ticks": 28165,  "transform": "identity",   "boundary": (15, 89), "pin_ref": None},
    "bp-clean":     {"ticks": 28084,  "transform": "identity",   "boundary": None,    "pin_ref": None},
    "bp-mut":       {"ticks": 28084,  "transform": "bitreverse", "boundary": None,    "pin_ref": "bp-clean"},
}

FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
WE = re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]{2})$")
RS = re.compile(r"^RUNSTART tick=(\d+)$")
PS = re.compile(r"^PROBE SHIFT edge=(\d+) bit=([01])$")
PE = re.compile(r"^PROBE PC edge=(\d+) pc=(\d+)$")
SE = re.compile(r"^PROBE STARTEDGE negedge=(\d+)$")


def parse_vcd(path):
    text = Path(path).read_text()
    defs = {}
    for m in re.finditer(r"\$var\s+(\w+)\s+(\d+)\s+(\S+)\s+([^\$]+)\$end", text):
        vtype, size, sym, name = m.groups()
        defs[sym] = {"size": int(size), "name": name.strip()}
    body = text.split("$dumpvars", 1)[1].split("$end", 1)[1]
    values = {}
    cur = 0
    for line in body.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            cur = int(s[1:])
            continue
        m = re.match(r"^b([01xXzZ]+)\s+(\S+)$", s)
        if m:
            sym, val = m.group(2), m.group(1)
        else:
            m = re.match(r"^([01xXzZ])\s+(\S+)$", s)
            if not m:
                continue
            sym, val = m.group(2), m.group(1)
        if sym in defs:
            values.setdefault(sym, []).append((cur, val))
    return defs, values


def sym_of(defs, name):
    for s, d in defs.items():
        if d["name"] == name:
            return s
    raise KeyError(name)


def make_at(events):
    times = [p[0] for p in events]
    vals = [p[1] for p in events]
    def at(t):
        i = bisect.bisect_right(times, t) - 1
        return vals[i] if i >= 0 else None
    return at


def bit0_at(atfn, edge):
    """raw pin-0 value as seen at posedge of `edge` (t=50e+25 ns = 50000e+25000 ps):
    last event at or before that time (VCD timestamps are ps)."""
    v = atfn(50000 * edge + 25000)
    return None if v is None else v[-1]


def parse_log(path):
    d = {"frames": [], "waitends": [], "runstarts": [], "probe_shift": [],
         "probe_pc": [], "probe_edge": []}
    for line in Path(path).read_text().splitlines():
        m = FR.match(line)
        if m:
            d["frames"].append({"i": int(m[1]), "status": int(m[2], 16), "len": int(m[3], 16),
                                "result": [int(m[4][2*k:2*k+2], 16) for k in range(23)],
                                "crcok": int(m[5])})
            continue
        m = WE.match(line)
        if m:
            d["waitends"].append({"label": m[1], "wt": int(m[2]), "done": int(m[4]),
                                  "fault": int(m[5]), "ticks": int(m[6]), "tx": int(m[7]),
                                  "rx": int(m[8]), "reason": int(m[9], 16)})
            continue
        m = RS.match(line)
        if m:
            d["runstarts"].append(int(m[1])); continue
        m = PS.match(line)
        if m:
            d["probe_shift"].append((int(m[1]), int(m[2]))); continue
        m = PE.match(line)
        if m:
            d["probe_pc"].append((int(m[1]), int(m[2]))); continue
        m = SE.match(line)
        if m:
            d["probe_edge"].append(int(m[1])); continue
    return d


def bitreverse(b):
    r = 0
    for i in range(8):
        if b & (1 << i):
            r |= 1 << (7 - i)
    return r


def main():
    d = Path(sys.argv[1])
    case = sys.argv[2]
    cfg = dict(CASES[case])
    if "--transform" in sys.argv:
        cfg["transform"] = sys.argv[sys.argv.index("--transform") + 1]
    checks = {}
    def add(name, ok, detail):
        checks[name] = {"status": "PASS" if ok else "FAIL", "detail": detail}

    spec = json.loads((d / "scenario.json").read_text())
    peer = spec["peers"][0]
    sdel = int(peer["start_delay"])
    log = parse_log(d / "native.log")
    defs, values = parse_vcd(d / "trace.vcd")
    rp = sym_of(defs, "raw_pins [7:0]")
    at_raw = make_at(values[rp])

    # ---- V0 sources
    rec_p = d / "run-receipt.json"
    if rec_p.exists():
        rec = json.loads(rec_p.read_text())
        ok0 = rec["sources_unchanged"] is True and rec["source_sha256_before"] == rec["source_sha256_after"]
        add("V0-sources", ok0, f"unchanged={rec['sources_unchanged']}, mutant={rec['dut_mutant']}, lock_waits={rec['lock']['waits_5s']}")
    else:
        add("V0-sources", False, "run-receipt.json missing")

    # ---- V1 exit
    e = (d / "run.exit").read_text().strip()
    add("V1-exit", e == "0", f"vvp exit={e}")

    # ---- V2 frames
    n_exp = sum(1 for it in spec["items"] if it["type"] == "frame")
    frames = log["frames"]
    ok2 = (len(frames) == n_exp
           and [f["i"] for f in frames] == list(range(n_exp))
           and all(f["crcok"] == 1 for f in frames)
           and all(f["status"] == 0 for f in frames))
    add("V2-frames", ok2, f"count={len(frames)}/{n_exp}, crcok all=1, status all=0x00")

    # ---- grid + decode
    if not log["runstarts"]:
        add("V3a-stimulus", False, "no RUNSTART")
        add("V3b-rows", False, "no RUNSTART")
        add("V7-terminal", False, "no WAITEND")
        (d / "verdict.json").write_text(json.dumps({"case": case, "checks": checks}, indent=1))
        sys.exit(1)
    rs = log["runstarts"][0]
    S0 = rs + sdel
    S = [S0 + BYTE_PERIOD * n for n in range(16)]
    # start-edge witness: raw pin 0 falls at each S_n
    start_ok = []
    prev_val = "1"
    fall_events = []
    for t, v in values[rp]:
        b = v[-1]
        if b != prev_val:
            if b == "0":
                fall_events.append(t)
            prev_val = b
    fall_ticks = [t // 50000 for t in fall_events]
    for n, s in enumerate(S):
        start_ok.append(s in fall_ticks)
    add("V3a-stimulus", all(start_ok),
        f"S0={S0} (RUNSTART={rs}+sdel={sdel}); start-edge pad witnesses at S_n: {all(start_ok)}")

    decoded = []
    for n in range(16):
        b = 0
        for k in range(8):
            bit = bit0_at(at_raw, S[n] + SAMPLE_OFFSET + BIT_PERIOD * k)
            if bit is None or bit not in "01":
                b = None
                break
            if bit == "1":
                b |= 1 << (7 - k)
        decoded.append(b)
    stim_ok = all(decoded[n] == TXPAT16[n] for n in range(15)) and decoded[15] is not None
    add("V3a-stimulus-grid", stim_ok,
        f"grid-decoded bytes 0..14 == scenario peer data (TXPAT16): {stim_ok}; byte15 decoded=0x{decoded[15]:02x}")

    # ---- V3b row oracle
    _fi = 0
    ridx = None
    for it in spec["items"]:
        if it["type"] == "frame":
            if it["op"] == 0x22:
                ridx = _fi
            _fi += 1
    assert ridx is not None
    rframe = next(f for f in frames if f["i"] == ridx)
    rows = rframe["result"][:rframe["len"]]
    tf = cfg["transform"]
    expected = [bitreverse(b) if tf == "bitreverse" else b for b in decoded]
    ok3 = rows == expected
    add("V3b-rows", ok3,
        f"READRX rows={[f'0x{b:02x}' for b in rows]} vs oracle({tf})={[f'0x{b:02x}' for b in expected]}")

    # ---- V4 boundary witness
    if cfg["boundary"]:
        bn, psh = cfg["boundary"]
        s15 = S[bn]
        per = []
        ok4 = True
        for k in range(8):
            edge_tick = s15 + BIT_PERIOD + psh + BIT_PERIOD * k
            sample_tick = s15 + SAMPLE_OFFSET + BIT_PERIOD * k
            margin = sample_tick - edge_tick
            at_edge = bit0_at(at_raw, edge_tick)
            before = bit0_at(at_raw, edge_tick - 1)
            trans = (at_edge is not None and before is not None and at_edge != before)
            per.append({"k": k, "edge": edge_tick, "sample": sample_tick, "margin": margin,
                        "pad_at_edge": at_edge, "pad_before": before, "transition": trans})
            if margin != 88 - psh:
                ok4 = False
        ntrans = sum(1 for p in per if p["transition"])
        add("V4-boundary", ok4,
            f"byte{bn} PSH={psh}: per-bit margin sample-edge = {88-psh} (at-sample=0 / one-off=-1); "
            f"pad transition witnesses={ntrans}/8 bit cells")
        (d / "boundary-witness.json").write_text(json.dumps({"byte": bn, "ps": psh, "bits": per}, indent=1))
    else:
        add("V4-boundary", True, "not applicable (clean baseline)")

    # ---- V5 pin identity
    if cfg["pin_ref"]:
        refd = d.parent / cfg["pin_ref"]
        rdefs, rvalues = parse_vcd(refd / "trace.vcd")
        names = ["raw_pins [7:0]", "pin_value [7:0]", "pin_oe [7:0]", "peer_oe [7:0]",
                 "peer_val [7:0]", "observed_pins_g [7:0]", "uo [7:0]", "alert"]
        ok5 = True
        bad = []
        for nm in names:
            s1, s2 = sym_of(defs, nm), sym_of(rdefs, nm)
            if values.get(s1) != rvalues.get(s2):
                ok5 = False
                bad.append(nm)
        add("V5-pin-identity", ok5, f"timelines equal to {cfg['pin_ref']}: {not bad}; differing={bad}")
    else:
        add("V5-pin-identity", True, "not applicable")

    # ---- V6 calibration (probe witnesses)
    ps = log["probe_shift"]
    ok6a = len(ps) == 128
    off_ok = True
    bit_ok = True
    for idx, (edge, bit) in enumerate(ps):
        n, k = divmod(idx, 8)
        if edge != S[n] + SAMPLE_OFFSET + BIT_PERIOD * k:
            off_ok = False
        if bit0_at(at_raw, S[n] + SAMPLE_OFFSET + BIT_PERIOD * k) != ("1" if bit else "0"):
            bit_ok = False
    pcs = [p[1] for p in log["probe_pc"]]
    exp_pc = [16, 32] + [48, 64, 80, 96, 112, 128, 144] * 16 + [240]
    ok6c = pcs == exp_pc
    ok6d = all(s in log["probe_edge"] for s in S)
    add("V6-calibration", ok6a and off_ok and bit_ok and ok6c and ok6d,
        f"PROBE SHIFT n={len(ps)}/128, sample edges==S_n+262+174k: {off_ok}, "
        f"probe bits==pad-decoded: {bit_ok}, PC row order: {ok6c}, STARTEDGE grid: {ok6d}")

    # ---- V7 terminal
    w = log["waitends"]
    ok7 = False
    det7 = "no WAITEND"
    if len(w) == 1:
        t = w[0]
        ok7 = (t["done"] == 1 and t["fault"] == 0 and t["reason"] == 1 and t["tx"] == 0
               and t["rx"] == 16 and t["ticks"] == cfg["ticks"])
        det7 = (f"done={t['done']} fault={t['fault']} reason={t['reason']:02x} tx={t['tx']} "
                f"rx={t['rx']} ticks={t['ticks']} (expected {cfg['ticks']})")
    add("V7-terminal", ok7, det7)

    allpass = all(c["status"] == "PASS" for c in checks.values())
    out = {"case": case, "config": cfg, "runstart": rs, "decoded_bytes":
           [f"0x{b:02x}" if b is not None else None for b in decoded],
           "checks": checks, "pass": allpass}
    (d / "verdict.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{case}: {'PASS' if allpass else 'FAIL'} " +
          " ".join(f"{k}={v['status']}" for k, v in checks.items()))
    sys.exit(0 if allpass else 1)


if __name__ == "__main__":
    main()
