"""Synthetic pin traces only. Reuse saved reply bytes, not a simulator output."""
from pathlib import Path
import tempfile
import unittest

from reconcile import HALF_PS, TOP, reconcile, main
from check_boundary import capture_rows
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

BASE = Path(__file__).resolve().parent.parent / "lenfix-verify-2026-12-09" / "run.stdout"
WIRES = (("DISC", "00 00 0f 1d"), ("STAT", "01 00 3e 2e"), ("REJ", "30 00 9a 18"))


def fixture():
    # At each falling edge set input drive; change uo at the preceding rising
    # edge as in an NBA-driven DUT. This distinguishes pre- vs post-edge data.
    # H_READY can rise only after the three-stage reset release (pre-edge 10).
    plan = [(False, False, 0, 0)]*9 + [(False, False, 0, 0x10)]*2
    rows = []
    for (tag, wire), (_, reply) in zip(WIRES, capture_rows(BASE.read_text())):
        for b in bytes.fromhex(wire):
            plan.extend([(True, False, b & 15, 0x10), (True, False, b >> 4, 0x10)])
        rows.append(f"REQUEST_END {tag} cycle={len(plan)}")
        if tag == "DISC":  # include an allowed initial busy edge
            plan.append((False, True, 0, 0))
        for j, d in enumerate(v for b in reply for v in (b & 15, b >> 4)):
            plan.append((False, True, 0, 0x20 | d))
            rows.append(f"TRANSFER {tag} cycle={len(plan)} index={j} nibble={d:x}")
        for j in range(1, 4):
            plan.append((False, True, 0, 0x10))
            rows.append(f"IDLE {tag} cycle={len(plan)} sample={j} accepted={len(reply)*2}")
        rows.append(f"REPLY {tag} {reply.hex(' ')}")
    rows.append("PASS lenfix reply capture")
    wave = ["$timescale", "  1ps", "$end", f"$scope module {TOP} $end",
            "$var reg 1 a clk $end", "$var reg 1 b rst_n $end",
            "$var reg 1 c hv $end", "$var reg 1 d rr $end", "$var reg 4 e nib [3:0] $end",
            "$var wire 8 f uo [7:0] $end", "$upscope $end", "$enddefinitions $end",
            "$comment Show the parameter values. $end", "$dumpall", "$end",
            "#0", "$dumpvars", "0a", "0b", "0c", "0d", "b0 e", "b0 f", "$end"]
    for i, (_, _, _, uo) in enumerate(plan, 1):
        t = (2*i-1)*HALF_PS
        wave.extend([f"#{t}", "1a"])
        if i < len(plan):
            hv, rr, nib, next_uo = plan[i]
            wave.append(f"b{next_uo:b} f")
            wave.extend([f"#{t+HALF_PS}", "0a", f"{int(hv)}c", f"{int(rr)}d", f"b{nib:b} e"])
            if i == 6:
                wave.append("1b")
    wave.extend([f"#{t+6000}", "0d"])
    return "\n".join(wave)+"\n", "\n".join(rows)+"\n"


class Controls(unittest.TestCase):
    def setUp(self):
        self.wave, self.rows = fixture()

    def test_positive_and_pre_edge_sampling(self):
        self.assertEqual(reconcile(self.wave, self.rows), 120)

    def test_time_and_reset_controls(self):
        for edited, reason in [(self.wave.replace("1ps", "1ns"), "timescale"),
                               (self.wave.replace("#25000\n", "#24000\n", 1), "clock transition"),
                               (self.wave.replace("1b\n", "1b\n#302000\n0b\n#306000\n1b\n", 1), "reset change")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                reconcile(edited, self.rows)

    def test_missing_tail(self):
        shortened = self.wave[:self.wave.rfind("\n0a\n")+3]
        with self.assertRaisesRegex(ValueError, "incomplete response or idle tail"):
            reconcile(shortened, self.rows)

    def test_missing_or_late_final_ready_deassertion(self):
        lines = self.wave.splitlines()
        for edited in (lines[:-2], lines[:-1],
                       [*lines[:-2], f"#{int(lines[-2][1:])+1}", "0d"]):
            with self.subTest(ending=edited[-2:]), self.assertRaisesRegex(ValueError, "final R_READY"):
                reconcile("\n".join(edited)+"\n", self.rows)

    def test_refuses_early_host_drive_and_extra_rise(self):
        wrong_drive = self.wave.replace("#300000\n0a\n0c", "#300000\n0a\n1c", 1)
        with self.assertRaisesRegex(ValueError, "host drive during reset or warmup"):
            reconcile(wrong_drive, self.rows)
        last_rise = int(self.wave.splitlines()[-2][1:])-6000
        extra = self.wave + f"#{last_rise+HALF_PS}\n0a\n#{last_rise+2*HALF_PS}\n1a\n"
        with self.assertRaisesRegex(ValueError, "extra rising edge"):
            reconcile(extra, self.rows)

    def test_unknown_handshake_and_wrong_drive(self):
        for old, new, reason in [("1d\n", "xd\n", "unknown sampled pin"),
                                 ("1c\n0d\nb0 e", "1c\n0d\nb1 e", "wrong request nibble")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                reconcile(self.wave.replace(old, new, 1), self.rows)

    def test_independent_cycle_disagreement(self):
        # The stdout ledger remains valid after uniformly shifting its cycles.
        import re
        wrong = re.sub(r"cycle=(\d+)", lambda m: f"cycle={int(m[1])+1}", self.rows)
        with self.assertRaisesRegex(ValueError, "edge ledgers disagree"):
            reconcile(self.wave, wrong)

    def test_cli_refuses_incomplete_trace(self):
        with tempfile.TemporaryDirectory() as d:
            vcd, log = Path(d)/"pins.vcd", Path(d)/"simulation.stdout"
            vcd.write_text("")
            log.write_text(self.rows)
            out = StringIO()
            with patch("sys.argv", ["reconcile.py", str(vcd), str(log)]), redirect_stdout(out):
                self.assertEqual(main(), 1)
            self.assertIn("NOT ADJUDICATED", out.getvalue())


if __name__ == "__main__":
    unittest.main()
