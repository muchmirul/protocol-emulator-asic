#!/usr/bin/env python3
"""Preregistered fixed-edge C128 resident ledger checker, not a simulator."""
import argparse
import bisect
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "ac-execution-independent/check_trace.py"
OLD_SHA = "590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shared = load_module("resident_shared_envelope", OLD)
number = shared.number


def compare(values, wanted, checks, label):
    for field, expected in wanted.items():
        actual = values.get(field)
        equal = actual.lower() == expected.lower() if isinstance(expected, str) and isinstance(actual, str) else number(actual) == expected
        checks.need(equal, label + " " + field + ": expected " + str(expected) + ", got " + str(actual))


def resolved(values):
    result = []
    for own, own_oe, peer, peer_oe in zip(values["pin_value"].lower(), values["pin_oe"].lower(), values["peer_value"].lower(), values["peer_oe"].lower()):
        drivers = []
        for value, oe in ((own, own_oe), (peer, peer_oe)):
            drive = "z" if oe == "0" else value if oe == "1" else "z" if value == "z" else "x"
            if drive != "z":
                drivers.append(drive)
        result.append("1" if not drivers else drivers[0] if all(x == drivers[0] for x in drivers) else "x")
    return "".join(result)


def fixed_value(track, tick):
    changes = track["changes"]
    index = bisect.bisect_right([item[0] for item in changes], tick) - 1
    if index < 0:
        raise ValueError("track has no initial fixed value")
    return changes[index][1]


def timeline(edges, case, checks):
    starts = [edge for edge in edges if edge["pre"]["start"] == "1"]
    checks.need(len(starts) == 1, "unique public START")
    if len(starts) != 1:
        return {}, None
    start = starts[0]
    by_tick = {edge["edge_id"] - start["edge_id"]:edge for edge in edges if edge["edge_id"] >= start["edge_id"]}
    fixture = case["fixture"]
    wanted_start = len(bytes.fromhex(case["manual_image_hex"])) + len(fixture["tx_bytes"]) + 6
    checks.need(start["edge_id"] == wanted_start, "fixed loader/START global edge")
    expected_count = wanted_start + fixture["run_edges"] + fixture["terminal_tail_edges"] + len(fixture["rx_drain_addresses"])
    checks.need(len(edges) == expected_count, "whole capture edge count")
    checks.need(edges[0]["time_ps"] == 25001 and edges[-1]["time_ps"] == 25001 + (expected_count - 1) * fixture["period_ps"], "fixed whole capture timestamps")
    compare(start["post"], {"running":1,"run_ticks":0,"done":0,"fault":0,"reason":0,"shift_valid":0,"nbit":0,"collect":0,"driven":0,"consumed_tx":0,"rx_count":0,"rx_pending":0,"tx_pending":0,"tx_response_valid":0,"E":0,"D":0,"L":0,"due_valid":0,"limit_valid":0,"loop0":0,"loop1":0,"flag":0,"cmask":0,"cvalue":0}, checks, "START post")
    return by_tick, start


def check_fixture(edges, by_tick, start, case, checks):
    fixture = case["fixture"]
    image = bytes.fromhex(case["manual_image_hex"])
    writes = [(number(e["pre"]["image_address"]),number(e["pre"]["image_data"]),e["edge_id"]) for e in edges if e["pre"]["image_we"] == "1"]
    tx = [(number(e["pre"]["tx_address"]),number(e["pre"]["tx_input"]),e["edge_id"]) for e in edges if e["pre"]["tx_we"] == "1"]
    checks.need(writes == [(i,b,i+4) for i,b in enumerate(image)], "fixed public image preload bytes/order/edge")
    checks.need(tx == [(i,b,len(image)+i+4) for i,b in enumerate(fixture["tx_bytes"])], "fixed public TX preload bytes/order/edge")
    for field, ids in (("clear",[1,2]),("begin_load",[3]),("seal",[len(image)+len(tx)+4]),("arm",[len(image)+len(tx)+5]),("start",[len(image)+len(tx)+6])):
        checks.need([e["edge_id"] for e in edges if e["pre"][field] == "1"] == ids, "public loader " + field)
    for edge in edges:
        pre, post = edge["pre"], edge["post"]
        if pre["clear"] == "1":
            compare(post,{"running":0,"done":0,"fault":0,"run_ticks":0},checks,"public synchronous fixture clear")
        if pre["running"] == "1":
            for field in ("begin_load","image_we","seal","tx_we","arm","start"):
                checks.need(pre[field] == "0", "no onRUN host controls " + field)
        if pre["arm"] == "1":
            compare(pre,{"arm_tx_count":len(fixture["tx_bytes"]),"arm_rx_capacity":fixture["arm_rx_capacity"]},checks,"ARM")
        if pre["start"] == "1":
            compare(pre,{"entry_row":case["entry_row"], **{key:fixture[key] for key in ("initial_value","initial_oe","drive_allow","open_drain")}},checks,"START controls")
        for side in ("pre","post"):
            values=edge[side]
            checks.need(values["raw"].lower() == resolved(values), "resolved real drivers " + side + " edge " + str(edge["edge_id"]))
        if pre["clear"] == "0":
            checks.need(post["observed"].lower() == pre["raw"].lower(), "one real front-end register edge " + str(edge["edge_id"]))
        if pre["running"] == "0":
            compare(pre,{"pin_value":0,"pin_oe":0},checks,"offRUN requested outputs")
        if post["running"] == "0":
            compare(post,{"pin_value":0,"pin_oe":0},checks,"offRUN settled outputs")
    for previous,current in zip(edges,edges[1:]):
        checks.need(current["pre"]["observed"].lower() == previous["post"]["observed"].lower(),"Observed changes only on actual front-end clock")
    peer_changes = [(0,{"peer_value":fixture.get("initial_peer_value",0),"peer_oe":fixture.get("initial_peer_oe",0)})]
    for event in fixture.get("peer_events",[]):
        tick = event["before_tick"] if "before_tick" in event else event["after_run_tick"] + 1
        peer_changes.append((tick,{"peer_value":event.get("peer_value",event.get("value")),"peer_oe":event.get("peer_oe",event.get("oe"))}))
    peer_changes.sort()
    commands = {"stop":[[0,0]],"rx_re":[[0,0]]}
    for event in fixture.get("public_command_events",[]):
        for field,value in event.items():
            if field != "before_tick":
                commands.setdefault(field,[[0,0]]).append([event["before_tick"],value])
    drain_start = fixture["run_edges"] + fixture["terminal_tail_edges"] + 1
    for tick,edge in by_tick.items():
        compare(edge["pre"],peer_changes[bisect.bisect_right([x[0] for x in peer_changes],tick)-1][1],checks,"fixed peer tick " + str(tick))
        for field,changes in commands.items():
            if field != "rx_re" or tick < drain_start:
                compare(edge["pre"],{field:fixed_value({"changes":changes},tick)},checks,"fixed command tick " + str(tick))
    expected_drains = [(start["edge_id"]+drain_start+i, addr) for i,addr in enumerate(fixture["rx_drain_addresses"])]
    actual_drains = [(e["edge_id"],number(e["pre"]["rx_read_address"])) for e in edges if e["pre"]["rx_re"] == "1" and e["pre"]["running"] == "0"]
    checks.need(actual_drains == expected_drains,"complete fixed offRUN RX drain schedule")
    prefix = case["expected"]["rx_prefix"]
    for i,addr in enumerate(fixture["rx_drain_addresses"]):
        edge = by_tick.get(drain_start+i)
        if edge is None:
            checks.need(False,"missing RX drain edge")
            continue
        compare(edge["pre"],{"running":0},checks,"RX drain offRUN")
        compare(edge["post"],{"rx_read_valid":int(addr < len(prefix))},checks,"RX committed prefix validity")
        if addr < len(prefix):
            compare(edge["post"],{"rx_read_data":prefix[addr]},checks,"RX committed prefix byte")
        else:
            compare(edge["post"],{"rx_read_data":"xxxxxxxx"},checks,"RX invalid address preserves specified unknown data")


def check_fetch(by_tick, case, checks):
    expected = case["expected"]
    actual = [(tick,number(edge["pre"]["fetch_address"])) for tick,edge in by_tick.items() if edge["pre"]["fetch_request"] == "1"]
    wanted = [(item["tick"],item["row"]*16) for item in expected["fetch_requests"]]
    checks.need(actual == wanted,"exact cold/successor fetch requests")
    image = bytes.fromhex(case["manual_image_hex"])
    for item in expected["fetch_requests"]:
        q, row = item["tick"], item["row"]
        for lane in range(16):
            read, assembly = by_tick.get(q+lane+1), by_tick.get(q+lane+2)
            if read is None or assembly is None:
                checks.need(False,"missing fixed fetch edge")
                continue
            compare(read["post"],{"fetch_read":1,"fetch_response_valid":1,"fetch_read_address":row*16+lane,"fetch_response_lane":lane,"fetch_response_data":image[row*16+lane]},checks,"fixed registered image read")
            compare(assembly["pre"],{"fetch_response_valid":1,"fetch_response_lane":lane},checks,"OLD byte response assembly")
            compare(assembly["post"],{"fetch_assembled":lane+1},checks,"assembly once per OLD response")
        final = by_tick.get(q+17)
        if final:
            compare(final["pre"],{"held_valid":0,"fire":0},checks,"no final-fill consume")
            compare(final["post"],{"held_valid":1},checks,"complete held after final assembly")
    read_ticks={item["tick"]+lane+1 for item in expected["fetch_requests"] for lane in range(16)}
    for tick,edge in by_tick.items():
        if tick not in read_ticks:
            compare(edge["post"],{"fetch_read":0,"fetch_response_valid":0},checks,"no unsolicited image response")
    pre_held={t for item in expected["resident_intervals"] for t in range(item["first"],item["last"]+1)}
    post_held={t for item in expected["resident_intervals"] for t in range(item["first"]-1,item["last"])}
    for tick,edge in by_tick.items():
        compare(edge["pre"],{"held_valid":int(tick in pre_held)},checks,"exact OLD held occupancy")
        compare(edge["post"],{"held_valid":int(tick in post_held)},checks,"exact settled held occupancy")
        if tick in pre_held:
            compare(edge["pre"],{"static_illegal":0,"static_bounds":0},checks,"preregistered legal resident encoding/bounds")
    words=case["manual_record_words_hex"]
    for interval in expected["resident_intervals"]:
        for tick in range(interval["first"],interval["last"]+1):
            edge=by_tick.get(tick)
            checks.need(edge is not None,"missing resident paired edge")
            if edge:
                compare(edge["pre"],{"pc":interval["row"]*16,"held_valid":1,"row":int(words[interval["row"]],16)},checks,"immutable OLD resident descriptor tick " + str(tick))


def check_semantics(edges, case, checks):
    by_tick,start=timeline(edges,case,checks)
    if start is None:
        return {}
    expected=case["expected"]
    terminal=expected["terminal"]
    for tick,edge in by_tick.items():
        if 1 <= tick <= terminal["tick"]:
            compare(edge["pre"],{"running":1,"run_ticks":tick-1,"now22":tick},checks,"RUN epoch tick " + str(tick))
            compare(edge["post"],{"run_ticks":tick},checks,"elapsed commits even terminal tick")
        if tick < terminal["tick"]:
            compare(edge["post"],{"running":1,"done":0,"fault":0,"reason":0},checks,"nonterminal status tick " + str(tick))
            compare(edge["pre"],{"global_veto":0,"reject_now":0},checks,"nonterminal no veto")
        if tick >= terminal["tick"]:
            compare(edge["post"],{k:v for k,v in terminal.items() if k != "tick"},checks,"terminal/tail latch tick " + str(tick))
            compare(edge["post"],{"held_valid":0,"fetch_busy":0,"fetch_response_valid":0,"rx_pending":0,"tx_pending":0,"tx_response_valid":0},checks,"terminal cancels all pending")
            if tick > terminal["tick"]:
                terminal_edge=by_tick.get(terminal["tick"])
                if terminal_edge:
                    for field in ("shift","shift_valid","nbit","collect","driven","rx_snapshot","consumed_tx","rx_count","E","D","L","due_valid","limit_valid","loop0","loop1","flag","cmask","cvalue"):
                        checks.need(edge["post"][field] == terminal_edge["post"][field],"offRUN ordinary state frozen " + field)
        if 1 <= tick <= terminal["tick"]:
            compare(edge["post"],{"D":0,"L":0,"due_valid":0,"limit_valid":0,"loop0":0,"loop1":0,"cmask":0,"cvalue":0},checks,"unused timers/loops/mask")
            compare(edge["pre"],{"rx_read_valid":0},checks,"PRE RUN publication disabled")
            if edge["post"]["running"] == "1":
                compare(edge["post"],{"rx_read_valid":0},checks,"POST RUN publication disabled")
    for name,event in expected["events"].items():
        ticks=[tick for tick,edge in by_tick.items() if all(number(edge["pre"].get(field)) == 1 for field in event["fields"])]
        checks.need(ticks == event["ticks"],"exact accepted event " + name + ": expected " + str(event["ticks"]) + ", got " + str(ticks))
    for field,track in expected.get("tracks",{}).items():
        for tick in range(track["first"],track["last"]+1):
            edge=by_tick.get(tick)
            checks.need(edge is not None,"missing track tick " + str(tick))
            if edge:
                compare(edge["post"],{field:fixed_value(track,tick)},checks,"fixed posttrack tick " + str(tick))
                if tick > track["first"]:
                    compare(edge["pre"],{field:fixed_value(track,tick-1)},checks,"fixed OLD track tick " + str(tick))
    for assertion in expected.get("assertions",[]):
        edge=by_tick.get(assertion["tick"])
        checks.need(edge is not None,"missing explicit assertion tick")
        if edge:
            for side in ("pre","post"):
                compare(edge[side],assertion.get(side,{}),checks,"ledger " + side + " tick " + str(assertion["tick"]))
                for field,(mask,wanted) in assertion.get("masked_"+side,{}).items():
                    value=number(edge[side].get(field))
                    checks.need(value is not None and value & mask == wanted,"masked OLD observation " + str(assertion["tick"]))
    check_fetch(by_tick,case,checks)
    check_fixture(edges,by_tick,start,case,checks)
    return {"terminal_tick":terminal["tick"],"rx_prefix":expected["rx_prefix"],"scope":"fixed prerecorded resident case; no protocol/physical acceptance"}


def check_attempt(manifest_path, case_path):
    checks=shared.Checks()
    common_path=ROOT.parent / "ac-execution-independent/broad/check_common.py"
    common=load_module("resident_common_provenance",common_path)
    manifest,paths,case=common.validate_manifest(Path(manifest_path),Path(case_path),checks,checker_path=__file__,tests_path=ROOT/"test_check_resident.py",schema_path=ROOT/"trace-schema.json")
    checks.need(manifest.get("branch") == "C128","C128 resident branch")
    checks.need(shared.digest(OLD) == OLD_SHA,"frozen shared helper identity")
    sources=manifest.get("sources",[])
    for path,label in ((Path(__file__),"resident checker"),(OLD,"shared helper"),(common_path,"common provenance"),(ROOT/"fields.py","resident field encoder")):
        checks.need(any(item.get("sha256") == shared.digest(path) for item in sources),"manifest lacks frozen " + label)
    if "independent_ledger_binding" in case:
        checks.need(any(item.get("sha256") == case["independent_ledger_binding"]["sha256"] for item in sources),"manifest lacks adopted independent child ledger")
    checks.need(shared.digest(case_path) == shared.digest(ROOT/"cases"/(case["case_id"]+".json")),"independent resident case authority changed")
    schema=json.loads(paths["schema"].read_text())
    checks.need(shared.digest(paths["schema"]) == shared.digest(ROOT/"trace-schema.json"),"resident schema authority changed")
    field_encoder=load_module("resident_independent_fields",ROOT/"fields.py")
    program=json.loads(paths["program"].read_text())
    packed=[field_encoder.record(row) for row in program["rows"]]
    checks.need(packed == [int(word,16) for word in case["manual_record_words_hex"]],"independent manual field packing")
    wanted=bytes.fromhex(case["manual_image_hex"])
    checks.need(b"".join(word.to_bytes(16,"little") for word in packed) == wanted,"independent little-endian manual image")
    checks.need(paths["image_bin"].read_bytes() == wanted,"manual independent field bytes")
    checks.need(bytes(int(line.strip(),16) for line in paths["image_hex"].read_text().splitlines() if line.strip()) == wanted,"native byte hex independent words")
    checks.need([x.lower() for x in paths["image_rows"].read_text().split()] == case["manual_record_words_hex"],"native row words independent fields")
    checks.need(shared.digest(paths["program"]) == shared.digest(Path(case_path).parent/case["program"]),"frozen resident program source")
    records=[json.loads(line) for line in paths["trace"].read_text().splitlines() if line.strip()]
    edges,pins=shared.envelope(records,schema,checks)
    for previous,current in zip(edges,edges[1:]):
        for field in schema["resident_continuity"]:
            checks.need(previous["post"][field] == current["pre"][field],"C storedstate continuity " + field)
    metrics=check_semantics(edges,case,checks)
    capture=manifest.get("capture",{})
    checks.need(capture.get("edge_count") == len(edges) and capture.get("terminal_tail_edges") == case["fixture"]["terminal_tail_edges"],"manifest capture count/tail")
    checks.need(bool(edges) and capture.get("first_time_ps") == edges[0]["time_ps"] and capture.get("last_time_ps") == edges[-1]["time_ps"],"manifest timestamp extent")
    metadata=json.loads(paths["image_metadata"].read_text())
    checks.need(metadata.get("source_sha256") == shared.digest(paths["program"]) and metadata.get("image_sha256") == hashlib.sha256(wanted).hexdigest(),"image metadata producer joins")
    checks.need(metadata.get("capacity_bytes") == case["capacity_bytes"] and metadata.get("image_bytes",metadata.get("size_bytes")) == len(wanted),"image metadata committed extent")
    start_edges=[edge for edge in edges if edge["pre"]["start"] == "1"]
    start_time=start_edges[0]["time_ps"]-schema["settled_ps"] if len(start_edges)==1 else None
    peer_timed=[]
    if start_time is not None:
        peer_timed=[(start_time,{"peer_value":case["fixture"].get("initial_peer_value",0),"peer_oe":case["fixture"].get("initial_peer_oe",0)})]
        for event in case["fixture"].get("peer_events",[]):
            tick=event["before_tick"] if "before_tick" in event else event["after_run_tick"]+1
            peer_timed.append((start_time+tick*schema["period_ps"]-schema["period_ps"]//2,{"peer_value":event.get("peer_value",event.get("value")),"peer_oe":event.get("peer_oe",event.get("oe"))}))
        peer_timed.sort()
    clock_times={edge["time_ps"]-schema["settled_ps"] for edge in edges}
    previous_observed=None
    final_pins={pin["time_ps"]:pin for pin in pins}
    for pin in pins:
        if pin is final_pins[pin["time_ps"]]:
            checks.need(pin["raw"].lower() == resolved(pin),"final same-time callback actual resolved drivers")
        if peer_timed and pin["time_ps"] >= start_time:
            index=bisect.bisect_right([item[0] for item in peer_timed],pin["time_ps"])-1
            if not any(pin["time_ps"] == stamp for stamp,_ in peer_timed):
                compare(pin,peer_timed[index][1],checks,"callback exact fixed peer state")
        if previous_observed is not None and pin["observed"].lower() != previous_observed:
            checks.need(pin["time_ps"] in clock_times,"Observed callback changes off front-end clock")
        previous_observed=pin["observed"].lower()
        if pin is final_pins[pin["time_ps"]] and pin["running"] == "0":
            compare(pin,{"pin_value":0,"pin_oe":0},checks,"final same-time offRUN output mask")
    shared.check_vcd(paths["vcd"],manifest.get("vcd_signals",{}),edges,pins,schema,checks)
    return {"schema":"g201-c128-resident-check-result-v1","case":case["case_id"],"accepted":not checks.errors,"checks":checks.count,"errors":checks.errors,"metrics":metrics,"constants_changed":[]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--case",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        result=check_attempt(args.manifest,args.case)
    except (ValueError,KeyError,IndexError,TypeError,OSError,AttributeError) as error:
        result={"accepted":False,"errors":["malformed/missing evidence: " + str(error)]}
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
