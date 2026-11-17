#!/usr/bin/env python3
"""Focused mutation tests for the G4.04 closure-audit checker changes."""
import copy
import json
from pathlib import Path
import tempfile
import check_g404 as checker

ROOT = Path(__file__).resolve().parent.parent


def run_case(name, transform):
    spec = json.loads((ROOT / "scenarios" / f"{name}.json").read_text())
    log = (ROOT / "out" / name / "native.log").read_text()
    spec, log = transform(copy.deepcopy(spec), log)
    with tempfile.TemporaryDirectory() as td:
        output = Path(td)
        (output / "native.log").write_text(log)
        return checker.check(spec, output)


def main():
    identity = lambda spec, log: (spec, log)
    for name in ("s3-full-baseline", "s5-interrupted-loads", "s6-busy-run"):
        result = run_case(name, identity)
        assert result["pass"], result["errors"]

    def missing_read(spec, log):
        spec["items"] = [it for it in spec["items"]
                         if not (it.get("op") == 0x22)]
        return spec, log

    result = run_case("s6-busy-run", missing_read)
    assert not result["pass"] and any("READRX: missing" in e for e in result["errors"])

    def bad_pin(spec, log):
        return spec, log.replace("PIN p_i2c oe=00", "PIN p_i2c oe=01")

    result = run_case("s6-busy-run", bad_pin)
    assert not result["pass"] and any("pin p_i2c oe" in e for e in result["errors"])

    result = run_case("s6-busy-run", lambda spec, log: (spec, log + "\nRUNSTART tick=0\n"))
    assert not result["pass"] and any("run count" in e for e in result["errors"])

    result = run_case("s5-interrupted-loads", lambda spec, log:
                      (spec, "\n".join(line for line in log.splitlines()
                                          if not line.startswith("RESETMID "))))
    assert not result["pass"] and any("reset witnesses" in e for e in result["errors"])
    print("PASS: 3 valid inputs and 4 rejected mutations")


if __name__ == "__main__":
    main()
