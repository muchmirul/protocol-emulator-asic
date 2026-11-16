#!/usr/bin/env python3
"""G4.02 independent checker (separately authored; re-parses native.log
from scratch; no state shared with the TB or generator).

Log grammar (emitted by the generated TB, see gen_tb_g402.py docstring):
  FRAME <i> status=<2h> len=<2h> result=<46h> crcok=<b>
  BUDGET <i> cyc=<d> lim=<d> ok=<b>
  RUNSTART tick=<d>
  WAITEND <label> wt=<d> running=<b> done=<b> fault=<b> ticks=<d> tx=<d> rx=<d> reason=<2h>
  CAP <label>=<k> sr=<2h>
  DRV <label>=<k> b=<b>
  SBYTE <label> run=<d> falls=<d> rises=<d> end_sck=<b> gap_sck=<b>
  SPIPEERDONE <label> bytes=<d>
  PIN <label> oe=<2h> val=<2h> raw=<8b> run=<b> alert=<b> hrdy=<b> rval=<b>
  PEERDONE <label>
"""
import re
from pathlib import Path

FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
BU = re.compile(r"^BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=(\d)$")
RS = re.compile(r"^RUNSTART tick=(\d+)$")
WE = re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]{2})$")
CAP = re.compile(r"^CAP (\S+)=(\d+) sr=([0-9a-f]{2})$")
DRV = re.compile(r"^DRV (\S+)=(\d+) b=([01])$")
SB = re.compile(r"^SBYTE (\S+) run=(\d+) falls=(\d+) rises=(\d+) end_sck=(\d) gap_sck=(\d)$")
SPD = re.compile(r"^SPIPEERDONE (\S+) bytes=(\d+)$")
PIN = re.compile(r"^PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) raw=([01]{8}) run=(\d) alert=(\d) hrdy=(\d) rval=(\d)$")
PD = re.compile(r"^PEERDONE (\S+)$")


def parse(log_path):
    d = {"frames": [], "budgets": [], "runstarts": [], "waitends": {},
         "caps": {}, "drvs": {}, "sbytes": {}, "spipeerdones": {},
         "pins": {}, "peerdones": []}
    for line in Path(log_path).read_text().splitlines():
        m = FR.match(line)
        if m:
            d["frames"].append({"i": int(m[1]), "status": int(m[2], 16),
                                "len": int(m[3], 16), "result": m[4],
                                "crcok": int(m[5])})
            continue
        m = BU.match(line)
        if m: d["budgets"].append({"i": int(m[1]), "cyc": int(m[2]), "lim": int(m[3]), "ok": int(m[4])}); continue
        m = RS.match(line)
        if m: d["runstarts"].append(int(m[1])); continue
        m = WE.match(line)
        if m: d["waitends"][m[1]] = {"wt": int(m[2]), "running": int(m[3]), "done": int(m[4]),
                                     "fault": int(m[5]), "ticks": int(m[6]), "tx": int(m[7]),
                                     "rx": int(m[8]), "reason": int(m[9], 16)}; continue
        m = CAP.match(line)
        if m: d["caps"].setdefault(m[1], []).append({"k": int(m[2]), "sr": int(m[3], 16)}); continue
        m = DRV.match(line)
        if m: d["drvs"].setdefault(m[1], []).append({"k": int(m[2]), "b": int(m[3])}); continue
        m = SB.match(line)
        if m: d["sbytes"].setdefault(m[1], []).append({"run": int(m[2]), "falls": int(m[3]),
                                                        "rises": int(m[4]), "end_sck": int(m[5]),
                                                        "gap_sck": int(m[6])}); continue
        m = SPD.match(line)
        if m: d["spipeerdones"][m[1]] = int(m[2]); continue
        m = PIN.match(line)
        if m: d["pins"][m[1]] = {"oe": int(m[2], 16), "val": int(m[3], 16), "raw": m[4],
                                 "run": int(m[5]), "alert": int(m[6]), "hrdy": int(m[7]), "rval": int(m[8])}; continue
        m = PD.match(line)
        if m: d["peerdones"].append(m[1]); continue
    return d


def check(spec, outdir):
    errs = []
    exp = spec.get("expect", {})
    p = parse(outdir / "native.log")
    n_items = sum(1 for it in spec["items"] if it["type"] == "frame")

    # frames: count + CRC
    if len(p["frames"]) != n_items:
        errs.append(f"frame count actual={len(p['frames'])} expected={n_items}")
    for fr in p["frames"]:
        if not fr["crcok"]:
            errs.append(f"frame {fr['i']}: response CRC bad (status={fr['status']:02x})")

    # budgets
    for bu in p["budgets"]:
        if not bu["ok"]:
            errs.append(f"budget {bu['i']}: {bu['cyc']} > {bu['lim']}")

    # terminals: apply the terminal expectation to EVERY waitend (per run)
    term = exp.get("terminal")
    if term:
        labs = list(p["waitends"].keys())
        if not labs:
            errs.append("no WAITEND lines")
        ticks = []
        for lab in labs:
            w = p["waitends"][lab]
            ticks.append(w["ticks"])
            for k, v in term.items():
                if w.get(k) != v:
                    errs.append(f"terminal {lab} {k}: actual={w.get(k)} expected={v}")
        if ticks and len(set(ticks)) > 1:
            errs.append(f"run ticks not stable across runs: {ticks}")

    # CAP capture (MOSI bytes captured by the peer)
    cap = exp.get("cap")
    if cap:
        caps = p["caps"].get("spi", [])
        want = cap["bytes"]
        if len(caps) != len(want):
            errs.append(f"CAP count actual={len(caps)} expected={len(want)}")
        else:
            for i, (c, w) in enumerate(zip(caps, want)):
                if c["sr"] != w:
                    errs.append(f"CAP byte {i}: actual={c['sr']:02x} expected={w:02x}")
                    if i >= 8:
                        break

    # READRX readback (MISO bytes received by the DUT), matched by request order
    reads = exp.get("reads")
    if reads:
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
        if len(matched) != len(reads):
            errs.append(f"READRX responses actual={len(matched)} expected={len(reads)}")
        for ri, (want, fr) in enumerate(zip(reads, matched)):
            got = [int(fr["result"][2 * i:2 * i + 2], 16) for i in range(len(want))]
            if got != want:
                errs.append(f"MISO readback run {ri}: got={[hex(x) for x in got[:4]]}.. want={[hex(x) for x in want[:4]]}..")

    # SBYTE: per-run SCK edge counts + CS/SCK idle levels
    sb_exp = exp.get("sbyte")
    if sb_exp:
        sb = p["sbytes"].get("spi", [])
        if len(sb) != len(sb_exp):
            errs.append(f"SBYTE runs actual={len(sb)} expected={len(sb_exp)}")
        for ri, (got, want) in enumerate(zip(sb, sb_exp)):
            for k, v in want.items():
                if got.get(k) != v:
                    errs.append(f"SBYTE run {ri} {k}: actual={got.get(k)} expected={v}")

    # SPIPEERDONE
    if exp.get("cap"):
        if p["spipeerdones"].get("spi") != len(exp["cap"]["bytes"]):
            errs.append(f"SPIPEERDONE actual={p['spipeerdones'].get('spi')} expected={len(exp['cap']['bytes'])}")

    # pins
    for label, want in (exp.get("pins") or {}).items():
        got = p["pins"].get(label)
        if got is None:
            errs.append(f"pin probe {label} missing")
            continue
        for k, v in want.items():
            if got.get(k) != v:
                errs.append(f"pin {label} {k}: actual={got.get(k)} expected={v}")

    return {"scenario": spec.get("name"), "pass": not errs, "errors": errs,
            "frames": len(p["frames"]), "budgets": len(p["budgets"]),
            "runstarts": p["runstarts"],
            "ticks_per_run": [p["waitends"][l]["ticks"] for l in p["waitends"]],
            "sbyte": p["sbytes"].get("spi", []),
            "cap_bytes": [c["sr"] for c in p["caps"].get("spi", [])]}
