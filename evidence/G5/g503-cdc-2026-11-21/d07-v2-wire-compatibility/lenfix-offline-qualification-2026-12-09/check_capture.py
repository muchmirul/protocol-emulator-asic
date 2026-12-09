#!/usr/bin/env python3
"""Score bytes in a retained G5.03 capture against the documented §4 framing."""
from argparse import ArgumentParser
from binascii import crc_hqx
from pathlib import Path
import re

EXPECTED = (("DISC", 0x80, 24, 0x00), ("STAT", 0x81, 17, 0x00),
            ("REJ", 0xB0, 1, 0x01))
CAPTURE_END = "PASS lenfix reply capture"
ROW = re.compile(r"REPLY (\w+) ([0-9a-fA-F]{2}(?: [0-9a-fA-F]{2})*)")


def decode_reply(reply):
    """Return (opcode, LEN, status, CRC) or reject an invalid byte sequence."""
    if len(reply) < 2:
        raise ValueError("missing_header")
    opcode, length = reply[:2]
    if not opcode & 0x80:
        raise ValueError("not_response_opcode")
    if not 1 <= length <= 24:
        raise ValueError("illegal_length")
    end = 2 + length
    if len(reply) < end + 2:
        raise ValueError("truncated_frame")
    if len(reply) > end + 2:
        raise ValueError("trailing_bytes")
    received = int.from_bytes(reply[end:], "little")
    if received != crc_hqx(reply[:end], 0xFFFF):
        raise ValueError("crc_mismatch")
    return opcode, length, reply[2], received


def capture_rows(text):
    rows = []
    complete = False
    for line in text.splitlines():
        if line == CAPTURE_END:
            if complete:
                raise ValueError("duplicate_completion_marker")
            complete = True
        elif line.lstrip().startswith("REPLY"):
            match = ROW.fullmatch(line)
            if not match:
                raise ValueError("malformed_reply_line")
            if complete:
                raise ValueError("reply_after_completion_marker")
            rows.append((match[1], bytes.fromhex(match[2])))
    if not complete:
        raise ValueError("missing_completion_marker")
    if [tag for tag, _ in rows] != [tag for tag, *_ in EXPECTED]:
        raise ValueError("wrong_reply_count_or_order")
    return rows


def score(text):
    rows = capture_rows(text)
    result = []
    for (tag, reply), (_, exp_op, exp_len, exp_status) in zip(rows, EXPECTED):
        try:
            op, length, status, crc = decode_reply(reply)
            if (op, length, status) != (exp_op, exp_len, exp_status):
                raise ValueError(f"unexpected_metadata: op={op:02x} LEN={length} STATUS={status:02x}")
        except ValueError as exc:
            result.append((False, f"FAIL {tag}: {exc}"))
        else:
            result.append((True, f"PASS {tag}: op={op:02x} LEN={length} STATUS={status:02x} "
                                 f"captured_bytes={len(reply)} crc={crc:04x}"))
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    try:
        result = score(args.capture.read_text())
    except (OSError, ValueError) as exc:
        print(f"FAIL capture: {exc}")
        return 1
    for _, line in result:
        print(line)
    if not all(ok for ok, _ in result):
        return 1
    print("PASS: documented §4 accepts the captured bytes only; wire frame ends and simulator exit are not checked")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
