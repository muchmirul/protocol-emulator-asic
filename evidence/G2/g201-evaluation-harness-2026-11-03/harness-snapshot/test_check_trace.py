"""Hand-authored observational tests; no DUT or decoder used to derive outcomes."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import check_trace as c

CONTRACT = json.loads(Path(__file__).with_name("trace-contract.json").read_text())


def bits(n, width):
    return format(n, "0%db" % width)


def snapshot(side):
    return {name: "0" * c.WIDTHS[name] for name in CONTRACT["edge"][side]}


def edge(eid=1, tick=0):
    pre, post = snapshot("pre"), snapshot("post")
    pre.update(running="1", run_ticks=bits(tick, 21))
    post.update(running="1", run_ticks=bits(tick + 1, 21))
    return dict(kind="edge", seq=eid, edge_id=eid, time_ps=eid * 50000 + 1, pre=pre, post=post)


def follow(old, eid):
    result = edge(eid, c.value(old["post"]["run_ticks"]))
    for name in c.CONTINUOUS:
        result["pre"][name] = old["post"][name]
    return result


def pin(time=0):
    # P7 floats Z; P6 external X; P2 held0. No coercion is legitimate.
    return dict(kind="pin", seq=0, time_ps=time, pin_value="00000000", pin_oe="00000000",
                peer_oe="01000100", peer_value="0x000000", raw="zx111011", observed="zx111011")


def memory_trace():
    # Hand edges: byte request0 -> post response0 -> next old-byte assembly;
    # request1 overlaps assembly0; no scheduler or row execution is calculated.
    a = edge(1)
    a["pre"].update(image_request="1", image_address=bits(0, 8))
    a["post"].update(image_response_valid="1", image_response_data=bits(0xA6, 8))
    b = follow(a, 2)
    b["pre"].update(image_request="1", image_address=bits(1, 8))
    b["post"].update(image_response_valid="1", image_response_lane="001", image_response_data=bits(0x3D, 8))
    d = follow(b, 3)
    d["post"].update(image_response_lane="001", image_response_data=bits(0x3D, 8))
    return [a, b, d]


def tx_trace():
    # Hand three-edge lifetime: request -> pending -> valid -> old-data consume.
    row = bits((1 << 61) | (1 << 33), 64)
    image = list(int(row, 2).to_bytes(8, "little"))
    a = edge(1)
    a["pre"].update(active_valid="1", row=row, tx_request="1")
    a["post"].update(active_valid="1", tx_pending="1")
    b = follow(a, 2)
    b["pre"]["row"] = row
    b["post"].update(active_valid="1", tx_response_valid="1")
    d = follow(b, 3)
    d["pre"].update(row=row, fire="1", tx_data=bits(0xA6, 8))
    d["post"].update(shift=bits(0xA6, 8), consumed_tx=bits(1, 5))
    return [a, b, d], image


def witness_parts(scenario="happy"):
    # This intentionally sparse hand trace tests fixed expectations, not full
    # envelope/continuity. Actual native traces separately test that composition.
    entry = edge(1)
    entry["pre"]["running"] = "0"
    entry["post"]["run_ticks"] = bits(0, 21)
    epoch = entry["time_ps"] - 1
    data = edge(2, 11)
    data["pre"].update(tx_data=bits(0xA6, 8))
    data["post"].update(shift=bits(0xA6, 8), consumed_tx=bits(1, 5))
    action = edge(3, 29)
    action["pre"].update(shift=bits(0xA6, 8))
    if scenario == "stop":
        action["pre"]["stop"] = "1"
        action["post"].update(running="0", reason=bits(3, 8), shift=bits(0xA6, 8))
    else:
        action["pre"]["fire"] = "1"
        action["post"].update(shift=bits(0x4D, 8), driven="1", pin_oe=bits(1, 8), pin_value=bits(1, 8))
    final_tick = dict(happy=49, timeout=80, stop=30)[scenario]
    final = action if scenario == "stop" else edge(4, final_tick - 1)
    if scenario != "stop":
        final["post"].update(running="0", reason=bits(1 if scenario == "happy" else 17, 8),
                             done="1" if scenario == "happy" else "0", fault="1" if scenario == "timeout" else "0")
        if scenario == "timeout":
            final["pre"].update(observed="zx111111", wait_predicate="1", wait_expired="1", reject="1")
    operations = [(12, 0, "DATA")]
    if scenario != "stop":
        operations.append((30, 1, "ACT"))
    if scenario == "happy":
        operations += [(48, 2, "WAIT"), (49, 3, "TERM")]
    metrics = dict(entries=[entry], operations=[dict(tick=t, pc=p, label=l) for t, p, l in operations],
                   tx=[dict(request_edge=10, response_edge=11, consume_edge=12)])
    pins = [pin(epoch)]
    offsets = [(1757000, "1", "0"), (1767000, "0", "1"), (2257000, "1", "0")] if scenario == "happy" else ([(3999999, "1", "0")] if scenario == "timeout" else [])
    for offset, raw, peer in offsets:
        p = pin(epoch + offset)
        p["raw"] = p["raw"][:-3] + raw + p["raw"][-2:]
        p["observed"] = p["raw"]
        p["peer_oe"] = p["peer_oe"][:-3] + peer + p["peer_oe"][-2:]
        pins.append(p)
    edges = [entry, data, action] + ([] if scenario == "stop" else [final])
    return edges, pins, metrics


class TraceChecks(unittest.TestCase):
    def require_good(self, checks):
        self.assertEqual(checks.errors, [])

    def test_envelope_equal_time_four_states(self):
        records = [pin(50001), edge()]
        records[1]["seq"] = 1
        checks = c.Checks()
        c.check_envelope(records, CONTRACT, checks)
        self.require_good(checks)
        self.assertIsNone(c.value("x0000000"))
        self.assertIsNone(c.value("z"))

    def test_envelope_mutations(self):
        for mutate in (lambda r: r[1].update(seq=0), lambda r: r[1].update(time_ps=49999),
                       lambda r: r[1].update(edge_id=2), lambda r: r[1]["pre"].update(fire=1),
                       lambda r: r[1]["pre"].update(row="0"), lambda r: r[1].pop("post")):
            with self.subTest(mutate=mutate):
                records = [pin(50000), edge()]
                mutate(records)
                checks = c.Checks()
                c.check_envelope(records, CONTRACT, checks)
                self.assertTrue(checks.errors)

    def test_clock_unit(self):
        records = [pin(), edge(), edge(2, 1)]
        records[2]["seq"] = 2
        records[2]["time_ps"] = 100001000
        checks = c.Checks()
        c.check_envelope(records, CONTRACT, checks)
        self.assertTrue(any("clock period" in e for e in checks.errors))

    def test_registered_memory_handoff(self):
        checks = c.Checks()
        metrics = c.check_edges(memory_trace(), [0xA6, 0x3D] + [0] * 6, checks)
        self.require_good(checks)
        self.assertEqual([(x["request_edge"], x["response_edge"], x["assembly_edge"]) for x in metrics["memory"]], [(1, 1, 2), (2, 2, 3)])

    def test_memory_lane_missing_order_mutations(self):
        mutations = [lambda x: x[0]["post"].update(image_response_lane="001"),
                     lambda x: x[0]["post"].update(image_response_valid="0"),
                     lambda x: x[1]["pre"].update(image_response_lane="001"),
                     lambda x: x[1]["pre"].update(image_address=bits(2, 8)),
                     lambda x: x[0]["post"].update(image_response_data=bits(0xA7, 8))]
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                observations = memory_trace()
                mutate(observations)
                checks = c.Checks()
                c.check_edges(observations, [0xA6, 0x3D] + [0] * 6, checks)
                self.assertTrue(checks.errors)

    def test_tx_old_state_and_overlapping_stalls(self):
        observations, image = tx_trace()
        checks = c.Checks()
        metrics = c.check_edges(observations, image, checks)
        self.require_good(checks)
        self.assertEqual(metrics["tx"], [dict(request_edge=1, request_tick=1, response_edge=2, consume_edge=3)])
        self.assertEqual(metrics["stall_edge_counts"]["tx_response"], 2)
        self.assertEqual(metrics["stall_edge_counts"]["lookahead_unavailable"], 2)
        self.assertTrue(metrics["stall_counts_overlap"])

    def test_wrong_fire_oldpc_tx_response(self):
        for mutate in (lambda x: x[0]["pre"].update(fire="1"),
                       lambda x: x[2]["pre"].update(pc=bits(1, 5)),
                       lambda x: x[2]["pre"].update(tx_response_valid="0"),
                       lambda x: x[2]["post"].update(shift=bits(0x53, 8))):
            with self.subTest(mutate=mutate):
                observations, image = tx_trace()
                mutate(observations)
                checks = c.Checks()
                c.check_edges(observations, image, checks)
                self.assertTrue(checks.errors)

    def test_old_lookahead_source_required(self):
        e = edge()
        e["pre"].update(look_valid="1", look_pc=bits(1, 5), promote="1")
        e["post"].update(active_valid="1", pc=bits(1, 5))
        checks = c.Checks()
        c.check_edges([e], [0] * 16, checks)
        self.require_good(checks)
        e["pre"]["look_valid"] = "0"
        checks = c.Checks()
        c.check_edges([e], [0] * 16, checks)
        self.assertTrue(any("OLD lookahead" in m for m in checks.errors))

    def test_output_callbacks_cover_action_and_release(self):
        a, b, d = edge(), edge(2, 1), edge(3, 2)
        b["post"].update(pin_value="00000001", pin_oe="00000001")
        action = pin(100000)
        action.update(pin_value="00000001", pin_oe="00000001")
        release = pin(150000)
        raw_pulse = pin(127000)
        callbacks = [pin(0), action, raw_pulse, release]
        checks = c.Checks()
        c.check_output_callbacks([a, b, d], callbacks, checks)
        self.require_good(checks)
        for removed in (action, release):
            with self.subTest(removed=removed["time_ps"]):
                checks = c.Checks()
                c.check_output_callbacks([a, b, d], [p for p in callbacks if p is not removed], checks)
                self.assertTrue(checks.errors)
        action["pin_oe"] = "00000000"
        checks = c.Checks()
        c.check_output_callbacks([a, b, d], callbacks, checks)
        self.assertTrue(checks.errors)

    def test_complete_fixed_capture_window(self):
        # The hand fixture has edge1 at25ns, RUN entry edge39 at1925ns,
        # and final edge139 at6925ns. A terminal edge is not end-of-capture.
        edges = [dict(edge_id=i, time_ps=25001 + (i - 1) * 50000) for i in range(1, 140)]
        entries = [edges[38]]
        checks = c.Checks()
        c.check_capture_window(edges, entries, checks)
        self.require_good(checks)
        for tail in (edges[:88], edges[:-1], edges + [dict(edge_id=140, time_ps=6975001)]):
            with self.subTest(length=len(tail)):
                checks = c.Checks()
                c.check_capture_window(tail, entries, checks)
                self.assertTrue(checks.errors)
        checks = c.Checks()
        c.check_capture_window(edges, [dict(time_ps=1975001)], checks)
        self.assertTrue(checks.errors)

    def test_hand_witness_scenarios(self):
        for scenario in ("happy", "timeout", "stop"):
            with self.subTest(scenario=scenario):
                edges, pins, metrics = witness_parts(scenario)
                checks = c.Checks()
                c.check_witness(edges, pins, metrics, scenario, checks)
                self.require_good(checks)

    def test_hand_pulse_and_x_coercion_sensitivity(self):
        for mutation in ("drop", "x_zero", "high_zero", "timestamp", "fire_tick", "act_new_value"):
            with self.subTest(mutation=mutation):
                edges, pins, metrics = witness_parts()
                if mutation == "drop":
                    del pins[1]
                elif mutation == "x_zero":
                    for p in pins:
                        p["raw"] = p["raw"].replace("x", "0")
                        p["observed"] = p["raw"]
                elif mutation == "high_zero":
                    pins[1]["raw"] = "zx111011"
                    pins[1]["observed"] = pins[1]["raw"]
                elif mutation == "timestamp":
                    pins[1]["time_ps"] += 1
                elif mutation == "fire_tick":
                    metrics["operations"][0]["tick"] = 13
                else:
                    edges[2]["post"]["shift"] = bits(0x4C, 8)
                checks = c.Checks()
                c.check_witness(edges, pins, metrics, "happy", checks)
                self.assertTrue(checks.errors)

    def test_stop_forbidden_effect_and_timeout_tie(self):
        edges, pins, metrics = witness_parts("stop")
        edges[2]["post"].update(shift=bits(0x4D, 8), driven="1")
        checks = c.Checks()
        c.check_witness(edges, pins, metrics, "stop", checks)
        self.assertTrue(checks.errors)
        edges, pins, metrics = witness_parts("timeout")
        edges[-1]["pre"]["fire"] = "1"
        checks = c.Checks()
        c.check_witness(edges, pins, metrics, "timeout", checks)
        self.assertTrue(checks.errors)

    def test_manifest_identity_and_required_cost(self):
        # Mutated input files live only in this unittest temporary workspace;
        # the native invocation log/result directory is retained by the runner.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            payloads = {"trace.jsonl": "{}\n", "image.hex": "00\n" * 32,
                        "common.json": "{}", "contract.json": json.dumps(CONTRACT),
                        "cost.json": json.dumps(dict(schema="g201-cost-v1", categories={
                            k: dict(status="not_implemented", present_items=[], missing_items=["unknown"], missing_bits=None) for k in c.CATEGORIES}))}
            source_roles = {"examples/g2-connected-model/candidate-b/g2_b64.sv": "model",
                            "examples/g2-connected-model/g2_serial_slice.sv": "model",
                            "examples/g2-evaluation-harness/b64_observer.sv": "observer",
                            "examples/g2-evaluation-harness/b64_harness_tb.sv": "testbench",
                            "examples/g2-evaluation-harness/programs/observer-witness.json": "program_source",
                            "examples/g2-connected-model/candidate-b/assemble.py": "assembler"}
            build_records = []
            for source, role in source_roles.items():
                snapshot = "source/" + source
                text = "hand-authored frozen fixture: " + source
                payloads["build/" + snapshot] = text
                build_records.append(dict(source=source, snapshot=snapshot,
                    sha256=hashlib.sha256(text.encode()).hexdigest(), role=role))
            payloads["build/source-identity.json"] = json.dumps(build_records)
            for name, text in payloads.items():
                (base / name).parent.mkdir(parents=True, exist_ok=True)
                (base / name).write_text(text)
            manifest = dict(schema="g201-run-v1", trace_schema="g201-trace-v1", time_unit="ps", scenario="happy", clock_period_ps=50000, native_exit_code=0, limitations=["fixture only"], expected_image_bytes=32, image_artifact="image.hex", cost_artifact="cost.json", common_assumptions="common.json", trace_contract="contract.json", build_source_identity="build/source-identity.json")
            def refresh():
                roles = {"trace.jsonl": ["trace", "vcd", "native_log", "commands"],
                         "image.hex": ["image", "checker", "manifest_tool"],
                         "common.json": ["common_assumptions"], "contract.json": ["trace_contract"], "cost.json": ["cost"],
                         "build/source-identity.json": ["build_source_identity"]}
                roles.update({"build/" + record["snapshot"]: [record["role"]] for record in build_records})
                manifest["artifacts"] = [dict(path=n, role=role, sha256=hashlib.sha256((base / n).read_bytes()).hexdigest()) for n in payloads for role in roles[n]]
            refresh()
            checks = c.Checks()
            c.check_manifest(manifest, base, base / "trace.jsonl", checks)
            self.require_good(checks)
            for change in ("exit", "absent_exit", "artifact", "native_log", "unit", "cost", "zero_unknown",
                           "identity_absent", "snapshot_edit", "snapshot_rehash", "source_role", "missing_source_role", "identity_role"):
                with self.subTest(change=change):
                    mutated = copy.deepcopy(manifest)
                    if change == "exit": mutated["native_exit_code"] = 1
                    if change == "absent_exit": del mutated["native_exit_code"]
                    if change == "artifact": mutated["artifacts"].pop(0)
                    if change == "native_log": mutated["artifacts"] = [item for item in mutated["artifacts"] if item["role"] != "native_log"]
                    if change == "unit": mutated["time_unit"] = "ns"
                    if change == "identity_absent": del mutated["build_source_identity"]
                    if change == "identity_role":
                        mutated["artifacts"] = [item for item in mutated["artifacts"] if item["role"] != "build_source_identity"]
                    if change in ("snapshot_edit", "snapshot_rehash"):
                        target = "build/" + build_records[0]["snapshot"]
                        (base / target).write_text("mutated frozen source")
                        if change == "snapshot_rehash":
                            for item in mutated["artifacts"]:
                                if item["path"] == target:
                                    item["sha256"] = hashlib.sha256((base / target).read_bytes()).hexdigest()
                    if change == "source_role":
                        # Preserve each required role and each file hash but swap
                        # roles on two snapshots: set membership alone is weak.
                        a = next(item for item in mutated["artifacts"] if item["role"] == "observer")
                        b = next(item for item in mutated["artifacts"] if item["role"] == "testbench")
                        a["role"], b["role"] = b["role"], a["role"]
                    if change == "missing_source_role":
                        identity = copy.deepcopy(build_records)
                        identity[-1]["role"] = "model"
                        (base / "build/source-identity.json").write_text(json.dumps(identity))
                        for item in mutated["artifacts"]:
                            if item["path"] == "build/source-identity.json":
                                item["sha256"] = hashlib.sha256((base / item["path"]).read_bytes()).hexdigest()
                    if change in ("cost", "zero_unknown"):
                        cost = json.loads(payloads["cost.json"])
                        if change == "cost": del cost["categories"]["conditioning"]
                        else: cost["categories"]["conditioning"]["missing_bits"] = 0
                        (base / "cost.json").write_text(json.dumps(cost))
                        for item in mutated["artifacts"]:
                            if item["path"] == "cost.json": item["sha256"] = hashlib.sha256((base / "cost.json").read_bytes()).hexdigest()
                    checks = c.Checks()
                    c.check_manifest(mutated, base, base / "trace.jsonl", checks)
                    self.assertTrue(checks.errors)
                    for name, text in payloads.items():
                        (base / name).write_text(text)
            (base / "image.hex").write_text("01\n" * 32)
            checks = c.Checks()
            c.check_manifest(manifest, base, base / "trace.jsonl", checks)
            self.assertTrue(any("SHA256" in m for m in checks.errors))


if __name__ == "__main__":
    unittest.main()
