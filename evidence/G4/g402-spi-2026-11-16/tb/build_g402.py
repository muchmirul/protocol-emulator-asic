#!/usr/bin/env python3
"""G4.02 scenario builder: emits all acceptance-matrix scenario JSON specs.

Matrix (G4.02 acceptance: "Approved 1 MHz, 8-bit full-duplex cases pass all
byte patterns and multi-byte transfers; clock/CS/data event timing satisfies
the selected external-device contract"; output: "Four SPI-mode
programs/configurations and an independent peripheral model/checker"):
  s1..s4  mode0..3: 16-byte full-duplex transfer (TXPAT16 out, 0x80..0x8f
          MISO in — the G2.04 spi0 reference pattern), CS/SCK timing checks
  s5..s8  mode0..3: ALL 256 byte values both directions, 16 reprogram runs
          (re-BEGIN from DONE, full B16 load each) x 16-byte windows =
          bytes 0..255 on MOSI and MISO; per-run READRX readback

Pin contract (G1.02): SCK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3.
1 MHz = 20 ticks/bit (10-tick phase halves), 8 SCK cycles per byte,
16 bytes per run, 128 SCK cycles per run.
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
MISO16 = [0x80 + i for i in range(16)]   # G2.04 spi0 reference MISO pattern

# BEGIN envelope per mode: (drive_allow, open_drain, initial_oe, initial_value)
# SCK=uio0 idle: mode0/1 Low, mode2/3 High; MOSI=uio1 High; CSn=uio3 High.
ENV = {
    0: (0x0B, 0x00, 0x0B, 0x0A),
    1: (0x0B, 0x00, 0x0B, 0x0A),
    2: (0x0B, 0x00, 0x0B, 0x0B),
    3: (0x0B, 0x00, 0x0B, 0x0B),
}

# Per-window SCK/CS expectations. Each window = 1 program byte = 8 SCK cycles
# (CS asserted per byte by the C128 program). Per window:
#  mode0 window k%16==0: SCK Low at CS-fall (run start: initial level / re-latch
#    at each host run start) -> first phase has no edge -> 7 falls, 8 rises
#  mode0 other windows: SCK High at CS-fall -> 8 falls, 8 rises
#  mode1: 8/8, SCK idle Low (end_sck=0, gap_sck=0)
#  mode2: 8/8 (8th rise per window is the sck_rst row = the change edge of bit7),
#    SCK idle High
#  mode3: 8/8, SCK idle High
SBYTE_EXP = {
    0: ({"falls": 7, "rises": 8, "end_sck": 1, "gap_sck": 0},
        {"falls": 8, "rises": 8, "end_sck": 1, "gap_sck": 1}),
    1: ({"falls": 8, "rises": 8, "end_sck": 0, "gap_sck": 0},
        {"falls": 8, "rises": 8, "end_sck": 0, "gap_sck": 0}),
    2: ({"falls": 8, "rises": 8, "end_sck": 1, "gap_sck": 1},
        {"falls": 8, "rises": 8, "end_sck": 1, "gap_sck": 1}),
    3: ({"falls": 8, "rises": 8, "end_sck": 1, "gap_sck": 1},
        {"falls": 8, "rises": 8, "end_sck": 1, "gap_sck": 1}),
}


def sbyte_list(mode, nwindows):
    first, rest = SBYTE_EXP[mode]
    out = []
    for k in range(nwindows):
        out.append(dict(first) if (mode == 0 and k % 16 == 0) else dict(rest))
    return out


def img_raw(m):
    b = (GOLDS / f"spi_mode{m}" / "img.img").read_bytes()
    assert b[0] == 1 and len(b) == 263
    return b[7:]


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def begin_payload(img, mode):
    allow, od, oe, val = ENV[mode]
    crc = crc16(img)
    return [0x28, 0xC1, 1, len(img) & 0xFF, (len(img) >> 8) & 0xFF,
            0x00, 0x00, crc & 0xFF, crc >> 8, allow, od, oe, val]


def load_frames(img, tx_bytes, mode):
    items = [{"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(img, mode)}]
    off = 0
    while off < len(img):
        ch = img[off:off + 16]
        items.append({"type": "frame", "op": OP["WRITE"],
                      "payload": [off & 0xFF, (off >> 8) & 0xFF, *ch]})
        off += len(ch)
    items.append({"type": "frame", "op": OP["COMMIT"], "payload": []})
    items.append({"type": "frame", "op": OP["ARM"], "payload": [len(tx_bytes), 16, *tx_bytes]})
    items.append({"type": "frame", "op": OP["START"], "payload": START_KEY})
    return items


def spec(name, desc, items, mode, miso, cap_bytes, nruns, timeout_s=900):
    return {"name": name, "desc": desc, "items": items,
            "peers": [{"type": "spi_slave", "mode": mode, "miso": miso, "label": "spi"}],
            "expect": {
                "mode": mode,
                "terminal": {"done": 1, "fault": 0, "tx": 16, "rx": 16},
                "cap": {"n": len(cap_bytes), "bytes": cap_bytes},
                "reads": [miso[k * 16:(k + 1) * 16] for k in range(nruns)],
                "sbyte": sbyte_list(mode, len(miso)),
                "pins": {"post-stop": {"oe": 0, "raw": "11111111", "run": 0, "alert": 0, "hrdy": 1}},
            },
            "timeout_s": timeout_s}


def build_all(out):
    specs = {}
    for m in (0, 1, 2, 3):
        img = img_raw(m)
        # base 16-byte full-duplex
        items = [{"type": "frame", "op": OP["DISC"], "payload": []},
                 *load_frames(img, TXPAT16, m),
                 {"type": "wait_terminal", "label": "run", "bound": 80000},
                 {"type": "frame", "op": OP["STAT"], "payload": []},
                 {"type": "frame", "op": OP["READRX"], "payload": [0, 16]},
                 {"type": "frame", "op": OP["STOP"], "payload": []},
                 {"type": "pin_probe", "label": "post-stop"}]
        specs[f"s{m+1}-mode{m}-16"] = spec(
            f"s{m+1}-mode{m}-16",
            f"SPI mode {m} (CPOL={m>>1}, CPHA={m&1}): 16-byte full-duplex "
            f"(TXPAT16 out, 0x80..0x8f MISO in) at 1 MHz (20 ticks/bit) via the "
            f"full B16 stack; CS/SCK idle + edge counts checked per byte run.",
            items, m, MISO16, TXPAT16, 1)
        # all-256 both directions
        items = [{"type": "frame", "op": OP["DISC"], "payload": []}]
        for k in range(16):
            items.extend(load_frames(img, list(range(k * 16, k * 16 + 16)), m))
            items.append({"type": "wait_terminal", "label": f"run{k}", "bound": 80000})
            items.append({"type": "frame", "op": OP["READRX"], "payload": [0, 16]})
        items.append({"type": "frame", "op": OP["STOP"], "payload": []})
        items.append({"type": "pin_probe", "label": "post-stop"})
        specs[f"s{m+5}-mode{m}-all256"] = spec(
            f"s{m+5}-mode{m}-all256",
            f"SPI mode {m}: ALL 256 byte values both directions, 16 reprogram "
            f"runs (full B16 load each) x 16-byte windows = 0..255 on MOSI and "
            f"MISO; per-run READRX readback; CS/SCK timing per run.",
            items, m, list(range(256)), list(range(256)), 16, timeout_s=1800)
    for name, s in specs.items():
        (out / f"{name}.json").write_text(json.dumps(s, indent=1))
    return list(specs)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "scenarios"
    names = build_all(out)
    print("wrote", len(names), "scenarios:", names)
