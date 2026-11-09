#!/usr/bin/env python3
"""Independent A32/C128 scalar-smoke evidence checker; no hardware execution.

Expectations come from the frozen six-row source/field ledger, not DUT outputs.
This revision deliberately supports only scalar-smoke. Other coverage stays open.
"""
import argparse
import bisect
import hashlib
import json
from pathlib import Path
import re

CATEGORIES = {"execution", "image", "payload", "loader_host", "pin_policy",
              "conditioning", "safety_reset", "clock_physical"}
UNKNOWN_COSTS = ("mapped_area_um2", "routed_delay_ns", "power",
                 "qualification_pass", "conditioning_cost_bits",
                 "full_host_cost_bits", "async_safety_cost_bits")
PIN_FIELDS = ("running", "pin_value", "pin_oe", "peer_value", "peer_oe", "raw", "observed")
PUBLIC_VCD = ("clk",) + PIN_FIELDS


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def number(bits):
    return int(bits, 2) if isinstance(bits, str) and re.fullmatch("[01]+", bits) else None


def binary(value, width):
    return format(value, "0%db" % width)


class Checks:
    def __init__(self):
        self.errors = []
        self.count = 0

    def need(self, condition, message):
        self.count += 1
        if not condition:
            self.errors.append(message)


def bound_file(item, base, checks, label):
    if not isinstance(item, dict) or not {"path", "sha256"} <= set(item):
        checks.need(False, label + ": missing path/hash")
        return None
    path = Path(item["path"])
    if not path.is_absolute():
        path = base / path
    checks.need(path.is_file(), label + ": missing file " + str(path))
    if not path.is_file():
        return None
    checks.need(digest(path) == item["sha256"], label + ": sha256 mismatch")
    return path


def check_manifest(manifest, base, checks):
    checks.need(manifest.get("schema") == "g201-ac-execution-attempt-v1", "manifest schema")
    checks.need(manifest.get("branch") in ("A32", "C128"), "manifest branch")
    checks.need(manifest.get("case") == "scalar-smoke", "unsupported independent case")
    checks.need(manifest.get("native_exit_code") == 0, "native execution failed")
    frozen = manifest.get("frozen_utc")
    checks.need(isinstance(frozen, str), "missing before-build freeze timestamp")
    commands = manifest.get("commands", [])
    checks.need(len(commands) >= 3, "assembly/compile/simulation command records required")
    for index, cmd in enumerate(commands):
        checks.need(isinstance(cmd.get("command"), str) and bool(cmd["command"]), "empty exact command")
        checks.need(cmd.get("exit_code") == 0, "command %d failed" % index)
        checks.need(isinstance(cmd.get("started_utc"), str) and isinstance(frozen, str)
                    and cmd["started_utc"] >= frozen, "command predates source freeze")
        checks.need(isinstance(cmd.get("finished_utc"), str)
                    and cmd["finished_utc"] >= cmd.get("started_utc", ""), "command time interval")
        for stream in ("stdout_log", "stderr_log"):
            bound_file(cmd.get(stream), base, checks, "command %d %s" % (index, stream))
    sources = manifest.get("sources", [])
    checks.need(len(sources) >= 6, "missing frozen source inventory")
    roles = set()
    for source in sources:
        bound_file(source, base, checks, "frozen source")
        roles.add(source.get("role"))
    checks.need({"candidate", "testbench", "checker", "fetch", "payload", "pin_policy"} <= roles,
                "missing candidate/testbench/checker/component source roles")
    needed = {"program", "config", "profile", "expectations", "schema", "image_bin", "image_hex",
              "image_rows", "image_metadata", "trace", "vcd", "native_log", "compile_log", "cost",
              "tool_identity"}
    artifacts = manifest.get("artifacts", {})
    checks.need(needed <= set(artifacts), "missing artifact roles")
    paths = {name: bound_file(item, base, checks, "artifact " + name)
             for name, item in artifacts.items()}
    checks.need(all(name in manifest.get("vcd_signals", {}) for name in PUBLIC_VCD),
                "missing public VCD signal map")
    if paths.get("profile"):
        profile = json.loads(paths["profile"].read_text())
        checks.need(profile.get("resolved_semantics", {}).get("C_origin0", "").startswith("Earliest missed"),
                    "profile lacks current owner ORIGIN0 semantics")
        checks.need(profile.get("required_common_assumptions", {}).get("watchdog_actual_limit_ticks") == 2000000,
                    "profile changes actual watchdog")
    if paths.get("cost"):
        cost = json.loads(paths["cost"].read_text())
        checks.need(set(cost.get("categories", {})) == CATEGORIES, "all eight cost categories required")
        for field in UNKNOWN_COSTS:
            checks.need(field in cost.get("whole_system_unknowns", {})
                        and cost["whole_system_unknowns"][field] is None,
                        "cost unknown must be explicit null: " + field)
        for category in CATEGORIES:
            item = cost.get("categories", {}).get(category)
            checks.need(isinstance(item, dict) and bool(item.get("scope")), "cost category scope: " + category)
        checks.need(cost.get("mapped_area_claim") is False, "bit counts are not mapped area")
    if paths.get("tool_identity"):
        tools = json.loads(paths["tool_identity"].read_text())
        checks.need(bool(tools.get("tools")) and bool(tools.get("environment_limits")),
                    "tool identities and mutable-environment limits required")
    return paths


def check_images(paths, branch, expected, checks):
    wanted = bytes.fromhex(expected["image_hex"])
    checks.need(paths["image_bin"].read_bytes() == wanted, "binary image differs from independent fields")
    try:
        hex_bytes = bytes(int(line.strip(), 16) for line in paths["image_hex"].read_text().splitlines()
                          if line.strip())
    except ValueError:
        hex_bytes = None
    checks.need(hex_bytes == wanted, "byte hex/binary image mismatch")
    checks.need(paths["image_rows"].read_text().split() == expected["row_words_hex"],
                "row hex/image field mismatch")
    program = json.loads(paths["program"].read_text())
    rows = program.get("rows", [])
    ops = [row.get("op") for row in rows]
    checks.need(ops == expected["action_ops"], "program semantic operation order")
    targets = [1, 2, 3, 4, 5, 5]
    checks.need([row.get("next") for row in rows] == targets, "program successor fields")
    if branch == "C128":
        checks.need(all(row.get("kind") == "SCALAR" and row.get("alt") == row.get("next")
                        and row.get("stamp") == 0 for row in rows), "C scalar header/ALT/STAMP")
    checks.need(len(rows) == 6 and rows[1].get("collect") == 0 and rows[2].get("dir") == 0
                and (rows[3].get("pin"), rows[3].get("mode"), rows[3].get("active")) == (0, 1, 1)
                and (rows[4].get("src"), rows[4].get("dir")) == (1, 0)
                and rows[5].get("reason") == 1, "program operand semantics")
    metadata = json.loads(paths["image_metadata"].read_text())
    checks.need(metadata.get("image_sha256") == hashlib.sha256(wanted).hexdigest(), "metadata image hash")
    checks.need(metadata.get("source_sha256") == digest(paths["program"]), "metadata program hash")
    checks.need(metadata.get("capacity_bytes") == 128 and metadata.get("row_count") == 6,
                "metadata fixed capacity/row count")
    checks.need(metadata.get("image_bytes", metadata.get("size_bytes")) == len(wanted), "metadata image length")
    listed = metadata.get("rows", [])
    checks.need(len(listed) == 6, "metadata row listing")
    for index, row in enumerate(listed):
        checks.need(row.get("index") == index and row.get("byte_offset") == index * expected["record_bits"] // 8,
                    "metadata row index/byte extent")
        word = row.get("word") if branch == "A32" else int(row.get("word_hex", "-1"), 16)
        checks.need(word == int(expected["row_words_hex"][index], 16), "metadata row word")


def envelope(records, schema, checks):
    edges, pins = [], []
    previous_time = -1
    previous_edge = None
    for index, event in enumerate(records):
        label = "record %d: " % index
        checks.need(event.get("seq") == index and type(event.get("seq")) is int, label + "contiguous seq")
        stamp = event.get("time_ps")
        valid_time = type(stamp) is int and stamp >= previous_time
        checks.need(valid_time, label + "nondecreasing integer ps")
        if valid_time:
            previous_time = stamp
        kind = event.get("kind")
        checks.need(kind in ("edge", "pin"), label + "unknown record kind")
        if kind not in ("edge", "pin"):
            continue
        checks.need(all(field in event for field in schema[kind]["top"]), label + "missing top field")
        groups = [(event, schema["pin"]["top"])] if kind == "pin" else [
            (event.get(side, {}), schema["edge"][side]) for side in ("pre", "post")]
        for group, fields in groups:
            for field in fields:
                if field not in schema["widths"]:
                    continue
                width = schema["widths"][field]
                checks.need(isinstance(group.get(field), str)
                            and re.fullmatch("[01xXzZ]{%d}" % width, group[field]) is not None,
                            label + "four-state width " + field)
        if kind == "edge":
            checks.need(event.get("edge_id") == len(edges) + 1, label + "paired edge sequence")
            if previous_edge is not None:
                checks.need(stamp - previous_edge["time_ps"] == schema["period_ps"], label + "clock period")
                for name in schema["continuity"]:
                    checks.need(event["pre"].get(name) == previous_edge["post"].get(name),
                                label + "pre/post continuity " + name)
            edges.append(event)
            previous_edge = event
        else:
            pins.append(event)
    checks.need(bool(edges), "missing paired edges")
    checks.need(bool(pins), "missing immediate pin callbacks")
    return edges, pins


def check_loader(edges, image, config, checks):
    writes = []
    tx_writes = []
    starts, seals, arms, begins = [], [], [], []
    for edge in edges:
        pre, post = edge["pre"], edge["post"]
        for field in ("begin_load", "image_we", "seal", "tx_we", "arm", "start"):
            if pre[field] == "1":
                checks.need(pre["running"] == "0", "host control inside RUN: " + field)
        if pre["begin_load"] == "1":
            begins.append(edge["edge_id"])
        if pre["image_we"] == "1":
            writes.append((number(pre["image_address"]), number(pre["image_data"]), edge["edge_id"]))
        if pre["tx_we"] == "1":
            tx_writes.append((number(pre["tx_address"]), number(pre["tx_input"]), edge["edge_id"]))
        if pre["seal"] == "1":
            seals.append(edge["edge_id"])
        if pre["arm"] == "1":
            arms.append(edge["edge_id"])
            checks.need(number(pre["arm_tx_count"]) == 1 and number(pre["arm_rx_capacity"]) == 1,
                        "ARM initialized extent/capacity")
        if pre["start"] == "1":
            starts.append(edge["edge_id"])
            checks.need(post["running"] == "1" and number(post["run_ticks"]) == 0, "public START epoch")
            for field in ("entry_row", "initial_value", "initial_oe", "drive_allow", "open_drain"):
                checks.need(number(pre[field]) == config[field], "START metadata " + field)
        if pre["rx_re"] == "1":
            checks.need(pre["running"] == "0" and post["rx_read_valid"] == "0", "empty RX public read")
        if pre["clear"] == "1":
            checks.need(post["running"] == "0" and number(post["run_ticks"]) == 0, "fixture clear")
    checks.need([(a, b) for a, b, _ in writes] == list(enumerate(image)), "public image preload byte/order")
    checks.need([(a, b) for a, b, _ in tx_writes] == [(0, 166)], "public TX preload extent/data")
    checks.need(len(begins) == len(seals) == len(arms) == len(starts) == 1, "unique load/seal/arm/start")
    if begins and writes and seals and arms and starts and tx_writes:
        checks.need(begins[0] < writes[0][2] <= writes[-1][2] < seals[0] < arms[0] < starts[0]
                    and begins[0] < tx_writes[0][2] < arms[0], "public loader causal order")
    checks.need(sum(e["pre"]["clear"] == "1" for e in edges) == config["clear_edges"], "clear edge count")
    checks.need(any(e["pre"]["rx_re"] == "1" for e in edges), "missing offRUN public empty drain")
    return starts[0] if len(starts) == 1 else None


def check_smoke(edges, schema, expected, checks):
    action_edges = []
    ticks = {}
    entry_edges = []
    for edge in edges:
        pre, post = edge["pre"], edge["post"]
        if pre["running"] == "0" and post["running"] == "1":
            entry_edges.append(edge)
        if pre["running"] == "1":
            tick = number(pre["run_ticks"])
            tick = None if tick is None else tick + 1
            checks.need(tick is not None, "unknown elapsed in RUN")
            if tick is None:
                continue
            ticks[tick] = edge
            checks.need(number(pre["now22"]) == tick, "decision time old_elapsed+1")
            checks.need(number(post["run_ticks"]) == tick, "ordinary RUN/END elapsed commit")
            checks.need(pre["stop"] == "0" and pre["reject_now"] == "0", "unexpected smoke veto")
            if pre["held_valid"] == "1":
                checks.need(pre["static_illegal"] == "0" and pre["static_bounds"] == "0", "unexpected OLD valid raw static fault")
            checks.need(post["observed"].lower() == pre["raw"].lower(), "front-end must register actual old resolved wire")
            if pre["held_valid"] == "1":
                pc = number(pre["pc"])
                checks.need(pc in expected["action_pcs"], "held PC bounds")
                if pc in expected["action_pcs"]:
                    row_index = pc // (expected["record_bits"] // 8)
                    checks.need(number(pre["row"]) == int(expected["row_words_hex"][row_index], 16), "OLD held image identity")
            if pre["fire"] == "1":
                action_edges.append(edge)
                checks.need(pre["held_valid"] == "1", "action requires OLD complete held validity")
            else:
                checks.need(post["shift"] == pre["shift"] and post["driven"] == pre["driven"],
                            "fetch/idle edge cannot mutate serial state")
        if pre["clear"] == "0":
            checks.need(post["observed"].lower() == pre["raw"].lower(), "registered actual resolved observation")
        for side in ("pre", "post"):
            values = edge[side]
            if number(values["pin_value"]) is not None and number(values["pin_oe"]) is not None:
                resolved = (number(values["pin_value"]) & number(values["pin_oe"])) | ((~number(values["pin_oe"])) & 255)
                checks.need(number(values["peer_oe"]) == 0 and number(values["peer_value"]) == 0
                            and number(values["raw"]) == resolved, "actual PP/pullup resolved wire truth")
    checks.need(len(entry_edges) == 1, "unique RUN entry")
    actual_ticks = [number(e["pre"]["run_ticks"]) + 1 for e in action_edges]
    checks.need(actual_ticks == expected["action_ticks"], "independent exact accepted action ticks")
    checks.need([number(e["pre"]["pc"]) for e in action_edges] == expected["action_pcs"], "accepted PC sequence")
    actual_requests = [tick for tick, e in ticks.items() if e["pre"]["fetch_request"] == "1"]
    checks.need(actual_requests == expected["request_ticks"], "cold/successor request schedule")
    record_bytes = expected["record_bits"] // 8
    image = bytes.fromhex(expected["image_hex"])
    for pc, request_tick in enumerate(expected["request_ticks"]):
        request = ticks.get(request_tick)
        checks.need(request is not None and request["pre"]["held_valid"] == "0", "request only empty held slot")
        if request:
            checks.need(number(request["pre"]["fetch_address"]) == pc * record_bytes, "request byte address")
        for lane in range(record_bytes):
            read = ticks.get(request_tick + lane + 1)
            assembly = ticks.get(request_tick + lane + 2)
            checks.need(read is not None and assembly is not None, "missing fetch clock")
            if read is None or assembly is None:
                continue
            post = read["post"]
            checks.need(post["fetch_read"] == "1" and post["fetch_response_valid"] == "1"
                        and number(post["fetch_read_address"]) == pc * record_bytes + lane
                        and number(post["fetch_response_lane"]) == lane
                        and number(post["fetch_response_data"]) == image[pc * record_bytes + lane],
                        "native registered byte response/lane/data")
            checks.need(assembly["pre"]["fetch_response_valid"] == "1"
                        and number(assembly["pre"]["fetch_response_lane"]) == lane
                        and number(assembly["post"]["fetch_assembled"]) == lane + 1,
                        "assembly must read OLD response once")
        final = ticks.get(request_tick + record_bytes + 1)
        if final:
            checks.need(final["pre"]["held_valid"] == "0" and final["pre"]["fire"] == "0"
                        and final["post"]["held_valid"] == "1", "no same-edge final-fill execute")
    check_action_data(action_edges, expected, checks)
    if len(action_edges) >= 2:
        req_tick = expected["action_ticks"][0]
        request, response, consume = ticks[req_tick], ticks[req_tick + 1], action_edges[1]
        checks.need(request["pre"]["tx_request"] == "1" and request["post"]["tx_pending"] == "1"
                    and request["post"]["tx_response_valid"] == "0", "TX request pending stage")
        checks.need(response["pre"]["fire"] == "0" and response["post"]["tx_pending"] == "0"
                    and response["post"]["tx_response_valid"] == "1"
                    and number(response["post"]["tx_data"]) == 166, "automatic response during fetch")
        checks.need(consume["pre"]["tx_response_valid"] == "1" and number(consume["pre"]["tx_data"]) == 166
                    and consume["post"]["tx_response_valid"] == "0", "consume OLD TX response")
    terminal = ticks.get(expected["terminal_tick"])
    checks.need(terminal is not None, "missing expected terminal edge")
    if terminal:
        post = terminal["post"]
        checks.need(post["running"] == "0" and post["done"] == "1" and post["fault"] == "0"
                    and number(post["reason"]) == 1 and number(post["run_ticks"]) == expected["terminal_run_ticks"],
                    "ordinary END terminal status/elapsed")
        tail = [e for e in edges if e["edge_id"] > terminal["edge_id"]]
        checks.need(len(tail) >= expected["terminal_tail_edges"], "truncated terminal tail")
        for edge in tail:
            post = edge["post"]
            checks.need(post["running"] == "0" and post["done"] == "1" and post["fault"] == "0"
                        and number(post["reason"]) == 1 and number(post["pin_value"]) == 0 and number(post["pin_oe"]) == 0
                        and number(post["run_ticks"]) == expected["terminal_run_ticks"], "terminal tail latch/output hold")
    return {"action_ticks": actual_ticks, "request_ticks": actual_requests,
            "stall_edges": sum(e["pre"]["fire"] == "0" for e in ticks.values()),
            "stall_scope": "nonfiring RUN edges; this scalar smoke has only actual image/TX occupancy, no WAIT/due attribution"}


def check_action_data(action_edges, expected, checks):
    for index, edge in enumerate(action_edges[:6]):
        pre, post = edge["pre"], edge["post"]
        for field, values in (("shift", expected["post_action_shift"]), ("driven", expected["post_action_driven"]),
                              ("pin_value", expected["post_action_pin_value"]), ("pin_oe", expected["post_action_pin_oe"])):
            if values[index] is not None:
                checks.need(number(post[field]) == values[index], "action %d post %s old-source/result" % (index, field))
        checks.need(number(post["consumed_tx"]) == (0 if index == 0 else 1), "one TX consume count")
        checks.need(number(post["rx_count"]) == 0 and post["rx_pending"] == "0", "no fabricated RX publication")


def parse_vcd(path):
    """Read native public values at each emitted timestamp, preserving X/Z.

    No inferred delta ordering. End-of-timestamp values only; aliases supported.
    """
    scope, names, histories = [], {}, {}
    timestamp, scale_ps, header = 0, None, True
    lines = Path(path).read_text().splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if header:
            if line.startswith("$scope"):
                scope.append(line.split()[2])
            elif line.startswith("$upscope"):
                scope.pop()
            elif line.startswith("$var"):
                tokens = line.split()
                names[".".join(scope + [tokens[4]])] = (tokens[3], int(tokens[2]))
                histories.setdefault(tokens[3], [])
            elif line.startswith("$timescale"):
                text = line
                while "$end" not in text:
                    index += 1
                    text += " " + lines[index].strip()
                match = re.search(r"(\d+)\s*(s|ms|us|ns|ps|fs)", text)
                if not match:
                    raise ValueError("VCD timescale")
                scale_ps = int(match[1]) * {"s":10**12,"ms":10**9,"us":10**6,"ns":1000,"ps":1,"fs":0.001}[match[2]]
            elif line.startswith("$enddefinitions"):
                header = False
        elif line.startswith("#"):
            timestamp = int(line[1:])
        elif line and line[0] in "bB01xXzZ":
            if line[0] in "bB":
                bits, code = line[1:].split()
            else:
                bits, code = line[0], line[1:]
            if code in histories:
                histories[code].append((int(timestamp * scale_ps), bits.lower()))
        index += 1
    if scale_ps is None:
        raise ValueError("missing VCD timescale")
    return names, histories


def check_vcd(path, mapping, edges, pins, schema, checks):
    names, histories = parse_vcd(path)
    selected = {}
    for field in PUBLIC_VCD:
        name = mapping.get(field)
        checks.need(name in names, "missing VCD public signal " + field)
        if name in names:
            selected[field] = names[name]
    if len(selected) != len(PUBLIC_VCD):
        return
    def sample(field, stamp, strict=False):
        code, width = selected[field]
        values = histories[code]
        limit = bisect.bisect_left([t for t, _ in values], stamp) if strict else bisect.bisect_right([t for t, _ in values], stamp)
        if not limit:
            return "x" * width
        bits = values[limit - 1][1]
        return bits.rjust(width, bits[0] if bits[0] in "xz" else "0")
    clk_code, _ = selected["clk"]
    positive = []
    previous = "x"
    for stamp, bits in histories[clk_code]:
        if bits == "1" and previous == "0":
            positive.append(stamp)
        previous = bits
    checks.need(len(edges) == len(positive), "JSONL omits native clock edges")
    for index, edge in enumerate(edges):
        stamp = edge["time_ps"]
        if index < len(positive):
            checks.need(stamp == positive[index] + schema["settled_ps"], "native clock/settled timestamp join")
        for field in PIN_FIELDS:
            checks.need(edge["post"][field].lower() == sample(field, stamp), "VCD/postedge public join " + field)
            if "pre" in edge:
                checks.need(edge["pre"][field].lower() == sample(field, stamp - schema["settled_ps"], strict=True),
                            "VCD/preedge public join " + field)
    lastpins = {pin["time_ps"]: pin for pin in pins}
    changes = sorted({stamp for field in PIN_FIELDS for stamp, _ in histories[selected[field][0]]})
    previous_tuple = None
    for stamp in changes:
        values = tuple(sample(field, stamp) for field in PIN_FIELDS)
        if values != previous_tuple:
            checks.need(stamp in lastpins, "missing immediate callback at native public change %d" % stamp)
            if stamp in lastpins:
                checks.need(tuple(lastpins[stamp][field].lower() for field in PIN_FIELDS) == values,
                            "callback/native resolved tuple mismatch %d" % stamp)
        previous_tuple = values
    for pin in pins:
        checks.need(pin["time_ps"] in changes, "callback timestamp has no native public change")


def check_attempt(manifest_path):
    manifest_path = Path(manifest_path)
    checks = Checks()
    manifest = json.loads(manifest_path.read_text())
    paths = check_manifest(manifest, manifest_path.parent, checks)
    branch = manifest.get("branch")
    metrics = {}
    required = ("expectations", "schema", "config", "image_bin", "image_hex", "image_rows",
                "program", "image_metadata", "trace", "vcd")
    if branch in ("A32", "C128") and all(paths.get(name) for name in required):
        all_expected = json.loads(paths["expectations"].read_text())
        expected = all_expected[branch]
        schema = json.loads(paths["schema"].read_text())
        config = json.loads(paths["config"].read_text())
        local = Path(__file__).parent
        for role, filename in (("expectations", "smoke-expectations.json"),
                               ("schema", "trace-schema.json"), ("config", "smoke-config.json")):
            checks.need(digest(paths[role]) == digest(local / filename), "independent frozen authority changed: " + role)
        program_name = ("a" if branch == "A32" else "c") + "-scalar-smoke.json"
        checks.need(digest(paths["program"]) == digest(local / "programs" / program_name), "independent program source changed")
        checks.need(any(source.get("role") == "checker" and source.get("sha256") == digest(__file__)
                        for source in manifest.get("sources", [])), "manifest does not bind this independent checker")
        checks.need(config.get("case") == "scalar-smoke" and config.get("tx_bytes") == [166]
                    and config.get("capacity_bytes") == 128 and config.get("period_ps") == 50000
                    and config.get("settled_ps") == 1, "independent fixed smoke configuration")
        check_images(paths, branch, expected, checks)
        records = [json.loads(line) for line in paths["trace"].read_text().splitlines() if line.strip()]
        edges, pins = envelope(records, schema, checks)
        check_loader(edges, bytes.fromhex(expected["image_hex"]), config, checks)
        metrics = check_smoke(edges, schema, expected, checks)
        checks.need(len(edges) == expected["capture_edges"] and edges[0]["time_ps"] == expected["first_time_ps"]
                    and edges[-1]["time_ps"] == expected["last_time_ps"], "independent fixed whole capture window")
        starts = [e["edge_id"] for e in edges if e["pre"]["start"] == "1"]
        checks.need(starts == [expected["start_global_edge"]], "independent START global clock")
        drains = [(e["edge_id"], number(e["pre"]["rx_read_address"])) for e in edges if e["pre"]["rx_re"] == "1"]
        checks.need(drains == list(zip(expected["rx_drain_global_edges"], range(16))), "fixed complete public RX drain window")
        check_vcd(paths["vcd"], manifest.get("vcd_signals", {}), edges, pins, schema, checks)
        capture = manifest.get("capture", {})
        checks.need(capture.get("edge_count") == len(edges) and capture.get("terminal_tail_edges") == 4,
                    "manifest full capture extent")
        checks.need(bool(edges) and capture.get("first_time_ps") == edges[0]["time_ps"]
                    and capture.get("last_time_ps") == edges[-1]["time_ps"], "manifest timestamp extent")
    return {"schema":"g201-ac-independent-check-result-v1", "branch":branch,
            "case":manifest.get("case"), "accepted":not checks.errors, "checks":checks.count,
            "errors":checks.errors, "metrics":metrics,
            "scope":"six-row scalar loaded smoke only; no PHASE/BYTE, timing/fault/RX-prefix/physical acceptance"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = check_attempt(args.manifest)
    except (ValueError, KeyError, IndexError, TypeError, OSError) as error:
        result = {"accepted":False,"errors":["malformed/missing evidence: " + str(error)]}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
