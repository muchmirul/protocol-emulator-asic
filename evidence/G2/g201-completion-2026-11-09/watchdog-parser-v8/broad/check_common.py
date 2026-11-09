#!/usr/bin/env python3
"""AUTHORING-ONLY independent finite input-prefix evidence checker.

No HDL execution, production assembler, DUT-derived ledger, or general interpreter.
The four supported cases are public source-field examples, not a coverage claim.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HELPER_PATH = ROOT / "check_trace.py"
_spec = importlib.util.spec_from_file_location("ac_smoke_artifact_helpers", HELPER_PATH)
_helpers = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_helpers)
Checks = _helpers.Checks
number = _helpers.number
binary = _helpers.binary
digest = _helpers.digest
bound_file = _helpers.bound_file
envelope = _helpers.envelope
check_vcd = _helpers.check_vcd

CASE_HASHES = {'a32-input-prefix-0.json': '576e9d476858762d720a874b7e8e6913330d8e5e32ebe9847a98536645eedf1c', 'a32-input-prefix-1.json': 'faa3fc113e791a99438259ce5606ceb8c6c47105c2abdf2b40c7a8db7ad61074', 'c128-input-prefix-0.json': '0072d5a8dc833d79374437334a05794f082bdd8ba0c5c5d540fdc9827792b380', 'c128-input-prefix-1.json': 'c04eda718886f58babd192fe1a835ec4389e1604dbb89a8181395dc6362a53b2'}
SOURCE_HASHES = {'a32-input-prefix.json': 'af8b900c9aa72b5773ac2c63483a4387ed30bc40039b979691fc1d11efe318b0', 'c128-input-prefix.json': '9103af821831bc75d91f8a8bbbb6c8edaa5843ba06b565cc3eadbf0f1b1bced1'}
SCHEMA_SHA256 = 'b4aba16dfc1dad9d8bbca7b49c2faccf56c5c14b8cdfeac5cb0f343f4be4930f'
EXPANDED_SCHEMA_SHA256 = '706173ea398a6d023c254e8aed1290180a76a6b8ac9ca11ee863ccc3a0abb3bd'
HELPER_SHA256 = '590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83'
WORDS = {'A32': ['b82007d0', '88400708', 'a0700083', '98800002', '58a00404', '50c0000f', '70e0024a', '09000018', '01300000', '19400100', '61600010', '39800004', '69a00016', '41c00000', '49e00000', 'a9f00002'], 'C128': ['011b801f400000000000000000000000', '0228801c200000000000000000000000', '033a40020c0000000000000000000000', '04498000080000000000000000000000', '05558010100000000000000000000000', '066500003c0000000000000000000000', '07970000280000000000000000000000', '08808000600000000000000000000000', '09904000000000000000000000000000', '0aa18004000000000000000000000000', '0bb60000400000000000000000000000', '0cc38000100000000000000000000000', '0db68000000000000000000000000000', '0ee40000000000000000000000000000', '0ff48000000000000000000000000000', '0ffac000080000000000000000000000']}


def manual_authority(branch, variant):
    """Literal fields and finite landmarks derived from the published 16 rows."""
    record_bytes = 4 if branch == "A32" else 16
    stride = record_bytes + 3
    rows = [
        dict(op="WCFG", next=1, busy_reason=0, gate_wait_limit=1000),
        dict(op="LIMITABS", next=2, tick=1800),
        dict(op="WAIT", next=3, cond=3, invert=0, stable_ticks=2, stamp=True),
        dict(op="TCLEAR", next=4, clear_due=0, clear_limit=1),
        dict(op="CMASK", next=5, mask=4, value=4),
        dict(op="CMP", next=6, cond=15, invert=0),
        dict(op="BRANCH", next=7, cond=10, invert=0, target=9),
        dict(op="GPIO", next=8, pin=0, value=1, oe=1),
        dict(op="NOP", next=9, stamp=True),
        dict(op="LIT_LOAD", next=10, literal=0, collect=1),
        dict(op="LSET", next=11, which=0, value=8),
        dict(op="SHIFT", next=12, src=4, dir=0),
        dict(op="LOOP", next=13, which=0, target=11),
        dict(op="RX_PUSH", next=14), dict(op="DROP", next=15),
        dict(op="END", next=15, reason=2, stamp=True),
    ]
    if branch == "C128":
        for row in rows:
            row.update(kind="SCALAR", alt=row.get("target", row["next"]), stamp=int(row.get("stamp", 0)))
            row.pop("target", None)
    order = [0, 1, 2, 3, 4, 5, 6] + ([] if variant else [7, 8])
    order += [9, 10] + [11, 12] * 8 + [13, 14, 15]
    ticks = [stride, 2 * stride] + [3 * stride + 9 + i * stride for i in range(len(order) - 2)]
    actions = [dict(tick=t, row=r, pc=r * record_bytes) for t, r in zip(ticks, order)]
    earliest = 3 * stride
    terminal = ticks[-1]
    fixture = dict(period_ps=50000, settled_ps=1, clear_edges=2, initial_value=0,
                   initial_oe=1, drive_allow=1, open_drain=0, tx_bytes=[], arm_rx_capacity=2,
                   initial_peer_value=4 * variant, initial_peer_oe=6,
                   peer_events=[dict(after_run_tick=earliest + delta, peer_value=4 * variant + value,
                                     peer_oe=6) for delta, value in ((1, 2), (3, 0), (5, 2))],
                   run_edges=terminal, terminal_tail_edges=4, rx_drain_addresses=list(range(16)))
    expected = dict(actions=actions, wait_first_match_ticks=[earliest + 3, earliest + 7],
                    wait_reset_tick=earliest + 5, wait_complete_tick=earliest + 9,
                    wait_earliest_action_tick=earliest, branch_tick=actions[6]["tick"],
                    branch_taken=bool(variant), F_after_CMP=variant, E_after_WAIT=earliest + 7,
                    E_terminal=terminal, shift_ticks=[a["tick"] for a in actions if a["row"] == 11],
                    loop_ticks=[a["tick"] for a in actions if a["row"] == 12],
                    rx_snapshot_tick=ticks[-3], rx_commit_tick=ticks[-3] + 1, rx_byte=255 * variant,
                    terminal=dict(tick=terminal, running=0, done=1, fault=0, reason=2,
                                  run_ticks=terminal, rx_count=1, consumed_tx=0, pin_value=0, pin_oe=0),
                    observations=dict(input_pin=1, condition_pin=2,
                         rule="raw public peer change at falling edge after p is sampled at p+1 and first consumed old at p+2"))
    return dict(rows=rows, record_bytes=record_bytes, fixture=fixture, expected=expected,
                image=b"".join(int(w, 16).to_bytes(record_bytes, "little") for w in WORDS[branch]),
                capacity_bytes=128 if branch == "A32" else 256)


def load_case(case_path, checks):
    path = Path(case_path).resolve()
    checks.need(path.name in CASE_HASHES, "unsupported case filename")
    if path.name not in CASE_HASHES:
        raise ValueError("only four input-prefix cases are supported")
    checks.need(digest(path) == CASE_HASHES[path.name], "selected frozen case changed")
    case = json.loads(path.read_text())
    branch = "A32" if path.name.startswith("a32-") else "C128"
    variant = int(path.stem[-1])
    manual = manual_authority(branch, variant)
    checks.need(case.get("case_id") == path.stem and case.get("branch") == branch, "case identity")
    checks.need(case.get("fixture") == manual["fixture"], "case exact public fixture")
    checks.need(case.get("expected") == manual["expected"], "case finite manual landmarks")
    checks.need(case.get("capacity_bytes") == manual["capacity_bytes"] and case.get("entry_row") == 0,
                "case capacity/entry")
    checks.need(case.get("manual_record_words_hex") == WORDS[branch], "case manual field words")
    checks.need(case.get("manual_image_hex") == manual["image"].hex(), "case manual little-endian image")
    program = (path.parent / case["program"]).resolve()
    checks.need(program.name in SOURCE_HASHES and digest(program) == SOURCE_HASHES.get(program.name),
                "frozen public program source")
    checks.need(json.loads(program.read_text()) == {"rows": manual["rows"]}, "exact public source operands")
    return case, manual, program


def utc(value):
    if not isinstance(value, str):
        raise ValueError("missing UTC timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset().total_seconds() != 0:
        raise ValueError("timestamp must explicitly use UTC")
    return parsed


def _validate_manifest(manifest, base, checks, case, case_path, program_path, checker_path, tests_path, schema_path):
    """Hash/timestamp/command binding only; never the smoke-specific validator."""
    checks.need(manifest.get("schema") == "g201-ac-execution-attempt-v1", "manifest schema")
    checks.need(manifest.get("case") == case["case_id"] and manifest.get("branch") == case["branch"],
                "manifest selected case/branch")
    checks.need(manifest.get("native_exit_code") == 0, "native exit code")
    frozen = utc(manifest.get("frozen_utc"))
    commands = manifest.get("commands", [])
    checks.need(len(commands) >= 3, "assembly/compile/simulation commands required")
    for index, command in enumerate(commands):
        checks.need(isinstance(command.get("command"), str) and bool(command["command"].strip()), "exact command")
        checks.need(command.get("exit_code") == 0, "command failed")
        start, finish = utc(command.get("started_utc")), utc(command.get("finished_utc"))
        checks.need(frozen <= start <= finish, "command predates unique freeze or reversed interval")
        for stream in ("stdout_log", "stderr_log"):
            bound_file(command.get(stream), base, checks, "command %d %s" % (index, stream))
    sources = manifest.get("sources", [])
    roles = {source.get("role") for source in sources}
    checks.need({"candidate", "testbench", "checker", "fetch", "payload", "pin_policy"} <= roles,
                "missing native/checker/component source roles")
    source_paths = [bound_file(source, base, checks, "frozen source") for source in sources]
    frozen_hashes = {digest(path) for path in source_paths if path is not None}
    for path in (Path(__file__), Path(checker_path), Path(tests_path), HERE / "test_check_common.py",
                 HELPER_PATH, Path(case_path), program_path, ROOT / "trace-schema.json", Path(schema_path)):
        checks.need(digest(path) in frozen_hashes, "source freeze omits authority/helper/checker/tests: " + path.name)
    checks.need(any(source.get("role") == "checker" and source.get("sha256") == digest(checker_path)
                    for source in sources), "frozen active checker binding")
    checks.need(digest(HELPER_PATH) == HELPER_SHA256, "reused artifact helper changed")
    artifacts = manifest.get("artifacts", {})
    needed = {"program", "config", "profile", "expectations", "schema", "image_bin", "image_hex",
              "image_rows", "image_metadata", "trace", "vcd", "native_log", "compile_log", "cost", "tool_identity"}
    checks.need(needed <= artifacts.keys(), "missing artifact roles")
    loaded = {role: bound_file(item, base, checks, "artifact " + role) for role, item in artifacts.items()}
    checks.need(all(name in manifest.get("vcd_signals", {}) for name in _helpers.PUBLIC_VCD), "public VCD map")
    if loaded.get("schema"):
        checks.need(digest(loaded["schema"]) == digest(schema_path), "frozen trace schema changed")
        canonical = json.loads((ROOT / "trace-schema.json").read_text())
        actual = json.loads(loaded["schema"].read_text())
        checks.need(digest(ROOT / "trace-schema.json") == SCHEMA_SHA256, "canonical 79-field schema changed")
        checks.need(all(actual.get("widths", {}).get(key) == width for key, width in canonical["widths"].items()),
                    "schema must preserve all 79 common widths")
        for side in ("pre", "post"):
            checks.need(set(canonical["edge"][side]) <= set(actual.get("edge", {}).get(side, [])),
                        "schema must preserve all common edge keys")
        continuity = actual.get("continuity", [])
        checks.need(len(continuity) == len(set(continuity)), "duplicate schema continuity field")
        checks.need([key for key in continuity if key in canonical["continuity"]] == canonical["continuity"],
                    "schema must preserve ordered common continuity keys")
        checks.need(all(key in actual.get("widths", {})
                        and all(key in actual.get("edge", {}).get(side, []) for side in ("pre", "post"))
                        for key in continuity), "continuity field missing width or paired capture")
        for kind in ("edge", "pin"):
            checks.need(set(canonical[kind]["top"]) <= set(actual.get(kind, {}).get("top", [])),
                        "schema must preserve common top keys: " + kind)
        for side in ("pre", "post"):
            fields = actual.get("edge", {}).get(side, [])
            checks.need(len(fields) == len(set(fields)) and all(key in actual.get("widths", {}) for key in fields),
                        "paired schema keys need unique known widths: " + side)
        for key in ("period_ps", "settled_ps", "record_bits"):
            checks.need(actual.get(key) == canonical[key], "common schema contract changed: " + key)
    if loaded.get("program"):
        checks.need(digest(loaded["program"]) == digest(program_path), "artifact program differs from public source")
    if loaded.get("config"):
        config = json.loads(loaded["config"].read_text())
        allowed_config = {**case["fixture"], "capacity_bytes": case["capacity_bytes"],
                          "entry_row": case["entry_row"], "case": case["case_id"]}
        checks.need(config == case or (isinstance(config, dict)
                    and all(config.get(key) == value for key, value in case["fixture"].items())
                    and all(key in allowed_config and value == allowed_config[key] for key, value in config.items())),
                    "artifact config exact fixture/known metadata")
    if loaded.get("expectations"):
        checks.need(digest(loaded["expectations"]) == digest(case_path), "expectations must bind selected public case")
    if loaded.get("profile"):
        profile = json.loads(loaded["profile"].read_text())
        checks.need(profile.get("resolved_semantics", {}).get("C_origin0", "").startswith("Earliest missed"),
                    "profile lacks current owner ORIGIN0 semantics")
        checks.need(profile.get("required_common_assumptions", {}).get("watchdog_actual_limit_ticks") == 2000000,
                    "profile changes actual watchdog")
    if loaded.get("cost"):
        cost = json.loads(loaded["cost"].read_text())
        checks.need(set(cost.get("categories", {})) == _helpers.CATEGORIES, "all eight cost categories required")
        for field in _helpers.UNKNOWN_COSTS:
            checks.need(field in cost.get("whole_system_unknowns", {})
                        and cost["whole_system_unknowns"][field] is None, "cost unknown must remain null: " + field)
        for category in _helpers.CATEGORIES:
            item = cost.get("categories", {}).get(category)
            checks.need(isinstance(item, dict) and bool(item.get("scope")), "cost category scope: " + category)
        checks.need(cost.get("mapped_area_claim") is False, "bit counts are not mapped area")
    if loaded.get("tool_identity"):
        tools = json.loads(loaded["tool_identity"].read_text())
        checks.need(bool(tools.get("tools")) and bool(tools.get("environment_limits")), "tool identity/limits")
    return loaded


def validate_manifest(manifest_path, case_path, checks, *, checker_path=__file__, tests_path=None,
                      schema_path=ROOT / "trace-schema.json"):
    """Reusable provenance interface; caller independently validates case semantics."""
    manifest_path, case_path = Path(manifest_path), Path(case_path)
    manifest, case = json.loads(manifest_path.read_text()), json.loads(case_path.read_text())
    program_path = (case_path.parent / case["program"]).resolve()
    checker_path = Path(checker_path)
    if tests_path is None:
        tests_path = checker_path.with_name("test_" + checker_path.name)
    loaded = _validate_manifest(manifest, manifest_path.parent, checks, case, case_path,
                                program_path, checker_path, Path(tests_path), Path(schema_path))
    return manifest, loaded, case


def validate_provenance(manifest_path, case_path, program_path, checks, *, checker_path, tests_path,
                        schema_path=ROOT / "trace-schema.json"):
    """Like validate_manifest, with an explicit independently selected program path."""
    manifest_path, case_path = Path(manifest_path), Path(case_path)
    manifest, case = json.loads(manifest_path.read_text()), json.loads(case_path.read_text())
    loaded = _validate_manifest(manifest, manifest_path.parent, checks, case, case_path,
                                Path(program_path), Path(checker_path), Path(tests_path), Path(schema_path))
    return manifest, loaded, case


def load_evidence(paths, checks):
    schema = json.loads(paths["schema"].read_text())
    records = [json.loads(line) for line in paths["trace"].read_text().splitlines() if line.strip()]
    edges, pins = envelope(records, schema, checks)
    return schema, edges, pins


def check_images(paths, branch, manual, checks):
    wanted = manual["image"]
    checks.need(paths["image_bin"].read_bytes() == wanted, "binary image differs from manual fields")
    hex_image = bytes(int(line.strip(), 16) for line in paths["image_hex"].read_text().splitlines() if line.strip())
    checks.need(hex_image == wanted, "byte hex differs from manual image")
    checks.need(paths["image_rows"].read_text().split() == WORDS[branch], "row words differ from manual image")
    metadata = json.loads(paths["image_metadata"].read_text())
    checks.need(metadata.get("source_sha256") == digest(paths["program"]), "metadata source SHA")
    checks.need(metadata.get("image_sha256") == hashlib.sha256(wanted).hexdigest(), "metadata image SHA")
    checks.need(metadata.get("capacity_bytes") == manual["capacity_bytes"] and metadata.get("row_count") == 16,
                "metadata capacity/row count")
    checks.need(metadata.get("image_bytes", metadata.get("size_bytes")) == len(wanted), "metadata image bytes")
    rows = metadata.get("rows", [])
    checks.need(len(rows) == 16, "metadata complete row listing")
    for index, row in enumerate(rows):
        checks.need(index < 16, "extra metadata row")
        if index >= 16:
            continue
        checks.need(row.get("index") == index and row.get("byte_offset") == index * manual["record_bytes"],
                    "metadata byte PC extent")
        word = row.get("word") if branch == "A32" else int(row.get("word_hex", "-1"), 16)
        checks.need(word == int(WORDS[branch][index], 16), "metadata manual field word")


def expect(checks, values, fields, label):
    for field, value in fields.items():
        checks.need(number(values.get(field)) == value, label + " " + field)


def check_loader_window(edges, manifest, manual, checks):
    fixture, image = manual["fixture"], manual["image"]
    start = 6 + len(image) + len(fixture["tx_bytes"])
    terminal = start + fixture["run_edges"]
    total = terminal + 20
    checks.need(len(edges) == total, "fixed complete capture window/truncated tail")
    for edge in edges:
        edge_id, pre, post = edge["edge_id"], edge["pre"], edge["post"]
        checks.need(edge["time_ps"] == 25001 + (edge_id - 1) * 50000, "fixed absolute settled clock")
        controls = dict(clear=int(edge_id <= 2), begin_load=int(edge_id == 3),
                        image_we=int(4 <= edge_id < 4 + len(image)), seal=int(edge_id == 4 + len(image)),
                        arm=int(edge_id == 5 + len(image)), start=int(edge_id == start), tx_we=0,
                        stop=0, rx_re=int(terminal + 5 <= edge_id <= terminal + 20))
        expect(checks, pre, controls, "fixed public loader/control clock")
        if pre["image_we"] == "1":
            address = edge_id - 4
            expect(checks, pre, dict(image_address=address, image_data=image[address]), "public image byte")
        if pre["arm"] == "1":
            expect(checks, pre, dict(arm_tx_count=0, arm_rx_capacity=2), "public ARM extents")
        if pre["start"] == "1":
            expect(checks, pre, {field: (0 if field == "entry_row" else fixture[field]) for field in
                   ("entry_row", "initial_value", "initial_oe", "drive_allow", "open_drain")}, "public START config")
            expect(checks, post, dict(running=1, done=0, fault=0, reason=0, run_ticks=0, pc=0,
                   held_valid=0, shift=0, driven=0, shift_valid=0, nbit=0, collect=0, consumed_tx=0,
                   rx_count=0, tx_pending=0, tx_response_valid=0, rx_pending=0, E=0, D=0, L=0,
                   due_valid=0, limit_valid=0, loop0=0, loop1=0, flag=0, cmask=0, cvalue=0,
                   wait_count=0, wait_seen=0, pin_value=0, pin_oe=1), "deterministic RUN entry")
        if pre["rx_re"] == "1":
            address = edge_id - terminal - 5
            expect(checks, pre, dict(running=0, rx_read_address=address), "offRUN complete RX prefix read")
            expect(checks, post, dict(rx_read_valid=int(address == 0)), "committed-prefix validity")
            if address == 0:
                expect(checks, post, dict(rx_read_data=manual["expected"]["rx_byte"]), "committed RX byte")
        if pre["clear"] == "1":
            expect(checks, post, dict(running=0, done=0, fault=0, reason=0, run_ticks=0), "synchronous clear POST status/elapsed")
        if edge_id <= start or edge_id > terminal:
            checks.need(pre["running"] == "0" or first_clear_unknown(edge), "no hidden RUN outside fixed window; only first clear PRE unknown allowed")
    capture = manifest.get("capture", {})
    checks.need(capture.get("edge_count") == total and capture.get("terminal_tail_edges") == 4,
                "manifest fixed edge count/tail")
    checks.need(capture.get("first_time_ps") == 25001 and capture.get("last_time_ps") == 25001 + (total - 1) * 50000,
                "manifest absolute timestamp extent")
    return start


def resolved_bits(value, oe, peer_value, peer_oe):
    """Actual pull-up nets, including peer enables and four-state contention."""
    def drive(bit, enable):
        if enable == "0":
            return "z"
        if enable == "1":
            return bit
        return "x"
    result = []
    for bit, enable, peer_bit, peer_enable in zip(value.lower(), oe.lower(), peer_value.lower(), peer_oe.lower()):
        a, b = drive(bit, enable), drive(peer_bit, peer_enable)
        active = [x for x in (a, b) if x != "z"]
        result.append("1" if not active else active[0] if len(set(active)) == 1 else "x")
    return "".join(result)


def first_clear_unknown(edge):
    return edge["edge_id"] == 1 and edge["pre"]["clear"] == "1" and edge["pre"]["running"].lower() == "x"


def final_callbacks(pins):
    """Last delta callback at each timestamp; all records remain VCD-bound."""
    return list({pin["time_ps"]: pin for pin in pins}.values())


def check_pins(edges, pins, manual, start, checks):
    fixture = manual["fixture"]
    for edge in edges:
        tick = edge["edge_id"] - start
        peer = fixture["initial_peer_value"]
        for event in fixture["peer_events"]:
            if tick > event["after_run_tick"]:
                peer = event["peer_value"]
        for side in ("pre", "post"):
            values = edge[side]
            expect(checks, values, dict(peer_value=peer, peer_oe=6), "exact public peer schedule")
            checks.need(values["raw"].lower() == resolved_bits(*(values[f] for f in
                          ("pin_value", "pin_oe", "peer_value", "peer_oe"))), "actual resolved public wire")
        if edge["pre"]["clear"] == "0":
            checks.need(edge["post"]["observed"].lower() == edge["pre"]["raw"].lower(), "Observed must use OLD raw")
    for pin in final_callbacks(pins):
        checks.need(pin["raw"].lower() == resolved_bits(*(pin[f] for f in
                       ("pin_value", "pin_oe", "peer_value", "peer_oe"))), "callback resolved wire")


def run_edges(edges, checks):
    ticks = {}
    for edge in edges:
        if edge["pre"]["running"] == "1":
            elapsed = number(edge["pre"]["run_ticks"])
            checks.need(elapsed is not None, "unknown RUN elapsed is not zero")
            if elapsed is not None:
                tick = elapsed + 1
                checks.need(tick not in ticks, "repeated RUN tick")
                ticks[tick] = edge
                expect(checks, edge["pre"], dict(now22=tick), "Now=old elapsed+1")
                expect(checks, edge["post"], dict(run_ticks=tick), "RUN elapsed commit")
    return ticks


def check_fetch(ticks, manual, checks):
    actions = manual["expected"]["actions"]
    requests = [(1 if index == 0 else actions[index - 1]["tick"] + 1, action["pc"])
                for index, action in enumerate(actions)]
    actual = [(tick, number(edge["pre"]["fetch_address"])) for tick, edge in ticks.items()
              if edge["pre"]["fetch_request"] == "1"]
    checks.need(actual == requests, "finite request schedule/byte PC")
    for index, (request, pc) in enumerate(requests):
        retire = actions[index]["tick"]
        final_fill = request + manual["record_bytes"] + 1
        for tick in range(request, retire + 1):
            edge = ticks.get(tick)
            checks.need(edge is not None, "missing complete finite PC/held interval")
            if edge:
                expect(checks, edge["pre"], dict(pc=pc, held_valid=int(tick > final_fill)),
                       "finite OLD PC/held lifetime")
                successor = actions[index + 1]["pc"] if tick == retire and index + 1 < len(actions) else pc
                expect(checks, edge["post"], dict(pc=successor, held_valid=int(final_fill <= tick < retire)),
                       "finite held fill/retirement lifetime")
    expected_reads = {}
    for request, pc in requests:
        for lane in range(manual["record_bytes"]):
            expected_reads[request + lane + 1] = (pc + lane, lane, manual["image"][pc + lane])
            assembly = ticks.get(request + lane + 2)
            checks.need(assembly is not None, "missing R+2 assembly clock")
            if assembly:
                expect(checks, assembly["pre"], dict(fetch_response_valid=1, fetch_response_lane=lane,
                       fetch_response_data=manual["image"][pc + lane]), "OLD native byte response")
                expect(checks, assembly["post"], dict(fetch_assembled=lane + 1), "R+2 OLD response assembly")
        final = ticks.get(request + manual["record_bytes"] + 1)
        checks.need(final is not None, "missing final-fill edge")
        if final:
            expect(checks, final["pre"], dict(held_valid=0, fire=0), "no final-fill same-edge action")
            expect(checks, final["post"], dict(held_valid=1), "complete held record only")
    for tick, edge in ticks.items():
        post = edge["post"]
        if tick in expected_reads:
            address, lane, byte = expected_reads[tick]
            expect(checks, post, dict(fetch_read=1, fetch_read_address=address,
                   fetch_response_valid=1, fetch_response_lane=lane, fetch_response_data=byte), "registered native byte read")
        else:
            expect(checks, post, dict(fetch_read=0, fetch_response_valid=0), "no unsolicited byte response")


def check_wait(ticks, manual, checks):
    exp = manual["expected"]
    first = exp["wait_earliest_action_tick"]
    branch = "A32" if manual["record_bytes"] == 4 else "C128"
    # Only ten resident edges: F F F T T F F T T T; no renewed limit on retry.
    seen = [0, 0, 0, 1, 1, 0, 0, 1, 1, 1]
    counts = [0, 0, 0, 0, 1, 0, 0, 0, 1, 2]
    epochs = [0, 0, 0, first + 3, first + 3, first + 3, first + 3, first + 7, first + 7, first + 7]
    for offset in range(10):
        tick = first + offset
        edge = ticks.get(tick)
        checks.need(edge is not None, "missing finite WAIT resident edge")
        if not edge:
            continue
        pre, post = edge["pre"], edge["post"]
        expect(checks, pre, dict(running=1, held_valid=1, row=int(WORDS[branch][2], 16),
               pc=2 * manual["record_bytes"], run_ticks=tick - 1, now22=tick,
               static_illegal=0, static_bounds=0, D=0, due_valid=0,
               L=1800, limit_valid=1, stop=0, clear=0, reject_now=0,
               reject_reason=0, global_veto=0), "WAIT OLD eligibility witnesses")
        expect(checks, pre, dict(E=epochs[offset - 1] if offset else 0,
               wait_seen=seen[offset - 1] if offset else 0,
               wait_count=counts[offset - 1] if offset else 0), "WAIT OLD retry/count/limit")
        checks.need(pre["observed"][-2] == ("1" if seen[offset] else "0"), "WAIT consumes OLD input pin1")
        expect(checks, post, dict(E=epochs[offset], L=1800, limit_valid=1), "WAIT first-match/retry stamp")
        expect(checks, post, dict(pc=(2 if offset < 9 else 3) * manual["record_bytes"],
               held_valid=int(offset < 9)), "WAIT finite committed residency/successor")
        if offset < 9:
            expect(checks, post, dict(wait_seen=seen[offset], wait_count=counts[offset], held_valid=1),
                   "WAIT local continuous interval")
        # Branch is frozen case authority, not an inference from observed fire.
        expect(checks, pre, dict(fire=int(branch == "C128" or offset == 9)), "WAIT branch-native raw fire")
    # Post-retirement local WAIT counters have no specified public value.


def check_actions(ticks, manual, checks):
    exp = manual["expected"]
    actions = exp["actions"]
    wait_first, wait_last = exp["wait_earliest_action_tick"], exp["wait_complete_tick"]
    expected_fire = {action["tick"] for action in actions}
    if manual["record_bytes"] == 16:
        expected_fire.update(range(wait_first, wait_last + 1))
    for tick, edge in ticks.items():
        expect(checks, edge["pre"], dict(fire=int(tick in expected_fire)), "finite branch-native raw fire predicate")
    # Check retirement consequences independently of fire, not the registered
    # accepted-consume pulse absent this schema. END cancels the held record below.
    wanted = [(action["tick"], action["pc"], actions[index + 1]["pc"])
              for index, action in enumerate(actions[:-1])]
    actual = [(tick, number(edge["pre"]["pc"]), number(edge["post"]["pc"]))
              for tick, edge in ticks.items() if edge["pre"]["held_valid"] == "1"
              and edge["post"]["held_valid"] == "0" and tick != exp["terminal"]["tick"]]
    checks.need(actual == wanted, "finite committed ordinary retirement ticks/PC/successor order")
    variant = exp["F_after_CMP"]
    shift = 0
    shift_index = 0
    for index, action in enumerate(actions):
        edge = ticks.get(action["tick"])
        if not edge:
            checks.need(False, "missing accepted action")
            continue
        pre, post, row = edge["pre"], edge["post"], action["row"]
        expect(checks, pre, dict(held_valid=1, fire=1, static_illegal=0, static_bounds=0), "OLD legal complete held action")
        if row == 0:
            expect(checks, post, dict(gate_wait_limit=1000, wait_reason=0), "WCFG source operands")
        if row == 1:
            expect(checks, post, dict(L=1800, limit_valid=1), "LIMITABS exact expiry")
        if row == 3:
            expect(checks, post, dict(limit_valid=0, due_valid=0), "TCLEAR persistent expiry")
        if row == 4:
            expect(checks, post, dict(cmask=4, cvalue=4), "CMASK operands")
        if row == 5:
            expect(checks, pre, dict(cmask=4, cvalue=4), "CMP OLD mask")
            checks.need(pre["observed"][-3] == str(variant), "CMP OLD Observed condition pin2")
            expect(checks, post, dict(flag=variant), "non-destructive F result")
        if row == 6:
            expect(checks, pre, dict(flag=variant), "BRANCH consumes OLD F")
            expect(checks, post, dict(flag=variant), "BRANCH preserves F")
        if row == 7:
            expect(checks, post, dict(pin_value=1, pin_oe=1), "false-F GPIO path")
        if row == 8:
            expect(checks, post, dict(E=action["tick"]), "false-F NOP STAMP")
        if row == 9:
            expect(checks, post, dict(shift=0, shift_valid=1, nbit=0, collect=1), "LIT_LOAD literal")
        if row == 10:
            expect(checks, post, dict(loop0=8), "LSET eight captures")
        if row == 11:
            expect(checks, pre, dict(shift=shift, shift_valid=1, nbit=shift_index, collect=1), "SHIFT OLD source word")
            checks.need(pre["observed"][-3] == str(variant), "SHIFT source=OLD Observed[2], not pin1/new word")
            shift = (shift << 1 | variant) & 255
            shift_index += 1
            expect(checks, post, dict(shift=shift, nbit=shift_index, collect=1, driven=0), "SHIFT exact OLD-word result")
        if row == 12:
            expect(checks, pre, dict(loop0=9 - shift_index), "LOOP OLD finite count")
            expect(checks, post, dict(loop0=8 - shift_index), "LOOP decrement/clear")
        if row == 13:
            expect(checks, pre, dict(shift=exp["rx_byte"], shift_valid=1, nbit=8, collect=1, rx_pending=0, rx_count=0),
                   "RX_PUSH snapshots OLD complete byte")
            expect(checks, post, dict(rx_pending=1, rx_snapshot=exp["rx_byte"], rx_count=0, collect=1), "RX snapshot not commit")
        if row == 14:
            expect(checks, pre, dict(rx_count=1, rx_pending=0), "DROP after committed prefix")
            expect(checks, post, dict(shift_valid=0, nbit=0, collect=0, rx_count=1), "DROP cannot erase committed prefix")
        if index + 1 < len(actions):
            expect(checks, post, dict(pc=actions[index + 1]["pc"], held_valid=0), "explicit finite successor byte PC")
    commit = ticks.get(exp["rx_commit_tick"])
    checks.need(commit is not None, "missing RX commit+1")
    if commit:
        expect(checks, commit["pre"], dict(rx_pending=1, rx_snapshot=exp["rx_byte"], rx_count=0), "OLD RX write slot")
        expect(checks, commit["post"], dict(rx_pending=0, rx_count=1, collect=0), "RX commit+1 clears collect")


def check_execution(edges, manual, checks):
    ticks = run_edges(edges, checks)
    exp = manual["expected"]
    checks.need(list(ticks) == list(range(1, exp["terminal"]["tick"] + 1)), "fixed complete RUN window")
    by_tick = {a["tick"]: a["row"] for a in exp["actions"]}
    writes = {
        "shift": {9, 11}, "shift_valid": {9, 14}, "nbit": {9, 11, 14}, "collect": {9, 14},
        "loop0": {10, 12}, "flag": {5}, "cmask": {4}, "cvalue": {4}, "driven": set(),
        "pin_value": {7, 15}, "pin_oe": {15}, "D": set(), "L": {1},
        "limit_valid": {1, 3}, "due_valid": set(), "rx_snapshot": {13},
    }
    gpio_tick = next((action["tick"] for action in exp["actions"] if action["row"] == 7), None)
    limit_tick = next(action["tick"] for action in exp["actions"] if action["row"] == 1)
    clear_limit_tick = next(action["tick"] for action in exp["actions"] if action["row"] == 3)
    for tick, edge in ticks.items():
        pre, post = edge["pre"], edge["post"]
        row = by_tick.get(tick)
        terminal = tick == exp["terminal"]["tick"]
        expect(checks, post, dict(pin_value=int(not terminal and gpio_tick is not None and tick >= gpio_tick),
               pin_oe=int(not terminal)), "fixed input-prefix output state")
        expect(checks, post, dict(D=0, due_valid=0, L=1800 if tick >= limit_tick else 0,
               limit_valid=int(limit_tick <= tick < clear_limit_tick)), "fixed input-prefix timer state")
        expect(checks, pre, dict(stop=0, clear=0, reject_now=0), "no unexpected terminal safety condition")
        if tick != exp["terminal"]["tick"]:
            expect(checks, pre, dict(global_veto=0), "ordinary RUN not vetoed")
        expect(checks, pre, dict(tx_request=0, tx_pending=0, tx_response_valid=0, consumed_tx=0), "no TX in input cases")
        expect(checks, post, dict(tx_pending=0, tx_response_valid=0, consumed_tx=0, loop1=0), "no automatic TX/unused loop write")
        pc = number(pre["pc"])
        checks.need(pc is not None and pc % manual["record_bytes"] == 0 and 0 <= pc < len(manual["image"]),
                    "actual native byte PC alignment/extent")
        if pre["held_valid"] == "1" and pc is not None and 0 <= pc < len(manual["image"]):
            expect(checks, pre, dict(row=int(WORDS["A32" if manual["record_bytes"] == 4 else "C128"][pc // manual["record_bytes"]], 16),
                   static_illegal=0, static_bounds=0), "OLD held manual image identity/legal source")
        for field, allowed in writes.items():
            if row not in allowed and not (field == "collect" and tick == exp["rx_commit_tick"]):
                canceled = row == 15 and number(post[field]) == 0
                checks.need(post[field] == pre[field] or canceled, "ordinary/automatic write forbidden: " + field)
        expect(checks, post, dict(rx_count=int(tick >= exp["rx_commit_tick"]),
               rx_pending=int(tick == exp["rx_snapshot_tick"])), "RX prefix only snapshot/commit+1")
        if tick < exp["terminal"]["tick"]:
            expect(checks, post, dict(running=1, done=0, fault=0, reason=0), "no premature terminal")
        if tick not in exp["wait_first_match_ticks"] and row not in (8, 15):
            checks.need(post["E"] == pre["E"], "E only accepted STAMP or WAIT first/retry match")
    check_fetch(ticks, manual, checks)
    check_wait(ticks, manual, checks)
    check_actions(ticks, manual, checks)
    terminal = ticks.get(exp["terminal"]["tick"])
    checks.need(terminal is not None, "missing END terminal edge")
    if terminal:
        expect(checks, terminal["pre"], dict(running=1, held_valid=1, pc=exp["actions"][-1]["pc"],
               fire=1, global_veto=1, stop=0, clear=0, reject_now=0), "END native action and terminal veto")
        expect(checks, terminal["post"], dict(pc=exp["actions"][-1]["pc"], held_valid=0),
               "END cancels held record without ordinary successor")
        fields = {field: value for field, value in exp["terminal"].items() if field != "tick"}
        fields["E"] = exp["E_terminal"]
        expect(checks, terminal["post"], fields, "END02 terminal/STAMP")
        expect(checks, terminal["post"], dict(rx_pending=0, tx_pending=0, tx_response_valid=0,
               held_valid=0, fetch_busy=0, fetch_response_valid=0), "terminal cancels all pending valid state")
        for edge in edges:
            if edge["edge_id"] <= terminal["edge_id"]:
                continue
            expect(checks, edge["pre"], dict(fetch_request=0), "terminal tail no successor fetch")
            expect(checks, edge["post"], fields, "terminal tail latch/output/prefix hold")
            expect(checks, edge["post"], dict(rx_pending=0, tx_pending=0, tx_response_valid=0,
                   held_valid=0, fetch_busy=0, fetch_response_valid=0), "no automatic terminal-tail write")
            for field in writes:
                checks.need(edge["post"][field] == terminal["post"][field], "terminal tail ordinary write veto: " + field)
    return dict(action_ticks=[tick for tick, _ in [(a["tick"], a["pc"]) for a in exp["actions"]]],
                expected_terminal_tick=exp["terminal"]["tick"], rx_prefix_bytes=[exp["rx_byte"]])


def check_attempt(manifest_path, case_path):
    checks = Checks()
    case, manual, program = load_case(case_path, checks)
    expanded_schema = HERE / "trace-schema-common-expanded.json"
    checks.need(digest(expanded_schema) == EXPANDED_SCHEMA_SHA256, "frozen 81-field schema changed")
    manifest, paths, _ = validate_manifest(manifest_path, case_path, checks, schema_path=expanded_schema)
    required = ("program", "config", "schema", "image_bin", "image_hex", "image_rows", "image_metadata", "trace", "vcd")
    metrics = {}
    if all(paths.get(role) for role in required):
        check_images(paths, case["branch"], manual, checks)
        schema, edges, pins = load_evidence(paths, checks)
        start = check_loader_window(edges, manifest, manual, checks)
        check_pins(edges, pins, manual, start, checks)
        metrics = check_execution(edges, manual, checks)
        check_vcd(paths["vcd"], manifest.get("vcd_signals", {}), edges, pins, schema, checks)
    return dict(schema="g201-ac-broad-independent-check-result-v1", branch=case["branch"], case=case["case_id"],
                accepted=not checks.errors, checks=checks.count, errors=checks.errors, metrics=metrics,
                scope="AUTHORING-ONLY finite input-prefix artifact checker; synthetic sensitivity is not native or HDL acceptance")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--case", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = check_attempt(args.manifest, args.case)
    except (ValueError, KeyError, IndexError, TypeError, OSError) as error:
        result = dict(accepted=False, errors=["malformed/missing evidence: " + str(error)])
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
