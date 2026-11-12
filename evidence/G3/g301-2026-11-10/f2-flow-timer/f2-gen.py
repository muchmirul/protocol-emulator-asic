#!/usr/bin/env python3
"""Generate all F2 (matrix sections 2+3) case JSON files.

Semantics pinned from RTL (g2_c128.sv, common/dut frozen copy):
- reject_now = !clear && (reject_reason != 0); a rejected START arms FAULT with reject reason.
- static_bounds: next OR alt row beyond loaded image -> 0x14; start_bounds (entry beyond image) -> 0x14.
- TABS/TEVT: D<=timer_target, due_valid<=1; illegal if target<=Now, target>=2M, or (TABS/TEVT with due already active).
- LIMITABS/LIMITEVT: L<=timer_target, limit_valid<=1; illegal if target<=Now or >=2M.
- WAIT: illegal if !limit_valid or due_valid; success: N=0 on first true, N>0 when wait_count>=N-1 (pin exact offset empirically).
- Limit expiry: running && Now>=L -> 0x12 if wait_busy_reason else 0x11. Due expiry: running && due_valid && Now>D -> 0x13.
- Gate: gate 0=none,1=pin Low,2=pin High,3=tail,4=!tail (tail = cond_value(tail_cond)^tail_invert);
  gate_expired: Now >= B + gate_wait_limit (B = phase entry origin).
- Row only eligible when !due_valid || (timer_bypass&&scalar) || Now==D.
- Row fetch = 19 ticks; first row held at Now=20 (run_ticks=19).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f2lib import *

CASES = {}
def case(name, rows, **kw):
    CASES[name] = {"name": name, **kw}
    if isinstance(rows, list) and rows and isinstance(rows[0], int):
        CASES[name]["image_bytes"] = rows
    elif isinstance(rows, list) and rows and isinstance(rows[0], dict):
        CASES[name]["rows"] = rows
    elif isinstance(rows, dict):
        CASES[name].update(rows)

def S(op, n, a, **kw):
    d = {"kind": "SCALAR", "op": op, "next": n, "alt": a}
    for k, v in kw.items():
        d[k] = v
    if "stamp" not in d:
        d["stamp"] = 0
    return d

def PH(n, a, gate=0, rm1=0, dur0=2, dur1=2, tail_cond=0, tail_invert=0, exit_pin=0, exit_cmd=0, pin=0):
    ph = lambda d: {"duration": d, "drive_at": 255, "sample_at": 255, "pin": pin,
                    "pin_cmd": 0, "gate": gate, "origin": 0, "sample_mode": 0, "stamp_gate": 0, "route_cmd": 0}
    return {"kind": "PHASE", "repeat_minus_one": rm1, "dir": 0, "input_src": 0,
            "tail_cond": tail_cond, "tail_invert": tail_invert, "exit_pin": exit_pin, "exit_cmd": exit_cmd,
            "phase0": ph(dur0), "phase1": ph(dur1), "next": n, "alt": a}

def BY(n, literal=0, **kw):
    d = {"kind": "BYTE", "push_rx": 0, "load_kind": 2, "collect": 0, "drive_after": 0, "dir": 0,
         "literal": literal, "next": n, "alt": n}
    d.update(kw)
    return d

# ---------- Section 2 ----------
case("f2-kp-ss", [S("NOP", 1, 0), S("END", 1, 1, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01"})
case("f2-kp-sp", [S("NOP", 1, 0), PH(2, 1), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})
case("f2-kp-sb", [S("NOP", 1, 0), BY(2, 0x5a), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01"})
case("f2-kp-ps", [PH(1, 0), S("END", 1, 1, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})
case("f2-kp-pb", [PH(1, 0, dur0=1, dur1=1), BY(2, 0x11), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})
case("f2-kp-bp", [BY(1, 0x22), PH(2, 1, dur0=1, dur1=1), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})

def branch_case(name, cond, invert):
    goes_alt = (cond == 1) == (invert == 0)
    case(name, [S("BRANCH", 2, 1, cond=cond, invert=invert),
                S("FAULT", 1, 1, reason=0x18), S("END", 2, 2, reason=1)],
         expect={"fault": 1 if goes_alt else 0, "done": 0 if goes_alt else 1,
                 "reason": "0x18" if goes_alt else "0x01"})
branch_case("f2-branch-true", 1, 0)
branch_case("f2-branch-false", 0, 0)
branch_case("f2-branch-true-inv", 0, 1)
branch_case("f2-branch-false-inv", 1, 1)

def loop_case(name, value):
    case(name, [S("LSET", 1, 0, which=0, value=value), S("NOP", 2, 1),
                S("LOOP", 3, 1, which=0), S("END", 3, 3, reason=1)],
         expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 1000})
loop_case("f2-loop-c16", 16)
loop_case("f2-loop-c2", 2)
loop_case("f2-loop-c1", 1)
case("f2-loop-c0", [S("NOP", 1, 0), S("LOOP", 1, 1, which=0)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})

def tail_case(name, cond, invert):
    goes_alt = (cond == 1) == (invert == 0)
    case(name, [PH(1, 2, tail_cond=cond, tail_invert=invert),
                S("END", 1, 1, reason=1), S("FAULT", 2, 2, reason=0x18)],
         expect={"done": 0 if goes_alt else 1, "fault": 1 if goes_alt else 0,
                 "reason": "0x18" if goes_alt else "0x01", "ticks_max": 300})
tail_case("f2-tail-true", 1, 0)
tail_case("f2-tail-false", 0, 0)
tail_case("f2-tail-true-inv", 0, 1)
tail_case("f2-tail-false-inv", 1, 1)

case("f2-exit-cmd", [PH(1, 0, exit_pin=0, exit_cmd=1),
                     S("LIMITABS", 2, 1, tick=500),
                     S("WAIT", 3, 2, cond=2, invert=1, stable_ticks=0),
                     S("END", 3, 3, reason=1)],
     drive_allow=0x01,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})

case("f2-succ-out", img(sc("NOP", 5, 0)),
     expect={"done": 0, "fault": 1, "reason": "0x14"})
case("f2-start-out", [S("NOP", 1, 0), S("END", 1, 1, reason=1)], entry_row=5,
     expect={"done": 0, "fault": 1, "reason": "0x14"})

# ---------- Section 3 ----------
case("f2-tabs-past", [S("TABS", 1, 0, tick=1), S("END", 1, 1, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-tabs-due-expiry", [S("TABS", 1, 0, tick=35), S("NOP", 2, 1), S("NOP", 3, 2), S("END", 3, 3, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks_max": 80})
case("f2-tabs-schedule", [S("TABS", 1, 0, tick=60), S("NOP", 2, 1), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 120})
case("f2-tabs-due-active", [S("TABS", 1, 0, tick=100), S("TABS", 2, 1, tick=200), S("END", 2, 2, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-tevt-off0", [S("NOP", 1, 0, stamp=1), S("TEVT", 2, 1, offset=0), S("NOP", 3, 2), S("END", 3, 3, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-tevt-off25", [S("NOP", 1, 0, stamp=1), S("TEVT", 2, 1, offset=25), S("NOP", 3, 2), S("NOP", 4, 3), S("END", 4, 4, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks_max": 200})
case("f2-tevt-off65535", [S("NOP", 1, 0, stamp=1), S("TEVT", 2, 1, offset=65535), S("END", 2, 2, reason=1)],
     ticks_bound=66000,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 66000})
case("f2-limitevt-wait-0x11", [S("NOP", 1, 0, stamp=1), S("LIMITEVT", 2, 1, offset=30),
                               S("WAIT", 2, 2, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks_max": 300})
case("f2-limitevt-wait-0x12", [S("NOP", 1, 0, stamp=1), S("WCFG", 2, 1, busy_reason=1, gate_wait_limit=1),
                               S("LIMITEVT", 3, 2, offset=45),
                               S("WAIT", 3, 3, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x12", "ticks_max": 300})
case("f2-limitabs-wait-0x11", [S("LIMITABS", 1, 0, tick=60), S("WAIT", 1, 1, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks_max": 200})
case("f2-tclear-due", [S("TABS", 1, 0, tick=60), S("TCLEAR", 2, 1, clear_due=1, clear_limit=0),
                       S("NOP", 3, 2), S("END", 3, 3, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01"})
case("f2-tclear-limit", [S("LIMITABS", 1, 0, tick=100), S("TCLEAR", 2, 1, clear_due=0, clear_limit=1),
                         S("WAIT", 2, 2, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-tclear-both", [S("TABS", 1, 0, tick=100), S("LIMITABS", 2, 1, tick=200),
                        S("TCLEAR", 3, 2, clear_due=1, clear_limit=1),
                        S("WAIT", 3, 3, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-tclear-arg0", [S("TCLEAR", 1, 0)], assembler_reject=True)
case("f2-wait-n0", [S("LIMITABS", 1, 0, tick=500), S("WAIT", 2, 1, cond=1, invert=0, stable_ticks=0), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 100})
case("f2-wait-n1", [S("LIMITABS", 1, 0, tick=500), S("WAIT", 2, 1, cond=1, invert=0, stable_ticks=1), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 100})
case("f2-wait-n2", [S("LIMITABS", 1, 0, tick=500), S("WAIT", 2, 1, cond=1, invert=0, stable_ticks=2), S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 100})
case("f2-wait-obs", [S("LIMITABS", 1, 0, tick=500), S("WAIT", 2, 1, cond=9, invert=0, stable_ticks=0), S("END", 2, 2, reason=1)],
     tb_events=[{"at": 45, "pin": 7, "value": 1, "oe": 1}],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})
case("f2-wait-nolimit", [S("WAIT", 0, 0, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-wait-activedue", [S("TABS", 1, 0, tick=500), S("WAIT", 1, 1, cond=0, invert=0, stable_ticks=0)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-gate-nolimit", [PH(1, 0, gate=1), S("END", 1, 1, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x13"})
case("f2-gate-ok", [S("WCFG", 1, 0, busy_reason=0, gate_wait_limit=100), PH(2, 1, gate=1, dur0=10, dur1=10),
                    S("END", 2, 2, reason=1)],
     drive_allow=0x00,
     tb_events=[{"at": 44, "pin": 0, "value": 0, "oe": 1, "until": 200}],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 150})
case("f2-gate-expire-0x12", [S("WCFG", 1, 0, busy_reason=1, gate_wait_limit=1), PH(2, 1, gate=1),
                             S("END", 2, 2, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x12", "ticks_max": 200})
case("f2-gate-expire-0x11", [S("WCFG", 1, 0, busy_reason=0, gate_wait_limit=1), PH(2, 1, gate=1),
                             S("END", 2, 2, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks_max": 200})
case("f2-gate-high-ok", [S("WCFG", 1, 0, busy_reason=0, gate_wait_limit=200), PH(2, 1, gate=2),
                         S("END", 2, 2, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})
case("f2-gate-tail", [S("WCFG", 1, 0, busy_reason=0, gate_wait_limit=200),
                      PH(3, 2, gate=3, tail_cond=1),
                      S("FAULT", 2, 2, reason=0x18), S("END", 3, 3, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x18", "ticks_max": 400})
case("f2-gate-notail", [S("WCFG", 1, 0, busy_reason=0, gate_wait_limit=200),
                        PH(2, 3, gate=4, tail_cond=0),
                        S("END", 2, 2, reason=1), S("FAULT", 3, 3, reason=0x18)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 400})
case("f2-gate-tail-neg-0x12", [S("WCFG", 1, 0, busy_reason=1, gate_wait_limit=1),
                               PH(2, 2, gate=3, tail_cond=0), S("END", 2, 2, reason=1)],
     expect={"done": 0, "fault": 1, "reason": "0x12", "ticks_max": 200})
case("f2-watchdog-2m", [S("NOP", 0, 0)], ticks_bound=2100000,
     expect={"done": 0, "fault": 1, "reason": "0x10", "ticks_max": 2000010})
# section 9 open item: WAIT success vs limit expiry same tick
# section 9 open item: WAIT success vs limit expiry same tick (L = first-true tick of WAIT)
case("f2-simul-same", [S("LIMITABS", 1, 0, tick=38), S("WAIT", 2, 1, cond=1, invert=0, stable_ticks=0),
                       S("END", 2, 2, reason=1)],
     expect={"fault": 1, "reason": "0x11", "ticks_max": 100})
# limit set beyond the success tick: expiry still faults the run at Now>=L (limit must be cleared)
case("f2-simul-later", [S("LIMITABS", 1, 0, tick=45), S("WAIT", 2, 1, cond=1, invert=0, stable_ticks=0),
                        S("TCLEAR", 3, 2, clear_due=0, clear_limit=1), S("END", 3, 3, reason=1)],
     expect={"fault": 1, "reason": "0x11", "ticks_max": 100})
# legal pattern: limit cleared after WAIT success -> clean done
case("f2-wait-legal-pattern", [S("LIMITABS", 1, 0, tick=500), S("WAIT", 2, 1, cond=1, invert=0, stable_ticks=0),
                               S("TCLEAR", 3, 2, clear_due=0, clear_limit=1), S("END", 3, 3, reason=1)],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 150})

out = os.path.dirname(os.path.abspath(__file__))
for name, spec in sorted(CASES.items()):
    json.dump(spec, open(os.path.join(out, name + ".json"), "w"), indent=1)
print(f"generated {len(CASES)} cases")
