#!/usr/bin/env python3
"""G5.04 Gap A clock-stretch driver.

Same two native command lines as canonical tb/run_g501.py (which does not enforce
project limits), driven externally under the recorded envelope per native
invocation: flock -n on the shared nonblocking lock + ulimit -v 524288 (512 MiB)
+ timeout -k 5 20. Phases:
  A (pure python): gen_tb_g501.build -> tb.sv; scenario.json (vcd path injected)
  B (native):      iverilog -g2012 -s tb -o sim.vvp <6 B17 sources> tb.sv
  C (native):      vvp sim.vvp
  D (pure python): check_g501.check -> verdict.json (canonical checker)
First attempt per scenario is the record; limit-exceeded seeds recorded, not rerun.
"""
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19")
EVD = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tb"))
import gen_tb_g501 as gen
import check_g501 as chk

LOCK = "/home/dev/protocol-emulator-asic-qwen/evidence/G5/native.lock"
SRCS = ["rtl/g303_nibble_host.sv", "rtl/dut/g2_c128.sv", "rtl/dut/g2_record_fetch.sv",
        "rtl/dut/g2_ac_serial_payload.sv", "rtl/dut/g2_ac_pins.sv", "rtl/dut/g2_ac_scalar_decode.sv"]

def native(cmd, outlog, errlog):
    line = (f"( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 "
            f"{ ' '.join(cmd) } ) 9>{LOCK} 1>{outlog} 2>{errlog}")
    t0 = time.monotonic()
    r = subprocess.run(line, shell=True, cwd=str(ROOT), capture_output=True, text=True)
    return r.returncode, round(time.monotonic() - t0, 3)

def one(spec_path, name):
    spec = json.loads(Path(spec_path).read_text())
    outdir = EVD / "attempt-1" / name
    outdir.mkdir(parents=True, exist_ok=True)
    spec = dict(spec)
    spec["vcd"] = str(outdir / "trace.vcd")
    (outdir / "scenario.json").write_text(json.dumps(spec, indent=1))
    rec = {"scenario": str(spec_path), "name": name, "phases": {}}
    # A: pure python gen
    t0 = time.monotonic()
    gen.build(spec, outdir / "tb.sv")
    rec["phases"]["A_gen"] = {"wall_s": round(time.monotonic() - t0, 3)}
    # B: compile
    rc, wall = native(["iverilog", "-g2012", "-s", "tb", "-o", str(outdir / "sim.vvp")] + SRCS + [str(outdir / "tb.sv")],
                      str(outdir / "compile.log"), str(outdir / "compile.stderr"))
    rec["phases"]["B_compile"] = {"rc": rc, "wall_s": wall}
    # C: sim
    rc, wall = native(["vvp", str(outdir / "sim.vvp")], str(outdir / "native.log"), str(outdir / "native.stderr"))
    rec["phases"]["C_sim"] = {"rc": rc, "wall_s": wall}
    # D: canonical checker (pure python)
    t0 = time.monotonic()
    verdict = chk.check(spec, outdir)
    if rc != 0:
        verdict["errors"].append(f"simulator exited {rc}")
        verdict["pass"] = False
    (outdir / "verdict.json").write_text(json.dumps(verdict, indent=1))
    rec["phases"]["D_check"] = {"wall_s": round(time.monotonic() - t0, 3)}
    rec["verdict"] = verdict
    (outdir / "run-record.txt").write_text(
        f"G5.04 Gap A clock-stretch — {name}\n"
        f"scenario: {spec_path}\n"
        f"envelope: flock -n {LOCK} + ulimit -v 524288 + timeout -k 5 20 per native invocation\n"
        f"phases: {json.dumps(rec['phases'])}\n"
        f"verdict: {json.dumps(verdict)}\n"
        f"first attempt is the record; no retries (envelope scope decision 2026-12-05)\n")
    return rec

def main():
    jobs = [
        (str(EVD / "scenarios/ga1-stretch-timeout-200000.json"), "ga1-stretch-timeout-200000"),
        (str(ROOT / "scenarios/h2-i2c-stretch-90000.json"), "ga2-control-h2-stretch-legal-90000"),
    ]
    results = [one(sp, nm) for sp, nm in jobs]
    (EVD / "batch-summary.json").write_text(json.dumps(results, indent=1))
    for r in results:
        v = r["verdict"]
        print(f"{r['name']}: {'PASS' if v['pass'] else 'FAIL'} {v['errors'][:4]} "
              f"compile={r['phases']['B_compile']['rc']} sim={r['phases']['C_sim']['rc']} ({r['phases']['C_sim']['wall_s']} s)")

if __name__ == "__main__":
    main()
