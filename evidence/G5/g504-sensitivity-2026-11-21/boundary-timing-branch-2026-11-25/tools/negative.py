#!/usr/bin/env python3
"""G5.04 negative controls (fresh per-control dirs under out/negative/).

Each control copies one run's artifacts into a NEW directory, applies exactly one
tamper, and re-runs tools/check.py on the copy. The independent checker MUST
detect the tamper (verdict FAIL, specifically V3b-rows for the row-oracle
controls). Original run dirs are never modified.

Controls (checker REV 2; detection = checker exit != 0 AND expected failing
checks present in verdict.json):
  nc-bt-vcd    bt-at-sample  : flip raw pin-0 at byte-15 bit edge k=2 (= the
                               DUT shift edge, PSH=88); expect V4-boundary,
                               V3b-rows, V6-calibration to FAIL
  nc-bt-log    bt-one-off    : flip READRX result byte 15 in native.log;
                               expect V3b-rows FAIL
  nc-bp-vcd    bp-mut        : flip raw pin-0 at byte-8 bit edge k=2; expect
                               V3b2-bitrev-diagnostic and V6-calibration FAIL
  nc-bp-log    bp-mut        : flip READRX result byte 15 in native.log;
                               expect V3b2-bitrev-diagnostic FAIL
  nc-bp-cross  bp-mut        : no tamper; check with clean identity
                               expectations (--as-case bt-clean); expect
                               V3b-rows FAIL
Original run dirs are never modified.
Usage: python3 -B negative.py [control ...]
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OUT = BASE / "out"
NEG = OUT / "negative"
sys.path.insert(0, str(HERE))
import check  # noqa: E402  (module-level CASES; main() is guarded)"
FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
RS = re.compile(r"^RUNSTART tick=(\d+)$")

def runstart(d):
    for line in (d / "native.log").read_text().splitlines():
        m = RS.match(line)
        if m:
            return int(m.group(1))
    raise AssertionError("no RUNSTART")

def flip_vcd_pin0(vcd_path, tick):
    text = vcd_path.read_text()
    m = re.search(r"\$var\s+\w+\s+\d+\s+(\S+)\s+raw_pins \[7:0\]\s+\$end", text)
    sym = m.group(1)
    lines = text.splitlines()
    ts = 50000 * tick   # VCD timestamps are ps; tick m <-> 50000*m ps
    edited = False
    for i, ln in enumerate(lines):
        if ln.strip() != f"#{ts}":
            continue
        for j in range(i + 1, len(lines)):
            l2 = lines[j].strip()
            if l2.startswith("#"):
                break
            mm = re.match(r"^(b?)([01xXzZ]+)\s+(" + re.escape(sym) + r")$", l2)
            if mm:
                pref, val = mm.group(1), mm.group(2)
                new = val[:-1] + ("1" if val[-1] == "0" else "0")
                lines[j] = f"{pref}{new} {sym}"
                edited = True
                break
        break
    assert edited, f"no raw_pins event at tick {tick}"
    vcd_path.write_text("\n".join(lines) + "\n")
    return val, new

def flip_log_byte(log_path, frame_idx, byte_pos):
    lines = log_path.read_text().splitlines()
    for i, ln in enumerate(lines):
        m = FR.match(ln)
        if m and int(m.group(1)) == frame_idx:
            res = m.group(4)
            b = int(res[2*byte_pos:2*byte_pos+2], 16) ^ 1
            lines[i] = ln.replace(res, res[:2*byte_pos] + f"{b:02x}" + res[2*byte_pos+2:], 1)
            log_path.write_text("\n".join(lines) + "\n")
            return b
    raise AssertionError("frame not found")

def readrx_frame_idx(spec):
    fi = 0
    for it in spec["items"]:
        if it["type"] == "frame":
            if it["op"] == 0x22:
                return fi
            fi += 1
    raise AssertionError("no READRX frame")

def stage_reference(pin_ref_case):
    """copy the pin_ref case's artifacts into out/negative/ so the checker's
    d.parent/pin_ref lookup resolves (V5a/V5b need trace.vcd + native.log)."""
    src = OUT / pin_ref_case
    dst = NEG / pin_ref_case
    dst.mkdir(parents=True, exist_ok=True)
    staged = []
    for f in ["trace.vcd", "native.log", "scenario.json"]:
        if not (dst / f).exists():
            shutil.copyfile(src / f, dst / f)
            staged.append(f)
    return staged


def make_control(name, src_case, tamper, tick=None, byte_pos=None, as_case=None, expect_fail=()):
    src = OUT / src_case
    dst = NEG / name
    if dst.exists():
        raise SystemExit(f"{dst} already exists; not overwriting")
    dst.mkdir(parents=True)
    for f in ["trace.vcd", "native.log", "scenario.json", "run-receipt.json", "run.exit"]:
        shutil.copyfile(src / f, dst / f)
    cfg = check.CASES[src_case]
    staged = stage_reference(cfg["pin_ref"]) if cfg.get("pin_ref") else []
    meta = {"control": name, "source_case": src_case, "tamper": tamper}
    if staged:
        meta["staged_reference"] = staged
    if tick is not None:
        old, new = flip_vcd_pin0(dst / "trace.vcd", tick)
        meta["vcd_pin0_flip"] = {"tick": tick, "old": old, "new": new}
    if byte_pos is not None:
        spec = json.loads((dst / "scenario.json").read_text())
        fi = readrx_frame_idx(spec)
        b = flip_log_byte(dst / "native.log", fi, byte_pos)
        meta["log_byte_flip"] = {"frame": fi, "byte_pos": byte_pos, "new_byte": f"0x{b:02x}"}
    if as_case:
        meta["checker_override"] = {"as_case": as_case}
    meta["expect_fail"] = list(expect_fail)
    (dst / "negative-control.json").write_text(json.dumps(meta, indent=1) + "\n")
    cmd = [sys.executable, "-B", str(HERE / "check.py"), str(dst), src_case]
    if as_case:
        cmd += ["--as-case", as_case]
    r = subprocess.run(cmd, capture_output=True, text=True)
    v = json.loads((dst / "verdict.json").read_text())
    failed = [k for k, c in v["checks"].items() if c["status"] == "FAIL"]
    det = {"argv": cmd, "exit": r.returncode, "stdout": r.stdout.strip(),
           "stderr": r.stderr.strip()[-2000:],
           "failed_checks": failed,
           "expect_fail": list(expect_fail),
           "expect_present": all(k in failed for k in expect_fail),
           "detected": (r.returncode != 0) and all(k in failed for k in expect_fail)}
    (dst / "detection.json").write_text(json.dumps(det, indent=1) + "\n")
    print(f"{name}: checker exit={r.returncode} detected={det['detected']} "
          f"failed={failed} expected={list(expect_fail)}")
    return det

def main():
    rs = {}
    only = set(sys.argv[1:])
    def rs_of(case):
        if case not in rs:
            rs[case] = runstart(OUT / case)
        return rs[case]
    S0 = rs_of("bt-at-sample") + 300          # bt cases: sdel=300
    S15 = S0 + 15 * 1740
    S8 = S0 + 8 * 1740
    controls = [
        ("nc-bt-vcd", "bt-at-sample", "vcd-pin0", S15 + 262 + 348, None, None,
         ("V4-boundary", "V3b-rows", "V6-calibration")),
        ("nc-bt-log", "bt-one-off", "log-row", None, 15, None,
         ("V3b-rows",)),
        # byte 8 (0x3C) bit edge k=2 (b6->b5: 0->1, a real transition): S8+174+348
        ("nc-bp-vcd", "bp-mut", "vcd-pin0", S8 + 174 + 348, None, None,
         ("V3b2-bitrev-diagnostic", "V6-calibration", "V5a-stimulus-identity")),
        ("nc-bp-log", "bp-mut", "log-row", None, 15, None,
         ("V3b2-bitrev-diagnostic",)),
        ("nc-bp-cross", "bp-mut", "none", None, None, "bt-clean",
         ("V3b-rows",)),
    ]
    all_detected = True
    for name, case, tamper, tick, bp, ac, ef in controls:
        if only and name not in only:
            continue
        det = make_control(name, case, tamper, tick=tick, byte_pos=bp,
                           as_case=ac, expect_fail=ef)
        all_detected = all_detected and det["detected"]
    if not only:
        print(f"ALL CONTROLS DETECTED: {all_detected}")

if __name__ == "__main__":
    main()
