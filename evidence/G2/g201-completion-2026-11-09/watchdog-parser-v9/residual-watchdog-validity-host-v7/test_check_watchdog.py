#!/usr/bin/env python3
"""Python-only watchdog checker sensitivity. No HDL/native acceptance fixture."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("independent_watchdog_under_test", HERE / "check_watchdog.py")
w = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(w)
SCHEMA = json.loads(w.SCHEMA_PATH.read_text())
SAFETY_SUPERSETS = {
    "A32": (HERE / "trace-schema-watchdog-safety-a32-v7.json",
            "f93e1726df7b184507f9e0ba5355d3159b45aeaa10a9d2adf02fab89a367b908", 102),
    "C128": (HERE / "trace-schema-watchdog-safety-c128-v7.json",
             "552c2f140be249c54413031d6c1bc9cf3c2149e6088f7a47cd1c41fd40508d9a", 120),
}


def bits(values):
    return {field: w.binary(value, SCHEMA["widths"][field]) for field, value in values.items()}


def tiny_fixture(path, raw_overrides=None):
    """Two real clocks and one public change, unrelated to watchdog behavior."""
    initial = {field: "0" * width for field, width in SCHEMA["widths"].items()}
    initial.update(raw="11111111", observed="11111111", tx_data="xxxxxxxx",
                   rx_snapshot="zzzzzzzz", rx_read_data="xxxxxxxx", row="x" * 128)
    initial.update(raw_overrides or {})
    after = {**initial, "running": "1"}
    fields = ("clk",) + tuple(SCHEMA["edge"]["pre"])
    codes = {field: "v%d" % index for index, field in enumerate(fields)}
    mapping = {field: "tb." + field for field in fields}
    lines = ["$timescale 1 ps $end", "$scope module tb $end"]
    lines.extend("$var wire %d %s %s $end" % (1 if field == "clk" else SCHEMA["widths"][field],
                                             codes[field], field) for field in fields)
    lines.extend(("$upscope $end", "$enddefinitions $end", "$dumpvars", "0" + codes["clk"]))
    lines.extend("b%s %s" % (initial[field], codes[field]) for field in fields if field != "clk")
    lines.extend(("$end", "#25000", "1" + codes["clk"], "1" + codes["running"],
                  "#25001", "#50000", "0" + codes["clk"], "#75000", "1" + codes["clk"], "#75001"))
    path.write_text("\n".join(lines) + "\n")
    edges = [dict(kind="edge", seq=2, edge_id=1, time_ps=25001, pre=initial, post=after),
             dict(kind="edge", seq=3, edge_id=2, time_ps=75001, pre=after.copy(), post=after.copy())]
    pins = [dict(kind="pin", seq=0, time_ps=0, **{field: initial[field] for field in w.PIN_FIELDS}),
            dict(kind="pin", seq=1, time_ps=25000, **{field: after[field] for field in w.PIN_FIELDS})]
    return mapping, edges, pins, codes


def run_vcd(path, mapping, edges, pins):
    checks = w.Checks()
    metrics = w._stream_vcd(path, mapping, edges, pins, SCHEMA, checks, expected_clock_count=2)
    return checks, metrics


def source_edges(case):
    """Expand only source-authored literals; unpromised raw values stay unknown."""
    edges = []
    for item in case["expected"]["landmarks"]:
        edge = dict(kind="edge", edge_id=item["edge_id"], time_ps=item["time_ps"])
        for side in ("pre", "post"):
            values = {field: "x" * width for field, width in SCHEMA["widths"].items()}
            values.update(item[side])
            if side == "post" and item["pre"]["clear"] == "1":
                values.update(bits(dict(running=0, done=0, fault=0, reason=0, run_ticks=0)))
            edge[side] = values
        edges.append(edge)
    return edges


def run_edge(tick, size=4):
    """Independent finite synthetic one-landmark inputs, not a native outcome."""
    pre = {field: "0" * width for field, width in SCHEMA["widths"].items()}
    post = pre.copy()
    for values in (pre, post):
        values.update(bits(dict(pin_oe=1, raw=254, observed=254, initial_oe=1, drive_allow=1)))
        values.update(tx_data="x" * 8, rx_snapshot="z" * 8, rx_read_data="x" * 8)
    u = (tick - 1) % (size + 3)
    pre.update(bits(dict(running=1, run_ticks=tick - 1, now22=tick,
                        held_valid=int(u == size + 2), fire=int(u == size + 2),
                        fetch_request=int(u == 0), fetch_busy=int(1 <= u <= size + 1),
                        fetch_read=int(1 <= u <= size), fetch_read_address=max(0, u - 1),
                        fetch_response_valid=int(2 <= u <= size + 1),
                        fetch_response_lane=max(0, u - 2), fetch_issued=max(0, u - 1),
                        fetch_assembled=max(0, u - 2))))
    next_u = (u + 1) % (size + 3)
    post.update(bits(dict(running=1, run_ticks=tick, now22=tick + 1,
                         held_valid=int(u == size + 1), fire=int(next_u == size + 2),
                         fetch_request=int(next_u == 0), fetch_busy=int(0 <= u <= size),
                         fetch_read=int(1 <= next_u <= size), fetch_read_address=max(0, next_u - 1),
                         fetch_response_valid=int(1 <= u <= size),
                         fetch_response_lane=max(0, u - 1), fetch_issued=min(size, u),
                         fetch_assembled=min(size, max(0, u - 1)))))
    return dict(kind="edge", seq=0, edge_id=size + 6 + tick,
                time_ps=25001 + (size + 5 + tick) * 50000, pre=pre, post=post)


class WatchdogCheckerTests(unittest.TestCase):
    def test_initial_parameter_snapshot_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"parameters.vcd"
            mapping, edges, pins, _ = tiny_fixture(path)
            original = path.read_text()
            declared = original.replace("$upscope $end", "$var parameter 8 P IMAGE_BYTES $end\n$upscope $end", 1)
            initial = "$dumpall\nb10000000 P\n$end\n"
            path.write_text(declared.replace("$dumpvars", initial+"$dumpvars", 1))
            checks, _ = run_vcd(path, mapping, edges, pins)
            self.assertEqual(checks.errors, [])
            for block in (initial+initial, "$dumpall\n0v0\n$end\n"):
                path.write_text(declared.replace("$dumpvars", block+"$dumpvars", 1))
                with self.assertRaises(ValueError):
                    run_vcd(path, mapping, edges, pins)
            path.write_text(declared+initial)
            with self.assertRaises(ValueError):
                run_vcd(path, mapping, edges, pins)

    def test_post_run_sources_are_separate_and_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            def bound(path):
                return dict(path=str(path),sha256=w.digest(path))
            original_checker=HERE/"original-v7/check_watchdog.py"
            original_tests=HERE/"original-v7/test_check_watchdog.py"
            producer=tmp/"producer.json"
            producer.write_text(json.dumps(dict(sources=[bound(original_checker),bound(original_tests)])))
            validation=tmp/"validation.json"
            data=dict(producer_manifest=bound(producer), validation_sources=[bound(HERE/"check_watchdog.py"),bound(Path(__file__)),bound(w.SCHEMA_PATH)])
            validation.write_text(json.dumps(data))
            self.assertEqual(w.validate_recheck_sources(producer,validation),(original_checker,original_tests))
            with self.assertRaises(ValueError):
                w.validate_recheck_sources(producer,None)
            for mutation in ("missing", "changed", "producer"):
                bad=copy.deepcopy(data)
                if mutation=="missing":bad["validation_sources"].pop()
                elif mutation=="changed":bad["validation_sources"][0]["sha256"]="0"*64
                else:bad["producer_manifest"]["sha256"]="0"*64
                validation.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    w.validate_recheck_sources(producer,validation)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.vcd = self.root / "tiny.vcd"
        self.mapping, self.edges, self.pins, self.codes = tiny_fixture(self.vcd)

    def test_positive_tiny_full_public_vcd(self):
        checks, metrics = run_vcd(self.vcd, self.mapping, self.edges, self.pins)
        self.assertEqual(checks.errors, [])
        self.assertEqual(metrics["full_positive_edges"], 2)
        self.assertEqual(metrics["public_vcd_signals"], 86)

    def test_missing_callback_rejected(self):
        checks, _ = run_vcd(self.vcd, self.mapping, self.edges, self.pins[:1])
        self.assertTrue(any("missing immediate callback" in error for error in checks.errors))

    def test_clock_gap_rejected(self):
        old = self.vcd.read_text()
        self.vcd.write_text(old.replace("#75000", "#125000").replace("#75001", "#125001"))
        checks, _ = run_vcd(self.vcd, self.mapping, self.edges, self.pins)
        self.assertTrue(any("positive-edge calendar" in error for error in checks.errors))

    def test_truncation_rejected(self):
        old = self.vcd.read_text()
        self.vcd.write_text(old[:old.index("#75000")])
        checks, _ = run_vcd(self.vcd, self.mapping, self.edges, self.pins)
        self.assertTrue(any("count/truncation" in error for error in checks.errors))

    def test_x_coercion_rejected_at_all_paired_fields(self):
        edges = copy.deepcopy(self.edges)
        edges[0]["post"]["tx_data"] = "00000000"
        checks, _ = run_vcd(self.vcd, self.mapping, edges, self.pins)
        self.assertTrue(any("post tx_data" in error for error in checks.errors))

    def test_same_timestamp_callbacks_are_not_coalesced_by_loader(self):
        pins = copy.deepcopy(self.pins)
        pins.insert(1, {**pins[1], "raw": "xxxxxxxx"})
        records = [pins[0], pins[1], pins[2], *copy.deepcopy(self.edges)]
        for seq, record in enumerate(records):
            record["seq"] = seq
        checks = w.Checks()
        edges, loaded_pins = w.sparse_envelope(records, SCHEMA, [1, 2], checks)
        self.assertEqual(checks.errors, [])
        self.assertEqual(len(loaded_pins), 3)
        checks, _ = run_vcd(self.vcd, self.mapping, edges, loaded_pins)
        self.assertEqual(checks.errors, [])

    def test_dump_gap_directives_and_late_dumpvars_rejected(self):
        original = self.vcd.read_text()
        for directive in ("$dumpall", "$dumpoff", "$dumpon", "$dumpvars"):
            with self.subTest(directive=directive):
                self.vcd.write_text(original.replace("#75001", "#75001\n" + directive + " $end"))
                with self.assertRaises(ValueError):
                    run_vcd(self.vcd, self.mapping, self.edges, self.pins)

    def test_sparse_envelope_no_hidden_extra_or_dropped_pair(self):
        for edges in (self.edges[:1], self.edges + [copy.deepcopy(self.edges[-1])]):
            records = [*copy.deepcopy(self.pins), *copy.deepcopy(edges)]
            for seq, record in enumerate(records):
                record["seq"] = seq
            checks = w.Checks()
            w.sparse_envelope(records, SCHEMA, [1, 2], checks)
            self.assertTrue(any("exact sparse calendar" in error for error in checks.errors))

    def test_continuity_only_for_adjacent_edges(self):
        edge1, edge2 = copy.deepcopy(self.edges)
        edge2.update(edge_id=3, time_ps=125001)
        edge2["pre"]["tx_data"] = "11111111"
        records = [*self.pins, edge1, edge2]
        for seq, record in enumerate(records):
            record["seq"] = seq
        checks = w.Checks()
        w.sparse_envelope(records, SCHEMA, [1, 3], checks)
        self.assertEqual(checks.errors, [])
        edge2.update(edge_id=2, time_ps=75001)
        checks = w.Checks()
        w.sparse_envelope(records, SCHEMA, [1, 2], checks)
        self.assertTrue(any("continuity tx_data" in error for error in checks.errors))

    def test_fixed_production_calendars(self):
        for size, start, count, last_action in ((4, 10, 313, 1999998), (16, 22, 325, 1999997)):
            ids = w.calendar(size)
            self.assertEqual(len(ids), count)
            self.assertEqual(ids[:start + 200], list(range(1, start + 201)))
            self.assertEqual(ids[-1], start + 2000020)
            self.assertIn(start + last_action, ids)
            self.assertTrue(all(start + tick in ids for tick in range(1999937, 2000001)))

    def test_positive_and_wrong_bounded_landmark(self):
        for size in (4, 16):
            for tick in range(1, size + 4):
                edge = run_edge(tick, size)
                case = {"expected": {"landmarks": [{"edge_id": edge["edge_id"], "pre": {}, "post": {}}]}}
                checks = w.Checks()
                w.check_landmarks([edge], case, size, checks)
                self.assertEqual(checks.errors, [], (size, tick, checks.errors))
            edge = run_edge(size + 3, size)
            edge["pre"]["fire"] = "0"
            checks = w.Checks()
            w.check_landmarks([edge], {"expected": {"landmarks": []}}, size, checks)
            self.assertTrue(any("fetch/action/veto fire" in error for error in checks.errors))

    def test_frozen_dependency_hashes(self):
        for relative, wanted in w.VENDOR_HASHES.items():
            self.assertEqual(w.digest(w.VENDOR / relative), wanted)
        self.assertEqual(w.digest(w.BASE / "fetch-debug-phase-disposition.json"), w.FETCH_PHASE_DISPOSITION_SHA256)
        self.assertEqual(w.digest(w.BASE / "watchdog-native-log-contract.json"), w.NATIVE_LOG_CONTRACT_SHA256)
        self.assertEqual(w.digest(HERE / "watchdog" / "adapter-contract.json"), w.CONTRACT_SHA256)

    def test_source_authority_case_binding(self):
        for name in w.CASE_HASHES:
            checks = w.Checks()
            case, source, size = w.load_case(HERE / "watchdog" / "cases" / name, checks)
            self.assertEqual(checks.errors, [])
            self.assertEqual(case["expected"]["landmark_edge_ids"], w.calendar(size))

    def test_all_source_landmarks_against_independent_phase_checks(self):
        # Source-authored public field ledger is an oracle contract, not DUT output.
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            edges = source_edges(case)
            checks = w.Checks()
            w.check_landmarks(edges, case, size, checks)
            self.assertEqual(checks.errors, [], (filename, checks.errors[:10]))
            mutated = copy.deepcopy(edges)
            mutated[-21]["pre"]["reject_reason"] = "00000000"
            checks = w.Checks()
            w.check_landmarks(mutated, case, size, checks)
            self.assertTrue(any("watchdog current reason10" in error for error in checks.errors))


    def test_only_first_clear_pre_may_be_unknown(self):
        for size in (4, 16):
            edges = []
            for edge_id in range(1, 4):
                pre = {field: "0" * width for field, width in SCHEMA["widths"].items()}
                post = pre.copy()
                for values in (pre, post):
                    values.update(bits(dict(clear=int(edge_id <= 2), begin_load=int(edge_id == 3),
                                            initial_oe=1, drive_allow=1)))
                if edge_id == 1:
                    pre["running"] = "x"
                edges.append(dict(edge_id=edge_id, pre=pre, post=post))
            case = {"expected": {"landmarks": []}}
            good = w.Checks()
            w.check_landmarks(edges, case, size, good)
            self.assertEqual(good.errors, [])
            for index, value in ((0,"1"),(0,"z"),(1,"x"),(1,"1"),(2,"x"),(2,"1")):
                changed = copy.deepcopy(edges)
                changed[index]["pre"]["running"] = value
                bad = w.Checks()
                w.check_landmarks(changed, case, size, bad)
                self.assertTrue(any("no early RUN" in error for error in bad.errors))
            for field in ("running", "done", "fault", "reason", "run_ticks"):
                changed = copy.deepcopy(edges)
                changed[0]["post"][field] = "x" * SCHEMA["widths"][field]
                bad = w.Checks()
                w.check_landmarks(changed, case, size, bad)
                self.assertTrue(any("synchronous clear POST" in error for error in bad.errors))

    def test_cold_invalid_static_raw_zero_one_x_z_preserved(self):
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            cold = next(edge for edge in source_edges(case) if edge["edge_id"] == size + 7)
            for side in ("pre", "post"):
                self.assertEqual(cold[side]["held_valid"], "0")
                for field in w.STATIC_FIELDS:
                    for raw in ("0", "1", "x", "z"):
                        with self.subTest(filename=filename, side=side, field=field, raw=raw):
                            edge = copy.deepcopy(cold)
                            edge[side][field] = raw
                            before = copy.deepcopy(edge)
                            checks = w.Checks()
                            w.check_landmarks([edge], case, size, checks)
                            self.assertEqual(checks.errors, [])
                            self.assertEqual(edge, before)

    def test_valid_held_static_wrong_or_unknown_rejected_both_sides(self):
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            edges = source_edges(case)
            for side in ("pre", "post"):
                valid = next(edge for edge in edges if edge[side]["held_valid"] == "1")
                for field in w.STATIC_FIELDS:
                    for raw in ("1", "x", "z"):
                        with self.subTest(filename=filename, side=side, field=field, raw=raw):
                            edge = copy.deepcopy(valid)
                            edge[side][field] = raw
                            checks = w.Checks()
                            w.check_landmarks([edge], case, size, checks)
                            self.assertTrue(any("valid held static decode" in error for error in checks.errors))

    def test_unknown_held_validity_never_means_invalid(self):
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            cold = next(edge for edge in source_edges(case) if edge["edge_id"] == size + 7)
            for side in ("pre", "post"):
                for raw in ("x", "z"):
                    with self.subTest(filename=filename, side=side, raw=raw):
                        edge = copy.deepcopy(cold)
                        edge[side]["held_valid"] = raw
                        checks = w.Checks()
                        w.check_landmarks([edge], case, size, checks)
                        self.assertTrue(any("known held_valid" in error for error in checks.errors))

    def test_invalid_slot_does_not_waive_host_or_other_checks(self):
        mutations = (("host_illegal", "1"), ("host_illegal", "x"), ("host_illegal", "z"),
                     ("global_veto", "1"), ("reject_now", "1"), ("fire", "1"),
                     ("fetch_request", "0"), ("fetch_busy", "1"),
                     ("shift", "00000001"), ("tx_pending", "1"), ("rx_count", "00001"),
                     ("due_valid", "1"), ("pin_oe", "00000000"), ("run_ticks", "1" * 21))
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            cold = next(edge for edge in source_edges(case) if edge["edge_id"] == size + 7)
            for field, raw in mutations:
                with self.subTest(filename=filename, field=field, raw=raw):
                    edge = copy.deepcopy(cold)
                    edge["pre"]["static_illegal"] = "x"
                    edge["pre"]["static_bounds"] = "z"
                    edge["pre"][field] = raw
                    checks = w.Checks()
                    w.check_landmarks([edge], case, size, checks)
                    self.assertTrue(checks.errors)
            busy = next(edge for edge in source_edges(case) if edge["edge_id"] == size + 8)
            for field in ("fetch_issued", "fetch_assembled"):
                edge = copy.deepcopy(busy)
                edge["pre"][field] = "00001"
                checks = w.Checks()
                w.check_landmarks([edge], case, size, checks)
                self.assertTrue(any("OLD qualified fetch counters" in error for error in checks.errors))
            edge = copy.deepcopy(cold)
            edge["post"]["host_illegal"] = "1"
            checks = w.Checks()
            w.check_landmarks([edge], case, size, checks)
            self.assertTrue(any("fixed raw-host literal post" in error for error in checks.errors))

    def test_raw_static_vcd_join_and_host_schema_remain_required(self):
        for raw in ("1", "x", "z"):
            with self.subTest(raw=raw):
                edges = copy.deepcopy(self.edges)
                edges[0]["post"]["static_illegal"] = raw
                checks, _ = run_vcd(self.vcd, self.mapping, edges, self.pins)
                self.assertTrue(any("post static_illegal" in error for error in checks.errors))
        records = [*copy.deepcopy(self.pins), *copy.deepcopy(self.edges)]
        for seq, record in enumerate(records):
            record["seq"] = seq
        del records[-1]["post"]["host_illegal"]
        checks = w.Checks()
        w.sparse_envelope(records, SCHEMA, [1, 2], checks)
        self.assertTrue(any("four-state width host_illegal" in error for error in checks.errors))

    def test_fixed_start_and_seal_host_literals_without_source_oracle(self):
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            for edge in source_edges(case):
                edge_id = edge["edge_id"]
                wanted = int(edge_id == size + 6 or (size == 16 and edge_id == size + 4))
                self.assertEqual(edge["pre"]["host_illegal"], "0")
                self.assertEqual(edge["post"]["host_illegal"], str(wanted))
                # Empty expected maps force the fixed-edge predicate, not just the source oracle.
                case_without_literals = {"expected": {"landmarks": []}}
                good = w.Checks()
                w.check_landmarks([edge], case_without_literals, size, good)
                self.assertEqual(good.errors, [], (filename, edge_id, good.errors[:3]))
                for side in ("pre", "post"):
                    correct = "0" if side == "pre" else str(wanted)
                    for raw in (str(1 - int(correct)), "x", "z"):
                        with self.subTest(filename=filename, edge_id=edge_id, side=side, raw=raw):
                            changed = copy.deepcopy(edge)
                            changed[side]["host_illegal"] = raw
                            bad = w.Checks()
                            w.check_landmarks([changed], case_without_literals, size, bad)
                            self.assertTrue(any("fixed raw-host literal " + side in e for e in bad.errors))

    def test_fixed_host_samples_require_every_public_control_both_sides(self):
        controls = ("clear", "begin_load", "image_we", "image_address", "image_data", "seal",
                    "tx_we", "tx_address", "tx_input", "arm", "arm_tx_count", "arm_rx_capacity",
                    "start", "entry_row", "stop", "rx_re", "rx_read_address", "peer_value",
                    "peer_oe", "initial_value", "initial_oe", "drive_allow", "open_drain")
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            for edge in source_edges(case):
                if edge["edge_id"] not in (size + 4, size + 6):
                    continue
                for side in ("pre", "post"):
                    for field in controls:
                        old = edge[side][field]
                        for raw in (old[:-1] + str(1 - int(old[-1])), "x" * len(old), "z" * len(old)):
                            with self.subTest(filename=filename, edge_id=edge["edge_id"], side=side,
                                              field=field, raw=raw):
                                changed = copy.deepcopy(edge)
                                changed[side][field] = raw
                                bad = w.Checks()
                                w.check_landmarks([changed], {"expected": {"landmarks": []}}, size, bad)
                                self.assertTrue(any("fixed public controls " + side + " " + field in e
                                                    for e in bad.errors))

    def test_seal_start_state_witnesses_are_independent_and_strict(self):
        expected = {"seal": {"pre": (0, 0, 1, 0), "post": (0, 0, 0, 1)},
                    "start": {"pre": (0, 1, 0, 1), "post": (1, 0, 0, 1)}}
        fields = ("running", "armed", "loading", "executable_valid")
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            size = 4 if case["branch"] == "A32" else 16
            edges = {edge["edge_id"]: edge for edge in source_edges(case)}
            for command, edge_id in (("seal", size + 4), ("start", size + 6)):
                edge = edges[edge_id]
                for side in ("pre", "post"):
                    self.assertEqual(tuple(int(edge[side][f]) for f in fields), expected[command][side])
                    for field in fields:
                        for raw in (str(1 - int(edge[side][field])), "x", "z"):
                            changed = copy.deepcopy(edge)
                            changed[side][field] = raw
                            bad = w.Checks()
                            w.check_landmarks([changed], {"expected": {"landmarks": []}}, size, bad)
                            self.assertTrue(any("fixed loader witness " + side + " " + field in e
                                                for e in bad.errors))

    def test_observed_start_high_does_not_create_a_host_exception(self):
        for size in (4, 16):
            for displacement in (-1, 1):
                edge = run_edge(1, size)
                edge["edge_id"] = size + 6 + displacement
                for side in ("pre", "post"):
                    edge[side]["start"] = "1"
                    edge[side]["host_illegal"] = "1"
                bad = w.Checks()
                w.check_landmarks([edge], {"expected": {"landmarks": []}}, size, bad)
                self.assertTrue(any("fixed raw-host literal post" in e for e in bad.errors))
                self.assertTrue(any("fixed public controls post start" in e for e in bad.errors))

    def test_primary_85_raw_fields_are_width_required_and_vcd_joined(self):
        self.assertEqual(len(SCHEMA["widths"]), 85)
        self.assertEqual(set(SCHEMA["edge"]["pre"]), set(SCHEMA["widths"]))
        self.assertEqual(SCHEMA["edge"]["pre"], SCHEMA["edge"]["post"])
        for field in SCHEMA["edge"]["pre"]:
            for side in ("pre", "post"):
                records = [*copy.deepcopy(self.pins), *copy.deepcopy(self.edges)]
                for seq, record in enumerate(records):
                    record["seq"] = seq
                del records[-1][side][field]
                bad = w.Checks()
                w.sparse_envelope(records, SCHEMA, [1, 2], bad)
                self.assertTrue(any("four-state width " + field in e for e in bad.errors))
                edges = copy.deepcopy(self.edges)
                old = edges[0][side][field]
                edges[0][side][field] = ("1" if old == "0" * len(old) else "0") * len(old)
                bad, _ = run_vcd(self.vcd, self.mapping, edges, self.pins)
                self.assertTrue(any(side + " " + field in e for e in bad.errors))
        raw_fields = ("host_illegal", "armed", "loading", "executable_valid")
        for field in raw_fields:
            self.assertEqual(SCHEMA["widths"][field], 1)
            for side in ("pre", "post"):
                for raw in (None, "", "00", "q"):
                    records = [*copy.deepcopy(self.pins), *copy.deepcopy(self.edges)]
                    for seq, record in enumerate(records):
                        record["seq"] = seq
                    if raw is None:
                        del records[-1][side][field]
                    else:
                        records[-1][side][field] = raw
                    bad = w.Checks()
                    w.sparse_envelope(records, SCHEMA, [1, 2], bad)
                    self.assertTrue(any("four-state width " + field in e for e in bad.errors))
                for raw in ("1", "x", "z"):
                    edges = copy.deepcopy(self.edges)
                    edges[0][side][field] = raw
                    bad, _ = run_vcd(self.vcd, self.mapping, edges, self.pins)
                    self.assertTrue(any(side + " " + field in e for e in bad.errors))
            mapping = {k: v for k, v in self.mapping.items() if k != field}
            bad, _ = run_vcd(self.vcd, mapping, self.edges, self.pins)
            self.assertTrue(any("VCD map includes all public paired fields" in e for e in bad.errors))
        mapping, edges, pins, _ = tiny_fixture(self.vcd, dict(host_illegal="1", armed="x",
                                                            loading="z", executable_valid="1"))
        good, metrics = run_vcd(self.vcd, mapping, edges, pins)
        self.assertEqual(good.errors, [])
        self.assertEqual(metrics["public_vcd_signals"], 86)

    def test_new_safety_schema_supersets_preserve_original_fields_and_primary_85(self):
        for branch, (path, sha, count) in SAFETY_SUPERSETS.items():
            schema = json.loads(path.read_text())
            self.assertEqual(w.digest(path), sha)
            self.assertEqual(len(schema["widths"]), count)
            original_binding = schema["watchdog_supplement"]["original"]
            original_path = Path(original_binding["path"])
            self.assertEqual(w.digest(original_path), original_binding["sha256"])
            original = json.loads(original_path.read_text())
            for field, width in original["widths"].items():
                self.assertEqual(schema["widths"][field], width)
            for field, width in SCHEMA["widths"].items():
                self.assertEqual(schema["widths"][field], width)
            for side in ("pre", "post"):
                self.assertTrue(set(original["edge"][side]) <= set(schema["edge"][side]))
                self.assertTrue(set(SCHEMA["edge"][side]) <= set(schema["edge"][side]))
                self.assertEqual(set(schema["edge"][side]), set(schema["widths"]))
            for key in ("period_ps", "settled_ps", "pin", "record_bits", "timing", "public_loader"):
                self.assertEqual(schema[key], original[key])
            for field in ("armed", "loading", "executable_valid"):
                self.assertIn(field, schema["continuity"])
            self.assertEqual(set(schema["widths"]) - set(original["widths"]),
                             set(schema["watchdog_supplement"]["added_raw_fields"]))

    def test_schema_contract_cases_share_one_explicit_applicability(self):
        contract = json.loads((HERE / "watchdog" / "adapter-contract.json").read_text())
        self.assertEqual(SCHEMA["static_decode_applicability"], contract["decode_applicability"])
        for field in ("authority", "raw_fields", "native_bindings"):
            self.assertEqual(SCHEMA["watchdog_host_scope"][field],
                             contract["host_legality_applicability"][field])
        self.assertEqual(contract["host_legality_applicability"]["fixed_edges"]["A32"]
                         ["post_host_one_edge_ids"], [10])
        self.assertEqual(contract["host_legality_applicability"]["fixed_edges"]["C128"]
                         ["post_host_one_edge_ids"], [20, 22])
        for filename in w.CASE_HASHES:
            case = json.loads((HERE / "watchdog" / "cases" / filename).read_text())
            self.assertEqual(case["decode_applicability"], SCHEMA["static_decode_applicability"])
            self.assertEqual(case["host_legality_applicability"], contract["host_legality_applicability"])

    def test_registered_loader_state_continuity_is_literal_not_a_host_mask(self):
        for field in ("armed", "loading", "executable_valid"):
            for raw in ("1", "x", "z"):
                records = [*copy.deepcopy(self.pins), *copy.deepcopy(self.edges)]
                for seq, record in enumerate(records):
                    record["seq"] = seq
                records[-1]["pre"][field] = raw
                bad = w.Checks()
                w.sparse_envelope(records, SCHEMA, [1, 2], bad)
                self.assertTrue(any("adjacent-edge continuity " + field in e for e in bad.errors))

    def receipt_fixture(self):
        case = {"case_id": "a32-watchdog-2m", "branch": "A32"}
        source = self.root / "native_assertions.sv"
        source.write_text("// synthetic source hash binding only; never compiled\n")
        log = self.root / "native.log"
        lines = ["WATCHDOG_ASSERTIONS_PASS case=a32-watchdog-2m old_run_edges=2000000 failures=0"]
        for name in w.ASSERTION_GROUPS:
            line = "WATCHDOG_ASSERTION_GROUP name=%s evaluated_run_edges=2000000 failures=0" % name
            if name == "pending_cancel_tail":
                line += " evaluated_tail_edges=20"
            lines.append(line)
        lines.append("WATCHDOG_COUNTS case=a32-watchdog-2m requests=285715 actions=285714 tail_edges=20 callback_records=2")
        log.write_text("\n".join(lines) + "\n")
        def bound(path):
            return dict(path=str(path), sha256=w.digest(path))
        groups = {name: dict(evaluated_run_edges=2000000, failures=0) for name in w.ASSERTION_GROUPS}
        groups["pending_cancel_tail"]["evaluated_tail_edges"] = 20
        receipt = dict(schema="g201-ac-watchdog-native-assertion-receipt-v1", case=case["case_id"],
                       branch="A32", run_edges=2000000, first_run_edge_id=11, last_run_edge_id=2000010,
                       tail_edges_checked=20, callback_policy=w.CALLBACK_POLICY, public_callback_records=2,
                       assertion_groups=groups, testbench_source=bound(source), raw_success_log=bound(log),
                       simulation_exit=dict(exit_code=0, stdout_log=bound(log)))
        manifest = dict(sources=[dict(role="testbench", **bound(source))],
                        commands=[dict(role="simulation", exit_code=0, stdout_log=bound(log))])
        return receipt, manifest, {"native_log": log}, case

    def test_native_assertion_receipt_positive_and_failures(self):
        receipt, manifest, paths, case = self.receipt_fixture()
        path = self.root / "receipt.json"
        path.write_text(json.dumps(receipt))
        checks = w.Checks()
        w.check_native_receipt(path, manifest, paths, case, 4, self.pins, checks)
        self.assertEqual(checks.errors, [])
        mutations = [lambda r: r["assertion_groups"]["elapsed_run_epoch"].update(failures=1),
                     lambda r: r["assertion_groups"]["fetch_pattern_bounds"].update(evaluated_run_edges=1999999),
                     lambda r: r["simulation_exit"].update(exit_code=1),
                     lambda r: r.update(testbench_source={**r["testbench_source"], "sha256": "0" * 64}),
                     lambda r: r.update(public_callback_records=1)]
        for mutate in mutations:
            changed = copy.deepcopy(receipt)
            mutate(changed)
            path.write_text(json.dumps(changed))
            checks = w.Checks()
            w.check_native_receipt(path, manifest, paths, case, 4, self.pins, checks)
            self.assertTrue(checks.errors)

    def test_native_raw_count_mismatch_rejected_even_with_rebound_hashes(self):
        receipt, manifest, paths, case = self.receipt_fixture()
        log = paths["native_log"]
        text = log.read_text()
        log.write_text(text.replace("name=elapsed_run_epoch evaluated_run_edges=2000000",
                                    "name=elapsed_run_epoch evaluated_run_edges=1"))
        bound = dict(path=str(log), sha256=w.digest(log))
        receipt["raw_success_log"] = bound
        receipt["simulation_exit"]["stdout_log"] = bound
        manifest["commands"][0]["stdout_log"] = bound
        path = self.root / "receipt.json"
        path.write_text(json.dumps(receipt))
        checks = w.Checks()
        w.check_native_receipt(path, manifest, paths, case, 4, self.pins, checks)
        self.assertTrue(any("raw group/count/success" in error for error in checks.errors))

    def test_streaming_digest_exact_small_and_multiblock(self):
        for size in (0, 257, 3 * 1024 * 1024 + 79):
            content = (b"0123456789abcdef" * ((size + 15) // 16))[:size]
            path = self.root / "hash.bin"
            path.write_bytes(content)
            self.assertEqual(w.digest(path), hashlib.sha256(content).hexdigest())
            self.assertEqual(w.common.digest(path), hashlib.sha256(content).hexdigest())
            self.assertEqual(w.common._helpers.digest(path), hashlib.sha256(content).hexdigest())


if __name__ == "__main__":
    unittest.main()
