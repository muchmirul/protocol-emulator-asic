#!/usr/bin/env python3
"""G5.04 boundary-timing/branch independent checker (B17, UART RX16 cases). REV 2.

Independence: row assertions are checked against an oracle decoded from the raw
pad trace (trace.vcd, tb.raw_pins[0]) with the calibrated grid, NOT against the
DUT self-reported terminal/reason. DUT-internal PROBE lines are used only as
calibration witnesses (grid/row-order/committed bits); the DUT terminal is a
secondary assertion.

Calibrated grid (PROBE witnesses, V6; all 5 cases):
  * clock: posedge at 50e+25 ns, negedge at 50e ns (tick e).
  * peer bit k edge (drive domain) at negedge S_n + 174 + PSH_n + 174k,
    S_n = S_0 + 1740n, S_0 = RUNSTART + start_delay (start edges in VCD, V3a).
  * DUT shift/commit edge for byte n bit k: e = S_n + 262 + 174k.
  * committed value = pin level at posedge e-1 (drive-domain negedge
    S_n + 261 + 174k). Basis: observed_pins_g <= raw_pins is an NBA register,
    so the DUT shift at posedge e consumes the pre-NBA value set at the
    PRECEDING posedge e-1 (advisor VCD finding, 2026-11-30: preceding-posedge
    raw matches all 128 PROBE SHIFT samples per case; same-posedge raw
    disagrees in six bits of byte 15 at PSH=88, 0xd2 vs 0x69). Verified here:
    probe bits == level(e-1) for 128/128 samples in every case (V6). Hence a
    peer bit edge at negedge M is captured iff M <= S_n + 261 + 174k.
  * Grid discipline: the oracle grid is the fixed schedule (RUNSTART + fixed
    offsets, applied uniformly); PROBE lines are cross-check witnesses only
    (V6), never the per-sample oracle source.
  * wait_stop terminal arithmetic (measured PROBE PC + VCD stop edges):
      PHASE retire            S_15+1567 (sample7 S_15+1480 + 87)
      wait_stop record held   S_15+1586 (PHASE retire + 19 record-fetch)
      clean stop edge/read    S_15+1566 / S_15+1567  -> retire S_15+1588 = hold+2
      PSH stop edge/read      S_15+1566+PSH / S_15+1567+PSH (VCD stop edge =
                              last pin0 rise; verified per case)
      PSH retire              S_15+1569+PSH (= read+2, since read > hold for PSH>=20)
      done = retire + 5*19    -> ticks = 28084 + (PSH - 19)
    (REV-1 oracle used 28084 + PSH - 8; the 11-tick delta = 1588 - 1577, the
    REV-1 error in the clean wait_stop retire anchor. See report.md section 4.)

Checks per case:
  V0  sources verified & unchanged (run-receipt)
  V1  simulator exit 0
  V2  frame set: count, index order, crcok, status bytes
  V3a stimulus witness: start edges at S_n + grid-decoded bytes 0..14 == peer data
  V3b row oracle (non-BP): READRX rows == committed-grid decode
      V3b1 (bp-mut): branch rejection  - rows != clean identity oracle (expected)
      V3b2 (bp-mut): bit-rev diagnostic - rows == bitreverse(clean oracle) (characterization)
  V4  boundary witness (BT): EXPECTED bit-edge timestamps (from the stimulus
      spec) checked against ACTUAL raw-pin0 transition times in the VCD for the
      bit cells whose value changes; no-change cells must show a constant level.
      (Margin vs the shift edge is reported informationally.)
  V5  (bp-mut) V5a stimulus identity (must MATCH clean twin) +
            V5b reply payload (must DIFFER from clean twin; CRC covers payload)
  V6  calibration: PROBE SHIFT edges == grid, probe bits == committed values,
      PROBE PC row order, PROBE STARTEDGE grid
  V7  terminal: done/fault/reason/tx/rx + run_ticks == grid-derived expectation
      (row-80 wait_stop schedule derived from the fixed stimulus/phase grid:
      last shift edge -> +87 phase retire -> +19 held -> max(held, stop_rise+1)+2
      -> +5*19 rows; ticks = END - (RUNSTART-1); PC-80 probe used as cross-check
      only, per advisor oracle requirement)

Usage: python3 -B check.py CASERUN_DIR CASE_NAME [--as-case NAME]
  --as-case NAME  check the capture with NAME's case expectations (negative
      control nc-bp-cross: bp-mut capture vs clean identity expectations).
Writes CASERUN_DIR/verdict.json; exit 0 iff all applicable checks PASS.
"""
import bisect, json, re, sys
from pathlib import Path

TICK_PS = 50000           # ps per tick; posedge of edge e at 50000e+25000 ps
BIT_PERIOD = 174
BYTE_PERIOD = BIT_PERIOD * 10
SHIFT_OFFSET = 262        # DUT shift/commit edge offset (drive-domain negedge)
COMMIT_OFFSET = SHIFT_OFFSET - 1   # committed value = level at posedge (edge-1)
FETCH = 19                # record-fetch pipeline, edges per row (calibrated)
PHASE_TAIL = 87           # shift->phase-retire remainder (half-phase 174, sample at +87)
RETIRE_LAT = 2            # WAIT/row commit latency after condition true (calibrated)
ROWS_AFTER_WAIT = 5       # push, pad, lit_load, loop, end rows after wait_stop
START_ACCEPT_OFF = 1      # start-accept edge = RUNSTART-1 (ticks counted from there)

CASES = {
    # ticks: clean 28084; PSH case = 28084 + (PSH - 19)  [report.md section 4]
    "bt-clean":     {"ticks": 28084, "boundary": None,    "bp": False},
    "bt-at-sample": {"ticks": 28153, "boundary": (15, 88), "bp": False},
    "bt-one-off":   {"ticks": 28154, "boundary": (15, 89), "bp": False},
    "bp-clean":     {"ticks": 28084, "boundary": None,    "bp": False},
    "bp-mut":       {"ticks": 28084, "boundary": None,    "bp": True, "pin_ref": "bp-clean"},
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


def level_at(atfn, edge):
    """raw pin-0 level at posedge of `edge` (t = 50000*edge + 25000 ps)."""
    v = atfn(50000 * edge + 25000)
    return None if v is None else v[-1]


def committed_bit(atfn, edge):
    """value committed by the DUT shift at `edge`: level at posedge (edge-1)."""
    return level_at(atfn, edge - 1)


def pin0_change_ticks(events):
    """ticks at which raw pin-0 changes level (event time 50000*tick)."""
    out, prev = [], "1"
    for t, v in events:
        b = v[-1]
        if b != prev:
            out.append(t // 50000)
            prev = b
    return out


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
    cfg_key = case
    if "--as-case" in sys.argv:
        cfg_key = sys.argv[sys.argv.index("--as-case") + 1]
    cfg = dict(CASES[cfg_key])
    if cfg_key != case:
        cfg["as_case"] = case
    checks = {}
    def add(name, ok, detail):
        checks[name] = {"status": "PASS" if ok else "FAIL", "detail": detail}

    spec = json.loads((d / "scenario.json").read_text())
    peer = spec["peers"][0]
    sdel = int(peer["start_delay"])
    psh_map = {int(peer.get("shift_byte", -1)): int(peer.get("phase_shift", 0))}
    psh_of = lambda n: psh_map.get(n, 0)
    peerdata = list(peer["data"])
    log = parse_log(d / "native.log")
    defs, values = parse_vcd(d / "trace.vcd")
    rp = sym_of(defs, "raw_pins [7:0]")
    at_raw = make_at(values[rp])
    change_ticks = pin0_change_ticks(values[rp])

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
    start_ok = [s in change_ticks for s in S]
    add("V3a-stimulus", all(start_ok),
        f"S0={S0} (RUNSTART={rs}+sdel={sdel}); start-edge pad witnesses at S_n: {all(start_ok)}")

    # committed-grid decode: byte n bit k = pin level at posedge (S_n+261+174k)
    decoded = []
    for n in range(16):
        b = 0
        for k in range(8):
            bit = committed_bit(at_raw, S[n] + SHIFT_OFFSET + BIT_PERIOD * k)
            if bit is None or bit not in "01":
                b = None
                break
            if bit == "1":
                b |= 1 << (7 - k)
        decoded.append(b)
    stim_ok = all(decoded[n] == peerdata[n] for n in range(15)) and decoded[15] is not None
    add("V3a-stimulus-grid", stim_ok,
        f"committed-grid bytes 0..14 == scenario peer data: {stim_ok}; "
        f"byte15 decoded=0x{(decoded[15] if decoded[15] is not None else -1):02x} "
        f"(PSH byte15={psh_of(15)}; captured iff PSH<=87)")

    # ---- READRX rows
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

    if cfg.get("bp"):
        # (a) rejection against the clean identity oracle (expected divergence)
        rejected = rows != decoded
        add("V3b1-branch-rejection", rejected,
            f"mutant READRX rows={[f'0x{b:02x}' for b in rows]} vs clean identity "
            f"oracle={[f'0x{b:02x}' for b in decoded]}: {'REJECTED (as expected)' if rejected else 'NOT rejected (unexpected!)'}; "
            f"diff bytes={sum(1 for a,b in zip(rows,decoded) if a!=b)}/16")
        # (b) bit-reversal diagnostic (mutation characterization)
        br = [bitreverse(b) for b in decoded]
        diag = rows == br
        add("V3b2-bitrev-diagnostic", diag,
            f"rows == bitreverse(clean oracle): {'MATCH 16/16 - mutation characterized' if diag else 'MISMATCH'}; "
            f"expected={[f'0x{b:02x}' for b in br]}")
    else:
        ok3 = rows == decoded
        add("V3b-rows", ok3,
            f"READRX rows={[f'0x{b:02x}' for b in rows]} vs committed-grid oracle={[f'0x{b:02x}' for b in decoded]}")

    # ---- V4 boundary witness (transition timestamps, gate per advisor point 2)
    if cfg["boundary"]:
        bn, psh = cfg["boundary"]
        s15 = S[bn]
        tx15 = peerdata[bn]
        stream_prev = 0  # start bit
        per = []
        ok4 = True
        for k in range(8):
            after = (tx15 >> (7 - k)) & 1
            e_k = s15 + BIT_PERIOD + psh + BIT_PERIOD * k
            changed = (stream_prev != after)
            at_e = level_at(at_raw, e_k)
            before = level_at(at_raw, e_k - 1)
            ev_at_e = (e_k in change_ticks)
            level_const = (at_e is not None and before is not None and at_e == before)
            ok = (ev_at_e == changed) and (changed or level_const)
            ok4 = ok4 and ok
            per.append({"k": k, "expected_edge_tick": e_k, "expected_value": after,
                        "value_changes": changed, "vcd_transition_at_e": ev_at_e,
                        "level_before": before, "level_at": at_e, "ok": ok})
            stream_prev = after
        margin = (s15 + SHIFT_OFFSET) - (s15 + BIT_PERIOD + psh)  # = 88 - psh
        # stop edge witness: grid stop rise S_15+1566+PSH must be the last pin0 change
        # in the trace (peer stops driving after the stop bit)
        stop_exp = s15 + 9 * BIT_PERIOD + psh
        last_change = change_ticks[-1] if change_ticks else None
        stop_ok = (last_change == stop_exp)
        ok4 = ok4 and stop_ok
        add("V4-boundary", ok4,
            f"byte{bn} PSH={psh}: expected bit-edge ticks S+174+{psh}+174k checked vs actual "
            f"raw-pin0 transitions in VCD: {sum(1 for p in per if p['ok'])}/8 cells OK "
            f"({sum(1 for p in per if p['value_changes'])} changing cells all transition at the "
            f"expected tick; no-change cells constant); stop-edge witness: expected "
            f"S+1566+{psh}={stop_exp}, VCD last pin0 change={last_change}: {stop_ok}; "
            f"margin vs DUT shift edge = {margin} (informational: shift edge S+262+174k; "
            f"capture boundary PSH<=87)")
        (d / "boundary-witness.json").write_text(json.dumps(
            {"byte": bn, "ps": psh, "margin_vs_shift_edge": margin,
             "stop_edge": {"expected": stop_exp, "vcd": last_change, "ok": stop_ok},
             "bits": per}, indent=1))
    else:
        add("V4-boundary", True, "not applicable (clean baseline)")

    # ---- V5 (bp-mut): stimulus identity (must match) vs reply payload (must differ)
    if cfg.get("pin_ref"):
        refd = d.parent / cfg["pin_ref"]
        rdefs, rvalues = parse_vcd(refd / "trace.vcd")
        stim = ["raw_pins [7:0]", "peer_oe [7:0]", "peer_val [7:0]", "observed_pins_g [7:0]"]
        bad = []
        for nm in stim:
            if values.get(sym_of(defs, nm)) != rvalues.get(sym_of(rdefs, nm)):
                bad.append(nm)
        add("V5a-stimulus-identity", not bad,
            f"stimulus/pin timelines equal to {cfg['pin_ref']} (expected to MATCH): {not bad}; differing={bad}")
        rlog = parse_log(refd / "native.log")
        rframe2 = next(f for f in rlog["frames"] if f["i"] == ridx)
        rrows = rframe2["result"][:rframe2["len"]]
        payload_diff = [i for i in range(rframe["len"]) if rows[i] != rrows[i]]
        add("V5b-reply-differs", bool(payload_diff),
            f"READRX reply payload differs from clean twin (expected to DIFFER after altered RX "
            f"data): {len(payload_diff)}/{rframe['len']} bytes differ at {payload_diff}; "
            f"both frames crcok=1 (CRC covers payload; value not separately printed by TB)")
    else:
        add("V5a-stimulus-identity", True, "not applicable")
        add("V5b-reply-differs", True, "not applicable")

    # ---- V6 calibration (probe witnesses; committed-value model)
    ps = log["probe_shift"]
    ok6a = len(ps) == 128
    off_ok = True
    bit_ok = True
    for idx, (edge, bit) in enumerate(ps):
        n, k = divmod(idx, 8)
        e = S[n] + SHIFT_OFFSET + BIT_PERIOD * k
        if edge != e:
            off_ok = False
        if committed_bit(at_raw, e) != ("1" if bit else "0"):
            bit_ok = False
    pcs = [p[1] for p in log["probe_pc"]]
    exp_pc = [16, 32] + [48, 64, 80, 96, 112, 128, 144] * 16 + [240]
    ok6c = pcs == exp_pc
    ok6d = all(s in log["probe_edge"] for s in S)
    add("V6-calibration", ok6a and off_ok and bit_ok and ok6c and ok6d,
        f"PROBE SHIFT n={len(ps)}/128, shift edges==S_n+262+174k: {off_ok}, "
        f"probe bits==committed values (level at posedge e-1): {bit_ok}, "
        f"PC row order: {ok6c}, STARTEDGE grid: {ok6d}")

    # ---- V7 terminal (expected ticks DERIVED from the fixed grid, not the probe)
    # row-80 (wait_stop) schedule, anchored at the grid:
    #   last shift edge      E_sh  = S_15 + 262 + 174*7
    #   PHASE retire         E_pr  = E_sh + 87          (half-phase tail)
    #   PC-80 first probe    E_pr+1 (observation = latch+1; cross-check only)
    #   WAIT record held     E_h   = E_pr + 19          (record fetch; == probe+18)
    #   stop rise (stimulus) E_sr  = S_15 + 1566 + PSH  ; DUT read E_sr+1
    #   WAIT commit          E_c   = max(E_h, E_sr+1) + 2
    #   END                  E_c + 5*19                 (push, pad, lit, loop, end)
    #   ticks                = END - (RUNSTART - 1)     (start-accept edge)
    psh15 = psh_of(15)
    E_sh = S[15] + SHIFT_OFFSET + BIT_PERIOD * 7
    E_pr = E_sh + PHASE_TAIL
    E_h = E_pr + FETCH
    E_sr = S[15] + 9 * BIT_PERIOD + psh15
    E_c = max(E_h, E_sr + 1) + RETIRE_LAT
    end_edge = E_c + ROWS_AFTER_WAIT * FETCH
    ticks_derived = end_edge - (rs - START_ACCEPT_OFF)
    consistent = (ticks_derived == cfg["ticks"])
    w = log["waitends"]
    ok7 = False
    det7 = "no WAITEND"
    if len(w) == 1:
        t = w[0]
        ok7 = (t["done"] == 1 and t["fault"] == 0 and t["reason"] == 1 and t["tx"] == 0
               and t["rx"] == 16 and t["ticks"] == ticks_derived and consistent)
        det7 = (f"done={t['done']} fault={t['fault']} reason={t['reason']:02x} tx={t['tx']} "
                f"rx={t['rx']} ticks={t['ticks']} (grid-derived {ticks_derived}, "
                f"table constant {cfg['ticks']}, consistent={consistent}); "
                f"chain: shift={E_sh} retire={E_pr} held={E_h} stop_rise={E_sr} "
                f"commit={E_c} end={end_edge} start_accept={rs - START_ACCEPT_OFF}")
    add("V7-terminal", ok7, det7)

    allpass = all(c["status"] == "PASS" for c in checks.values())
    out = {"case": case, "config_key": cfg_key, "config": cfg, "runstart": rs,
           "decoded_bytes": [f"0x{b:02x}" if b is not None else None for b in decoded],
           "checks": checks, "pass": allpass}
    (d / "verdict.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{case}: {'PASS' if allpass else 'FAIL'} " +
          " ".join(f"{k}={v['status']}" for k, v in checks.items()))
    sys.exit(0 if allpass else 1)


if __name__ == "__main__":
    main()
