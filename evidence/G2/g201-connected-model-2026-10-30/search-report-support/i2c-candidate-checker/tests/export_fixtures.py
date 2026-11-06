"""Create synthetic checker fixtures only; not DUT output or candidate evidence."""
import json
from dataclasses import asdict
from pathlib import Path
from test_trace_checker import run_valid, shift_after, NS
out = Path(__file__).resolve().parents[1] / "fixtures"
out.mkdir(exist_ok=True)
trace, expected = run_valid()
falls = [c for c in trace.crossings if c.line == "scl" and c.direction == "fall" and c.threshold == 70]
for name, candidate in (("synthetic-valid-fast-write", trace),
                        ("synthetic-invalid-slow-period", shift_after(trace, falls[3].time_ps, 200 * NS))):
    payload = asdict(candidate)
    payload.update(profile={"mode": "fast", "period_reference": "F30"},
                   expected=[asdict(s) for s in expected], stretches=[],
                   provenance="synthetic checker self-test; not a loaded candidate")
    (out / (name + ".json")).write_text(json.dumps(payload, indent=2) + "\n")
