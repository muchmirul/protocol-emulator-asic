"""Synthetic finite residual checker sensitivity; never HDL coverage."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("residual_short_under_test",HERE/"check_short.py")
checker=importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)
SCHEMA=json.loads(checker.SCHEMA.read_text())


def bits(value,width):
    return format(value,"0%db"%width)


def assign(target,fields):
    for key,value in fields.items():
        target[key]=bits(value,SCHEMA["widths"][key])


def blank():
    return {key:bits(0,width) for key,width in SCHEMA["widths"].items()}


def finite_witness(case,manual):
    expected=case["expected"]
    terminal=expected["terminal"]
    actions=expected["actions"]
    arrivals=expected.get("fetch_arrivals",actions)
    requests=[(1 if i==0 else arrivals[i-1]["tick"]+1,a) for i,a in enumerate(arrivals)]
    edges=[]
    for tick in range(1,terminal["tick"]+1):
        arrival=next(action for request,action in reversed(requests) if request<=tick)
        pre,post=blank(),blank()
        assign(pre,dict(running=1,run_ticks=tick-1,now22=tick,pc=arrival["pc"],row=int(manual["words"][arrival["row"]],16)))
        assign(post,dict(running=int(tick<terminal["tick"]),run_ticks=tick,pin_oe=int(tick<terminal["tick"])))
        edges.append(dict(edge_id=tick,pre=pre,post=post))
    for request,arrival in requests:
        assign(edges[request-1]["pre"],dict(fetch_request=1,fetch_address=arrival["pc"]))
        for lane in range(manual["record_bytes"]):
            byte=manual["image"][arrival["pc"]+lane]
            assign(edges[request+lane]["post"],dict(fetch_read=1,fetch_read_address=arrival["pc"]+lane,fetch_response_valid=1,fetch_response_lane=lane,fetch_response_data=byte))
            assign(edges[request+lane+1]["pre"],dict(fetch_response_valid=1,fetch_response_lane=lane,fetch_response_data=byte))
            assign(edges[request+lane+1]["post"],dict(fetch_assembled=lane+1))
        fill=request+manual["record_bytes"]+1
        for tick in range(fill,arrival["tick"]):
            assign(edges[tick-1]["post"],dict(held_valid=1))
        for tick in range(fill+1,arrival["tick"]+1):
            assign(edges[tick-1]["pre"],dict(held_valid=1))
    for action in actions:
        assign(edges[action["tick"]-1]["pre"],dict(fire=1))
    for track in expected.get("timing_post_tracks",[]):
        for tick in range(max(1,track["first_tick"]),track["last_tick"]+1):
            assign(edges[tick-1]["post"],{key:value for key,value in track.items() if key not in ("first_tick","last_tick")})
    fault=expected.get("fault_landmark")
    if fault:
        fields = {key:value for key,value in fault.items() if key in ("pc","now22","held_valid","E","D","L","due_valid","limit_valid","static_illegal","static_bounds","reject_now","reject_reason","global_veto","fire")}
        fields["row"] = int(fault["row_hex"],16)
        assign(edges[fault["tick"]-1]["pre"],fields)
    assign(edges[-1]["post"],{key:value for key,value in terminal.items() if key!="tick"})
    return edges


class ResidualShortSensitivity(unittest.TestCase):
    def cases(self):
        for name in checker.CASE_HASHES:
            result=checker.Checks()
            path=HERE/"short/cases"/name
            case,manual=checker.authority(path,result)
            self.assertEqual(result.errors,[])
            case["_case_path"]=str(path)
            yield case,manual

    def test_finite_sources_manual_images_and_declared_patches(self):
        self.assertEqual(len(checker.CASE_HASHES),8)
        for case,manual in self.cases():
            self.assertEqual(manual["image"].hex(),case["manual_image_hex"])
            if "producer_patches" in case:
                result=bytearray().join(int(word,16).to_bytes(manual["record_bytes"],"little") for word in case["producer_manual_record_words_hex"])
                for patch in case["producer_patches"]:
                    result[patch["byte_offset"]]=patch["value"]
                self.assertEqual(bytes(result),manual["image"])

    def test_finite_execution_all_cases_and_corrupt_elapsed(self):
        for case,manual in self.cases():
            edges=finite_witness(case,manual)
            good=checker.Checks();checker.check_execution(edges,case,manual,good)
            self.assertEqual(good.errors,[],case["case_id"])
            wrong=copy.deepcopy(edges);wrong[-1]["post"]["run_ticks"]=bits(len(edges)-1,21)
            bad=checker.Checks();checker.check_execution(wrong,case,manual,bad)
            self.assertTrue(bad.errors)

    def test_static_before_due_and_pure_bounds_arbitration(self):
        for case,manual in self.cases():
            if not case["expected"].get("fault_landmark"):
                continue
            edges=finite_witness(case,manual)
            wrong=copy.deepcopy(edges)
            wrong[-1]["pre"]["reject_reason"]=bits(20 if case["expected"]["terminal"]["reason"]==19 else 19,8)
            bad=checker.Checks();checker.check_execution(wrong,case,manual,bad)
            self.assertTrue(bad.errors)
            wrong=copy.deepcopy(edges);wrong[-1]["pre"]["fire"]="1"
            bad=checker.Checks();checker.check_execution(wrong,case,manual,bad)
            self.assertTrue(bad.errors)

    def test_cold_native_byte_pc_not_row_index(self):
        for case,manual in self.cases():
            if "cold" not in case["case_id"]:
                continue
            edges=finite_witness(case,manual)
            wrong=copy.deepcopy(edges);wrong[0]["pre"]["pc"]=bits(case["entry_row"],32)
            bad=checker.Checks();checker.check_execution(wrong,case,manual,bad)
            self.assertTrue(bad.errors)
            self.assertEqual(len(manual["image"]),case["capacity_bytes"])

    def test_frozen_dependencies_and_phase_disposition_hash(self):
        for relative,wanted in checker.VENDOR_HASHES.items():
            self.assertEqual(checker.digest(checker.VENDOR/relative),wanted)
        for name,wanted in checker.CASE_HASHES.items():
            self.assertEqual(checker.digest(HERE/"short/cases"/name),wanted)
        for name,wanted in checker.PROGRAM_HASHES.items():
            self.assertEqual(checker.digest(HERE/"short/programs"/name),wanted)

    def test_fixed_full_loader_boundary_and_missing_clock(self):
        case,manual=next(self.cases())
        start=6+len(manual["image"])
        end=start+case["fixture"]["run_edges"]
        edges=[]
        for index in range(1,end+21):
            pre,post=blank(),blank()
            controls=dict(clear=int(index<=2),begin_load=int(index==3),image_we=int(4<=index<len(manual["image"])+4),seal=int(index==len(manual["image"])+4),arm=int(index==len(manual["image"])+5),start=int(index==start),tx_we=0,stop=0,rx_re=int(end+5<=index<=end+20))
            assign(pre,controls)
            if controls["image_we"]:
                assign(pre,dict(image_address=index-4,image_data=manual["image"][index-4]))
            if controls["start"]:
                assign(pre,{field:case["entry_row"] if field=="entry_row" else case["fixture"][field] for field in ("entry_row","initial_value","initial_oe","drive_allow","open_drain")})
                assign(post,dict(running=1,pc=case["entry_row"]*manual["record_bytes"]))
            if start<index<=end:
                pre["running"]="1"
            if controls["rx_re"]:
                assign(pre,dict(rx_read_address=index-end-5))
            edges.append(dict(edge_id=index,time_ps=25001+(index-1)*50000,pre=pre,post=post))
        manifest=dict(capture=dict(edge_count=end+20,terminal_tail_edges=4,first_time_ps=25001,last_time_ps=25001+(end+19)*50000))
        good=checker.Checks();checker.check_loader(edges,manifest,case,manual,good)
        self.assertEqual(good.errors,[])
        bad=checker.Checks();checker.check_loader(edges[:-1],manifest,case,manual,bad)
        self.assertTrue(bad.errors)
        wrong=copy.deepcopy(edges);wrong[3]["pre"]["image_address"]="00000001"
        bad=checker.Checks();checker.check_loader(wrong,manifest,case,manual,bad)
        self.assertTrue(bad.errors)

    def test_patch_receipt_before_after_metadata_and_removed_disclosure(self):
        case,manual=next((case,manual) for case,manual in self.cases() if case["branch"]=="A32" and case.get("producer_patches"))
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            program=HERE/"short/cases"/case["program"]
            paths=dict(program=program)
            words=case["producer_manual_record_words_hex"]
            image=b"".join(int(word,16).to_bytes(4,"little") for word in words)
            before=dict(source_sha256=checker.digest(program),image_sha256=checker.hashlib.sha256(image).hexdigest(),row_count=len(words),image_bytes=len(image),capacity_bytes=case["capacity_bytes"],rows=[dict(index=i,byte_offset=i*4,word=int(word,16),op="END") for i,word in enumerate(words)])
            after=copy.deepcopy(before)
            after["image_sha256"]=checker.hashlib.sha256(manual["image"]).hexdigest()
            def write_set(prefix,data,record_words,metadata):
                for role,value in (("image_bin",data),("image_hex",("\n".join("%02x"%byte for byte in data)+"\n").encode()),("image_rows",("\n".join(record_words)+"\n").encode()),("image_metadata",json.dumps(metadata).encode())):
                    path=root/(prefix+role);path.write_bytes(value);paths[prefix+role]=path
            write_set("assembled_",image,words,before)
            applied=[dict(byte_offset=p["byte_offset"],before=image[p["byte_offset"]],after=p["value"]) for p in case["producer_patches"]]
            changed=[dict(row=i,before_word_hex=old,after_word_hex=new) for i,(old,new) in enumerate(zip(words,manual["words"])) if old!=new]
            for item in changed:
                index=item["row"];word=int(item["after_word_hex"],16)
                after["rows"][index].update(original_assembled_fields=copy.deepcopy(before["rows"][index]),word=word,op="RAW_PATCHED",raw_opcode=word>>27,arg=word&0xfffff,next=(word>>21)&63,stamp=bool((word>>20)&1))
            case_ref=dict(sha256=checker.CASE_HASHES[Path(case["_case_path"]).name])
            before_refs={key:dict(sha256=checker.digest(paths["assembled_"+role])) for key,role in (("bin","image_bin"),("hex","image_hex"),("rows","image_rows"),("metadata","image_metadata"))}
            after["producer_patch"]=dict(patches=case["producer_patches"],applied_bytes=applied,changed_rows=changed,source_sha256_unchanged=before["source_sha256"],case=case_ref,assembled_inputs=before_refs)
            write_set("",manual["image"],manual["words"],after)
            post_refs={key:dict(sha256=checker.digest(paths[role])) for key,role in (("bin","image_bin"),("hex","image_hex"),("rows","image_rows"),("metadata","image_metadata"))}
            receipt=dict(declared_patches=case["producer_patches"],applied_bytes=applied,changed_rows=changed,source_sha256_unchanged=before["source_sha256"],case=case_ref,assembler_outputs_preserved=before_refs,postpatch_outputs=post_refs)
            paths["public_image_patch"]=root/"receipt.json";paths["public_image_patch"].write_text(json.dumps(receipt))
            good=checker.Checks();checker.check_images(paths,case,manual,good)
            self.assertEqual(good.errors,[])
            after.pop("producer_patch");paths["image_metadata"].write_text(json.dumps(after))
            bad=checker.Checks();checker.check_images(paths,case,manual,bad)
            self.assertTrue(bad.errors)

    def test_unknown_is_not_zero_and_pin_change_veto(self):
        self.assertIsNone(checker.number("x"))
        for case,manual in self.cases():
            edges=finite_witness(case,manual)
            wrong=copy.deepcopy(edges);wrong[0]["post"]["pin_value"]="0000000x"
            bad=checker.Checks();checker.check_execution(wrong,case,manual,bad)
            self.assertTrue(bad.errors)


if __name__=="__main__":
    unittest.main()
