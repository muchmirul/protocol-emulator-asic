#!/usr/bin/env python3
"""Supplemental accepted-work fault/STOP check on a new native A/C attempt.

No DUT, assembler, old checker or project package is imported or executed.
An accepted result is this safety supplement only, not full-case acceptance.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shlex

HERE = Path(__file__).resolve().parent
REQUIREMENTS_SHA256 = "a3bbf97dbd51a612f21dcd2e59af5752148c1bafb042070efff9f6048f4ef99d"
PERIOD_PS, FIRST_EDGE_PS, SETTLED_PS = 50000, 25000, 1
PIN_FIELDS = ("running", "pin_value", "pin_oe", "peer_value", "peer_oe", "raw", "observed")


def digest(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def number(bits):
    return int(bits, 2) if isinstance(bits, str) and re.fullmatch("[01]+", bits) else None


class Checks:
    def __init__(self):
        self.errors, self.count = [], 0

    def need(self, condition, message):
        self.count += 1
        if not condition:
            self.errors.append(message)


def expect(checks, values, fields, label):
    for name, wanted in fields.items():
        checks.need(number(values.get(name)) == wanted, label + ": " + name)


def retain(checks, old, new, fields, label):
    for name in fields:
        checks.need(isinstance(old.get(name), str) and
                    old[name].lower() == new.get(name, "").lower(), label + ": " + name)


def bound(item, base, checks, label):
    if not isinstance(item, dict) or not isinstance(item.get("path"), str):
        raise ValueError(label + " missing path/hash binding")
    path = Path(item["path"])
    path = path if path.is_absolute() else base / path
    checks.need(digest(path) == item.get("sha256"), label + " hash: " + str(path))
    return path.resolve()


def utc(value):
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.tzinfo is None or result.utcoffset().total_seconds() != 0:
        raise ValueError("explicit UTC timestamp required")
    return result


def read_requirements():
    path = HERE / "requirements.json"
    if digest(path) != REQUIREMENTS_SHA256:
        raise ValueError("frozen independent requirements changed")
    return json.loads(path.read_text())


def check_inputs(manifest_path, expectation_path, req, checks):
    manifest_path, expectation_path = Path(manifest_path).resolve(), Path(expectation_path).resolve()
    manifest, case = json.loads(manifest_path.read_text()), json.loads(expectation_path.read_text())
    checks.need(case.get("schema") == "g201-accepted-work-case-v1" and
                case.get("mode") == "new-native-supplement", "new safety expectation mode")
    checks.need(manifest.get("schema") == "g201-ac-execution-attempt-v1", "producer manifest schema")
    checks.need(manifest.get("branch") == case.get("branch") and
                manifest.get("case") == case.get("case_id"), "selected branch/case")
    checks.need(manifest.get("native_exit_code") == 0, "native attempt exit must be zero")
    scope_path = bound(req["owner_scope"], HERE, checks, "owner scope")
    scope = json.loads(scope_path.read_text())
    frozen = utc(manifest["frozen_utc"])
    checks.need(frozen >= utc(scope["created_utc"]), "new freeze; legacy attempts cannot gain acceptance")
    source_case = bound(case["source_case"], expectation_path.parent, checks, "source case anchor")
    original = json.loads(source_case.read_text())
    checks.need(original.get("case_id") == case.get("case_id") and
                original.get("branch") == case.get("branch"), "anchor case identity")
    for name, wanted in case["terminal"].items():
        checks.need(original["expected"]["terminal"].get(name) == wanted,
                    "independent terminal copied from source definition: " + name)
    sources = manifest.get("sources", [])
    bound_sources = [(source, bound(source, manifest_path.parent, checks, "frozen source"))
                     for source in sources]
    hashes = {digest(path) for _, path in bound_sources}
    for path in (Path(__file__), HERE / "test_check_accepted_work.py", HERE / "requirements.json",
                 expectation_path, source_case, scope_path):
        checks.need(digest(path) in hashes, "source freeze omits safety authority: " + path.name)
    identities = req["hardware_identities"]
    hardware = [identities["candidate_" + case["branch"]]] + [identities[name] for name in
                ("fetch", "payload", "pin_policy", "decoder")]
    compile_paths = []
    for identity in hardware:
        matches = [str(path) for source, path in bound_sources if source.get("sha256") == identity["sha256"]]
        checks.need(bool(matches), "unchanged hardware binding: " + identity["path"])
        compile_paths.append(matches)
    testbenches = [str(path) for source, path in bound_sources if source.get("role") == "testbench"]
    checks.need(bool(testbenches), "native testbench source binding")
    commands = manifest.get("commands", [])
    checks.need(len(commands) >= 3, "producer assembly/compile/simulation command records")
    argvs = []
    for command in commands:
        argv = shlex.split(command["command"])
        argvs.append(argv)
        checks.need(bool(argv) and command.get("exit_code") == 0, "successful exact producer command")
        checks.need(frozen <= utc(command["started_utc"]) <= utc(command["finished_utc"]),
                    "producer command follows unique freeze")
        for stream in ("stdout_log", "stderr_log"):
            bound(command[stream], manifest_path.parent, checks, "producer command " + stream)
    checks.need(any(any(Path(arg).name == "iverilog" for arg in argv) and
                    all(any(path in argv for path in group) for group in compile_paths) and
                    any(path in argv for path in testbenches) for argv in argvs),
                "compile consumes exact unchanged hardware and native testbench")
    artifacts = manifest.get("artifacts", {})
    checks.need({"trace", "vcd", "schema", "safety_schema", "expectations"} <= set(artifacts), "native evidence roles")
    paths = {name: bound(item, manifest_path.parent, checks, "artifact " + name)
             for name, item in artifacts.items()}
    actual_case = json.loads(paths["expectations"].read_text())
    checks.need(actual_case.get("case_id") == case["case_id"] and
                actual_case.get("branch") == case["branch"], "producer expectation identity")
    for name in ("fixture", "manual_record_words_hex", "manual_image_hex", "entry_row", "capacity_bytes"):
        checks.need(actual_case.get(name) == original.get(name), "producer keeps source fixture/image: " + name)
    for name, wanted in case["terminal"].items():
        checks.need(actual_case["expected"]["terminal"].get(name) == wanted,
                    "producer keeps independent terminal: " + name)
    checks.need(all(digest(paths[name]) in hashes for name in ("schema", "safety_schema", "expectations")),
                "producer original/safety schema/case frozen before native work")
    return manifest, case, paths


def validate_schema(schema, branch, req, checks):
    widths = {**req["required_widths"], **(req["resident_widths"] if branch == "C128" else {})}
    for name, width in widths.items():
        checks.need(schema.get("widths", {}).get(name) == width, "required exact width: " + name)
        for side in ("pre", "post"):
            checks.need(name in schema.get("edge", {}).get(side, []), "paired schema field " + side + ": " + name)
    checks.need(schema.get("period_ps") == PERIOD_PS and schema.get("settled_ps") == SETTLED_PS,
                "unchanged nominal clock/settled observation")
    return widths


def envelope(records, schema, case, req, checks):
    edges, pins = [], []
    last_time, previous = -1, None
    widths = validate_schema(schema, case["branch"], req, checks)
    continuity = set(req["ordinary_retain"] + req["post_cleanup_zero"] +
                     ["running", "done", "fault", "reason", "run_ticks"])
    if case["branch"] == "C128":
        continuity.update(req["resident_retain"] + req["resident_cleanup_zero"])
    for index, event in enumerate(records):
        checks.need(type(event.get("seq")) is int and event["seq"] == index, "unfiltered ordered seq")
        stamp = event.get("time_ps")
        checks.need(type(stamp) is int and stamp >= last_time, "monotonic integer ps")
        last_time = stamp
        kind = event.get("kind")
        checks.need(kind in ("edge", "pin"), "known trace record kind")
        if kind == "edge":
            eid = event.get("edge_id")
            checks.need(type(eid) is int and eid > 0 and
                        stamp == FIRST_EDGE_PS + SETTLED_PS + (eid - 1) * PERIOD_PS,
                        "absolute native positive-edge calendar")
            for side in ("pre", "post"):
                for name, width in widths.items():
                    bits = event.get(side, {}).get(name)
                    checks.need(isinstance(bits, str) and re.fullmatch("[01xXzZ]{%d}" % width, bits) is not None,
                                "width-exact four-state " + side + ": " + name)
            if previous is not None and eid == previous["edge_id"] + 1:
                retain(checks, previous["post"], event["pre"], continuity, "adjacent-edge continuity")
            edges.append(event)
            previous = event
        elif kind == "pin":
            for name in PIN_FIELDS:
                width = widths[name]
                checks.need(isinstance(event.get(name), str) and
                            re.fullmatch("[01xXzZ]{%d}" % width, event[name]) is not None,
                            "width-exact immediate callback: " + name)
            pins.append(event)
    checks.need([edge.get("edge_id") for edge in edges] == case["capture"]["sampled_edge_ids"],
                "exact full or explicitly sparse paired calendar")
    checks.need(bool(pins) and pins[0].get("time_ps") == 0, "time-zero immediate callback")
    return edges, pins


def derived_accepted_work(pre, post, req):
    """A checker result, not a DUT wire or a raw-intent alias."""
    values = [number(pre.get(name)) for name in req["pre_zero"]]
    values += [number(post.get(name)) for name in req["post_registered_zero"]]
    return None if any(value is None for value in values) else int(any(values))


def check_edges(edges, case, req, checks):
    capture, terminal = case["capture"], case["terminal"]
    start, term = capture["start_edge_id"], capture["start_edge_id"] + terminal["tick"]
    by_id = {edge["edge_id"]: edge for edge in edges}
    checks.need([edge["edge_id"] for edge in edges if number(edge["pre"].get("start")) == 1] == [start],
                "sole source-scheduled START")
    discovered = [edge["edge_id"] for edge in edges if number(edge["pre"].get("running")) == 1 and
                  (number(edge["pre"].get("stop")) == 1 or number(edge["pre"].get("reject_now")) == 1)]
    checks.need(discovered == [term], "exact first oldRUN fault/STOP edge")
    if term not in by_id:
        checks.need(False, "missing selected fault/STOP edge")
        return {}
    event = by_id[term]
    pre, post = event["pre"], event["post"]
    stop = terminal["reason"] == 3 and terminal["fault"] == 0
    expect(checks, pre, {**{name: 1 for name in req["pre_one"]},
                        **{name: 0 for name in req["pre_zero"]}, "running": 1, "clear": 0,
                        "stop": int(stop)}, "terminal pre cancellation/gates")
    if not stop:
        expect(checks, pre, {"reject_now": 1, "reject_reason": terminal["reason"]}, "first fault priority")
    expect(checks, post, {name: 0 for name in req["post_registered_zero"] + req["post_cleanup_zero"]},
           "terminal registered acceptance and legitimate cancellation")
    retain(checks, pre, post, req["ordinary_retain"], "no ordinary register commit")
    if case["branch"] == "C128":
        retain(checks, pre, post, req["resident_retain"], "no resident PHASE/BYTE commit")
        expect(checks, post, {name: 0 for name in req["resident_cleanup_zero"]}, "resident terminal cleanup")
    accepted_work = derived_accepted_work(pre, post, req)
    checks.need(accepted_work == 0, "derived accepted_work must be zero")
    prefix = case["rx_prefix"]
    expect(checks, pre, {"rx_count": len(prefix), "consumed_tx": terminal["consumed_tx"]},
           "old committed prefix/TX extent")
    expect(checks, post, {"rx_count": len(prefix), "pin_oe": 0, "pin_value": 0},
           "public output release and retained complete RX prefix")
    terminal_post = {name: wanted for name, wanted in terminal.items() if name != "tick"}
    frozen_fields = list(dict.fromkeys(req["ordinary_retain"] + req["post_cleanup_zero"] +
                       req["post_registered_zero"] + (req["resident_retain"] + req["resident_cleanup_zero"]
                                                     if case["branch"] == "C128" else [])))
    drains = []
    for edge in edges:
        eid, old, new = edge["edge_id"], edge["pre"], edge["post"]
        if start < eid <= term:
            tick = eid - start
            expect(checks, old, {"running": 1, "run_ticks": tick - 1, "now22": tick}, "sampled oldRUN epoch")
            expect(checks, new, {"run_ticks": tick}, "elapsed includes fault/STOP edge")
            if eid < term:
                expect(checks, new, {"running": 1, "done": 0, "fault": 0, "reason": 0}, "no early terminal")
        if eid >= term:
            expect(checks, new, terminal_post, "first-terminal status/public tail")
            if eid > term:
                retain(checks, post, old, frozen_fields, "offRUN pre retains terminal state")
                retain(checks, post, new, frozen_fields, "offRUN post retains terminal state")
            expect(checks, old, {"clear": 0, "start": 0, "begin_load": 0, "image_we": 0,
                                 "tx_we": 0, "arm": 0, "seal": 0}, "no hidden reload after terminal")
            for side, values in (("pre", old), ("post", new)):
                if side == "post" or eid > term:
                    expect(checks, values, {"running": 0, "pin_value": 0, "pin_oe": 0},
                           "offRUN paired public release " + side)
                # Already committed bytes may become readable in terminal POST.
                reading = number(values.get("running")) == 0 and number(values.get("rx_re")) == 1
                address = number(values.get("rx_read_address"))
                valid = reading and address is not None and address < len(prefix)
                expect(checks, values, {"rx_read_valid": int(valid)}, "committed public read " + side)
                if valid:
                    expect(checks, values, {"rx_read_data": prefix[address]}, "complete prefix byte " + side)
        if eid > start + case["fixture_run_edges"] + 4:
            address = eid - start - case["fixture_run_edges"] - 5
            expect(checks, old, {"rx_re": 1, "rx_read_address": address, "running": 0}, "full public RX drain")
            drains.append(address)
    checks.need(drains == list(range(16)), "all sixteen public drain addresses")
    raw = {name: {"pre": pre[name], "post": post[name]} for name in req["raw_observations"] if name in pre}
    previous_pulses = {name: pre[name] for name in req["post_registered_zero"]}
    return {"terminal_edge_id": term, "terminal_tick": terminal["tick"], "accepted_work": accepted_work,
            "accepted_work_is": "derived checker disjunction, not a DUT wire", "raw_intent_observed": raw,
            "previous_edge_registered_pulses": previous_pulses, "rx_prefix": prefix,
            "paired_edges": len(edges), "sparse": len(edges) != capture["last_edge_id"]}


def extend(bits, width):
    bits = bits.lower()
    if not re.fullmatch("[01xz]+", bits) or len(bits) > width:
        raise ValueError("invalid VCD four-state width")
    return bits.rjust(width, bits[0] if bits[0] in "xz" else "0")


def check_vcd(path, mapping, edges, pins, schema, case, checks):
    """Stream selected native values; no inferred intra-timestamp delta order."""
    widths = {name: schema["widths"][name] for name in schema["edge"]["pre"]}
    widths["clk"] = 1
    checks.need(all(name in mapping for name in widths), "complete native VCD alias map")
    selected_names = {mapping[name]: name for name in widths if name in mapping}
    checks.need(len(selected_names) == len(widths), "unique native VCD aliases")
    selected, code_fields, scope = {}, {}, []
    parameter_codes, parameter_dump_seen = set(), False
    requests = sorted([(edge["time_ps"] - SETTLED_PS, True, i, "pre") for i, edge in enumerate(edges)] +
                      [(edge["time_ps"], False, i, "post") for i, edge in enumerate(edges)])
    callbacks = {}
    for pin in pins:
        callbacks.setdefault(pin["time_ps"], []).append(pin)
    values = {name: "x" * width for name, width in widths.items()}
    cursor, positive, timestamp, scale, header = 0, 0, None, None, True
    clock_prev, changed, last_time = "x", False, -1
    terminal_edge = case["capture"]["start_edge_id"] + case["terminal"]["tick"]
    terminal_ps = FIRST_EDGE_PS + (terminal_edge - 1) * PERIOD_PS

    def sample():
        nonlocal cursor
        _, _, index, side = requests[cursor]
        for name in widths:
            if name != "clk":
                checks.need(edges[index][side].get(name, "").lower() == values[name],
                            "native VCD/JSONL join %d %s: %s" % (edges[index]["edge_id"], side, name))
        cursor += 1

    def flush():
        if timestamp is None:
            return
        while cursor < len(requests) and requests[cursor][0] <= timestamp:
            sample()
        actual = callbacks.pop(timestamp, [])
        if timestamp >= terminal_ps:
            expect(checks, values, {"running": 0, "pin_value": 0, "pin_oe": 0},
                   "offRUN final native public release at %d" % timestamp)
            if actual:
                expect(checks, actual[-1], {"running": 0, "pin_value": 0, "pin_oe": 0},
                       "offRUN final callback public release at %d" % timestamp)
        if changed:
            checks.need(bool(actual), "missing immediate callback at native public change %d" % timestamp)
            if actual:
                checks.need(all(actual[-1][name].lower() == values[name] for name in PIN_FIELDS),
                            "last same-time callback/native tuple %d" % timestamp)
        else:
            checks.need(not actual, "callback lacks native public change %d" % timestamp)

    with Path(path).open() as stream:
        for raw in stream:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("$"):
                directive, text = line.split()[0], line
                if directive == "$dumpall":
                    # Icarus emits declared parameter constants before initial #0.
                    # This is not a runtime dump/resume and contains no wire state.
                    if header or timestamp is not None or parameter_dump_seen:
                        raise ValueError("filtered/resumed VCD forbidden")
                    for parameter_raw in stream:
                        parameter_line = parameter_raw.strip()
                        if parameter_line == "$end":
                            break
                        if parameter_line.startswith(("b", "B")):
                            parts = parameter_line[1:].split()
                            if len(parts) != 2 or not re.fullmatch("[01xzXZ]+", parts[0]):
                                raise ValueError("invalid initial parameter dump")
                            code = parts[1]
                        elif parameter_line and parameter_line[0] in "01xzXZ":
                            code = parameter_line[1:]
                        else:
                            raise ValueError("invalid initial parameter dump")
                        if code not in parameter_codes or code in code_fields:
                            raise ValueError("initial parameter dump contains non-parameter signal")
                    else:
                        raise ValueError("unterminated initial parameter dump")
                    parameter_dump_seen = True
                    continue
                if directive not in ("$dumpvars", "$end"):
                    while "$end" not in text:
                        text += " " + next(stream).strip()
                if directive in ("$dumpall", "$dumpoff", "$dumpon"):
                    raise ValueError("filtered/resumed VCD forbidden")
                if header:
                    if directive == "$scope":
                        scope.append(text.split()[2])
                    elif directive == "$upscope":
                        scope.pop()
                    elif directive == "$timescale":
                        match = re.search(r"(\d+)\s*(s|ms|us|ns|ps|fs)", text)
                        if not match:
                            raise ValueError("invalid VCD timescale")
                        factor = {"s":10**12, "ms":10**9, "us":10**6, "ns":1000, "ps":1, "fs":0.001}
                        scale = int(match[1]) * factor[match[2]]
                        if scale < 1 or int(scale) != scale:
                            raise ValueError("integral ps VCD resolution required")
                    elif directive == "$var":
                        tokens = text.split()
                        if tokens[1] == "parameter":
                            parameter_codes.add(tokens[3])
                        name = ".".join(scope + [tokens[4]])
                        if name in selected_names:
                            field, width, code = selected_names[name], int(tokens[2]), tokens[3]
                            checks.need(width == widths[field], "native VCD declared width: " + field)
                            selected[field] = code
                            code_fields.setdefault(code, []).append(field)
                    elif directive == "$enddefinitions":
                        header = False
                        checks.need(set(selected) == set(widths), "all native VCD fields declared")
                        if scale is None:
                            raise ValueError("missing native VCD timescale")
                elif directive == "$dumpvars":
                    if timestamp not in (None, 0):
                        raise ValueError("only initial VCD dumpvars allowed")
                    if timestamp is None:
                        timestamp = last_time = 0
                elif directive not in ("$end", "$comment"):
                    raise ValueError("unexpected native VCD directive " + directive)
                continue
            if header:
                raise ValueError("VCD value before definitions")
            if line.startswith("#"):
                stamp = int(line[1:]) * int(scale)
                if stamp < last_time:
                    raise ValueError("reversed native VCD time")
                if timestamp is None or stamp != timestamp:
                    flush()
                    while cursor < len(requests) and (requests[cursor][0] < stamp or
                          (requests[cursor][0] == stamp and requests[cursor][1])):
                        sample()
                    timestamp, changed = stamp, False
                last_time = stamp
                continue
            if timestamp is None:
                raise ValueError("native VCD missing initial time")
            if line[0] in "bB":
                bits, code = line[1:].split()
            elif line[0] in "01xXzZ":
                bits, code = line[0], line[1:]
            else:
                continue
            for name in code_fields.get(code, []):
                value = extend(bits, widths[name])
                if name == "clk":
                    checks.need(value in ("0", "1"), "native clock cannot be unknown")
                    if value == "1" and clock_prev == "0":
                        positive += 1
                        checks.need(timestamp == FIRST_EDGE_PS + (positive - 1) * PERIOD_PS,
                                    "entire native clock calendar, including sparse gaps")
                    clock_prev = value
                elif name in PIN_FIELDS and values[name] != value:
                    changed = True
                values[name] = value
    flush()
    checks.need(cursor == len(requests), "VCD covers every paired safety sample")
    checks.need(positive == case["capture"]["last_edge_id"], "complete native positive-clock extent")
    checks.need(not callbacks, "all immediate callback timestamps exist in native VCD")
    return {"native_positive_edges": positive, "native_joined_fields": len(widths) - 1}


def check_attempt(manifest_path, expectation_path):
    checks = Checks()
    manifest_hash = digest(manifest_path)
    req = read_requirements()
    manifest, case, paths = check_inputs(manifest_path, expectation_path, req, checks)
    schema = json.loads(paths["safety_schema"].read_text())
    original_schema = json.loads(paths["schema"].read_text())
    for name, width in original_schema["widths"].items():
        checks.need(schema.get("widths", {}).get(name) == width, "superset preserves original width: " + name)
    for side in ("pre", "post"):
        checks.need(set(original_schema["edge"][side]) <= set(schema["edge"][side]),
                    "superset preserves original paired fields: " + side)
    records = [json.loads(line) for line in paths["trace"].read_text().splitlines() if line.strip()]
    edges, pins = envelope(records, schema, case, req, checks)
    metrics = check_edges(edges, case, req, checks)
    metrics.update(check_vcd(paths["vcd"], manifest["vcd_signals"], edges, pins, schema, case, checks))
    checks.need(digest(manifest_path) == manifest_hash, "completed producer manifest unchanged by checker")
    return {"schema": "g201-accepted-work-result-v1", "accepted": not checks.errors,
            "scope": "new native finite fault/STOP safety supplement only", "full_case_acceptance": False,
            "branch": case["branch"], "case": case["case_id"], "checks": checks.count,
            "errors": checks.errors, "metrics": metrics, "manifest_sha256": manifest_hash,
            "expectation_sha256": digest(expectation_path), "checker_sha256": digest(__file__),
            "requirements_sha256": REQUIREMENTS_SHA256, "constants_changed": []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--expectation", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = check_attempt(args.manifest, args.expectation)
    except (ValueError, KeyError, IndexError, TypeError, OSError, StopIteration) as error:
        result = {"schema": "g201-accepted-work-result-v1", "accepted": False,
                  "full_case_acceptance": False, "errors": ["malformed/missing safety evidence: " + str(error)]}
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
