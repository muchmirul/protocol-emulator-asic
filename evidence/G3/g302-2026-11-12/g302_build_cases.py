#!/usr/bin/env python3
"""G3.02 case builder: reset-safe storage + loader campaign (36 cases, 5 families).

DUT: g2_c128 #(.IMAGE_BYTES(256)) via common harness (host interface only).
Pinned codes (verified vs RTL + G3.01 evidence):
  host_illegal family (arm before seal, start before seal/arm, mid-run
  begin_load, illegal writes) -> 0x13;  start_bounds/static_bounds -> 0x14;
  pin policy (pre-RUN CFG) -> 0x15;  WAIT limit expiry -> 0x11;
  host STOP abort -> 0x03.
"""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__))

def scalar(op, nxt=0, alt=0, stamp=0, **kw):
    r = {"kind": "SCALAR", "op": op, "stamp": stamp, "next": nxt, "alt": alt}
    r.update(kw)
    return r

END1   = [scalar("END", nxt=0, alt=0, reason=1)]
NOP4   = [scalar("NOP", nxt=1, alt=1), scalar("NOP", nxt=2, alt=2),
          scalar("NOP", nxt=3, alt=3), scalar("END", nxt=3, alt=3, reason=1)]
NOP2   = [scalar("NOP", nxt=1, alt=1), scalar("END", nxt=1, alt=1, reason=1)]
NOP16  = [scalar("NOP", nxt=i+1, alt=i+1) for i in range(15)] + [scalar("END", nxt=15, alt=15, reason=1)]
TX4    = [scalar("NOP", nxt=1, alt=1), scalar("TX_REQ", nxt=2, alt=2),
          scalar("TX_LOAD", nxt=3, alt=3, collect=0),
          scalar("END", nxt=3, alt=3, reason=1)]
PART6  = [scalar("NOP", nxt=i+1, alt=i+1) for i in range(5)] + [scalar("END", nxt=5, alt=5, reason=1)]
PIN4   = [scalar("LIMITABS", nxt=1, alt=1, tick=500),
          scalar("WAIT", nxt=2, alt=2, cond=2, invert=1, stable_ticks=0),
          scalar("WAIT", nxt=3, alt=3, cond=3, invert=0, stable_ticks=0),
          scalar("END", nxt=3, alt=3, reason=1)]
PIN3   = [scalar("LIMITABS", nxt=1, alt=1, tick=500),
          scalar("WAIT", nxt=2, alt=2, cond=2, invert=1, stable_ticks=0),
          scalar("END", nxt=2, alt=2, reason=1)]

F = {}
def add(fam, name, **kw):
    spec = {"name": name}
    spec.update(kw)
    F.setdefault(fam, {})[name] = spec

def img(n, seed=0):
    return [(i + seed) & 0xFF for i in range(n)]

# ---------------- f1: legal full load (N = 16/64/256) ----------------
add("f1-legal-load", "g302-legal-1row", rows=END1,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 100})
add("f1-legal-load", "g302-legal-4row", rows=NOP4,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 150})
add("f1-legal-load", "g302-legal-16row", rows=NOP16,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 450})
add("f1-legal-load", "g302-legal-4row-tx", rows=TX4, tx_count=1, tx_pattern=[0x77],
    expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 1, "ticks_max": 150})

# ---------------- f2: length/address/entry limits ----------------
add("f2-length-limits", "g302-len-257th-byte", image_bytes=img(257, 1),
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 257}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-nonseq-addr", image_bytes=img(64, 2),
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 2},
                 {"op": "image_we_at", "addr": 5, "data": 0x55}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-write-after-full", image_bytes=img(256, 3),
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 256},
                 {"op": "image_we_at", "addr": 0, "data": 0xFF}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-imagewe-no-load", image_bytes=img(16, 4),
    host_script=[{"op": "clear"}, {"op": "image_we", "n": 1}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-seal-empty", image_bytes=img(16, 5),
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "seal"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-seal-nonboundary", image_bytes=img(40, 6),
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 40},
                 {"op": "seal"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-entry-beyond", rows=NOP4, entry_row=4,
    expect={"done": 0, "fault": 1, "reason": "0x14"})
add("f2-length-limits", "g302-len-entry-last-legal", rows=NOP4, entry_row=3,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 100})
add("f2-length-limits", "g302-len-entry-last15-legal", rows=NOP16, entry_row=15,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 100})
add("f2-length-limits", "g302-len-txwe-17th", rows=END1,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 16},
                 {"op": "tx_we", "n": 16}, {"op": "tx_we", "n": 1}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-arm-count-mismatch", rows=NOP2, tx_count=1,
    tx_pattern=[0x77], arm_tx_count=0,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "tx_we", "n": 1}, {"op": "seal"}, {"op": "arm"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f2-length-limits", "g302-len-arm-rxcap-17", rows=END1, rx_capacity=17,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 16},
                 {"op": "seal"}, {"op": "arm"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

# ---------------- f3: incomplete images cannot start ----------------
add("f3-incomplete-start", "g302-inc-start-before-seal", rows=NOP2,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "start"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f3-incomplete-start", "g302-inc-start-before-arm", rows=NOP2,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "seal"}, {"op": "start"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f3-incomplete-start", "g302-inc-arm-before-seal", rows=NOP2,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "arm"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f3-incomplete-start", "g302-inc-partial-seal-start", rows=PART6,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 64},
                 {"op": "seal"}, {"op": "arm"}, {"op": "start"}],
    expect={"done": 0, "fault": 1, "reason": "0x14"})
add("f3-incomplete-start", "g302-inc-imagewe-after-seal", rows=NOP2,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "seal"}, {"op": "image_we", "n": 1}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f3-incomplete-start", "g302-inc-txwe-after-seal", rows=NOP2,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "tx_we", "n": 1}, {"op": "seal"}, {"op": "tx_we", "n": 1}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f3-incomplete-start", "g302-inc-start-after-fault", rows=NOP2,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "arm"}, {"op": "start"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})
add("f3-incomplete-start", "g302-inc-beginload-recovery", rows=NOP4,
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "seal"}, {"op": "arm"}, {"op": "start"}],
    f3tb={"bound": 200, "post_run": 1, "post_bound": 500,
          "post_script": [{"op": "begin_load"}, {"op": "image_we", "n": 64},
                          {"op": "seal"}, {"op": "arm"}, {"op": "start"}]},
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})

# ---------------- f4: reset (clear_execution) validity ----------------
def f4(name, event, post, expect, **kw):
    spec = {"rows": NOP4,
            "host_events": [{"at": 50, "action": event, "probe": 1}],
            "f3tb": {"bound": 150, "post_run": 1 if post else 0, "post_bound": 500,
                     "post_script": post},
            "expect": expect}
    spec.update(kw)
    add("f4-reset-validity", name, **spec)

f4("g302-rst-clear-midrun", "clear", [{"op": "start"}],
   {"done": 0, "fault": 1, "reason": "0x13",
    "probe": {"done": 0, "fault": 0, "running": 0, "reason": "0x00"}})

f4("g302-rst-clear-midrun-reload", "clear",
   [{"op": "begin_load"}, {"op": "image_we", "n": 64}, {"op": "seal"},
    {"op": "arm"}, {"op": "start"}],
   expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200,
           "probe": {"done": 0, "fault": 0, "running": 0, "reason": "0x00"}})
f4("g302-rst-clear-midrun-partial", "clear",
   [{"op": "begin_load"}, {"op": "image_we", "n": 16}, {"op": "seal"},
    {"op": "arm"}, {"op": "start"}],
   expect={"done": 0, "fault": 1, "reason": "0x14",
           "probe": {"done": 0, "fault": 0, "running": 0, "reason": "0x00"}})
f4("g302-rst-beginload-midrun", "begin_load", [{"op": "start"}],
   expect={"done": 0, "fault": 1, "reason": "0x13",
           "probe": {"done": 0, "fault": 1, "running": 0, "reason": "0x13"}})
f4("g302-rst-beginload-midrun-clear-reload", "begin_load",
   [{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 64},
    {"op": "seal"}, {"op": "arm"}, {"op": "start"}],
   expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200})
f4("g302-rst-stop-midrun-0x03", "stop", [],
   expect={"done": 0, "fault": 0, "reason": "0x03",
           "probe": {"done": 0, "fault": 0, "running": 0, "reason": "0x03"}})

# ---------------- f5: pin usage vs contract ----------------
add("f5-pin-policy", "g302-pin-oe-beyond-allow", rows=END1,
    initial_value=0x00, initial_oe=0x01, drive_allow=0x00, open_drain=0x00,
    expect={"done": 0, "fault": 1, "reason": "0x15"})
add("f5-pin-policy", "g302-pin-value-beyond-allow", rows=END1,
    initial_value=0x80, initial_oe=0x80, drive_allow=0x7F, open_drain=0x00,
    expect={"done": 0, "fault": 1, "reason": "0x15"})
add("f5-pin-policy", "g302-pin-od-value-high", rows=END1,
    initial_value=0x01, initial_oe=0x01, drive_allow=0xFF, open_drain=0x01,
    expect={"done": 0, "fault": 1, "reason": "0x15"})
add("f5-pin-policy", "g302-pin-cfg-apply-runentry", rows=PIN4,
    initial_value=0x02, initial_oe=0x03, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 150})
add("f5-pin-policy", "g302-pin-cfg-released-runentry", rows=PIN4,
    initial_value=0x02, initial_oe=0x00, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 0, "fault": 1, "reason": "0x11", "ticks_max": 600})
add("f5-pin-policy", "g302-pin-od-apply-runentry", rows=PIN3,
    initial_value=0x00, initial_oe=0x01, drive_allow=0xFF, open_drain=0x01,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 150})

n = 0
for fam, cases in sorted(F.items()):
    os.makedirs(os.path.join(ROOT, fam), exist_ok=True)
    for name, spec in cases.items():
        p = os.path.join(ROOT, fam, name + ".json")
        json.dump(spec, open(p, "w"), indent=1)
        n += 1
print(f"wrote {n} cases in {len(F)} families")
