#!/usr/bin/env python3
"""G3.05 end-to-end scenario spec builder.

Emits scenarios/s01..s10 JSON specs consumed by gen_tb_e2e.py (items) and
check_e2e.py (expect). Frame building reuses the G3.03 load_frames pattern
(evidence/G3/g303-2026-11-12/common/build_cases.py): BEGIN -> WRITE* ->
COMMIT -> ARM -> START, CRC16-CCITT (init FFFF, poly 1021, MSB-first).

Images (row sections only, transported via WRITE_IMAGE; envelope fields ride
in BEGIN_IMAGE):
  images/nop-end.rows.bin        32 B  (G3.03 golden nop-end, 2 rows)
  images/uart16-c128.rows.hex    256 B (G2.04-verified C128 16-byte UART TX
                                        program, 16 rows, entry 0; MSB-first
                                        8N1 at 174-tick bit, period 1816)
  images/txempty.img             16 B  (assembled with tools/assembler.py:
                                        1 row, SCALAR TX_REQ, next=alt=0)
TX bytes enter ONLY through ARM_DATA (no-backdoor constraint).

EXPECT shape (checked by check_e2e.py):
  frames: list aligned to emitted FRAME lines (in order). Each entry:
      {"status": int, "len": int,
       "result_fields": {field: int | [lo,hi]}}   # decoded STAT/DISC fields
  frame_overrides: {index: {status,len,...}}      # patch a single frame
  terminal: {done,fault,reason,ticks,tx,rx}
  pins: {label: {oe,val,raw,run,alert,hrdy,rval}}  # z in raw treated as 1
  uart: {n,bytes,anchor,bit,period,tol}
  runstarts: int
Volatile snapshot fields (run_ticks, core_tx_count) are given as [lo,hi].
"""
import json
from pathlib import Path

EV = Path(__file__).resolve().parent.parent
IMG = EV / "images"
OUT = EV / "scenarios"

OP = dict(DISC=0x00, STAT=0x01, RECOV=0x02, BEGIN=0x10, WRITE=0x11, COMMIT=0x12,
          ARM=0x20, START=0x21, READRX=0x22, STOP=0x7F)
START_KEY = [0xC3, 0x3C]
BAD_KEY = [0xC3, 0x3D]
TXPAT = [0x00, 0xFF, 0xA5, 0x5A, 0x0F, 0xF0, 0x81, 0x7E,
         0x3C, 0xC3, 0x55, 0xAA, 0x01, 0xFE, 0x2D, 0xD2]
# G3.03-verified DISC result (23 bytes, little-endian field order)
DISC_RESULT = "0128c101000110101800d0310180841e00f05500000100"

# Calibration constants (exact, deterministic; pinned by probe runs and
# cross-checked against the G3.03 C128 tick model (19 running ticks per
# scalar action) and the G2.04-verified byte period of 1816). None = unpinned
# (checker skips that field).
CAL = {
    # run_ticks at DONE for the 16-byte C128 UART program. Model cross-check:
    # run start -> ROUTE -> LSET -> 16 byte loops (period 1816, G2.04-verified)
    # -> LSET -> END, with 19 ticks per scalar action (G3.03 C128 tick model).
    "rt_uart16": 29113,
    # run_ticks at the TX-EMPTY fault: row 0 (TX_REQ scalar) fires at 18,
    # fault latched on the same edge; tap reads 19.
    "rt_txempty": 19,
    # LINKBLOCK after exactly 65536 no-progress edges (G1.03 contract).
    "s10_wt": [65536, 65536]
}


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def img_bytes(name):
    if name.endswith(".hex"):
        return bytes(int(x, 16) for x in (IMG / name).read_text().split())
    b = (IMG / name).read_bytes()
    if len(b) == 7 + 16 * b[1] and b[0] == 1:  # image v1 -> row section
        return b[7:]
    return b


def begin_payload(img):
    crc = crc16(img)
    return [0x28, 0xC1, 1,
            len(img) & 0xFF, (len(img) >> 8) & 0xFF,
            0x00, 0x00,                      # entry_row 0
            crc & 0xFF, crc >> 8,
            0x01, 0x00, 0x01, 0x01]          # UART TX baseline masks (G1.03 s5)


def load_frames(img, tx_bytes, rx_cap=16):
    """BEGIN + WRITE* + COMMIT + ARM + START items (G3.03 pattern)."""
    items = [{"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(img)}]
    off = 0
    while off < len(img):
        ch = img[off:off + 16]
        items.append({"type": "frame", "op": OP["WRITE"],
                      "payload": [off & 0xFF, (off >> 8) & 0xFF, *ch]})
        off += len(ch)
    items.append({"type": "frame", "op": OP["COMMIT"], "payload": []})
    items.append({"type": "frame", "op": OP["ARM"],
                  "payload": [len(tx_bytes), rx_cap, *tx_bytes]})
    items.append({"type": "frame", "op": OP["START"], "payload": START_KEY})
    return items


def stat_fields(state, rt=None, iv=0, armed=0, sticky=0, partial=0, reason=0,
                sticky_reason=0, dlen=0, acc=0, atx=0, ctx=0, arx=0, rx=0):
    """Expected decoded STAT fields. None values are omitted (unchecked).
    Volatile fields are passed as [lo,hi]."""
    d = {"state": state, "iv": iv, "armed": armed, "sticky": sticky,
         "partial": partial, "reason": reason, "sticky_reason": sticky_reason,
         "dlen": dlen, "acc": acc, "atx": atx, "ctx": ctx, "arx": arx, "rx": rx}
    if rt is not None:
        d["rt"] = rt
    return {k: v for k, v in d.items() if v is not None}


def ok(n=0):
    return {"status": 0, "len": n}


def save(name, items, expect, desc):
    nframes = sum(1 for it in items if it["type"] in ("frame", "raw"))
    assert len(expect.get("frames", [])) == nframes, (
        f"{name}: expect.frames has {len(expect.get('frames', []))} but "
        f"items emit {nframes} frames")
    spec = {"name": name, "desc": desc, "items": items, "expect": expect}
    (OUT / f"{name}.json").write_text(json.dumps(spec, indent=1) + "\n")
    return name

def main():
    nop = img_bytes("nop-end.rows.bin")
    uart16 = img_bytes("uart16-c128.rows.hex")
    txempty = img_bytes("txempty.img")
    assert len(nop) == 32 and len(uart16) == 256 and len(txempty) == 16
    # corrupted WRITE frame (S3): off=0, 16 x 0x00 payload, CRC_LO flipped
    raw = bytes([OP["WRITE"], 0x12, 0x00, 0x00]) + bytes(16)
    c = crc16(raw)
    bad_crc = raw + bytes([(c & 0xFF) ^ 0x01, c >> 8])
    disc = lambda: ok(23) | {"result": DISC_RESULT}
    # NOTE (verified from DUT source, lines 524-527): ANY non-OK command
    # status latches sticky=1 (sticky_reason = first non-OK status), and
    # BEGIN/WRITE/COMMIT/ARM/START all fail with 0x04 BAD_STATE while sticky
    # is set. RECOVER (or STOP/reset) clears sticky. Error scenarios therefore
    # follow: trigger error -> STAT (state unchanged + sticky visible) ->
    # RECOVER -> clean re-run completes.

    # --------------------------------------------------------------- S1
    save("s01-reset-disc-stat",
         [{"type": "pin_probe", "label": "post-reset"},
          {"type": "frame", "op": OP["DISC"], "payload": []},
          {"type": "frame", "op": OP["STAT"], "payload": []}],
         {"frames": [disc(),
                     ok(16) | {"result_fields": stat_fields(1)}],
          "pins": {"post-reset": {"oe": "00", "val": "00", "raw": "11111111",
                                  "run": 0, "alert": 0, "hrdy": 1, "rval": 0}},
          "runstarts": 0},
         "reset release: pins released (OE=0, pullup High), host ready; "
         "DISCOVER -> OK + constants; STATUS -> EMPTY")

    # --------------------------------------------------------------- S2
    it = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    it += load_frames(uart16, TXPAT)          # 20 frames: idx 1..20
    it += [{"type": "wait_terminal", "label": "run", "bound": 80000},
           {"type": "pin_probe", "label": "post-done"},
           {"type": "frame", "op": OP["STAT"], "payload": []},   # idx 20
           {"type": "frame", "op": OP["READRX"], "payload": [0, 1]},  # idx 21
           {"type": "frame", "op": OP["STOP"], "payload": []},    # idx 22
           {"type": "pin_probe", "label": "post-stop"}]
    fr = [disc()] + [ok(0)] * 20
    fr.append(ok(16) | {"result_fields": stat_fields(
        6, iv=1, arx=16, ctx=16, atx=16, acc=256, dlen=256, reason=1)})
    fr.append(ok(0) | {"status": 0x0F})
    fr.append(ok(0))
    save("s02-golden-flow", it,
         {"frames": fr,
          "terminal": {"done": 1, "fault": 0, "reason": 1,
                       "ticks": CAL["rt_uart16"], "tx": 16, "rx": 0},
          "pins": {"post-done": {"oe": "00", "raw": "11111111", "run": 0},
                   "post-stop": {"oe": "00", "raw": "11111111", "run": 0}},
          "uart": {"n": 16, "bytes": TXPAT, "anchor": "first",
                   "bit": 174, "period": 1816, "tol": 4},
          "runstarts": 1},
         "golden flow: DISC -> BEGIN -> WRITE*16 -> COMMIT -> ARM(16B) -> "
         "START -> 16-byte UART TX on pin0 -> DONE -> STAT -> READ_RX "
         "NO_DATA -> STOP")

    # --------------------------------------------------------------- S3
    it = [{"type": "frame", "op": OP["DISC"], "payload": []},
          {"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(nop)},
          {"type": "raw", "hex": bad_crc.hex()},
          {"type": "frame", "op": OP["STAT"], "payload": []},
          {"type": "frame", "op": OP["RECOV"], "payload": []},
          {"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(nop)},
          {"type": "frame", "op": OP["WRITE"], "payload": [0, 0, *nop[0:16]]},
          {"type": "frame", "op": OP["WRITE"], "payload": [0x10, 0, *nop[16:32]]},
          {"type": "frame", "op": OP["COMMIT"], "payload": []},
          {"type": "frame", "op": OP["ARM"], "payload": [0, 16]},
          {"type": "frame", "op": OP["START"], "payload": START_KEY},
          {"type": "wait_terminal", "label": "run", "bound": 2000}]
    fr = [disc(), ok(0), ok(0) | {"status": 0x03},
          ok(16) | {"result_fields": stat_fields(
              2, dlen=32, sticky=1, sticky_reason=0x03)},
          ok(0), ok(0), ok(0), ok(0), ok(0), ok(0), ok(0)]
    save("s03-bad-crc-retry", it,
         {"frames": fr,
          "terminal": {"done": 1, "fault": 0, "reason": 1,
                       "ticks": 38, "tx": 0, "rx": 0},
          "runstarts": 1},
         "corrupted WRITE_IMAGE -> 0x03 BAD_CRC: state unchanged (LOAD, "
         "accepted=0), sticky latched; after RECOVER the full flow retries "
         "and completes (nop-end, 38 ticks)")

    # --------------------------------------------------------------- S4
    it = [{"type": "frame", "op": OP["DISC"], "payload": []},
          {"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(nop)},
          {"type": "frame", "op": OP["WRITE"], "payload": [0, 0, *nop[0:16]]},
          {"type": "frame", "op": OP["START"], "payload": START_KEY},
          {"type": "frame", "op": OP["STAT"], "payload": []},
          {"type": "frame", "op": OP["RECOV"], "payload": []},
          {"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(nop)},
          {"type": "frame", "op": OP["WRITE"], "payload": [0, 0, *nop[0:16]]},
          {"type": "frame", "op": OP["COMMIT"], "payload": []},
          {"type": "frame", "op": OP["STAT"], "payload": []},
          {"type": "frame", "op": OP["RECOV"], "payload": []},
          {"type": "frame", "op": OP["STAT"], "payload": []},
          {"type": "pin_probe", "label": "end"}]
    fr = [disc(), ok(0), ok(0),
          ok(0) | {"status": 0x04},
          ok(16) | {"result_fields": stat_fields(
              2, dlen=32, acc=16, sticky=1, sticky_reason=0x04)},
          ok(0), ok(0), ok(0),
          ok(0) | {"status": 0x07},
          ok(16) | {"result_fields": stat_fields(
              8, acc=16, sticky=1, sticky_reason=0x07)},
          ok(0),
          ok(16) | {"result_fields": stat_fields(
              1, sticky_reason=0x07)}]
    save("s04-incomplete-cannot-start", it,
         {"frames": fr,
          "pins": {"end": {"oe": "00", "raw": "11111111", "run": 0,
                           "alert": 0}},
          "runstarts": 0},
         "phase A: START in LOAD (16/32 accepted) -> 0x04 BAD_STATE, no "
         "execution, sticky latched; RECOVER. phase B: fresh BEGIN + WRITE, "
         "COMMIT with 16/32 accepted -> 0x07 INCOMPLETE traps FAULT "
         "(sticky 0x07); RECOVER -> EMPTY")

    # --------------------------------------------------------------- S5
    it = [{"type": "frame", "op": OP["DISC"], "payload": []},
          {"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(nop)},
          {"type": "frame", "op": OP["WRITE"], "payload": [0, 0, *nop[0:16]]},
          {"type": "frame", "op": OP["WRITE"], "payload": [0x10, 0, *nop[16:32]]},
          {"type": "frame", "op": OP["COMMIT"], "payload": []},
          {"type": "frame", "op": OP["ARM"], "payload": [0, 16]},
          {"type": "frame", "op": OP["START"], "payload": BAD_KEY},
          {"type": "frame", "op": OP["STAT"], "payload": []},
          {"type": "frame", "op": OP["RECOV"], "payload": []},
          {"type": "frame", "op": OP["BEGIN"], "payload": begin_payload(nop)},
          {"type": "frame", "op": OP["WRITE"], "payload": [0, 0, *nop[0:16]]},
          {"type": "frame", "op": OP["WRITE"], "payload": [0x10, 0, *nop[16:32]]},
          {"type": "frame", "op": OP["COMMIT"], "payload": []},
          {"type": "frame", "op": OP["ARM"], "payload": [0, 16]},
          {"type": "frame", "op": OP["START"], "payload": START_KEY},
          {"type": "wait_terminal", "label": "run", "bound": 2000}]
    fr = [disc(), ok(0), ok(0), ok(0), ok(0), ok(0),
          ok(0) | {"status": 0x0D},
          ok(16) | {"result_fields": stat_fields(
              3, iv=1, armed=1, dlen=32, acc=32, arx=16,
              sticky=1, sticky_reason=0x0D)},
          ok(0), ok(0), ok(0), ok(0), ok(0), ok(0), ok(0)]
    save("s05-wrong-start-key", it,
         {"frames": fr,
          "terminal": {"done": 1, "fault": 0, "reason": 1,
                       "ticks": 38, "tx": 0, "rx": 0},
          "runstarts": 1},
         "START with wrong key [C3 3D] -> 0x0D BAD_KEY: state unchanged "
         "(READY, armed, iv=1), sticky latched; after RECOVER the flow "
         "retries with the correct key and completes (nop-end, 38 ticks)")

    # --------------------------------------------------------------- S6
    it = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    it += load_frames(uart16, TXPAT)          # idx 1..20
    it += [{"type": "wait_running", "label": "runstart", "bound": 5000},
           {"type": "frame", "op": OP["WRITE"],
            "payload": [0, 0, *uart16[0:16]]},  # idx 21 -> 0x0B
           {"type": "frame", "op": OP["DISC"], "payload": []},     # idx 22
           {"type": "frame", "op": OP["STAT"], "payload": []},     # idx 23
           {"type": "wait_terminal", "label": "run", "bound": 80000},
           {"type": "frame", "op": OP["STOP"], "payload": []},     # idx 24
           {"type": "pin_probe", "label": "post-stop"}]
    fr = [disc()] + [ok(0)] * 20
    fr.append(ok(0) | {"status": 0x0B})
    fr.append(disc())
    fr.append(ok(16) | {"result_fields": stat_fields(
        5, iv=1, arx=16, atx=16, acc=256, dlen=256, ctx=[0, 16],
        sticky=1, sticky_reason=0x0B)})
    fr.append(ok(0))
    save("s06-busy-run", it,
         {"frames": fr,
          "terminal": {"done": 1, "fault": 0, "reason": 1,
                       "ticks": CAL["rt_uart16"], "tx": 16, "rx": 0},
          "pins": {"post-stop": {"oe": "00", "raw": "11111111", "run": 0}},
          "uart": {"n": 16, "bytes": TXPAT, "anchor": "first",
                   "bit": 174, "period": 1816, "tol": 4},
          "runstarts": 1},
         "WRITE_IMAGE during RUN -> 0x0B BUSY_RUN (sticky latched); "
         "DISCOVER and STATUS stay allowed mid-run; run still completes "
         "with the full 16-byte UART TX; STOP releases pins")

    # --------------------------------------------------------------- S7
    it = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    it += load_frames(uart16, TXPAT)          # idx 1..20
    it += [{"type": "wait_running", "label": "runstart", "bound": 5000},
           {"type": "reset_assert", "cycles": 8},
           {"type": "pin_probe", "label": "mid-reset"},
           {"type": "reset_release", "cycles": 8},
           {"type": "frame", "op": OP["DISC"], "payload": []},     # idx 21
           {"type": "frame", "op": OP["STAT"], "payload": []},     # idx 22
           ]
    it += load_frames(uart16, TXPAT)          # idx 23..42
    it += [{"type": "wait_terminal", "label": "run", "bound": 80000},
           {"type": "pin_probe", "label": "post-done"},
           {"type": "frame", "op": OP["STOP"], "payload": []}]     # idx 43
    fr = [disc()] + [ok(0)] * 20
    fr.append(disc())
    fr.append(ok(16) | {"result_fields": stat_fields(1)})
    fr += [ok(0)] * 20
    fr.append(ok(0))
    save("s07-reset-mid-run", it,
         {"frames": fr,
          "terminal": {"done": 1, "fault": 0, "reason": 1,
                       "ticks": CAL["rt_uart16"], "tx": 16, "rx": 0},
          "pins": {"mid-reset": {"oe": "00", "raw": "11111111", "run": 0,
                                 "alert": 0},
                   "post-done": {"oe": "00", "raw": "11111111", "run": 0}},
          "uart": {"n": 16, "bytes": TXPAT, "anchor": "last",
                   "bit": 174, "period": 1816, "tol": 4},
          "runstarts": 2},
         "rst_n pulse mid-run aborts execution (pins released); after "
         "release the host is EMPTY again; full reload + re-run completes "
         "with the same 16-byte UART TX (second RUNSTART)")

    # --------------------------------------------------------------- S8
    it = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    it += load_frames(txempty, [])            # idx 1..5 (1-row TX_REQ image)
    it += [{"type": "wait_terminal", "label": "fault", "bound": 2000},
           {"type": "pin_probe", "label": "post-fault"},
           {"type": "frame", "op": OP["STAT"], "payload": []},     # idx 6
           {"type": "frame", "op": OP["RECOV"], "payload": []},    # idx 7
           {"type": "frame", "op": OP["DISC"], "payload": []},     # idx 8
           {"type": "frame", "op": OP["STAT"], "payload": []}]     # idx 9
    fr = [disc()] + [ok(0)] * 5
    fr.append(ok(16) | {"result_fields": stat_fields(
        8, reason=0x16, iv=1, arx=16, atx=0, ctx=0, acc=16, dlen=16,
        partial=1)})
    fr.append(ok(0))
    fr.append(disc())
    fr.append(ok(16) | {"result_fields": stat_fields(1, arx=16)})
    save("s08-tx-empty-fault", it,
         {"frames": fr,
          "terminal": {"done": 0, "fault": 1, "reason": 0x16,
                       "ticks": CAL["rt_txempty"], "tx": 0, "rx": 0},
          "pins": {"post-fault": {"oe": "00", "raw": "11111111", "run": 0,
                                  "alert": 1}},
          "uart_none": True,
          "runstarts": 1},
         "1-row TX_REQ image with ARM(0,16): row fires with no armed TX "
         "bytes -> core TX-EMPTY fault 0x16, ALERT=1, pins released; "
         "RECOVER restores operation (DISC OK, STAT EMPTY, arx preserved)")

    # --------------------------------------------------------------- S9
    it = [{"type": "frame", "op": OP["DISC"], "payload": []}]
    it += load_frames(uart16, TXPAT)          # idx 1..20
    it += [{"type": "wait_running", "label": "runstart", "bound": 5000},
           {"type": "ena", "value": 0, "hold": 8},
           {"type": "pin_probe", "label": "ena-low"},
           {"type": "ena", "value": 1, "hold": 8},
           {"type": "frame", "op": OP["DISC"], "payload": []},     # idx 21
           {"type": "frame", "op": OP["STAT"], "payload": []}]     # idx 22
    fr = [disc()] + [ok(0)] * 20
    fr.append(disc())
    fr.append(ok(16) | {"result_fields": stat_fields(1)})
    save("s09-ena-deassert", it,
         {"frames": fr,
          "pins": {"ena-low": {"oe": "00", "raw": "11111111", "run": 0,
                               "alert": 0}},
          "runstarts": 1},
         "ena=0 mid-run acts as reset (reset=!rst_n||!ena): run aborted, "
         "pins released, ALERT=0 (up=0); ena re-assert -> host back to "
         "EMPTY and operable (DISC OK, STAT EMPTY)")

    # --------------------------------------------------------------- S10
    it = [{"type": "frame", "op": OP["DISC"], "payload": []},
          {"type": "nibble", "value": 1},          # STAT low nibble, partial
          {"type": "wait_link_blocked", "bound": 70000},
          {"type": "stop_pulse", "cycles": 2},
          {"type": "frame", "op": OP["DISC"], "payload": []},     # idx 1
          {"type": "frame", "op": OP["STAT"], "payload": []},     # idx 2
          {"type": "wait_ticks", "n": 70000, "label": "idle"},
          {"type": "frame", "op": OP["DISC"], "payload": []},     # idx 3
          {"type": "frame", "op": OP["STAT"], "payload": []}]     # idx 4
    fr = [disc(), disc(),
          ok(16) | {"result_fields": stat_fields(7, reason=3)},
          disc(),
          ok(16) | {"result_fields": stat_fields(7, reason=3)}]
    save("s10-link-timeout", it,
         {"frames": fr,
          "link_blocked": {"hrdy": 0, "rval": 0, "alert": 1,
                           "wt": CAL["s10_wt"]},
          "runstarts": 0},
         "partial frame (1 STAT nibble) then idle: after 65536 no-progress "
         "edges the link blocks (H_READY=0, R_VALID=0, ALERT=1); physical "
         "STOP unblocks and puts the host in STOPPED (core reason 0x03); "
         "a clean 70000-tick idle with no partial frame does NOT re-block; "
         "DISC/STAT stay OK")


if __name__ == "__main__":
    main()
