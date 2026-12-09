"""Offline checker controls. No DUT interaction."""
from binascii import crc_hqx
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_capture import CAPTURE_END, capture_rows, decode_reply, score


# Frozen, known §4 example: invalid-opcode response, LEN=1, status=01, CRC=1173.
VALID = bytes.fromhex("b0 01 01 73 11")
CAPTURE = (Path(__file__).resolve().parent.parent / "lenfix-verify-2026-12-09" /
           "run.stdout").read_text()


class Controls(unittest.TestCase):
    def test_crc_check_vector(self):
        self.assertEqual(crc_hqx(b"123456789", 0xFFFF), 0x29B1)

    def test_known_frame(self):
        self.assertEqual(decode_reply(VALID), (0xB0, 1, 1, 0x1173))

    def test_invalid_frames(self):
        cases = {
            "missing_header": VALID[:1],
            "not_response_opcode": bytes.fromhex("30 01 01 73 11"),
            "illegal_length": bytes.fromhex("b0 00 01 42 22"),
            "truncated_frame": VALID[:-1],
            "trailing_bytes": VALID + b"\x00",
            "crc_mismatch": VALID[:-2] + VALID[-2:][::-1],
        }
        for reason, frame in cases.items():
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, f"^{reason}$"):
                decode_reply(frame)
        with self.assertRaisesRegex(ValueError, "^illegal_length$"):
            decode_reply(bytes.fromhex("b0 19"))

    def test_reject_wrong_status_even_with_good_crc(self):
        wrong = bytes.fromhex("b0 01 00")
        frame = wrong + crc_hqx(wrong, 0xFFFF).to_bytes(2, "little")
        decode_reply(frame)
        result = score(CAPTURE.replace(VALID.hex(" "), frame.hex(" ")))
        self.assertEqual([ok for ok, _ in result], [True, True, False])
        self.assertIn("unexpected_metadata", result[-1][1])

    def test_reject_capture_shape(self):
        cases = {
            "missing_completion_marker": CAPTURE.replace(CAPTURE_END, ""),
            "malformed_reply_line": CAPTURE.replace("REPLY REJ b0", "REPLY REJ zz"),
            "wrong_reply_count_or_order": CAPTURE.replace("REPLY REJ ", "REPLY STAT "),
            "reply_after_completion_marker": CAPTURE + "REPLY REJ b0 01 01 73 11\n",
        }
        for reason, text in cases.items():
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, f"^{reason}$"):
                capture_rows(text)

    def test_cli_propagates_rejection(self):
        with tempfile.TemporaryDirectory() as temp:
            bad = Path(temp) / "bad.stdout"
            bad.write_text(CAPTURE.replace("b0 01 01 73 11", "b0 01 01 73 10"))
            run = subprocess.run([sys.executable, str(Path(__file__).with_name("check_capture.py")),
                                  str(bad)], capture_output=True, text=True, check=False)
            self.assertEqual(run.returncode, 1)
            self.assertIn("FAIL REJ: crc_mismatch", run.stdout)
            self.assertNotIn("PASS: documented", run.stdout)


if __name__ == "__main__":
    unittest.main()
