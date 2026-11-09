#!/usr/bin/env python3
"""Finite watchdog evidence checker, not an independent two-million-edge proof.

Only fixed source-authored A32/C128 NOP cases are supported. Native every-oldRUN
assertions are separately SHA-bound receipts. This checker independently checks
bounded paired landmarks, the entire VCD clock calendar and public callbacks.
No DUT, assembler, simulation or HDL module is imported or executed.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "residual"
VENDOR = BASE / "vendor" / "ac-common"
COMMON_PATH = VENDOR / "broad" / "check_common.py"
SCHEMA_PATH = HERE / "trace-schema-watchdog-validity-host-v7.json"
STATIC_FIELDS = ("static_illegal", "static_bounds")
COMMON_SHA256 = "1bf790d17041fd88e56fe32b73e42920e3de62adc9152b235aca18f1f930982d"
CASE_HASHES = {'a32-watchdog-2m.json': 'db42713ec73cbab7b088d92a58cec29a3c1707df2085934d2267047e95bc42e1', 'c128-watchdog-2m.json': 'af826146b7b725466b097b8e0eff5635ce2af4aeb418be581889da24084df6e7'}
SOURCE_HASHES = {'a32-watchdog-2m.json': '732de0d133e80b1d1c8579b8c9304733a2f4ecfafa47c491f1f892c81883d92a', 'c128-watchdog-2m.json': '32f9b61f9b2e00e712ac7e1a5334e6a44ba9dfea586862f327e983efae03647f'}
CONTRACT_SHA256 = '330bf9a10456aa77bd3edea6920d37c4010118c2b67dda0c2dffc77f30d3028d'
CANDIDATE_HASHES = {
    "A32": "0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35",
    "C128": "1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253",
}
PROFILE_SHA256 = "a142d8cfa1156906905f2350be173c19b4b233cbe710c9f6ff1e59ea448cb085"
NATIVE_LOG_CONTRACT_SHA256 = "814121f84bdf8d99332681b749176a050f6889d46efc51baa6ed3c8566b4e73b"
VENDOR_HASHES = {'broad/check_common.py': '1bf790d17041fd88e56fe32b73e42920e3de62adc9152b235aca18f1f930982d', 'broad/test_check_common.py': '3383540a1dd1f64dd71a662030c1b88974a9a3eb3d552cd38c5d2582c84136c6', 'broad/trace-schema-common-expanded.json': '74c60261550a391b9d5ca6835ab9660da2fc3b2b9955105f22fc9a84f907d607', 'check_trace.py': '590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83', 'trace-schema.json': 'b4aba16dfc1dad9d8bbca7b49c2faccf56c5c14b8cdfeac5cb0f343f4be4930f'}
FETCH_PHASE_DISPOSITION_SHA256 = "96e87f81aef87286e18e3c4ac85671e477b704d1066009c45dddaae575ca0890"
WATCHDOG = 2000000
PERIOD_PS = 50000
FIRST_EDGE_PS = 25000
PIN_FIELDS = ("running", "pin_value", "pin_oe", "peer_value", "peer_oe", "raw", "observed")
ASSERTION_GROUPS = ("elapsed_run_epoch", "no_earlier_terminal", "pin_serial_timer_hold",
                    "fetch_pattern_bounds", "pending_cancel_tail")
CALLBACK_POLICY = "all-actual-immediate-unfiltered"


def digest(path):
    """Same SHA256 as the frozen helper, without loading full VCDs into memory."""
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


_spec = importlib.util.spec_from_file_location("watchdog_frozen_common", COMMON_PATH)
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
# Preserve the frozen provenance logic; replace only its byte-loading SHA routine.
common.digest = digest
common._helpers.digest = digest
Checks, number, binary = common.Checks, common.number, common.binary


def calendar(record_bytes):
    start = record_bytes + 6
    ticks = set(range(1, 201)) | set(range(WATCHDOG - 63, WATCHDOG + 1))
    ticks.update(range(100000, WATCHDOG + 1, 100000))
    ticks.update((WATCHDOG // (record_bytes + 3) * (record_bytes + 3), WATCHDOG - 1))
    return sorted(set(range(1, start + 1)) | {start + t for t in ticks}
                  | set(range(start + WATCHDOG + 1, start + WATCHDOG + 21)))


def load_case(path, checks):
    path = Path(path).resolve()
    if path.name not in CASE_HASHES:
        raise ValueError("unsupported watchdog case")
    checks.need(digest(path) == CASE_HASHES[path.name], "frozen watchdog case SHA")
    case = json.loads(path.read_text())
    branch = "A32" if path.name.startswith("a32-") else "C128"
    size = 4 if branch == "A32" else 16
    checks.need(case.get("case_id") == path.stem and case.get("branch") == branch, "case identity")
    checks.need(case.get("manual_image_hex") == "00" * size, "manual zero NOP image")
    checks.need(case.get("manual_record_words_hex") == ["0" * (2 * size)], "manual zero NOP word")
    checks.need(case.get("capacity_bytes") == 128
                and case.get("entry_row") == 0, "fixed capacity/entry")
    source = (path.parent / case["program"]).resolve()
    checks.need(source.name in SOURCE_HASHES and digest(source) == SOURCE_HASHES.get(source.name),
                "frozen NOP public source SHA")
    row = {"op": "NOP", "next": 0, "stamp": 0}
    if branch == "C128":
        row.update(kind="SCALAR", alt=0, stamp=0)
    checks.need(json.loads(source.read_text()) == {"rows": [row]}, "independent zero NOP public operands")
    expected_ids = calendar(size)
    landmarks = case.get("expected", {}).get("landmarks", [])
    checks.need([item.get("edge_id") for item in landmarks] == expected_ids,
                "source fixed landmark calendar")
    contract = json.loads((HERE / "watchdog" / "adapter-contract.json").read_text())
    schema = json.loads(SCHEMA_PATH.read_text())
    checks.need(case.get("decode_applicability") == contract.get("decode_applicability")
                == schema.get("static_decode_applicability"),
                "source explicit static decode applicability")
    host_scope = contract.get("host_legality_applicability", {})
    checks.need(case.get("host_legality_applicability") == host_scope,
                "source explicit fixed raw-host applicability")
    for field in ("authority", "raw_fields", "native_bindings"):
        checks.need(schema.get("watchdog_host_scope", {}).get(field) == host_scope.get(field),
                    "schema fixed raw-host binding " + field)
    for item in landmarks:
        edge_id = item["edge_id"]
        checks.need(item.get("time_ps") == FIRST_EDGE_PS + 1 + (edge_id - 1) * PERIOD_PS,
                    "source absolute landmark time")
        for side in ("pre", "post"):
            values = item[side]
            for field in STATIC_FIELDS:
                checks.need((values.get(field) == "0") if values.get("held_valid") == "1"
                            else field not in values,
                            "source static literal applies only to same-side held_valid1")
            host = int(side == "post" and (edge_id == size + 6 or
                       (size == 16 and edge_id == size + 4)))
            checks.need(values.get("host_illegal") == str(host), "source fixed raw-host literal")
            for field, wanted in public_controls(edge_id, size).items():
                checks.need(number(values.get(field)) == wanted,
                            "source fixed public controls " + side + " " + field)
            for field, wanted in loader_witness(edge_id, size, side).items():
                checks.need(number(values.get(field)) == wanted,
                            "source fixed loader witness " + side + " " + field)
    return case, source, size


def sparse_envelope(records, schema, expected_ids, checks):
    """Width/sequence checks without falsely asserting continuity across gaps."""
    edges, pins = [], []
    previous_time, previous_edge = -1, None
    for index, event in enumerate(records):
        label = "record %d: " % index
        checks.need(type(event.get("seq")) is int and event["seq"] == index, label + "contiguous seq")
        stamp = event.get("time_ps")
        valid_time = type(stamp) is int and stamp >= previous_time
        checks.need(valid_time, label + "nondecreasing integer timestamp")
        if valid_time:
            previous_time = stamp
        kind = event.get("kind")
        checks.need(kind in ("edge", "pin"), label + "known kind")
        if kind not in ("edge", "pin"):
            continue
        checks.need(all(key in event for key in schema[kind]["top"]), label + "top fields")
        groups = [(event, schema["pin"]["top"])] if kind == "pin" else [
            (event.get(side, {}), schema["edge"][side]) for side in ("pre", "post")]
        for group, fields in groups:
            for field in fields:
                if field in schema["widths"]:
                    width = schema["widths"][field]
                    checks.need(isinstance(group.get(field), str) and
                                re.fullmatch("[01xXzZ]{%d}" % width, group[field]) is not None,
                                label + "four-state width " + field)
        if kind == "edge":
            edge_id = event.get("edge_id")
            checks.need(type(edge_id) is int and edge_id > 0, label + "positive absolute edge ID")
            if type(edge_id) is int:
                checks.need(stamp == FIRST_EDGE_PS + 1 + (edge_id - 1) * PERIOD_PS,
                            label + "absolute edge time")
            if previous_edge is not None and edge_id == previous_edge["edge_id"] + 1:
                for field in schema["continuity"]:
                    checks.need(event["pre"].get(field, "").lower() ==
                                previous_edge["post"].get(field, "").lower(),
                                label + "adjacent-edge continuity " + field)
            edges.append(event)
            previous_edge = event
        else:
            pins.append(event)
    checks.need([edge.get("edge_id") for edge in edges] == expected_ids,
                "exact sparse calendar; no hidden paired extra/drop/reorder")
    checks.need(bool(pins) and pins[0].get("time_ps") == 0, "unfiltered time-zero callbacks")
    return edges, pins


def expect(checks, values, fields, label):
    for field, wanted in fields.items():
        checks.need(number(values.get(field)) == wanted, label + " " + field)


def public_controls(edge_id, size):
    """Source-fixed fixture operands on both sides, even while commands are idle."""
    start, terminal = size + 6, size + 6 + WATCHDOG
    image = 4 <= edge_id < size + 4
    drain = terminal + 5 <= edge_id <= terminal + 20
    return dict(clear=int(edge_id <= 2), begin_load=int(edge_id == 3), image_we=int(image),
                image_address=edge_id - 4 if image else 0, image_data=0,
                seal=int(edge_id == size + 4), tx_we=0, tx_address=0, tx_input=0,
                arm=int(edge_id == size + 5), arm_tx_count=0, arm_rx_capacity=0,
                start=int(edge_id == start), entry_row=0, stop=0, rx_re=int(drain),
                rx_read_address=edge_id - terminal - 5 if drain else 0,
                peer_value=0, peer_oe=0, initial_value=0, initial_oe=1,
                drive_allow=1, open_drain=0)


def loader_witness(edge_id, size, side):
    if edge_id == size + 4:
        return dict(running=0, armed=0, loading=int(side == "pre"),
                    executable_valid=int(side == "post"))
    if edge_id == size + 6:
        return dict(running=int(side == "post"), armed=int(side == "pre"),
                    loading=0, executable_valid=1)
    return {}


def check_landmarks(edges, case, size, checks):
    start, terminal = size + 6, size + 6 + WATCHDOG
    expected = {item["edge_id"]: item for item in case["expected"]["landmarks"]}
    zero_state = dict(E=0, D=0, L=0, due_valid=0, limit_valid=0, loop0=0, loop1=0,
                      flag=0, cmask=0, cvalue=0, wait_count=0, wait_seen=0,
                      shift=0, driven=0, shift_valid=0, nbit=0, collect=0,
                      consumed_tx=0, rx_count=0, tx_pending=0, tx_response_valid=0,
                      rx_pending=0, gate_wait_limit=0, wait_reason=0)
    canceled = dict(held_valid=0, fetch_busy=0, fetch_response_valid=0,
                    tx_pending=0, tx_response_valid=0, rx_pending=0)
    for edge in edges:
        edge_id, pre, post = edge["edge_id"], edge["pre"], edge["post"]
        for side in ("pre", "post"):
            values = edge[side]
            fields = expected.get(edge_id, {}).get(side, {})
            for field, wanted in fields.items():
                checks.need(values.get(field, "").lower() == wanted.lower(),
                            "source landmark literal %d %s %s" % (edge_id, side, field))
            host = int(side == "post" and (edge_id == start or
                       (size == 16 and edge_id == size + 4)))
            expect(checks, values, dict(host_illegal=host), "fixed raw-host literal " + side)
            expect(checks, values, public_controls(edge_id, size), "fixed public controls " + side)
            expect(checks, values, loader_witness(edge_id, size, side), "fixed loader witness " + side)
            if "held_valid" in fields or edge_id > start:
                held = values.get("held_valid")
                checks.need(held in ("0", "1"), "known held_valid for static applicability " + side)
                if held == "1":
                    expect(checks, values, dict(static_illegal=0, static_bounds=0),
                           "valid held static decode " + side)
        controls = public_controls(edge_id, size)
        if controls["start"]:
            expect(checks, post, dict(running=1, done=0, fault=0, reason=0,
                                     run_ticks=0, pc=0, held_valid=0), "START epoch")
            expect(checks, post, zero_state, "START deterministic state")
        if pre["clear"] == "1":
            expect(checks, post, dict(running=0, done=0, fault=0, reason=0, run_ticks=0),
                   "synchronous clear POST status/elapsed")
        if edge_id <= start:
            checks.need(pre["running"] == "0" or common.first_clear_unknown(edge),
                        "no early RUN; only first clear PRE unknown allowed")
            continue
        tick = edge_id - start
        for side in ("pre", "post"):
            values = edge[side]
            expect(checks, values, zero_state, "NOP timer/serial holds")
            expect(checks, values, dict(pc=0, peer_value=0, peer_oe=0, pin_value=0), "NOP public holds")
            released = tick > WATCHDOG or (side == "post" and tick == WATCHDOG)
            expect(checks, values, dict(pin_oe=0 if released else 1,
                                       raw=255 if released else 254), "actual pin hold/release")
        if tick <= WATCHDOG:
            expect(checks, pre, dict(running=1, done=0, fault=0, reason=0,
                                    run_ticks=tick - 1, now22=tick), "OLD RUN epoch")
            expect(checks, post, dict(run_ticks=tick), "elapsed commit")
            u = (tick - 1) % (size + 3)
            held = int(u == size + 2)
            terminal_now = tick == WATCHDOG
            expect(checks, pre, dict(held_valid=held, fetch_request=int(u == 0 and not terminal_now),
                                    fire=int(held and not terminal_now), global_veto=int(terminal_now),
                                    reject_now=int(terminal_now)), "closed-form OLD fetch/action/veto")
            if terminal_now:
                expect(checks, pre, dict(reject_reason=16), "watchdog current reason10")
            expect(checks, pre, dict(fetch_busy=int(1 <= u <= size + 1)), "OLD fetch occupancy")
            if 1 <= u <= size + 1:
                expect(checks, pre, dict(fetch_issued=u - 1, fetch_assembled=max(0, u - 2)),
                       "OLD qualified fetch counters")
            if pre.get("fetch_request") == "1":
                expect(checks, pre, dict(fetch_address=0), "NOP request byte PC")
            response_pre = int(2 <= u <= size + 1)
            expect(checks, pre, dict(fetch_response_valid=response_pre), "OLD response phase")
            if response_pre:
                expect(checks, pre, dict(fetch_response_lane=u - 2, fetch_response_data=0), "OLD zero response")
            if held:
                expect(checks, pre, dict(row=0, static_illegal=0, static_bounds=0), "OLD held NOP")
            if terminal_now:
                expect(checks, post, dict(running=0, done=0, fault=1, reason=16), "actual watchdog terminal10")
                expect(checks, post, canceled, "watchdog cancellation beats fill/read")
            else:
                expect(checks, post, dict(running=1, done=0, fault=0, reason=0,
                                         held_valid=int(u == size + 1),
                                         fetch_busy=int(0 <= u <= size),
                                         fetch_response_valid=int(1 <= u <= size)), "post fetch/fill lifetime")
                if 1 <= u <= size:
                    expect(checks, post, dict(fetch_response_lane=u - 1, fetch_response_data=0),
                           "registered zero byte response")
                if 2 <= u <= size + 1:
                    expect(checks, post, dict(fetch_assembled=u - 1), "OLD response assembly")
                if u == size + 1:
                    expect(checks, pre, dict(held_valid=0, fire=0), "final-fill not same-edge action")
                    expect(checks, post, dict(row=0, fetch_busy=0), "final filled NOP")
        else:
            for side in ("pre", "post"):
                expect(checks, edge[side], dict(running=0, done=0, fault=1, reason=16,
                                              run_ticks=WATCHDOG), "offRUN watchdog latch/freeze")
                expect(checks, edge[side], canceled, "terminal tail pending cancellation")
            if controls["rx_re"]:
                expect(checks, pre, dict(rx_read_address=edge_id - terminal - 5), "offRUN empty drain address")
                expect(checks, post, dict(rx_read_valid=0), "no fabricated empty RX")
        if pre.get("clear") == "0":
            checks.need(post.get("observed", "").lower() == pre.get("raw", "").lower(), "observed samples OLD raw")
    return dict(sampled_edges=len(edges), first_run_edge_id=start + 1,
                terminal_edge_id=terminal, last_nop_tick=WATCHDOG // (size + 3) * (size + 3))


def _extend(bits, width):
    bits = bits.lower()
    if not re.fullmatch("[01xz]+", bits) or len(bits) > width:
        raise ValueError("invalid VCD four-state width")
    return bits.rjust(width, bits[0] if bits[0] in "xz" else "0")


def _stream_vcd(path, mapping, edges, pins, schema, checks, *, expected_clock_count,
                first_edge_ps=FIRST_EDGE_PS, period_ps=PERIOD_PS):
    """Single pass, selected public codes only; finite tiny clocks allowed in tests.

    Production always supplies START+2M+20; no case/CLI clock-limit override.
    VCD has no reliable intra-timestamp delta order. Join each real change time
    to actual callbacks and its last tuple, never invent intermediate ordering.
    """
    fields = ("clk",) + tuple(schema["edge"]["pre"])
    checks.need(all(field in mapping for field in fields), "VCD map includes all public paired fields")
    selected_names = {mapping.get(field): field for field in fields}
    selected, code_fields, scope = {}, {}, []
    parameter_codes, parameter_dump_seen = set(), False
    requests = []
    for index, edge in enumerate(edges):
        requests.extend(((edge["time_ps"] - schema["settled_ps"], True, index, "pre"),
                         (edge["time_ps"], False, index, "post")))
    requests.sort()
    cursor, snapshots = 0, {}
    callbacks = {}
    for pin in pins:
        callbacks.setdefault(pin["time_ps"], []).append(pin)
    values = {field: "x" * (1 if field == "clk" else schema["widths"][field])
              for field in fields}
    timestamp, scale, positive, clock_prev = None, None, 0, "x"
    negative = 0
    public_changed, header, dumpvars, last_stamp = False, True, False, -1

    def sample_before(stamp):
        nonlocal cursor
        while cursor < len(requests) and (requests[cursor][0] < stamp or
              (requests[cursor][0] == stamp and requests[cursor][1])):
            _, _, index, side = requests[cursor]
            snapshots[index, side] = {field: values[field] for field in fields if field != "clk"}
            cursor += 1

    def flush():
        nonlocal cursor
        if timestamp is None:
            return
        while cursor < len(requests) and requests[cursor][0] <= timestamp:
            _, _, index, side = requests[cursor]
            snapshots[index, side] = {field: values[field] for field in fields if field != "clk"}
            cursor += 1
        actual = callbacks.pop(timestamp, [])
        if public_changed:
            checks.need(bool(actual), "missing immediate callback at VCD public change %d" % timestamp)
            if actual:
                checks.need(all(actual[-1][field].lower() == values[field] for field in PIN_FIELDS),
                            "callback/VCD literal tuple %d" % timestamp)
        else:
            checks.need(not actual, "callback has no VCD public change %d" % timestamp)

    with Path(path).open() as stream:
        for raw_line in stream:
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("$"):
                directive = line.split()[0]
                text = line
                if directive == "$dumpall":
                    # Permit only the initial Icarus parameter constant snapshot.
                    if header or timestamp is not None or parameter_dump_seen:
                        raise ValueError("VCD dump resume/filter directive forbidden")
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
                    raise ValueError("VCD dump resume/filter directive forbidden")
                if header:
                    if directive == "$scope":
                        scope.append(text.split()[2])
                    elif directive == "$upscope":
                        scope.pop()
                    elif directive == "$timescale":
                        match = re.search(r"(\d+)\s*(s|ms|us|ns|ps|fs)", text)
                        if not match:
                            raise ValueError("VCD timescale")
                        factor = {"s":10**12, "ms":10**9, "us":10**6, "ns":1000, "ps":1, "fs":0.001}
                        scale = int(match[1]) * factor[match[2]]
                        if scale < 1 or int(scale) != scale:
                            raise ValueError("VCD must have integral ps resolution")
                    elif directive == "$var":
                        tokens = text.split()
                        if tokens[1] == "parameter":
                            parameter_codes.add(tokens[3])
                        name = ".".join(scope + [tokens[4]])
                        if name in selected_names:
                            field, width, code = selected_names[name], int(tokens[2]), tokens[3]
                            wanted_width = 1 if field == "clk" else schema["widths"][field]
                            checks.need(width == wanted_width, "VCD declared public width " + field)
                            selected[field] = (code, width)
                            code_fields.setdefault(code, []).append(field)
                    elif directive == "$enddefinitions":
                        header = False
                        checks.need(set(selected) == set(fields), "complete public VCD names")
                        if scale is None:
                            raise ValueError("missing VCD timescale")
                elif directive == "$dumpvars":
                    if dumpvars or timestamp not in (None, 0):
                        raise ValueError("only initial time-zero dumpvars permitted")
                    if timestamp is None:
                        timestamp, last_stamp = 0, 0
                    dumpvars = True
                elif directive not in ("$end", "$comment"):
                    raise ValueError("unexpected VCD body directive " + directive)
                continue
            if header:
                raise ValueError("VCD values before definitions")
            if line.startswith("#"):
                stamp = int(line[1:]) * int(scale)
                if stamp < last_stamp:
                    raise ValueError("VCD reversed time")
                if timestamp is None or stamp != timestamp:
                    flush()
                    sample_before(stamp)
                    timestamp, public_changed = stamp, False
                last_stamp = stamp
                continue
            if timestamp is None:
                raise ValueError("VCD missing initial timestamp")
            if line[0] in "bB":
                bits, code = line[1:].split()
            elif line[0] in "01xXzZ":
                bits, code = line[0], line[1:]
            else:
                continue
            for field in code_fields.get(code, []):
                width = selected[field][1]
                bits_value = _extend(bits, width)
                if field == "clk":
                    checks.need(bits_value in ("0", "1"), "VCD clock cannot be X/Z")
                    if bits_value == "1" and clock_prev == "0":
                        positive += 1
                        checks.need(timestamp == first_edge_ps + (positive - 1) * period_ps,
                                    "full VCD positive-edge calendar %d" % positive)
                    if bits_value == "0" and clock_prev == "1":
                        negative += 1
                        checks.need(timestamp == first_edge_ps + period_ps // 2 + (negative - 1) * period_ps,
                                    "full VCD negative-edge calendar %d" % negative)
                    clock_prev = bits_value
                elif field in PIN_FIELDS and (values[field] != bits_value or timestamp == 0):
                    public_changed = True
                values[field] = bits_value
    flush()
    checks.need(not header, "complete VCD header")
    checks.need(positive == expected_clock_count, "full VCD positive-edge count/truncation")
    checks.need(negative in (expected_clock_count - 1, expected_clock_count),
                "full VCD negative-edge count/truncation")
    last_positive = first_edge_ps + (expected_clock_count - 1) * period_ps
    checks.need(last_stamp >= last_positive + schema["settled_ps"], "full VCD settled tail not truncated")
    checks.need(cursor == len(requests), "VCD lacks requested landmark extent")
    checks.need(not callbacks, "callback timestamp absent from full VCD")
    for index, edge in enumerate(edges):
        for side in ("pre", "post"):
            sampled = snapshots.get((index, side), {})
            for field in schema["edge"][side]:
                checks.need(edge[side].get(field, "").lower() == sampled.get(field),
                            "VCD strict-pre/settled-post literal join " + side + " " + field)
    return dict(full_positive_edges=positive, public_vcd_signals=len(selected),
                callback_records=len(pins), vcd_last_time_ps=last_stamp)


def check_native_receipt(path, manifest, paths, case, size, pins, checks, *, manifest_base=None):
    base = Path(manifest_base) if manifest_base is not None else Path(path).parent
    receipt = json.loads(Path(path).read_text())
    checks.need(receipt.get("schema") == "g201-ac-watchdog-native-assertion-receipt-v1", "native receipt schema")
    for field, wanted in dict(case=case["case_id"], branch=case["branch"], run_edges=WATCHDOG,
                              first_run_edge_id=size + 7, last_run_edge_id=size + 6 + WATCHDOG,
                              tail_edges_checked=20, callback_policy=CALLBACK_POLICY,
                              public_callback_records=len(pins)).items():
        checks.need(receipt.get(field) == wanted, "native receipt " + field)
    groups = receipt.get("assertion_groups", {})
    checks.need(set(groups) == set(ASSERTION_GROUPS), "native receipt exact assertion groups")
    for name in ASSERTION_GROUPS:
        group = groups.get(name, {})
        checks.need(group.get("evaluated_run_edges") == WATCHDOG and group.get("failures") == 0,
                    "native assertion group count/failure " + name)
    checks.need(groups.get("pending_cancel_tail", {}).get("evaluated_tail_edges") == 20,
                "native nonvacuous tail assertion count")
    source = common.bound_file(receipt.get("testbench_source"), base, checks, "native assertion source")
    if source:
        checks.need(any(item.get("role") == "testbench" and item.get("sha256") == digest(source)
                        for item in manifest.get("sources", [])), "assertion source not frozen testbench")
    raw_log = common.bound_file(receipt.get("raw_success_log"), base, checks, "native assertion raw log")
    if raw_log:
        checks.need(paths.get("native_log") is not None and digest(raw_log) == digest(paths["native_log"]),
                    "receipt raw log/native artifact binding")
        marker = "WATCHDOG_ASSERTIONS_PASS case=%s old_run_edges=2000000 failures=0" % case["case_id"]
        expected_lines = [marker]
        for name in ASSERTION_GROUPS:
            line = "WATCHDOG_ASSERTION_GROUP name=%s evaluated_run_edges=2000000 failures=0" % name
            if name == "pending_cancel_tail":
                line += " evaluated_tail_edges=20"
            expected_lines.append(line)
        actions = WATCHDOG // (size + 3)
        expected_lines.append("WATCHDOG_COUNTS case=%s requests=%d actions=%d tail_edges=20 callback_records=%d" %
                              (case["case_id"], actions + 1, actions, len(pins)))
        actual_lines = []
        with raw_log.open() as stream:
            for line in stream:
                if line.startswith(("WATCHDOG_ASSERTIONS_", "WATCHDOG_ASSERTION_GROUP ", "WATCHDOG_COUNTS ")):
                    actual_lines.append(line.rstrip("\n"))
        checks.need(sorted(actual_lines) == sorted(expected_lines),
                    "native assertion exact raw group/count/success lines")
    simulation = receipt.get("simulation_exit", {})
    checks.need(simulation.get("exit_code") == 0, "native receipt simulation exit")
    exit_log = common.bound_file(simulation.get("stdout_log"), base, checks, "simulation exit stdout")
    commands = [item for item in manifest.get("commands", []) if item.get("role") == "simulation"]
    checks.need(len(commands) == 1, "one identified simulation command")
    if exit_log and len(commands) == 1:
        checks.need(commands[0].get("exit_code") == 0 and
                    commands[0].get("stdout_log", {}).get("sha256") == digest(exit_log),
                    "simulation exit command/log SHA binding")


def check_images(paths, case, size, checks):
    image = b"\x00" * size
    checks.need(paths["image_bin"].read_bytes() == image, "manual zero NOP binary")
    checks.need(paths["image_hex"].read_text().split() == ["00"] * size, "manual zero NOP byte hex")
    checks.need(paths["image_rows"].read_text().split() == ["0" * (2 * size)], "manual NOP row hex")
    metadata = json.loads(paths["image_metadata"].read_text())
    checks.need(metadata.get("source_sha256") == digest(paths["program"]) and
                metadata.get("image_sha256") == hashlib.sha256(image).hexdigest(), "image/source metadata SHA")
    checks.need(metadata.get("row_count") == 1 and metadata.get("capacity_bytes") == case["capacity_bytes"]
                and metadata.get("image_bytes", metadata.get("size_bytes")) == size, "image metadata extent")
    rows = metadata.get("rows", [])
    checks.need(len(rows) == 1 and rows[0].get("index") == 0 and rows[0].get("byte_offset") == 0,
                "image metadata one row at byte PC0")
    if rows:
        word = rows[0].get("word") if size == 4 else int(rows[0].get("word_hex", "-1"), 16)
        checks.need(word == 0, "image metadata NOP word")


def check_attempt(manifest_path, case_path):
    checks = Checks()
    checks.need(digest(COMMON_PATH) == COMMON_SHA256, "frozen generic common helper SHA")
    for relative, wanted in VENDOR_HASHES.items():
        checks.need(digest(VENDOR / relative) == wanted, "frozen vendor file SHA " + relative)
    log_contract = BASE / "watchdog-native-log-contract.json"
    checks.need(digest(log_contract) == NATIVE_LOG_CONTRACT_SHA256, "native raw log contract SHA")
    disposition = BASE / "fetch-debug-phase-disposition.json"
    checks.need(digest(disposition) == FETCH_PHASE_DISPOSITION_SHA256, "fetch debug phase source disposition SHA")
    case, source, size = load_case(case_path, checks)
    contract = HERE / "watchdog" / "adapter-contract.json"
    checks.need(digest(contract) == CONTRACT_SHA256, "frozen watchdog adapter contract SHA")
    execution_checker, execution_tests = validate_recheck_sources(manifest_path, VALIDATION_SOURCES_PATH)
    manifest, paths, _ = common.validate_manifest(manifest_path, case_path, checks,
            checker_path=execution_checker, tests_path=execution_tests, schema_path=SCHEMA_PATH)
    frozen_hashes = {item.get("sha256") for item in manifest.get("sources", [])}
    candidates = [item for item in manifest.get("sources", []) if item.get("role") == "candidate"]
    checks.need(len(candidates) == 1 and candidates[0].get("sha256") == CANDIDATE_HASHES[case["branch"]],
                "exact residual corrected candidate SHA")
    checks.need(paths.get("profile") is not None and digest(paths["profile"]) == PROFILE_SHA256,
                "exact residual common profile SHA")
    checks.need(digest(contract) in frozen_hashes, "frozen source omits watchdog adapter contract")
    checks.need(digest(log_contract) in frozen_hashes, "frozen source omits native raw log contract")
    checks.need(digest(disposition) in frozen_hashes, "frozen source omits fetch debug phase disposition")
    required = ("program", "schema", "image_bin", "image_hex", "image_rows", "image_metadata",
                "trace", "vcd", "watchdog_assertions")
    metrics = {}
    if all(paths.get(role) for role in required):
        check_images(paths, case, size, checks)
        schema = json.loads(paths["schema"].read_text())
        with paths["trace"].open() as stream:
            records = [json.loads(line) for line in stream if line.strip()]
        edges, pins = sparse_envelope(records, schema, calendar(size), checks)
        metrics.update(check_landmarks(edges, case, size, checks))
        total = size + 6 + WATCHDOG + 20
        capture = manifest.get("capture", {})
        for field, wanted in dict(edge_count=total, paired_edge_count=len(calendar(size)),
                                  first_time_ps=25001, last_time_ps=25001 + (total - 1) * PERIOD_PS,
                                  terminal_tail_edges=4, public_callback_policy=CALLBACK_POLICY,
                                  vcd_clock_policy="full-contiguous-all-clocks-no-dump-gaps").items():
            checks.need(capture.get(field) == wanted, "sparse capture " + field)
        check_native_receipt(paths["watchdog_assertions"], manifest, paths, case, size, pins, checks,
                             manifest_base=Path(manifest_path).parent)
        metrics.update(_stream_vcd(paths["vcd"], manifest.get("vcd_signals", {}), edges, pins,
                                   schema, checks, expected_clock_count=total))
    else:
        checks.need(False, "missing watchdog evidence artifacts")
    return dict(schema="g201-ac-watchdog-independent-check-result-v1", accepted=not checks.errors,
                checks=checks.count, errors=checks.errors, metrics=metrics, case=case["case_id"],
                branch=case["branch"], scope="Independent bounded paired landmarks and full VCD clock/public join; "
                "2M every-oldRUN state assertions are native SHA-bound receipts, NOT independent full-2M state proof. "
                "Same-timestamp callback delta ordering is not inferred. SHA256 dependency validation uses exact "
                "streaming hashing without modifying frozen helper files. Checker readiness is not native acceptance.")


# Post-run checker edition: execution provenance and validation provenance stay separate.
ORIGINAL_CHECKER_SHA256 = "1147fb0893d9bba9eb733ee38dce07506550f454dfe94d6235d30a879c2c2763"
ORIGINAL_TESTS_SHA256 = "f6fdcab613668d2030044e1752999176b3b90899fbce87e13603596bc3433c58"
VALIDATION_SOURCES_PATH = None


def validate_recheck_sources(manifest_path, validation_path):
    if validation_path is None:
        raise ValueError("explicit post-run validation-source manifest required")
    validation = json.loads(Path(validation_path).read_text())
    ref = validation["producer_manifest"]
    if Path(ref["path"]).resolve() != Path(manifest_path).resolve() or digest(manifest_path) != ref["sha256"]:
        raise ValueError("retained producer manifest binding changed")
    hashes = set()
    for item in validation["validation_sources"]:
        if digest(item["path"]) != item["sha256"]:
            raise ValueError("post-run validation source changed")
        hashes.add(item["sha256"])
    for path in (Path(__file__), HERE/"test_check_watchdog.py", SCHEMA_PATH):
        if digest(path) not in hashes:
            raise ValueError("missing explicit post-run checker/test/schema binding")
    producer = json.loads(Path(manifest_path).read_text())
    def selected(wanted):
        found = [Path(item["path"]) for item in producer["sources"] if item["sha256"] == wanted]
        if len(found) != 1 or digest(found[0]) != wanted:
            raise ValueError("original execution checker/test identity missing")
        return found[0]
    return selected(ORIGINAL_CHECKER_SHA256), selected(ORIGINAL_TESTS_SHA256)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    global VALIDATION_SOURCES_PATH
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--validation-sources", required=True, type=Path)
    parser.add_argument("--case", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    VALIDATION_SOURCES_PATH = args.validation_sources
    try:
        result = check_attempt(args.manifest, args.case)
    except (ValueError, KeyError, TypeError, IndexError, OSError, StopIteration) as error:
        result = dict(accepted=False, errors=["malformed/missing evidence: " + str(error)])
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
