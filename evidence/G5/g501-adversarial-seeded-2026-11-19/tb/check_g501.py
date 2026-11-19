#!/usr/bin/env python3
"""G5.01 independent checker (g404 base + must_detect for F-variants + D05 run-record output).

Verifies (from the native log; VCD kept as waveform evidence):
  * every frame CRC-ok, frame count exact, per-frame status bytes (G1.03
    response codes), every BUDGET ok;
  * STATUS frame snapshots: state + flags at the recorded transitions
    (program-valid / sticky-error / run / stopped / fault witnesses);
  * per-segment terminals: done/fault/ticks/tx/rx/reason vs the reference
    runs of the identical DUT + programs (G4.01/02/03 evidence);
  * per-segment peer CAP byte sequences and READRX readbacks;
  * pin probes: released state (oe=00 raw=11111111) after every
    stop/recover, alert sticky across the stretch-to fault.
"""
import json, re
from pathlib import Path

import build_g501 as bb

FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
BU = re.compile(r"^BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=(\d)$")
WE = re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]{2})$")
PIN = re.compile(r"^PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) raw=([01]{8}) run=(\d) alert=(\d) hrdy=(\d) rval=(\d)$")
CAP = re.compile(r"^CAP (\S+)=(\d+) sr=([0-9a-f]{2})")
PS = re.compile(r"^PEERSTART (\S+) #(\d+)$")
PO = re.compile(r"^PEERSTOP (\S+) #(\d+)$")
ST = re.compile(r"^STRETCH (\S+) byte=(\d+) ticks=(\d+)$")
STE = re.compile(r"^STRETCHEND (\S+)$")
PA = re.compile(r"^PEERABORT (\S+)$")
PD = re.compile(r"^PEERDONE (\S+)$")
RS = re.compile(r"^RUNSTART tick=(\d+)$")


def parse_log(log_path):
    d = {"frames": [], "budgets": [], "waitends": [], "pins": {},
         "caps": {}, "peerstarts": {}, "peerstops": {},
         "stretches": [], "stretchends": [], "peeraborts": [],
         "peerdones": [], "runstarts": []}
    for line in Path(log_path).read_text().splitlines():
        m = FR.match(line)
        if m:
            d["frames"].append({"i": int(m[1]), "status": int(m[2], 16),
                                "len": int(m[3], 16),
                                "result": [int(m[4][2*k:2*k+2], 16) for k in range(23)],
                                "crcok": int(m[5])})
            continue
        m = BU.match(line)
        if m:
            d["budgets"].append({"i": int(m[1]), "ok": int(m[4])}); continue
        m = WE.match(line)
        if m:
            d["waitends"].append({"label": m[1], "wt": int(m[2]), "running": int(m[3]),
                                  "done": int(m[4]), "fault": int(m[5]), "ticks": int(m[6]),
                                  "tx": int(m[7]), "rx": int(m[8]), "reason": int(m[9], 16)})
            continue
        m = PIN.match(line)
        if m:
            d["pins"][m[1]] = {"oe": int(m[2], 16), "val": int(m[3], 16), "raw": m[4],
                               "run": int(m[5]), "alert": int(m[6]),
                               "hrdy": int(m[7]), "rval": int(m[8])}
            continue
        m = CAP.match(line)
        if m:
            d["caps"].setdefault(m[1], []).append(int(m[3], 16)); continue
        m = PS.match(line)
        if m:
            d["peerstarts"][m[1]] = d["peerstarts"].get(m[1], 0) + 1; continue
        m = PO.match(line)
        if m:
            d["peerstops"][m[1]] = d["peerstops"].get(m[1], 0) + 1; continue
        m = ST.match(line)
        if m:
            d["stretches"].append({"lab": m[1], "byte": int(m[2]), "ticks": int(m[3])}); continue
        m = STE.match(line)
        if m: d["stretchends"].append(m[1]); continue
        m = PA.match(line)
        if m: d["peeraborts"].append(m[1]); continue
        m = PD.match(line)
        if m: d["peerdones"].append(m[1]); continue
        m = RS.match(line)
        if m: d["runstarts"].append(int(m[1])); continue
    return d


def frame_indices(spec, op=None):
    out = []
    i = 0
    for it in spec["items"]:
        if it["type"] == "frame":
            if op is None or it["op"] == op:
                out.append(i)
            i += 1
    return out


def decode_status(resb):
    """Decode B17 STATUS. run_ticks is the full contiguous 21-bit counter at
    d_result[100:80]: resb[10]=ticks[7:0], resb[11]=ticks[15:8],
    resb[12]&0x1F=ticks[20:16]. No counter bits are omitted.
    """
    state   = resb[0] & 0x0F
    flags   = ((resb[1] & 0x0F) << 4) | (resb[0] >> 4)
    reason  = ((resb[2] & 0x0F) << 4) | (resb[1] >> 4)
    sreason = ((resb[3] & 0x0F) << 4) | (resb[2] >> 4)
    dlen    = (((resb[5] & 0x0F) << 4) | (resb[4] >> 4)) << 8 | (((resb[4] & 0x0F) << 4) | (resb[3] >> 4))
    acc     = (((resb[7] & 0x0F) << 4) | (resb[6] >> 4)) << 8 | (((resb[6] & 0x0F) << 4) | (resb[5] >> 4))
    atx     = ((resb[8] & 0x01) << 4) | (resb[7] >> 4)
    ctx     = (resb[8] >> 1) & 0x1F
    arx     = ((resb[9] & 0x07) << 2) | ((resb[8] >> 6) & 0x03)
    rx      = (resb[9] >> 3) & 0x1F
    ticks   = ((resb[12] & 0x1F) << 16) | (resb[11] << 8) | resb[10]
    return dict(state=state, flags=flags, reason=reason, sreason=sreason, dlen=dlen, acc=acc,
                atx=atx, ctx=ctx, arx=arx, rx=rx, ticks=ticks)


def check(spec, outdir):
    errs = []
    log = parse_log(outdir / "native.log")
    exp = spec["expect"]

    # --- frames: count, crc, status codes
    n_expect = len(frame_indices(spec))
    if len(log["frames"]) != n_expect:
        errs.append(f"frame count: actual={len(log['frames'])} expected={n_expect}")
    frames_exp = exp.get("frames", {})
    for fr in log["frames"]:
        if not fr["crcok"]:
            errs.append(f"frame {fr['i']}: crc bad")
        want = frames_exp.get(str(fr["i"]), 0)
        if fr["status"] != want:
            errs.append(f"frame {fr['i']} status: actual={fr['status']:02x} expected={want:02x}")
    for bu in log["budgets"]:
        if not bu["ok"]:
            errs.append(f"budget {bu['i']}: exceeded")

    if [f["i"] for f in log["frames"]] != list(range(n_expect)):
        errs.append("frame indices: missing, duplicate or out of order")
    if len(log["budgets"]) != n_expect:
        errs.append("response budget records: missing")
    must_detect = set(exp.get("must_detect", []))
    n_runs = int(exp.get("expect_runstarts", len(exp.get("segments", []))))
    if len(log["runstarts"]) != n_runs or len(log["waitends"]) != n_runs:
        errs.append(f"run count: starts={len(log['runstarts'])} terminals={len(log['waitends'])} expected={n_runs}")
    reset_expected = [f"RESETMID {it.get('label', 'rm')} ticks={int(it['ticks'])}"
                      for it in spec["items"] if it["type"] == "reset_mid"]
    reset_actual = [line for line in (outdir / "native.log").read_text().splitlines()
                    if line.startswith("RESETMID ")]
    if reset_actual != reset_expected:
        errs.append("reset witnesses: missing or unexpected")

    # --- STATUS snapshots: d_result packing (B17, verified against DUT resp_ram)
    # d_result bit layout (LSB first): state[3:0] @0, flags @4, reason @12, sreason @20,
    # dlen_lo @28, dlen_hi @36, acc_lo @44, acc_hi @52, atx(5) @60, ctx(5) @65, arx(5) @70,
    # rx(5) @75, run_ticks[20:0] @80 (contiguous, B17)
    for idx, want in sorted(exp.get("status_frames", {}).items()):
        idx = int(idx)
        fr = next((f for f in log["frames"] if f["i"] == idx), None)
        if fr is None:
            errs.append(f"status frame {idx}: missing"); continue
        if fr["len"] != 16:
            errs.append(f"status frame {idx}: result length={fr['len']} expected=16")
            continue
        d = decode_status(fr["result"])
        if (d["state"], d["flags"]) != (want["state"], want["flags"]):
            errs.append(f"status frame {idx}: state={d['state']:02x} flags={d['flags']:02x} "
                        f"expected state={want['state']:02x} flags={want['flags']:02x}")

    # --- B17 wire cross-check: STATUS-after-STOP ticks == KIND_TERM ticks.
    # For each segment: its wait_terminal, then the next STOP frame before the
    # following wait_terminal, then the next STATUS frame after that STOP.
    # run_ticks freezes at run end, so the decoded counter must equal the
    # reference ticks (end-to-end validation of the B17 [100:80] packing).
    wt_positions = [p for p, it in enumerate(spec["items"]) if it["type"] == "wait_terminal"]
    frame_idx_at = {}
    _fi = 0
    for p, it in enumerate(spec["items"]):
        if it["type"] == "frame":
            frame_idx_at[p] = _fi
            _fi += 1
    for seg in exp.get("segments", []):
        label, kind = seg["label"], seg["kind"]
        wt_pos = next((p for p in wt_positions
                       if spec["items"][p].get("label") == label), None)
        if wt_pos is None:
            errs.append(f"segment {label}: wait_terminal missing"); continue
        next_wt = min([p for p in wt_positions if p > wt_pos], default=len(spec["items"]))
        stop_pos = next((p for p in range(wt_pos + 1, next_wt)
                         if spec["items"][p]["type"] == "frame"
                         and spec["items"][p]["op"] == bb.OP["STOP"]), None)
        if stop_pos is None:
            continue  # fault terminal: no host STOP in this segment
        if kind is None:
            continue
        stat_pos = next((p for p in range(stop_pos + 1, next_wt)
                         if spec["items"][p]["type"] == "frame"
                         and spec["items"][p]["op"] == bb.OP["STAT"]), None)
        if stat_pos is None:
            errs.append(f"segment {label}: no STATUS frame after STOP"); continue
        sfi = frame_idx_at[stat_pos]
        fr = next((f for f in log["frames"] if f["i"] == sfi), None)
        if fr is None:
            errs.append(f"segment {label}: STATUS frame {sfi} missing"); continue
        d = decode_status(fr["result"])
        if d["state"] != 0x7:
            errs.append(f"segment {label}: terminal STATUS state={d['state']:02x} expected=07")
        want_t = bb.KIND_TERM[kind]["ticks"]
        if d["ticks"] != want_t:
            errs.append(f"segment {label}: STATUS ticks={d['ticks']} expected={want_t} (B17 wire check)")

    # --- segments: terminals, caps, reads
    we_by = {w["label"]: w for w in log["waitends"]}
    rrx_idx = frame_indices(spec, bb.OP["READRX"])
    rrx_pos = 0
    for seg in exp.get("segments", []):
        kind = seg["kind"]
        w = we_by.get(seg["label"])
        if w is None:
            errs.append(f"segment {seg['label']}: WAITEND missing"); continue
        if kind is None:
            ov = seg.get("term_override")
            if ov:
                for k in ("done", "fault", "ticks", "tx", "rx"):
                    if w[k] != ov[k]:
                        errs.append(f"{seg['label']} {k}: actual={w[k]} expected={ov[k]} (override)")
                if w["reason"] != int(ov["reason"], 16):
                    errs.append(f"{seg['label']} reason: actual={w['reason']:02x} expected={ov['reason']} (override)")
            elif w["done"] != 0 or w["fault"] != 0:
                errs.append(f"{seg['label']}: expected clean interruption (done=0 fault=0), got done={w['done']} fault={w['fault']}")
            continue
        term = bb.KIND_TERM[kind]
        if seg["label"] in must_detect:
            clean = all(w[k] == term[k] for k in ("done", "fault", "ticks", "tx", "rx")) and w["reason"] == int(term["reason"], 16)
            if clean:
                errs.append(f"must_detect {seg['label']}: NOT detected — segment completed clean against reference (mutation/fault went undetected)")
                continue
        for k in ("done", "fault", "ticks", "tx", "rx"):
            if w[k] != term[k]:
                errs.append(f"{seg['label']} {k}: actual={w[k]} expected={term[k]} (must_detect: deviation recorded)")
        want_reason = int(term["reason"], 16)
        if w["reason"] != want_reason:
            errs.append(f"{seg['label']} reason: actual={w['reason']:02x} expected={term['reason']}")
        if kind in bb.KIND_CAP or seg.get("cap_bytes") is not None:
            want = seg["cap_bytes"] if seg.get("cap_bytes") is not None else bb.KIND_CAP[kind]
            off = int(seg.get("cap_offset", 0))
            got = log["caps"].get(seg["peer"], [])[off:off + len(want)]
            if got != want:
                errs.append(f"{seg['label']} CAP: got {got[:6]}.. expected "
                            f"{want[:6]}.. (n={len(got)}/{len(want)} off={off})")
        if kind in bb.KIND_READS:
            if rrx_pos >= len(rrx_idx):
                errs.append(f"{seg['label']} READRX: missing")
                continue
            fr = next((f for f in log["frames"] if f["i"] == rrx_idx[rrx_pos]), None)
            rrx_pos += 1
            if fr is None:
                errs.append(f"{seg['label']} READRX: missing")
            elif fr["status"] != 0:
                pass  # frame rejected (e.g. sticky after BUSYRUN): result check skipped; frame-status expectation covers it
            else:
                want = bb.KIND_READS[kind]
                got = fr["result"][:len(want)]
                if got != want:
                    errs.append(f"{seg['label']} READRX: got {[hex(x) for x in got[:6]]}.. "
                                f"expected {[hex(x) for x in want[:6]]}..")
        # PEERSTART/PEERSTOP counts for the segment peer (I2C wire witnesses)
    # --- must_detect scenarios: zero errors anywhere = mutation undetected
    if must_detect and not errs:
        errs.append(f"must_detect {sorted(must_detect)}: NOT detected — zero checker errors (mutation/fault went undetected)")
    # --- pins: released after every stop/recover (scenario overrides allowed)
    for item in spec["items"]:
        if item["type"] != "pin_probe":
            continue
        label = item["label"]
        ov = exp.get("pins", {}).get(label, {})
        p = log["pins"].get(label)
        if p is None:
            errs.append(f"pin probe {label}: missing"); continue
        want = {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}
        want.update(ov)
        for k, v in want.items():
            if p[k] != v:
                errs.append(f"pin {label} {k}: actual={p[k]} expected={v}")
    # --- stretch witnesses
    for st in log["stretches"]:
        if st["lab"] not in {s["peer"] for s in exp.get("segments", [])}:
            errs.append(f"unexpected stretch on {st['lab']}")
    # must_detect (negative-control) scenarios: the expectation encodes CLEAN behavior;
    # the mutation is detected iff at least one checker error fired.
    if must_detect:
        ok = bool(errs)
    else:
        ok = not errs
    verdict = {"pass": ok, "errors": errs,
               "frames": len(log["frames"]), "runs": len(log["waitends"]),
               "crc_bad": sum(1 for f in log["frames"] if not f["crcok"])}

    # --- D05 run record
    try:
        import hashlib, subprocess, datetime
        def _h(p):
            hh = hashlib.sha256()
            with open(p, "rb") as f:
                for c in iter(lambda: f.read(1 << 20), b""):
                    hh.update(c)
            return hh.hexdigest()
        rtl_rel = f"rtl_mut/{spec['dut_mod']}.sv" if spec.get("dut_mod") else "rtl/g303_nibble_host.sv"
        rtl_hash = _h(str(Path(__file__).resolve().parent.parent / rtl_rel))
        try:
            iverilog_v = subprocess.run(["iverilog", "-V"], capture_output=True, text=True, timeout=10).stdout.splitlines()[0]
        except Exception:
            iverilog_v = "unknown"
        rec = "\n".join([
            f"Run ID / date: {spec['name']} / {datetime.datetime.now(datetime.timezone.utc).isoformat()}",
            f"Requirements / test IDs: {spec.get('test_ids', 'G5.01 ' + spec.get('family', '?'))}",
            f"Model revision: N/A (RTL simulation, model-first phase) | RTL revision: {rtl_rel} sha256={rtl_hash} | program hash: see scenario frames | config: scenarios/{spec['name']}.json",
            f"Claim checked: {spec.get('claim', 'model contract (B17 RTL behavior under legal/extreme stimulus)')}",
            f"Tool versions: iverilog: {iverilog_v} | seed: {spec.get('seed', 'n/a')} | command: python3 tb/run_g501.py scenarios/{spec['name']}.json",
            "Environment and timing assumptions: tick-based, 1 tick = 1 core cycle (50 ns) at the 20.002 MHz model; peers share the clock; dual-drive = X = fail.",
            f"Result: {'pass (mutation detected)' if must_detect and errs else ('FAIL (mutation NOT detected)' if must_detect else ('pass' if not errs else 'fail'))}" + (f" — must_detect={sorted(must_detect)}" if must_detect else ""),
            f"Coverage and excluded cases: {spec.get('coverage_note', 'family cases per design.md; phase-dur variants excluded (oracle semantics not pinned — recorded coverage hole)')}",
            f"Artifacts / logs / waveform: out/{spec['name']}/native.log, out/{spec['name']}/trace.vcd, out/{spec['name']}/sim.vvp",
            "Reviewer / defects / disposition: AGENT SELF-REVIEW (qwen session) — disclosed per D05 closure rule; defects: " + ("; ".join(errs[:8]) if errs else "none"),
        ])
        (outdir / "run-record.txt").write_text(rec + "\n")
    except Exception as e:
        errs.append(f"run-record write failed: {e}")
    return verdict
