#!/usr/bin/env python3
"""G3.03 nibble-host case runner (clean generator).

Usage: run_case_nibble.py CASE.json [OUTDIR]
Case JSON:
  name,
  frames: [{op: "0xNN", payload: [ints]}],
  wait_terminal (bool, default true), ticks_bound (default 20000),
  expect: {
    frames: [{status: int, len: int, result: "hex" (optional)}],
    terminal: {done, fault, reason (int or [ints]), ticks, tx, rx} (any subset)
  }
Writes OUTDIR/{case.json,tb.sv,sim.vvp,native.log,trace.vcd,verdict.json}.
Exit 0=pass, 1=fail.
"""
import json, re, subprocess, sys, hashlib
from pathlib import Path

COMMON = Path(__file__).resolve().parent
EVID = COMMON.parent
DUT = EVID / "rtl" / "g303_nibble_host.sv"
CORE = sorted(str(p) for p in (COMMON / "dut").glob("*.sv"))
GEN = COMMON / "gen_tb_nibble_clean.py"


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fail(outdir, name, why, detail=""):
    (outdir / "verdict.json").write_text(
        json.dumps({"case": name, "pass": False, "error": why, "detail": detail}, indent=1))
    print(f"FAIL {name}: {why} {detail[:300]}")
    sys.exit(1)


def main():
    spec = json.load(open(sys.argv[1]))
    name = spec.get("name", Path(sys.argv[1]).stem)
    outdir = (Path(sys.argv[2]) if len(sys.argv) > 2 else Path(sys.argv[1]).parent / name).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "case.json").write_text(json.dumps(spec, indent=1))

    r = subprocess.run([sys.executable, str(GEN), str(outdir / "case.json"), str(outdir / "tb.sv")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        fail(outdir, name, "gen_tb error", (r.stderr or r.stdout).strip()[-500:])

    r = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", str(outdir / "sim.vvp"),
                        str(DUT), *CORE, str(outdir / "tb.sv")],
                       capture_output=True, text=True, cwd=str(outdir))
    if r.returncode != 0:
        fail(outdir, name, "iverilog error", (r.stderr or r.stdout).strip()[-500:])

    r = subprocess.run(["vvp", "sim.vvp"], capture_output=True, text=True, cwd=str(outdir), timeout=1800)
    (outdir / "native.log").write_text(r.stdout + (("\n[stderr]\n" + r.stderr) if r.stderr else ""))
    if r.returncode != 0:
        fail(outdir, name, f"vvp exit {r.returncode}", r.stdout.strip()[-400:])
    out = r.stdout

    problems = []
    frame_entries = [f for f in spec["frames"] if "wait" not in f]
    frames = re.findall(r"FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]*) crcok=(\d)", out)
    got = [{"f": int(m[0]), "status": int(m[1], 16), "len": int(m[2], 16),
            "result": m[3], "crcok": int(m[4])} for m in frames]
    if len(got) != len(frame_entries):
        problems.append(f"frame count: want {len(frame_entries)} got {len(got)}")
    expf = spec.get("expect", {}).get("frames", [])
    for i, g in enumerate(got):
        if g["crcok"] != 1:
            problems.append(f"FRAME[{i}] crcok=0")
        if i < len(expf):
            e = expf[i]
            if int(e.get("status", g["status"])) != g["status"]:
                problems.append(f"FRAME[{i}].status: want {e['status']:02x} got {g['status']:02x}")
            if int(e.get("len", g["len"])) != g["len"]:
                problems.append(f"FRAME[{i}].len: want {e['len']} got {g['len']}")
            if "result" in e and e["result"].lower() != g["result"].lower():
                problems.append(f"FRAME[{i}].result: want {e['result']} got {g['result']}")

    tm = re.search(r"TERMINAL done=(\d) fault=(\d) reason=([0-9a-f]{2}) ticks=(\d+) tx=(\d+) rx=(\d+)", out)
    if not tm:
        fail(outdir, name, "no TERMINAL line")
    act = {"done": int(tm.group(1)), "fault": int(tm.group(2)), "reason": int(tm.group(3), 16),
           "ticks": int(tm.group(4)), "tx": int(tm.group(5)), "rx": int(tm.group(6))}
    et = spec.get("expect", {}).get("terminal", {})
    for k in ("done", "fault", "tx", "rx", "ticks"):
        if k in et and et[k] != act[k]:
            problems.append(f"terminal.{k}: want {et[k]} got {act[k]}")
    if "reason" in et:
        wants = et["reason"] if isinstance(et["reason"], list) else [et["reason"]]
        if act["reason"] not in [int(w) for w in wants]:
            problems.append(f"terminal.reason: want {[hex(w) for w in wants]} got {act['reason']:02x}")

    verdict = {"case": name, "pass": not problems, "actual": act, "frames": got,
               "problems": problems,
               "evidence": {"native.log": sha256(outdir / "native.log"),
                            "trace.vcd": sha256(outdir / "trace.vcd") if (outdir / "trace.vcd").exists() else None}}
    (outdir / "verdict.json").write_text(json.dumps(verdict, indent=1))
    if problems:
        print(f"FAIL {name}: " + "; ".join(problems))
        sys.exit(1)
    print(f"PASS {name}: {act} frames={len(got)}")


if __name__ == "__main__":
    main()
