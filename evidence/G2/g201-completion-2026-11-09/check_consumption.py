#!/usr/bin/env python3
"""Independent fetch-port acceptance checks over paired native observations.

No hardware execution or behavioral model. Uses the documented fetch handshake
and, for four input-prefix cases, the independently frozen action schedule.
"""
import argparse
import bisect
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vcd_artifact_reader", HERE / "checker-baseline32/check_trace.py")
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
FIELDS = ("fetch_consume", "fetch_cancel", "fetch_consume_accepted")
VCD = {field: "top.trace_" + field for field in FIELDS}


def check_edges(edges, case=None):
    errors = []
    accepted = []
    counts = dict(edges=0, veto_edges=0, resident_no_consume=0, accepted=0)
    actions = None
    if case and case.get("case_id") in {
        "a32-input-prefix-0", "a32-input-prefix-1", "c128-input-prefix-0", "c128-input-prefix-1"
    }:
        actions = {action["tick"] for action in case["expected"]["actions"][:-1]}
    for edge in edges:
        ident = edge["edge_id"]
        pre, post = edge["pre"], edge["post"]
        counts["edges"] += 1
        for side, values in (("pre", pre), ("post", post)):
            for field in FIELDS:
                value = values.get(field)
                if not isinstance(value, str) or len(value) != 1 or value.lower() not in "01xz":
                    errors.append(f"edge {ident}: missing/invalid paired {side} {field}")
        pulse = post.get("fetch_consume_accepted")
        if pre.get("clear") == "1":
            expected = "0"
        else:
            required = ("running", "held_valid", "fetch_consume", "fetch_cancel", "global_veto", "reject_now")
            unknown = [field for field in required if pre.get(field) not in ("0", "1")]
            if unknown:
                errors.append(f"edge {ident}: unknown handshake operands {unknown}")
                continue
            veto = pre["fetch_cancel"] == "1" or pre["global_veto"] == "1" or pre["reject_now"] == "1"
            expected = str(int(pre["running"] == "1" and pre["held_valid"] == "1"
                               and pre["fetch_consume"] == "1" and not veto))
            counts["veto_edges"] += int(veto)
            counts["resident_no_consume"] += int(pre["held_valid"] == "1" and expected == "0")
            if actions is not None and pre["running"] == "1":
                tick = int(pre["run_ticks"], 2) + 1
                scheduled = str(int(tick in actions))
                if expected != scheduled:
                    errors.append(f"edge {ident}: consume intent differs from independent retirement schedule tick {tick}")
        if pulse != expected:
            errors.append(f"edge {ident}: POST accepted pulse {pulse!r}, expected {expected}")
        if pulse == "1":
            counts["accepted"] += 1
            accepted.append(ident)
        if pre.get("global_veto") == "1" and pulse != "0":
            errors.append(f"edge {ident}: veto did not suppress accepted consumption")
    return dict(accepted=not errors, errors=errors, counts=counts, accepted_edge_ids=accepted)


def check_native_vcd(path, edges):
    names, histories = helper.parse_vcd(path)
    errors = []
    for field, name in VCD.items():
        if name not in names:
            errors.append("missing direct native VCD signal " + name)
            continue
        code, width = names[name]
        if width != 1:
            errors.append("native VCD width is not 1: " + name)
            continue
        history = histories[code]
        times = [time for time, _ in history]
        for edge in edges:
            for side in ("pre", "post"):
                timestamp = edge["time_ps"] if side == "post" else edge["time_ps"] - 1
                index = (bisect.bisect_right(times, timestamp) if side == "post"
                         else bisect.bisect_left(times, timestamp)) - 1
                actual = history[index][1] if index >= 0 else "x"
                if edge[side].get(field, "").lower() != actual:
                    errors.append(f"edge {edge['edge_id']}: direct VCD/{side} mismatch {field}")
    return errors


def bound(item, base):
    path = Path(item["path"])
    if not path.is_absolute():
        path = base / path
    if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError("artifact hash mismatch: " + str(path))
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--case", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    trace = bound(manifest["artifacts"]["trace"], args.manifest.parent)
    vcd = bound(manifest["artifacts"]["vcd"], args.manifest.parent)
    edges = [record for line in trace.read_text().splitlines()
             if (record := json.loads(line)).get("kind") == "edge"]
    if not edges:
        raise ValueError("no paired native edge records")
    schema = json.loads((HERE / "trace-schema-consumption.json").read_text())
    for edge in edges:
        for side in ("pre", "post"):
            for field, width in schema["widths"].items():
                value = edge[side].get(field)
                if (not isinstance(value, str) or len(value) != width
                        or any(bit not in "01xz" for bit in value.lower())):
                    raise ValueError(f"edge {edge['edge_id']}: schema {side}/{field} missing or wrong width")
    case = json.loads(args.case.read_text()) if args.case else None
    result = check_edges(edges, case)
    result["errors"].extend(check_native_vcd(vcd, edges))
    result["accepted"] = not result["errors"]
    result["scope"] = "Direct paired consumption handshake and internal VCD joins; finite captured edges only"
    with args.output.open("x") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(json.dumps(result))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
