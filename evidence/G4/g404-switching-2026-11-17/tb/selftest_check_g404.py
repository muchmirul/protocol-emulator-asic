#!/usr/bin/env python3
"""Focused tests for the G4.04 B17 checker: synthetic B17 STATUS decode,
valid reruns of the strengthened matrix, and mutation rejections."""
import copy
import json
from pathlib import Path
import tempfile
import check_g404 as checker

ROOT = Path(__file__).resolve().parent.parent


def synthetic_b17_status():
    """Synthetic valid STATUS input with the B17 ticks packing (full 21 bits).

    d_result bit layout: state[3:0] @0, flags @4, reason @12, rx(5) @75,
    run_ticks[20:0] @80 contiguous -> resb[10]=ticks[7:0], resb[11]=ticks[15:8],
    resb[12]&0x1F=ticks[20:16].
    """
    ticks = 0x12345  # spans all three B17 tick bytes
    res = [0] * 16
    res[0] = 0x07    # state = STOPPED
    res[1] = 0x10    # reason = 1 (bits [15:12]); flags upper nibble = 0
    res[9] = 0x08    # rx = 1 (bits [79:75])
    res[10] = ticks & 0xFF
    res[11] = (ticks >> 8) & 0xFF
    res[12] = (ticks >> 16) & 0x1F
    d = checker.decode_status(res)
    assert d["state"] == 0x7, d
    assert d["flags"] == 0, d
    assert d["reason"] == 1, d
    assert d["sreason"] == 0, d
    assert d["dlen"] == 0 and d["acc"] == 0, d
    assert d["atx"] == 0 and d["ctx"] == 0 and d["arx"] == 0, d
    assert d["rx"] == 1, d
    assert d["ticks"] == ticks, (d["ticks"], ticks)


def run_case(name, transform):
    spec = json.loads((ROOT / "scenarios" / f"{name}.json").read_text())
    log = (ROOT / "out" / name / "native.log").read_text()
    spec, log = transform(copy.deepcopy(spec), log)
    with tempfile.TemporaryDirectory() as td:
        output = Path(td)
        (output / "native.log").write_text(log)
        return checker.check(spec, output)


def main():
    synthetic_b17_status()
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
