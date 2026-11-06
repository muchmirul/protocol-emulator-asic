"""JSON CLI for independently captured 30/70 threshold events."""
import argparse
import json
from dataclasses import asdict
from pathlib import Path
from i2c_trace_checker import Crossing, Trace, Profile, Stretch, TimerWindow, ExpectedSegment, check_trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    payload = json.loads(args.trace.read_text())
    trace = Trace(tuple(Crossing(**e) for e in payload["crossings"]),
                  payload["start_ps"], payload["end_ps"],
                  payload.get("initial_scl", 1), payload.get("initial_sda", 1))
    expected = None if "expected" not in payload else tuple(
        ExpectedSegment(tuple(e["values"]), tuple(e["ack_bits"])) for e in payload["expected"])
    stretches = None if "stretches" not in payload else tuple(Stretch(**s) for s in payload["stretches"])
    timers = None if "timers" not in payload else tuple(TimerWindow(**t) for t in payload["timers"])
    result = check_trace(trace, profile=Profile(**payload.get("profile", {})),
                         stretches=stretches, timers=timers, expected=expected,
                         require_terminal_stop=payload.get("require_terminal_stop", True))
    print(json.dumps({"performed_checks_pass": result.ok, **asdict(result)}, indent=2))
    return 0 if result.ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
