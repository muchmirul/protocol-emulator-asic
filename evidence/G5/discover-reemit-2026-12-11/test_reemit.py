"""Offline controls for the re-emit checker; no simulator or job invocation."""
import re
import tempfile
import unittest
from pathlib import Path

from check_reemit import EXPECTED_DISC, check_fields, main

PRE = Path("runs/g503-lenfix-wire-boundary-2026-12-09/simulation.stdout").resolve()
REPLY_DISC_RE = re.compile(r"^REPLY DISC .*", re.M)


def corrected_text():
    """Saved pre-fix ledger with the DISC reply swapped to the corrected frame."""
    text = PRE.read_text()
    fixed = " ".join(f"{b:02x}" for b in EXPECTED_DISC)
    return REPLY_DISC_RE.sub(f"REPLY DISC {fixed}", text, count=1)


def mock_ledger(text):
    """Rebuild a self-consistent ledger from the REPLY lines (frozen technique)."""
    lines, cycle = [], 0
    for row in text.splitlines():
        if not row.startswith("REPLY "):
            continue
        _, tag, hexbytes = row.split(maxsplit=2)
        cycle += 8
        lines.append(f"REQUEST_END {tag} cycle={cycle}")
        data = bytes.fromhex(hexbytes)
        for i, value in enumerate(v for b in data for v in (b & 15, b >> 4)):
            cycle += 1
            lines.append(f"TRANSFER {tag} cycle={cycle} index={i} nibble={value:x}")
        for i in range(1, 4):
            cycle += 1
            lines.append(f"IDLE {tag} cycle={cycle} sample={i} accepted={len(data) * 2}")
        lines.append(row)
    return "\n".join([*lines, "PASS lenfix reply capture", ""])


def run_main(text):
    with tempfile.NamedTemporaryFile("w", suffix=".stdout", delete=False) as fh:
        fh.write(text)
        path = fh.name
    code = main(["check_reemit.py", path])
    Path(path).unlink()
    return code


class ReemitControls(unittest.TestCase):
    def test_negative_control_prefix_frame_fails_on_clock(self):
        code = run_main(mock_ledger(PRE.read_text()))
        self.assertEqual(code, 1)
        bad, rows = check_fields(bytes.fromhex(
            "8018 0001 28c1 0100 0110 1018 00d0 3101 "
            "8084 1e00 f055 0000 0100 d89f".replace(" ", "")))
        self.assertEqual(bad, ["nominal_clock_hz"])

    def test_positive_control_corrected_frame_passes(self):
        self.assertEqual(run_main(mock_ledger(corrected_text())), 0)

    def test_inherited_structural_controls(self):
        from check_boundary import verify
        text = mock_ledger(corrected_text())
        nowitness = "\n".join(
            [l for l in PRE.read_text().splitlines()
             if l.startswith("REPLY ") or l == "PASS lenfix reply capture"]
            + [""])
        with self.assertRaisesRegex(ValueError, "missing or out-of-order"):
            verify(nowitness)
        fake = "TRANSFER DISC cycle=65 index=56 nibble=0\nIDLE DISC cycle=65"
        with self.assertRaisesRegex(ValueError, "missing or out-of-order"):
            verify(text.replace("IDLE DISC cycle=65", fake))
        with self.assertRaisesRegex(ValueError, "not consecutive"):
            verify(text.replace("IDLE DISC cycle=65", "IDLE DISC cycle=66"))
        with self.assertRaisesRegex(ValueError, "differs from accepted nibbles"):
            verify(text.replace("index=0 nibble=0", "index=0 nibble=1", 1))


if __name__ == "__main__":
    unittest.main()
