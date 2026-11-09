#!/usr/bin/env python3
"""Independent finite timing-controls/programmed-FAULT evidence checker.

AUTHORING only until an immutable source/case/fixture freeze and explicit root GO.
No HDL execution, assembler import, DUT-derived oracle, or instruction interpreter.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ac_common_artifact_helpers", HERE / "check_common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Checks, number, digest, expect = common.Checks, common.number, common.digest, common.expect
CASE_HASHES = {'a32-timing-controls.json': 'b63b58f100be97aa713bdfbefcd40c70941d70e60aa9dc1166a5feddbb095b4e', 'a32-programmed-fault.json': 'aaadbb0b528b914826a255092ad7165d3fd2c81e8758ead3324fd82331100e99', 'c128-timing-controls.json': '45048717a67e4ecb04ae5535555bd87604bc36e4a642b4262095ed7bf0036d82', 'c128-programmed-fault.json': '9fdb683a672634203e12207b13c5eb29ed6080c54ca572c1c910952bead5872c'}
PROGRAM_HASHES = {'a32-timing-controls.json': '3b61d3da21a6f2ca0611f93c0cdf0f3c9c4b40e74353edf433a5106488f3b5c1', 'a32-programmed-fault.json': 'b14af98b69dc400a405fecc9915247c5947a6ef6867c8c01efb02ab6e06649ee', 'c128-timing-controls.json': '9c5bcdf791d8f7e0acb337dc5d445d128c0ff3e44be2c5b3c54fcecc1eaf86e6', 'c128-programmed-fault.json': '8dcb704fdd6eca6cc028fb64be52661d8e54a93327cc3fe672278df2a7f3ad81'}


def load_authority(case_path, checks):
    path = Path(case_path)
    checks.need(path.name in CASE_HASHES and digest(path) == CASE_HASHES.get(path.name), "frozen finite case identity")
    if path.name not in CASE_HASHES:
        raise ValueError("unsupported timing/fault case")
    case = json.loads(path.read_text())
    program_path = (path.parent / case["program"]).resolve()
    checks.need(program_path.name in PROGRAM_HASHES and digest(program_path) == PROGRAM_HASHES.get(program_path.name), "frozen finite program identity")
    branch = case["branch"]
    width = 4 if branch == "A32" else 16
    words = case["manual_record_words_hex"]
    image = b"".join(int(word, 16).to_bytes(width, "little") for word in words)
    checks.need(case["manual_image_hex"] == image.hex(), "literal word/LE image agreement")
    checks.need(len(image) <= case["capacity_bytes"] and len(image) % width == 0, "finite image extent")
    return case, dict(image=image, record_bytes=width, words=words, fixture=case["fixture"], expected=case["expected"], capacity_bytes=case["capacity_bytes"])


def check_images(paths, case, manual, checks):
    image, words = manual["image"], manual["words"]
    checks.need(paths["image_bin"].read_bytes() == image, "manual binary image")
    checks.need(bytes(int(line, 16) for line in paths["image_hex"].read_text().split()) == image, "manual bytehex image")
    checks.need(paths["image_rows"].read_text().split() == words, "manual record words")
    metadata = json.loads(paths["image_metadata"].read_text())
    checks.need(metadata.get("source_sha256") == digest(paths["program"]), "image metadata source identity")
    checks.need(metadata.get("image_sha256") == hashlib.sha256(image).hexdigest(), "image metadata byte identity")
    checks.need(metadata.get("row_count") == len(words) and metadata.get("capacity_bytes") == case["capacity_bytes"], "image metadata row/capacity")
    checks.need(metadata.get("image_bytes", metadata.get("size_bytes")) == len(image), "image metadata loaded length")
    rows = metadata.get("rows", [])
    checks.need(len(rows) == len(words), "complete metadata row listing")
    source = json.loads(paths["program"].read_text())["rows"]
    for index, (word, row, definition) in enumerate(zip(words, rows, source)):
        checks.need(row.get("index") == index and row.get("byte_offset") == index * manual["record_bytes"], "native image row byte offset")
        actual = row.get("word") if case["branch"] == "A32" else int(row.get("word_hex", "-1"), 16)
        checks.need(actual == int(word, 16), "metadata manually packed word")
        if case["branch"] == "A32":
            checks.need(row.get("op") == definition["op"] and row.get("next") == definition["next"], "metadata source row identity")
        else:
            checks.need(row.get("kind") == "SCALAR" and row.get("next") == definition["next"] and row.get("alt") == definition["alt"], "metadata SCALAR header identity")


def check_loader(edges, manifest, case, manual, checks):
    fixture, image = case["fixture"], manual["image"]
    checks.need(fixture["tx_bytes"] == [], "finite timing/fault TX extent is empty")
    start = len(image) + 6
    end = start + fixture["run_edges"]
    total = end + 20
    checks.need(len(edges) == total, "complete public load/RUN/tail/drain capture")
    for edge in edges:
        index, pre, post = edge["edge_id"], edge["pre"], edge["post"]
        checks.need(edge["time_ps"] == 25001 + (index - 1) * 50000, "absolute settled clock")
        controls = dict(clear=int(index <= 2), begin_load=int(index == 3), image_we=int(4 <= index < len(image)+4), seal=int(index == len(image)+4), arm=int(index == len(image)+5), start=int(index == start), tx_we=0, stop=0, rx_re=int(end+5 <= index <= end+20))
        expect(checks, pre, controls, "fixed public fixture controls")
        if controls["image_we"]:
            address = index - 4
            expect(checks, pre, dict(image_address=address, image_data=image[address]), "public ordered image byte")
        if controls["arm"]:
            expect(checks, pre, dict(arm_tx_count=0, arm_rx_capacity=fixture["arm_rx_capacity"]), "public ARM extent")
        if controls["start"]:
            expect(checks, pre, dict(entry_row=case["entry_row"], **{field:fixture[field] for field in ("initial_value","initial_oe","drive_allow","open_drain")}), "public START config")
            expect(checks, post, dict(running=1, done=0, fault=0, reason=0, run_ticks=0, pc=case["entry_row"]*manual["record_bytes"], held_valid=0, shift=0, driven=0, shift_valid=0, nbit=0, collect=0, consumed_tx=0, rx_count=0, tx_pending=0, tx_response_valid=0, rx_pending=0, E=0, D=0, L=0, due_valid=0, limit_valid=0, loop0=0, loop1=0, flag=0, cmask=0, cvalue=0, wait_count=0, wait_seen=0), "deterministic control initialization not array reset")
        if controls["rx_re"]:
            expect(checks, pre, dict(running=0, rx_read_address=index-end-5), "fixed public offRUN drain")
            expect(checks, post, dict(rx_read_valid=0), "no unpublished RX bytes")
        if pre["clear"] == "1":
            expect(checks, post, dict(running=0, done=0, fault=0, reason=0, run_ticks=0), "synchronous clear POST status/elapsed")
        if index <= start or index > end:
            checks.need(pre["running"] == "0" or common.first_clear_unknown(edge), "no hidden RUN outside fixed window; only first clear PRE unknown allowed")
    capture = manifest.get("capture", {})
    checks.need(capture.get("edge_count") == total and capture.get("terminal_tail_edges") == 4, "manifest complete capture extent")
    checks.need(capture.get("first_time_ps") == 25001 and capture.get("last_time_ps") == 25001+(total-1)*50000, "manifest complete time extent")
    return start


def check_pins(edges, pins, case, checks):
    for edge in edges:
        for side in ("pre", "post"):
            values = edge[side]
            expect(checks, values, dict(peer_value=0, peer_oe=0), "no hidden peer stimulus")
            checks.need(values["raw"].lower() == common.resolved_bits(*(values[name] for name in ("pin_value","pin_oe","peer_value","peer_oe"))), "actual pull-up resolved wire")
        if edge["pre"]["clear"] == "0":
            checks.need(edge["post"]["observed"].lower() == edge["pre"]["raw"].lower(), "registered OLD actual raw observation")
    for pin in common.final_callbacks(pins):
        checks.need(pin["raw"].lower() == common.resolved_bits(*(pin[name] for name in ("pin_value","pin_oe","peer_value","peer_oe"))), "immediate resolved callback")


def check_landmarks(ticks, case, checks):
    expected = case["expected"]
    for landmark in expected.get("timing_landmarks", []):
        edge = ticks.get(landmark["tick"])
        checks.need(edge is not None, "missing finite timing landmark")
        if edge:
            expect(checks, edge["post"], {name:value for name,value in landmark.items() if name not in ("tick","note")}, "finite timing post-state")
    fault = expected.get("fault_landmark")
    if fault:
        edge = ticks.get(fault["tick"])
        checks.need(edge is not None, "missing programmed FAULT edge")
        if edge:
            expect(checks, edge["pre"], dict(held_valid=1, reject_now=1, reject_reason=24, fire=0, global_veto=1), "current-held programmed FAULT18 veto")


def check_actions(ticks, case, manual, checks):
    actions = case["expected"]["actions"]
    actual = [(tick,number(edge["pre"]["pc"])) for tick,edge in ticks.items() if edge["pre"]["fire"] == "1"]
    checks.need(actual == [(a["tick"],a["pc"]) for a in actions], "exact finite retirement/fire ticks and byte PCs")
    terminal = case["expected"]["terminal"]
    arrivals = list(actions)
    if terminal["fault"]:
        arrivals.append(dict(tick=terminal["tick"], row=1, pc=manual["record_bytes"]))
    fetch_manual = {**manual,"expected":{**case["expected"],"actions":arrivals}}
    common.check_fetch(ticks, fetch_manual, checks)
    for index, action in enumerate(actions):
        edge = ticks.get(action["tick"])
        if edge is None:
            checks.need(False, "missing finite accepted action")
            continue
        expect(checks, edge["pre"], dict(held_valid=1, fire=1, static_illegal=0, static_bounds=0), "OLD complete legal held action")
        if index+1 < len(arrivals):
            expect(checks, edge["post"], dict(pc=arrivals[index+1]["pc"],held_valid=0), "finite explicit successor")


def check_terminal(edges, ticks, case, checks):
    terminal = case["expected"]["terminal"]
    edge = ticks.get(terminal["tick"])
    checks.need(edge is not None, "missing terminal edge")
    if edge is None:
        return
    fields = {name:value for name,value in terminal.items() if name != "tick"}
    fields["E"] = case["expected"].get("E_terminal", terminal["tick"] if "timing-controls" in case["case_id"] else 0)
    for event in edges:
        if event["edge_id"] < edge["edge_id"]:
            continue
        expect(checks, event["post"], fields, "first-terminal elapsed/status/output/prefix hold")
        expect(checks, event["post"], dict(rx_pending=0,tx_pending=0,tx_response_valid=0,held_valid=0,fetch_busy=0,fetch_response_valid=0), "terminal invalidates pending execution and automatic effects")


def check_execution(edges, case, manual, checks):
    ticks = common.run_edges(edges, checks)
    terminal = case["expected"]["terminal"]
    checks.need(list(ticks) == list(range(1,terminal["tick"]+1)), "fixed full oldRUN decision window")
    for tick,edge in ticks.items():
        pre,post = edge["pre"],edge["post"]
        pc = number(pre["pc"])
        checks.need(pc is not None and pc%manual["record_bytes"] == 0 and 0<=pc<len(manual["image"]), "actual byte PC alignment/extent")
        if pre["held_valid"] == "1" and pc is not None and 0<=pc<len(manual["image"]):
            expect(checks,pre,dict(row=int(manual["words"][pc//manual["record_bytes"]],16),static_illegal=0,static_bounds=0),"OLD held manually packed legal row")
        expect(checks,pre,dict(stop=0,clear=0,tx_request=0,tx_pending=0,tx_response_valid=0,consumed_tx=0,rx_pending=0,rx_count=0),"no hidden host/automatic payload effect")
        expect(checks,post,dict(shift=0,driven=0,shift_valid=0,nbit=0,collect=0,consumed_tx=0,rx_count=0,tx_pending=0,tx_response_valid=0,rx_pending=0,loop0=0,loop1=0,flag=0,cmask=0,cvalue=0),"no ordinary/automatic data effect in finite timing/fault graph")
        if tick < terminal["tick"]:
            expect(checks,pre,dict(reject_now=0,global_veto=0),"no premature veto")
            expect(checks,post,dict(running=1,done=0,fault=0,reason=0),"no premature terminal")
        checks.need(number(post["run_ticks"]) == tick,"decisionNow every oldRUN edge including terminal")
    if "timing-controls" in case["case_id"]:
        g = manual["record_bytes"] + 3
        tracks = {"E": [(0,0),(g,g),(10*g,10*g),(15*g,15*g)],
                  "D": [(0,0),(2*g,6*g),(7*g,10*g)],
                  "L": [(0,0),(11*g,18*g),(12*g,20*g)],
                  "due_valid": [(0,0),(2*g,1),(6*g,0),(7*g,1),(10*g,0)],
                  "limit_valid": [(0,0),(11*g,1),(14*g,0)],
                  "pin_value": [(0,0),(10*g,1),(15*g,0)],
                  "pin_oe": [(0,1),(15*g,0)]}
        for tick,edge in ticks.items():
            for field,changes in tracks.items():
                value = next(value for when,value in reversed(changes) if when <= tick)
                expect(checks,edge["post"],{field:value},"fixed finite timing state track")
            if tick >= 6*g:
                expect(checks,edge["post"],dict(gate_wait_limit=2000 if tick>=13*g else 1000,wait_reason=0),"WCFG same reason/limit track")
    else:
        for tick,edge in ticks.items():
            expect(checks,edge["post"],dict(E=0,D=0,L=0,due_valid=0,limit_valid=0,
                   pin_value=int(tick>=manual["record_bytes"]+3 and tick<terminal["tick"]),
                   pin_oe=int(tick<terminal["tick"])),"finite GPIO/FAULT track")
    check_actions(ticks,case,manual,checks)
    check_landmarks(ticks,case,checks)
    check_terminal(edges,ticks,case,checks)
    return dict(action_ticks=[a["tick"] for a in case["expected"]["actions"]],terminal_tick=terminal["tick"])


def check_attempt(manifest_path,case_path):
    checks = Checks()
    case,manual = load_authority(case_path,checks)
    manifest,paths,_ = common.validate_manifest(manifest_path,case_path,checks,checker_path=__file__,tests_path=HERE/"test_check_timing_fault.py",schema_path=HERE/"trace-schema-common-expanded.json")
    check_images(paths,case,manual,checks)
    schema,edges,pins = common.load_evidence(paths,checks)
    check_loader(edges,manifest,case,manual,checks)
    check_pins(edges,pins,case,checks)
    metrics = check_execution(edges,case,manual,checks)
    common.check_vcd(paths["vcd"],manifest.get("vcd_signals",{}),edges,pins,schema,checks)
    return dict(schema="g201-ac-independent-expanded-check-result-v1",branch=case["branch"],case=case["case_id"],accepted=not checks.errors,checks=checks.count,errors=checks.errors,metrics=metrics,scope="finite fresh timing controls/programmed FAULT only; no physical or protocol qualification")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--case",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args = parser.parse_args()
    try:
        result = check_attempt(args.manifest,args.case)
    except (ValueError,KeyError,IndexError,TypeError,OSError) as error:
        result = dict(accepted=False,errors=["malformed/missing evidence: "+str(error)])
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
