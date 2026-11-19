#!/usr/bin/env python3
"""Score task: run the full G5.01 checker on the managed-sim native.log -> stage report."""
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, "/home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19/tb")
import check_g501 as chk

def report(score, obs):
    (here / "out").mkdir(exist_ok=True)
    cases = [] if score >= 1 else [{"check": "g501-verdict", "cycle": 0, "inputs": {}, "expected": "pass", "observed": obs}]
    (here / "out" / "stage.json").write_text(json.dumps({"format": "chipsim-evolution-stage", "version": 1,
        "metrics": {"combined_score": score, "checks_passed": 1 if score >= 1 else 0, "checks_total": 1},
        "cases": cases}) + "\n")

spec = json.loads((here / "scenario.json").read_text())
if not (here / "native.log").exists():
    report(0.0, "fail: native.log missing (managed sim did not run)")
    print(json.dumps({"pass": False, "errors": ["native.log missing"]}))
    sys.exit(0)
v = chk.check(spec, here)
report(1.0 if v["pass"] else 0.0, "pass" if v["pass"] else f"fail: {v['errors'][:8]}")
print(json.dumps({"pass": v["pass"], "frames": v["frames"], "runs": v["runs"], "errors": v["errors"][:6]}))
