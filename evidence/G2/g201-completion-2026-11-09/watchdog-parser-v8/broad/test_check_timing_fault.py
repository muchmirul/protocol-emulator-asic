"""Checker sensitivity only; no HDL execution or coverage."""
import copy
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("timing_fault_under_test", HERE/"check_timing_fault.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def bits(value,width):
    return format(value,"0%db"%width)


def sample(fields):
    widths = {"tick":21,"running":1,"done":1,"fault":1,"reason":8,"run_ticks":21,"rx_count":5,"consumed_tx":5,"pin_value":8,"pin_oe":8,"E":21,"D":21,"L":21,"due_valid":1,"limit_valid":1,"gate_wait_limit":19,"wait_reason":1,"held_valid":1,"reject_now":1,"reject_reason":8,"fire":1,"rx_pending":1,"tx_pending":1,"tx_response_valid":1,"fetch_busy":1,"fetch_response_valid":1,"global_veto":1}
    return {field:bits(value,widths[field]) for field,value in fields.items()}


class TimingFaultSensitivity(unittest.TestCase):
    def test_frozen_authorities_and_words(self):
        for name in checker.CASE_HASHES:
            checks=checker.Checks()
            case,manual=checker.load_authority(HERE/"common/cases"/name,checks)
            self.assertEqual(checks.errors,[])
            self.assertEqual(len(manual["image"]),len(case["manual_record_words_hex"])*manual["record_bytes"])

    def test_each_literal_timing_landmark_detects_single_corruption(self):
        for branch in ("a32","c128"):
            checks=checker.Checks()
            case,_=checker.load_authority(HERE/"common/cases"/(branch+"-timing-controls.json"),checks)
            ticks={landmark["tick"]:{"post":sample({k:v for k,v in landmark.items() if k not in ("tick","note")})} for landmark in case["expected"]["timing_landmarks"]}
            checker.check_landmarks(ticks,case,checks)
            self.assertEqual(checks.errors,[])
            for tick,edge in ticks.items():
                for field in edge["post"]:
                    wrong=copy.deepcopy(ticks)
                    wrong[tick]["post"][field]="x"*len(wrong[tick]["post"][field])
                    result=checker.Checks()
                    checker.check_landmarks(wrong,case,result)
                    self.assertTrue(result.errors,(branch,tick,field))

    def test_programmed_fault_uses_current_preedge_veto(self):
        for branch in ("a32","c128"):
            case,_=checker.load_authority(HERE/"common/cases"/(branch+"-programmed-fault.json"),checker.Checks())
            tick=case["expected"]["fault_landmark"]["tick"]
            evidence={tick:{"pre":sample(dict(held_valid=1,reject_now=1,reject_reason=24,fire=0,global_veto=1))}}
            good=checker.Checks();checker.check_landmarks(evidence,case,good)
            self.assertEqual(good.errors,[])
            wrong=copy.deepcopy(evidence);wrong[tick]["pre"]["reject_now"]="0"
            bad=checker.Checks();checker.check_landmarks(wrong,case,bad)
            self.assertTrue(bad.errors)

    def test_finite_execution_tracks_and_elapsed_sensitivity(self):
        schema=checker.json.loads((HERE.parent/"trace-schema.json").read_text())
        for branch in ("a32","c128"):
            for name in ("timing-controls","programmed-fault"):
                case,manual=checker.load_authority(HERE/"common/cases"/(branch+"-"+name+".json"),checker.Checks())
                g=manual["record_bytes"]+3
                terminal=case["expected"]["terminal"]
                arrivals=list(case["expected"]["actions"])
                if terminal["fault"]:
                    arrivals.append(dict(tick=terminal["tick"],row=1,pc=manual["record_bytes"]))
                requests={1 if i==0 else arrivals[i-1]["tick"]+1:action for i,action in enumerate(arrivals)}
                def blank():
                    result={k:bits(0,w) for k,w in schema["widths"].items()}
                    result.update(gate_wait_limit=bits(0,19),wait_reason=bits(0,1))
                    return result
                def setfields(target,fields):
                    for field,value in fields.items():
                        target[field]=bits(value,19 if field=="gate_wait_limit" else 1 if field=="wait_reason" else schema["widths"][field])
                ticks={t:dict(pre=blank(),post=blank()) for t in range(1,terminal["tick"]+1)}
                for t,edge in ticks.items():
                    target=next(action for request,action in reversed(list(requests.items())) if request<=t)
                    setfields(edge["pre"],dict(running=1,run_ticks=t-1,now22=t,pc=target["pc"],row=int(manual["words"][target["row"]],16)))
                    setfields(edge["post"],dict(running=int(t<terminal["tick"]),run_ticks=t,pc=target["pc"]))
                for request,action in requests.items():
                    setfields(ticks[request]["pre"],dict(fetch_request=1,fetch_address=action["pc"]))
                    for lane in range(manual["record_bytes"]):
                        byte=manual["image"][action["pc"]+lane]
                        setfields(ticks[request+lane+1]["post"],dict(fetch_read=1,fetch_read_address=action["pc"]+lane,fetch_response_valid=1,fetch_response_lane=lane,fetch_response_data=byte))
                        setfields(ticks[request+lane+2]["pre"],dict(fetch_response_valid=1,fetch_response_lane=lane,fetch_response_data=byte))
                        setfields(ticks[request+lane+2]["post"],dict(fetch_assembled=lane+1))
                    setfields(ticks[request+manual["record_bytes"]+1]["post"],dict(held_valid=1))
                    for t in range(request+manual["record_bytes"]+2,action["tick"]+1):
                        setfields(ticks[t]["pre"],dict(held_valid=1))
                    for t in range(request+manual["record_bytes"]+1,action["tick"]):
                        setfields(ticks[t]["post"],dict(held_valid=1))
                for i,action in enumerate(case["expected"]["actions"]):
                    setfields(ticks[action["tick"]]["pre"],dict(fire=1))
                    if i+1<len(arrivals):
                        setfields(ticks[action["tick"]]["post"],dict(pc=arrivals[i+1]["pc"]))
                if name=="timing-controls":
                    tracks={"E":[(0,0),(g,g),(10*g,10*g),(15*g,15*g)],"D":[(0,0),(2*g,6*g),(7*g,10*g)],"L":[(0,0),(11*g,18*g),(12*g,20*g)],"due_valid":[(0,0),(2*g,1),(6*g,0),(7*g,1),(10*g,0)],"limit_valid":[(0,0),(11*g,1),(14*g,0)],"pin_value":[(0,0),(10*g,1),(15*g,0)],"pin_oe":[(0,1),(15*g,0)]}
                    for t,edge in ticks.items():
                        for field,changes in tracks.items():
                            setfields(edge["post"],{field:next(v for when,v in reversed(changes) if when<=t)})
                        if t>=6*g:
                            setfields(edge["post"],dict(gate_wait_limit=2000 if t>=13*g else 1000))
                else:
                    for t,edge in ticks.items():
                        setfields(edge["post"],dict(pin_value=int(g<=t<terminal["tick"]),pin_oe=int(t<terminal["tick"])))
                    setfields(ticks[terminal["tick"]]["pre"],dict(reject_now=1,reject_reason=24,held_valid=1,global_veto=1))
                setfields(ticks[terminal["tick"]]["post"],{k:v for k,v in terminal.items() if k!="tick"})
                evidence=[]
                for t,edge in ticks.items():
                    edge["edge_id"]=t
                    evidence.append(edge)
                good=checker.Checks();checker.check_execution(evidence,case,manual,good)
                self.assertEqual(good.errors,[],(branch,name))
                wrong_pc=copy.deepcopy(evidence)
                wrong_pc[1]["post"]["pc"]=bits(255,8)
                pc_bad=checker.Checks();checker.check_execution(wrong_pc,case,manual,pc_bad)
                self.assertTrue(any("lifetime pc" in error for error in pc_bad.errors))
                evidence[-1]["post"]["run_ticks"]=bits(terminal["tick"]-1,21)
                bad=checker.Checks();checker.check_execution(evidence,case,manual,bad)
                self.assertTrue(bad.errors)

    def test_unknown_is_not_zero(self):
        checks=checker.Checks();checker.expect(checks,{"E":"x"*21},{"E":0},"unknown")
        self.assertTrue(checks.errors)
        self.assertIsNone(checker.number("x"*8))

    def test_terminal_tail_elapsed_cannot_advance(self):
        case,_=checker.load_authority(HERE/"common/cases/a32-timing-controls.json",checker.Checks())
        terminal=case["expected"]["terminal"]
        fields={k:v for k,v in terminal.items() if k!="tick"}
        fields.update(E=terminal["tick"],rx_pending=0,tx_pending=0,tx_response_valid=0,held_valid=0,fetch_busy=0,fetch_response_valid=0)
        evidence=[{"edge_id":200+i,"post":sample(fields)} for i in range(3)]
        ticks={terminal["tick"]:evidence[0]}
        good=checker.Checks();checker.check_terminal(evidence,ticks,case,good)
        self.assertEqual(good.errors,[])
        evidence[-1]["post"]["run_ticks"]=bits(terminal["tick"]+1,21)
        bad=checker.Checks();checker.check_terminal(evidence,ticks,case,bad)
        self.assertTrue(bad.errors)


if __name__=="__main__":
    unittest.main()
