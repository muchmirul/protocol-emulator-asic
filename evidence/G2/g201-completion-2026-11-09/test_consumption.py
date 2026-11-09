"""Literal fetch-port contract fixtures and targeted evidence corruptions."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
import json
import subprocess
import sys

spec = importlib.util.spec_from_file_location("consumption", Path(__file__).with_name("check_consumption.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def edge(clear="0", consume="0", cancel="0", veto="0", pulse="0", **kwargs):
    pre = dict(clear=clear, running="1", held_valid="1", fetch_consume=consume,
               fetch_cancel=cancel, fetch_consume_accepted="0", global_veto=veto,
               reject_now="0", run_ticks="000000000000000000000")
    pre.update(kwargs)
    return dict(edge_id=1, time_ps=25001, pre=pre,
                post={**pre, "fetch_consume_accepted": pulse})


class ConsumptionTests(unittest.TestCase):
    def test_ordinary_acceptance(self):
        self.assertTrue(c.check_edges([edge(consume="1", pulse="1")])["accepted"])

    def test_wait_noncompletion(self):
        self.assertTrue(c.check_edges([edge()])["accepted"])

    def test_a_end_raw_zero_cancel(self):
        self.assertTrue(c.check_edges([edge(cancel="1", veto="1")])["accepted"])

    def test_c_end_raw_one_cancel(self):
        self.assertTrue(c.check_edges([edge(consume="1", cancel="1", veto="1")])["accepted"])

    def test_clear_unknown_pre(self):
        self.assertTrue(c.check_edges([edge(clear="1", consume="x", cancel="x")])["accepted"])

    def test_missing_pulse(self):
        self.assertFalse(c.check_edges([edge(consume="1")])["accepted"])

    def test_spurious_pulse(self):
        self.assertFalse(c.check_edges([edge(pulse="1")])["accepted"])

    def test_wrong_side_pulse(self):
        self.assertFalse(c.check_edges([edge(consume="1", fetch_consume_accepted="1")])["accepted"])

    def test_cancel_failure(self):
        self.assertFalse(c.check_edges([edge(consume="1", cancel="1", pulse="1")])["accepted"])

    def test_veto_failure(self):
        self.assertFalse(c.check_edges([edge(consume="1", veto="1", pulse="1")])["accepted"])

    def test_unknown_and_missing_fields(self):
        for field in c.FIELDS:
            for side in ("pre", "post"):
                for value in ("x", "z", None):
                    e = edge(consume="1", pulse="1")
                    if value is None:
                        del e[side][field]
                    else:
                        e[side][field] = value
                    if side == "post" and field != "fetch_consume_accepted" and value in ("x", "z"):
                        continue  # Post combinational wires may become unknown after cancellation.
                    if side == "pre" and field == "fetch_consume_accepted" and value in ("x", "z"):
                        continue  # Previous pulse is checked at its producing POST, plus VCD join.
                    self.assertFalse(c.check_edges([e])["accepted"], (field, side, value))

    def test_independent_schedule_rejects_false_intent(self):
        case = dict(case_id="a32-input-prefix-0", expected=dict(actions=[dict(tick=1), dict(tick=2)]))
        self.assertFalse(c.check_edges([edge()], case)["accepted"])

    def test_vcd_joins_and_corruptions(self):
        text = '$timescale 1ps $end\n$scope module top $end\n'
        for code, field in zip("abc", c.FIELDS):
            text += f'$var wire 1 {code} trace_{field} $end\n'
        text += '$upscope $end\n$enddefinitions $end\n#0\n1a\n0b\n0c\n#25000\n1c\n'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"native.vcd"
            path.write_text(text)
            e = edge(consume="1", pulse="1")
            self.assertEqual(c.check_native_vcd(path, [e]), [])
            for side in ("pre", "post"):
                mutant = copy.deepcopy(e)
                mutant[side]["fetch_cancel"] = "1"
                self.assertTrue(c.check_native_vcd(path, [mutant]))
            path.write_text(text.replace('trace_fetch_consume_accepted', 'wrong_signal'))
            self.assertTrue(c.check_native_vcd(path, [e]))

    def test_cli_reads_native_kind_and_schema(self):
        schema = json.loads((c.HERE / "trace-schema-consumption.json").read_text())
        e = edge(consume="1", pulse="1")
        e["kind"] = "edge"
        for side in ("pre", "post"):
            e[side] = {**{key: "0"*width for key, width in schema["widths"].items()}, **e[side]}
        text = '$timescale 1ps $end\n$scope module top $end\n'
        for code, field in zip("abc", c.FIELDS):
            text += f'$var wire 1 {code} trace_{field} $end\n'
        text += '$upscope $end\n$enddefinitions $end\n#0\n1a\n0b\n0c\n#25000\n1c\n'
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp/"trace.jsonl").write_text(json.dumps(e)+"\n")
            (tmp/"native.vcd").write_text(text)
            artifacts = {role: dict(path=str(tmp/name), sha256=c.hashlib.sha256((tmp/name).read_bytes()).hexdigest())
                         for role, name in (("trace", "trace.jsonl"), ("vcd", "native.vcd"))}
            (tmp/"manifest.json").write_text(json.dumps(dict(artifacts=artifacts)))
            result = subprocess.run([sys.executable, "-B", str(c.HERE/"check_consumption.py"),
                                     str(tmp/"manifest.json"), "--output", str(tmp/"result.json")], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads((tmp/"result.json").read_text())["counts"]["accepted"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2, failfast=True)
