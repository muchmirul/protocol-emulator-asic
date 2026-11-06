#!/usr/bin/env python3
"""Finite independent A/C scalar defect evidence checker; never executes hardware."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("frozen_defect_provenance", HERE / "vendor/broad/check_common.py")
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)
Checks, number, binary, digest = cc.Checks, cc.number, cc.binary, cc.digest
SCHEMA = HERE / "trace-schema.json"
LEDGER_SHA = "6d680a5254d00d056ba0615297e8738b9bdfe51a92c777501351be6c7fd02477"
VENDOR_IDENTITY_SHA = "0e15f0c1774fb2c98bcc72c9b7a693770d90ae76c98e7e3a40725bd3531e57aa"
HARDWARE_IDENTITIES_SHA = "5ecc832015627f6927a2f57f59955e5b23e4f600930adef744c174f4b7a5ed22"
SCENARIOS = ("fault00", "fault01", "fault-unused11", "runread-gpio", "runread-tx-response")


def expect(checks, values, fields, label):
    for field, value in fields.items():
        checks.need(number(values.get(field)) == value, label + " " + field)


def load_case(case_path, checks):
    path = Path(case_path).resolve()
    checks.need(digest(HERE / "finite-ledger.json") == LEDGER_SHA, "finite independent ledger changed")
    checks.need(digest(HERE / "vendor-identity.json") == VENDOR_IDENTITY_SHA, "vendor inventory changed")
    checks.need(digest(HERE / "required-hardware-identities.json") == HARDWARE_IDENTITIES_SHA, "corrected hardware revision authority changed")
    identities = json.loads((HERE / "vendor-identity.json").read_text())
    for relative, sha in identities.items():
        checks.need(digest(HERE / relative) == sha, "immutable helper changed: " + relative)
    ledger = json.loads((HERE / "finite-ledger.json").read_text())
    checks.need(path.stem in ledger["cases"], "unsupported finite case")
    if path.stem not in ledger["cases"]:
        raise ValueError("unsupported finite case")
    case = json.loads(path.read_text())
    checks.need(case == ledger["cases"][path.stem], "case differs from independent finite authority")
    checks.need("public_command_events" not in case["fixture"]
                and all(set(event) <= {"after_run_tick", "rx_re", "rx_read_address"}
                        and "after_run_tick" in event for event in case["fixture"]["host_events"]),
                "only explicit host_events after_run_tick mode; no mixed before_tick schedule")
    program_path = (path.parent / case["program"]).resolve()
    program = json.loads(program_path.read_text())
    checks.need(program == ledger["programs"][path.stem], "manual raw program changed")
    checks.need(program.get("raw_record_words_hex") == case["manual_record_words_hex"], "manual raw source words")
    width = 4 if case["branch"] == "A32" else 16
    image = b"".join(int(word, 16).to_bytes(width, "little") for word in case["manual_record_words_hex"])
    checks.need(image.hex() == case["manual_image_hex"], "manual little endian image")
    return case, program_path, image


def check_hierarchy(manifest, case_path, program_path, checks):
    sources = manifest.get("sources", [])
    required = [p for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    for path in required:
        relative = path.relative_to(HERE)
        matches = [item for item in sources if Path(item.get("path", "")).parts[-len(relative.parts):] == relative.parts
                   and item.get("sha256") == digest(path)]
        checks.need(bool(matches), "full frozen hierarchy/source join missing: " + str(relative))
    checks.need(not any("check_defects.py" in cmd.get("command", "") for cmd in manifest.get("commands", [])),
                "completed producer manifest must exclude checker self-command")
    checks.need(not manifest.get("producer_patches"), "raw-only cases cannot be silently patched")
    branch = manifest.get("branch")
    expected = json.loads((HERE / "required-hardware-identities.json").read_text()).get(branch, {})
    compile_paths = []
    for role, item in expected.items():
        matches = [source for source in sources if source.get("sha256") == item["sha256"]
                   and (source.get("role") == role or role == "decoder")]
        checks.need(bool(matches), "corrected hardware source identity missing: " + role)
        if matches:
            compile_paths.append(matches[0]["path"])
    testbenches = [source["path"] for source in sources if source.get("role") == "testbench"]
    checks.need(bool(testbenches), "native testbench source identity missing")
    import shlex
    commands = [shlex.split(command["command"]) for command in manifest.get("commands", [])]
    checks.need(any(any(Path(arg).name == "iverilog" for arg in argv)
                    and all(path in argv for path in compile_paths) and any(tb in argv for tb in testbenches)
                    for argv in commands) and bool(compile_paths), "compile command must consume exact bound hardware/testbench")


def check_images(paths, case, program_path, image, checks):
    checks.need(paths["image_bin"].read_bytes() == image, "binary raw image differs from manual literal")
    actual_hex = bytes(int(word, 16) for word in paths["image_hex"].read_text().split())
    checks.need(actual_hex == image, "public raw byte hex differs")
    checks.need(paths["image_rows"].read_text().split() == case["manual_record_words_hex"], "public raw row words differ")
    metadata = json.loads(paths["image_metadata"].read_text())
    checks.need(metadata.get("source_sha256") == digest(program_path), "metadata raw source SHA")
    checks.need(metadata.get("raw_source_sha256") == digest(program_path)
                and metadata.get("source_kind") == "raw_record_words_hex"
                and metadata.get("official_assembler_accepted") is False,
                "explicit raw provenance, not official assembler acceptance")
    checks.need(metadata.get("image_sha256") == hashlib.sha256(image).hexdigest(), "metadata raw image SHA")
    checks.need(metadata.get("capacity_bytes") == case["capacity_bytes"] and metadata.get("row_count") == 2,
                "metadata capacity/row count")
    checks.need(metadata.get("image_bytes", metadata.get("size_bytes")) == len(image), "metadata raw byte extent")
    rows = metadata.get("rows", [])
    checks.need(len(rows) == 2, "metadata complete rows")
    width = 4 if case["branch"] == "A32" else 16
    for index, row in enumerate(rows[:2]):
        expect_word = int(case["manual_record_words_hex"][index], 16)
        checks.need(row.get("index") == index and row.get("byte_offset") == index * width, "metadata byte PC")
        actual_word = row.get("word") if case["branch"] == "A32" else int(row.get("word_hex", "-1"), 16)
        checks.need(actual_word == expect_word, "metadata exact raw word")


def check_loader(edges, manifest, case, image, checks):
    fixture = case["fixture"]
    ntx = len(fixture["tx_bytes"])
    start = 6 + len(image) + ntx
    end = start + fixture["run_edges"]
    total = end + 20
    checks.need(len(edges) == total, "complete unfiltered capture including four-tail and drain")
    for edge in edges:
        eid, pre, post = edge["edge_id"], edge["pre"], edge["post"]
        checks.need(edge["time_ps"] == 25001 + (eid - 1) * 50000, "nominal absolute50ns settled1ps clock")
        tick = eid - start
        pulse = next((event for event in fixture["host_events"] if event["after_run_tick"] == tick - 1), {})
        controls = dict(clear=int(eid <= 2), begin_load=int(eid == 3),
                        image_we=int(4 <= eid < 4 + len(image)), tx_we=int(4 + len(image) <= eid < 4 + len(image) + ntx),
                        seal=int(eid == 4 + len(image) + ntx), arm=int(eid == 5 + len(image) + ntx),
                        start=int(eid == start), stop=pulse.get("stop", 0),
                        rx_re=int(end + 5 <= eid <= end + 20) or pulse.get("rx_re", 0))
        expect(checks, pre, controls, "fixed public control schedule")
        expect(checks, pre, dict(peer_value=0, peer_oe=0), "fixed actual public peer")
        if controls["image_we"]:
            offset = eid - 4
            expect(checks, pre, dict(image_address=offset, image_data=image[offset]), "ordered public preload")
        if controls["tx_we"]:
            offset = eid - 4 - len(image)
            expect(checks, pre, dict(tx_address=offset, tx_input=fixture["tx_bytes"][offset]), "sole initialized TX extent")
        if controls["arm"]:
            expect(checks, pre, dict(arm_tx_count=ntx, arm_rx_capacity=0), "exact ARM operands")
        if controls["start"]:
            expect(checks, pre, {key: (case["entry_row"] if key == "entry_row" else fixture[key]) for key in
                                ("entry_row", "initial_value", "initial_oe", "drive_allow", "open_drain")}, "public START")
            expect(checks, post, dict(running=1, done=0, fault=0, reason=0, run_ticks=0, pc=0,
                   held_valid=0, shift=0, driven=0, shift_valid=0, nbit=0, collect=0, consumed_tx=0, rx_count=0,
                   tx_pending=0, tx_response_valid=0, tx_data=0, rx_pending=0, rx_snapshot=0,
                   E=0, D=0, L=0, due_valid=0, limit_valid=0, loop0=0, loop1=0, flag=0,
                   cmask=0, cvalue=0, wait_count=0, wait_seen=0, pin_value=0, pin_oe=1), "deterministic RUN entry")
        expect(checks, pre, dict(rx_read_address=eid - end - 5 if end + 5 <= eid <= end + 20 else 0),
               "exact fixed public RX address timeline")
        if end + 5 <= eid <= end + 20:
            expect(checks, pre, dict(running=0, rx_read_address=eid - end - 5), "offRUN public drain all16")
            expect(checks, post, dict(rx_read_valid=0), "empty committed prefix invalid read")
        if eid == 1:
            expect(checks, post, dict(running=0), "first synchronous clear commits known offRUN")
        first_uncleared = eid == 1 and pre["clear"] == "1" and pre["running"].lower() == "x"
        if (eid <= start or eid > end) and not first_uncleared:
            expect(checks, pre, dict(running=0), "RUN cannot extend beyond fixed window")
    capture = manifest.get("capture", {})
    checks.need(capture.get("edge_count") == total and capture.get("terminal_tail_edges") == 4, "manifest complete native interval")
    checks.need(capture.get("first_time_ps") == 25001 and capture.get("last_time_ps") == 25001 + (total - 1) * 50000,
                "manifest unfiltered timestamp extent")
    return start


def check_fetch(ticks, case, image, checks):
    width = 4 if case["branch"] == "A32" else 16
    first = width + 3
    terminal = case["expected"]["terminal"]["tick"]
    requests = [(tick, number(edge["pre"]["fetch_address"])) for tick, edge in ticks.items()
                if edge["pre"]["fetch_request"] == "1"]
    expected = [(1, 0)] + ([(first + 1, width)] if terminal > first else [])
    checks.need(requests == expected, "finite fetch requests actual bytePC")
    for tick, edge in ticks.items():
        pre, post = edge["pre"], edge["post"]
        expect(checks, pre, dict(pc=width if tick > first else 0, held_valid=int(tick == first)), "OLD held/bytePC finite interval")
        expect(checks, post, dict(pc=width if terminal > first and tick >= first else 0,
               held_valid=int(tick == first - 1)), "fill/consume/cancel finite interval")
        if tick == first:
            expect(checks, pre, dict(row=int(case["manual_record_words_hex"][0], 16)), "complete OLD raw row identity")
        if 2 <= tick <= width + 1:
            lane = tick - 2
            expect(checks, post, dict(fetch_read=1, fetch_read_address=lane, fetch_response_valid=1,
                   fetch_response_lane=lane, fetch_response_data=image[lane]), "native registered byte response")
        else:
            expect(checks, post, dict(fetch_read=0, fetch_response_valid=0), "no extra byte response on cancel/fetch")
        if 3 <= tick <= width + 2:
            lane = tick - 3
            expect(checks, pre, dict(fetch_response_valid=1, fetch_response_lane=lane, fetch_response_data=image[lane]),
                   "assembly consumes OLD lane only")
            expect(checks, post, dict(fetch_assembled=lane + 1), "native OLD response assembly count")
    fill = ticks.get(width + 2)
    checks.need(fill is not None, "missing final fill")
    if fill:
        expect(checks, fill["pre"], dict(held_valid=0, fire=0), "no final-fill bypass")
        expect(checks, fill["post"], dict(held_valid=1), "whole row before first oldvalid")


def check_execution(edges, case, start, checks):
    terminal = case["expected"]["terminal"]["tick"]
    first = case["expected"]["first_old_held_tick"]
    is_tx = case["scenario"] == "runread-tx-response"
    is_static = case["scenario"].startswith("fault")
    ticks = {}
    for edge in edges:
        tick = edge["edge_id"] - start
        pre, post = edge["pre"], edge["post"]
        if 1 <= tick <= terminal:
            ticks[tick] = edge
            expect(checks, pre, dict(running=1, run_ticks=tick - 1, now22=tick, stop=0, clear=0), "OLD RUN decision time")
            expect(checks, post, dict(run_ticks=tick), "terminal-inclusive elapsed commit")
            fault = tick == terminal
            accepted = is_tx and tick == first
            expect(checks, pre, dict(fire=int(accepted), reject_now=int(fault), global_veto=int(fault),
                   reject_reason=19 if fault else 0, tx_request=int(accepted)), "pre-edge atomic priority")
            if tick == first:
                expect(checks, pre, dict(static_illegal=int(is_static), static_bounds=0), "encoding vs bounds distinct")
            expect(checks, pre, dict(pin_value=0, pin_oe=1, shift=0, driven=0, shift_valid=0, nbit=0, collect=0,
                   consumed_tx=0, rx_count=0, rx_pending=0, tx_data=0,
                   tx_pending=int(is_tx and tick == terminal), tx_response_valid=0), "OLD payload/pin/prefix state")
            expect(checks, post, dict(pin_value=0, pin_oe=0 if fault else 1, shift=0, driven=0,
                   shift_valid=0, nbit=0, collect=0, consumed_tx=0, rx_count=0, rx_pending=0,
                   rx_snapshot=0, tx_data=0, tx_pending=int(accepted), tx_response_valid=0), "no ordinary/automatic write through veto")
            expect(checks, post, dict(running=int(not fault), done=0, fault=int(fault), reason=19 if fault else 0), "exact first terminal13")
            expect(checks, pre, dict(rx_read_valid=0), "onRUN read never publishes RX")
            if fault:
                for field in ("held_valid", "fetch_busy", "fetch_response_valid", "tx_pending", "tx_response_valid", "rx_pending"):
                    expect(checks, post, {field: 0}, "terminal cancel every pending validity")
                checks.need(post["E"] == pre["E"], "fault cannot stamp E")
        if 1 <= tick:
            expect(checks, post, dict(E=0, D=0, L=0, due_valid=0, limit_valid=0, loop0=0, loop1=0,
                   flag=0, cmask=0, cvalue=0, wait_count=0, wait_seen=0), "no hidden instruction/timer state writes")
        if tick > terminal:
            expect(checks, post, {key: value for key, value in case["expected"]["terminal"].items() if key != "tick"},
                   "first-terminal tail/drain latch/release/prefix")
            expect(checks, post, dict(held_valid=0, fetch_busy=0, fetch_response_valid=0, tx_pending=0,
                   tx_response_valid=0, rx_pending=0, shift=0, driven=0, shift_valid=0, nbit=0, collect=0,
                   tx_data=0, rx_snapshot=0), "terminal tail ordinary/automatic veto")
    checks.need(list(ticks) == list(range(1, terminal + 1)), "all RUN edges unfiltered")
    return ticks


def check_pins(edges, pins, checks):
    checks.need(bool(pins) and pins[0]["time_ps"] == 0, "initial immediate public callback at time0")
    for edge in edges:
        pre, post = edge["pre"], edge["post"]
        for values in (pre, post):
            expect(checks, values, dict(peer_value=0, peer_oe=0), "no hidden peer stimulus")
            checks.need(values["raw"].lower() == cc.resolved_bits(*(values[key] for key in
                         ("pin_value", "pin_oe", "peer_value", "peer_oe"))), "actual resolved pullup wires")
        if pre["clear"] == "0":
            checks.need(post["observed"].lower() == pre["raw"].lower(), "front-end captures OLD actual raw")
    # Immediate callbacks retain intermediate delta tuples. The last tuple at each
    # timestamp must resolve, and check_vcd independently joins it to native values.
    for index, pin in enumerate(pins):
        if index + 1 == len(pins) or pins[index + 1]["time_ps"] != pin["time_ps"]:
            checks.need(pin["raw"].lower() == cc.resolved_bits(*(pin[key] for key in
                         ("pin_value", "pin_oe", "peer_value", "peer_oe"))), "final same-time callback actual resolved wire")


def check_attempt(manifest_path, case_path):
    checks = Checks()
    case, program_path, image = load_case(case_path, checks)
    manifest, paths, unused_case = cc.validate_provenance(manifest_path, case_path, program_path, checks,
        checker_path=Path(__file__), tests_path=HERE / "test_check_defects.py", schema_path=SCHEMA)
    check_hierarchy(manifest, case_path, program_path, checks)
    if paths.get("profile"):
        checks.need(digest(paths["profile"]) == digest(HERE / "common-profile-before-implementation.json"),
                    "exact unchanged common authority profile")
    if paths.get("tool_identity"):
        tools = json.loads(paths["tool_identity"].read_text())
        for tool in tools.get("tools", []):
            checks.need(isinstance(tool, dict) and all(tool.get(key) for key in ("snapshot", "sha256", "resolved")),
                        "tool snapshot identity fields")
            if isinstance(tool, dict) and tool.get("snapshot"):
                cc.bound_file({"path": tool["snapshot"], "sha256": tool.get("sha256")},
                              Path(manifest_path).parent, checks, "precommand tool snapshot")
    required = ("image_bin", "image_hex", "image_rows", "image_metadata", "trace", "vcd", "schema")
    if all(paths.get(role) for role in required):
        check_images(paths, case, program_path, image, checks)
        schema, edges, pins = cc.load_evidence(paths, checks)
        start = check_loader(edges, manifest, case, image, checks)
        ticks = check_execution(edges, case, start, checks)
        check_fetch(ticks, case, image, checks)
        check_pins(edges, pins, checks)
        cc.check_vcd(paths["vcd"], manifest.get("vcd_signals", {}), edges, pins, schema, checks)
    return dict(schema="g201-ac-defect-independent-check-result-v1", case=case["case_id"], branch=case["branch"],
                accepted=not checks.errors, checks=checks.count, errors=checks.errors,
                scope="Ten finite scalar defect cases only; synthetic checker sensitivity is not HDL/native coverage",
                manifest_sha256=digest(manifest_path), case_sha256=digest(case_path), checker_sha256=digest(__file__))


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
