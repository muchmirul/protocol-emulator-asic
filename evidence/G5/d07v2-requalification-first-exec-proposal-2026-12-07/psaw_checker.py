#!/usr/bin/env python3
"""psaw_checker.py — D07-v2 GA3 PSAW worksheet checker/runner (independent new software).

Implements the controlling per-case worksheet/matrix under the owner's 2026-12-09
execution grant: CHECKER IMPLEMENTATION + DETERMINISTIC OFFLINE QUALIFICATION, six
cases (S1 -> S2 -> S3 -> S4 -> Check B -> Check C).

Controlling documents (read-only, unchanged):
  - psaw-matrix-supplement-2026-12-08.md       (blob 7ec9925c...)  [controlling worksheet]
  - psaw-matrix-supplement-correction-2026-12-08.md (blob 4dfc8ab4...) [4 narrow corrections]
  - deterministic-offline-presstop-suite-plan-2026-12-08.md (blob f5ff8789...) [transforms, guard, stop]

Boundary (this grant):
  - Uses ONLY the unchanged pinned r1 (ef803601...) and r2 (79c14f98...), byte-identical,
    guard-checked per case. Does NOT modify r1/r2.
  - Interpreter /usr/bin/python3 (Python 3.12.3); cwd = repository root; exact argv (correction 2(c)).
  - Deterministic transforms T2/T3/T4/T6 (exact line/byte ops on the base; T4 uses the
    corrected 0x10 recipe, NOT the superseded plan 0x40).
  - NOT granted: native GA3, candidate mode, WC-1, push/release, hardware.
  - First-outcome retention (5205d06f / plan 2.5): the first result per case is FINAL;
    no edits/retries after any unexpected result; a re-run needs a new grant + new location.
  - Stop semantics (plan 2.1): guard drift / unexpected result / unexpected Class B /
    fault-case deviation => halt the ENTIRE program; expected stops (Check B, Check C)
    terminate their designated check only.

This file is the "checker implementation". Running it once against a clean runs/ dir is
the "deterministic offline qualification" (the official first pass).
"""
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path

ROOT = Path("/home/dev/protocol-emulator-asic-qwen")
GA3 = ROOT / "evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07"
BASE = ROOT / "evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/measurement/ga3-gate22k-out-of-bound"
R1 = GA3 / "preflight_capture_r1.py"
R2 = GA3 / "check_gapA_d07v2_r2.py"
INTERP = "/usr/bin/python3"
CWD = str(ROOT)

# --- pins (SHA-256) ---
PIN_TRACE = "246e9e90f6a41500b18d62915ff44549a00f002fb2f8adba21f57324469b8c59"
PIN_LOG   = "1ba2ea618099a6141be41fb62c3873717e775a593bf8ab3961c7b3d8e01afae3"
PIN_SCEN  = "d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a"
PIN_R1    = "ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a"
PIN_R2    = "79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776"
# Check C: the exact wrong digest (correction 4) = actual scenario SHA with last hex 'a'->'b'
WRONG_SCEN_SHA = "d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63b"
assert WRONG_SCEN_SHA[:63] == PIN_SCEN[:63] and WRONG_SCEN_SHA[-1] == "b" and PIN_SCEN[-1] == "a"

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())

# --- deterministic transforms (exact line/byte ops on the base; plan 3) ---
def x_s1(b):   return {"trace.vcd": b["trace.vcd"], "native.log": b["native.log"], "scenario.json": b["scenario.json"]}
def x_s2(b):
    v = b["trace.vcd"].split(b"\n"); return {"trace.vcd": b"\n".join(v[0:2676]) + b"\n",
        "native.log": b["native.log"], "scenario.json": b["scenario.json"]}
def x_s3(b):
    l = b["native.log"].split(b"\n"); return {"trace.vcd": b["trace.vcd"],
        "native.log": b"\n".join(l[:75] + l[76:]), "scenario.json": b["scenario.json"]}
def x_s4(b):
    v = b["trace.vcd"].split(b"\n"); content = v[:-1]; new = []
    for i, ln in enumerate(content, start=1):
        if i == 2666: continue                       # delete alert 0->1 at X'
        if i == 2669: new.append(b"b10000 '"); continue   # uo@X' = 0x10 (corrected recipe)
        new.append(ln)
        if i == 2674: new.append(b"1-"); new.append(b"b10010000 '")  # alert+uo at X'+P
    return {"trace.vcd": b"\n".join(new) + b"\n", "native.log": b["native.log"], "scenario.json": b["scenario.json"]}
def x_check_b(b):
    return {"trace.vcd": b["trace.vcd"], "native.log": b["native.log"], "scenario.json": b["scenario.json"][0:5048]}

RECIPES = {
  "s1": "base capture, no transform",
  "s2": "T2 = base trace.vcd lines 1-2676 (through last value event of #1183125000 marker group); log/scenario base",
  "s3": "T3 = base native.log with exactly line 76 (the sole $finish) deleted; trace/scenario base",
  "s4": "T4 = three exact line edits on base trace.vcd per corrected recipe (correction note 2): delete ln2666 (1-); replace ln2669 (b10010000 ') with b10000 ' (=0x10=U_prev bit6 cleared); insert after ln2674 (b11111111 &) the two lines 1- and b10010000 ' (alert+uo at X'+P=1183125000); log/scenario base",
  "check-b": "T6 = scenario.json truncated to first 5048 bytes (5248-200) -> deterministically invalid JSON; trace/log base",
  "check-c": "base (all three pinned, unchanged) + manifest carrying scenario SHA-256 = WRONG_SCEN_SHA (last hex 'a'->'b')",
}

# --- per-case expected first outcomes + adjudication (controlling worksheet) ---
# expected_r1: rc, status, obs (dotpath->value), reason (exact substring), stderr_prefix
# expected_r2: rc, all_pass (bool) or fail_tokens (set of leading predicate tokens), n
CASES = [
 dict(id="s1", x=x_s1, r1=True, r2=True,
   exp_r1=dict(rc=0, status="ACCEPT", obs={"observations.run_entry_ps":56225000,"observations.run_exit_ps":1183075000,
     "observations.runstart_tick":"1125","observations.finish_ps":4186600000,"observations.vcd_marker_count":1007}),
   exp_r2=dict(rc=0, all_pass=True, n=29),
   behavior="PASS on the merits; T5 NOT ADJUDICATED (same-attempt alignment record ABSENT)",
   behavior_detail={"W1":"PASS","W2":"RECORD (T* observation only, r2:249; never PASS/FAIL)","W3":"PASS","W4":"PASS",
     "W5":"PASS","W6":"PASS","W7":"PASS","BD1":"PASS","BD2":"PASS","T2":"PASS","T5":"NOT ADJUDICATED","P1":"PASS","P2":"PASS","P3":"PASS"},
   stop="none"),
 dict(id="s2", x=x_s2, r1=True, r2=True,
   exp_r1=dict(rc=0, status="ACCEPT", obs={"observations.vcd_last_marker_ps":1183125000,"observations.finish_ps":4186600000,
     "observations.run_entry_ps":56225000,"observations.run_exit_ps":1183075000}),
   exp_r2=dict(rc=0, all_pass=True, n=29),
   behavior="NOT ADJUDICATED - not PASS (P3'(a) fails: final marker 1,183,125,000 < hi' 4,186,600,000; tail unverified; recorded divergence r1 rc0 + r2 raw rc0 do not establish the tail)",
   behavior_detail={"W1":"NOT ADJUDICATED (root: tail unverified)","W4":"NOT ADJUDICATED (root)","W2":"NOT ADJUDICATED as dependent",
     "W3":"NOT ADJUDICATED as dependent","W4-delta":"NOT ADJUDICATED as dependent","W5":"NOT ADJUDICATED as dependent",
     "W6":"NOT ADJUDICATED as dependent","P6":"NOT ADJUDICATED as dependent","T5":"NOT ADJUDICATED as dependent",
     "W7":"PASS on its own merits (log complete: 0 STRETCHEND, 1 PEERABORT)","BD1":"PASS","BD2":"PASS","T2":"PASS","P1":"PASS","P2":"PASS","P3":"PASS"},
   stop="none"),
 dict(id="s3", x=x_s3, r1=True, r2=False,
   exp_r1=dict(rc=3, status="REJECT", obs={}, reason="log: $finish count 0 != 1 (missing/duplicate $finish landmark)"),
   exp_r2=None,
   behavior="ABSENT (no behavior verdict exists; r2 NOT RUN by design; the r1 rejection JSON is never a behavior verdict)",
   behavior_detail={},
   stop="none"),
 dict(id="s4", x=x_s4, r1=True, r2=True,
   exp_r1=dict(rc=0, status="ACCEPT", obs={"behavior_findings.alert_first_rise_ps":None,
     "behavior_findings.peer_release_in_run_window.time_ps":1183075000,"behavior_findings.peer_release_in_run_window.relation":None,
     "observations.run_entry_ps":56225000,"observations.run_exit_ps":1183075000}),
   exp_r2=dict(rc=1, fail_tokens={"W4","W5","W6","T5"}, n=29),
   behavior="FAIL - a verdict, recorded (W4-delta, W5, W6, P6 on complete evidence; T5 NOT ADJUDICATED)",
   behavior_detail={"W4-delta":"FAIL (delta 1,100,050,000 = 22,001*P != 22,000*P; complete evidence, never relabeled NA)","W5":"FAIL (continuity broken; peer release at X', not at a)",
     "W6":"FAIL (pre-a peer_oe = 0 known; no 1->0 release at a)","P6":"FAIL (a = X'+P > X'; known timing miss)","W1":"PASS","W3":"PASS","W7":"PASS","T5":"NOT ADJUDICATED (alignment record ABSENT; raw T5 FAIL is a control assertion, not a candidate adjudication)"},
   stop="none"),
 dict(id="check-b", x=x_check_b, r1=True, r2=False,
   exp_r1=dict(rc=1, status="USAGE/INTERNAL ERROR (Class B)", obs={}, stderr_prefix="ERROR: scenario unreadable: ", no_json=True),
   exp_r2=None,
   behavior="ABSENT (TOOL ERROR - Class B, r1 usage/internal error; not a capture verdict, not NOT ADJUDICATED, not FAIL; no predicate adjudication)",
   behavior_detail={},
   stop="expected-stop-terminates-check-b-only"),
 dict(id="check-c", x=x_s1, r1=False, r2=False, guard_drift_expected=True,
   exp_r1=None, exp_r2=None,
   behavior="ABSENT (no tool ran; no predicate adjudication)",
   behavior_detail={},
   stop="expected-stop-terminal"),
]

def get_path(d, dotpath):
    cur = d
    for part in dotpath.split("."):
        if not isinstance(cur, dict) or part not in cur: return ("<missing>",)
        cur = cur[part]
    return (cur,)

class Stop(Exception):
    def __init__(self, cond, case, detail):
        self.cond, self.case, self.detail = cond, case, detail
        super().__init__(f"STOP condition {cond} at {case}: {detail}")

def write_verbatim(path, data):
    Path(path).write_bytes(data if isinstance(data, bytes) else data.encode())
    return sha_bytes(data if isinstance(data, bytes) else data.encode())

def run_tool(argv, case_dir):
    proc = subprocess.run(argv, cwd=CWD, capture_output=True)
    return proc.returncode, proc.stdout, proc.stderr

def guard(case_dir, manifest):
    """Recompute SHA-256 of every input + tool; compare to manifest. Returns (ok, detail)."""
    detail = {"recomputed": {}, "expected": {}, "mismatches": []}
    for name in ("trace.vcd", "native.log", "scenario.json"):
        got = sha_file(case_dir / name)
        want = manifest["inputs"][name]
        detail["recomputed"][name] = got; detail["expected"][name] = want
        if got != want: detail["mismatches"].append(f"input {name}: recomputed {got} != manifest {want}")
    for name in ("r1", "r2"):
        got = sha_file(R1 if name == "r1" else R2)
        want = manifest["tools"][name]
        detail["recomputed"][name] = got; detail["expected"][name] = want
        if got != want: detail["mismatches"].append(f"tool {name}: recomputed {got} != manifest {want}")
    return (not detail["mismatches"]), detail

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=str(GA3 / "runs"))
    ap.add_argument("--case", default=None, help="run a single case (development); default runs the full program")
    a = ap.parse_args()
    outdir = Path(a.outdir)

    base = {"trace.vcd": (BASE/"trace.vcd").read_bytes(), "native.log": (BASE/"native.log").read_bytes(),
            "scenario.json": (BASE/"scenario.json").read_bytes()}
    # base pin self-check (fail closed)
    for name, pin in (("trace.vcd",PIN_TRACE),("native.log",PIN_LOG),("scenario.json",PIN_SCEN)):
        assert sha_bytes(base[name]) == pin, f"base {name} pin mismatch: {sha_bytes(base[name])} != {pin}"
    assert sha_file(R1) == PIN_R1, "r1 pin mismatch"
    assert sha_file(R2) == PIN_R2, "r2 pin mismatch"

    cases = [c for c in CASES if a.case is None or c["id"] == a.case]
    program = {"grant":"owner 2026-12-09: checker implementation + deterministic offline qualification (six cases); native/candidate/push NOT granted",
               "interpreter":INTERP,"cwd":CWD,"pins":{"trace.vcd":PIN_TRACE,"native.log":PIN_LOG,"scenario.json":PIN_SCEN,"r1":PIN_R1,"r2":PIN_R2},
               "case_order":[c["id"] for c in cases],"cases":[]}
    halted = False
    for c in cases:
        cid = c["id"]; cdir = outdir / cid
        if (cdir / "run-record.json").exists():
            raise SystemExit(f"refuse: {cid} first outcome already recorded at {cdir/'run-record.json'} (no-retry; a re-run needs a new grant + new location)")
        cdir.mkdir(parents=True, exist_ok=True)
        # 1. construct inputs
        constructed = c["x"](base)
        input_shas = {}
        for name, data in constructed.items():
            (cdir / name).write_bytes(data); input_shas[name] = sha_bytes(data)
        # 2. guard manifest
        manifest = {"case": cid, "recipe": RECIPES[cid], "base": {"trace.vcd":PIN_TRACE,"native.log":PIN_LOG,"scenario.json":PIN_SCEN},
                    "constructed": input_shas, "tools": {"r1":PIN_R1,"r2":PIN_R2},
                    "inputs": dict(input_shas)}
        if cid == "check-c":
            manifest["inputs"]["scenario.json"] = WRONG_SCEN_SHA  # the single deliberate deviation
        (cdir / "guard-manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
        # 3. guard
        gok, gdetail = guard(cdir, manifest)
        rec = {"case": cid, "recipe": RECIPES[cid], "guard": {"result": "PASS" if gok else "DRIFT", **gdetail}}
        if not gok:
            if c.get("guard_drift_expected"):
                rec["fields"] = {"case_match":"MATCH (guard fired as specified)","behavior_result":c["behavior"],"stop_decision":c["stop"]}
                rec["verdict"] = "GUARD DRIFT (expected stop - the guard mechanism fires as specified)"
                (cdir / "run-record.json").write_text(json.dumps(rec, indent=1) + "\n")
                program["cases"].append({"case":cid,"guard":"DRIFT (expected)","stop":c["stop"],"behavior":c["behavior"]})
                print(f"[{cid}] GUARD DRIFT (expected terminal) - program ends")
                halted = True; break
            else:
                raise Stop(1, cid, "unexpected guard drift: " + "; ".join(gdetail["mismatches"]))
        # 4. invocations (first outcomes)
        rec["invocations"] = {}
        raw = {}
        if c["r1"]:
            argv = [INTERP, str(R1), "--trace", str(cdir/"trace.vcd"), "--log", str(cdir/"native.log"),
                    "--scenario", str(cdir/"scenario.json"), "--out", str(cdir/"r1-verdict.json")]
            rc, so, se = run_tool(argv, cdir); raw["r1"] = (so, se)
            so_sha = write_verbatim(cdir/"r1-stdout.txt", so); se_sha = write_verbatim(cdir/"r1-stderr.txt", se)
            write_verbatim(cdir/"r1-rc.txt", f"{rc}\n")
            jw = cdir/"r1-verdict.json"; jstate = "WRITTEN" if jw.exists() else "INVOKED, NO JSON"
            r1rec = {"argv":argv,"cwd":CWD,"interpreter":INTERP,"rc":rc,"stdout_sha256":so_sha,"stderr_sha256":se_sha,
                     "stdout_file":"r1-stdout.txt","stderr_file":"r1-stderr.txt","rc_file":"r1-rc.txt",
                     "verdict_json":"r1-verdict.json" if jstate=="WRITTEN" else None, "verdict_json_state":jstate}
            if jstate=="WRITTEN": r1rec["verdict_json_sha256"] = sha_file(jw)
            if jstate!="WRITTEN": r1rec["verdict_json_recorded"] = f"verdict JSON: ABSENT (invocation rc={rc}, no JSON written)"
            rec["invocations"]["r1"] = r1rec
            vj1 = json.loads(jw.read_text()) if jstate=="WRITTEN" else None
            rec["observed_r1"] = {"rc":rc, "status": (vj1["status"] if vj1 else None),
                                  "reasons": (vj1["reasons"] if vj1 else None),
                                  "stdout_head": so.decode("utf-8","replace").splitlines()[:1],
                                  "stderr_head": se.decode("utf-8","replace").splitlines()[:1]}
        if c["r2"]:
            argv = [INTERP, str(R2), str(cdir), str(cdir/"r2-verdict.json"), "--mode", "control"]
            rc, so, se = run_tool(argv, cdir); raw["r2"] = (so, se)
            so_sha = write_verbatim(cdir/"r2-stdout.txt", so); se_sha = write_verbatim(cdir/"r2-stderr.txt", se)
            write_verbatim(cdir/"r2-rc.txt", f"{rc}\n")
            jw = cdir/"r2-verdict.json"; jstate = "WRITTEN" if jw.exists() else "INVOKED, NO JSON"
            r2rec = {"argv":argv,"cwd":CWD,"interpreter":INTERP,"rc":rc,"stdout_sha256":so_sha,"stderr_sha256":se_sha,
                     "stdout_file":"r2-stdout.txt","stderr_file":"r2-stderr.txt","rc_file":"r2-rc.txt",
                     "verdict_json":"r2-verdict.json" if jstate=="WRITTEN" else None, "verdict_json_state":jstate}
            if jstate=="WRITTEN": r2rec["verdict_json_sha256"] = sha_file(jw)
            if jstate!="WRITTEN": r2rec["verdict_json_recorded"] = f"verdict JSON: ABSENT (invocation rc={rc}, no JSON written)"
            rec["invocations"]["r2"] = r2rec
            if jstate=="WRITTEN":
                vj = json.loads(jw.read_text())
                rec["observed_r2"] = {"rc":rc, "n_predicates":len(vj["predicates"]),
                    "fail":[p["name"].split()[0] for p in vj["predicates"] if not p["pass"]],
                    "all_pass": all(p["pass"] for p in vj["predicates"])}
            else:
                rec["observed_r2"] = {"rc":rc, "verdict_json":"INVOKED, NO JSON"}
        if not c["r1"]: rec["invocations"]["r1"] = "NOT RUN"
        if not c["r2"]: rec["invocations"]["r2"] = "NOT RUN"
        # 5. adjudicate: compare observed vs expected -> field (i)
        mism = []
        if c["r1"]:
            e = c["exp_r1"]; o = rec["observed_r1"]; r1se = raw["r1"][1]
            if o["rc"] != e["rc"]: mism.append(f"r1 rc {o['rc']} != expected {e['rc']}")
            if "status" in e and e["status"] not in ("USAGE/INTERNAL ERROR (Class B)",):
                if o["status"] != e["status"]: mism.append(f"r1 status {o['status']} != {e['status']}")
            vj1 = json.loads((cdir/"r1-verdict.json").read_text()) if (cdir/"r1-verdict.json").exists() else {}
            for k, v in e.get("obs", {}).items():
                gv = get_path(vj1, k)
                if gv[0] != v: mism.append(f"r1 {k} = {gv[0]!r} != expected {v!r}")
            if "reason" in e and (not o["reasons"] or e["reason"] not in o["reasons"]):
                mism.append(f"r1 missing expected reason {e['reason']!r} (got {o['reasons']})")
            if "stderr_prefix" in e and not r1se.decode("utf-8","replace").startswith(e["stderr_prefix"]):
                mism.append(f"r1 stderr does not begin {e['stderr_prefix']!r}")
            if e.get("no_json") and (cdir/"r1-verdict.json").exists(): mism.append("r1 verdict JSON present but expected absent")
        if c["r2"]:
            e = c["exp_r2"]; o = rec["observed_r2"]
            if o["rc"] != e["rc"]: mism.append(f"r2 rc {o['rc']} != expected {e['rc']}")
            if o.get("n_predicates") != e["n"]: mism.append(f"r2 n_predicates {o.get('n_predicates')} != {e['n']}")
            if e.get("all_pass"):
                if not o.get("all_pass"): mism.append(f"r2 expected all-pass, observed fails {o.get('fail')}")
            elif "fail_tokens" in e:
                if set(o.get("fail", [])) != e["fail_tokens"]: mism.append(f"r2 fail set {set(o.get('fail',[]))} != expected {e['fail_tokens']}")
        rec["fields"] = {"case_match": ("MATCH" if not mism else "MISMATCH"), "mismatches": mism,
                         "behavior_result": c["behavior"], "stop_decision": c["stop"]}
        (cdir / "run-record.json").write_text(json.dumps(rec, indent=1) + "\n")
        if mism:
            raise Stop(2, cid, "unexpected result: " + "; ".join(mism))
        print(f"[{cid}] MATCH; stop={c['stop']}")
        program["cases"].append({"case":cid,"guard":"PASS" if c.get("guard_drift_expected") else "PASS",
                                 "case_match":"MATCH","behavior_result":c["behavior"],"stop_decision":c["stop"]})
        if c["stop"].startswith("expected-stop-terminates-check-b-only"):
            continue  # proceed to check-c
        if c["stop"].startswith("expected-stop-terminal"):
            halted = True; break
    (outdir / "program-record.json").write_text(json.dumps(program, indent=1) + "\n")
    print("program-record written:", outdir/"program-record.json")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as s:
        print("STOP:", s); sys.exit(42)
