#!/usr/bin/env python3
"""G3.05 end-to-end scenario runner (one scenario).

Usage: run_scenario.py <scenario.json> [OUTROOT]
  OUTROOT default: ../out  (i.e. evidence/G3/g305-end-to-end-2026-11-15/out)
Writes OUTROOT/<scenario>/{scenario.json,tb.sv,sim.vvp,native.log,trace.vcd,
verdict.json} and exits with the checker's code.
Compile: iverilog -g2012 (DUT + frozen C128 core + generated TB).
Sim time budget: 110 s wall (WP constraint: <2 min per sim).
"""
import json, subprocess, sys, time
from pathlib import Path

TB = Path(__file__).resolve().parent
EVID = TB.parent
DUT = EVID / "rtl" / "g303_nibble_host.sv"
CORE = sorted(str(p) for p in (EVID / "rtl" / "dut").glob("*.sv"))
SIM_TIMEOUT = 110


def fail(outdir, name, why, detail=""):
    (outdir / "verdict.json").write_text(json.dumps(
        {"scenario": name, "pass": False, "error": why, "detail": detail[:2000]},
        indent=1))
    print(f"FAIL {name}: {why} {detail[:400]}")
    sys.exit(1)


def main():
    spec = json.load(open(sys.argv[1]))
    name = spec["name"]
    outroot = (Path(sys.argv[2]) if len(sys.argv) > 2
               else EVID / "out").resolve()
    outdir = (outroot / name)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "scenario.json").write_text(json.dumps(spec, indent=1))

    r = subprocess.run([sys.executable, str(TB / "gen_tb_e2e.py"),
                        str(TB / ".." / "scenarios" / f"{name}.json"),
                        str(outdir / "tb.sv")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        fail(outdir, name, "gen_tb error", (r.stderr or r.stdout).strip()[-800:])

    r = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o",
                        str(outdir / "sim.vvp"), str(DUT), *CORE,
                        str(outdir / "tb.sv")],
                       capture_output=True, text=True, cwd=str(outdir))
    if r.returncode != 0:
        fail(outdir, name, "iverilog error",
             (r.stderr or r.stdout).strip()[-800:])

    t0 = time.time()
    try:
        r = subprocess.run(["vvp", "sim.vvp"], capture_output=True, text=True,
                           cwd=str(outdir), timeout=SIM_TIMEOUT)
    except subprocess.TimeoutExpired as e:
        fail(outdir, name, f"vvp timeout >{SIM_TIMEOUT}s",
             (e.stdout or b"").decode(errors="replace")[-400:] if e.stdout else "")
    wall = time.time() - t0
    (outdir / "native.log").write_text(
        r.stdout + (("\n[stderr]\n" + r.stderr) if r.stderr else ""))
    if r.returncode != 0:
        fail(outdir, name, f"vvp exit {r.exitcode}",
             r.stdout.strip()[-400:])
    print(f"sim {name}: {wall:.1f}s wall, "
          f"{len(r.stdout.splitlines())} log lines")

    r = subprocess.run([sys.executable, str(TB / "check_e2e.py"),
                        str(outdir), str(TB / ".." / "scenarios" / f"{name}.json")],
                       capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.stderr:
        sys.stderr.write(r.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
