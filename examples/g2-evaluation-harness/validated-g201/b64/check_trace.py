#!/usr/bin/env python3
"""Validate native observations, not execute hardware. CLI is the fixed B64 witness.

Only operation labels/fields from the experimental B64 encoding are extracted.
All latency, acceptance and readiness metrics come from recorded old/post values.
No scheduling, instruction execution, pin simulation or unknown-to-zero conversion.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re

WIDTHS = dict.fromkeys("running active_valid look_valid fire reject clear stop driven image_request image_response_valid tx_request tx_pending tx_response_valid rx_write wait_predicate wait_expired wait_success promote done fault".split(), 1)
WIDTHS.update(run_ticks=21, pc=5, row=64, look_pc=5, reject_reason=8,
              observed=8, shift=8, image_address=8, image_response_lane=3,
              image_response_pc=5, image_response_data=8, tx_data=8,
              rx_address=4, rx_data=8, phase_age=22, due=16, next_pc=6,
              rx_count=5, consumed_tx=5, pin_value=8, pin_oe=8,
              peer_oe=8, peer_value=8, raw=8, reason=8)
CATEGORIES = {"execution", "image", "payload", "loader_host", "pin_policy",
              "conditioning", "safety_reset", "clock_physical"}
CONTINUOUS = "running run_ticks active_valid pc look_valid look_pc image_response_valid image_response_lane image_response_pc image_response_data tx_pending tx_response_valid shift driven".split()
LABELS = {0: "ACT", 1: "DATA", 2: "WAIT", 3: "BRANCH", 4: "CONFIG", 5: "TERM"}


def value(bits):
    """Unknown observations stay unknown; callers must handle None explicitly."""
    return int(bits, 2) if isinstance(bits, str) and re.fullmatch("[01]+", bits) else None


def binary(number, width):
    return format(number, "0%db" % width)


def encoding(row):
    n = value(row)
    if n is None:
        return None, None
    return (n >> 61) & 7, (n >> 33) & 7


class Checks:
    def __init__(self):
        self.errors = []
        self.count = 0

    def require(self, condition, message):
        self.count += 1
        if not condition:
            self.errors.append(message)


def check_envelope(records, contract, checks, period=50000):
    edges, pins = [], []
    previous_time = -1
    previous_edge = None
    for index, event in enumerate(records):
        prefix = "record %d" % index
        checks.require(type(event.get("seq")) is int and event["seq"] == index,
                       prefix + ": seq must be contiguous from zero")
        stamp = event.get("time_ps")
        valid_time = type(stamp) is int and stamp >= 0
        checks.require(valid_time and stamp >= previous_time,
                       prefix + ": timestamp must be integer ps and nondecreasing")
        if valid_time:
            previous_time = stamp
        kind = event.get("kind")
        checks.require(kind in ("edge", "pin"), prefix + ": unsupported event kind")
        if kind not in ("edge", "pin"):
            continue
        for field in contract[kind]["top"]:
            checks.require(field in event, prefix + ": missing " + field)
        groups = [(event, contract["pin"]["top"])] if kind == "pin" else [
            (event.get(side, {}), contract["edge"][side]) for side in ("pre", "post")]
        for group, fields in groups:
            checks.require(isinstance(group, dict), prefix + ": snapshot must be object")
            if not isinstance(group, dict):
                continue
            for field in fields:
                if field not in WIDTHS:
                    continue
                bits = group.get(field)
                checks.require(isinstance(bits, str) and
                               re.fullmatch("[01xXzZ]{%d}" % WIDTHS[field], bits) is not None,
                               prefix + ": width/four-state violation: " + field)
        if kind == "edge":
            eid = event.get("edge_id")
            checks.require(type(eid) is int and eid == len(edges) + 1,
                           prefix + ": edge_id must be consecutive from one")
            if previous_edge is not None and valid_time:
                checks.require(stamp - previous_edge["time_ps"] == period,
                               prefix + ": clock period/edge pairing mismatch")
            previous_edge = event
            edges.append(event)
        else:
            pins.append(event)
    checks.require(bool(edges), "trace contains no paired edges")
    checks.require(bool(pins), "trace contains no event-driven pins")
    return edges, pins


def check_edges(edges, image, checks):
    operations = []
    stalls = collections.Counter()
    memory = []
    tx = []
    entries = []
    previous = None
    lane_expected = {}
    for edge in edges:
        pre, post = edge["pre"], edge["post"]
        eid = edge["edge_id"]
        where = "edge %d: " % eid
        for name in CONTINUOUS:
            if previous is not None:
                checks.require(pre[name] == previous["post"][name],
                               where + "pre/post continuity " + name)
        running = pre["running"] == "1"
        veto = any(pre[x] == "1" for x in ("clear", "stop", "reject"))
        fire = pre["fire"] == "1"
        kind, data_op = encoding(pre["row"])
        old_tick = value(pre["run_ticks"])
        tick = old_tick + 1 if running and old_tick is not None else None
        pc = value(pre["pc"])
        if pre["running"] == "0" and post["running"] == "1":
            entries.append(edge)
            checks.require(post["run_ticks"] == "0" * 21, where + "RUN entry tick must be zero")
        if pre["clear"] == "1":
            checks.require(post["run_ticks"] == "0" * 21, where + "clear tick")
        elif running:
            expected_tick = old_tick if veto else tick
            checks.require(expected_tick is not None and value(post["run_ticks"]) == expected_tick,
                           where + "RUN tick progression/exit")
        if fire:
            checks.require(running and pre["active_valid"] == "1" and not veto,
                           where + "fire must identify OLD accepted active row")
            checks.require(kind in LABELS and pc is not None, where + "unknown accepted operation")
            operations.append(dict(edge_id=eid, tick=tick, pc=pc,
                                   label=LABELS.get(kind, "unknown"), row=pre["row"]))
        if veto:
            checks.require(not fire and post["running"] == "0" and
                           post["pin_oe"] == "0" * 8 and post["pin_value"] == "0" * 8,
                           where + "safety veto/release")
            if pre["stop"] == "1" and pre["clear"] != "1":
                checks.require(post["reason"] == binary(3, 8) and post["fault"] == "0" and
                               post["done"] == "0" and post["shift"] == pre["shift"] and
                               post["driven"] == pre["driven"], where + "STOP forbidden effect/reason")
            if pre["reject"] == "1" and pre["clear"] != "1" and pre["stop"] != "1":
                checks.require(post["reason"] == pre["reject_reason"] and post["fault"] == "1",
                               where + "fault reason/priority")
        if pre["active_valid"] == "1":
            start = pc * 8 if pc is not None else -1
            expected = binary(int.from_bytes(bytes(image[start:start + 8]), "little"), 64)
            checks.require(start >= 0 and start + 8 <= len(image) and pre["row"] == expected,
                           where + "OLD pc/row does not match loaded image")
        if pre["promote"] == "1":
            checks.require(running and not veto and pre["look_valid"] == "1" and
                           post["active_valid"] == "1" and post["pc"] == pre["look_pc"],
                           where + "source handoff requires OLD lookahead validity")
        if fire and kind != 5 and pre["look_valid"] == "0":
            checks.require(post["active_valid"] == "0",
                           where + "new response cannot be same-edge old-lookahead promotion")
        if fire and kind != 5 and pre["look_valid"] == "1" and value(pre["next_pc"]) == value(pre["look_pc"]):
            checks.require(pre["promote"] == "1" and post["pc"] == pre["look_pc"],
                           where + "old-lookahead successor handoff")
        normal = running and not veto
        terminal = fire and kind == 5
        if normal:
            request = pre["image_request"] == "1"
            # A retiring nonmatching flow may cancel its byte; the fixed witness
            # has only matching linear successors. No flow is predicted here.
            request_address = value(pre["image_address"])
            cancel = terminal or (fire and request and request_address is not None and
                     value(pre["next_pc"]) != request_address // 8)
            checks.require(post["image_response_valid"] == ("1" if request and not cancel else "0"),
                           where + "registered image response missing/early")
            if request and not cancel:
                address = value(pre["image_address"])
                checks.require(address is not None and address < len(image), where + "image request bounds")
                if address is not None and address < len(image):
                    lane, request_pc = address % 8, address // 8
                    expected_lane = lane_expected.get(request_pc, 0)
                    checks.require(lane == expected_lane, where + "image request lane/order")
                    lane_expected[request_pc] = (lane + 1) % 8
                    checks.require(value(post["image_response_lane"]) == lane and
                                   value(post["image_response_pc"]) == request_pc and
                                   post["image_response_data"] == binary(image[address], 8),
                                   where + "image response lane/pc/data identity")
                    memory.append(dict(request_edge=eid, response_edge=eid, pc=request_pc, lane=lane,
                                       assembly_edge=None, request_tick=tick))
            if pre["image_response_valid"] == "1":
                prior = memory[-2] if request and not cancel and len(memory) >= 2 else (memory[-1] if memory else None)
                checks.require(prior is not None and prior["response_edge"] == eid - 1 and
                               prior["pc"] == value(pre["image_response_pc"]) and
                               prior["lane"] == value(pre["image_response_lane"]),
                               where + "OLD image response assembly order")
                if prior is not None:
                    prior["assembly_edge"] = eid
                if pre["image_response_lane"] == "111" and pre["active_valid"] == "0":
                    checks.require(post["active_valid"] == "1" and post["pc"] == pre["image_response_pc"],
                                   where + "final OLD response must assemble before active visibility")
            if pre["tx_request"] == "1":
                checks.require(post["tx_pending"] == "1" and post["tx_response_valid"] == "0",
                               where + "TX accepted request must become pending")
                tx.append(dict(request_edge=eid, request_tick=tick, response_edge=None, consume_edge=None))
            if pre["tx_pending"] == "1" and not fire:
                checks.require(post["tx_pending"] == "0" and post["tx_response_valid"] == "1",
                               where + "TX old pending must become registered valid")
                checks.require(bool(tx) and tx[-1]["request_edge"] == eid - 1,
                               where + "TX response has no old pending request")
                if tx:
                    tx[-1]["response_edge"] = eid
            if fire and kind == 1 and data_op == 1:
                checks.require(pre["tx_response_valid"] == "1" and post["shift"] == pre["tx_data"] and
                               post["tx_pending"] == "0" and post["tx_response_valid"] == "0",
                               where + "TX consume must read OLD response")
                checks.require(bool(tx) and tx[-1]["response_edge"] == eid - 1,
                               where + "TX consume request/response ordering")
                if tx:
                    tx[-1]["consume_edge"] = eid
            if not fire:
                causes = []
                if pre["active_valid"] == "0":
                    causes.append("active_record_unavailable")
                if pre["look_valid"] == "0":
                    causes.append("lookahead_unavailable")
                if pre["image_request"] == "1" or pre["image_response_valid"] == "1":
                    causes.append("image_fetch")
                if pre["active_valid"] == "1":
                    if kind in (0, 1) and value(pre["due"]) not in (None, 0) and value(pre["phase_age"]) is not None and value(pre["phase_age"]) < value(pre["due"]):
                        causes.append("scheduled_hold")
                    if kind == 2 and (pre["wait_predicate"] == "0" or pre["wait_success"] == "0"):
                        causes.append("input_wait")
                    if kind == 1 and data_op == 1 and pre["tx_response_valid"] == "0":
                        causes.append("tx_response")
                if not causes:
                    causes.append("unknown")
                stalls.update(causes)
        previous = edge
    return dict(operations=operations, stall_edge_counts=dict(stalls),
                stall_counts_overlap=True,
                stall_semantics="observed readiness/occupancy causes on nonfiring RUN edges; overlapping, not attributed lost cycles",
                memory_phase_convention="B64 fixed pipeline only: accepted byte at pre(edge N), registered response at post(edge N), old response assembly at pre(edge N+1); not a standalone g2_record_fetch latency result",
                tx_phase_convention="request at pre(edge N), pending post(N), response-valid post(N+1), consume pre(N+2)",
                memory=memory, tx=tx, entries=entries)


def check_output_callbacks(edges, pins, checks):
    """Join observed output-intent changes to timestamp-final callback snapshots.

    Same-time callbacks are retained; this does not infer delta-cycle causality.
    """
    final_pin = {pin["time_ps"]: pin for pin in pins}
    previous = None
    for edge in edges:
        post = edge["post"]
        current = (post["pin_value"], post["pin_oe"])
        if previous is not None and all(value(bits) is not None for bits in previous + current) and current != previous:
            callback = final_pin.get(edge["time_ps"] - 1)
            checks.require(callback is not None,
                           "missing event-driven output callback at edge %d" % edge["edge_id"])
            if callback is not None:
                checks.require((callback["pin_value"], callback["pin_oe"]) == current,
                               "output callback/post intent mismatch at edge %d" % edge["edge_id"])
        previous = current


def check_capture_window(edges, entries, checks):
    """The fixed native bench records all 139 edges, including terminal tail."""
    checks.require(len(edges) == 139, "fixed witness capture truncated/extended: expected 139 edges")
    checks.require(bool(edges) and edges[0]["time_ps"] == 25001,
                   "fixed witness first settled edge must be 25001ps")
    checks.require(len(entries) == 1 and entries[0]["time_ps"] == 1925001,
                   "fixed witness RUN epoch must be 1925000ps")
    checks.require(bool(edges) and edges[-1]["time_ps"] == 6925001,
                   "fixed witness must retain 100-tick post-RUN capture window")


def check_witness(edges, pins, metrics, scenario, checks, period=50000):
    checks.require(len(metrics["entries"]) == 1, "fixture requires exactly one observed RUN entry")
    if len(metrics["entries"]) != 1:
        return
    epoch = metrics["entries"][0]["time_ps"] - 1
    expected = {"happy": [(12, 0, "DATA"), (30, 1, "ACT"), (48, 2, "WAIT"), (49, 3, "TERM")],
                "timeout": [(12, 0, "DATA"), (30, 1, "ACT")],
                "stop": [(12, 0, "DATA")]}[scenario]
    actual = [(x["tick"], x["pc"], x["label"]) for x in metrics["operations"]]
    checks.require(actual == expected, "hand fixture OLD fire/tick/pc mismatch")
    by_tick = {value(e["pre"]["run_ticks"]) + 1: e for e in edges
               if e["pre"]["running"] == "1" and value(e["pre"]["run_ticks"]) is not None}
    data = by_tick.get(12)
    checks.require(data is not None and data["pre"]["tx_data"] == binary(0xA6, 8) and
                   data["post"]["shift"] == binary(0xA6, 8) and data["post"]["consumed_tx"] == binary(1, 5),
                   "hand fixture DATA tick12 must consume old A6")
    action = by_tick.get(30)
    checks.require(action is not None, "hand fixture missing tick30")
    if action:
        pre, post = action["pre"], action["post"]
        checks.require(pre["shift"] == binary(0xA6, 8) and pre["driven"] == "0", "hand ACT old state A6/0")
        if scenario == "stop":
            checks.require(pre["stop"] == "1" and pre["fire"] == "0" and post["shift"] == binary(0xA6, 8) and post["driven"] == "0", "STOP at30 must veto ACT")
        else:
            checks.require(pre["fire"] == "1" and post["shift"] == binary(0x4D, 8) and post["driven"] == "1" and post["pin_oe"] == binary(1, 8) and post["pin_value"] == binary(1, 8), "hand ACT SHIFT_ONE A6->4D and OLD endpoint1")
    final_tick = {"happy": 49, "timeout": 80, "stop": 30}[scenario]
    final = by_tick.get(final_tick)
    checks.require(final is not None, "missing hand terminal edge")
    if final:
        pre, post = final["pre"], final["post"]
        reason = {"happy": 1, "timeout": 17, "stop": 3}[scenario]
        checks.require(post["running"] == "0" and value(post["reason"]) == reason and
                       post["done"] == ("1" if scenario == "happy" else "0") and
                       post["fault"] == ("1" if scenario == "timeout" else "0") and post["pin_oe"] == "0" * 8,
                       "hand terminal reason/release")
        if scenario == "timeout":
            checks.require(pre["observed"][-3] == "1" and pre["wait_predicate"] == "1" and pre["wait_expired"] == "1" and pre["fire"] == "0" and pre["reject"] == "1", "timeout at80 must beat OLD high")
    if scenario == "happy":
        pulse = [(35 * period + 7000, "1", "0"), (35 * period + 17000, "0", "1"), (45 * period + 7000, "1", "0")]
    elif scenario == "timeout":
        pulse = [(80 * period - 1, "1", "0")]
    else:
        pulse = []
    for offset, raw_p2, peer_p2 in pulse:
        matching = [p for p in pins if p["time_ps"] == epoch + offset]
        checks.require(bool(matching), "missing required subclock/expiry pin event at %d" % offset)
        if matching:
            pin = matching[-1]
            checks.require(pin["raw"][-3] == raw_p2 and pin["peer_oe"][-3] == peer_p2 and
                           pin["raw"][0].lower() == "z" and pin["raw"][1].lower() == "x" and
                           pin["observed"] == pin["raw"], "hand pulse/raw/ownership/X/Z expectation")
    checks.require(any(p["raw"][0].lower() == "z" and p["raw"][1].lower() == "x" for p in pins), "required real X/Z observations missing/coerced")
    checks.require(all(t["response_edge"] is not None and t["consume_edge"] is not None for t in metrics["tx"]) and len(metrics["tx"]) == 1, "fixture TX lifetime incomplete")


def resolve(base, path):
    path = Path(path)
    return path if path.is_absolute() else base / path


def check_build_identity(identity_path, artifacts, base, checks):
    """Join frozen build inputs to manifest artifacts, never to mutable live files."""
    records = json.loads(identity_path.read_text())
    checks.require(isinstance(records, list) and bool(records), "build source identity must be a nonempty list")
    if not isinstance(records, list):
        return
    artifact_ids = {(resolve(base, item["path"]).resolve(), item.get("sha256"), item.get("role"))
                    for item in artifacts}
    roles = collections.Counter()
    sources, snapshots = set(), set()
    for record in records:
        checks.require(isinstance(record, dict), "build source identity record must be object")
        if not isinstance(record, dict):
            continue
        source, snapshot = record.get("source"), record.get("snapshot")
        role, digest = record.get("role"), record.get("sha256")
        valid_source = isinstance(source, str) and bool(source) and not Path(source).is_absolute() and ".." not in Path(source).parts
        valid_snapshot = isinstance(snapshot, str) and bool(snapshot) and not Path(snapshot).is_absolute() and ".." not in Path(snapshot).parts
        checks.require(valid_source, "build source must be original repository-relative path")
        checks.require(valid_snapshot, "build snapshot must be relative to source-identity parent")
        checks.require(isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest) is not None,
                       "build source SHA256 invalid")
        checks.require(isinstance(role, str), "build source role missing")
        if not valid_source or not valid_snapshot or not isinstance(role, str):
            continue
        path = (identity_path.parent / snapshot).resolve()
        checks.require(path.is_relative_to(identity_path.parent.resolve()), "build snapshot escapes build root")
        checks.require(source not in sources and path not in snapshots, "duplicate build source/snapshot")
        sources.add(source)
        snapshots.add(path)
        roles[role] += 1
        checks.require(path.is_file(), "build snapshot missing: " + str(path))
        if path.is_file():
            checks.require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
                           "build snapshot SHA256 mismatch: " + str(path))
        checks.require((path, digest, role) in artifact_ids,
                       "build source snapshot/hash/role does not match manifest artifact: " + str(path))
    checks.require(roles["model"] >= 2 and all(roles[name] >= 1 for name in
                   ("observer", "testbench", "program_source", "assembler")),
                   "build identity requires two models plus observer/testbench/program_source/assembler")


def check_manifest(manifest, base, trace_path, checks):
    checks.require(manifest.get("schema") == "g201-run-v1", "manifest schema")
    checks.require(manifest.get("trace_schema") == "g201-trace-v1", "trace schema")
    checks.require(manifest.get("time_unit") == "ps", "manifest time unit must be ps")
    checks.require(manifest.get("clock_period_ps") == 50000, "fixture clock period must be 50000ps")
    checks.require(manifest.get("scenario") in ("happy", "timeout", "stop"), "unsupported fixture scenario")
    checks.require(type(manifest.get("native_exit_code")) is int and manifest["native_exit_code"] == 0, "native execution failed or absent")
    checks.require(isinstance(manifest.get("limitations"), list) and bool(manifest["limitations"]), "explicit limitations required")
    entries = manifest.get("artifacts", [])
    checks.require(isinstance(entries, list) and bool(entries), "native artifacts required")
    required_roles = {"image", "trace", "vcd", "native_log", "commands", "model",
                      "observer", "testbench", "checker", "cost", "common_assumptions",
                      "trace_contract", "program_source", "manifest_tool", "assembler",
                      "build_source_identity"}
    checks.require(required_roles <= {item.get("role") for item in entries},
                   "required native/source artifact role missing")
    identities = set()
    for item in entries:
        path = resolve(base, item["path"])
        identities.add(path.resolve())
        checks.require(path.is_file(), "artifact missing: " + str(path))
        if path.is_file():
            checks.require(hashlib.sha256(path.read_bytes()).hexdigest() == item.get("sha256"), "artifact SHA256 mismatch: " + str(path))
    checks.require(trace_path.resolve() in identities, "trace must be a hashed native artifact")
    for field in ("image_artifact", "cost_artifact", "common_assumptions", "trace_contract", "build_source_identity"):
        checks.require(isinstance(manifest.get(field), str), "missing artifact reference: " + field)
        if isinstance(manifest.get(field), str):
            checks.require(resolve(base, manifest[field]).resolve() in identities, "unhashed reference: " + field)
    image, cost = [], {}
    if checks.errors:
        return image, cost
    identity_path = resolve(base, manifest["build_source_identity"])
    checks.require(any(resolve(base, item["path"]).resolve() == identity_path.resolve() and
                       item.get("role") == "build_source_identity" for item in entries),
                   "build source identity reference must have matching artifact role")
    check_build_identity(identity_path, entries, base, checks)
    if checks.errors:
        return image, cost
    image_text = resolve(base, manifest["image_artifact"]).read_text()
    words = image_text.split()
    checks.require(all(re.fullmatch("[0-9a-fA-F]{2}", w) for w in words), "image must contain exact hex bytes")
    if not checks.errors:
        image = [int(w, 16) for w in words]
    checks.require(type(manifest.get("expected_image_bytes")) is int and len(image) == manifest["expected_image_bytes"] == 32, "fixture encoded image byte count")
    cost = json.loads(resolve(base, manifest["cost_artifact"]).read_text())
    checks.require(cost.get("schema") == "g201-cost-v1", "cost schema")
    categories = cost.get("categories", {})
    checks.require(CATEGORIES <= categories.keys(), "lost required cost category")
    for name, item in categories.items():
        checks.require(isinstance(item.get("status"), str) and isinstance(item.get("present_items"), list) and isinstance(item.get("missing_items"), list), "cost category status/items: " + name)
        if item.get("missing_items"):
            checks.require(item.get("missing_bits", "absent") is None, "missing cost must remain unknown, not zero: " + name)
    return image, cost


def check(manifest_path, trace_path):
    checks = Checks()
    manifest_path, trace_path = Path(manifest_path), Path(trace_path)
    metrics = {}
    try:
        manifest = json.loads(manifest_path.read_text())
        image, _ = check_manifest(manifest, manifest_path.parent, trace_path, checks)
        if not checks.errors:
            contract = json.loads(resolve(manifest_path.parent, manifest["trace_contract"]).read_text())
            checks.require(contract.get("schema") == "g201-trace-v1" and contract.get("time_unit") == "ps", "trace contract schema/unit")
            records = [json.loads(line) for line in trace_path.read_text().splitlines() if line.strip()]
            edges, pins = check_envelope(records, contract, checks)
            if not checks.errors:
                metrics = check_edges(edges, image, checks)
                check_capture_window(edges, metrics["entries"], checks)
                check_output_callbacks(edges, pins, checks)
                check_witness(edges, pins, metrics, manifest["scenario"], checks)
                metrics.pop("entries")
                metrics["encoded_image_bytes"] = len(image)
                metrics["pin_events"] = len(pins)
                metrics["edge_observations"] = len(edges)
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        checks.require(False, "invalid input: %s: %s" % (type(exc).__name__, exc))
    return dict(schema="g201-check-v1", ok=not checks.errors, checks=checks.count,
                errors=checks.errors, metrics=metrics,
                scope="native trace plumbing and limited B64 composition only; not full protocol/G1/physical qualification",
                not_established=["RX write/complete-prefix lifetime", "taken branch/call/loop and cancellation paths", "arbitrary B64 programs or other candidates", "standalone record-fetch variants", "successful WAIT/expiry tie (fixture high is not stability-ready)", "full G1 protocol and safety", "asynchronous reset/isolation", "host framing", "input conditioning", "physical timing/area", "candidate-family decision"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = check(args.manifest, args.trace)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(dict(ok=result["ok"], checks=result["checks"], errors=result["errors"])))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
