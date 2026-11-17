#!/usr/bin/env python3
"""G4.03 scenario builder: emits the I2C acceptance-matrix scenario JSON specs.

Matrix (G4.03 acceptance: "100/400 kHz cases meet individual timing limits;
SDA/SCL use low/release operation; ACK/NACK, repeated start, bounded
stretching and timeout policy pass"; output: "I2C read/write programs, target
model, timing checker and recovery tests"):
  s1  i2c100-w16   16-byte write @100 kHz, slave ACKs all (G2.04 i2c100 program,
                   byte-identical through the G4 assembler)
  s2  i2c400-w16   16-byte write @400 kHz, slave ACKs all (G2.04 i2c400 program)
  s3  i2c-nack     1-byte write, slave NACKs (G2.04 i2c-nack/nack program;
                   DUT branches to end_nack: done reason=0x02, no STOP)
  s4  i2c-ack      1-byte write, slave ACKs (G2.04 i2c-nack/ack program;
                   DUT completes the ACK handshake + STOP: done reason=0x01)
  s5  i2c-rs       write, REPEATED START, write, STOP (G2.04 i2c-rs program)
  s6  i2c-stretch-ok   2-byte write; slave stretches SCL Low 500t on byte0 ACK
                   (G2.04 i2c-stretch program; DUT parks on WAIT, completes)
  s7  i2c-stretch-to   same program; slave stretches 200000t > LIMITABS 100000
                   (timeout policy: DUT faults limit-expiry 0x11 at tick 100000)
  s8  i2c100-r16   16-byte READ @100 kHz (G4.03 new program: DUT samples SDA,
                   RX_PUSH per byte, DUT NACKs each byte); target drives TXPAT16
  s9  i2c400-r16   16-byte READ @400 kHz (same, fast)
  s10 recovery     run1: stretch-timeout (fault 0x11) -> RECOVER ->
                   run2: full 16-byte write (done=1, 16/16 CAP)

Pin contract (G1.02): SCL=uio0, SDA=uio1, open-drain + pull-ups.
BEGIN envelope: (drive_allow=0x03, open_drain=0x03, initial_oe=0x02,
initial_value=0x00) = SDA driven Low at run_start (pin-init START), SCL released.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOLDS = HERE.parent / "tools" / "goldens"

OP = {"DISC": 0, "STAT": 1, "RECOVER": 2, "BEGIN": 0x10, "WRITE": 0x11,
      "COMMIT": 0x12, "ARM": 0x20, "START": 0x21, "READRX": 0x22, "STOP": 0x7F}
START_KEY = [0xC3, 0x3C]
ENV = (0x03, 0x03, 0x02, 0x00)

TXPAT16 = [0x00, 0xFF, 0xA5, 0x5A, 0x0F, 0xF0, 0x81, 0x7E,
           0x3C, 0xC3, 0x55, 0xAA, 0x01, 0xFE, 0x2D, 0xD2]


def img_raw(gold):
    b = (GOLDS / gold / "img.img").read_bytes()
    assert b[0] == 1, f"{gold}: bad image v1 header"
    return b[7:]


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def begin_payload(img):
    allow, od, oe, val = ENV
    crc = crc16(img)
    return [0x28, 0xC1, 1, len(img) & 0xFF, (len(img) >> 8) & 0xFF,
            0x00, 0x00, crc & 0xFF, crc >> 8, allow, od, oe, val]


def load_frames(gold, tx_bytes):
    img = img_raw(gold)
    items = [{"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(img)}]
    off = 0
    while off < len(img):
        ch = img[off:off + 16]
        items.append({"type": "frame", "op": OP["WRITE"],
                      "payload": [off & 0xFF, (off >> 8) & 0xFF, *ch]})
        off += len(ch)
    items.append({"type": "frame", "op": OP["COMMIT"], "payload": []})
    items.append({"type": "frame", "op": OP["ARM"],
                  "payload": [len(tx_bytes), 16, *tx_bytes]})
    items.append({"type": "frame", "op": OP["START"], "payload": START_KEY})
    return items


def build_all(out):
    specs = {}
    # s1: 100 kHz 16-byte write, all ACK
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2c100w", TXPAT16),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s1-i2c100-w16"] = {
        "name": "s1-i2c100-w16",
        "desc": "I2C 100 kHz 16-byte write (G2.04 i2c100 reference program), slave ACKs all; 200t data cycles, low/release SDA/SCL",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c"}],
        "expect": {"kind": "write16", "gold": "i2c100w", "rate": 100,
                   "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 16, "rx": 16},
                   "cap": TXPAT16, "acks": [0] * 16,
                   "reads": [0x00] * 16,
                   "starts": 2, "stops": 2,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 900}
    # s2: 400 kHz 16-byte write, all ACK
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2c400w", TXPAT16),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s2-i2c400-w16"] = dict(specs["s1-i2c100-w16"], name="s2-i2c400-w16",
        desc="I2C 400 kHz 16-byte write (G2.04 i2c400 reference program), slave ACKs all; 50t data cycles",
        items=items,
        expect={"kind": "write16", "gold": "i2c400w", "rate": 400,
                "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 16, "rx": 16},
                "cap": TXPAT16, "acks": [0] * 16,
                "reads": [0x00] * 16,
                "starts": 2, "stops": 2,
                "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}})
    # s3: 1-byte write, slave NACKs (DUT branches to end_nack, no STOP)
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2cnacknack", [0x05]),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s3-i2c-nack"] = {
        "name": "s3-i2c-nack",
        "desc": "I2C 400 kHz 1-byte write, slave NACKs: DUT samples the NACK (CMP), branches to end_nack (done reason=0x02), no STOP",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [1], "label": "i2c"}],
        "expect": {"kind": "write1", "gold": "i2cnacknack", "rate": 400,
                   "terminal": {"done": 1, "fault": 0, "reason": "02", "tx": 1, "rx": 0},
                   "cap": [0x05], "acks": [1],
                   "starts": 1, "stops": 0,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 600}
    # s4: 1-byte write, slave ACKs (DUT completes ACK handshake + STOP)
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2cnackack", [0x05]),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s4-i2c-ack"] = {
        "name": "s4-i2c-ack",
        "desc": "I2C 400 kHz 1-byte write, slave ACKs: DUT samples the ACK (CMP), completes the ACK handshake and STOP (done reason=0x01)",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0], "label": "i2c"}],
        "expect": {"kind": "write1", "gold": "i2cnackack", "rate": 400,
                   "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 1, "rx": 0},
                   "cap": [0x05], "acks": [0],
                   "starts": 1, "stops": 1,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 600}
    # s5: repeated start
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2crs", [0x05, 0xA4]),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s5-i2c-rs"] = {
        "name": "s5-i2c-rs",
        "desc": "I2C 100 kHz write + REPEATED START + write + STOP (G2.04 i2c-rs program); peer sees 2 STARTs (pin-init + re-START), 1 STOP",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0, 0], "label": "i2c"}],
        "expect": {"kind": "write2", "gold": "i2crs", "rate": 100,
                   "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 2, "rx": 0},
                   "cap": [0x05, 0xA4], "acks": [0],   # only byte0 has an ACK slot; byte1 ends in STOP
                   "starts": 2, "stops": 1,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 600}
    # s6: bounded stretching, success (500t < LIMITABS 100000)
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2cstretch", [0x05, 0xA4]),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s6-i2c-stretch-ok"] = {
        "name": "s6-i2c-stretch-ok",
        "desc": "I2C 400 kHz 2-byte write; slave stretches SCL Low 500t on byte0 ACK (bounded stretching); DUT parks on WAIT and completes (G2.04 i2c-stretch program)",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0, 0],
                   "label": "i2c", "stretch_byte": 0, "stretch_ticks": 500}],
        "expect": {"kind": "write2", "gold": "i2cstretch", "rate": 400,
                   "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 2, "rx": 0},
                   "cap": [0x05, 0xA4], "acks": [0],   # only byte0 has an ACK slot; byte1 ends in STOP
                   "starts": 1, "stops": 1,
                   "stretch_ticks": 500,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 600}
    # s7: stretching beyond LIMITABS -> timeout fault 0x11
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2cstretch", [0x05, 0xA4]),
             {"type": "wait_terminal", "label": "run", "bound": 220000},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s7-i2c-stretch-to"] = {
        "name": "s7-i2c-stretch-to",
        "desc": "I2C 400 kHz 2-byte write; slave stretches SCL Low 200000t > LIMITABS 100000: timeout policy -> DUT faults limit-expiry 0x11 at run tick 100000",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0, 0],
                   "label": "i2c", "stretch_byte": 0, "stretch_ticks": 200000}],
        "expect": {"kind": "write2", "gold": "i2cstretch", "rate": 400,
                   "terminal": {"done": 0, "fault": 1, "reason": "11", "ticks": 100000},
                   "cap": [0x05], "acks": [0],
                   "starts": 1, "stops": 0,
                   "timeout_limit": 100000,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 1, "hrdy": 1}}},
        "timeout_s": 900}
    # s8: 100 kHz 16-byte read (new G4.03 program), DUT NACKs each byte
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2c100r", []),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s8-i2c100-r16"] = {
        "name": "s8-i2c100-r16",
        "desc": "I2C 100 kHz 16-byte READ (G4.03 new program: DUT samples SDA on SCL rises, RX_PUSH per byte, DUT NACKs each byte); target drives TXPAT16",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "read", "data": TXPAT16, "label": "i2c"}],
        "expect": {"kind": "read16", "gold": "i2c100r", "rate": 100,
                   "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 0, "rx": 16},
                   "reads": TXPAT16, "nacks": [1] * 16,
                   "starts": 2, "stops": 2,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 900}
    # s9: 400 kHz 16-byte read
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2c400r", []),
             {"type": "wait_terminal", "label": "run", "bound": 80000},
             {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s9-i2c400-r16"] = {
        "name": "s9-i2c400-r16",
        "desc": "I2C 400 kHz 16-byte READ (G4.03 new program, fast)",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "read", "data": TXPAT16, "label": "i2c"}],
        "expect": {"kind": "read16", "gold": "i2c400r", "rate": 400,
                   "terminal": {"done": 1, "fault": 0, "reason": "01", "tx": 0, "rx": 16},
                   "reads": TXPAT16, "nacks": [1] * 16,
                   "starts": 2, "stops": 2,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 900}
    # s10: recovery after timeout fault
    items = [{"type": "frame", "op": OP["DISC"], "payload": []},
             *load_frames("i2cstretch", [0x05, 0xA4]),
             {"type": "wait_terminal", "label": "run1", "bound": 220000},
             {"type": "frame", "op": OP["RECOVER"], "payload": []},
             *load_frames("i2c100w", TXPAT16),
             {"type": "wait_terminal", "label": "run2", "bound": 80000},
             {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
             {"type": "frame", "op": OP["STOP"], "payload": []},
             {"type": "pin_probe", "label": "post-stop"}]
    specs["s10-recovery"] = {
        "name": "s10-recovery",
        "desc": "Recovery test: run1 stretch-timeout (fault 0x11 @ tick 100000) -> RECOVER -> run2 full 16-byte write (done=1, 16/16 CAP)",
        "items": items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0] * 16,
                   "label": "i2c", "stretch_byte": 0, "stretch_ticks": 200000}],
        "expect": {"kind": "recovery",
                   "run1": {"fault": 1, "reason": "11", "ticks": 100000},
                   "run2": {"done": 1, "fault": 0, "reason": "01", "tx": 16, "rx": 16},
                   "cap_last16": TXPAT16,
                   "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}}},
        "timeout_s": 1200}
    for name, s in specs.items():
        (out / f"{name}.json").write_text(json.dumps(s, indent=1))
    return list(specs)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "scenarios"
    names = build_all(out)
    print("wrote", len(names), "scenarios:", names)
