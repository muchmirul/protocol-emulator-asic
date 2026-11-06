#!/usr/bin/env python3
"""Freeze the existing B64 witness sources before native assembly/compilation."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [
    ("examples/g2-connected-model/g2_serial_slice.sv", "model"),
    ("examples/g2-connected-model/candidate-b/g2_b64.sv", "model"),
    ("examples/g2-evaluation-harness/b64_observer.sv", "observer"),
    ("examples/g2-evaluation-harness/b64_harness_tb.sv", "testbench"),
    ("examples/g2-evaluation-harness/programs/observer-witness.json", "program_source"),
    ("examples/g2-connected-model/candidate-b/assemble.py", "assembler"),
    ("scripts/run-tool.sh", "tool_wrapper"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build_dir", type=Path)
    args = parser.parse_args()
    build = args.build_dir.resolve()
    build.mkdir(parents=True, exist_ok=False)
    records = []
    for source, role in SOURCES:
        data = (ROOT / source).read_bytes()
        snapshot = Path("sources") / source
        dest = build / snapshot
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        records.append(dict(source=source, snapshot=str(snapshot), role=role,
                            sha256=hashlib.sha256(data).hexdigest()))
    (build / "source-identity.json").write_text(json.dumps(records, indent=2) + "\n")
    print(build / "source-identity.json")


if __name__ == "__main__":
    main()
