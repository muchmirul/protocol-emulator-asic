#!/usr/bin/env python3
"""G5.01 scenario builder: B17 oracle + frame helpers (verbatim G4.04 build logic; KIND_TERM = B17 reference terminals, verified 15/15 in G4.04 B17 re-verification).

Acceptance (G4.04 card): "Identical hardware revision runs each program;
stop/load/reset transitions establish specified pin states; invalid requests
and interrupted loads recover without unintended execution."
Output: "External-interface reprogramming regression across all baseline
programs." Card body: "Include UART -> SPI -> I2C and reverse transitions.
No direct internal-memory initialization in acceptance runs. Record reset and
program-valid transitions."

Matrix (one sim per scenario; one DUT B16 binary; all loads via G1.03 host
frames; STATUS frames record state/flags transitions; pin probes after every
stop/recover):
  s1  forward sweep     UART TX -> SPI mode0 -> I2C 100k write
  s2  reverse sweep     I2C 100k write -> SPI mode0 -> UART TX
  s3  full baseline     UART TX, UART RX, SPI 0..3, I2C w100, w400, rs,
                        stretch-ok, stretch-TO (FAULT 0x11 -> RECOVER),
                        I2C r100, r400  (13 segments, one sim)
  s4  invalid requests  BAD_CRC, BAD_OPCODE, out-of-order WRITE/ARM/START in
                        EMPTY, BAD_START_KEY; RECOVER clears sticky; valid
                        run then passes; pins released throughout
  s5  interrupted loads partial+reset, partial+STOP (replace), partial+COMMIT
                        (INCOMPLETE 0x07 -> FAULT per B12 -> RECOVER), valid run
  s6  busy-run service  ARM/DISC/STATUS during RUN (BUSY_RUN 0x0B / OK /
                        RUNNING snapshot); run completes reference-exact;
                        SPI then reprograms and runs cleanly

State codes (B16 host): EMPTY=0x1 LOAD=0x2 READY=0x3 START_PENDING=0x4
RUN=0x5 DONE=0x6 STOPPED=0x7 FAULT=0x8.
Flags: bit0 image-valid, bit1 tx-armed, bit2 sticky-host-error, bit3 partial-RX.
Status codes: OK=0x00 BAD_OPCODE=0x01 BAD_LENGTH=0x02 BAD_CRC=0x03
BAD_STATE=0x04 RANGE=0x05 BAD_ARCH=0x06 INCOMPLETE=0x07 IMAGE_CRC=0x08
BAD_ENTRY=0x09 BAD_PIN=0x0A BUSY_RUN=0x0B NOT_ARMED=0x0C BAD_KEY=0x0D
TIMEOUT=0x0E NO_DATA=0x0F.

Reference run ticks (identical DUT + programs, G4.01/02/03 evidence):
  UART TX16 = 29113 (tx=16 rx=0); UART RX16 = 28084 (tx=0 rx=16)
  SPI m0/1/3 = 5049, m2 = 5353 (tx=16 rx=16)
  I2C w100 = 27971, w400 = 8771 (tx=16 rx=16); rs = 3499 (tx=2 rx=0)
  stretch-ok = 1521 (tx=2 rx=0); stretch-to = 100000 fault 0x11 (tx=1 rx=0)
  I2C r100 = 27654, r400 = 8454 (tx=0 rx=16)
  i2cack = 676 (tx=1 rx=0, reason 01); i2cnk = 596 (tx=1 rx=0, reason 02)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOLDS = HERE.parent / "tools" / "goldens"

OP = {"DISC": 0, "STAT": 1, "RECOVER": 2, "BEGIN": 0x10, "WRITE": 0x11,
      "COMMIT": 0x12, "ARM": 0x20, "START": 0x21, "READRX": 0x22, "STOP": 0x7F}
START_KEY = [0xC3, 0x3C]

TXPAT16 = [0x00, 0xFF, 0xA5, 0x5A, 0x0F, 0xF0, 0x81, 0x7E,
           0x3C, 0xC3, 0x55, 0xAA, 0x01, 0xFE, 0x2D, 0xD2]
MISO16 = [0x80 + i for i in range(16)]

ENV_UART_TX = (0x01, 0x00, 0x01, 0x01)
ENV_UART_RX = (0x00, 0x00, 0x00, 0x00)
ENV_SPI = {0: (0x0B, 0x00, 0x0B, 0x0A), 1: (0x0B, 0x00, 0x0B, 0x0A),
           2: (0x0B, 0x00, 0x0B, 0x0B), 3: (0x0B, 0x00, 0x0B, 0x0B)}
ENV_I2C = (0x03, 0x03, 0x02, 0x00)

OD_I2C = 0x03
OD_PP = 0x00

# Reference terminals (label-independent; by kind)
KIND_TERM = {
    "uart_tx16":  {"done": 1, "fault": 0, "ticks": 29113, "tx": 16, "rx": 0, "reason": "01"},
    "uart_rx16":  {"done": 1, "fault": 0, "ticks": 28084, "tx": 0, "rx": 16, "reason": "01"},
    "spi0_16":    {"done": 1, "fault": 0, "ticks": 5049, "tx": 16, "rx": 16, "reason": "01"},
    "spi1_16":    {"done": 1, "fault": 0, "ticks": 5049, "tx": 16, "rx": 16, "reason": "01"},
    "spi2_16":    {"done": 1, "fault": 0, "ticks": 5353, "tx": 16, "rx": 16, "reason": "01"},
    "spi3_16":    {"done": 1, "fault": 0, "ticks": 5049, "tx": 16, "rx": 16, "reason": "01"},
    "i2c_w16_100": {"done": 1, "fault": 0, "ticks": 27971, "tx": 16, "rx": 16, "reason": "01"},
    "i2c_w16_400": {"done": 1, "fault": 0, "ticks": 8771, "tx": 16, "rx": 16, "reason": "01"},
    "i2c_rs":     {"done": 1, "fault": 0, "ticks": 3499, "tx": 2, "rx": 0, "reason": "01"},
    "i2c_stretch_ok": {"done": 1, "fault": 0, "ticks": 1521, "tx": 2, "rx": 0, "reason": "01"},
    "i2c_stretch_to": {"done": 0, "fault": 1, "ticks": 100000, "tx": 1, "rx": 0, "reason": "11"},
    "i2c_r16_100": {"done": 1, "fault": 0, "ticks": 27654, "tx": 0, "rx": 16, "reason": "01"},
    "i2c_r16_400": {"done": 1, "fault": 0, "ticks": 8454, "tx": 0, "rx": 16, "reason": "01"},
    "i2cack":      {"done": 1, "fault": 0, "ticks": 676, "tx": 1, "rx": 0, "reason": "01"},
    "i2cnk":       {"done": 1, "fault": 0, "ticks": 596, "tx": 1, "rx": 0, "reason": "02"},
}
KIND_CAP = {
    "uart_tx16": TXPAT16, "spi0_16": TXPAT16, "spi1_16": TXPAT16,
    "spi2_16": TXPAT16, "spi3_16": TXPAT16,
    "i2c_w16_100": TXPAT16, "i2c_w16_400": TXPAT16,
    "i2c_rs": [0x05, 0xA4], "i2c_stretch_ok": [0x05, 0xA4],
    "i2cack": [0x05], "i2cnk": [0x05],
}
KIND_READS = {
    "uart_rx16": TXPAT16, "spi0_16": MISO16, "spi1_16": MISO16,
    "spi2_16": MISO16, "spi3_16": MISO16,
    "i2c_w16_100": [0x00] * 16, "i2c_w16_400": [0x00] * 16,
    "i2c_r16_100": TXPAT16, "i2c_r16_400": TXPAT16,
}
KIND_ARM = {
    "uart_tx16": (TXPAT16, 16), "uart_rx16": ((), 16),
    "spi0_16": (TXPAT16, 16), "spi1_16": (TXPAT16, 16),
    "spi2_16": (TXPAT16, 16), "spi3_16": (TXPAT16, 16),
    "i2c_w16_100": (TXPAT16, 16), "i2c_w16_400": (TXPAT16, 16),
    "i2c_rs": ([0x05, 0xA4], 0), "i2c_stretch_ok": ([0x05, 0xA4], 0),
    "i2c_stretch_to": ([0x05, 0xA4], 0),
    "i2cack": ([0x05], 0), "i2cnk": ([0x05], 0),
    "i2c_r16_100": ((), 16), "i2c_r16_400": ((), 16),
}


def img_bytes(name, fmt):
    p = GOLDS / name
    if fmt == "img":
        b = (p / "img.img").read_bytes()
        assert b[0] == 1, f"{name}: bad image v1 header"
        return b[7:]
    b = (p / "image.bin").read_bytes()
    if len(b) == 7 + 16 * b[1] and b[0] == 1:
        return b[7:]
    return b


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def F(op, payload=b""):
    return {"type": "frame", "op": op, "payload": list(payload)}


def begin_payload(img, env):
    allow, od, oe, val = env
    crc = crc16(img)
    return [0x28, 0xC1, 1, len(img) & 0xFF, (len(img) >> 8) & 0xFF,
            0x00, 0x00, crc & 0xFF, crc >> 8, allow, od, oe, val]


class B:
    """Item builder with frame-index tracking."""

    def __init__(self):
        self.items = []
        self.nframes = 0
        self.status_frames = {}   # frame idx -> {"state": s, "flags": f}
        self.frames_exp = {}      # frame idx -> expected status byte

    def add(self, item):
        self.items.append(item)
        if item["type"] == "frame":
            self.nframes += 1
        return item

    def frame(self, op, payload=b"", expect=None):
        it = self.add(F(op, payload))
        if expect is not None:
            self.frames_exp[self.nframes - 1] = expect
        return self.nframes - 1

    def status(self, state=None, flags=None):
        idx = self.frame(OP["STAT"], b"")
        if state is not None:
            self.status_frames[idx] = {"state": state, "flags": flags}
        return idx

    def load(self, img, env, tx_bytes=(), rx_cap=16, partial=None,
             arm=True, start=None):
        """BEGIN + WRITEs [+ COMMIT + ARM + START]. start=None -> no START
        frame; start='badkey' -> START with [0,0]; start='ok' -> real key."""
        self.frame(OP["BEGIN"], begin_payload(img, env))
        off = 0
        while off < len(img):
            ch = img[off:off + 16]
            self.frame(OP["WRITE"], [off & 0xFF, (off >> 8) & 0xFF, *ch])
            off += len(ch)
            if partial is not None and off >= partial:
                return
        self.frame(OP["COMMIT"])
        if arm:
            self.frame(OP["ARM"], [len(tx_bytes), rx_cap, *tx_bytes])
        if start == "ok":
            self.frame(OP["START"], START_KEY)
        elif start == "badkey":
            self.frame(OP["START"], [0x00, 0x00], expect=0x0D)

    def seg(self, prefix, img, env, peer, kind, od, bound=80000):
        """pinmode -> peer_on -> full load+run -> wait -> [READRX] ->
        peer_off -> STOP -> probe -> STATUS(STOPPED)."""
        txb, rxc = KIND_ARM[kind]
        self.add({"type": "pinmode", "od": od})
        self.add({"type": "peer_on", "peer": peer})
        self.load(img, env, tx_bytes=txb, rx_cap=rxc, start="ok")
        self.add({"type": "wait_terminal", "label": f"run_{prefix}", "bound": bound})
        if kind in KIND_READS:
            self.frame(OP["READRX"], [0, len(KIND_READS[kind])])
        self.add({"type": "peer_off", "peer": peer})
        self.frame(OP["STOP"])
        self.add({"type": "pin_probe", "label": f"p_{prefix}"})
        self.status(state=0x7, flags=0x00)


def build_all(out):
    specs = {}
    TX = img_bytes("uart_tx", "bin")
    RX = img_bytes("uart_rx", "bin")
    spi0 = img_bytes("spi_mode0", "img")
    spi1 = img_bytes("spi_mode1", "img")
    spi2 = img_bytes("spi_mode2", "img")
    spi3 = img_bytes("spi_mode3", "img")
    i2cw = img_bytes("i2c100w", "img")
    i2c400w = img_bytes("i2c400w", "img")
    i2crs = img_bytes("i2crs", "img")
    i2cst = img_bytes("i2cstretch", "img")
    i2cnack = img_bytes("i2cnackack", "img")
    i2c100r = img_bytes("i2c100r", "img")
    i2c400r = img_bytes("i2c400r", "img")

    # ---------------- s1: UART -> SPI -> I2C forward sweep ----------------
    b = B()
    b.frame(OP["DISC"])
    b.status(state=0x1, flags=0x00)
    b.seg("uart", TX, ENV_UART_TX, "uart_tx", "uart_tx16", OD_PP)
    b.seg("spi0", spi0, ENV_SPI[0], "spi0", "spi0_16", OD_PP)
    b.seg("i2c", i2cw, ENV_I2C, "i2c", "i2c_w16_100", OD_I2C)
    specs["s1-forward-sweep"] = {
        "name": "s1-forward-sweep",
        "desc": "UART TX -> SPI mode0 -> I2C 100k write on one DUT (B16); pin "
                "release + STATUS state/flags recorded at every transition",
        "items": b.items,
        "peers": [
            {"type": "tx_capture", "pin": 0, "count": 16, "label": "uart_tx"},
            {"type": "spi_slave", "mode": 0, "miso": MISO16, "label": "spi0"},
            {"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c"}],
        "expect": {"status_frames": b.status_frames,
                   "segments": [
                       {"label": "run_uart", "peer": "uart_tx", "kind": "uart_tx16"},
                       {"label": "run_spi0", "peer": "spi0", "kind": "spi0_16"},
                       {"label": "run_i2c", "peer": "i2c", "kind": "i2c_w16_100"}]},
        "timeout_s": 900}

    # ---------------- s2: I2C -> SPI -> UART reverse sweep ----------------
    b = B()
    b.frame(OP["DISC"])
    b.status(state=0x1, flags=0x00)
    b.seg("i2c", i2cw, ENV_I2C, "i2c", "i2c_w16_100", OD_I2C)
    b.seg("spi0", spi0, ENV_SPI[0], "spi0", "spi0_16", OD_PP)
    b.seg("uart", TX, ENV_UART_TX, "uart_tx", "uart_tx16", OD_PP)
    specs["s2-reverse-sweep"] = {
        "name": "s2-reverse-sweep",
        "desc": "I2C 100k write -> SPI mode0 -> UART TX on one DUT (reverse of s1)",
        "items": b.items,
        "peers": [
            {"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c"},
            {"type": "spi_slave", "mode": 0, "miso": MISO16, "label": "spi0"},
            {"type": "tx_capture", "pin": 0, "count": 16, "label": "uart_tx"}],
        "expect": {"status_frames": b.status_frames,
                   "segments": [
                       {"label": "run_i2c", "peer": "i2c", "kind": "i2c_w16_100"},
                       {"label": "run_spi0", "peer": "spi0", "kind": "spi0_16"},
                       {"label": "run_uart", "peer": "uart_tx", "kind": "uart_tx16"}]},
        "timeout_s": 900}

    # ---------------- s3: full baseline regression, one sim ----------------
    b = B()
    b.frame(OP["DISC"])
    b.status(state=0x1, flags=0x00)
    b.seg("uart_tx", TX, ENV_UART_TX, "uart_tx", "uart_tx16", OD_PP)
    b.seg("uart_rx", RX, ENV_UART_RX, "uart_rx", "uart_rx16", OD_PP)
    b.seg("spi0", spi0, ENV_SPI[0], "spi0", "spi0_16", OD_PP)
    b.seg("spi1", spi1, ENV_SPI[1], "spi1", "spi1_16", OD_PP)
    b.seg("spi2", spi2, ENV_SPI[2], "spi2", "spi2_16", OD_PP)
    b.seg("spi3", spi3, ENV_SPI[3], "spi3", "spi3_16", OD_PP)
    b.seg("i2c_w100", i2cw, ENV_I2C, "i2c_w100", "i2c_w16_100", OD_I2C)
    b.seg("i2c_w400", i2c400w, ENV_I2C, "i2c_w400", "i2c_w16_400", OD_I2C)
    b.seg("i2c_rs", i2crs, ENV_I2C, "i2c_rs", "i2c_rs", OD_I2C)
    b.seg("i2c_st", i2cst, ENV_I2C, "i2c_st", "i2c_stretch_ok", OD_I2C)
    b.add({"type": "pinmode", "od": OD_I2C})
    b.add({"type": "peer_on", "peer": "i2c_sto"})
    b.load(i2cst, ENV_I2C, tx_bytes=[0x05, 0xA4], rx_cap=0, start="ok")
    b.add({"type": "wait_terminal", "label": "run_i2c_sto", "bound": 110000})
    b.add({"type": "peer_off", "peer": "i2c_sto"})
    b.add({"type": "pin_probe", "label": "p_sto_fault"})
    b.frame(OP["RECOVER"])
    b.add({"type": "pin_probe", "label": "p_sto_recover"})
    b.status(state=0x1, flags=0x00)
    b.seg("i2cack", i2cnack, ENV_I2C, "i2cack", "i2cack", OD_I2C)
    b.seg("i2cnk", i2cnack, ENV_I2C, "i2cnk", "i2cnk", OD_I2C)
    b.seg("i2c_r100", i2c100r, ENV_I2C, "i2c_r100", "i2c_r16_100", OD_I2C)
    b.seg("i2c_r400", i2c400r, ENV_I2C, "i2c_r400", "i2c_r16_400", OD_I2C)
    specs["s3-full-baseline"] = {
        "name": "s3-full-baseline",
        "desc": "All 15 baseline programs (G4.01/02/03, incl. G4.03 i2cack/"
                "i2cnk) in one sim on one DUT; stretch-to fault (0x11) -> "
                "RECOVER mid-sweep; STATUS + pin probe at every transition",
        "items": b.items,
        "peers": [
            {"type": "tx_capture", "pin": 0, "count": 16, "label": "uart_tx"},
            {"type": "rx_drive", "pin": 0, "data": TXPAT16, "label": "uart_rx",
             "gap": 0, "bit": 174, "start_delay": 300},
            {"type": "spi_slave", "mode": 0, "miso": MISO16, "label": "spi0"},
            {"type": "spi_slave", "mode": 1, "miso": MISO16, "label": "spi1"},
            {"type": "spi_slave", "mode": 2, "miso": MISO16, "label": "spi2"},
            {"type": "spi_slave", "mode": 3, "miso": MISO16, "label": "spi3"},
            {"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c_w100"},
            {"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c_w400"},
            {"type": "i2c_target", "mode": "write", "resp": [0, 0], "label": "i2c_rs"},
            {"type": "i2c_target", "mode": "write", "resp": [0, 0],
             "stretch_byte": 0, "stretch_ticks": 500, "label": "i2c_st"},
            {"type": "i2c_target", "mode": "write", "resp": [0, 0],
             "stretch_byte": 0, "stretch_ticks": 200000, "label": "i2c_sto"},
            {"type": "i2c_target", "mode": "write", "resp": [0], "label": "i2cack"},
            {"type": "i2c_target", "mode": "write", "resp": [1], "label": "i2cnk"},
            {"type": "i2c_target", "mode": "read", "data": TXPAT16, "label": "i2c_r100"},
            {"type": "i2c_target", "mode": "read", "data": TXPAT16, "label": "i2c_r400"}],
        "expect": {"pins": {"p_sto_fault": {"alert": 1}}, "status_frames": b.status_frames,
                   "segments": [
                       {"label": "run_uart_tx", "peer": "uart_tx", "kind": "uart_tx16"},
                       {"label": "run_uart_rx", "peer": "uart_rx", "kind": "uart_rx16"},
                       {"label": "run_spi0", "peer": "spi0", "kind": "spi0_16"},
                       {"label": "run_spi1", "peer": "spi1", "kind": "spi1_16"},
                       {"label": "run_spi2", "peer": "spi2", "kind": "spi2_16"},
                       {"label": "run_spi3", "peer": "spi3", "kind": "spi3_16"},
                       {"label": "run_i2c_w100", "peer": "i2c_w100", "kind": "i2c_w16_100"},
                       {"label": "run_i2c_w400", "peer": "i2c_w400", "kind": "i2c_w16_400"},
                       {"label": "run_i2c_rs", "peer": "i2c_rs", "kind": "i2c_rs"},
                       {"label": "run_i2c_st", "peer": "i2c_st", "kind": "i2c_stretch_ok"},
                       {"label": "run_i2c_sto", "peer": "i2c_sto", "kind": "i2c_stretch_to"},
                       {"label": "run_i2cack", "peer": "i2cack", "kind": "i2cack"},
                       {"label": "run_i2cnk", "peer": "i2cnk", "kind": "i2cnk"},
                       {"label": "run_i2c_r100", "peer": "i2c_r100", "kind": "i2c_r16_100"},
                       {"label": "run_i2c_r400", "peer": "i2c_r400", "kind": "i2c_r16_400"}]},
        "timeout_s": 2400}

    # ---------------- s4: invalid requests recover ----------------
    b = B()
    b.frame(OP["DISC"])
    b.status(state=0x1, flags=0x00)
    bad = b.frame(OP["BEGIN"], begin_payload(TX, ENV_UART_TX))
    b.items[-1]["corrupt_crc"] = True
    b.frames_exp[bad] = 0x03
    b.add({"type": "pin_probe", "label": "p_badcrc"})
    b.status(state=0x1, flags=0x04)       # sticky host error present
    b.frame(0x55, b"", expect=0x01)       # BAD_OPCODE
    b.frame(OP["WRITE"], [0x00, 0x00, *([0] * 15)], expect=0x04)  # WRITE in EMPTY
    b.frame(OP["ARM"], [0, 0], expect=0x04)                    # ARM in EMPTY
    b.frame(OP["START"], START_KEY, expect=0x04)               # START in EMPTY
    b.add({"type": "pin_probe", "label": "p_ooo"})
    b.frame(OP["RECOVER"])
    b.add({"type": "pin_probe", "label": "p_recover"})
    b.status(state=0x1, flags=0x00)
    b.load(TX, ENV_UART_TX, tx_bytes=TXPAT16, rx_cap=16, arm=True, start=None)
    b.frame(OP["START"], [0xC3, 0x3D], expect=0x0D)  # BAD_KEY
    b.status(state=0x3, flags=0x07)       # READY, valid + armed + sticky error
    b.frame(OP["RECOVER"])
    b.status(state=0x1, flags=0x00)
    b.load(TX, ENV_UART_TX, tx_bytes=TXPAT16, rx_cap=16, arm=True, start=None)
    b.add({"type": "pinmode", "od": OD_PP})
    b.add({"type": "peer_on", "peer": "uart_tx"})
    b.frame(OP["START"], START_KEY)
    b.status(state=0x5, flags=0x01)       # RUN, image-valid; arm consumed
    b.add({"type": "wait_terminal", "label": "run_valid", "bound": 80000})
    b.add({"type": "peer_off", "peer": "uart_tx"})
    b.frame(OP["STOP"])
    b.add({"type": "pin_probe", "label": "p_final"})
    b.status(state=0x7, flags=0x00)
    specs["s4-invalid-requests"] = {
        "name": "s4-invalid-requests",
        "desc": "invalid requests (bad CRC, bad op, out-of-state, bad key) + "
                "RECOVER + clean re-load/run on one DUT (B16)",
        "items": b.items,
        "peers": [{"type": "tx_capture", "pin": 0, "count": 16, "label": "uart_tx"}],
        "expect": {"pins": {"p_badcrc": {"alert": 1}, "p_ooo": {"alert": 1}}, "frames": b.frames_exp, "status_frames": b.status_frames,
                   "segments": [
                       {"label": "run_valid", "peer": "uart_tx", "kind": "uart_tx16"}]}}

    # ---------------- s5: interrupted loads recover ----------------
    b = B()
    b.frame(OP["DISC"])
    b.status(state=0x1, flags=0x00)
    # Reset discards an in-flight I2C load before any COMMIT/START.
    b.load(i2cw, ENV_I2C, partial=32)
    b.add({"type": "reset_mid", "label": "load_reset", "ticks": 8})
    b.add({"type": "pin_probe", "label": "p_reset"})
    b.status(state=0x1, flags=0x00)
    # ep1: partial load + STOP (interrupted)
    b.load(TX, ENV_UART_TX, partial=32)
    b.frame(OP["STOP"])
    b.add({"type": "pin_probe", "label": "p_ep1"})
    b.status(state=0x7, flags=0x00)       # STOPPED
    # ep2: partial load + COMMIT -> INCOMPLETE 0x07 -> FAULT (B12)
    b.load(TX, ENV_UART_TX, partial=32)
    b.frame(OP["COMMIT"], expect=0x07)
    b.add({"type": "pin_probe", "label": "p_ep2"})
    b.status(state=0x8, flags=0x04)       # FAULT, sticky
    b.frame(OP["RECOVER"])
    b.add({"type": "pin_probe", "label": "p_rec"})
    b.status(state=0x1, flags=0x00)
    # ep3: full valid I2C run
    b.seg("i2c", i2cw, ENV_I2C, "i2c", "i2c_w16_100", OD_I2C)
    specs["s5-interrupted-loads"] = {
        "name": "s5-interrupted-loads",
        "desc": "Partial I2C load + reset -> EMPTY with released pins. "
                "Interrupted load 1: partial + STOP -> STOPPED (replace allowed). "
                "Interrupted load 2: partial + COMMIT -> INCOMPLETE 0x07 traps "
                "FAULT (B12) -> RECOVER -> EMPTY. Full valid I2C run then passes "
                "(no unintended execution from the interrupted loads).",
        "items": b.items,
        "peers": [{"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c"}],
        "expect": {"pins": {"p_ep2": {"alert": 1}}, "frames": b.frames_exp, "status_frames": b.status_frames,
                   "segments": [
                       {"label": "run_i2c", "peer": "i2c", "kind": "i2c_w16_100"}]},
        "timeout_s": 1200}

    # ---------------- s6: BUSY_RUN service during RUN ----------------
    b = B()
    b.frame(OP["DISC"])
    b.status(state=0x1, flags=0x00)
    b.add({"type": "pinmode", "od": OD_I2C})
    b.add({"type": "peer_on", "peer": "i2c"})
    b.load(i2cw, ENV_I2C, tx_bytes=TXPAT16, rx_cap=16, start="ok")
    b.add({"type": "wait_running", "label": "wr1", "bound": 5000})
    b.frame(OP["ARM"], [0, 0], expect=0x0B)    # BUSY_RUN
    b.frame(OP["DISC"])                        # OK during RUN
    b.status(state=0x5, flags=0x05)            # RUNNING, valid + sticky BUSY_RUN
    b.add({"type": "wait_terminal", "label": "run_i2c", "bound": 80000})
    b.add({"type": "peer_off", "peer": "i2c"})
    b.frame(OP["STOP"])
    b.frame(OP["READRX"], [0, 16])
    b.add({"type": "pin_probe", "label": "p_i2c"})
    b.status(state=0x7, flags=0x00)
    b.seg("spi0", spi0, ENV_SPI[0], "spi0", "spi0_16", OD_PP)
    specs["s6-busy-run"] = {
        "name": "s6-busy-run",
        "desc": "During a 27971-tick I2C run: ARM -> BUSY_RUN 0x0B, DISC -> OK, "
                "STATUS -> RUNNING snapshot; run completes reference-exact "
                "(27971, 16 CAP); SPI then reprograms and runs cleanly (no "
                "unintended execution).",
        "items": b.items,
        "peers": [
            {"type": "i2c_target", "mode": "write", "resp": [0] * 16, "label": "i2c"},
            {"type": "spi_slave", "mode": 0, "miso": MISO16, "label": "spi0"}],
        "expect": {"frames": b.frames_exp, "status_frames": b.status_frames,
                   "segments": [
                       {"label": "run_i2c", "peer": "i2c", "kind": "i2c_w16_100"},
                       {"label": "run_spi0", "peer": "spi0", "kind": "spi0_16"}]},
        "timeout_s": 1200}

    for name, sp in specs.items():
        (out / f"{name}.json").write_text(json.dumps(sp, indent=1))
    return list(specs)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "scenarios"
    out.mkdir(parents=True, exist_ok=True)
    names = build_all(out)
    print("wrote", len(names), "scenarios:", names)
