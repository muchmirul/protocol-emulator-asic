#!/usr/bin/env python3
"""Finite residual static/bounds/cold checker; not a DUT model or native permission."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor/ac-common"
_spec = importlib.util.spec_from_file_location("residual_common_helpers", VENDOR / "broad/check_common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Checks, number, digest, expect = common.Checks, common.number, common.digest, common.expect
SCHEMA = VENDOR / "broad/trace-schema-common-expanded.json"
VENDOR_HASHES = {'broad/check_common.py': '1bf790d17041fd88e56fe32b73e42920e3de62adc9152b235aca18f1f930982d', 'broad/test_check_common.py': '3383540a1dd1f64dd71a662030c1b88974a9a3eb3d552cd38c5d2582c84136c6', 'broad/trace-schema-common-expanded.json': '74c60261550a391b9d5ca6835ab9660da2fc3b2b9955105f22fc9a84f907d607', 'check_trace.py': '590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83', 'trace-schema.json': 'b4aba16dfc1dad9d8bbca7b49c2faccf56c5c14b8cdfeac5cb0f343f4be4930f'}
CASE_HASHES = {'a32-bounds14-next-outside-image.json': '51c5fddf295133eee8c7a79a484329219d0eece77758c8482cc4647aca2b4010', 'a32-cold-capacity-128-last-entry.json': '66e5d8a6f6512a64219d1547e6218b247b662905317610cfb163daa990270e8e', 'a32-cold-capacity-256-last-entry.json': '24916f9f10ee867f06ce55565589e518496680bdc975c2cb273e902ff3caaf4a', 'a32-static13-before-due.json': '95828b283dd9c95ca037df63dd0d45440c53eed2bc643dd520c0735a529da765', 'c128-bounds14-untaken-alt.json': 'ffedb30df36ca6a7b52834503231b2ed1c92438233bc04453c4743acaad04a9a', 'c128-cold-capacity-128-last-entry.json': '29b71b4a2bc82ba34e915251966210bdead751197c2535b6ae5c6f6391d30fd7', 'c128-cold-capacity-256-last-entry.json': '8ca5f3262703a64a5cecece99b9b2a251317d2b7933e86f51acfb1acd73e8aa4', 'c128-static13-before-due.json': 'be989fb3e1c754faba85d46ef7a68bd4125eff36b36782fa5cdfe8769a840898'}
PROGRAM_HASHES = {'a32-bounds14-next-outside-image-producer.json': '4ac3bc4e88c13b8ff5e4a0918106050acd4b559940402c4cedcc69328a4e414b', 'a32-cold-capacity-128-last-entry.json': '57a54ba5b1e0298501ffb8eb36ccc96d6f4f826b7df8b4cad7baeacb2754749c', 'a32-cold-capacity-256-last-entry.json': 'd49402f3ce619f8a6fab73567e1fe43b5622173ce0fa25d902ad0b64e5825822', 'a32-static13-before-due-producer.json': 'e8a1a0d27472e66ed275e714165a43753dde7c395012cb0b8a1194488079f0a2', 'c128-bounds14-untaken-alt-producer.json': 'c8618b226f044985b2da21caa411f959121057110c7aab928a270d957a20729e', 'c128-cold-capacity-128-last-entry.json': 'ab7ca48ca509fe0f5d655d298b52173164328e15917fd6d54c1abee4f9015d3e', 'c128-cold-capacity-256-last-entry.json': 'cbe716a67a82ca8fbe19195ce7254859a908484ac5db1050e2625f35f218c63c', 'c128-static13-before-due-producer.json': '54a1ccd1fc4101262a0d9354526fd072ac5e30f30b0383070abc81cda52d6a5f'}


def authority(case_path, checks):
    path = Path(case_path)
    checks.need(path.name in CASE_HASHES and digest(path) == CASE_HASHES.get(path.name), "frozen residual short case identity")
    if path.name not in CASE_HASHES:
        raise ValueError("unsupported residual short case")
    case = json.loads(path.read_text())
    program = (path.parent / case["program"]).resolve()
    checks.need(program.name in PROGRAM_HASHES and digest(program) == PROGRAM_HASHES.get(program.name), "frozen residual public program")
    width = 4 if case["branch"] == "A32" else 16
    words = case["manual_record_words_hex"]
    image = b"".join(int(word, 16).to_bytes(width, "little") for word in words)
    checks.need(image.hex() == case["manual_image_hex"] and len(image) <= case["capacity_bytes"], "manual word/LE image and extent")
    checks.need(0 <= case["entry_row"] < len(words), "entry inside loaded image")
    return case, dict(words=words, image=image, record_bytes=width, fixture=case["fixture"], expected=case["expected"])


def image_artifacts(paths, prefix, image, words, branch, width, checks):
    checks.need(paths[prefix+"image_bin"].read_bytes() == image, prefix+"manual image bytes")
    checks.need(bytes(int(line, 16) for line in paths[prefix+"image_hex"].read_text().split()) == image, prefix+"manual byte hex")
    checks.need(paths[prefix+"image_rows"].read_text().split() == words, prefix+"manual record words")
    metadata = json.loads(paths[prefix+"image_metadata"].read_text())
    checks.need(metadata.get("source_sha256") == digest(paths["program"]), prefix+"metadata public source SHA")
    checks.need(metadata.get("image_sha256") == hashlib.sha256(image).hexdigest(), prefix+"metadata image SHA")
    rows = metadata.get("rows", [])
    checks.need(metadata.get("row_count") == len(words) and len(rows) == len(words), prefix+"complete metadata rows")
    checks.need(metadata.get("image_bytes", metadata.get("size_bytes")) == len(image), prefix+"metadata image length")
    for index, (word, row) in enumerate(zip(words, rows)):
        checks.need(row.get("index") == index and row.get("byte_offset") == index*width, prefix+"row address identity")
        value = row.get("word") if branch == "A32" else int(row.get("word_hex", "-1"), 16)
        checks.need(value == int(word,16), prefix+"metadata manual word")
    return metadata


def check_images(paths, case, manual, checks):
    width = manual["record_bytes"]
    metadata = image_artifacts(paths, "", manual["image"], manual["words"], case["branch"], width, checks)
    checks.need(metadata.get("capacity_bytes") == case["capacity_bytes"], "metadata capacity")
    patches = case.get("producer_patches", [])
    if not patches:
        checks.need("raw_record_words_hex" not in json.loads(paths["program"].read_text()), "cold source is an ordinary official assembler program")
        return
    needed = ("assembled_image_bin", "assembled_image_hex", "assembled_image_rows", "assembled_image_metadata", "public_image_patch")
    checks.need(all(role in paths for role in needed), "negative source requires complete preserved original assembly plus public patch receipt")
    if not all(role in paths for role in needed):
        return
    producer_words = case["producer_manual_record_words_hex"]
    producer_image = b"".join(int(word,16).to_bytes(width,"little") for word in producer_words)
    before = image_artifacts(paths, "assembled_", producer_image, producer_words, case["branch"], width, checks)
    result = bytearray(producer_image)
    seen, applied = set(), []
    for patch in patches:
        checks.need(set(patch) == {"byte_offset", "value"}, "exact public byte-patch interface")
        offset, value = patch["byte_offset"], patch["value"]
        valid = type(offset) is int and type(value) is int and 0 <= offset < len(result) and 0 <= value <= 255 and offset not in seen
        checks.need(valid, "unique in-extent byte patch")
        if valid:
            seen.add(offset)
            applied.append(dict(byte_offset=offset,before=result[offset],after=value))
            result[offset] = value
    checks.need(bytes(result) == manual["image"], "legal manually packed producer plus declared patches equals exact negative image")
    receipt = json.loads(paths["public_image_patch"].read_text())
    checks.need(receipt.get("declared_patches") == patches and receipt.get("applied_bytes") == applied, "patch receipt exact declared and actual byte changes")
    checks.need(receipt.get("source_sha256_unchanged") == digest(paths["program"]), "patch preserves legal source identity")
    checks.need(receipt.get("case", {}).get("sha256") == CASE_HASHES[Path(case["_case_path"]).name], "patch receipt selected case SHA")
    for key, role in (("bin","image_bin"),("hex","image_hex"),("rows","image_rows"),("metadata","image_metadata")):
        checks.need(receipt.get("assembler_outputs_preserved",{}).get(key,{}).get("sha256") == digest(paths["assembled_"+role]), "patch receipt original artifact join "+key)
        checks.need(receipt.get("postpatch_outputs",{}).get(key,{}).get("sha256") == digest(paths[role]), "patch receipt final artifact join "+key)
    disclosure = metadata.get("producer_patch", {})
    checks.need(disclosure.get("patches") == patches and disclosure.get("applied_bytes") == applied, "negative image explicitly disclosed, not assembler-accepted raw encoding")
    checks.need(disclosure.get("source_sha256_unchanged") == before.get("source_sha256"), "negative metadata source unchanged")
    checks.need(disclosure.get("case",{}).get("sha256") == receipt.get("case",{}).get("sha256"), "negative metadata selected case join")
    changed = [dict(row=i,before_word_hex=old,after_word_hex=new) for i,(old,new) in enumerate(zip(producer_words,manual["words"])) if old != new]
    checks.need(receipt.get("changed_rows") == changed and disclosure.get("changed_rows") == changed, "patch changed-row manual word join")
    for entry in changed:
        index = entry["row"]
        row = metadata["rows"][index]
        word = int(entry["after_word_hex"],16)
        checks.need(row.get("op") == "RAW_PATCHED" and row.get("original_assembled_fields") == before["rows"][index], "changed negative metadata preserves actual assembled row and explicit RAW_PATCHED tag")
        if case["branch"] == "A32":
            checks.need(row.get("raw_opcode") == word >> 27 and row.get("arg") == word & 0xfffff and row.get("next") == (word >> 21) & 63 and row.get("stamp") == bool((word >> 20) & 1), "A32 patched metadata exact independent packed fields")
    for key, role in (("bin","image_bin"),("hex","image_hex"),("rows","image_rows"),("metadata","image_metadata")):
        checks.need(disclosure.get("assembled_inputs",{}).get(key,{}).get("sha256") == digest(paths["assembled_"+role]), "negative metadata actual original artifact join "+key)


def check_loader(edges, manifest, case, manual, checks):
    fixture, image = case["fixture"], manual["image"]
    checks.need(fixture["tx_bytes"] == [] and fixture["arm_rx_capacity"] == 0, "no residual short payload inputs")
    start = 6+len(image)
    end = start+fixture["run_edges"]
    checks.need(len(edges) == end+20, "complete preload/RUN/fourtail/sixteen-drain trace")
    for edge in edges:
        index, pre, post = edge["edge_id"],edge["pre"],edge["post"]
        checks.need(edge["time_ps"] == 25001+(index-1)*50000, "actual settled clock timestamp")
        controls = dict(clear=int(index<=2), begin_load=int(index==3), image_we=int(4<=index<len(image)+4), seal=int(index==len(image)+4),arm=int(index==len(image)+5),start=int(index==start),tx_we=0,stop=0,rx_re=int(end+5<=index<=end+20))
        expect(checks,pre,controls,"fixed public residual controls")
        if controls["image_we"]:
            address=index-4
            expect(checks,pre,dict(image_address=address,image_data=image[address]),"complete public ordered preload")
        if controls["arm"]:
            expect(checks,pre,dict(arm_tx_count=0,arm_rx_capacity=0),"empty public ARM extents")
        if controls["start"]:
            expect(checks,pre,{field:case["entry_row"] if field=="entry_row" else fixture[field] for field in ("entry_row","initial_value","initial_oe","drive_allow","open_drain")},"public cold entry/config")
            expect(checks,post,dict(running=1,done=0,fault=0,reason=0,run_ticks=0,pc=case["entry_row"]*manual["record_bytes"],held_valid=0,shift=0,driven=0,shift_valid=0,nbit=0,collect=0,consumed_tx=0,rx_count=0,tx_pending=0,tx_response_valid=0,rx_pending=0,E=0,D=0,L=0,due_valid=0,limit_valid=0,loop0=0,loop1=0,flag=0,cmask=0,cvalue=0,wait_count=0,wait_seen=0),"START deterministic control, no array-reset claim")
        if controls["rx_re"]:
            expect(checks,pre,dict(running=0,rx_read_address=index-end-5),"offRUN public drain address")
            expect(checks,post,dict(rx_read_valid=0),"no published RX prefix")
        if pre["clear"]=="1":
            expect(checks,post,dict(running=0,done=0,fault=0,reason=0,run_ticks=0),"synchronous clear POST status/elapsed")
        if index <= start or index > end:
            checks.need(pre["running"]=="0" or common.first_clear_unknown(edge),"no hidden RUN outside fixed window; only first clear PRE unknown allowed")
    capture=manifest.get("capture",{})
    checks.need(capture.get("edge_count")==end+20 and capture.get("terminal_tail_edges")==4,"manifest complete residual window")
    checks.need(capture.get("first_time_ps")==25001 and capture.get("last_time_ps")==25001+(end+19)*50000,"manifest actual absolute window")


def check_pins(edges, pins, checks):
    for edge in edges:
        for side in ("pre","post"):
            values=edge[side]
            expect(checks,values,dict(peer_value=0,peer_oe=0),"no hidden peer driver")
            checks.need(values["raw"].lower()==common.resolved_bits(*(values[k] for k in ("pin_value","pin_oe","peer_value","peer_oe"))),"actual pullup resolved wire")
        if edge["pre"]["clear"]=="0":
            checks.need(edge["post"]["observed"].lower()==edge["pre"]["raw"].lower(),"registered OLD actual resolved observation")
    for pin in common.final_callbacks(pins):
        checks.need(pin["raw"].lower()==common.resolved_bits(*(pin[k] for k in ("pin_value","pin_oe","peer_value","peer_oe"))),"four-state immediate resolved callback")


def check_fetch(ticks, manual, checks):
    """Public registered byte responses and R+2 assembly, not read-debug phase."""
    arrivals = manual["expected"].get("fetch_arrivals", manual["expected"]["actions"])
    requests = [(1 if index==0 else arrivals[index-1]["tick"]+1, item["pc"]) for index,item in enumerate(arrivals)]
    actual = [(tick,number(edge["pre"]["fetch_address"])) for tick,edge in ticks.items() if edge["pre"]["fetch_request"]=="1"]
    checks.need(actual==requests, "finite request schedule/native byte PC")
    responses = {}
    for index,(request,pc) in enumerate(requests):
        retire,fill = arrivals[index]["tick"], request+manual["record_bytes"]+1
        for tick in range(request,retire+1):
            edge=ticks.get(tick)
            checks.need(edge is not None,"complete finite held/PC lifetime")
            if edge:
                expect(checks,edge["pre"],dict(pc=pc,held_valid=int(tick>fill)),"OLD held/PC lifetime")
                expect(checks,edge["post"],dict(held_valid=int(fill<=tick<retire)),"post held fill/consume lifetime")
        for lane in range(manual["record_bytes"]):
            byte=manual["image"][pc+lane]
            responses[request+lane+1]=(lane,byte)
            edge=ticks.get(request+lane+2)
            checks.need(edge is not None,"complete R+2 assembly clock")
            if edge:
                expect(checks,edge["pre"],dict(fetch_response_valid=1,fetch_response_lane=lane,fetch_response_data=byte),"OLD registered byte response")
                expect(checks,edge["post"],dict(fetch_assembled=lane+1),"R+2 OLD response assembly")
        edge=ticks.get(fill)
        if edge:
            expect(checks,edge["pre"],dict(held_valid=0,fire=0),"no final-fill same-edge action")
            expect(checks,edge["post"],dict(held_valid=1),"held only after all bytes assembled")
    for tick,edge in ticks.items():
        if tick in responses:
            lane,byte=responses[tick]
            expect(checks,edge["post"],dict(fetch_response_valid=1,fetch_response_lane=lane,fetch_response_data=byte),"registered public byte response schedule")
        else:
            expect(checks,edge["post"],dict(fetch_response_valid=0),"no unsolicited registered response")


def check_execution(edges, case, manual, checks):
    ticks=common.run_edges(edges,checks)
    expected=case["expected"]
    terminal=expected["terminal"]
    checks.need(list(ticks)==list(range(1,terminal["tick"]+1)),"finite complete oldRUN decisions")
    actions=expected["actions"]
    arrivals=expected.get("fetch_arrivals",actions)
    actual=[(tick,number(edge["pre"]["pc"])) for tick,edge in ticks.items() if edge["pre"]["fire"]=="1"]
    checks.need(actual==[(a["tick"],a["pc"]) for a in actions],"exact finite accepted action ticks/native byte PC")
    check_fetch(ticks,manual,checks)
    last_tick=terminal["tick"]
    for tick,edge in ticks.items():
        pre,post=edge["pre"],edge["post"]
        expect(checks,pre,dict(stop=0,clear=0,tx_request=0,tx_pending=0,tx_response_valid=0,consumed_tx=0,rx_pending=0,rx_count=0),"no host/automatic payload effect")
        expect(checks,post,dict(shift=0,driven=0,shift_valid=0,nbit=0,collect=0,consumed_tx=0,rx_count=0,tx_pending=0,tx_response_valid=0,rx_pending=0,loop0=0,loop1=0,flag=0,cmask=0,cvalue=0,wait_count=0,wait_seen=0,E=0,L=0),"no ordinary or pending serial/timer effects")
        expect(checks,post,dict(pin_value=0,pin_oe=int(tick<last_tick)),"unchanged initial output then real terminal release")
        pc=number(pre["pc"])
        checks.need(pc is not None and pc%manual["record_bytes"]==0 and 0<=pc<len(manual["image"]),"actual native bytePC extent")
        if pre["held_valid"]=="1" and pc is not None and 0<=pc<len(manual["image"]):
            expect(checks,pre,dict(row=int(manual["words"][pc//manual["record_bytes"]],16)),"OLD held exact manually packed record")
        if pre["held_valid"] == "1" and tick < last_tick:
            expect(checks,pre,dict(static_illegal=0,static_bounds=0),"legal complete producer action before terminal")
        if tick<last_tick:
            expect(checks,pre,dict(reject_now=0,global_veto=0),"no premature reject")
            expect(checks,post,dict(running=1,done=0,fault=0,reason=0),"no premature terminal")
        for track in expected.get("timing_post_tracks",[]):
            if track["first_tick"] <= tick <= track["last_tick"]:
                expect(checks,post,{key:value for key,value in track.items() if key not in ("first_tick","last_tick")},"finite literal timing state")
    if "static13-before-due" not in case["case_id"]:
        for edge in ticks.values():
            expect(checks,edge["post"],dict(D=0),"no timer write in bounds/cold graph")
    fault=expected.get("fault_landmark")
    if fault:
        edge=ticks.get(fault["tick"])
        checks.need(edge is not None,"missing static/bounds current-held reject")
        if edge:
            actual_fields = {key:value for key,value in fault.items() if key in ("pc","now22","held_valid","E","D","L","due_valid","limit_valid","static_illegal","static_bounds","reject_now","reject_reason","global_veto","fire")}
            actual_fields["row"] = int(fault["row_hex"],16)
            expect(checks,edge["pre"],actual_fields,"current OLDheld static rejection")
            if "static13-before-due" in case["case_id"]:
                checks.need(number(edge["pre"]["now22"])<number(edge["pre"]["D"]),"static encoding rejection is immediate before future D")
    terminal_edge=ticks.get(last_tick)
    if terminal_edge:
        fields={key:value for key,value in terminal.items() if key!="tick"}
        for edge in edges:
            if edge["edge_id"]>=terminal_edge["edge_id"]:
                expect(checks,edge["post"],fields,"first terminal elapsed/status/real release hold")
                expect(checks,edge["post"],dict(held_valid=0,fetch_busy=0,fetch_response_valid=0,tx_pending=0,tx_response_valid=0,rx_pending=0),"terminal cancels all pending effects")
    return dict(terminal_tick=last_tick,action_ticks=[a["tick"] for a in actions],entry_byte_pc=case["entry_row"]*manual["record_bytes"])


def check_attempt(manifest_path,case_path):
    checks=Checks()
    for relative,wanted in VENDOR_HASHES.items():
        checks.need(digest(VENDOR/relative)==wanted,"exact frozen residual helper/schema dependency "+relative)
    case,manual=authority(case_path,checks)
    manifest,paths,_=common.validate_manifest(manifest_path,case_path,checks,checker_path=__file__,tests_path=HERE/"test_check_short.py",schema_path=SCHEMA)
    case["_case_path"]=str(case_path)
    revision = {"A32":"0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35", "C128":"1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253"}[case["branch"]]
    checks.need([source.get("sha256") for source in manifest.get("sources",[]) if source.get("role")=="candidate"] == [revision], "exact selected corrected candidate revision")
    checks.need(digest(paths["profile"]) == "a142d8cfa1156906905f2350be173c19b4b233cbe710c9f6ff1e59ea448cb085", "exact root approved profile")
    check_images(paths,case,manual,checks)
    schema,edges,pins=common.load_evidence(paths,checks)
    check_loader(edges,manifest,case,manual,checks)
    check_pins(edges,pins,checks)
    metrics=check_execution(edges,case,manual,checks)
    common.check_vcd(paths["vcd"],manifest.get("vcd_signals",{}),edges,pins,schema,checks)
    return dict(schema="g201-residual-short-result-v1",accepted=not checks.errors,checks=checks.count,errors=checks.errors,branch=case["branch"],case=case["case_id"],metrics=metrics,scope="finite static/bounds/highest-cold-entry representatives only; no full-memory isolation, physical, or protocol proof")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--case",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        result=check_attempt(args.manifest,args.case)
    except (ValueError,KeyError,IndexError,TypeError,OSError) as error:
        result=dict(accepted=False,errors=["malformed/missing evidence: "+str(error)])
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__=="__main__":
    raise SystemExit(main())
