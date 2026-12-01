#!/usr/bin/env python3
"""Derive G5.04 boundary-timing/branch scenarios from the frozen G5.01 f1-clean
scenario (read-only source). Emits bt-clean / bt-at-sample / bt-one-off / bp-clean.

The stimulus is the G5.01 UART-RX16 program (16 bytes TXPAT16, bit=174, gap=0,
start_delay=300). The BT injection is the G5.01 rx_drive peer mechanism
(phase_shift/shift_byte): an extra PSH-tick delay inserted AFTER the start bit of
byte 15 only, moving the data-bit edges vs the DUT sample point. PSH=70 puts the
bit-7 edge of byte 15 exactly on the DUT sample negedge (zero margin, RTL-derived
sample grid S+244+174k); PSH=71 puts it one negedge past the sample (one edge off
the boundary -> byte 15 decoded one position early).
"""
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
F1 = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/f1-clean.json")

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    src = json.loads(F1.read_text())
    assert len(src["peers"]) == 1 and src["peers"][0]["type"] == "rx_drive"
    peer = dict(src["peers"][0])
    assert (peer["pin"], peer["bit"], peer["gap"], peer["start_delay"]) == (0, 174, 0, 300)
    assert len(peer["data"]) == 16
    items = [json.loads(json.dumps(it)) for it in src["items"]]
    def spec(name, desc, psh, shb):
        p = dict(peer)
        p["phase_shift"] = psh
        p["shift_byte"] = shb
        return {"name": name, "desc": desc, "items": items, "peers": [p]}
    out = {
        "bt-clean": spec("bt-clean",
            "BT clean baseline: UART RX16 on nominal grid (reference terminal 28084; B17)",
            0, -1),
        "bt-at-sample": spec("bt-at-sample",
            "BT INJECTION (at-sample boundary): byte-15 data-bit edges shifted +88 ticks; "
            "bit edges land exactly on the DUT sample negedges (S+262+174k, calibrated) - zero setup margin",
            88, 15),
        "bt-one-off": spec("bt-one-off",
            "BT INJECTION (one-edge-off boundary): byte-15 data-bit edges shifted +89 ticks; "
            "bit edges land one negedge past the DUT sample point - byte 15 decodes one stream position early",
            89, 15),
        "bp-clean": spec("bp-clean",
            "BP clean baseline: identical UART RX16 stimulus, clean B17 DUT (branch-injection twin)",
            0, -1),
    }
    d = BASE / "scenarios"
    d.mkdir(parents=True, exist_ok=True)
    provenance = {"f1_clean_scenario_sha256": sha(F1), "scenarios": {}}
    for name, s in out.items():
        (d / f"{name}.json").write_text(json.dumps(s, indent=1) + "\n")
        provenance["scenarios"][name] = sha(d / f"{name}.json")
    (d / "provenance.json").write_text(json.dumps(provenance, indent=1) + "\n")
    print(json.dumps(provenance, indent=1))

if __name__ == "__main__":
    main()
