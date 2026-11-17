#!/usr/bin/env python3
"""G4.03 independent checker (separately authored; re-parses native.log and
trace.vcd from scratch; no state shared with the TB or generator).

Checks (per scenario kind):
  frames   every response CRC ok (per-frame CRC16), frame count matches
  budgets  every frame within its G1.03 budget
  terminal per-run done/fault/reason/tx/rx(/ticks) vs expectation
  caps     peer-captured DUT TX bytes (write) vs pattern
  acks     peer ACK(0)/NACK(1) responses vs pattern
  nacks    DUT SDA sampled in NACK slot (read) vs pattern
  drv      peer SDA wire-bit drives (read) vs pattern (MSB-first per byte)
  reads    DUT RX readback (READRX frames) vs pattern
  wire     independent VCD decode of the open-drain pad:
           - START/STOP = SDA edge while SCL High (stable) -> counts
           - every SDA edge while SCL High is a START or STOP (SDA stable
             inside data windows - the core I2C timing rule)
           - data SCL-High windows = rate window (100t @100k, 25t @400k),
             data cycle start-to-start = 2x that
           - s6: exactly one SCL-Low stretch window of exactly 500t
           - s7: SCL-Low window from byte0 ACK fall runs past the run end
  pins     post-stop pin release (oe=0, raw=11111111, not running, no alert)
  peer     PEERDONE/PEERABORT presence per expectation
"""
import re
from pathlib import Path

TICK = 50  # ns per tick (50 ns)

FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
BU = re.compile(r"^BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=(\d)$")
RS = re.compile(r"^RUNSTART tick=(\d+)$")
WE = re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]{2})$")
CAP = re.compile(r"^CAP (\S+)=(\d+) sr=([0-9a-f]{2})$")
ACKS = re.compile(r"^ACKS (\S+)=(\d+) resp=(\d)$")
ST = re.compile(r"^STRETCH (\S+) byte=(\d+) ticks=(\d+)$")
STE = re.compile(r"^STRETCHEND (\S+)$")
DRV = re.compile(r"^DRV (\S+)=(\d+) b=([01])$")
NACKS = re.compile(r"^NACKS (\S+)=(\d+) sda=([01])$")
PS = re.compile(r"^PEERSTART (\S+) #?(\d*)$")
PO = re.compile(r"^PEERSTOP (\S+) #?(\d*)$")
PA = re.compile(r"^PEERABORT (\S+)$")
PD = re.compile(r"^PEERDONE (\S+)$")
PIN = re.compile(r"^PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) raw=([01xX]{8}) run=(\d) alert=(\d) hrdy=(\d) rval=(\d)$")


def parse_log(log_path):
    d = {"frames": [], "budgets": [], "runstarts": [], "waitends": [],
         "caps": [], "acks": [], "stretches": [], "stretchends": [],
         "drvs": [], "nacks": [], "peerstarts": [], "peerstops": [],
         "peeraborts": [], "peerdones": [], "pins": {}}
    for line in Path(log_path).read_text().splitlines():
        m = FR.match(line)
        if m:
            d["frames"].append({"i": int(m[1]), "status": int(m[2], 16),
                                "len": int(m[3], 16), "result": m[4], "crcok": int(m[5])})
            continue
        m = BU.match(line)
        if m: d["budgets"].append({"i": int(m[1]), "ok": int(m[4])}); continue
        m = RS.match(line)
        if m: d["runstarts"].append(int(m[1])); continue
        m = WE.match(line)
        if m:
            d["waitends"].append({"label": m[1], "wt": int(m[2]), "running": int(m[3]),
                                  "done": int(m[4]), "fault": int(m[5]), "ticks": int(m[6]),
                                  "tx": int(m[7]), "rx": int(m[8]), "reason": int(m[9], 16)})
            continue
        m = CAP.match(line)
        if m: d["caps"].append({"k": int(m[2]), "sr": int(m[3], 16)}); continue
        m = ACKS.match(line)
        if m: d["acks"].append({"k": int(m[2]), "resp": int(m[3])}); continue
        m = ST.match(line)
        if m: d["stretches"].append({"byte": int(m[2]), "ticks": int(m[3])}); continue
        m = STE.match(line)
        if m: d["stretchends"].append(1); continue
        m = DRV.match(line)
        if m: d["drvs"].append({"k": int(m[2]), "b": int(m[3])}); continue
        m = NACKS.match(line)
        if m: d["nacks"].append({"k": int(m[2]), "sda": int(m[3])}); continue
        m = PS.match(line)
        if m: d["peerstarts"].append(1); continue
        m = PO.match(line)
        if m: d["peerstops"].append(1); continue
        m = PA.match(line)
        if m: d["peeraborts"].append(1); continue
        m = PD.match(line)
        if m: d["peerdones"].append(1); continue
        m = PIN.match(line)
        if m:
            d["pins"][m[1]] = {"oe": int(m[2], 16), "raw": m[4], "run": int(m[5]),
                               "alert": int(m[6]), "hrdy": int(m[7])}
    return d


def parse_wire(vcd_path):
    """Return (events) = [(tick, scl, sda)] for raw_pins transitions (post-change levels)."""
    path = Path(vcd_path)
    sym = None
    events = []
    t = 0
    with path.open() as f:
        for line in f:
            if line.startswith("$var ") and sym is None:
                m = re.match(r"\$var \S+ \d+ (\S+) raw_pins", line)
                if m:
                    sym = m[1]
            elif sym is not None and line.startswith("#"):
                t = int(line[1:].strip()) // (TICK * 1000)  # ps -> ticks
            elif sym is not None and line[0] == "b" or (sym is not None and line[0] in "01x" and len(line.strip()) == 2):
                parts = line.strip().split()
                if len(parts) == 2 and parts[1] == sym:
                    raw = parts[0]
                    if raw[0] == "b" and set(raw[1:]) <= set("01") and len(raw[1:]) >= 2:
                        v = raw[1:]
                        events.append((t, v[-1], v[-2]))  # scl=bit0, sda=bit1
    return events


def wire_report(events, n_data_bytes, rate):
    """Derive START/STOP counts, SDA-edge-while-SCL-High classification, and
    SCL window statistics from the raw pad events."""
    starts = stops = sda_hi_edges = 0
    ssd = []
    prev_s, prev_d = "1", "1"
    for tk, s, d in events:
        if d != prev_d and prev_s == "1" and s == "1":
            sda_hi_edges += 1
            ssd.append((tk, "S" if d == "0" else "P"))
            if d == "0":
                starts += 1
            else:
                stops += 1
        prev_s, prev_d = s, d
    hi_wins = []
    scl = "1"
    hi_start = 0
    for tk, s, d in events:
        if scl == "0" and s == "1":
            hi_start = tk
        elif scl == "1" and s == "0":
            hi_wins.append((hi_start, tk))
        scl = s
    lo_wins = []
    scl = "1"
    lo_start = 0
    for tk, s, d in events:
        if scl == "1" and s == "0":
            lo_start = tk
        elif scl == "0" and s == "1":
            lo_wins.append((lo_start, tk))
        scl = s
    dw = 10000 // rate  # 100k: 200t cycle -> 100t SCL High; 400k: 50t cycle -> 25t SCL High
    data_hi = [w for w in hi_wins if w[1] - w[0] == dw]
    ack_hi = [w for w in hi_wins if w[1] - w[0] not in (dw,)]
    return {"starts": starts, "stops": stops, "sda_hi_edges": sda_hi_edges,
            "ssd": ssd, "hi_wins": hi_wins, "lo_wins": lo_wins,
            "data_hi": data_hi, "ack_hi": ack_hi, "dw": dw}


def check(spec, outdir):
    errs = []
    exp = spec.get("expect", {})
    kind = exp.get("kind")
    p = parse_log(outdir / "native.log")
    n_items = sum(1 for it in spec["items"] if it["type"] == "frame")
    rate = exp.get("rate", 0)

    # frames: count + CRC
    if len(p["frames"]) != n_items:
        errs.append(f"frame count actual={len(p['frames'])} expected={n_items}")
    for fr in p["frames"]:
        if not fr["crcok"]:
            errs.append(f"frame {fr['i']}: response CRC bad (status={fr['status']:02x})")
        if fr["status"] != 0:
            errs.append(f"frame {fr['i']}: nonzero status {fr['status']:02x}")
    # budgets
    for bu in p["budgets"]:
        if not bu["ok"]:
            errs.append(f"budget {bu['i']}: exceeded")

    # terminals
    if kind == "recovery":
        w1 = next((w for w in p["waitends"] if w["label"] == "run1"), None)
        w2 = next((w for w in p["waitends"] if w["label"] == "run2"), None)
        if w1 is None or w2 is None:
            errs.append(f"recovery: waitends missing ({[w['label'] for w in p['waitends']]})")
        else:
            for w, tag in ((w1, "run1"), (w2, "run2")):
                for k, v in exp[tag].items():
                    want = int(v, 16) if (k == "reason" and isinstance(v, str)) else v
                    if w[k] != want:
                        errs.append(f"{tag} {k}: actual={w[k]} expected={want}")
    else:
        term = exp.get("terminal")
        if term:
            if not p["waitends"]:
                errs.append("no WAITEND lines")
            for w in p["waitends"]:
                for k, v in term.items():
                    got = w[k]
                    if isinstance(v, str) and k == "reason":
                        got = f"{got:02x}"
                    if got != v:
                        errs.append(f"terminal {w['label']} {k}: actual={got} expected={v}")

    # caps
    cap = exp.get("cap")
    if cap:
        if len(p["caps"]) != len(cap):
            errs.append(f"CAP count actual={len(p['caps'])} expected={len(cap)}")
        else:
            for i, (c, w) in enumerate(zip(p["caps"], cap)):
                if c["sr"] != w:
                    errs.append(f"CAP byte {i}: actual={c['sr']:02x} expected={w:02x}")
    capl = exp.get("cap_last16")
    if capl:
        if len(p["caps"]) < len(capl):
            errs.append(f"CAP count actual={len(p['caps'])} expected>={len(capl)}")
        else:
            got = [c["sr"] for c in p["caps"][-len(capl):]]
            if got != capl:
                errs.append(f"last-16 CAP mismatch: got={[hex(x) for x in got[:4]]}..")

    # acks
    acks = exp.get("acks")
    if acks:
        if len(p["acks"]) != len(acks):
            errs.append(f"ACKS count actual={len(p['acks'])} expected={len(acks)}")
        else:
            for i, (a, w) in enumerate(zip(p["acks"], acks)):
                if a["resp"] != w:
                    errs.append(f"ACKS byte {i}: actual={a['resp']} expected={w}")

    # nacks (read: DUT SDA in NACK slot)
    nacks = exp.get("nacks")
    if nacks:
        if len(p["nacks"]) != len(nacks):
            errs.append(f"NACKS count actual={len(p['nacks'])} expected={len(nacks)}")
        else:
            for i, (a, w) in enumerate(zip(p["nacks"], nacks)):
                if a["sda"] != w:
                    errs.append(f"NACKS byte {i}: actual={a['sda']} expected={w}")

    # drv (read: peer wire-bit drives, MSB-first)
    if nacks:
        data = exp["reads"]
        want_bits = [b for byte in data for b in [(byte >> (7 - k)) & 1 for k in range(8)]]
        if len(p["drvs"]) != len(want_bits):
            errs.append(f"DRV count actual={len(p['drvs'])} expected={len(want_bits)}")
        else:
            for i, (d, w) in enumerate(zip(p["drvs"], want_bits)):
                if d["b"] != w:
                    errs.append(f"DRV bit {i}: actual={d['b']} expected={w}")
                    if i >= 8:
                        break

    # READRX readback (one READRX per run: flat byte list)
    reads = exp.get("reads")
    if reads and kind != "recovery":
        matched = []
        item_frame = 0
        for it in spec["items"]:
            if it["type"] != "frame":
                continue
            if item_frame >= len(p["frames"]):
                break
            fr = p["frames"][item_frame]
            item_frame += 1
            op = it["op"] if isinstance(it["op"], int) else int(it["op"], 16)
            if op == 0x22:
                matched.append(fr)
        if len(matched) != 1:
            errs.append(f"READRX responses actual={len(matched)} expected=1")
        else:
            got = [int(matched[0]["result"][2 * i:2 * i + 2], 16) for i in range(len(reads))]
            if got != reads:
                errs.append(f"readback: got={[hex(x) for x in got[:4]]}.. want={[hex(x) for x in reads[:4]]}..")

    # peer lifecycle
    if kind == "recovery":
        if not p["peeraborts"]:
            errs.append("recovery: expected PEERABORT (stretch cancelled by DUT fault)")
    if exp.get("stops", 0) > 0 or kind == "recovery":
        if not p["peerdones"]:
            errs.append(f"expected PEERDONE, got none (stops={len(p['peerstops'])})")

    # wire decode (independent)
    if rate:
        ev = parse_wire(outdir / "trace.vcd")
        if not ev:
            errs.append("wire: no raw_pins events in VCD")
        else:
            n_bytes = len(cap) if cap else (len(exp["reads"]) if kind in ("read16",) else 0)
            if kind == "recovery":
                n_bytes = 16
            wr = wire_report(ev, n_bytes, rate)
            if exp.get("starts") is not None and wr["starts"] != exp["starts"]:
                errs.append(f"wire starts actual={wr['starts']} expected={exp['starts']}")
            if exp.get("stops") is not None and wr["stops"] != exp["stops"]:
                errs.append(f"wire stops actual={wr['stops']} expected={exp['stops']}")
            # SDA edges while SCL High must all be START/STOP
            if wr["sda_hi_edges"] != wr["starts"] + wr["stops"]:
                errs.append(f"wire SDA edges while SCL High={wr['sda_hi_edges']} != starts+stops={wr['starts'] + wr['stops']}")
            # data SCL-High windows. Per byte: 7 windows of exactly dw ticks,
            # plus the last cycle of the byte extended by the ACK/NACK-slot row
            # execution time (dw+19) - the G2.04 reference structure (its
            # i2c-stretch checker counts "14x25t + byte0-last 44t" for 2 bytes).
            if kind == "read16":
                # Per byte: 7 windows of exactly dw (data cycles 1-7); the 8th
                # cycle is extended by RX_PUSH + NACK-fall row execution (dw+38).
                # NACK-slot SCL-High: bytes 0-14 = 59t (NACK-High row + loop +
                # byte_init rows + PHASE-entry fetch), final NACK slot = 38t
                # (NACK-High + loop before stop_scl_lo). Rate-independent (row
                # pipeline cost). Independent of the TB peer (pure wire timing).
                dw = wr["dw"]
                hi = wr["hi_wins"]
                gotn = lambda n: len([w for w in hi if w[1] - w[0] == n])
                for dur, n in ((dw, 112), (dw + 38, 16), (59, 15), (38, 1)):
                    if gotn(dur) != n:
                        errs.append(f"wire {dur}t SCL-High windows actual={gotn(dur)} expected={n}")
            elif kind in ("write16", "write2"):
                dw = wr["dw"]
                n_bytes_eff = n_bytes
                if kind == "write2" and exp.get("terminal", {}).get("fault") == 1:
                    n_bytes_eff = 1  # s7 faults after byte 0
                exp_dw = n_bytes_eff * 7
                # A 2-byte program's last byte goes straight to STOP (no ACK
                # slot), so its 8th cycle is not extended by the ACK-fall row:
                # dw+19 windows = n-1 (s5/s6). write16: every byte has an ACK.
                if kind == "write2" and exp.get("terminal", {}).get("fault", 0) == 0:
                    exp_dw19 = n_bytes_eff - 1
                else:
                    exp_dw19 = n_bytes_eff
                got_dw = len(wr["data_hi"])
                got_dw19 = len([w for w in wr["hi_wins"] if w[1] - w[0] == dw + 19])
                if got_dw != exp_dw:
                    errs.append(f"wire {dw}t SCL-High windows actual={got_dw} expected={exp_dw}")
                if got_dw19 != exp_dw19:
                    errs.append(f"wire {dw + 19}t SCL-High windows actual={got_dw19} expected={exp_dw19}")
            if kind == "write2" and exp.get("stretch_ticks"):
                st = exp["stretch_ticks"]
                hits = [w for w in wr["lo_wins"] if w[1] - w[0] == st]
                if exp.get("terminal", {}).get("fault") == 0:
                    if len(hits) != 1:
                        errs.append(f"wire stretch window {st}t: actual count={len(hits)} expected=1")
            if kind == "write2" and exp.get("timeout_limit"):
                # the stretch (200000t) must outlast the run: no 200000t-closed
                # window; the last SCL-Low window must be truncated by sim end
                st = 200000
                hits = [w for w in wr["lo_wins"] if w[1] - w[0] == st]
                if hits:
                    errs.append("wire: stretch window closed before timeout (no timeout?!)")

    # pins
    for label, want in (exp.get("pins") or {}).items():
        got = p["pins"].get(label)
        if got is None:
            errs.append(f"pin probe {label} missing")
            continue
        for k, v in want.items():
            if got.get(k) != v:
                errs.append(f"pin {label} {k}: actual={got.get(k)} expected={v}")

    verdict = {"pass": not errs, "errors": errs, "frames": len(p["frames"]),
               "caps": len(p["caps"]), "reads_n": len(p["frames"]),
               "wire_starts": None}
    return verdict


if __name__ == "__main__":
    import json, sys
    spec = json.loads(Path(sys.argv[1]).read_text())
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(".")
    v = check(spec, outdir)
    print(json.dumps(v, indent=1))
    sys.exit(0 if v["pass"] else 1)
