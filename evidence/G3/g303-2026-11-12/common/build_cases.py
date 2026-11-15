#!/usr/bin/env python3
"""G3.03 nibble-host loader case builder.

Emits case JSON files (clean-generator format) into cases/pairs, cases/proto,
cases/errors. Load sequence per golden: BEGIN -> WRITE* -> COMMIT -> ARM -> START.
Image bytes = golden .img v1 row payload (7-byte header excluded from the image);
image CRC = CRC16-CCITT (init FFFF, poly 1021, MSB-first) over the row bytes.
"""
import json
from pathlib import Path

EVID = Path(__file__).resolve().parent.parent
GOLD = EVID / "tools" / "goldens"
CASES = EVID / "cases"

OP = dict(DISC=0x00, STAT=0x01, RECOV=0x02, BEGIN=0x10, WRITE=0x11, COMMIT=0x12,
          ARM=0x20, START=0x21, READRX=0x22, STOP=0x7F)
START_KEY = [0xC3, 0x3C]
DISC_RESULT = "0128c101000110101800d0310180841e00f05500000100"


def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c


def img(name):
    b = (GOLD / f"{name}.img").read_bytes()
    hdr = dict(fmt=b[0], rows=b[1],
               image_bytes=int.from_bytes(b[2:4], "little"),
               entry_row=b[4], tx_count=b[5], rx_cap=b[6])
    rows = b[7:]
    assert hdr["image_bytes"] == len(rows) == 16 * hdr["rows"], name
    return rows, hdr


def load_frames(name, chunk=16, crc_override=None):
    rows, hdr = img(name)
    crc = crc16(rows) if crc_override is None else crc_override
    tx = json.load(open(GOLD / f"{name}.json"))["tx"]
    f = [{"op": hex(OP["BEGIN"]), "payload": [
        0x28, 0xC1, hdr["fmt"],
        hdr["image_bytes"] & 0xFF, (hdr["image_bytes"] >> 8) & 0xFF,
        (hdr["entry_row"] * 16) & 0xFF, ((hdr["entry_row"] * 16) >> 8) & 0xFF,
        crc & 0xFF, crc >> 8, 0, 0, 0, 0]}]
    off = 0
    while off < len(rows):
        ch = rows[off:off + chunk]
        f.append({"op": hex(OP["WRITE"]), "payload": [off & 0xFF, (off >> 8) & 0xFF, *ch]})
        off += len(ch)
    f.append({"op": hex(OP["COMMIT"]), "payload": []})
    f.append({"op": hex(OP["ARM"]), "payload": [hdr["tx_count"], hdr["rx_cap"], *tx[:hdr["tx_count"]]]})
    f.append({"op": hex(OP["START"]), "payload": START_KEY})
    return f, hdr


def stat_result(state, rt=0, rx=0, arx=0, ctx=0, atx=0, acc=0, dlen=0,
                sticky_reason=0, reason=0, sticky=0, image_valid=0, armed=0, partial=0):
    flags = (partial << 3) | (sticky << 2) | (armed << 1) | image_valid
    b = [0, rt & 0xFF, (rt >> 8) & 0xFF, (rt >> 16) & 0xFF, rx, arx, ctx, atx,
         acc & 0xFF, (acc >> 8) & 0xFF, dlen & 0xFF, (dlen >> 8) & 0xFF,
         sticky_reason, reason, flags, state]
    return bytes(b).hex()


def write_case(sub, name, frames, expect, wait_terminal=True, ticks_bound=20000, note=""):
    d = CASES / sub
    d.mkdir(parents=True, exist_ok=True)
    spec = {"name": name, "frames": frames, "wait_terminal": wait_terminal,
            "ticks_bound": ticks_bound, "expect": expect}
    if note:
        spec["note"] = note
    (d / f"{name}.json").write_text(json.dumps(spec, indent=1))
    return name


def main():
    cases = []
    # ------------------------------------------------------------- pairs
    # p01 nop-end: row0 NOP(20) -> row1 END(39) -> done 58
    fr, hdr = load_frames("nop-end")
    cases.append(write_case("pairs", "p01-nop-end", fr, {
        "frames": [{"status": 0, "len": 23, "result": DISC_RESULT if i == 0 else None} if False else {"status": 0} for i in range(len(fr))],
        "terminal": {"done": 1, "fault": 0, "reason": 1, "ticks": 58, "tx": 0, "rx": 0}},
        note="golden nop-end full load+run; fires 20,39; done=58", ticks_bound=1000))
    # p02 loop: LSET2,NOP,LOOP(alt1),END -> fires 20,39,58,77,96,115; done 134
    fr, hdr = load_frames("loop")
    cases.append(write_case("pairs", "p02-loop", fr, {
        "frames": [{"status": 0} for _ in fr],
        "terminal": {"done": 1, "fault": 0, "reason": 1, "ticks": 134, "tx": 0, "rx": 0}},
        note="golden loop (counter 2); fires 20,39,58,77,96,115; done=134", ticks_bound=1000))
    # p03 tx-loop: 4 tx bytes over UART-style PHASE rows
    fr, hdr = load_frames("tx-loop")
    cases.append(write_case("pairs", "p03-tx-loop", fr, {
        "frames": [{"status": 0} for _ in fr],
        "terminal": {"done": 1, "fault": 0, "tx": 4, "rx": 0}},
        note="golden tx-loop (4 tx bytes); ticks verified against fire log"))
    # p04 rx-byte: collect one byte from pin0 (pulled high -> 0xFF)
    fr, hdr = load_frames("rx-byte")
    fr.append({"wait": "terminal", "ticks_bound": 20000})
    fr.append({"op": hex(OP["READRX"]), "payload": [0, 1]})
    cases.append(write_case("pairs", "p04-rx-byte", fr, {
        "frames": [{"status": 0} for _ in fr[:-1]] + [{"status": 0, "len": 1, "result": "ff"}],
        "terminal": {"done": 1, "fault": 0, "tx": 0, "rx": 1}},
        note="golden rx-byte; pin0 pulled high -> collected 0xFF; wait done; READ_RX(0,1)"))
    # ------------------------------------------------------------- proto
    fr, _ = load_frames("nop-end")
    cases.append(write_case("proto", "p05-disc-stat",
                            [{"op": hex(OP["DISC"]), "payload": []},
                             {"op": hex(OP["STAT"]), "payload": []}],
                            {"frames": [{"status": 0, "len": 23, "result": DISC_RESULT},
                                        {"status": 0, "len": 16, "result": stat_result(1)}],
                             "terminal": {"done": 0, "fault": 0, "reason": 0, "ticks": 0, "tx": 0, "rx": 0}},
                            note="DISC advertises C128/20002000Hz; STAT EMPTY", ticks_bound=500))
    cases.append(write_case("proto", "p06-begin-only", fr[:1], {
        "frames": [{"status": 0, "len": 0}],
        "terminal": {"done": 0, "fault": 0, "ticks": 0, "tx": 0, "rx": 0}},
        note="BEGIN nop-end -> ST_LOAD", ticks_bound=500))
    fr, hdr = load_frames("nop-end")
    cases.append(write_case("proto", "p07-load-ready", fr[:4], {
        "frames": [{"status": 0, "len": 0} for _ in range(4)],
        "terminal": {"done": 0, "fault": 0, "ticks": 0, "tx": 0, "rx": 0}},
        note="BEGIN+WRITE*+COMMIT nop-end -> ST_READY, image_valid", ticks_bound=500))
    fr, _ = load_frames("nop-end")
    cases.append(write_case("proto", "p08-recover-after-run", fr + [
        {"wait": "terminal", "ticks_bound": 2000},
        {"op": hex(OP["RECOV"]), "payload": []},
        {"op": hex(OP["STAT"]), "payload": []}],
        {"frames": [{"status": 0} for _ in fr] + [{"status": 0, "len": 0},
                                                  {"status": 0, "len": 16, "result": stat_result(1)}],
         "terminal": {"done": 1, "fault": 0, "ticks": 58, "tx": 0, "rx": 0}},
        note="run nop-end, wait done, RECOVER clears (run_ticks reset) -> STAT EMPTY"))
    # ------------------------------------------------------------- errors
    cases.append(write_case("errors", "e01-bad-arch",
                            [{"op": hex(OP["BEGIN"]), "payload": [
                                0xEF, 0xBE, 1, 0x20, 0, 0, 0, 0, 0, 0, 0, 0, 0]}],
                            {"frames": [{"status": 6, "len": 0}]},
                            note="BEGIN arch=0xBEEF -> S_BADARCH", ticks_bound=1000))
    cases.append(write_case("errors", "e02-disc-badlen",
                            [{"op": hex(OP["DISC"]), "payload": [0]}],
                            {"frames": [{"status": 2, "len": 0}]},
                            note="DISC with payload -> S_BADLEN", ticks_bound=1000))
    disc = bytes([0x00, 0x00])
    c = crc16(disc)
    bad = disc + bytes([c & 0xFF ^ 0x01, c >> 8])
    cases.append(write_case("errors", "e03-bad-crc",
                            [{"raw": bad.hex()}],
                            {"frames": [{"status": 3, "len": 0}]},
                            note="DISC with corrupted CRC_LO -> S_BADCRC", ticks_bound=1000))
    cases.append(write_case("errors", "e04-write-empty",
                            [{"op": hex(OP["WRITE"]), "payload": [0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]}],
                            {"frames": [{"status": 4, "len": 0}]},
                            note="WRITE in ST_EMPTY -> S_BADSTATE", ticks_bound=1000))
    fr, _ = load_frames("nop-end")
    cases.append(write_case("errors", "e05-write-badoffset",
                            fr[:1] + [{"op": hex(OP["WRITE"]), "payload": [16, 0, *bytes(16)]}],
                            {"frames": [{"status": 0, "len": 0}, {"status": 5, "len": 0}]},
                            note="WRITE off=16 with accepted=0 -> S_RANGE", ticks_bound=1000))
    fr, _ = load_frames("nop-end")
    cases.append(write_case("errors", "e06-commit-incomplete",
                            fr[:1] + [{"op": hex(OP["WRITE"]), "payload": [0, 0, *bytes(16)]},
                                      {"op": hex(OP["COMMIT"]), "payload": []},
                                      {"op": hex(OP["STAT"]), "payload": []},
                                      {"op": hex(OP["RECOV"]), "payload": []},
                                      {"op": hex(OP["STAT"]), "payload": []}],
                            {"frames": [{"status": 0, "len": 0}, {"status": 0, "len": 0},
                                        {"status": 7, "len": 0},
                                        {"status": 0, "len": 16, "result": stat_result(8, acc=16, sticky_reason=7, sticky=1)},
                                        {"status": 0, "len": 0},
                                        {"status": 0, "len": 16, "result": stat_result(1)}]},
                            note="COMMIT accepted=16<32 -> S_INCOMPLETE traps FAULT; STAT sticky 0x07; RECOVER clears",
                            ticks_bound=1000))
    fr, hdr = load_frames("nop-end", crc_override=0x1234)
    cases.append(write_case("errors", "e07-commit-badcrc", fr[:4] + [
        {"op": hex(OP["STAT"]), "payload": []}],
        {"frames": [{"status": 0, "len": 0} for _ in range(4)] +
                   [{"status": 0, "len": 16, "result": stat_result(8, acc=32, sticky_reason=8, sticky=1)}]},
        note="BEGIN crc=0x1234, full WRITE, COMMIT -> S_IMGCRCE traps FAULT; STAT sticky 0x08",
        ticks_bound=1000))
    fr, _ = load_frames("nop-end")
    cases.append(write_case("errors", "e08-start-not-armed", fr[:4] + [
        {"op": hex(OP["START"]), "payload": START_KEY}],
        {"frames": [{"status": 0, "len": 0} for _ in range(4)] + [{"status": 12, "len": 0}]},
        note="START without ARM -> S_NOTARMED", ticks_bound=1000))
    fr, hdr = load_frames("nop-end")
    cases.append(write_case("errors", "e09-arm-tx-mismatch", fr[:4] + [
        {"op": hex(OP["ARM"]), "payload": [3, 16, 1, 2, 3, 4]}],
        {"frames": [{"status": 0, "len": 0} for _ in range(4)] + [{"status": 2, "len": 0}]},
        note="ARM tx_count=3 but 4 tx bytes -> S_BADLEN", ticks_bound=1000))
    fr, _ = load_frames("tx-loop")
    cases.append(write_case("errors", "e10-stop-during-run", fr + [
        {"op": hex(OP["STOP"]), "payload": []}],
        {"frames": [{"status": 0} for _ in fr] + [{"status": 0, "len": 0}],
         "terminal": {"done": 0, "fault": 0, "reason": 3, "rx": 0}},
        note="tx-loop run + STOP opcode -> STOPPED, reason 0x03, image/armed cleared"))
    fr, _ = load_frames("nop-end")
    cases.append(write_case("errors", "e11-begin-while-sticky",
                            fr[:1] + [{"op": hex(OP["WRITE"]), "payload": [0, 0, *bytes(16)]},
                                      {"op": hex(OP["COMMIT"]), "payload": []},
                                      {"op": hex(OP["BEGIN"]), "payload": [
                                          0x28, 0xC1, 1, 0x20, 0, 0, 0, 0, 0, 0, 0, 0, 0]},
                                      {"op": hex(OP["RECOV"]), "payload": []}],
                            {"frames": [{"status": 0, "len": 0}, {"status": 0, "len": 0},
                                        {"status": 7, "len": 0}, {"status": 4, "len": 0},
                                        {"status": 0, "len": 0}]},
                            note="BEGIN after FAULT(sticky) -> S_BADSTATE; RECOVER clears",
                            ticks_bound=1000))
    print(f"built {len(cases)} cases:")
    for c in cases:
        print(" ", c)


if __name__ == "__main__":
    main()
