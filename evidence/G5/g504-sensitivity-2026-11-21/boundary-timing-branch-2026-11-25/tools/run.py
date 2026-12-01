#!/usr/bin/env python3
"""G5.04 boundary-timing/branch runner (frozen B17).

Discipline (per owner authorization 2026-11-25 + G5.04 task):
  * every iverilog/vvp invocation: <=20 s wall, <=512 MiB (prlimit --as=536870912),
    no retries, first failure retained (per-case dirs are never overwritten);
  * all native invocations serialized on the shared non-blocking lock
    /home/dev/protocol-emulator-asic-qwen/evidence/G5/native.lock
    (LOCK_EX|LOCK_NB; on contention sleep 5 s and retry; waits are recorded);
  * the lock is held across a case's compile+run and released after;
  * the seven B17 sources are hash-verified before and after each case
    (clean-source identity); the BP mutant case substitutes only
    mutants/g2_c128_bp.sv for g2_c128.sv.

Usage: python3 -B run.py [case ...]   (default: all cases)
"""
import fcntl, hashlib, json, os, shlex, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCES = BASE / "sources"
MUTANTS = BASE / "mutants"
OUT = BASE / "out"
LOCK = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G5/native.lock")
IVERILOG = "/home/dev/.local/bin/iverilog"
VVP = "/home/dev/.local/bin/vvp"
SRC_ORDER = ["tt_um_g3_c128_256.v", "g303_nibble_host.sv", "g2_c128.sv",
             "g2_record_fetch.sv", "g2_ac_scalar_decode.sv",
             "g2_ac_serial_payload.sv", "g2_ac_pins.sv"]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

def verify_sources():
    man = {}
    for line in (SOURCES / "manifest.sha256").read_text().splitlines():
        if line.strip():
            h, n = line.split()
            man[n] = h
    for n in SRC_ORDER:
        assert sha(SOURCES / n) == man[n], f"source hash mismatch: {n}"

def acquire_lock():
    fd = os.open(str(LOCK), os.O_APPEND | os.O_CREAT)
    waits = 0
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd, waits
        except OSError:
            waits += 1
            time.sleep(5)

def native(outdir, name, cmd):
    """One native invocation under the 20 s / 512 MiB discipline."""
    full = ["/usr/bin/time", "-f", "exit=%x wall_s=%e peak_rss_KiB=%M",
            "-o", str(outdir / (name + ".time")),
            "timeout", "--kill-after=1s", "20s", "prlimit", "--as=536870912", "--"]
    full += [str(c) for c in cmd]
    logname = "native.log" if name == "run" else name + ".log"
    (outdir / (name + ".cmd")).write_text("cd " + shlex.quote(str(outdir)) + " && " + shlex.join(full) + "\n")
    with (outdir / logname).open("w") as f:
        rc = subprocess.run(full, cwd=outdir, stdout=f, stderr=subprocess.STDOUT).returncode
    (outdir / (name + ".exit")).write_text(f"{rc}\n")
    return rc

CASES = [
    ("bt-clean", "bt-clean", False),
    ("bt-at-sample", "bt-at-sample", False),
    ("bt-one-off", "bt-one-off", False),
    ("bp-clean", "bp-clean", False),
    ("bp-mut", "bp-clean", True),
]

def run_case(name, scenario, use_mutant):
    outdir = OUT / name
    if outdir.exists():
        print(f"skip {name}: dir exists (first-failure discipline; not overwriting)")
        return
    outdir.mkdir(parents=True)
    spec = json.loads((BASE / "scenarios" / f"{scenario}.json").read_text())
    spec["vcd"] = str(outdir / "trace.vcd")
    (outdir / "scenario.json").write_text(json.dumps(spec, indent=1) + "\n")
    sys.path.insert(0, str(HERE))
    import gen_tb
    tb = gen_tb.build(spec, outdir / "tb.sv")
    srcs = [SOURCES / n for n in SRC_ORDER]
    if use_mutant:
        srcs = [MUTANTS / "g2_c128_bp.sv" if n == "g2_c128.sv" else s
                for n, s in zip(SRC_ORDER, srcs)]
    before = {p.name: sha(p) for p in srcs}
    fd, waits = acquire_lock()
    try:
        rc_c = native(outdir, "compile", [IVERILOG, "-g2012", "-s", "tb", "-o", "sim.vvp",
                                          str(tb), *[str(s) for s in srcs]])
        rc_r = None
        if rc_c == 0:
            rc_r = native(outdir, "run", [VVP, "sim.vvp"])
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    after = {p.name: sha(p) for p in srcs}
    receipt = {
        "case": name, "scenario": scenario, "dut_mutant": use_mutant,
        "lock": {"path": str(LOCK), "waits_5s": waits},
        "compile": {"argv": [IVERILOG, "-g2012", "-s", "tb", "-o", "sim.vvp", str(tb)]
                    + [str(s) for s in srcs], "exit": rc_c},
        "run": {"argv": [VVP, "sim.vvp"], "exit": rc_r},
        "source_sha256_before": before, "source_sha256_after": after,
        "sources_unchanged": before == after,
        "artifact_sha256": {p.name: sha(outdir / p.name) for p in sorted(outdir.iterdir()) if p.is_file()},
    }
    (outdir / "run-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{name}: compile={rc_c} run={rc_r} lock_waits={waits}")

def main():
    verify_sources()
    only = set(sys.argv[1:])
    for name, scenario, use_mutant in CASES:
        if only and name not in only:
            continue
        run_case(name, scenario, use_mutant)

if __name__ == "__main__":
    main()
