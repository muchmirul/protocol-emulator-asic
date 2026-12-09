"""Synthetic ledger controls; no simulator or job invocation."""
from pathlib import Path
import unittest

from check_boundary import verify

BASE = Path(__file__).resolve().parent.parent / "lenfix-verify-2026-12-09" / "run.stdout"
RAW = BASE.read_text()


def mock_ledger():
    lines = []
    cycle = 0
    for row in RAW.splitlines():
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
            lines.append(f"IDLE {tag} cycle={cycle} sample={i} accepted={len(data)*2}")
        lines.append(row)
    return "\n".join([*lines, "PASS lenfix reply capture", ""])


class LedgerControls(unittest.TestCase):
    def test_scoped_positive(self):
        self.assertEqual([ok for ok, _ in verify(mock_ledger())], [True]*3)

    def test_no_witness(self):
        with self.assertRaisesRegex(ValueError, "missing or out-of-order"):
            verify(RAW)

    def test_extra_transfer(self):
        fake = "TRANSFER DISC cycle=65 index=56 nibble=0\nIDLE DISC cycle=65"
        with self.assertRaisesRegex(ValueError, "missing or out-of-order"):
            verify(mock_ledger().replace("IDLE DISC cycle=65", fake))

    def test_wrong_end_sample(self):
        with self.assertRaisesRegex(ValueError, "not consecutive"):
            verify(mock_ledger().replace("IDLE DISC cycle=65", "IDLE DISC cycle=66"))

    def test_nibble_byte_disagreement(self):
        with self.assertRaisesRegex(ValueError, "differs from accepted nibbles"):
            verify(mock_ledger().replace("index=0 nibble=0", "index=0 nibble=1", 1))


if __name__ == "__main__":
    unittest.main()
