#!/usr/bin/env python3
"""Synthetic safety checker sensitivity only; no HDL/native coverage."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("accepted_work_checker", HERE / "check_accepted_work.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def bits(value, width):
    return format(value, "0%db" % width)


def fixture(branch="C128", stop=False):
    req = checker.read_requirements()
    widths = {**req["required_widths"], **(req["resident_widths"] if branch == "C128" else {})}
    state = {name: "0" * width for name, width in widths.items()}
    def put(values, **items):
        for name, value in items.items():
            values[name] = bits(value, widths[name])
    for name in req["ordinary_retain"]:
        state[name] = bits(1, widths[name])
    put(state, running=1, pin_value=1, pin_oe=1, rx_count=1, consumed_tx=1,
        tx_pending=1, tx_response_valid=1, rx_pending=1, shift_valid=1, nbit=8,
        collect=1, due_valid=1, limit_valid=1, wait_count=7, wait_seen=1,
        held_valid=1, fetch_busy=1, fetch_response_valid=1, fetch_issued=2, fetch_assembled=1,
        fetch_consume=1, fetch_request=1, tx_request=1, rx_re=0, rx_read_address=0)
    if branch == "C128":
        put(state, B=7, O=6, phase=1, remaining=3, gate_seen=1, started=1, byte_step=5)
    terminal = dict(tick=2, running=0, done=0, fault=int(not stop), reason=3 if stop else 19,
                    run_ticks=2, rx_count=1, consumed_tx=1, pin_value=0, pin_oe=0)
    case = dict(branch=branch, terminal=terminal, rx_prefix=[165], fixture_run_edges=2,
                capture=dict(start_edge_id=1, last_edge_id=23, sampled_edge_ids=list(range(1, 24))))
    terminal_old = deepcopy(state)
    put(terminal_old, run_ticks=1, now22=2, stop=int(stop), reject_now=1, reject_reason=19,
        global_veto=1, fetch_cancel=1, payload_cancel=1, rx_re=1)
    # These PRE pulses belong to the prior edge, not this fault/STOP edge.
    for name in req["post_registered_zero"]:
        put(terminal_old, **{name: 1})
    terminal_new = deepcopy(terminal_old)
    put(terminal_new, **{name:value for name,value in terminal.items() if name != "tick"})
    put(terminal_new, **{name:0 for name in req["post_cleanup_zero"] + req["post_registered_zero"]})
    if branch == "C128":
        put(terminal_new, started=0)
    put(terminal_new, rx_read_valid=1, rx_read_data=165)
    edges = []
    for eid in range(1, 24):
        if eid < 3:
            pre, post = deepcopy(state), deepcopy(state)
            put(pre, running=int(eid > 1), run_ticks=max(0, eid-2), now22=max(0, eid-1),
                start=int(eid == 1), reject_now=0)
            put(post, run_ticks=eid-1, start=int(eid == 1))
        elif eid == 3:
            pre, post = deepcopy(terminal_old), deepcopy(terminal_new)
        else:
            pre, post = deepcopy(terminal_new), deepcopy(terminal_new)
            for values in (pre, post):
                put(values, stop=0, reject_now=0, global_veto=0, fetch_cancel=0, payload_cancel=0,
                    rx_re=int(eid >= 8), rx_read_address=max(0, eid-8),
                    rx_read_valid=int(eid == 8), rx_read_data=165)
        edges.append(dict(kind="edge", seq=eid-1, edge_id=eid,
                          time_ps=25001+(eid-1)*50000, pre=pre, post=post))
    return req, case, edges


def run_semantics(req, case, edges):
    checks = checker.Checks()
    metrics = checker.check_edges(edges, case, req, checks)
    return checks, metrics


class AcceptedWorkMutations(unittest.TestCase):
    def test_raw_intent_previous_registered_pulses_and_cleanup_are_legal(self):
        for branch in ("A32", "C128"):
            for stop in (False, True):
                with self.subTest(branch=branch, stop=stop):
                    req, case, edges = fixture(branch, stop)
                    checks, metrics = run_semantics(req, case, edges)
                    self.assertEqual([], checks.errors)
                    self.assertEqual(0, metrics["accepted_work"])
                    self.assertEqual("1", metrics["raw_intent_observed"]["fetch_consume"]["pre"])
                    self.assertEqual("1", metrics["previous_edge_registered_pulses"]["fetch_consume_accepted"])

    def test_each_accepted_gate_or_post_registered_pulse_is_rejected(self):
        req, case, original = fixture()
        for side, fields in (("pre", req["pre_zero"]), ("post", req["post_registered_zero"])):
            for name in fields:
                with self.subTest(side=side, field=name):
                    edges = deepcopy(original)
                    edges[2][side][name] = "1"
                    checks, metrics = run_semantics(req, case, edges)
                    self.assertTrue(checks.errors)
                    self.assertEqual(1, metrics["accepted_work"])

    def test_unknown_accepted_work_is_not_a_pass(self):
        req, case, edges = fixture()
        edges[2]["post"]["fetch_consume_accepted"] = "x"
        checks, metrics = run_semantics(req, case, edges)
        self.assertTrue(checks.errors)
        self.assertIsNone(metrics["accepted_work"])

    def test_each_cancel_or_veto_must_win(self):
        req, case, original = fixture()
        for name in req["pre_one"]:
            with self.subTest(field=name):
                edges = deepcopy(original)
                edges[2]["pre"][name] = "0"
                checks, _ = run_semantics(req, case, edges)
                self.assertTrue(any(name in error for error in checks.errors))

    def test_each_ordinary_and_resident_register_commit_is_rejected(self):
        req, case, original = fixture()
        for name in req["ordinary_retain"] + req["resident_retain"]:
            with self.subTest(field=name):
                edges = deepcopy(original)
                old = edges[2]["post"][name]
                edges[2]["post"][name] = old[:-1] + ("0" if old[-1] == "1" else "1")
                checks, _ = run_semantics(req, case, edges)
                self.assertTrue(any(name in error for error in checks.errors))

    def test_fetch_retained_four_state_values_can_hold(self):
        fields = ("fetch_response_data", "fetch_response_lane", "fetch_read_address")
        for branch in ("A32", "C128"):
            for held in ("0", "1", "x", "z"):
                with self.subTest(branch=branch, held=held):
                    req, case, edges = fixture(branch)
                    for name in fields:
                        value = held * req["required_widths"][name]
                        edges[2]["pre"][name] = value
                        for edge in edges[2:]:
                            edge["post"][name] = value
                            if edge["edge_id"] > 3:
                                edge["pre"][name] = value
                    checks, _ = run_semantics(req, case, edges)
                    self.assertEqual([], checks.errors)

    def test_each_fetch_terminal_and_tail_four_state_change_is_rejected(self):
        fields = ("fetch_response_data", "fetch_response_lane", "fetch_read_address")
        for branch in ("A32", "C128"):
            for name in fields:
                for held, changed in (("0", "1"), ("1", "x"), ("x", "z"), ("z", "0")):
                    for index, side in ((2, "post"), (3, "pre"), (3, "post")):
                        with self.subTest(branch=branch, field=name, held=held,
                                          changed=changed, index=index, side=side):
                            req, case, edges = fixture(branch)
                            value = held * req["required_widths"][name]
                            edges[2]["pre"][name] = value
                            for edge in edges[2:]:
                                edge["post"][name] = value
                                if edge["edge_id"] > 3:
                                    edge["pre"][name] = value
                            edges[index][side][name] = changed * len(value)
                            checks, _ = run_semantics(req, case, edges)
                            self.assertTrue(any(name in error for error in checks.errors))

    def test_each_pending_or_cleanup_failure_is_rejected(self):
        req, case, original = fixture()
        for name in req["post_cleanup_zero"] + req["resident_cleanup_zero"]:
            with self.subTest(field=name):
                edges = deepcopy(original)
                edges[2]["post"][name] = bits(1, len(edges[2]["post"][name]))
                checks, _ = run_semantics(req, case, edges)
                self.assertTrue(any(name in error for error in checks.errors))

    def test_output_release_prefix_commit_and_tail_mutations_are_rejected(self):
        req, case, original = fixture()
        mutations = [(2, "post", "pin_oe", 1), (2, "post", "rx_count", 2),
                     (7, "post", "rx_read_data", 164), (8, "pre", "rx_read_valid", 1),
                     (3, "post", "E", 7), (3, "post", "tx_data", 7)]
        for index, side, name, value in mutations:
            with self.subTest(index=index, side=side, field=name):
                edges = deepcopy(original)
                edges[index][side][name] = bits(value, len(edges[index][side][name]))
                checks, _ = run_semantics(req, case, edges)
                self.assertTrue(any(name in error for error in checks.errors))

    def test_offrun_public_release_on_both_paired_sides(self):
        for branch in ("A32", "C128"):
            for name in ("pin_value", "pin_oe"):
                for changed in ("1", "x", "z"):
                    for index, side in ((2, "post"), (3, "pre"), (3, "post")):
                        with self.subTest(branch=branch, field=name, changed=changed,
                                          index=index, side=side):
                            req, case, edges = fixture(branch)
                            edges[index][side][name] = changed * len(edges[index][side][name])
                            checks, _ = run_semantics(req, case, edges)
                            self.assertTrue(any("paired public release" in error and name in error
                                                for error in checks.errors))

    def test_missing_terminal_or_drain_is_rejected(self):
        req, case, original = fixture()
        for removed in (2, 22):
            with self.subTest(removed=removed):
                edges = deepcopy(original)
                del edges[removed]
                checks, _ = run_semantics(req, case, edges)
                self.assertTrue(checks.errors)


def tiny_vcd(path):
    fields = {"running":1, "pin_value":8, "pin_oe":8, "peer_value":8,
              "peer_oe":8, "raw":8, "observed":8, "fetch_consume_accepted":1}
    mapping = {name:"top."+name for name in ("clk", *fields)}
    codes = {name:"s"+str(i) for i,name in enumerate(mapping)}
    values = {name: "0"*width for name,width in fields.items()}
    header = ["$timescale 1ps $end", "$scope module top $end"]
    header += ["$var wire %d %s %s $end" % (1 if name=="clk" else fields[name], codes[name], name)
               for name in mapping]
    header += ["$upscope $end", "$enddefinitions $end", "#0", "0"+codes["clk"]]
    header += ["b%s %s" % (bits, codes[name]) for name,bits in values.items()]
    header += ["#25000", "1"+codes["clk"], "#25001", "0"+codes["fetch_consume_accepted"],
               "#50000", "0"+codes["clk"]]
    path.write_text("\n".join(header)+"\n")
    edge = dict(edge_id=1, time_ps=25001, pre=deepcopy(values), post=deepcopy(values))
    pin = dict(time_ps=0, **{name:values[name] for name in checker.PIN_FIELDS})
    schema = dict(widths=fields, edge=dict(pre=list(fields)))
    case = dict(capture=dict(last_edge_id=1, start_edge_id=0), terminal=dict(tick=1))
    return mapping, [edge], [pin], schema, case


class NativeJoinMutations(unittest.TestCase):
    def test_initial_parameter_dump_is_not_runtime_filtering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"synthetic.vcd"
            mapping, edges, pins, schema, case = tiny_vcd(path)
            original = path.read_text()
            with_parameter = original.replace("$upscope $end", "$var parameter 8 P IMAGE_BYTES $end\n$upscope $end", 1)
            prefix = "$dumpall\nb10000000 P\n$end\n"
            path.write_text(with_parameter.replace("#0\n", prefix+"#0\n", 1))
            good = checker.Checks()
            checker.check_vcd(path, mapping, edges, pins, schema, case, good)
            self.assertEqual(good.errors, [])
            for block in ("$dumpall\n0s0\n$end\n", prefix+prefix):
                path.write_text(with_parameter.replace("#0\n", block+"#0\n", 1))
                with self.assertRaises(ValueError):
                    checker.check_vcd(path, mapping, edges, pins, schema, case, checker.Checks())
            for directive in ("$dumpall\nb10000000 P\n$end\n", "$dumpon $end\n", "$dumpoff $end\n"):
                path.write_text(with_parameter+directive)
                with self.assertRaises(ValueError):
                    checker.check_vcd(path, mapping, edges, pins, schema, case, checker.Checks())

    def test_exact_native_join_and_contradicted_post_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"synthetic.vcd"
            mapping, edges, pins, schema, case = tiny_vcd(path)
            checks = checker.Checks()
            checker.check_vcd(path, mapping, edges, pins, schema, case, checks)
            self.assertEqual([], checks.errors)
            edges[0]["post"]["fetch_consume_accepted"] = "1"
            checks = checker.Checks()
            checker.check_vcd(path, mapping, edges, pins, schema, case, checks)
            self.assertTrue(any("fetch_consume_accepted" in error for error in checks.errors))

    def test_interedge_final_offrun_public_tuple_must_release(self):
        for name in ("pin_value", "pin_oe"):
            for changed in ("1", "x", "z"):
                with self.subTest(field=name, changed=changed), tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp)/"synthetic.vcd"
                    mapping, edges, pins, schema, case = tiny_vcd(path)
                    codes = {field:"s"+str(i) for i,field in enumerate(mapping)}
                    native = path.read_text()
                    violation = "#30000\nb%s %s\n#40000\nb0 %s\n#50000\n" % (
                        changed, codes[name], codes[name])
                    path.write_text(native.replace("#50000\n", violation))
                    wrong = deepcopy(pins[0])
                    wrong.update(time_ps=30000)
                    wrong[name] = changed * len(wrong[name])
                    released = deepcopy(pins[0])
                    released.update(time_ps=40000)
                    checks = checker.Checks()
                    checker.check_vcd(path, mapping, edges, pins+[wrong, released], schema, case, checks)
                    self.assertTrue(any("offRUN final native public release" in error and name in error
                                        for error in checks.errors))
                    self.assertTrue(any("offRUN final callback public release" in error and name in error
                                        for error in checks.errors))

    def test_only_final_same_timestamp_callback_is_subject_to_public_mask(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"synthetic.vcd"
            mapping, edges, pins, schema, case = tiny_vcd(path)
            codes = {field:"s"+str(i) for i,field in enumerate(mapping)}
            native = path.read_text()
            transient = "#30000\nb1 %s\nb0 %s\n#50000\n" % (codes["pin_oe"], codes["pin_oe"])
            path.write_text(native.replace("#50000\n", transient))
            intermediate = deepcopy(pins[0])
            intermediate.update(time_ps=30000, pin_oe="00000001")
            final = deepcopy(pins[0])
            final.update(time_ps=30000)
            checks = checker.Checks()
            checker.check_vcd(path, mapping, edges, pins+[intermediate, final], schema, case, checks)
            self.assertEqual([], checks.errors)

    def test_filtered_vcd_and_clock_extent_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"synthetic.vcd"
            mapping, edges, pins, schema, case = tiny_vcd(path)
            case["capture"]["last_edge_id"] = 2
            checks = checker.Checks()
            checker.check_vcd(path, mapping, edges, pins, schema, case, checks)
            self.assertTrue(checks.errors)
            path.write_text(path.read_text()+"$dumpoff $end\n")
            with self.assertRaises(ValueError):
                checker.check_vcd(path, mapping, edges, pins, schema, case, checker.Checks())

    def test_bound_hash_mutation_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"evidence.json"
            path.write_text("{}\n")
            item = dict(path=str(path), sha256=checker.digest(path))
            checks = checker.Checks()
            checker.bound(item, Path(tmp), checks, "synthetic artifact")
            self.assertEqual([], checks.errors)
            path.write_text("{\"changed\":true}\n")
            checks = checker.Checks()
            checker.bound(item, Path(tmp), checks, "synthetic artifact")
            self.assertTrue(checks.errors)


if __name__ == "__main__":
    unittest.main()
