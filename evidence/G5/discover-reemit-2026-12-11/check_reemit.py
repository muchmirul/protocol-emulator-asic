#!/usr/bin/env python3
"""Re-emit checker: frozen 83c29e6 boundary verification + DISCOVER capability fields.

Superset of the frozen check_boundary.py (ledger structure, edge alignment,
idle tail, REPLY/nibble cross-check, §4 framing and CRC-16/CCITT-FALSE via the
frozen check_capture.py) with a runtime assertion of the DISCOVER capability
payload, including nominal_clock_hz = 20,000,000 Hz.
"""
from binascii import crc_hqx
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
OLD = BASE.parent / "g503-cdc-2026-11-21" / "d07-v2-wire-compatibility"
sys.path.insert(0, str(OLD / "lenfix-wire-boundary-proposal-2026-12-09"))
sys.path.insert(0, str(OLD / "lenfix-offline-qualification-2026-12-09"))
from check_boundary import verify as verify_boundary
from check_capture import capture_rows

# Offline-predicted, CRC-verified corrected DISCOVER frame (28 wire bytes):
# header (0x80, LEN=0x18) + 24-byte §5 payload + CRC-16/CCITT-FALSE trailer.
# Source: saved LEN-fixed reply with the clock field corrected per D-20261210
# item 6 and the body CRC recomputed (capability-field-audit-2026-12-09.md).
EXPECTED_DISC = bytes.fromhex(
    "8018 0001 28c1 0100 0110 1018 002d 3101 "
    "8084 1e00 f055 0000 0100 e000".replace(" ", ""))
assert len(EXPECTED_DISC) == 28
assert crc_hqx(EXPECTED_DISC[:26], 0xFFFF) == int.from_bytes(EXPECTED_DISC[26:], "little")

# (name, payload offset, length, spec) for the 24-byte §5 payload.
FIELDS = (
    ("status", 0, 1, "0x00 OK"),
    ("wire_revision", 1, 1, "1"),
    ("architecture_id", 2, 2, "0xC128"),
    ("image_format_revision", 4, 1, "1"),
    ("image_capacity", 5, 2, "256"),
    ("tx_capacity", 7, 1, "16"),
    ("rx_capacity", 8, 1, "16"),
    ("max_frame_payload", 9, 1, "24"),
    ("nominal_clock_hz", 10, 4, "20,000,000"),
    ("run_watchdog_cycles", 14, 4, "2,000,000"),
    ("short_wait_timeout_cycles", 18, 2, "22,000"),
    ("host_gap_timeout_cycles", 20, 4, "65,536"),
)


def check_fields(reply):
    """Compare the §5 payload fields; return (bad_names, rows)."""
    payload = reply[2:26]
    bad, rows = [], []
    for name, off, length, spec in FIELDS:
        got = payload[off:off + length]
        want = EXPECTED_DISC[2 + off:2 + off + length]
        ok = got == want
        rows.append((ok, f"{'PASS' if ok else 'FAIL'} field {name}: "
                         f"wire={' '.join(f'{b:02x}' for b in got)} spec={spec}"))
        if not ok:
            bad.append(name)
    return bad, rows


def main(argv):
    try:
        text = Path(argv[1]).read_text()
    except OSError as exc:
        print(f"FAIL reemit: {exc}")
        return 1
    try:
        rows = verify_boundary(text)
    except (ValueError, IndexError) as exc:
        print(f"FAIL reemit boundary: {exc}")
        return 1
    for _, line in rows:
        print(line)
    if not all(ok for ok, _ in rows):
        print("FAIL reemit: §4 scoring row failed")
        return 1
    disc = capture_rows(text)[0][1]
    bad, rows = check_fields(disc)
    for _, line in rows:
        print(line)
    if disc != EXPECTED_DISC:
        print("FAIL reemit: DISCOVER reply differs from the expected corrected frame "
              f"(off fields: {', '.join(bad) if bad else 'none (header/CRC)'}); "
              f"got {' '.join(f'{b:02x}' for b in disc)}")
        return 1
    hz = int.from_bytes(disc[12:16], "little")
    crc = int.from_bytes(disc[26:28], "little")
    print(f"PASS reemit: DISCOVER reply is the expected corrected frame; "
          f"nominal_clock_hz={hz} (wire 00 2d 31 01), crc={crc:04x}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
