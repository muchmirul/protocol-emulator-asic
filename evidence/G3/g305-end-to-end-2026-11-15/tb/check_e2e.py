#!/usr/bin/env python3
"""Independent G3.05 end-to-end checker.

Usage: check_e2e.py <outdir> <scenario.json>
  outdir holds: native.log, trace.vcd, tb.sv (generated)
Reads the TB log lines (FRAME/BUDGET/WAITEND/PIN/RUNSTART/LINKBLOCK) and,
when expect.uart is present, decodes pin0 of the VCD as an independent UART
receiver (8N1 MSB-first, 174-tick bit cell; byte0 start bit 212, bytes1-15
155; period 1816 — the G2.04-verified C128 grid).
Writes <outdir>/verdict.json; exit 0 PASS / 1 FAIL.
No DUT internals are read: only pin-level VCD + TB-observed log lines.
"""
import json, re, sys, bisect
from pathlib import Path

TICK_PS = 50000          # 50 ns clock period in ps (VCD timescale 1ps)
BIT = 174                # ticks per UART bit cell
PERIOD = 1816            # start-to-start for bytes 1..15
SOFF = 155               # first data drive (b7) rel. to start edge, bytes 1..15
TOFF = 1585              # stop drive rel. to start edge, bytes 1..15
SOFF0 = 212              # byte0 (route-on start) data offset
TOFF0 = 1642             # byte0 stop offset


def decode_stat(hexstr):
    v = int.from_bytes(bytes.fromhex(hexstr[:32]), "little")
    return {
      "state": v & 0xF, "iv": (v >> 4) & 1, "armed": (v >> 5) & 1,
      "sticky": (v >> 6) & 1, "partial": (v >> 7) & 1,
      "reason": (v >> 12) & 0xFF, "sticky_reason": (v >> 20) & 0xFF,
      "dlen": (v >> 28) & 0xFFFF, "acc": (v >> 44) & 0xFFFF,
      "atx": (v >> 60) & 0x1F, "ctx": (v >> 65) & 0x1F,
      "arx": (v >> 70) & 0x1F, "rx": (v >> 75) & 0x1F,
    }


def parse_log(text):
    frames, budgets, pins = {}, [], {}
    waitends, runstarts, linkblocks = {}, [], []
    for line in text.splitlines():
        m = re.match(r"FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) "
                     r"result=([0-9a-f]{46}) crcok=([01])", line)
        if m:
            frames[int(m.group(1))] = {
                "status": int(m.group(2), 16), "len": int(m.group(3), 16),
                "result": m.group(4), "crcok": m.group(5)}
            continue
        m = re.match(r"BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=([01])", line)
        if m:
            budgets.append({"i": int(m.group(1)), "cyc": int(m.group(2)),
                            "lim": int(m.group(3)), "ok": m.group(4)})
            continue
        m = re.match(r"WAITEND (\S+) wt=(\d+) running=([01]) done=([01]) "
                     r"fault=([01]) ticks=(\d+) tx=(\d+) rx=(\d+) "
                     r"reason=([0-9a-f]{2})", line)
        if m:
            waitends[m.group(1)] = {"wt": int(m.group(2)),
                "running": int(m.group(3)), "done": int(m.group(4)),
                "fault": int(m.group(5)), "ticks": int(m.group(6)),
                "tx": int(m.group(7)), "rx": int(m.group(8)),
                "reason": int(m.group(9), 16)}
            continue
        m = re.match(r"PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) "
                     r"raw=([01xz]{8}) run=([01]) alert=([01]) hrdy=([01]) "
                     r"rval=([01])", line)
        if m:
            pins[m.group(1)] = {
                "oe": int(m.group(2), 16), "val": int(m.group(3), 16),
                "raw": m.group(4), "run": int(m.group(5)),
                "alert": int(m.group(6)), "hrdy": int(m.group(7)),
                "rval": int(m.group(8))}
            continue
        m = re.match(r"RUNSTART tick=(\d+)", line)
        if m:
            runstarts.append(int(m.group(1)))
            continue
        m = re.match(r"LINKBLOCK wt=(\d+) hrdy=([01]) rval=([01]) "
                     r"alert=([01])", line)
        if m:
            linkblocks.append({"wt": int(m.group(1)), "hrdy": int(m.group(2)),
                "rval": int(m.group(3)), "alert": int(m.group(4))})
    return {"frames": frames, "budgets": budgets, "pins": pins,
            "waitends": waitends, "runstarts": runstarts,
            "linkblocks": linkblocks}


def field_errs(actual, expected):
    errs = []
    for k, ev in expected.items():
        av = actual.get(k)
        if isinstance(ev, list):
            if av is None or not (ev[0] <= av <= ev[1]):
                errs.append(f"{k}: actual={av} not in [{ev[0]},{ev[1]}]")
        elif av != ev:
            errs.append(f"{k}: actual={av} expected={ev}")
    return errs


def check_frames(actual, expected):
    errs = []
    if len(actual) != len(expected):
        errs.append(f"frame count: actual={len(actual)} expected={len(expected)}")
    for i, exp in enumerate(expected):
        act = actual.get(i)
        if act is None:
            errs.append(f"frame {i}: missing")
            continue
        if act["status"] != exp.get("status", 0):
            errs.append(f"frame {i}: status={act['status']:02x} "
                        f"expected={exp.get('status', 0):02x}")
        if act["len"] != exp.get("len", 0):
            errs.append(f"frame {i}: len={act['len']} expected={exp.get('len', 0)}")
        if act["crcok"] != "1":
            errs.append(f"frame {i}: response CRC failed (crcok=0)")
        if "result" in exp and act["result"] != exp["result"]:
            errs.append(f"frame {i}: result mismatch")
        if "result_fields" in exp:
            errs += [f"frame {i}: {e}"
                     for e in field_errs(decode_stat(act["result"]),
                                         exp["result_fields"])]
    return errs


def check_pins(actual, expected):
    errs = []
    for label, exp in expected.items():
        act = actual.get(label)
        if act is None:
            errs.append(f"pin probe {label}: missing")
            continue
        if "oe" in exp and act["oe"] != int(exp["oe"], 16):
            errs.append(f"pin {label}: oe={act['oe']:02x} expected={exp['oe']}")
        if "val" in exp and act["val"] != int(exp["val"], 16):
            errs.append(f"pin {label}: val={act['val']:02x} expected={exp['val']}")
        if "raw" in exp:
            raw = "".join("1" if c in "zZ" else c for c in act["raw"])
            if raw != exp["raw"]:
                errs.append(f"pin {label}: raw={act['raw']} (resolved {raw}) "
                            f"expected={exp['raw']}")
        for k in ("run", "alert", "hrdy", "rval"):
            if k in exp and act[k] != int(exp[k]):
                errs.append(f"pin {label}: {k}={act[k]} expected={exp[k]}")
    return errs


def parse_vcd_pin0(path, want="raw_pins"):
    """Return (times_ps, vals) for bit0 of the named 8-bit vector.
    vals are '0'/'1'/'z'/'x' (z = released, pullup resolves to 1).
    Note: iverilog emits a space before the symbol id on value lines."""
    sym = None
    times, vals = [], []
    t = 0
    with open(path) as f:
        for line in f:
            if line.startswith("#"):
                t = int(line[1:].strip())
            elif line.startswith("$var") and want in line:
                parts = line.split()
                # $var wire 8 <sym> raw_pins [7:0] $end
                if len(parts) >= 5 and parts[4] == want:
                    sym = parts[3]
            elif sym is not None and not line.startswith("$"):
                ls = line.strip()
                if ls.endswith(sym):
                    v = ls[:-len(sym)].strip()
                    if v and (v[0] in "bB" or v[0] in "01xz"):
                        times.append(t)
                        vals.append(v[-1].lower())  # bit0 = LSB
    return times, vals


def vcd_sample(times, vals, t):
    i = bisect.bisect_right(times, t) - 1
    if i < 0:
        return None
    return vals[i]


def decode_uart(vcd_path, exp, runstarts):
    """Independent UART receiver on pin0. exp: {n,bytes,anchor,bit,period,tol}."""
    errs = []
    n = exp["n"]
    want = exp["bytes"]
    tol = exp["tol"]
    bit = exp.get("bit", BIT)
    period = exp.get("period", PERIOD)
    times, vals = parse_vcd_pin0(vcd_path)
    if not times:
        return ["no raw_pins samples in VCD"]
    # resolve z -> 1 (pullup), x is an error
    resolved = []
    for t, v in zip(times, vals):
        if v in "zZ":
            resolved.append((t, "1"))
        elif v in "xX":
            resolved.append((t, "x"))
        else:
            resolved.append((t, v.lower()))
    times = [t for t, _ in resolved]
    vals = [v for _, v in resolved]
    # falling edges (1 -> 0). The pin transitions on EVERY data bit, so the
    # start edges are found as the longest run of falls spaced `period` apart
    # (G2.04-verified method); byte0's start (route-on) precedes the run.
    falls, prev = [], None
    for t, v in zip(times, vals):
        if prev == "1" and v == "0":
            falls.append(t)
        prev = v
    if not runstarts:
        return ["no RUNSTART tick in log for UART anchor"]
    anchor_tick = runstarts[-1] if exp.get("anchor") == "last" else runstarts[0]
    anchor_ps = anchor_tick * TICK_PS
    falls_after = [t for t in falls if t > anchor_ps]
    if not falls_after:
        return ["no falling edges after RUNSTART anchor"]
    # longest period-spaced run among the falls (falls land on exact ticks)
    fset = set(falls_after)
    best, bestlen = None, 0
    PP = period * TICK_PS  # period in ps
    for f in falls_after:
        k = 0
        while (f + PP * k) in fset:
            k += 1
        if k > bestlen:
            best, bestlen = f, k
    runlen = bestlen
    if runlen >= n:
        starts = [best + PP * k for k in range(n)]
        soffs = [SOFF0] + [SOFF] * (n - 1)
        toffs = [TOFF0] + [TOFF] * (n - 1)
    else:
        if runlen < n - 1:
            return [f"expected a {n-1}-long {period}-spaced start-edge run, "
                    f"got {runlen}"]
        byte0 = falls_after[0]
        if not (byte0 < best and PP <= best - byte0 <= PP + 77 * TICK_PS):
            errs.append(f"byte0 route-on {byte0} not before periodic anchor "
                        f"{best} (gap {(best-byte0)/TICK_PS:.0f} ticks)")
        starts = [byte0] + [best + PP * k for k in range(runlen)]
        soffs = [SOFF0] + [SOFF] * runlen
        toffs = [TOFF0] + [TOFF] * runlen
    if len(starts) != n:
        errs.append(f"start edges: {len(starts)} != {n}")
        return errs
    for j in range(n):
        soff = soffs[j]
        toff = toffs[j]
        s = starts[j]
        # sample: b0=start (center of start window), b1..b8=data (b1=MSB) on
        # the 174 grid from the data origin, b9=stop center (all in ticks)
        samples = []
        for b in range(10):
            if b == 0:
                tk = bit // 2
            elif b <= 8:
                tk = soff + bit * (b - 1) + bit // 2
            else:
                tk = toff + bit // 2
            samples.append(vcd_sample(times, vals, s + tk * TICK_PS))
        if samples[0] != "0":
            errs.append(f"byte {j}: start bit={samples[0]}")
        if samples[9] != "1":
            errs.append(f"byte {j}: stop bit={samples[9]}")
        byte = 0
        for b in range(1, 9):
            if samples[b] not in "01":
                errs.append(f"byte {j} bit b{8-b}: sample={samples[b]}")
                continue
            byte |= int(samples[b]) << (8 - b)
        if byte != want[j]:
            errs.append(f"byte {j}: got {byte:02x} expected {want[j]:02x}")
        if j > 0:
            gap = (starts[j] - starts[j - 1]) / TICK_PS
            lo = hi = period  # by construction (best + period*k)
            if j == 1:
                lo, hi = period, period + 77  # byte0 route-on gap
            if not (lo <= gap <= hi):
                errs.append(f"byte {j}: start-to-start={gap:.1f} "
                            f"not in [{lo},{hi}]")
    return errs


def check_uart_none(vcd_path, runstarts):
    """S8: aborted stream must present no partial/complete byte on the peer:
    pin0 never transitions Low after the run anchor (no start edge at all)."""
    times, vals = parse_vcd_pin0(vcd_path)
    if not times:
        return ["no raw_pins samples in VCD"]
    resolved = [(t, "1" if v in "zZ" else v.lower()) for t, v in zip(times, vals)]
    if not runstarts:
        return ["no RUNSTART tick in log for uart_none anchor"]
    anchor_ps = runstarts[0] * TICK_PS
    prev = None
    for t, v in resolved:
        if t <= anchor_ps:
            prev = v
            continue
        if prev == "1" and v == "0":
            return [f"pin0 went Low at tick {t/TICK_PS:.1f} after run start "
                    f"(partial byte on the wire)"]
        if v == "x":
            return [f"pin0 X at tick {t/TICK_PS:.1f}"]
        prev = v
    return []


def check_terminal(parsed, expect, spec):
    if "terminal" not in expect:
        return []
    wt = None
    for it in spec["items"]:
        if it["type"] == "wait_terminal":
            wt = parsed["waitends"].get(it.get("label", "terminal"))
            break
    if wt is None:
        return ["terminal wait line missing in log"]
    errs = []
    for k in ("done", "fault", "ticks", "tx", "rx"):
        if k in expect["terminal"] and expect["terminal"][k] is not None:
            if wt[k] != expect["terminal"][k]:
                errs.append(f"terminal {k}: actual={wt[k]} "
                            f"expected={expect['terminal'][k]}")
    if "reason" in expect["terminal"] and expect["terminal"]["reason"] is not None:
        if wt["reason"] != expect["terminal"]["reason"]:
            errs.append(f"terminal reason: actual={wt['reason']:02x} "
                        f"expected={expect['terminal']['reason']:02x}")
    return errs


def main():
    outdir = Path(sys.argv[1]).resolve()
    spec = json.load(open(sys.argv[2]))
    exp = spec["expect"]
    parsed = parse_log((outdir / "native.log").read_text())
    errs = []
    # frames
    errs += check_frames(parsed["frames"], exp.get("frames", []))
    # budgets: every measured frame response must meet its cycle budget
    for b in parsed["budgets"]:
        if b["ok"] != "1" or b["cyc"] > b["lim"]:
            errs.append(f"budget frame {b['i']}: {b['cyc']} > limit {b['lim']}")
    # pins
    errs += check_pins(parsed["pins"], exp.get("pins", {}))
    # terminal
    errs += check_terminal(parsed, exp, spec)
    # runstarts
    if "runstarts" in exp and len(parsed["runstarts"]) != exp["runstarts"]:
        errs.append(f"runstarts: actual={len(parsed['runstarts'])} "
                    f"expected={exp['runstarts']}")
    # link block
    if "link_blocked" in exp:
        if not parsed["linkblocks"]:
            errs.append("link_blocked: no LINKBLOCK line in log")
        else:
            lb = parsed["linkblocks"][0]
            e = exp["link_blocked"]
            for k in ("hrdy", "rval", "alert"):
                if lb[k] != e[k]:
                    errs.append(f"link_blocked {k}: actual={lb[k]} expected={e[k]}")
            if isinstance(e.get("wt"), list) and e["wt"][0] is not None:
                if not (e["wt"][0] <= lb["wt"] <= e["wt"][1]):
                    errs.append(f"link_blocked wt: actual={lb['wt']} "
                                f"not in {e['wt']}")
    # uart (VCD)
    if "uart" in exp:
        errs += decode_uart(outdir / "trace.vcd", exp["uart"],
                            parsed["runstarts"])
    if exp.get("uart_none"):
        errs += check_uart_none(outdir / "trace.vcd", parsed["runstarts"])
    # terminal fault reason (S8): read from the WAITEND line of the fault wait
    verdict = {
        "scenario": spec["name"],
        "pass": not errs,
        "errors": errs,
        "frames": len(parsed["frames"]),
        "budgets": len(parsed["budgets"]),
        "runstarts": parsed["runstarts"],
        "linkblocks": parsed["linkblocks"],
        "waitends": parsed["waitends"],
        "pins": {k: v for k, v in parsed["pins"].items()},
    }
    (outdir / "verdict.json").write_text(json.dumps(verdict, indent=1) + "\n")
    if errs:
        print(f"FAIL {spec['name']}: {len(errs)} error(s)")
        for e in errs[:40]:
            print("  -", e)
        sys.exit(1)
    print(f"PASS {spec['name']}: frames={len(parsed['frames'])} "
          f"budgets={len(parsed['budgets'])} runstarts={len(parsed['runstarts'])}")
    sys.exit(0)


if __name__ == "__main__":
    main()
