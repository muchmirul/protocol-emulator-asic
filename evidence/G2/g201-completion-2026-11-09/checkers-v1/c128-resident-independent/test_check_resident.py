#!/usr/bin/env python3
"""Synthetic checker sensitivity only; no native run, DUT, assembler or outcomes."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent


def load_public(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checker = load_public("resident_checker_under_test", "check_resident.py")
fields = load_public("resident_preregistered_fields", "fields.py")
CASE = json.loads((ROOT / "cases/byte-nine-paths.json").read_text())


def bits(**values):
    return {name: format(value, "b") for name, value in values.items()}


def semantic_example():
    """Literal six-edge ledger, not a state-transition or hardware model."""
    case = {"expected": {
        "terminal": {"tick": 4, "running": 0, "done": 1, "fault": 0,
                     "reason": 1, "run_ticks": 4, "rx_count": 1},
        "rx_prefix": [0xA5],
        "events": {
            "fire": {"fields": ["fire"], "ticks": [1, 3, 4]},
            "serial_shift": {"fields": ["fire", "serial_shift"], "ticks": [3]},
            "tx_response": {"fields": ["tx_response_fire"], "ticks": [2]},
            "retire": {"fields": ["fire", "retire_intent"], "ticks": [4]},
        },
        "tracks": {
            "shift": {"first": 1, "last": 3, "changes": [[1, 166], [3, 77]]},
            "tx_response_valid": {"first": 0, "last": 4,
                                  "changes": [[0, 0], [2, 1], [3, 0]]},
            "rx_count": {"first": 0, "last": 4, "changes": [[0, 0], [3, 1]]},
        },
        "assertions": [
            {"tick": 2, "pre": {"tx_response_valid": 0},
             "post": {"tx_response_valid": 1}},
            {"tick": 3, "pre": {"shift": 166}, "post": {"shift": 77}},
        ],
    }}
    # tick, pre shift, post shift, pre response, post response, pre RX, post RX
    table = [(0, 0, 0, 0, 0, 0, 0), (1, 0, 166, 0, 0, 0, 0),
             (2, 166, 166, 0, 1, 0, 0), (3, 166, 77, 1, 0, 0, 1),
             (4, 77, 77, 0, 0, 1, 1), (5, 77, 77, 0, 0, 1, 1)]
    edges = []
    for tick, old_shift, new_shift, old_valid, new_valid, old_rx, new_rx in table:
        pre = bits(running=int(1 <= tick <= 4), run_ticks=max(0, min(tick - 1, 4)),
                   now22=tick, shift=old_shift, tx_response_valid=old_valid,
                   rx_count=old_rx, rx_read_valid=0, fire=int(tick in (1, 3, 4)),
                   serial_shift=int(tick == 3), tx_response_fire=int(tick == 2),
                   retire_intent=int(tick == 4), global_veto=0, reject_now=0)
        post = bits(running=int(tick < 4), done=int(tick >= 4), fault=0,
                    reason=int(tick >= 4), run_ticks=min(tick, 4), shift=new_shift,
                    tx_response_valid=new_valid, rx_count=new_rx,
                    D=0, L=0, due_valid=0, limit_valid=0, loop0=0, loop1=0,
                    cmask=0, cvalue=0, rx_read_valid=0, held_valid=0,
                    fetch_busy=0, fetch_response_valid=0, rx_pending=0, tx_pending=0,
                    shift_valid=0, nbit=0, collect=0, driven=0, rx_snapshot=0,
                    consumed_tx=0, E=0, flag=0)
        edges.append({"edge_id": tick, "pre": pre, "post": post})
    return case, edges


def fixture_example():
    """Small public-loader/front-end/RX projection; timeline is tested separately."""
    case = {"manual_image_hex": "00", "entry_row": 0,
            "fixture": {"tx_bytes": [], "arm_rx_capacity": 2,
                        "initial_value": 0, "initial_oe": 0,
                        "drive_allow": 255, "open_drain": 0,
                        "run_edges": 2, "terminal_tail_edges": 1,
                        "rx_drain_addresses": [0, 1, 2]},
            "expected": {"rx_prefix": [0xA5, 0x3C]}}
    control_edges = {"clear": (1, 2), "begin_load": (3,), "seal": (5,),
                     "arm": (6,), "start": (7,)}
    edges = []
    for edge_id in range(1, 14):
        pre = bits(running=int(edge_id in (8, 9)), image_we=int(edge_id == 4),
                   image_address=0, image_data=0, tx_we=0, tx_address=0,
                   tx_input=0, arm_tx_count=0, arm_rx_capacity=2, entry_row=0,
                   initial_value=0, initial_oe=0, drive_allow=255, open_drain=0,
                   stop=0, rx_re=int(edge_id >= 11),
                   rx_read_address=max(0, edge_id - 11))
        pre.update({field: str(int(edge_id in ids))
                    for field, ids in control_edges.items()})
        pre.update(pin_value="00000000", pin_oe="00000000",
                   peer_value="00000000", peer_oe="00000000",
                   raw="11111111", observed="11111111")
        post = {"running": str(int(edge_id in (7, 8))),
                "pin_value": "00000000", "pin_oe": "00000000",
                "peer_value": "00000000", "peer_oe": "00000000",
                "raw": "11111111", "observed": "11111111"}
        if edge_id in (1, 2):
            post.update(done="0", fault="0", run_ticks="0")
        if edge_id == 8:
            pre.update(pin_oe="00000001", raw="11111110")
            post["observed"] = "11111110"
        if edge_id == 9:
            pre["observed"] = "11111110"
        if edge_id >= 11:
            post["rx_read_valid"] = str(int(edge_id < 13))
            post["rx_read_data"] = "xxxxxxxx" if edge_id == 13 else format({11: 0xA5, 12: 0x3C}[edge_id], "b")
        edges.append({"edge_id": edge_id, "pre": pre, "post": post})
    return case, edges


class ResidentSensitivityTests(unittest.TestCase):
    def test_number_preserves_unknowns(self):
        for text, expected in (("0", 0), ("1", 1), ("00000101", 5), ("11111111", 255)):
            with self.subTest(text=text):
                self.assertEqual(checker.number(text), expected)
        for text in ("x", "z", "01x0", "1z11", "XZ", "Zx"):
            with self.subTest(unknown=text):
                self.assertIsNone(checker.number(text))

    def test_resolved_contention_open_drain_release_and_unknowns(self):
        # An OD released phase has OE=0; even X data must not drive the wire.
        vectors = [("0", "0", "0", "0", "1"),
                   ("0", "1", "1", "0", "0"),
                   ("z", "1", "0", "0", "1"),
                   ("x", "0", "z", "1", "1"),
                   ("1", "1", "0", "1", "x"),
                   ("0", "1", "0", "1", "0"),
                   ("1", "1", "1", "1", "1"),
                   ("x", "1", "0", "0", "x"),
                   ("0", "x", "0", "0", "x"),
                   ("z", "x", "0", "0", "1"),
                   ("1", "z", "0", "0", "x"),
                   ("Z", "1", "Z", "1", "1")]
        for own, own_oe, peer, peer_oe, expected in vectors:
            with self.subTest(drivers=(own, own_oe, peer, peer_oe)):
                self.assertEqual(checker.resolved({"pin_value": own, "pin_oe": own_oe,
                                                  "peer_value": peer, "peer_oe": peer_oe}), expected)

    def test_independent_fields_match_preregistered_words_and_bytes(self):
        def byte(nxt, push=0, load=0, collect=0, drive=0, direction=0, literal=0):
            return dict(kind="BYTE", next=nxt, alt=nxt, push_rx=push, load_kind=load,
                        collect=collect, drive_after=drive, dir=direction, literal=literal)

        def phase(nxt):
            pulse = dict(duration=1, drive_at=255, sample_at=0, pin=1, pin_cmd=0,
                         gate=0, origin=0, sample_mode=0, stamp_gate=0, route_cmd=0)
            return dict(kind="PHASE", next=nxt, alt=nxt, repeat_minus_one=3, dir=0,
                        input_src=1, tail_cond=0, tail_invert=0, exit_pin=1, exit_cmd=0,
                        phase0=dict(pulse), phase1=dict(pulse))

        rows = [byte(1, load=1), byte(2, load=2, literal=150),
                byte(3, load=1, drive=1, direction=1),
                byte(4, load=2, collect=1, drive=1, literal=166), phase(5),
                byte(6, push=1, load=1, collect=1), phase(7),
                byte(8, push=1, load=2, collect=1, literal=128), phase(9),
                byte(10, push=1, load=1, collect=1, drive=1), phase(11),
                byte(12, push=1, load=2, collect=1, drive=1, direction=1, literal=1),
                phase(13), byte(14, push=1),
                dict(kind="SCALAR", next=14, alt=14, op="END", stamp=0, reason=1)]
        packed = [fields.record(row) for row in rows]
        self.assertEqual([format(word, "032x") for word in packed],
                         CASE["manual_record_words_hex"])
        self.assertEqual(b"".join(word.to_bytes(16, "little") for word in packed),
                         bytes.fromhex(CASE["manual_image_hex"]))
        changed = dict(rows[1], literal=151)
        self.assertNotEqual(fields.record(changed), packed[1])

    def test_all_case_metadata_words_and_little_endian_images(self):
        case_paths = sorted((ROOT / "cases").glob("*.json"))
        self.assertEqual(len(case_paths), 20)
        for case_path in case_paths:
            with self.subTest(case=case_path.stem):
                case = json.loads(case_path.read_text())
                program = json.loads((case_path.parent / case["program"]).read_text())
                packed = [fields.record(row) for row in program["rows"]]
                self.assertEqual([format(word, "032x") for word in packed],
                                 case["manual_record_words_hex"])
                self.assertEqual(b"".join(word.to_bytes(16, "little") for word in packed),
                                 bytes.fromhex(case["manual_image_hex"]))

    def test_fixed_value_boundaries(self):
        track = {"changes": [[5, 17], [9, 34], [10, 51]]}
        with self.assertRaises(ValueError):
            checker.fixed_value(track, 4)
        for tick, expected in ((5, 17), (8, 17), (9, 34), (10, 51), (1000, 51)):
            with self.subTest(tick=tick):
                self.assertEqual(checker.fixed_value(track, tick), expected)

    def test_semantic_baseline_and_rejects_each_mutation(self):
        case, baseline = semantic_example()

        def run(edges):
            checks = checker.shared.Checks()
            by_tick = {edge["edge_id"]: edge for edge in edges}
            with patch.object(checker, "timeline", return_value=(by_tick, edges[0])), \
                 patch.object(checker, "check_fetch"), patch.object(checker, "check_fixture"):
                metrics = checker.check_semantics(edges, case, checks)
            return checks.errors, metrics

        errors, metrics = run(baseline)
        self.assertEqual(errors, [])
        self.assertEqual(metrics["rx_prefix"], [0xA5])
        mutations = [("oneedge", 2, "tx_response_valid", "1", "ledger pre"),
                     ("oldendpoint", 3, "shift", format(77, "b"), "fixed OLD track"),
                     ("unexpectedserial", 1, "serial_shift", "1", "exact accepted event serial_shift")]
        for name, tick, field, value, diagnostic in mutations:
            with self.subTest(mutation=name):
                changed = copy.deepcopy(baseline)
                changed[tick]["pre"][field] = value
                errors, _ = run(changed)
                self.assertTrue(errors)
                self.assertTrue(any(diagnostic in error for error in errors), errors)
        errors, _ = run([edge for edge in baseline if edge["edge_id"] != 3])
        self.assertTrue(errors)
        self.assertTrue(any("missing track tick 3" in error for error in errors), errors)

    def test_fixture_baseline_and_rx_prefix_frontend_sensitivity(self):
        case, baseline = fixture_example()

        def run(edges):
            checks = checker.shared.Checks()
            by_tick = {edge["edge_id"] - 7: edge for edge in edges if edge["edge_id"] >= 7}
            checker.check_fixture(edges, by_tick, by_tick[0], case, checks)
            return checks.errors

        self.assertEqual(run(baseline), [])
        mutations = [("rxprefix", 11, "rx_read_data", format(0xA4, "b"), "RX committed prefix byte"),
                     ("missingprefixvalid", 12, "rx_read_valid", "0", "RX committed prefix validity"),
                     ("pastprefixvalid", 13, "rx_read_valid", "1", "RX committed prefix validity"),
                     ("pastprefixdata", 13, "rx_read_data", "1", "RX invalid address preserves specified unknown data"),
                     ("oneedgefrontend", 8, "observed", "11111111", "one real front-end register")]
        for name, edge_id, field, value, diagnostic in mutations:
            with self.subTest(mutation=name):
                changed = copy.deepcopy(baseline)
                changed[edge_id - 1]["post"][field] = value
                errors = run(changed)
                self.assertTrue(errors)
                self.assertTrue(any(diagnostic in error for error in errors), errors)


class CompletionResidentPremiseTests(unittest.TestCase):
    def test_terminal_publication_after_run_falls_is_not_an_rx_commit(self):
        from unittest.mock import patch
        case, edges = semantic_example()
        case["expected"]["assertions"].append({"tick":4,"post":{"rx_read_valid":1,"rx_read_data":165}})
        edges[4]["post"].update(rx_read_valid="1", rx_read_data="10100101")
        by_tick = {edge["edge_id"]: edge for edge in edges}
        with patch.object(checker, "timeline", return_value=(by_tick, edges[0])), \
             patch.object(checker, "check_fetch"), patch.object(checker, "check_fixture"):
            good = checker.shared.Checks()
            checker.check_semantics(edges, case, good)
            self.assertEqual(good.errors, [])
            edges[3]["post"]["rx_read_valid"] = "1"
            bad = checker.shared.Checks()
            checker.check_semantics(edges, case, bad)
            self.assertTrue(any("POST RUN publication disabled" in error for error in bad.errors))

    def test_new_cancel_assertions_preserve_pre_and_clear_only_validity(self):
        for name in ("rx-prefix-stop-commit", "rx-prefix-run-read-commit", "rx-prefix-run-read-stop-priority"):
            case = json.loads((ROOT/"cases"/(name+".json")).read_text())
            assertion = case["expected"]["assertions"][-1]
            pre = {key: format(value, "b") for key, value in assertion["pre"].items()}
            post = {key: format(value, "b") for key, value in assertion["post"].items()}
            self.assertEqual([assertion["pre"][key] for key in ("nbit","collect","shift_valid")], [8,1,1])
            self.assertEqual([assertion["post"][key] for key in ("nbit","collect","shift_valid")], [0,0,0])
            self.assertEqual(assertion["post"]["shift"], 255)
            good = checker.shared.Checks()
            checker.compare(post, assertion["post"], good, "terminal")
            self.assertEqual(good.errors, [])
            for field in ("nbit","collect","shift_valid"):
                changed = dict(post)
                changed[field] = pre[field]
                bad = checker.shared.Checks()
                checker.compare(changed, assertion["post"], bad, "terminal")
                self.assertTrue(bad.errors)


if __name__ == "__main__":
    unittest.main()
