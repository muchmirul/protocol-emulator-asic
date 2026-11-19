#!/usr/bin/env python3
"""G5.01 scenario runner: spec -> generated TB -> iverilog -> vvp -> checker.
Usage: run_g501.py SCENARIO.json [OUTDIR]
Writes outdir/{tb.sv, sim.vvp, native.log, verdict.json}; exit 0 = PASS."""
import json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gen_tb_g501 as gen
import check_g501 as chk


def run(spec_path, outdir):
    spec = json.loads(Path(spec_path).read_text())
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    spec = dict(spec)
    spec["vcd"] = str(outdir / "trace.vcd")
    (outdir / "scenario.json").write_text(json.dumps(spec, indent=1))
    tb_path = outdir / "tb.sv"
    gen.build(spec, tb_path)
    vvp = outdir / "sim.vvp"
    host_src = f"rtl_mut/{spec['dut_mod']}.sv" if spec.get("dut_mod") else "rtl/g303_nibble_host.sv"
    srcs = [host_src] + [f"rtl/dut/{f}" for f in
            ["g2_c128.sv", "g2_record_fetch.sv", "g2_ac_serial_payload.sv",
             "g2_ac_pins.sv", "g2_ac_scalar_decode.sv"]] + [str(tb_path)]
    c = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", str(vvp)] + srcs,
                       cwd=ROOT, capture_output=True, text=True, timeout=600)
    if c.returncode != 0:
        raise SystemExit(f"compile failed:\n{c.stderr}")
    log = outdir / "native.log"
    tmo = int(spec.get("timeout_s", 1200))
    s = subprocess.run(["vvp", str(vvp)], cwd=ROOT, capture_output=True,
                       text=True, timeout=tmo)
    log.write_text(s.stdout)
    if s.returncode != 0:
        log.write_text(log.read_text() + "\n[vvp stderr]\n" + s.stderr)
    verdict = chk.check(spec, outdir)
    if s.returncode != 0:
        verdict["errors"].append(f"simulator exited {s.returncode}")
        verdict["pass"] = False
    (outdir / "verdict.json").write_text(json.dumps(verdict, indent=1))
    return verdict


if __name__ == "__main__":
    spec_path = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "out" / Path(spec_path).stem)
    v = run(spec_path, outdir)
    print("PASS" if v["pass"] else f"FAIL: {v['errors'][:6]}")
    sys.exit(0 if v["pass"] else 1)
