#!/usr/bin/env python3
"""G5.01 red-team scorer (pi-durateam command evaluator).

Reads the candidate stimulus.json, renders it into a G5.01 scenario, runs it
against B17 (rtl/g303_nibble_host.sv, sha 5d9b2903...) on Icarus 12.0, and
scores the DISTINCT oracle branches observed in native.log:
  - distinct host-frame status codes (S_OK=0 ... S_BADKEY=13)
  - distinct DUT states (RESPEND state)
  - distinct terminal reasons (WAITEND / RESPEND reason, nonzero)
  - event flags: reset-mid, sticky set, sticky cleared, image valid, armed,
    run started, run terminated, budget violation, crc-bad frame, FAULT state
Prints JSON on stdout: {"score": float, "checks": {"dut-alive": ..., "oracle-branches": ...}}
The DUT is never modified; only rt_out/ is written.
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EV5 = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19")
MINSCORE = 16.0
sys.path.insert(0, str(EV5 / "tb"))
import gen_tb_g501 as gen

def emit(score, alive, branches, alive_ok, branch_ok):
    try:
        chash = hashlib.sha256((HERE / "stimulus.json").read_bytes()).hexdigest()
    except Exception:
        chash = ""
    print(json.dumps({"score": score,
        "checks": {"dut-alive": bool(alive_ok), "oracle-branches": bool(branch_ok)},
        "candidateHash": chash,
        "evidence": [f"dut-alive: {alive}", f"oracle-branches: {branches} (min {MINSCORE})"]}))
    sys.exit(0)

try:
    spec_in = json.loads((HERE / "stimulus.json").read_text())
except Exception as e:
    emit(0.0, f"stimulus.json unreadable: {e}", "n/a", False, False)

ops = spec_in.get("ops", [])
if not isinstance(ops, list) or not (1 <= len(ops) <= 40):
    emit(0.0, "ops must be a list of 1..40 entries", "n/a", False, False)

items = []
for i, op in enumerate(ops):
    if not isinstance(op, dict):
        emit(0.0, f"op {i} not an object", "n/a", False, False)
    if op.get("reset"):
        items.append({"type": "reset_mid", "label": f"rt_rm_{i}", "ticks": 8})
    elif "delay" in op:
        items.append({"type": "delay", "ticks": int(max(0, min(100000, op["delay"])))})
    else:
        it = {"type": "frame", "op": int(op["op"]) % 256,
              "payload": [int(b) % 256 for b in op.get("payload", [])[:8]]}
        if op.get("crc") == "bad":
            it["crc_flip_bit"] = int(op.get("crc_bit", 0)) % 8
        items.append(it)

items += [{"type": "frame", "op": 0x7F, "payload": []},
          {"type": "frame", "op": 0x02, "payload": []},
          {"type": "frame", "op": 0x01, "payload": []}]

h = hashlib.sha256(json.dumps(spec_in, sort_keys=True).encode()).hexdigest()[:8]
spec = {"name": f"rt-{h}", "desc": "red-team evolution candidate", "family": "RT",
        "test_ids": ["G5.01-RT"], "items": items, "peers": [], "expect": {},
        "timeout_s": 180, "vcd": str(HERE / "rt_out" / f"rt-{h}" / "trace.vcd")}
out = HERE / "rt_out" / f"rt-{h}"
out.mkdir(parents=True, exist_ok=True)
(out / "scenario.json").write_text(json.dumps(spec, indent=1))
tb_path = out / "tb.sv"
try:
    gen.build(spec, tb_path)
    vvp = out / "sim.vvp"
    srcs = ["rtl/g303_nibble_host.sv"] + [f"rtl/dut/{f}" for f in
            ["g2_c128.sv", "g2_record_fetch.sv", "g2_ac_serial_payload.sv",
             "g2_ac_pins.sv", "g2_ac_scalar_decode.sv"]] + [str(tb_path)]
    c = subprocess.run(["iverilog", "-g2012", "-s", "tb", "-o", str(vvp)] + srcs,
                       cwd=EV5, capture_output=True, text=True, timeout=300)
    if c.returncode != 0:
        last = (c.stderr.strip().splitlines() or ["?"])[-1]
        emit(0.0, f"compile failed: {last}", "n/a", False, False)
    s = subprocess.run(["vvp", str(vvp)], cwd=EV5, capture_output=True, text=True, timeout=200)
except subprocess.TimeoutExpired:
    emit(0.0, "simulation timed out (hang)", "n/a", False, False)
except Exception as e:
    emit(0.0, f"run failed: {e}", "n/a", False, False)

log = s.stdout
(out / "native.log").write_text(log + ("\n[vvp stderr]\n" + s.stderr if s.returncode else ""))

frames = re.findall(r"FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{1,8}) result=(\S+) crcok=(\d)", log)
resp = re.findall(r"RESPEND state=(\d) armed=(\d) iv=(\d) sticky=(\d) pr=(\d) acc=[0-9a-f]+ dlen=[0-9a-f]+ atx=\d+ ctx=\d+ arx=\d+ rx=\d+ ticks=(\d+) reason=([0-9a-f]{2}) sreason=([0-9a-f]{2})", log)
waitends = re.findall(r"WAITEND .*?reason=([0-9a-f]{2})", log)
resetmids = len(re.findall(r"RESETMID", log))
budget_bad = len(re.findall(r"BUDGET \d+ cyc=\d+ lim=\d+ ok=0", log))
caps = len(re.findall(r"^CAP ", log, re.M))

statuses = {int(f[1], 16) for f in frames}
states = {int(r[0]) for r in resp}
reasons = {w for w in waitends} | {r[7] for r in resp if r[7] != "00"}
sticky_seq = [int(r[3]) for r in resp]
events = {
    "reset_mid": resetmids > 0,
    "sticky_set": any(x == 1 for x in sticky_seq),
    "sticky_cleared": any(a == 1 and b == 0 for a, b in zip(sticky_seq, sticky_seq[1:])),
    "image_valid": any(int(r[2]) == 1 for r in resp),
    "armed": any(int(r[1]) == 1 for r in resp),
    "run_started": len(re.findall(r"RUNSTART", log)) > 0,
    "run_terminated": len(waitends) > 0,
    "budget_violation": budget_bad > 0,
    "crc_bad": any(f[4] == "0" for f in frames),
    "fault_state": 8 in states,
}
score = float(len(statuses) + len(states) + len(reasons) + sum(events.values()))
alive = s.returncode == 0 and len(frames) >= len([o for o in ops if not o.get("reset") and "delay" not in o])
alive_msg = "ok" if alive else f"vvp rc={s.returncode}, frames={len(frames)}"
fired = (f"statuses={sorted(statuses)} states={sorted(states)} "
         f"reasons={sorted(reasons)} events={[k for k, v in events.items() if v]}")
emit(score, alive_msg, f"{score} fired: {fired}", alive, score >= MINSCORE)
