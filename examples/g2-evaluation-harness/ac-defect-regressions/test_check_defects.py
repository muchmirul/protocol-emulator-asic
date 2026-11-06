#!/usr/bin/env python3
"""Fabricated finite checker sensitivity, NOT HDL/native execution or coverage."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_defects", HERE / "check_defects.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
SCHEMA = json.loads(check.SCHEMA.read_text())
ARTIFACT_ROOT = Path("/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent-defect-regressions/synthetic-checker-unit-temp")


def put(values, **fields):
    values.update({name: check.binary(value, SCHEMA["widths"][name]) for name, value in fields.items()})


def blank(**fields):
    values = {name: "0" * width for name, width in SCHEMA["widths"].items()}
    put(values, **fields)
    return values


def finite_pairs(case, image):
    """Fabricate only the two-row finite examples; not an ISA interpreter."""
    f = case["fixture"]
    width = 4 if case["branch"] == "A32" else 16
    first, terminal = width + 3, f["run_edges"]
    start = 6 + len(image) + len(f["tx_bytes"])
    end = start + terminal
    state = blank(raw=255, observed=255)
    edges = []
    for eid in range(1, end + 21):
        tick = eid - start
        pre = state.copy()
        pulse = next((ev for ev in f["host_events"] if ev["after_run_tick"] == tick - 1), {})
        put(pre, clear=int(eid <= 2), begin_load=int(eid == 3),
            image_we=int(4 <= eid < 4 + len(image)),
            tx_we=int(4 + len(image) <= eid < 4 + len(image) + len(f["tx_bytes"])),
            seal=int(eid == 4 + len(image) + len(f["tx_bytes"])),
            arm=int(eid == 5 + len(image) + len(f["tx_bytes"])), start=int(eid == start),
            stop=0, rx_re=int(end + 5 <= eid <= end + 20) or pulse.get("rx_re", 0),
            fire=int(case["scenario"] == "runread-tx-response" and tick == first),
            reject_now=int(tick == terminal), reject_reason=19 if tick == terminal else 0,
            global_veto=int(tick == terminal), tx_request=int(case["scenario"] == "runread-tx-response" and tick == first),
            fetch_request=int(tick == 1 or (terminal > first and tick == terminal)),
            fetch_address=width if tick > first else 0, now22=max(1, tick),
            static_illegal=int(case["scenario"].startswith("fault") and tick == first), static_bounds=0,
            rx_read_address=eid - end - 5 if eid > end + 4 else 0)
        if pre["image_we"] == "1":
            put(pre, image_address=eid - 4, image_data=image[eid - 4])
        if pre["tx_we"] == "1":
            put(pre, tx_address=0, tx_input=166)
        if pre["arm"] == "1":
            put(pre, arm_tx_count=len(f["tx_bytes"]), arm_rx_capacity=0)
        if pre["start"] == "1":
            put(pre, entry_row=0, initial_value=0, initial_oe=1, drive_allow=1, open_drain=0)
        post = pre.copy()
        put(post, observed=int(pre["raw"], 2), fetch_read=0)
        if tick == 0:
            put(post, running=1, pin_oe=1, raw=254, held_valid=0, pc=0)
        if 1 <= tick <= terminal:
            put(post, run_ticks=tick, fetch_response_valid=0)
            if 2 <= tick <= width + 1:
                lane = tick - 2
                put(post, fetch_read=1, fetch_read_address=lane, fetch_response_valid=1,
                    fetch_response_lane=lane, fetch_response_data=image[lane])
            if 3 <= tick <= width + 2:
                put(post, fetch_assembled=tick - 2)
            if tick == width + 2:
                put(post, held_valid=1, row=int(case["manual_record_words_hex"][0], 16))
            if terminal > first and tick == first:
                put(post, pc=width, held_valid=0, tx_pending=1)
            if tick == terminal:
                put(post, running=0, fault=1, reason=19, held_valid=0, fetch_busy=0,
                    fetch_response_valid=0, tx_pending=0, pin_oe=0, raw=255)
        edges.append(dict(kind="edge", seq=0, edge_id=eid, time_ps=25001 + (eid - 1) * 50000, pre=pre, post=post))
        state = post.copy()
    capture = dict(edge_count=len(edges), terminal_tail_edges=4, first_time_ps=25001, last_time_ps=edges[-1]["time_ps"])
    return edges, capture, start


def public_records(edges):
    initial = {key: edges[0]["pre"][key] for key in check.cc._helpers.PIN_FIELDS}
    records = [dict(kind="pin", seq=0, time_ps=0, **initial)]
    pins = [records[0]]
    previous = initial
    for edge in edges:
        public = {key: edge["post"][key] for key in check.cc._helpers.PIN_FIELDS}
        if public != previous:
            pin = dict(kind="pin", seq=len(records), time_ps=edge["time_ps"] - 1, **public)
            records.append(pin)
            pins.append(pin)
            previous = public
        edge["seq"] = len(records)
        records.append(edge)
    return records, pins


def write_vcd(path, edges, pins):
    mapping = {field: "synthetic." + field for field in check.cc._helpers.PUBLIC_VCD}
    codes = {field: chr(33 + index) for index, field in enumerate(mapping)}
    lines = ["$timescale 1ps $end", "$scope module synthetic $end"]
    for field, code in codes.items():
        width = 1 if field == "clk" else SCHEMA["widths"][field]
        lines.append("$var wire %d %s %s $end" % (width, code, field))
    lines += ["$upscope $end", "$enddefinitions $end", "#0", "0" + codes["clk"]]
    lines += ["b" + pins[0][key] + " " + codes[key] for key in check.cc._helpers.PIN_FIELDS]
    by_time = {pin["time_ps"]: pin for pin in pins[1:]}
    for edge in edges:
        stamp = edge["time_ps"] - 1
        lines += ["#" + str(stamp), "1" + codes["clk"]]
        if stamp in by_time:
            lines += ["b" + by_time[stamp][key] + " " + codes[key] for key in check.cc._helpers.PIN_FIELDS]
        lines += ["#" + str(stamp + 1), "#" + str(stamp + 25000), "0" + codes["clk"]]
    path.write_text("\n".join(lines) + "\n")
    return mapping


class DefectSensitivity(unittest.TestCase):
    def setUp(self):
        ARTIFACT_ROOT.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="synthetic-not-hdl-", dir=ARTIFACT_ROOT)
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)

    def clean(self, checks):
        self.assertEqual(checks.errors, [])

    def load(self, name):
        checks = check.Checks()
        result = check.load_case(HERE / "cases" / (name + ".json"), checks)
        self.clean(checks)
        return result

    def bundle(self, name):
        case, program, image = self.load(name)
        edges, capture, start = finite_pairs(case, image)
        records, pins = public_records(edges)
        def file(name, text):
            path = self.directory / name
            path.write_text(text)
            return path
        log = file("synthetic-only.log", "SYNTHETIC CHECKER FIXTURE; NEVER EXECUTED AS PRODUCER\n")
        paths = dict(program=program, config=HERE / "cases" / (name + ".json"), expectations=HERE / "cases" / (name + ".json"), schema=check.SCHEMA)
        paths["image_bin"] = self.directory / "image.bin"
        paths["image_bin"].write_bytes(image)
        paths["image_hex"] = file("image.hex", "\n".join("%02x" % byte for byte in image) + "\n")
        paths["image_rows"] = file("image.rows.hex", "\n".join(case["manual_record_words_hex"]) + "\n")
        width = 4 if case["branch"] == "A32" else 16
        rows = [dict(index=index, byte_offset=index * width, **({"word":int(word, 16)} if width == 4 else {"word_hex":word}))
                for index, word in enumerate(case["manual_record_words_hex"])]
        paths["image_metadata"] = file("image.meta.json", json.dumps(dict(source_sha256=check.digest(program),
            image_sha256=check.hashlib.sha256(image).hexdigest(), raw_source_sha256=check.digest(program),
            source_kind="raw_record_words_hex", official_assembler_accepted=False,
            capacity_bytes=128, row_count=2, image_bytes=len(image), rows=rows)))
        paths["trace"] = file("trace.jsonl", "".join(json.dumps(record) + "\n" for record in records))
        paths["vcd"] = self.directory / "trace.vcd"
        mapping = write_vcd(paths["vcd"], edges, pins)
        paths["profile"] = HERE / "common-profile-before-implementation.json"
        paths["cost"] = file("cost.json", json.dumps(dict(categories={key:dict(scope="synthetic not hardware") for key in check.cc._helpers.CATEGORIES},
            whole_system_unknowns={key:None for key in check.cc._helpers.UNKNOWN_COSTS}, mapped_area_claim=False)))
        synthetic_tool = file("synthetic-tool.txt", "SYNTHETIC TOOL IDENTITY; NOT EXECUTED\n")
        paths["tool_identity"] = file("tools.json", json.dumps(dict(tools=[dict(snapshot=str(synthetic_tool),
            sha256=check.digest(synthetic_tool), resolved=str(synthetic_tool))], environment_limits=["unit sensitivity only"])))
        paths.update(native_log=log, compile_log=log)
        def bound(path, **fields):
            return dict(path=str(path), sha256=check.digest(path), **fields)
        sources = [bound(path, role="checker" if path.name == "check_defects.py" else "independent")
                   for path in HERE.rglob("*") if path.is_file() and "__pycache__" not in path.parts]
        hardware = json.loads((HERE / "required-hardware-identities.json").read_text())[case["branch"]]
        bound_hardware = [bound(HERE / item["relative"], role=role) for role, item in hardware.items()]
        sources += bound_hardware + [bound(log, role="testbench")]
        command = dict(command="synthetic-not-executed iverilog " + " ".join(source["path"] for source in bound_hardware) + " " + str(log), exit_code=0,
            started_utc="2026-11-04T00:00:01Z", finished_utc="2026-11-04T00:00:02Z", stdout_log=bound(log), stderr_log=bound(log))
        manifest = dict(schema="g201-ac-execution-attempt-v1", branch=case["branch"], case=name, native_exit_code=0,
            frozen_utc="2026-11-04T00:00:00Z", commands=[command] * 3, sources=sources,
            artifacts={role:bound(path) for role, path in paths.items()}, capture=capture, vcd_signals=mapping)
        manifest_path = file("manifest.json", json.dumps(manifest))
        return case, image, edges, pins, start, paths, manifest, manifest_path

    def test_all_ten_finite_checkers_positive_synthetic_not_hdl(self):
        for branch in ("a32", "c128"):
            for scenario in check.SCENARIOS:
                with self.subTest(branch=branch, scenario=scenario):
                    *unused, manifest_path = self.bundle(branch + "-" + scenario)
                    result = check.check_attempt(manifest_path, HERE / "cases" / (branch + "-" + scenario + ".json"))
                    self.assertEqual(result["errors"], [])

    def test_fault_reason_fire_and_stamp_corruptions(self):
        for name in ("a32-fault00", "c128-fault01", "a32-fault-unused11", "c128-fault-unused11"):
            case, image, edges, pins, start, *unused = self.bundle(name)
            term = edges[start + case["fixture"]["run_edges"] - 1]
            put(term["pre"], fire=1, global_veto=0)
            put(term["post"], reason=17, E=7)
            checks = check.Checks()
            check.check_execution(edges, case, start, checks)
            for text in ("atomic priority fire", "atomic priority global_veto", "terminal13 reason", "fault cannot stamp E"):
                self.assertTrue(any(text in error for error in checks.errors), text)

    def test_runread_gpio_and_pending_tx_cancel_sensitivity(self):
        for branch in ("a32", "c128"):
            case, image, edges, pins, start, *unused = self.bundle(branch + "-runread-tx-response")
            term = edges[start + case["fixture"]["run_edges"] - 1]
            put(term["post"], tx_response_valid=1, tx_data=166, consumed_tx=1, shift=166, driven=1)
            checks = check.Checks()
            check.check_execution(edges, case, start, checks)
            for field in ("tx_response_valid", "tx_data", "consumed_tx", "shift", "driven"):
                self.assertTrue(any("write through veto " + field in error for error in checks.errors), field)
            case, image, edges, pins, start, *unused = self.bundle(branch + "-runread-gpio")
            put(edges[start + case["fixture"]["run_edges"] - 1]["post"], pin_value=1, pin_oe=1)
            checks = check.Checks()
            check.check_execution(edges, case, start, checks)
            self.assertTrue(any("write through veto pin_value" in error for error in checks.errors))

    def test_fixed_time_controls_no_pc_or_fire_stimulus(self):
        case, image, edges, pins, start, paths, manifest, unused = self.bundle("c128-runread-tx-response")
        put(edges[start + 19]["pre"], rx_re=0)
        put(edges[start + 18]["pre"], rx_re=1)
        checks = check.Checks()
        check.check_loader(edges, manifest, case, image, checks)
        self.assertTrue(any("fixed public control schedule rx_re" in error for error in checks.errors))
        checks = check.Checks()
        check.check_loader(edges[:-1], manifest, case, image, checks)
        self.assertTrue(any("complete unfiltered capture" in error for error in checks.errors))

    def test_bytepc_oldheld_finalfill_and_raw_image_sensitivity(self):
        case, image, edges, pins, start, paths, manifest, unused = self.bundle("a32-fault01")
        checks = check.Checks()
        ticks = check.check_execution(edges, case, start, checks)
        put(ticks[6]["pre"], held_valid=1, fire=1)
        put(ticks[7]["pre"], row=0, pc=1)
        put(ticks[3]["pre"], fetch_response_data=255)
        checks = check.Checks()
        check.check_fetch(ticks, case, image, checks)
        for text in ("OLD held/bytePC", "complete OLD raw row", "OLD lane only", "no final-fill bypass"):
            self.assertTrue(any(text in error for error in checks.errors), text)
        paths["image_bin"].write_bytes(bytes([image[0] ^ 1]) + image[1:])
        checks = check.Checks()
        check.check_images(paths, case, paths["program"], image, checks)
        self.assertTrue(any("binary raw image" in error for error in checks.errors))

    def test_terminal_release_elapsed_and_tail_prefix(self):
        case, image, edges, pins, start, *unused = self.bundle("c128-fault00")
        put(edges[-1]["post"], pin_oe=1, run_ticks=18, rx_count=1, tx_pending=1)
        checks = check.Checks()
        check.check_execution(edges, case, start, checks)
        for text in ("latch/release/prefix pin_oe", "latch/release/prefix run_ticks", "latch/release/prefix rx_count", "automatic veto tx_pending"):
            self.assertTrue(any(text in error for error in checks.errors), text)

    def test_manifest_hash_time_config_and_hierarchy_corruptions(self):
        case, image, edges, pins, start, paths, manifest, mp = self.bundle("a32-fault00")
        manifest["commands"][0]["started_utc"] = "2026-11-03T23:00:00Z"
        manifest["sources"] = [item for item in manifest["sources"] if not item["path"].endswith("finite-ledger.json")]
        manifest["artifacts"]["image_bin"]["sha256"] = "0" * 64
        mp.write_text(json.dumps(manifest))
        result = check.check_attempt(mp, HERE / "cases/a32-fault00.json")
        for text in ("predates unique freeze", "full frozen hierarchy/source join missing: finite-ledger.json", "sha256 mismatch"):
            self.assertTrue(any(text in error for error in result["errors"]), text)
        manifest["commands"][0]["command"] = "python check_defects.py running self-check"
        checks = check.Checks()
        check.check_hierarchy(manifest, HERE / "cases/a32-fault00.json", paths["program"], checks)
        self.assertTrue(any("exclude checker self-command" in error for error in checks.errors))

    def test_hardware_compile_join_and_raw_provenance(self):
        case, image, edges, pins, start, paths, manifest, unused = self.bundle("c128-fault00")
        manifest["commands"][0]["command"] = "unbound compile placeholder"
        checks = check.Checks()
        check.check_hierarchy(manifest, HERE / "cases/c128-fault00.json", paths["program"], checks)
        self.assertTrue(any("compile command must consume exact bound" in error for error in checks.errors))
        metadata = json.loads(paths["image_metadata"].read_text())
        metadata["official_assembler_accepted"] = True
        paths["image_metadata"].write_text(json.dumps(metadata))
        checks = check.Checks()
        check.check_images(paths, case, paths["program"], image, checks)
        self.assertTrue(any("explicit raw provenance" in error for error in checks.errors))

    def test_callbacks_time0_vcd_tail_and_xz_preserved(self):
        case, image, edges, pins, start, paths, manifest, unused = self.bundle("a32-runread-gpio")
        checks = check.Checks()
        check.cc.check_vcd(paths["vcd"], manifest["vcd_signals"], edges[:-1], pins[1:], SCHEMA, checks)
        self.assertTrue(any("omits native clock edges" in error for error in checks.errors))
        self.assertTrue(any("missing immediate callback" in error for error in checks.errors))
        self.assertIsNone(check.number("000x0000"))
        pre, post = blank(), blank()
        pre["shift"], post["shift"] = "xz" * 4, "xz" * 4
        pin = dict(kind="pin", seq=0, time_ps=0, **{key:post[key] for key in check.cc._helpers.PIN_FIELDS})
        event = dict(kind="edge", seq=1, edge_id=1, time_ps=25001, pre=pre, post=post)
        checks = check.Checks()
        check.cc.envelope([pin, event], SCHEMA, checks)
        self.clean(checks)
        pre["row"] = "0" * 127
        checks = check.Checks()
        check.cc.envelope([pin, event], SCHEMA, checks)
        self.assertTrue(any("four-state width row" in error for error in checks.errors))


    def callback_pairs(self):
        """Fabricated synchronous clear, drive, and release delta callbacks."""
        initial = blank(clear=1)
        for field in ("running", "pin_value", "pin_oe", "raw"):
            initial[field] = "x" * SCHEMA["widths"][field]
        cleared = blank(clear=1, raw=255)
        cleared["observed"] = "x" * 8
        starting = cleared.copy()
        put(starting, clear=0, start=1)
        driven = starting.copy()
        put(driven, running=1, pin_oe=1, raw=254, observed=255)
        stopping = driven.copy()
        put(stopping, start=0)
        released = stopping.copy()
        put(released, running=0, pin_oe=0, raw=255, observed=254)
        edges = [dict(kind="edge", seq=0, edge_id=index, time_ps=25001 + (index - 1) * 50000,
                      pre=pre, post=post)
                 for index, (pre, post) in enumerate(((initial, cleared), (starting, driven), (stopping, released)), 1)]
        fields = check.cc._helpers.PIN_FIELDS
        def public(values):
            return {field: values[field] for field in fields}
        records = [dict(kind="pin", seq=0, time_ps=0, **public(initial))]
        for edge in edges:
            intermediate = public(edge["post"])
            intermediate["raw"] = edge["pre"]["raw"]
            for values in (intermediate, public(edge["post"])):
                records.append(dict(kind="pin", seq=len(records), time_ps=edge["time_ps"] - 1, **values))
            edge["seq"] = len(records)
            records.append(edge)
        pins = [record for record in records if record["kind"] == "pin"]
        return records, edges, pins

    def test_first_synchronous_clear_unknown_only_and_known_post(self):
        for branch in ("a32", "c128"):
            case, image, edges, pins, start, paths, manifest, unused = self.bundle(branch + "-fault00")
            edges[0]["pre"]["running"] = "x"
            checks = check.Checks()
            check.check_loader(edges, manifest, case, image, checks)
            self.clean(checks)
            for index, side, value in ((0, "pre", "1"), (0, "pre", "z"),
                                       (0, "post", "1"), (0, "post", "x"),
                                       (1, "pre", "x"), (1, "pre", "1"),
                                       (len(edges) - 1, "pre", "1"), (len(edges) - 1, "pre", "x")):
                with self.subTest(branch=branch, edge=index + 1, side=side, value=value):
                    corrupt = copy.deepcopy(edges)
                    corrupt[index][side]["running"] = value
                    checks = check.Checks()
                    check.check_loader(corrupt, manifest, case, image, checks)
                    self.assertTrue(any("known offRUN running" in error or "fixed window running" in error
                                        for error in checks.errors), checks.errors)

    def test_un_debounced_four_state_callbacks_with_final_vcd_join(self):
        records, edges, pins = self.callback_pairs()
        before = copy.deepcopy(records)
        checks = check.Checks()
        check.cc.envelope(records, SCHEMA, checks)
        check.check_pins(edges, pins, checks)
        path = self.directory / "synthetic-delta-callbacks.vcd"
        mapping = write_vcd(path, edges, pins)
        check.cc.check_vcd(path, mapping, edges, pins, SCHEMA, checks)
        self.clean(checks)
        self.assertEqual(records, before)
        self.assertEqual(pins[0]["time_ps"], 0)
        self.assertEqual(pins[0]["running"], "x")
        self.assertEqual(pins[0]["raw"], "x" * 8)
        self.assertEqual(len(pins), 7)
        self.assertEqual([pin["raw"] for pin in pins[1::2]], ["x" * 8, "11111111", "11111110"])

    def test_final_callback_resolution_and_settled_wire_sensitivity(self):
        records, edges, pins = self.callback_pairs()
        for stamp in (25000, 75000, 125000):
            with self.subTest(final_timestamp=stamp):
                corrupt = copy.deepcopy(pins)
                final = next(pin for pin in reversed(corrupt) if pin["time_ps"] == stamp)
                final["raw"] = "x" * 8
                checks = check.Checks()
                check.check_pins(edges, corrupt, checks)
                self.assertTrue(any("final same-time callback actual resolved wire" in error for error in checks.errors))
        for side in ("pre", "post"):
            with self.subTest(settled_side=side):
                corrupt = copy.deepcopy(edges)
                corrupt[-1][side]["raw"] = "00000000"
                checks = check.Checks()
                check.check_pins(corrupt, pins, checks)
                self.assertTrue(any("actual resolved pullup wires" in error for error in checks.errors))
        checks = check.Checks()
        check.check_pins(edges, pins[:-1], checks)
        self.assertTrue(any("final same-time callback actual resolved wire" in error for error in checks.errors))

    def test_final_callback_independent_vcd_and_time0_sensitivity(self):
        records, edges, pins = self.callback_pairs()
        path = self.directory / "synthetic-native-endpoints.vcd"
        mapping = write_vcd(path, edges, pins)
        corrupt = copy.deepcopy(pins)
        put(corrupt[-1], pin_value=1, pin_oe=1, raw=255)
        checks = check.Checks()
        check.check_pins(edges, corrupt, checks)
        self.clean(checks)
        check.cc.check_vcd(path, mapping, edges, corrupt, SCHEMA, checks)
        self.assertTrue(any("callback/native resolved tuple mismatch" in error for error in checks.errors))
        checks = check.Checks()
        check.check_pins(edges, pins[1:], checks)
        self.assertTrue(any("initial immediate public callback at time0" in error for error in checks.errors))
        checks = check.Checks()
        check.cc.check_vcd(path, mapping, edges, pins[1:], SCHEMA, checks)
        self.assertTrue(any("missing immediate callback" in error for error in checks.errors))


if __name__ == "__main__":
    unittest.main(verbosity=2)
