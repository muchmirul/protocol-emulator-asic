#!/usr/bin/env python3
"""G5.04 loader/stop-safety runner (advisor-revised), frozen B17, 12 directed cases.

Discipline (per forwarded review):
  * ONE owner of the run (recorded below; single worker, no other launcher).
  * A FRESH per-attempt directory is created for every launch; nothing is deleted
    or overwritten, and no shared path is touched before the lock is held.
  * evidence/G5/native.lock (LOCK_EX|LOCK_NB) is acquired BEFORE any staging or
    native (iverilog/vvp) work; lock waits are recorded.
  * Stop-at-first-failure: the moment a case exits nonzero the run stops and the
    first failure is retained (no full-matrix continue mode in this runner).
  * Every attempt keeps its own compile/run logs + .exit + .wall.

Usage: python3 -B run.py            (owner via env G504_OWNER, optional)
"""
import fcntl, hashlib, json, os, resource, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(os.getenv("B17_REPO", "/home/dev/protocol-emulator-asic-qwen"))
HERE = Path(__file__).resolve().parent
MAN = REPO / "evidence/G4/g407-freeze-20261118/freeze-manifest.json"
LOCK = REPO / "evidence/G5/native.lock"
IVERILOG = "/home/dev/.local/bin/iverilog"
VVP = "/home/dev/.local/bin/vvp"

B17 = {
    "g303_nibble_host.sv": REPO / "evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/g303_nibble_host.sv",
    "g2_c128.sv": REPO / "evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/g2_c128.sv",
    "g2_record_fetch.sv": REPO / "evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/g2_record_fetch.sv",
    "g2_ac_scalar_decode.sv": REPO / "evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/g2_ac_scalar_decode.sv",
    "g2_ac_serial_payload.sv": REPO / "evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/g2_ac_serial_payload.sv",
    "g2_ac_pins.sv": REPO / "evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/g2_ac_pins.sv",
    "tt_um_g3_c128_256.v": REPO / "candidates/d07-v1/src/tt_um_g3_c128_256.v",
}
CASENAMES = {0: "A-clean", 1: "B-incomplete", 2: "C-badcrc",
             3: "D1-reset-midrun", 4: "D2-deselect-midrun", 5: "D3-reset-after-done",
             6: "D4-deselect-after-done", 7: "D5-stop-midrun",
             8: "E1-start-empty", 9: "E2-arm-empty", 10: "E3-start-after-fault",
             11: "E4-start-after-recover"}
NCASES = len(CASENAMES)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def limit():
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 ** 2, 512 * 1024 ** 2))

def run_cmd(label, cmd, cwd):
    t0 = time.monotonic()
    with (cwd / (label + ".log")).open("wb") as f:
        try:
            rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT,
                                timeout=20, preexec_fn=limit).returncode
        except subprocess.TimeoutExpired:
            rc = 124
    dt = time.monotonic() - t0
    (cwd / (label + ".exit")).write_text(str(rc) + "\n")
    (cwd / (label + ".wall")).write_text(f"{dt:.3f}\n")
    print(f"{label}: exit={rc} wall={dt:.2f}s", flush=True)
    return rc

def main():
    assert __debug__, "assertions required"
    # --- verify freeze manifest + the seven B17 sources (read-only, pre-lock) ---
    man = json.loads(MAN.read_text())
    expected = {s["name"]: s["sha256"] for s in man["sets"]["rtl_and_reviewed_semantics"]["files"]}
    assert len(expected) == 7, expected
    for name, p in B17.items():
        assert sha(p) == expected[name], (name, sha(p), expected[name])
    print("B17 sources verified against freeze manifest", flush=True)
    bench = HERE / "tb_loader_stop.sv"

    # --- fresh per-attempt directory (never delete / overwrite) ---
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    attempt = HERE / f"attempt-{stamp}"
    n = 0
    while attempt.exists():
        n += 1
        attempt = HERE / f"attempt-{stamp}-{n}"
    (attempt / "sources").mkdir(parents=True)

    owner = os.getenv("G504_OWNER",
        "g504-loader-stop-safety worker (prime-agent sub-session depth 1; single owner of this run)")
    summary = {
        "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "attempt_dir": str(attempt.relative_to(HERE)),
        "owner": owner,
        "repo": str(REPO),
        "baseline_commit": "57c21a7cb1eef068f5973191520fc33b270c0293",
        "freeze_manifest_sha256": sha(MAN),
        "source_sha256": {k: sha(v) for k, v in sorted(B17.items())},
        "bench_sha256": sha(bench),
        "lock": str(LOCK),
        "mode": "stop-at-first-failure",
        "results": {},
        "cases_not_run": [],
        "first_failure": None,
    }

    # --- acquire the shared lock BEFORE any staging / native work ---
    lock_waits = 0
    with LOCK.open("a+") as lock:
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                lock_waits += 1
                print("lock busy, waiting 5s", flush=True)
                time.sleep(5)
        print(f"lock acquired after {lock_waits} waits", flush=True)
        summary["lock_waits"] = lock_waits

        # --- stage (under the lock): copy sources + bench into the attempt dir ---
        for name, p in B17.items():
            shutil.copyfile(p, attempt / "sources" / name)
            assert sha(attempt / "sources" / name) == expected[name]
        shutil.copyfile(bench, attempt / "tb_loader_stop.sv")
        assert sha(attempt / "tb_loader_stop.sv") == summary["bench_sha256"]

        # --- compile once (under the lock), per-attempt log ---
        exe = attempt / "sources" / "test.vvp"
        crc = run_cmd("compile",
                      [IVERILOG, "-g2012", "-s", "tb_loader_stop", "-o", str(exe),
                       str(attempt / "tb_loader_stop.sv"),
                       *[str(attempt / "sources" / nm) for nm in B17]],
                      attempt)
        summary["results"]["compile"] = {
            "argv": [IVERILOG, "-g2012", "-s", "tb_loader_stop", "-o", "sources/test.vvp",
                     "tb_loader_stop.sv"] + list(B17),
            "exit": crc,
            "log_sha256": sha(attempt / "compile.log"),
            "wall_s": float((attempt / "compile.wall").read_text()),
        }

        # --- run cases 0..N, STOP AT FIRST FAILURE ---
        if crc == 0:
            for c in range(NCASES):
                name = CASENAMES[c]
                cwd = attempt / "runs" / name
                cwd.mkdir(parents=True, exist_ok=True)
                rc = run_cmd("run", [VVP, str(exe), f"+CASE={c}"], cwd)
                summary["results"][f"case{c:02d}-{name}"] = {
                    "case": c, "fixture": name,
                    "argv": [VVP, "sources/test.vvp", f"+CASE={c}"],
                    "exit": rc,
                    "log_sha256": sha(cwd / "run.log"),
                    "wall_s": float((cwd / "run.wall").read_text()),
                }
                if rc != 0:
                    summary["first_failure"] = name
                    summary["cases_not_run"] = [CASENAMES[k] for k in range(c + 1, NCASES)]
                    break
            if summary["first_failure"] is None:
                print("all 12 cases PASS", flush=True)
        else:
            summary["first_failure"] = "compile"
            summary["cases_not_run"] = list(CASENAMES.values())

        print("lock released; first_failure =", summary["first_failure"], flush=True)

    # --- confirm the seven B17 sources are untouched by the run ---
    for name, p in B17.items():
        assert sha(p) == expected[name], ("post-run source changed", name)

    (attempt / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary["first_failure"] is not None

if __name__ == "__main__":
    sys.exit(1 if main() else 0)
