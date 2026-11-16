#!/usr/bin/env python3
"""G4.01 independent checker (separately authored; re-parses native.log +
VCD from scratch; no state shared with the TB or generator).

Log grammar (emitted by the generated TB, see gen_tb_g401.py docstring):
  FRAME <i> status=<2h> len=<2h> result=<46h> crcok=<b>
  BUDGET <i> cyc=<d> lim=<d> ok=<b>
  RUNSTART tick=<d>
  WAITEND <label> wt=<d> running=<b> done=<b> fault=<b> ticks=<d> tx=<d> rx=<d> reason=<2h>
  CAP <label>=<k> sr=<2h> stop=<b>
  UARTDONE <label> count=<d> fe=<d>
  TXDRIVE <label>=<k> b=<2h>
  UARTTXDONE <label> count=<d>
  PIN <label> oe=<2h> val=<2h> raw=<8b> run=<b> alert=<b> hrdy=<b> rval=<b>
  RESETMID <label> ticks=<d>
  PEERDONE <label>
"""
import json, re
from pathlib import Path

FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
BU = re.compile(r"^BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=(\d)$")
RS = re.compile(r"^RUNSTART tick=(\d+)$")
WE = re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]{2})$")
CAP = re.compile(r"^CAP (\S+)=(\d+) sr=([0-9a-f]{2}) stop=(\d)$")
UD = re.compile(r"^UARTDONE (\S+) count=(\d+) fe=(\d+)$")
TD = re.compile(r"^TXDRIVE (\S+)=(\d+) b=([0-9a-f]{2})$")
TDN = re.compile(r"^UARTTXDONE (\S+) count=(\d+)$")
PIN = re.compile(r"^PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) raw=([01]{8}) run=(\d) alert=(\d) hrdy=(\d) rval=(\d)$")
RM = re.compile(r"^RESETMID (\S+) ticks=(\d+)$")
PD = re.compile(r"^PEERDONE (\S+)$")


def parse(log_path):
    d = {"frames": [], "budgets": [], "runstarts": [], "waitends": {},
         "caps": {}, "uartdones": {}, "txdrives": {}, "txdones": {},
         "pins": {}, "resetmids": {}, "peerdones": []}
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
        if m: d["caps"].setdefault(m[1], []).append({"k": int(m[2]), "sr": int(m[3], 16), "stop": int(m[4])}); continue
        m = UD.match(line)
        if m: d["uartdones"][m[1]] = {"count": int(m[2]), "fe": int(m[3])}; continue
        m = TD.match(line)
        if m: d["txdrives"].setdefault(m[1], []).append({"k": int(m[2]), "b": int(m[3], 16)}); continue
        m = TDN.match(line)
        if m: d["txdones"][m[1]] = {"count": int(m[2])}; continue
        m = PIN.match(line)
        if m: d["pins"][m[1]] = {"oe": int(m[2], 16), "val": int(m[3], 16), "raw": m[4],
                                 "run": int(m[5]), "alert": int(m[6]), "hrdy": int(m[7]), "rval": int(m[8])}; continue
        m = RM.match(line)
        if m: d["resetmids"][m[1]] = int(m[2]); continue
        m = PD.match(line)
        if m: d["peerdones"].append(m[1]); continue
    return d


def check(spec, outdir):
    errs = []
    exp = spec.get("expect", {})
    p = parse(outdir / "native.log")
    n_items = sum(1 for it in spec["items"] if it["type"] == "frame")

    # frames: all crcok, count matches
    if len(p["frames"]) != n_items:
        errs.append(f"frame count actual={len(p['frames'])} expected={n_items}")
    for fr in p["frames"]:
        if not fr["crcok"]:
            errs.append(f"frame {fr['i']}: response CRC bad (status={fr['status']:02x})")

    # budgets
    for bu in p["budgets"]:
        if not bu["ok"]:
            errs.append(f"budget {bu['i']}: {bu['cyc']} > {bu['lim']}")

    # terminal_first (FIRST WAITEND — e.g. the framing-error fault terminal)
    tf = exp.get("terminal_first")
    if tf:
        labs = list(p["waitends"].keys())
        w0 = p["waitends"][labs[0]] if labs else None
        if w0 is None:
            errs.append("terminal_first: no WAITEND line")
        else:
            for k, v in tf.items():
                if w0.get(k) != v:
                    errs.append(f"terminal_first {k}: actual={w0.get(k)} expected={v}")

    # terminal (LAST WAITEND — multi-run scenarios)
    term = exp.get("terminal")
    if term:
        labs = list(p["waitends"].keys())
        lab = labs[-1] if labs else None
        if lab is None:
            errs.append("no WAITEND line")
        else:
            w = p["waitends"][lab]
            for k, v in term.items():
                if w.get(k) != v:
                    errs.append(f"terminal {k}: actual={w.get(k)} expected={v}")

    # UART prefix check (reset-interruption: leading captured bytes must match)
    up_ = exp.get("uart_prefix")
    if up_:
        caps = p["caps"].get("cap", [])
        pat = up_["pattern"]
        good = 0
        for i, c in enumerate(caps):
            if i < len(pat) and c["sr"] == pat[i] and c["stop"] == 1:
                good += 1
            else:
                break
        if not (up_["min_good"] <= good <= up_["max_good"]):
            errs.append(f"uart_prefix good={good} expected in [{up_['min_good']},{up_['max_good']}] "
                        f"(captured={[hex(c['sr']) for c in caps[:8]]})")
        ud = p["uartdones"].get("cap")
        if ud and ud["fe"] != up_.get("fe", 0):
            errs.append(f"uart_prefix framing errors actual={ud['fe']} expected={up_.get('fe',0)}")

    # UART capture
    uart = exp.get("uart")
    if uart:
        lab = "cap"
        caps = p["caps"].get(lab, [])
        want = uart["bytes"]
        if len(caps) != len(want):
            errs.append(f"uart capture count actual={len(caps)} expected={len(want)}")
        else:
            for i, (c, w) in enumerate(zip(caps, want)):
                if c["sr"] != w:
                    errs.append(f"uart byte {i}: actual={c['sr']:02x} expected={w:02x}")
                if c["stop"] != 1:
                    errs.append(f"uart byte {i}: stop bit {c['stop']}")
        ud = p["uartdones"].get(lab)
        if not ud:
            errs.append("no UARTDONE")
        elif ud["fe"] != uart.get("fe", 0):
            errs.append(f"uart framing errors actual={ud['fe']} expected={uart.get('fe', 0)}")
        if lab not in p["peerdones"]:
            errs.append("peer did not finish (PEERDONE missing)")

    # RX readback: READRX response data bytes sit in resb[i] = result[2i:2i+2].
    # Match the i-th READRX (op 0x22) request to the i-th 0x22 response, in order.
    rx_list = exp.get("rx_reads") or ([exp["rx_read"]] if exp.get("rx_read") else [])
    if rx_list:
        req_idx = [k for k, it in enumerate(spec["items"])
                   if it["type"] == "frame" and (it["op"] if isinstance(it["op"], int) else int(it["op"], 16)) == 0x22]
        resp_idx = [k for k, fr in enumerate(p["frames"]) if fr["status"] == 0 and fr["len"] == 16 and
                    k in {fr2["i"] for fr2 in p["frames"]}]
        # simpler: walk frame responses in order, keep those whose request was a READRX
        fr_iter = iter(enumerate(p["frames"]))
        matched = []
        ri = 0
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
        if len(matched) != len(rx_list):
            errs.append(f"READRX responses actual={len(matched)} expected={len(rx_list)}")
        for want, fr in zip(rx_list, matched):
            got = [int(fr["result"][2 * i:2 * i + 2], 16) for i in range(want["n"])]
            if got != want["bytes"]:
                errs.append(f"rx readback run: got={[hex(x) for x in got]} want={[hex(x) for x in want['bytes']]}")

    # pins
    for label, want in (exp.get("pins") or {}).items():
        got = p["pins"].get(label)
        if got is None:
            errs.append(f"pin probe {label} missing")
            continue
        for k, v in want.items():
            if got.get(k) != v:
                errs.append(f"pin {label} {k}: actual={got.get(k)} expected={v}")

    # runstarts
    rs = exp.get("runstarts")
    if rs is not None and p["runstarts"] != rs:
        errs.append(f"runstarts actual={p['runstarts']} expected={rs}")

    return {"scenario": spec.get("name"), "pass": not errs, "errors": errs,
            "frames": len(p["frames"]), "budgets": len(p["budgets"]),
            "runstarts": p["runstarts"],
            "uart_bytes": [c["sr"] for c in p["caps"].get("cap", [])]}
