#!/usr/bin/env python3
"""Independent finite ROOT regression artifact checks. No DUT or ISA interpreter."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("regression_common", HERE / "check_common.py")
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)
Checks, number, binary, expect = cc.Checks, cc.number, cc.binary, cc.expect
NAMES = ("fault00", "fault01", "fault18-reserved", "gpio-rx-re", "tx-response-rx-re", "rx-prefix-rx-re", "rx-prefix-stop-rx-re")
CASE_HASHES = {'a32-fault00.json': '536ea3c19f229be063d3039c0c9f4d55195144797469c26fcc78a6af7e83230a', 'a32-fault01.json': '63d6bf8028672b2c092e7b268ae79a6c99f169573c35f4324acfc9dadfb6c3d5', 'a32-fault18-reserved.json': '9f64da48c0b79f992261d6da302982bd012a317a2ad6b2827a514ffdfe4b3901', 'a32-gpio-rx-re.json': '6bf58b217dbe0e5fc8281504debbb1807394226e0b45713678daefd6e66099be', 'a32-rx-prefix-rx-re.json': 'b2bfeaf627163a97f220a63f6d198fe3daf5896c524ed5ba15d5ef46583fa29a', 'a32-rx-prefix-stop-rx-re.json': 'a806078b433ef3cf92a35b9813461ac92a8273dec8c794801792f1afe8a4fec8', 'a32-tx-response-rx-re.json': 'ee0ccd6941e591eac48c4dcd058aa1b590bdb7e8bed92d3a91a7a1e455810459', 'c128-fault00.json': '4564e27e890a85e491c18f4c7c98109a95000f5ed5314e51cd9f845d4ea097f6', 'c128-fault01.json': 'bf7c25d231ff319087f9200c43c2eb87d6028f118750b06b1a9fb3b43bc63be7', 'c128-fault18-reserved.json': '93b110f6a3fcff5af3df13b2dcd42311d96c03bee01b1c29eb2f028d3b318707', 'c128-gpio-rx-re.json': 'f17e4a7d9667853447a25b54a55ef9d3df9171473834e9262dd7b4ef75f1f6b3', 'c128-rx-prefix-rx-re.json': 'dfd76d73a74f9bfc3db4671c47efaa1c77a7be57de6d9f03177315ce7d1dc500', 'c128-rx-prefix-stop-rx-re.json': '1054aff7801c2baf23f0cb971e16219d8d2a176544a945f7fdabc28b676dcb70', 'c128-tx-response-rx-re.json': 'c58250af56037f05f1bcabcaa065c05ca9a374ec654fc79b9a6a179bb59a829c'}
PROGRAM_HASHES = {'a32-fault18-producer.json': 'd7dc80c6513b50ecc5a11ea48210a31706185c4120daa91b01f0a659f9bf2792', 'a32-gpio-rx-re.json': '1716339f099f301f6e4749fe8967b69c2ae4a6edd0924a560170dc9cc1247599', 'a32-rx-prefix.json': 'a28fe03912b0720b9a25324afa08a67cec86feb72ea0eebd174ae9502d7706a1', 'a32-tx-response-rx-re.json': 'e26c31f7ec18127431d5d9c531b6626a8565976396ad12cb086f73617c2fad61', 'c128-fault18-producer.json': '6116adffa5df635dd25f12c31da4ebaf9da3336339e897e7bbdebcb96b5a574b', 'c128-gpio-rx-re.json': '268a09cc840c8aa9795dfbf02544bb0e8c50df9007ddc6e1cb7eb00114a13eab', 'c128-rx-prefix.json': '9038d464d54fdbec9448cf5ca0a104b53627edde80f05ef6065082e33e0bfe08', 'c128-tx-response-rx-re.json': '639d541c5264f09a3207cf496599f8177eac581b885fd876026b2a190e1461aa'}


def authority(branch, name):
    """Only seven fixed examples; fields are manually packed, not interpreted."""
    if branch not in ("A32", "C128") or name not in NAMES:
        raise ValueError("unsupported finite regression")
    R = 4 if branch == "A32" else 16
    g = R + 3
    prefix = name.startswith("rx-prefix-")
    raw = name.startswith("fault")
    if raw:
        rows = [dict(op="FAULT", next=0, reason=24)]
        fields = [(22, 0, 0, 24)]
        order = []
        fetch_rows = [0]
        terminal = g
    elif name == "gpio-rx-re":
        rows = [dict(op="GPIO", next=1, pin=0, value=1, oe=1), dict(op="END", next=1, reason=1)]
        fields = [(1, 1, 1, 24), (21, 1, 1, 1)]
        order = []
        fetch_rows = [0]
        terminal = g
    elif name == "tx-response-rx-re":
        rows = [dict(op="TX_REQ", next=1), dict(op="TX_LOAD", next=2, collect=0), dict(op="END", next=2, reason=1)]
        fields = [(4, 1, 1, 0), (5, 2, 2, 0), (21, 2, 2, 1)]
        order = [0]
        fetch_rows = [0]
        terminal = g + 1
    else:
        rows = [dict(op="LIT_LOAD", next=1, literal=0, collect=1), dict(op="LSET", next=2, which=0, value=8),
                dict(op="SHIFT", next=3, src=1, dir=0), dict(op="LOOP", next=4, which=0, target=2),
                dict(op="RX_PUSH", next=5), dict(op="LIT_LOAD", next=6, literal=0, collect=1),
                dict(op="LSET", next=7, which=0, value=8), dict(op="SHIFT", next=8, src=1, dir=0),
                dict(op="LOOP", next=9, which=0, target=7), dict(op="RX_PUSH", next=10), dict(op="END", next=10, reason=1)]
        fields = [(3,1,1,256),(12,2,2,16),(7,3,3,1),(13,4,2,4 if R==4 else 0),(8,5,5,0),
                  (3,6,6,256),(12,7,7,16),(7,8,8,1),(13,9,7,14 if R==4 else 0),(8,10,10,0),(21,10,10,1)]
        order = [0,1] + [2,3]*8 + [4,5,6] + [7,8]*8 + [9]
        fetch_rows = order
        terminal = 38*g + 1
    if R == 16:
        for row, (_, nxt, alt, _) in zip(rows, fields):
            row.update(kind="SCALAR", alt=alt, stamp=0)
            row.pop("target", None)
    producer = [(op<<27 | nxt<<21 | arg) if R==4 else
                (nxt<<120 | alt<<116 | op<<111 | arg<<90) for op,nxt,alt,arg in fields]
    words = producer.copy()
    if raw:
        arg = {"fault00":0,"fault01":1,"fault18-reserved":280}[name]
        words[0] = (22<<27 | arg) if R==4 else (22<<111 | arg<<90)
    image = b"".join(word.to_bytes(R,"little") for word in words)
    before = b"".join(word.to_bytes(R,"little") for word in producer)
    patch = None
    if raw:
        patch = dict(schema="g201-ac-public-raw-patch-v1", row=0, byte_offset=0, record_bytes=R,
                     producer_word_hex=format(producer[0],"0%dx"%(R*2)),
                     final_word_hex=format(words[0],"0%dx"%(R*2)),
                     before_image_sha256=hashlib.sha256(before).hexdigest(),
                     after_image_sha256=hashlib.sha256(image).hexdigest())
    event = [] if raw else [dict(after_run_tick=terminal-1,rx_re=1,**({"stop":1} if name.endswith("stop-rx-re") else {}))]
    fixture = dict(period_ps=50000,settled_ps=1,clear_edges=2,initial_value=0,initial_oe=1,drive_allow=1,open_drain=0,
                   tx_bytes=[165] if name=="tx-response-rx-re" else [],arm_rx_capacity=2,
                   initial_peer_value=0,initial_peer_oe=0,peer_events=[],host_events=event,
                   run_edges=terminal,terminal_tail_edges=4,rx_drain_addresses=list(range(16)))
    actions=[dict(tick=(i+1)*g,row=r,pc=r*R) for i,r in enumerate(order)]
    expected=dict(actions=actions,fetch_rows=fetch_rows,terminal=dict(tick=terminal,running=0,done=0,
                  fault=0 if name.endswith("stop-rx-re") else 1,reason=3 if name.endswith("stop-rx-re") else 19,
                  run_ticks=terminal,rx_count=int(prefix),consumed_tx=0,pin_value=0,pin_oe=0),
                  raw_static_illegal=int(raw),rejected_new_reason=19,rx_prefix_bytes=[255] if prefix else [],
                  snapshot_ticks=[19*g,38*g] if prefix else [],commit_ticks=[19*g+1] if prefix else [],
                  forbidden_commit_tick=38*g+1 if prefix else None)
    return dict(branch=branch,name=name,rows=rows,words=[format(w,"0%dx"%(2*R)) for w in words],
                producer_words=[format(w,"0%dx"%(2*R)) for w in producer],image=image,producer_image=before,
                raw_patch=patch,record_bytes=R,capacity_bytes=256 if prefix and R==16 else 128,
                fixture=fixture,expected=expected)


def case_document(branch, name):
    m = authority(branch,name)
    return dict(case_id=branch.lower()+"-"+name, branch=branch,
                status="authoring-only; exact root GO and fresh native attempt required",
                program="../programs/"+branch.lower()+"-"+("fault18-producer" if name.startswith("fault") else "rx-prefix" if name.startswith("rx-prefix-") else name)+".json",
                capacity_bytes=m["capacity_bytes"],entry_row=0,manual_record_words_hex=m["words"],
                manual_image_hex=m["image"].hex(),raw_patch=m["raw_patch"],
                producer_patches=[dict(byte_offset=i,value=b) for i,(a,b) in enumerate(zip(m["producer_image"],m["image"])) if a!=b],
                fixture=m["fixture"],expected=m["expected"],
                derivation="Fresh source-derived finite ROOT defect regression; no DUT outcome/worker expected reads. g=R+3. Manual fields and fixed public stimulus, not general interpretation.")


def load_case(path, checks):
    path=Path(path).resolve()
    checks.need(path.name in CASE_HASHES and cc.digest(path)==CASE_HASHES.get(path.name),"frozen regression case")
    case=json.loads(path.read_text())
    branch,name=case["case_id"].split("-",1)
    branch=branch.upper()
    m=authority(branch,name)
    checks.need(case==case_document(branch,name),"exact manual regression case/fixture")
    program=(path.parent/case["program"]).resolve()
    checks.need(program.name in PROGRAM_HASHES and cc.digest(program)==PROGRAM_HASHES.get(program.name),"frozen legal producer source")
    checks.need(json.loads(program.read_text())=={"rows":m["rows"]},"legal producer exact public fields")
    return case,m,program


def check_images(paths, manual, checks, *, case_path=None):
    m=manual; wanted=m["image"]
    checks.need(paths["image_bin"].read_bytes()==wanted,"raw/manual final binary")
    actual=bytes(int(s,16) for s in paths["image_hex"].read_text().split())
    checks.need(actual==wanted,"raw/manual final byte hex")
    checks.need(paths["image_rows"].read_text().split()==m["words"],"raw/manual final row words")
    meta=json.loads(paths["image_metadata"].read_text())
    checks.need(meta.get("source_sha256")==cc.digest(paths["program"]),"legal producer source SHA")
    checks.need(meta.get("image_sha256")==hashlib.sha256(wanted).hexdigest(),"final raw image SHA")
    checks.need(meta.get("capacity_bytes")==m["capacity_bytes"] and meta.get("row_count")==len(m["words"]),"image capacity/rows")
    checks.need(meta.get("image_bytes",meta.get("size_bytes"))==len(wanted),"image full byte extent")
    checks.need(meta.get("raw_patch")==m["raw_patch"],"explicit producer patch metadata join")
    patches=[dict(byte_offset=i,value=b) for i,(a,b) in enumerate(zip(m["producer_image"],wanted)) if a!=b]
    checks.need(meta.get("producer_patches",[])==patches,"metadata exact public producer byte patches")
    if m["raw_patch"]:
        for role in ("producer_image_bin","producer_image_metadata"):
            checks.need(paths.get(role) is not None,"raw producer artifact required: "+role)
        if all(paths.get(k) for k in ("producer_image_bin","producer_image_metadata")):
            checks.need(paths["producer_image_bin"].read_bytes()==m["producer_image"],"producer binary manual legal FAULT18")
            original=json.loads(paths["producer_image_metadata"].read_text())
            checks.need(original.get("source_sha256")==cc.digest(paths["program"]),"producer legal source SHA")
            checks.need(original.get("image_sha256")==hashlib.sha256(m["producer_image"]).hexdigest(),"producer image SHA")
            originals=original.get("rows",[])
            checks.need(len(originals)==1,"producer one legal FAULT18 row")
            if len(originals)==1:
                word=originals[0].get("word") if m["branch"]=="A32" else int(originals[0].get("word_hex","-1"),16)
                checks.need(word==int(m["producer_words"][0],16),"producer legal FAULT18 manual word")
                checks.need(originals[0].get("index")==0 and originals[0].get("byte_offset")==0,"producer row byte address")
            patched=bytearray(paths["producer_image_bin"].read_bytes())
            for p in patches:
                patched[p["byte_offset"]]=p["value"]
            checks.need(bytes(patched)==wanted,"fixed public byte patches join producer/final image")
    listing=meta.get("rows",[])
    checks.need(len(listing)==len(m["words"]),"complete metadata rows")
    for i,row in enumerate(listing):
        if i>=len(m["words"]):
            continue
        checks.need(row.get("index")==i and row.get("byte_offset")==i*m["record_bytes"],"metadata byte PC")
        word=row.get("word") if m["branch"]=="A32" else int(row.get("word_hex","-1"),16)
        checks.need(word==int(m["words"][i],16),"metadata final raw/manual word")


def check_loader(edges, manifest, m, checks):
    f=m["fixture"]; image=m["image"]; count=len(image); ntx=len(f["tx_bytes"])
    start=6+count+ntx; end=start+f["run_edges"]; total=end+20
    checks.need(len(edges)==total,"full fixed capture/tail/drain")
    pulses={start+e["after_run_tick"]+1:e for e in f["host_events"]}
    for edge in edges:
        i,pre,post=edge["edge_id"],edge["pre"],edge["post"]
        pulse=pulses.get(i,{})
        controls=dict(clear=int(i<=2),begin_load=int(i==3),image_we=int(4<=i<4+count),
                      seal=int(i==4+count),tx_we=int(5+count<=i<5+count+ntx),arm=int(i==5+count+ntx),
                      start=int(i==start),stop=pulse.get("stop",0),rx_re=int(end+5<=i<=end+20) or pulse.get("rx_re",0))
        checks.need(edge["time_ps"]==25001+(i-1)*50000,"absolute 25000/25001 clock")
        expect(checks,pre,controls,"public fixed controls")
        if controls["image_we"]:
            expect(checks,pre,dict(image_address=i-4,image_data=image[i-4]),"all public load bytes")
        if controls["tx_we"]:
            a=i-5-count
            expect(checks,pre,dict(tx_address=a,tx_input=f["tx_bytes"][a]),"all public TX preload")
        if controls["arm"]:
            expect(checks,pre,dict(arm_tx_count=ntx,arm_rx_capacity=2),"public ARM extents")
        if controls["start"]:
            expect(checks,pre,dict(entry_row=0,initial_value=0,initial_oe=1,drive_allow=1,open_drain=0),"public START fields")
            expect(checks,post,dict(running=1,done=0,fault=0,reason=0,run_ticks=0,pc=0,pin_value=0,pin_oe=1,
                   held_valid=0,shift=0,shift_valid=0,nbit=0,collect=0,driven=0,consumed_tx=0,rx_count=0,
                   tx_pending=0,tx_response_valid=0,tx_data=0,rx_pending=0,rx_snapshot=0,E=0,D=0,L=0,
                   due_valid=0,limit_valid=0,loop0=0,loop1=0,flag=0,cmask=0,cvalue=0,wait_count=0,wait_seen=0,gate_wait_limit=0,wait_reason=0),"deterministic RUN start")
        if pre["clear"]=="1":
            expect(checks,post,dict(running=0,done=0,fault=0,reason=0,run_ticks=0),"synchronous clear POST status/elapsed")
        if i<=start or i>end:
            checks.need(pre["running"]=="0" or cc.first_clear_unknown(edge),"no hidden RUN outside fixed window; only first clear PRE unknown allowed")
        if end+5<=i<=end+20:
            a=i-end-5; valid=int(a<len(m["expected"]["rx_prefix_bytes"]))
            expect(checks,pre,dict(rx_read_address=a),"full sixteen address drain")
            for side in (pre,post):
                expect(checks,side,dict(rx_read_valid=valid),"only committed public prefix valid")
                if valid:
                    expect(checks,side,dict(rx_read_data=255),"retained complete prefix FF")
        elif pulse.get("rx_re"):
            expect(checks,pre,dict(rx_read_address=0,rx_read_valid=0),"RUN read before terminal is invalid")
            expect(checks,post,dict(rx_read_valid=int(bool(m["expected"]["rx_prefix_bytes"]))),"public terminal read prefix")
            if m["expected"]["rx_prefix_bytes"]:
                expect(checks,post,dict(rx_read_data=255),"same-edge retained public prefix")
    cap=manifest.get("capture",{})
    checks.need(cap.get("edge_count")==total and cap.get("terminal_tail_edges")==4,"manifest fixed capture")
    checks.need(cap.get("first_time_ps")==25001 and cap.get("last_time_ps")==25001+(total-1)*50000,"manifest absolute extent")
    return start


def check_pins(edges, pins, checks):
    for edge in edges:
        for side in ("pre","post"):
            v=edge[side]
            expect(checks,v,dict(peer_value=0,peer_oe=0),"fixed public peer")
            checks.need(v["raw"].lower()==cc.resolved_bits(*(v[k] for k in ("pin_value","pin_oe","peer_value","peer_oe"))),"actual pull-up resolved wire")
        if edge["pre"]["clear"]=="0":
            checks.need(edge["post"]["observed"].lower()==edge["pre"]["raw"].lower(),"OLD registered raw observation")
    for v in cc.final_callbacks(pins):
        checks.need(v["raw"].lower()==cc.resolved_bits(*(v[k] for k in ("pin_value","pin_oe","peer_value","peer_oe"))),"immediate resolved pin callback")


def finite_changes(m):
    """Explicit finite event/state deltas for these examples only."""
    g=m["record_bytes"]+3; changes={}; state_fields=dict(shift=0,driven=0,shift_valid=0,nbit=0,collect=0,
          loop0=0,loop1=0,flag=0,cmask=0,cvalue=0,E=0,D=0,L=0,due_valid=0,limit_valid=0,wait_count=0,wait_seen=0,gate_wait_limit=0,wait_reason=0,
          tx_pending=0,tx_response_valid=0,tx_data=0,rx_pending=0,rx_snapshot=0,rx_count=0,consumed_tx=0,pin_value=0,pin_oe=1)
    if m["name"]=="tx-response-rx-re":
        changes[g]=dict(tx_pending=1)
    if m["name"].startswith("rx-prefix-"):
        for start,lit,lset,shift,loop,push in ((0,0,1,2,3,4),(19,5,6,7,8,9)):
            changes[(start+1)*g]=dict(shift=0,shift_valid=1,nbit=0,collect=1)
            changes[(start+2)*g]=dict(loop0=8)
            for bit in range(1,9):
                changes[(start+2*bit+1)*g]=dict(shift=(1<<bit)-1,nbit=bit)
                changes[(start+2*bit+2)*g]=dict(loop0=8-bit)
            changes[(start+19)*g]=dict(rx_pending=1,rx_snapshot=255)
        changes[19*g+1]=dict(rx_pending=0,rx_count=1,collect=0)
    return state_fields,changes


def check_fetch(ticks, m, checks):
    R=m["record_bytes"]; g=R+3; terminal=m["expected"]["terminal"]["tick"]
    fetches=[dict(request=i*g+1,ready=(i+1)*g,row=row,pc=row*R) for i,row in enumerate(m["expected"]["fetch_rows"])]
    requests={f["request"]:f["pc"] for f in fetches}
    if terminal%g==1:
        requests[terminal]=int(m["rows"][m["expected"]["actions"][-1]["row"]]["next"])*R
    reads={}; responses={}; assemblies={}
    for f in fetches:
        for lane in range(R):
            data=m["image"][f["pc"]+lane]
            reads[f["request"]+lane+1]=(f["pc"]+lane,lane,data)
            responses[f["request"]+lane+2]=(lane,data)
            assemblies[f["request"]+lane+2]=lane+1
    for tick,e in ticks.items():
        pre,post=e["pre"],e["post"]
        expect(checks,pre,dict(fetch_request=int(tick in requests)),"finite fetch request enable")
        if tick in requests:
            expect(checks,pre,dict(fetch_address=requests[tick]),"native byte request PC")
        expect(checks,post,dict(fetch_read=int(tick in reads),fetch_response_valid=int(tick in reads)),"native registered read/response")
        expect(checks,pre,dict(fetch_response_valid=int(tick in responses)),"OLD response validity")
        if tick in reads:
            address,lane,data=reads[tick]
            expect(checks,post,dict(fetch_read_address=address,fetch_response_lane=lane,fetch_response_data=data),"manual image byte response")
        if tick in responses:
            lane,data=responses[tick]
            expect(checks,pre,dict(fetch_response_lane=lane,fetch_response_data=data),"OLD response manual byte")
            expect(checks,post,dict(fetch_assembled=assemblies[tick]),"OLD response assembly")
        eligible=[f for f in fetches if f["request"]<=tick]
        f=eligible[-1]
        pc=f["pc"] if tick<=f["ready"] else requests[tick]
        expect(checks,pre,dict(pc=pc,held_valid=int(tick==f["ready"])),"finite OLD byte PC/held lifetime")
        if f["request"]+1<=tick<f["ready"]:
            expect(checks,post,dict(held_valid=int(tick==f["ready"]-1)),"no held/final-fill action bypass")
        if pre["held_valid"]=="1":
            pc=number(pre["pc"])
            checks.need(pc is not None and pc%R==0 and 0<=pc<len(m["image"]),"native PC aligned in image")
            if pc is not None and pc%R==0 and 0<=pc<len(m["image"]):
                expect(checks,pre,dict(row=int(m["words"][pc//R],16),static_illegal=m["expected"]["raw_static_illegal"],static_bounds=0),"full OLD held raw/manual row legality")


def check_execution(edges, m, checks):
    ticks=cc.run_edges(edges,checks); exp=m["expected"]; t=exp["terminal"]["tick"]
    checks.need(list(ticks)==list(range(1,t+1)),"complete finite RUN ticks")
    states,changes=finite_changes(m)
    actions={a["tick"]:a for a in exp["actions"]}
    for tick,e in ticks.items():
        pre,post=e["pre"],e["post"]
        expect(checks,pre,states,"finite OLD execution state")
        expect(checks,pre,dict(fire=int(tick in actions),reject_now=int(tick==t),reject_reason=19 if tick==t else 0,
               global_veto=int(tick==t),tx_request=int(m["name"]=="tx-response-rx-re" and tick==m["record_bytes"]+3)),"pre-edge acceptance/veto")
        expect(checks,pre,dict(running=1,done=0,fault=0,reason=0),"RUN until first terminal")
        if tick in actions:
            a=actions[tick]
            expect(checks,pre,dict(pc=a["pc"],held_valid=1,static_illegal=0,static_bounds=0),"finite accepted OLD action")
            nxt=m["expected"]["actions"][list(actions).index(tick)+1]["pc"] if tick!=max(actions) else m["rows"][a["row"]]["next"]*m["record_bytes"]
            expect(checks,post,dict(pc=nxt,held_valid=0),"explicit successor native byte PC")
        states.update(changes.get(tick,{}))
        if tick==t:
            states.update(shift_valid=0,nbit=0,collect=0,tx_pending=0,tx_response_valid=0,rx_pending=0,pin_value=0,pin_oe=0)
        expect(checks,post,states,"finite accepted effect / pending veto")
        if tick<t:
            expect(checks,post,dict(running=1,done=0,fault=0,reason=0),"no early terminal")
    check_fetch(ticks,m,checks)
    if t in ticks:
        fields={k:v for k,v in exp["terminal"].items() if k!="tick"}
        term=ticks[t]
        expect(checks,term["post"],fields,"first terminal priority/retained prefix")
        for e in edges:
            if e["edge_id"]>=term["edge_id"]:
                expect(checks,e["post"],fields,"terminal latch/tail/prefix")
                expect(checks,e["post"],states,"all terminal ordinary writes vetoed")
                expect(checks,e["post"],dict(held_valid=0,fetch_busy=0,fetch_response_valid=0,tx_pending=0,
                       tx_response_valid=0,rx_pending=0),"terminal cancels every pending validity")
    return dict(expected_terminal_tick=t,rx_prefix_bytes=exp["rx_prefix_bytes"],accepted_action_ticks=list(actions))


def check_attempt(manifest_path, case_path):
    checks=Checks(); case,m,program=load_case(case_path,checks)
    manifest,paths,_=cc.validate_manifest(manifest_path,case_path,checks,checker_path=__file__,tests_path=HERE/"test_check_regression.py",schema_path=HERE/"trace-schema-common-expanded.json")
    metrics={}
    if all(paths.get(k) for k in ("program","config","schema","image_bin","image_hex","image_rows","image_metadata","trace","vcd")):
        check_images(paths,m,checks,case_path=case_path)
        schema,edges,pins=cc.load_evidence(paths,checks)
        check_loader(edges,manifest,m,checks)
        check_pins(edges,pins,checks)
        metrics=check_execution(edges,m,checks)
        cc.check_vcd(paths["vcd"],manifest.get("vcd_signals",{}),edges,pins,schema,checks)
    return dict(schema="g201-ac-independent-root-regression-result-v1",case=case["case_id"],branch=case["branch"],accepted=not checks.errors,
                checks=checks.count,errors=checks.errors,metrics=metrics,scope="Finite source-derived regression only; synthetic tests are not native acceptance")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path);p.add_argument("--case",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        result=check_attempt(a.manifest,a.case)
    except (ValueError,KeyError,IndexError,TypeError,OSError) as error:
        result=dict(accepted=False,errors=["malformed/missing evidence: "+str(error)])
    a.output.write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,sort_keys=True))
    return 0 if result["accepted"] else 1


if __name__=="__main__":
    raise SystemExit(main())
