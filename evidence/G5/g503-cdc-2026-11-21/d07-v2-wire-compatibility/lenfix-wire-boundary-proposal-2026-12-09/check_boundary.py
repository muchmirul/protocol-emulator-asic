#!/usr/bin/env python3
"""Check the directed boundary ledger and cross-check its bytes with §4."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent /
                       "lenfix-offline-qualification-2026-12-09"))
from check_capture import CAPTURE_END, capture_rows, score

EXPECTED = (("DISC", 56), ("STAT", 42), ("REJ", 10))
PATTERNS = (
    r"REQUEST_END (\w+) cycle=(\d+)",
    r"TRANSFER (\w+) cycle=(\d+) index=(\d+) nibble=([0-9a-f])",
    r"IDLE (\w+) cycle=(\d+) sample=(\d+) accepted=(\d+)",
)


def verify(text):
    events = iter(line for line in text.splitlines()
                  if line.startswith(("REQUEST_END", "TRANSFER", "IDLE", "REPLY", "PASS")))
    rows = capture_rows(text)

    def take(pattern, tag):
        match = re.fullmatch(pattern, next(events, ""))
        if not match or match[1] != tag:
            raise ValueError(f"{tag}: missing or out-of-order ledger record")
        return match.groups()[1:]

    prior = 0
    for (tag, expected), (_, raw) in zip(EXPECTED, rows):
        req = int(take(PATTERNS[0], tag)[0])
        if req <= prior:
            raise ValueError(f"{tag}: nonmonotonic request cycle")
        nibbles = []
        last = req
        for i in range(expected):
            c, index, nibble = take(PATTERNS[1], tag)
            c = int(c)
            good_cycle = 1 <= c-req <= 16 if i == 0 else c == last+1
            if int(index) != i or not good_cycle:
                raise ValueError(f"{tag}: transfer index/edge mismatch")
            nibbles.append(int(nibble, 16))
            last = c
        for i in range(1, 4):
            c, index, count = map(int, take(PATTERNS[2], tag))
            if (c, index, count) != (last+i, i, expected):
                raise ValueError(f"{tag}: idle not consecutive after last transfer")
        take(r"REPLY (\w+) (?:[0-9a-f]{2} ?)+", tag)
        paired = bytes(lo | (hi << 4) for lo, hi in zip(nibbles[::2], nibbles[1::2]))
        if raw != paired:
            raise ValueError(f"{tag}: reply differs from accepted nibbles")
        prior = last+3
    if next(events, "") != CAPTURE_END or next(events, None) is not None:
        raise ValueError("missing completion or unaccounted ledger records")
    return score(text)


def main():
    try:
        rows = verify(Path(sys.argv[1]).read_text())
    except (OSError, ValueError, IndexError) as exc:
        print(f"FAIL boundary: {exc}")
        return 1
    for _, line in rows:
        print(line)
    if not all(ok for ok, _ in rows):
        return 1
    print("PASS: directed boundary ledger and §4 agree for 3 replies")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
