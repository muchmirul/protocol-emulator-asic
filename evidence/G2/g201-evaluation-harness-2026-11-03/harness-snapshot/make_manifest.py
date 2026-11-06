#!/usr/bin/env python3
"""Bind native B64 observer artifacts; this does not execute or model hardware."""
import argparse
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def identity(path, base, role):
    path = path.resolve(strict=True)
    return {"path": os.path.relpath(path, base), "role": role,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--build-dir", required=True, type=Path)
    parser.add_argument("--manifest-name", default="manifest.json")
    parser.add_argument("--scenario", required=True, choices=("happy", "timeout", "stop"))
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--native-exit-code", required=True, type=int)
    args = parser.parse_args()
    run = args.run_dir.resolve(strict=True)
    build = args.build_dir.resolve(strict=True)
    if Path(args.manifest_name).name != args.manifest_name:
        parser.error("manifest name must be a basename within run_dir")
    output = run / args.manifest_name
    if output.exists():
        parser.error("manifest already exists; use a new native attempt directory")
    source_identity = build / "source-identity.json"
    source_records = json.loads(source_identity.read_text())
    source_paths = []
    for item in source_records:
        snapshot = build / item["snapshot"]
        if hashlib.sha256(snapshot.read_bytes()).hexdigest() != item["sha256"]:
            parser.error("build source snapshot changed: " + str(snapshot))
        source_paths.append((snapshot, item["role"]))
    required_roles = {"model", "observer", "testbench", "program_source", "assembler"}
    if not required_roles <= {item["role"] for item in source_records}:
        parser.error("incomplete build source identity")
    paths = [
        (source_identity, "build_source_identity"),
        (args.image, "image"),
        (run / "trace.jsonl", "trace"),
        (run / "trace.vcd", "vcd"),
        (run / "native.log", "native_log"),
        (run / "command-records.json", "commands"),
        (HERE / "trace-contract.json", "trace_contract"),
        (HERE / "common-assumptions.json", "common_assumptions"),
        (HERE / "cost-b64.json", "cost"),
        (HERE / "check_trace.py", "checker"),
        (HERE / "test_check_trace.py", "checker_tests"),
        (build / "compile.log", "compile_log"),
        (build / "assemble.log", "assemble_log"),
        (build / "simulation.vvp", "native_executable"),
        (Path(__file__), "manifest_tool"),
    ] + source_paths
    artifacts = [identity(path, run, role) for path, role in paths]
    by_role = {item["role"]: item["path"] for item in artifacts}
    image_values = args.image.read_text().split()
    if not all(len(word) == 2 and all(c in "0123456789abcdefABCDEF" for c in word)
               for word in image_values):
        parser.error("image must have one physical byte per hex token")
    manifest = {
        "schema": "g201-run-v1", "trace_schema": "g201-trace-v1",
        "run_id": run.name, "scenario": args.scenario, "time_unit": "ps",
        "clock_period_ps": 50000, "clock_tolerance_sweep": "not_checked",
        "expected_image_bytes": len(image_values), "image_capacity_bytes": 256,
        "entry_row": 0, "tx_bytes_hex": "a6", "rx_capacity_bytes": 1,
        "native_exit_code": args.native_exit_code, "artifacts": artifacts,
        "build_source_identity": by_role["build_source_identity"],
        "image_artifact": by_role["image"], "cost_artifact": by_role["cost"],
        "common_assumptions": by_role["common_assumptions"],
        "trace_contract": by_role["trace_contract"],
        "limitations": [
            "Existing B64 observation fixture only, not three executable candidates.",
            "Synchronous fixture clear/start/STOP are not G1 host/reset/selection qualification.",
            "Already-observed digital inputs and ideal output path, no characterized pad/CDC/filter delays.",
            "Nominal 20MHz only; native traces are not physical area/timing or protocol compliance.",
            "Pin seq is adapter emission order, not inferred delta/source-statement causality.",
            "256B capacity, 32B witness, due30/timeout80 and 1ps observation settle are fixture constants only.",
        ],
    }
    output.write_text(json.dumps(manifest, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    main()
