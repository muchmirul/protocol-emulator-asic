#!/usr/bin/env python3
"""Synthetic sensitivity tests only; no HDL, project import, assembly or native run."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location("check_regression",HERE/"check_regression.py")
cr=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(cr)
SCHEMA=json.loads((HERE/"trace-schema-common-expanded.json").read_text())
EVIDENCE=HERE/"synthetic-output-schema-v5"


def values(**kw):
    v={k:"0"*w for k,w in SCHEMA["widths"].items()};put(v,**kw);return v


def put(v,**kw):
    v.update({k:cr.binary(n,SCHEMA["widths"][k]) for k,n in kw.items()})


def execution_witness(m):
    """Fabricated finite scheduled landmarks, NOT an instruction interpreter."""
    R=m["record_bytes"];g=R+3;t=m["expected"]["terminal"]["tick"]
    snapshots=m["expected"]["snapshot_ticks"]
    rows=m["expected"]["fetch_rows"]
    actions={a["tick"]:a for a in m["expected"]["actions"]}
    state=values(running=1,pin_oe=1);edges=[]
    delta={}
    if m["name"]=="tx-response-rx-re":delta[g]=dict(tx_pending=1)
    if snapshots:
        for base in (0,19):
            delta[(base+1)*g]=dict(shift=0,shift_valid=1,nbit=0,collect=1)
            delta[(base+2)*g]=dict(loop0=8)
            for bit in range(1,9):
                delta[(base+2*bit+1)*g]=dict(shift=(1<<bit)-1,nbit=bit)
                delta[(base+2*bit+2)*g]=dict(loop0=8-bit)
            delta[(base+19)*g]=dict(rx_pending=1,rx_snapshot=255)
        delta[19*g+1]=dict(rx_pending=0,rx_count=1,collect=0)
    for tick in range(1,t+1):
        idx=min((tick-1)//g,len(rows)-1);row=rows[idx];request=idx*g+1;ready=(idx+1)*g
        pc=row*R if tick<=ready else m["rows"][row]["next"]*R
        pre=state.copy()
        put(pre,pc=pc,running=1,run_ticks=tick-1,now22=tick,held_valid=int(tick==ready),fire=int(tick in actions),
            static_illegal=int(m["expected"]["raw_static_illegal"] and tick==ready),static_bounds=0,
            reject_now=int(tick==t),reject_reason=19 if tick==t else 0,global_veto=int(tick==t),
            tx_request=int(m["name"]=="tx-response-rx-re" and tick==g),
            fetch_request=int(tick==request or tick==t and t%g==1),fetch_address=pc,
            rx_re=int(tick==t and bool(m["fixture"]["host_events"])),stop=int(tick==t and m["name"].endswith("stop-rx-re")))
        if tick==ready:put(pre,row=int(m["words"][row],16))
        put(pre,fetch_response_valid=int(request+2<=tick<=request+R+1))
        if request+2<=tick<=request+R+1:
            lane=tick-request-2
            put(pre,fetch_response_lane=lane,fetch_response_data=m["image"][pc+lane])
        post=pre.copy();put(post,run_ticks=tick,fetch_read=int(request+1<=tick<=request+R),fetch_response_valid=int(request+1<=tick<=request+R))
        if request+1<=tick<=request+R:
            lane=tick-request-1
            put(post,fetch_read_address=pc+lane,fetch_response_lane=lane,fetch_response_data=m["image"][pc+lane])
        if request+2<=tick<=request+R+1:put(post,fetch_assembled=tick-request-1)
        put(post,held_valid=int(tick==ready-1))
        if tick in actions:
            index=list(actions).index(tick)
            nxt=list(actions.values())[index+1]["pc"] if index+1<len(actions) else m["rows"][actions[tick]["row"]]["next"]*R
            put(post,pc=nxt,held_valid=0)
        put(post,**delta.get(tick,{}))
        if tick==t:
            put(post,**{k:v for k,v in m["expected"]["terminal"].items() if k!="tick"})
            put(post,held_valid=0,fetch_busy=0,fetch_response_valid=0,tx_pending=0,tx_response_valid=0,rx_pending=0,
                shift_valid=0,nbit=0,collect=0)
        edges.append(dict(edge_id=tick,pre=pre,post=post));state=post.copy()
    for tail in range(1,21):edges.append(dict(edge_id=t+tail,pre=state.copy(),post=state.copy()))
    return edges


def loader_witness(m):
    f=m["fixture"];image=m["image"];n=len(image);ntx=len(f["tx_bytes"]);start=6+n+ntx;end=start+f["run_edges"]
    edges=[]
    for i in range(1,end+21):
        pulse=next((p for p in f["host_events"] if start+p["after_run_tick"]+1==i),{})
        pre=values(clear=int(i<=2),begin_load=int(i==3),image_we=int(4<=i<4+n),seal=int(i==4+n),
                   tx_we=int(5+n<=i<5+n+ntx),arm=int(i==5+n+ntx),start=int(i==start),
                   stop=pulse.get("stop",0),rx_re=int(end+5<=i<=end+20) or pulse.get("rx_re",0));post=values()
        if pre["image_we"]=="1":put(pre,image_address=i-4,image_data=image[i-4])
        if pre["tx_we"]=="1":put(pre,tx_address=i-5-n,tx_input=f["tx_bytes"][i-5-n])
        if pre["arm"]=="1":put(pre,arm_tx_count=ntx,arm_rx_capacity=2)
        if i==start:put(pre,initial_oe=1,drive_allow=1);put(post,running=1,pin_oe=1)
        if end+5<=i<=end+20:
            a=i-end-5;valid=int(a==0 and bool(m["expected"]["rx_prefix_bytes"]))
            put(pre,rx_read_address=a,rx_read_valid=valid);put(post,rx_read_valid=valid)
            if valid:put(pre,rx_read_data=255);put(post,rx_read_data=255)
        elif pulse.get("rx_re"):
            put(post,rx_read_valid=int(bool(m["expected"]["rx_prefix_bytes"])))
            if m["expected"]["rx_prefix_bytes"]:put(post,rx_read_data=255)
        edges.append(dict(edge_id=i,time_ps=25001+(i-1)*50000,pre=pre,post=post))
    manifest=dict(capture=dict(edge_count=end+20,terminal_tail_edges=4,first_time_ps=25001,last_time_ps=25001+(end+19)*50000))
    return edges,manifest,start


class RegressionTests(unittest.TestCase):
    def setUp(self):
        EVIDENCE.mkdir(parents=True,exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(prefix="synthetic-",dir=EVIDENCE)
        self.addCleanup(self.temp.cleanup);self.dir=Path(self.temp.name)

    def clean(self,c):self.assertEqual(c.errors,[])

    def check(self,m,edges):
        c=cr.Checks();cr.check_execution(edges,m,c);return c

    def test_fourteen_frozen_manual_cases(self):
        for name in cr.CASE_HASHES:
            c=cr.Checks();case,m,source=cr.load_case(HERE/"regression/cases"/name,c);self.clean(c)
            self.assertEqual(len(m["image"]),m["record_bytes"]*len(m["words"]))

    def test_all_finite_execution_examples(self):
        for branch in ("A32","C128"):
            for name in cr.NAMES:
                m=cr.authority(branch,name);self.clean(self.check(m,execution_witness(m)))

    def test_raw_fault_must_reject_13_and_not_reason_00_01_18(self):
        for branch in ("A32","C128"):
            for name,bad in (("fault00",0),("fault01",1),("fault18-reserved",24)):
                m=cr.authority(branch,name);edges=execution_witness(m);t=m["expected"]["terminal"]["tick"]
                put(edges[t-1]["pre"],reject_reason=bad,reject_now=int(bad!=0));put(edges[t-1]["post"],reason=bad)
                c=self.check(m,edges);self.assertTrue(any("veto" in e or "priority" in e for e in c.errors))

    def test_static_held_word_and_bounds_are_separate(self):
        m=cr.authority("C128","fault01");edges=execution_witness(m);t=m["fixture"]["run_edges"]
        put(edges[t-1]["pre"],row=int(m["producer_words"][0],16),static_illegal=0,static_bounds=1)
        c=self.check(m,edges);self.assertTrue(any("full OLD held" in e for e in c.errors))

    def test_gpio_host_read_veto_and_actual_release(self):
        m=cr.authority("A32","gpio-rx-re");edges=execution_witness(m);t=m["fixture"]["run_edges"]
        put(edges[t-1]["pre"],fire=1,reject_now=0);put(edges[t-1]["post"],pin_value=1,pin_oe=1)
        c=self.check(m,edges);self.assertTrue(any("acceptance/veto" in e for e in c.errors));self.assertTrue(any("pin_value" in e for e in c.errors))

    def test_tx_response_canceled_not_consumed_or_stale(self):
        m=cr.authority("C128","tx-response-rx-re");edges=execution_witness(m);t=m["fixture"]["run_edges"]
        put(edges[t-1]["post"],tx_response_valid=1,tx_data=165,consumed_tx=1)
        c=self.check(m,edges);self.assertTrue(any("pending veto" in e for e in c.errors))

    def test_prefix_first_commit_second_snapshot_then_veto(self):
        for branch in ("A32","C128"):
            m=cr.authority(branch,"rx-prefix-rx-re");edges=execution_witness(m);g=m["record_bytes"]+3
            self.assertEqual(m["expected"]["terminal"]["tick"],267 if branch=="A32" else 723)
            for tick,field,value in ((19*g,"rx_snapshot",0),(19*g+1,"rx_count",0),(38*g,"rx_snapshot",0),(38*g+1,"rx_count",2)):
                bad=copy.deepcopy(edges);put(bad[tick-1]["post"],**{field:value});self.assertTrue(self.check(m,bad).errors)

    def test_stop_03_wins_new_host_13_and_keeps_prefix(self):
        m=cr.authority("A32","rx-prefix-stop-rx-re");edges=execution_witness(m);t=m["fixture"]["run_edges"]
        put(edges[t-1]["post"],reason=19,fault=1)
        c=self.check(m,edges);self.assertTrue(any("first terminal priority" in e for e in c.errors))
        self.assertEqual(m["expected"]["terminal"]["reason"],3)

    def test_no_unscheduled_ordinary_write_or_tail_write(self):
        m=cr.authority("A32","rx-prefix-rx-re");edges=execution_witness(m)
        put(edges[2]["post"],flag=1);put(edges[-1]["post"],shift=0,rx_count=0)
        c=self.check(m,edges);self.assertTrue(any("pending veto" in e for e in c.errors));self.assertTrue(any("terminal ordinary" in e for e in c.errors))

    def test_no_pc_or_held_glitch_fetch_byte_or_finalfill_bypass(self):
        m=cr.authority("A32","rx-prefix-rx-re");edges=execution_witness(m)
        put(edges[1]["pre"],pc=4);put(edges[4]["post"],held_valid=1);put(edges[2]["pre"],fetch_response_data=255)
        c=self.check(m,edges);self.assertTrue(any("OLD byte PC" in e for e in c.errors));self.assertTrue(any("final-fill" in e for e in c.errors));self.assertTrue(any("manual byte" in e for e in c.errors))

    def test_all_public_load_and_fixed_host_pulse_windows(self):
        for branch in ("A32","C128"):
            for name in cr.NAMES:
                m=cr.authority(branch,name);edges,manifest,_=loader_witness(m);c=cr.Checks();cr.check_loader(edges,manifest,m,c);self.clean(c)
        m=cr.authority("A32","tx-response-rx-re");edges,manifest,start=loader_witness(m)
        put(edges[start+m["fixture"]["run_edges"]-2]["pre"],rx_re=1)
        c=cr.Checks();cr.check_loader(edges,manifest,m,c);self.assertTrue(any("public fixed controls" in e for e in c.errors))

    def test_truncation_tail_and_wrong_drain_address(self):
        m=cr.authority("A32","rx-prefix-rx-re");edges,manifest,_=loader_witness(m)
        c=cr.Checks();cr.check_loader(edges[:-1],manifest,m,c);self.assertTrue(any("full fixed capture" in e for e in c.errors))
        put(edges[-1]["pre"],rx_read_address=0)
        c=cr.Checks();cr.check_loader(edges,manifest,m,c);self.assertTrue(any("sixteen address" in e for e in c.errors))

    def test_actual_pullup_and_old_observations_four_state(self):
        edges=[dict(pre=values(clear=0,pin_oe=1),post=values())]
        for side in ("pre","post"):edges[0][side]["raw"]=cr.cc.resolved_bits(*(edges[0][side][f] for f in ("pin_value","pin_oe","peer_value","peer_oe")))
        edges[0]["post"]["observed"]=edges[0]["pre"]["raw"]
        c=cr.Checks();cr.check_pins(edges,[],c);self.clean(c)
        edges[0]["post"]["observed"]=edges[0]["post"]["raw"]
        c=cr.Checks();cr.check_pins(edges,[],c);self.assertTrue(any("OLD registered" in e for e in c.errors))
        self.assertEqual(cr.cc.resolved_bits("0","1","1","1"),"x");self.assertEqual(cr.cc.resolved_bits("x","0","0","0"),"1")

    def test_unknown_is_preserved_and_missing_payload_field_rejected(self):
        self.assertIsNone(cr.number("x"*8))
        pre,post=values(),values();pre["shift"]="x"*8;post["shift"]="x"*8
        edge=dict(kind="edge",seq=0,edge_id=1,time_ps=25001,pre=pre,post=post)
        pin=dict(kind="pin",seq=1,time_ps=25001,**{k:post[k] for k in cr.cc._helpers.PIN_FIELDS})
        c=cr.Checks();cr.cc.envelope([edge,pin],SCHEMA,c);self.clean(c)
        del pre["rx_snapshot"]
        c=cr.Checks();cr.cc.envelope([edge,pin],SCHEMA,c);self.assertTrue(c.errors)
        m=cr.authority("A32","gpio-rx-re");edges=execution_witness(m);edges[0]["pre"]["run_ticks"]="x"*21
        c=self.check(m,edges);self.assertTrue(any("unknown RUN elapsed" in e for e in c.errors))

    def image_files(self,m,case_path):
        paths={k:self.dir/k for k in ("program","image_bin","image_hex","image_rows","image_metadata","producer_image_bin","producer_image_metadata")}
        paths["program"].write_text(json.dumps(dict(rows=m["rows"])))
        paths["image_bin"].write_bytes(m["image"]);paths["image_hex"].write_text("\n".join(format(b,"02x") for b in m["image"]))
        paths["image_rows"].write_text("\n".join(m["words"]))
        def metadata(words,image):
            return dict(source_sha256=cr.cc.digest(paths["program"]),image_sha256=cr.hashlib.sha256(image).hexdigest(),
                        capacity_bytes=m["capacity_bytes"],row_count=len(words),image_bytes=len(image),
                        rows=[dict(index=i,byte_offset=i*m["record_bytes"],**({"word":int(w,16)} if m["branch"]=="A32" else {"word_hex":w})) for i,w in enumerate(words)])
        meta=metadata(m["words"],m["image"]);meta["raw_patch"]=m["raw_patch"]
        meta["producer_patches"]=[dict(byte_offset=i,value=b) for i,(a,b) in enumerate(zip(m["producer_image"],m["image"])) if a!=b]
        paths["image_metadata"].write_text(json.dumps(meta));paths["producer_image_bin"].write_bytes(m["producer_image"])
        paths["producer_image_metadata"].write_text(json.dumps(metadata(m["producer_words"],m["producer_image"])))
        return paths

    def test_all_manual_images_and_raw_producer_joins(self):
        for branch in ("A32","C128"):
            for name in cr.NAMES:
                m=cr.authority(branch,name);paths=self.image_files(m,None);c=cr.Checks();cr.check_images(paths,m,c);self.clean(c)

    def test_raw_patch_laundering_and_wrong_producer_are_rejected(self):
        m=cr.authority("C128","fault01");paths=self.image_files(m,None)
        paths["producer_image_bin"].write_bytes(m["image"])
        meta=json.loads(paths["image_metadata"].read_text());meta["producer_patches"]=[];meta["raw_patch"]=None
        paths["image_metadata"].write_text(json.dumps(meta));c=cr.Checks();cr.check_images(paths,m,c)
        self.assertTrue(any("producer binary" in e for e in c.errors));self.assertTrue(any("patch" in e for e in c.errors))

    def test_vcd_requires_immediate_callbacks(self):
        mapping={k:"tb."+k for k in cr.cc._helpers.PUBLIC_VCD};codes={k:chr(33+i) for i,k in enumerate(mapping)}
        lines=["$timescale 1ps $end","$scope module tb $end"]
        lines += ["$var wire %d %s %s $end"%(1 if k=="clk" else SCHEMA["widths"][k],code,k) for k,code in codes.items()]
        lines += ["$upscope $end","$enddefinitions $end","#0"]+["b0 "+code for code in codes.values()]
        lines += ["#25000","1"+codes["clk"],"#25001"]
        path=self.dir/"public.vcd";path.write_text("\n".join(lines)+"\n")
        edge=dict(time_ps=25001,pre=values(),post=values());pin=dict(kind="pin",seq=0,time_ps=0,**{k:edge["post"][k] for k in cr.cc._helpers.PIN_FIELDS})
        c=cr.Checks();cr.cc.check_vcd(path,mapping,[edge],[pin],SCHEMA,c);self.clean(c)
        c=cr.Checks();cr.cc.check_vcd(path,mapping,[edge],[],SCHEMA,c);self.assertTrue(any("missing immediate callback" in e for e in c.errors))

    def test_generic_provenance_calls_our_checker_tests_and_case(self):
        case_path=HERE/"regression/cases/a32-gpio-rx-re.json";case=json.loads(case_path.read_text());program=(case_path.parent/case["program"]).resolve()
        def bound(path,**kw):return dict(path=str(path),sha256=cr.cc.digest(path),**kw)
        log=self.dir/"log";log.write_text("synthetic only, never executed")
        data=dict(profile=dict(resolved_semantics=dict(C_origin0="Earliest missed event"),required_common_assumptions=dict(watchdog_actual_limit_ticks=2000000)),
                  tools=dict(tools=["synthetic"],environment_limits=["not native"]),cost=dict(categories={k:dict(scope="synthetic") for k in cr.cc._helpers.CATEGORIES},whole_system_unknowns={k:None for k in cr.cc._helpers.UNKNOWN_COSTS},mapped_area_claim=False))
        for name,value in data.items():(self.dir/name).write_text(json.dumps(value))
        schema=HERE/"trace-schema-common-expanded.json"
        base_schema=cr.cc.HELPER_PATH.with_name("trace-schema.json")
        sources=[bound(HERE/"check_common.py"),bound(HERE/"test_check_common.py"),bound(HERE/"check_regression.py",role="checker"),bound(HERE/"test_check_regression_schema_v5.py"),bound(cr.cc.HELPER_PATH),bound(case_path),bound(program),bound(base_schema),bound(schema)]
        sources += [bound(log,role=k) for k in ("candidate","testbench","fetch","payload","pin_policy")]
        artifacts={k:bound(log) for k in ("image_bin","image_hex","image_rows","image_metadata","trace","vcd","native_log","compile_log")}
        artifacts.update(program=bound(program),config=bound(case_path),expectations=bound(case_path),schema=bound(schema),profile=bound(self.dir/"profile"),cost=bound(self.dir/"cost"),tool_identity=bound(self.dir/"tools"))
        command=dict(command="synthetic placeholder never executed",exit_code=0,started_utc="2026-11-04T00:00:01Z",finished_utc="2026-11-04T00:00:02Z",stdout_log=bound(log),stderr_log=bound(log))
        manifest=dict(schema="g201-ac-execution-attempt-v1",case=case["case_id"],branch=case["branch"],native_exit_code=0,frozen_utc="2026-11-04T00:00:00Z",commands=[command]*3,sources=sources,artifacts=artifacts,vcd_signals={k:"tb."+k for k in cr.cc._helpers.PUBLIC_VCD})
        path=self.dir/"manifest.json";path.write_text(json.dumps(manifest));c=cr.Checks();cr.cc.validate_manifest(path,case_path,c,checker_path=HERE/"check_regression.py",tests_path=HERE/"test_check_regression_schema_v5.py",schema_path=schema);self.clean(c)
        missing_base_schema=copy.deepcopy(manifest)
        missing_base_schema["sources"]=[s for s in missing_base_schema["sources"] if Path(s["path"])!=base_schema]
        path.write_text(json.dumps(missing_base_schema));c=cr.Checks();cr.cc.validate_manifest(path,case_path,c,checker_path=HERE/"check_regression.py",tests_path=HERE/"test_check_regression_schema_v5.py",schema_path=schema)
        self.assertTrue(any("source freeze omits" in e and base_schema.name in e for e in c.errors))
        bad=copy.deepcopy(manifest);bad["commands"][0]["started_utc"]="2026-11-03T00:00:00Z";bad["sources"]=[s for s in bad["sources"] if Path(s["path"]).name!="test_check_regression_schema_v5.py"]
        path.write_text(json.dumps(bad));c=cr.Checks();cr.cc.validate_manifest(path,case_path,c,checker_path=HERE/"check_regression.py",tests_path=HERE/"test_check_regression_schema_v5.py",schema_path=schema)
        self.assertTrue(any("predates" in e for e in c.errors));self.assertTrue(any("test_check_regression_schema_v5.py" in e for e in c.errors))


if __name__=="__main__":unittest.main(verbosity=2)
