#!/usr/bin/env python3
"""Local syntax/lint and real ChipSim/cocotb smoke check; preserve all evidence."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=ROOT,
                        help="source snapshot root (isolated fault experiments only)")
    parser.add_argument("--out", type=Path,
                        help="new evidence directory; existing directories are rejected")
    args = parser.parse_args()
    source = args.source_root.resolve()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    out = (args.out or ROOT / "evidence/G0" / f"g004-check-{stamp}").resolve()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    summary = {"source": str(source), "evidence": str(out), "commands": [],
               "started_utc": stamp, "passed": False}

    def save_summary():
        summary["duration_seconds"] = round(time.monotonic() - started, 3)
        (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    def run(name, command):
        command = [str(arg) for arg in command]
        result = subprocess.run(command, cwd=ROOT, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (out / f"{name}.log").write_text(result.stdout)
        summary["commands"].append({"name": name, "argv": command,
                                    "exit_code": result.returncode})
        save_summary()
        print(f"{name}: exit {result.returncode}", flush=True)
        return result

    def require(result, message):
        if result.returncode:
            raise RuntimeError(message)
        return result.stdout

    try:
        manifest = json.loads((source / "chipsim.design.json").read_text())
        # Follow the declared real cocotb inputs, not stale build/report files.
        task = manifest["tasks"]["regression"]
        if task["adapter"] != "cocotb":
            raise RuntimeError("regression must remain the real cocotb adapter")
        inputs = task["inputs"] + ["chipsim.design.json", "chipsim.lock.json"]
        snapshot = out / "project"
        hashes = {}
        for name in inputs:
            src = source / name
            dest = snapshot / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            hashes[name] = digest(dest)
        summary["input_sha256"] = hashes
        summary["check_sha256"] = {name: digest(ROOT / name) for name in
                                   ["scripts/check.sh", "scripts/check.py", "scripts/run-tool.sh"]}
        summary["environment"] = {key: os.environ.get(key) for key in
                                  ["PDK", "PDK_ROOT", "LIBRELANE_TAG", "LIBRELANE_IMAGE_OVERRIDE"]}
        tools = {}
        for name in ["python", "chipsim", "iverilog", "vvp", "make", "docker", "cocotb-config"]:
            path = shutil.which(name)
            if path is None:
                raise RuntimeError(f"missing required tool: {name}")
            resolved = Path(path).resolve()
            tools[name] = {"path": path, "resolved": str(resolved), "sha256": digest(resolved)}
        summary["tools"] = tools
        versions = [["python", "--version"], ["iverilog", "-V"], ["vvp", "-V"],
                    ["make", "--version"], ["docker", "--version"], ["cocotb-config", "--version"]]
        for command in versions:
            require(run(f"version-{command[0]}", command), "tool version probe failed")
        image = os.environ["LIBRELANE_IMAGE_OVERRIDE"]
        require(run("container-image", ["docker", "image", "inspect", image]),
                "pinned container image not locally available")
        docker = ["docker", "run", "--rm", "--network", "none", "--pull", "never",
                  "--volume", f"{snapshot}:/work:ro", "--workdir", "/work",
                  "--entrypoint", "verilator", image]
        require(run("version-verilator", docker + ["--version"]), "Verilator unavailable")
        require(run("syntax", ["iverilog", "-g2012", "-Wall", "-t", "null", "-s",
                              "tt_um_muchmirul_js_challenge", snapshot / "src/project.v"]),
                "Icarus syntax/elaboration failed")
        # The TT wrapper top intentionally differs from the template filename.
        require(run("lint", docker + ["--lint-only", "--Wall", "-Wno-DECLFILENAME",
                                      "--top-module", "tt_um_muchmirul_js_challenge",
                                      "src/project.v"]), "Verilator lint failed")
        require(run("chipsim-doctor", ["chipsim", "design", "doctor", "--project", snapshot,
                                       "--target", "simulation"]), "ChipSim doctor failed")
        result = run("chipsim-run", ["chipsim", "design", "run", "--project", snapshot,
                                    "--target", "simulation", "--no-reuse", "--wait",
                                    "--timeout-ms", "30000"])
        # An accepted job, or a wait deadline, is NOT a passing test result.
        payload = json.loads(result.stdout)
        job = payload.get("job", {})
        summary["job"] = job
        if job.get("state") not in ["completed", "failed"]:
            raise RuntimeError("ChipSim job is not terminal; inspect/cancel the retained job explicitly")
        job_id = job["id"]
        job_dir = snapshot / ".chipsim/design/jobs" / job_id
        shutil.copy2(job_dir / "log.txt", out / "smoke.log")
        reports = list((job_dir / "work").glob("*/results.xml"))
        if len(reports) != 1:
            raise RuntimeError("expected one fresh cocotb XML report")
        report = reports[0]
        shutil.copy2(report, out / "results.xml")
        for name in ["tool.log", "execution.json", "tb.vcd"]:
            shutil.copy2(report.parent / name, out / name)
        xml = ET.parse(report).getroot()
        cases = list(xml.iter("testcase"))
        failures = list(xml.iter("failure")) + list(xml.iter("error"))
        skipped = list(xml.iter("skipped"))
        summary["tests"] = {"count": len(cases), "failures_or_errors": len(failures),
                            "skipped": len(skipped), "names": [c.get("name") for c in cases]}
        run_id = job.get("run")
        if not run_id:
            raise RuntimeError("ChipSim job is missing the run ID required for evidence export")
        require(run("chipsim-export", ["chipsim", "artifact", "export", run_id,
                                        "--project", snapshot, "--out", out / "bundle"]),
                "ChipSim evidence export failed")
        require(run("chipsim-verify", ["chipsim", "artifact", "verify", run_id,
                                        "--project", snapshot]), "artifact verification failed")
        checks = run("chipsim-checks", ["chipsim", "checks", "--project", snapshot,
                                        "--target", "simulation"])
        summary["passed"] = (result.returncode == 0 and checks.returncode == 0
                             and job.get("state") == "completed" and job.get("ready") is True
                             and bool(cases) and not failures and not skipped)
        if not summary["passed"]:
            summary["error"] = "smoke tests or required checks failed (see XML/logs)"
    except (OSError, ValueError, KeyError, ET.ParseError, RuntimeError) as error:
        summary["error"] = str(error)
    save_summary()
    print(f"{'PASS' if summary['passed'] else 'FAIL'}: {out}", flush=True)
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
