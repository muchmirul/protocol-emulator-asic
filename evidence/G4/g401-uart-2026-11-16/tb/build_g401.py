#!/usr/bin/env python3
"""G4.01 scenario builder: emits all acceptance-matrix scenario JSON specs.

Matrix (G4.01 acceptance: "All 256 byte values, adjacent frames, approved
clock mismatch, framing errors and reset interruptions pass within the
approved contract"):
  g1-base-tx         G2.04 16-byte TX via full B16 stack (harness proof)
  g2-adjacent-rx     RX 16 bytes, peer drives adjacent frames (1740 period,
                     no inter-frame gap) on uio0; READRX readback
  g3-all256-tx       16 reprogram runs x 16 bytes = every byte value 0..255
                     transmitted, peer captures all 256
  g4-all256-rx       16 reprogram runs x 16 bytes = every byte value 0..255
                     received, READRX readback all 256
  g5a..g5d           clock mismatch: peer grid 175/173 ticks/bit (within the
                     G1.02 +/-1.5% external-peer envelope), both signs, both
                     TX-capture and RX-drive directions
  g6-framing-error   peer drives 2 good bytes + 1 byte with stop=0 (then a
                     persistent Low break); DUT must fault (reason 0x13,
                     bounded by the re-encoded 200000-tick global limit),
                     retain rx=2 partial, release outputs; RECOVER + fresh
                     run then passes 16/16
  g7-reset-interruption  rst_n pulse mid-TX run aborts (pins released);
                     shared reset returns host to EMPTY; full reload +
                     re-run passes 16/16

Frame protocol (G1.03, B16 host): see module docstring of run_g401.py.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOLDS = HERE.parent / "tools" / "goldens"

OP = {"DISC": 0, "STAT": 1, "RECOVER": 2, "BEGIN": 0x10, "WRITE": 0x11,
      "COMMIT": 0x12, "ARM": 0x20, "START": 0x21, "READRX": 0x22, "STOP": 0x7F}
START_KEY = [0xC3, 0x3C]

TXPAT16 = [0x00, 0xFF, 0xA5, 0x5A, 0x0F, 0xF0, 0x81, 0x7E,
           0x3C, 0xC3, 0x55, 0xAA, 0x01, 0xFE, 0x2D, 0xD2]

def img_bytes(name):
    b = (GOLDS / name / "image.bin").read_bytes()
    if len(b) == 7 + 16 * b[1] and b[0] == 1:
        return b[7:]
    return b

def begin_payload(img, allow=0x01, od=0x00, oe=0x01, val=0x01):
    crc = crc16(img)
    return [0x28, 0xC1, 1, len(img) & 0xFF, (len(img) >> 8) & 0xFF,
            0x00, 0x00, crc & 0xFF, crc >> 8, allow, od, oe, val]

def load_frames(img, tx_bytes=(), rx_cap=16, allow=1, od=0, oe=1, val=1):
    items = [{"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(img, allow, od, oe, val)}]
    off = 0
    while off < len(img):
        ch = img[off:off + 16]
        items.append({"type": "frame", "op": OP["WRITE"],
                      "payload": [off & 0xFF, (off >> 8) & 0xFF, *ch]})
        off += len(ch)
    items.append({"type": "frame", "op": OP["COMMIT"], "payload": []})
    items.append({"type": "frame", "op": OP["ARM"], "payload": [len(tx_bytes), rx_cap, *tx_bytes]})
    items.append({"type": "frame", "op": OP["START"], "payload": START_KEY})
    return items

def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c

TX = img_bytes("uart_tx")
RX = img_bytes("uart_rx")
RX_FL = img_bytes("uart_rx_fastlimit")

def spec(name, desc, items, peers, expect, timeout_s=900):
    return {"name": name, "desc": desc, "items": items, "peers": peers,
            "expect": expect, "timeout_s": timeout_s}

def build_all(out):
    specs = {}

    # ---------------- g1 base TX ----------------
    specs["g1-base-tx"] = spec(
        "g1-base-tx",
        "G2.04 UART TX program (16-byte G2.04 pattern) via the full B16 stack; "
        "peer captures 16 bytes on uio0 (G1.02 U-TX, adjacent frames, 1816 period).",
        [{"type": "frame", "op": OP["DISC"], "payload": []},
         *load_frames(TX, TXPAT16),
         {"type": "wait_terminal", "label": "run", "bound": 80000},
         {"type": "frame", "op": OP["STAT"], "payload": []},
         {"type": "frame", "op": OP["STOP"], "payload": []},
         {"type": "pin_probe", "label": "post-stop"}],
        [{"type": "tx_capture", "pin": 0, "count": 16, "label": "cap"}],
        {"terminal": {"done": 1, "fault": 0, "ticks": 29113, "tx": 16},
         "uart": {"n": 16, "bytes": TXPAT16, "fe": 0},
         "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}})

    # ---------------- g2 adjacent RX ----------------
    specs["g2-adjacent-rx"] = spec(
        "g2-adjacent-rx",
        "G2.04 UART RX program via full B16 stack; peer drives 16 ADJACENT frames "
        "(1740-tick period, no inter-frame gap, G1.02 U-RX) on uio0; READRX readback 16/16.",
        [{"type": "frame", "op": OP["DISC"], "payload": []},
         *load_frames(RX, (), rx_cap=16, oe=0),
         {"type": "wait_terminal", "label": "run", "bound": 80000},
         {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
         {"type": "frame", "op": OP["STAT"], "payload": []},
         {"type": "frame", "op": OP["STOP"], "payload": []},
         {"type": "pin_probe", "label": "post-done"}],
        [{"type": "rx_drive", "pin": 0, "data": TXPAT16, "bit": 174, "gap": 0,
          "start_delay": 300, "label": "rx"}],
        {"terminal": {"done": 1, "fault": 0, "reason": 1, "rx": 16},
         "rx_reads": [{"n": 16, "bytes": TXPAT16}],
         "pins": {"post-done": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0}}})

    # ---------------- g3 all-256 TX ----------------
    items = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    for k in range(16):
        items.extend(load_frames(TX, list(range(16 * k, 16 * k + 16))))
        items.append({"type": "wait_terminal", "label": f"run{k}", "bound": 80000})
    items += [{"type": "frame", "op": OP["STAT"], "payload": []},
              {"type": "frame", "op": OP["STOP"], "payload": []}]
    specs["g3-all256-tx"] = spec(
        "g3-all256-tx",
        "ALL 256 BYTE VALUES TX: 16 reprogram runs (re-BEGIN from DONE, full B16 load "
        "each) x 16-byte TX FIFO = bytes 0..255 on the wire; peer captures all 256.",
        items,
        [{"type": "tx_capture", "pin": 0, "count": 256, "label": "cap", "max_wait": 40000}],
        {"terminal": {"done": 1, "fault": 0, "tx": 16},
         "uart": {"n": 256, "bytes": list(range(256)), "fe": 0}},
        timeout_s=1800)

    # ---------------- g4 all-256 RX ----------------
    items = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    for k in range(16):
        items.extend(load_frames(RX, (), rx_cap=16, oe=0))
        items.append({"type": "wait_terminal", "label": f"run{k}", "bound": 80000})
        items.append({"type": "frame", "op": OP["READRX"], "payload": [0, 16]})
    items.append({"type": "frame", "op": OP["STOP"], "payload": []})
    specs["g4-all256-rx"] = spec(
        "g4-all256-rx",
        "ALL 256 BYTE VALUES RX: 16 reprogram runs x 16 adjacent peer-driven frames "
        "= bytes 0..255 received on uio0; per-run READRX readback.",
        items,
        [{"type": "rx_drive", "pin": 0, "runs": 16, "per_run": 16,
          "data": list(range(256)), "bit": 174, "gap": 0,
          "start_delay": 300, "label": "rx"}],
        {"terminal": {"done": 1, "fault": 0, "reason": 1, "rx": 16},
         "rx_reads": [{"n": 16, "bytes": list(range(16 * k, 16 * k + 16))} for k in range(16)]},
        timeout_s=1800)

    # ---------------- g5 clock mismatch (both signs, both directions) ----------------
    for tag, bit, direction in [("g5a-tx-peer175", 175, "tx"), ("g5b-rx-peer173", 173, "rx"),
                                ("g5c-tx-peer173", 173, "tx"), ("g5d-rx-peer175", 175, "rx")]:
        if direction == "tx":
            items = [{"type": "frame", "op": OP["DISC"], "payload": []},
                     *load_frames(TX, TXPAT16),
                     {"type": "wait_terminal", "label": "run", "bound": 80000},
                     {"type": "frame", "op": OP["STOP"], "payload": []}]
            peers = [{"type": "tx_capture", "pin": 0, "count": 16, "bit": bit, "label": "cap"}]
            exp = {"terminal": {"done": 1, "fault": 0, "tx": 16},
                   "uart": {"n": 16, "bytes": TXPAT16, "fe": 0}}
            desc = (f"clock mismatch (DUT TX 174-tick grid, peer capture grid {bit} ticks/bit, "
                    f"{(bit-174)/174*100:+.2f}%): 16/16 bytes still decoded — G1.02 external-peer +/-1.5% envelope")
        else:
            items = [{"type": "frame", "op": OP["DISC"], "payload": []},
                     *load_frames(RX, (), rx_cap=16, oe=0),
                     {"type": "wait_terminal", "label": "run", "bound": 80000},
                     {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
                     {"type": "frame", "op": OP["STOP"], "payload": []}]
            peers = [{"type": "rx_drive", "pin": 0, "data": TXPAT16, "bit": bit, "gap": 0,
                      "start_delay": 300, "label": "rx"}]
            exp = {"terminal": {"done": 1, "fault": 0, "reason": 1, "rx": 16},
                   "rx_reads": [{"n": 16, "bytes": TXPAT16}]}
            desc = (f"clock mismatch (peer drives {bit} ticks/bit, {(bit-174)/174*100:+.2f}%, "
                    f"DUT RX samples its own 174-tick grid): 16/16 bytes received — G1.02 external-peer +/-1.5% envelope")
        specs[tag] = spec(tag, desc, items, peers, exp)

    # ---------------- g6 framing error ----------------
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames(RX_FL, (), rx_cap=16, oe=0),
             {"type": "wait_terminal", "label": "run1", "bound": 230000},
             {"type": "frame", "op": OP["STAT"], "payload": []},
             {"type": "frame", "op": OP["RECOVER"], "payload": []},
             {"type": "set_flag", "name": "run2_go"},
             *load_frames(RX, (), rx_cap=16, oe=0),
             {"type": "wait_terminal", "label": "run2", "bound": 100000},
             {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-done"}]
    # limit-expiry fault code is 0x11 (g2_c128.sv: limit_valid&&Now>=L => 0x11/0x12, min-hex model)
    specs["g6-framing-error"] = spec(
        "g6-framing-error",
        "FRAMING ERROR (G1.02 4.3): peer drives 2 good bytes + a 3rd with stop=0, then holds a "
        "persistent Low break. DUT must retain the 2 complete bytes (partial rx=2), fault on the "
        "bounded 200000-tick global limit (reason 0x11, limit-expiry code) with done=0, release "
        "outputs, and NOT auto-resync; RECOVER + fresh standard-limit run then passes 16/16.",
        items,
        [{"type": "rx_drive", "pin": 0, "runs": 1, "per_run": 3,
          "data": [0x00, 0xA5, 0x0F], "bit": 174, "gap": 0, "start_delay": 300,
          "bad_stop_at": 2, "hold_after": 1, "release_on_fault": 1, "label": "fe"},
         {"type": "rx_drive", "pin": 0, "runs": 1, "per_run": 16,
          "data": TXPAT16, "bit": 174, "gap": 0, "start_delay": 300,
          "wait_flag": "run2_go", "label": "rx2"}],
        {"terminal_first": {"done": 0, "fault": 1, "reason": 0x11, "rx": 2},
         "terminal": {"done": 1, "fault": 0, "reason": 1, "rx": 16},
         "rx_reads": [{"n": 16, "bytes": TXPAT16}],
         "pins": {"post-done": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0}}},
        timeout_s=1800)

    # ---------------- g7 reset interruption ----------------
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames(TX, TXPAT16),
             {"type": "wait_running", "label": "rs", "bound": 5000},
             {"type": "delay", "ticks": 10000},
             {"type": "reset_mid", "label": "rm", "ticks": 8},
             {"type": "pin_probe", "label": "mid-reset"},
             {"type": "frame", "op": OP["STAT"], "payload": []},
             *load_frames(TX, TXPAT16),
             {"type": "wait_terminal", "label": "run2", "bound": 80000},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-done"}]
    specs["g7-reset-interruption"] = spec(
        "g7-reset-interruption",
        "RESET INTERRUPTION: rst_n pulse mid-TX run (after ~5 complete bytes) aborts "
        "execution and releases the pins; shared reset returns the B16 host to EMPTY; "
        "full reload + re-run completes 16/16 with a second RUNSTART (G3.05 S7 pattern).",
        items,
        [{"type": "tx_capture", "pin": 0, "count": 16, "label": "cap", "max_wait": 4000}],
        {"terminal": {"done": 1, "fault": 0, "tx": 16},
         "uart_prefix": {"pattern": TXPAT16, "min_good": 4, "max_good": 5, "fe": 0},
         "pins": {"mid-reset": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0},
                  "post-done": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0}}})

    for name, s in specs.items():
        (out / f"{name}.json").write_text(json.dumps(s, indent=1))
    return list(specs)

if __name__ == "__main__":
    out = HERE.parent / "scenarios"
    out.mkdir(exist_ok=True)
    names = build_all(out)
    print("wrote", len(names), "scenarios:", ", ".join(names))
