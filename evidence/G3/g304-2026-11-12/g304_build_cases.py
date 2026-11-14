#!/usr/bin/env python3
"""G3.04 case builder: pin, timer, buffer and gate-boundary campaign (36 cases, 4 families).

DUT: g2_c128 #(.IMAGE_BYTES(256)) via common harness (host interface only).
Pinned semantics (verified vs RTL this session, see results doc):
  fault/stop/clear -> ALL pins released (requested_oe = running ? goe : 0),
    pin+route registers held; RUN entry applies value/oe/allow/od atomically;
    pre-RUN policy (od|oe|value)&~allow or value&od -> 0x15, pins never driven;
    runtime policy veto never reaches the pad.
  TABS tick<=Now -> 0x13 at fire; tick=Now+1 -> due expires before successor fetch;
    successor may fire exactly at Now==D. WAIT N is 14-bit (0..16383); N=0 poll,
    N>0 success N ticks after first true; WAIT needs limit, no active due.
  LIMITABS deadline is run-wide until TCLEAR: limit at WAIT-success tick -> 0x11
    same tick (fault wins); limit one tick later -> WAIT retires, run faults next
    tick on the residual limit (off-by-one pinned by fault tick).
  gate_wait_limit==duration: recognition on last tick (B+gwl-1) succeeds,
    recognition at/after B+gwl -> 0x11; gwl>duration and gate missed ->
    phase_missed 0x13 at B+duration+1.
  TX: req on empty -> 0x16; TX_LOAD w/o TX_REQ -> 0x13. RX: push when full -> 0x17;
    RX_PUSH needs shift_valid && collect && nbit==8 else 0x13; rx_read off-RUN,
    nondestructive, NO_DATA when zero available.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f2lib

ROOT = os.path.dirname(os.path.abspath(__file__))

def sc(op, nxt, alt, **kw):
    return {"kind": "SCALAR", "op": op, "stamp": 0, "next": nxt, "alt": alt, **kw}

def phase(dur, gate=0, pin=0, pin_cmd=0, sample_at=255, sample_mode=0,
          drive_at=255, origin=0, stamp_gate=0, route_cmd=0):
    return {"duration": dur, "drive_at": drive_at, "sample_at": sample_at, "pin": pin,
            "pin_cmd": pin_cmd, "gate": gate, "origin": origin, "sample_mode": sample_mode,
            "stamp_gate": stamp_gate, "route_cmd": route_cmd}

def ph_row(nxt, alt, p0, p1, rm1=0, tail_cond=0, tail_invert=0, **kw):
    return {"kind": "PHASE", "repeat_minus_one": rm1, "dir": 0, "input_src": 0,
            "tail_cond": tail_cond, "tail_invert": tail_invert, "exit_pin": 0,
            "exit_cmd": 0, "phase0": p0, "phase1": p1, "next": nxt, "alt": alt}

# 8x 1-tick shift-0 phases (rm1=3 -> 2*(3+1)=8 phases): nbit 0 -> 8
def PH8(nxt, alt):
    return ph_row(nxt, alt, phase(1, sample_at=0, sample_mode=1), phase(1, sample_at=0, sample_mode=1), rm1=3)

def byte_tx(nxt):
    return {"kind": "BYTE", "push_rx": 0, "load_kind": 1, "collect": 0,
            "drive_after": 0, "dir": 0, "literal": 0, "next": nxt, "alt": nxt}

F = {}
def add(fam, name, **spec):
    spec = {"name": name, **spec}
    F.setdefault(fam, {})[name] = spec

# ============================ f-pin (9) ============================
add("f-pin", "g304-pn-reset-clear-released",
    rows=[sc("GPIO", 1, 1, pin=0, value=1, oe=1),
          sc("GPIO", 2, 2, pin=1, value=0, oe=1),
          sc("NOP", 3, 3),
          sc("END", 3, 3, reason=1)],
    initial_value=0, initial_oe=0, drive_allow=0xFF, open_drain=0,
    host_events=[{"at": 50, "action": "clear"}],
    ticks_bound=200,
    expect={"done": 0, "fault": 0, "reason": "0x00", "ticks_max": 60,
            "pin_pre": {"value": 0, "oe": 0, "raw": 255},
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

add("f-pin", "g304-pn-reset-route-cleared",
    rows=[sc("NOP", 1, 1),
          sc("ROUTE", 2, 2, pin=0, mode=1, active=1),
          sc("NOP", 3, 3),
          sc("NOP", 4, 4),
          sc("BRANCH", 5, 6, cond=2, invert=0),
          sc("FAULT", 5, 5, reason=0x18),
          sc("END", 6, 6, reason=1)],
    entry_row=1,
    initial_value=0, initial_oe=1, drive_allow=0xFF, open_drain=0,
    host_events=[{"at": 50, "action": "clear"}],
    ticks_bound=200,
    post_script=[{"op": "begin_load"}, {"op": "image_we", "n": 7}, {"op": "seal"},
                 {"op": "arm"},
                 {"op": "set_config", "value": 1, "oe": 1, "allow": 0xFF, "od": 0},
                 {"op": "set_entry", "row": 4}, {"op": "start"}],
    post_bound=500,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 57,
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

add("f-pin", "g304-pn-runentry-atomic",
    rows=[sc("NOP", 1, 1), sc("END", 1, 1, reason=1)],
    initial_value=0x5A, initial_oe=0xFF, drive_allow=0xFF, open_drain=0,
    probe=[{"at_rt": 0, "running": 1, "done": 0, "fault": 0,
            "pin_value": 0x5A, "pin_oe": 0xFF, "raw": 0x5A},
           {"at_rt": 1, "running": 1, "done": 0, "fault": 0,
            "pin_value": 0x5A, "pin_oe": 0xFF, "raw": 0x5A},
           {"at_rt": 20, "running": 1, "done": 0, "fault": 0,
            "pin_value": 0x5A, "pin_oe": 0xFF, "raw": 0x5A}],
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 57})

add("f-pin", "g304-pn-runentry-od",
    rows=[sc("NOP", 1, 1), sc("END", 1, 1, reason=1)],
    initial_value=0, initial_oe=1, drive_allow=0xFF, open_drain=1,
    probe=[{"at_rt": 0, "running": 1, "done": 0, "fault": 0,
            "pin_value": 0, "pin_oe": 1, "raw": 0xFE},
           {"at_rt": 20, "running": 1, "done": 0, "fault": 0,
            "pin_value": 0, "pin_oe": 1, "raw": 0xFE}],
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 57})

add("f-pin", "g304-pn-runentry-policy-0x15",
    rows=[sc("NOP", 1, 1), sc("END", 1, 1, reason=1)],
    initial_value=1, initial_oe=1, drive_allow=0, open_drain=0,
    expect={"done": 0, "fault": 1, "reason": "0x15", "ticks": 0,
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

add("f-pin", "g304-pn-runtime-veto-0x15",
    rows=[sc("NOP", 1, 1),
          sc("GPIO", 2, 2, pin=0, value=1, oe=1),
          sc("END", 2, 2, reason=1)],
    initial_value=0, initial_oe=1, drive_allow=0xFF, open_drain=1,
    probe=[{"at_rt": 38, "running": 1, "fault": 0,
            "pin_value": 0, "pin_oe": 1, "raw": 0xFE}],
    expect={"done": 0, "fault": 1, "reason": "0x15", "ticks": 38,
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

add("f-pin", "g304-pn-fault-mode1",
    rows=[sc("ROUTE", 1, 1, pin=0, mode=1, active=1),
          sc("LIT_LOAD", 2, 2, literal=0, collect=0),
          sc("DRIVE", 3, 3, dir=0),
          sc("FAULT", 3, 3, reason=0x18),
          sc("END", 4, 4, reason=1)],
    initial_value=0, initial_oe=1, drive_allow=0xFF, open_drain=0,
    probe=[{"at_rt": 57, "running": 1, "fault": 0,
            "pin_value": 0, "pin_oe": 1, "raw": 0xFE},
           {"at_rt": 76, "running": 1, "fault": 0,
            "pin_value": 0, "pin_oe": 1, "raw": 0xFE}],
    expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 76,
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

add("f-pin", "g304-pn-fault-mode2",
    rows=[sc("ROUTE", 1, 1, pin=0, mode=2, active=1),
          sc("LIT_LOAD", 2, 2, literal=0, collect=0),
          sc("DRIVE", 3, 3, dir=0),
          sc("LIT_LOAD", 4, 4, literal=0xFF, collect=0),
          sc("DRIVE", 5, 5, dir=0),
          sc("FAULT", 5, 5, reason=0x18),
          sc("END", 6, 6, reason=1)],
    initial_value=0, initial_oe=1, drive_allow=0xFF, open_drain=1,
    probe=[{"at_rt": 57, "running": 1, "fault": 0,
            "pin_value": 0, "pin_oe": 1, "raw": 0xFE},
           {"at_rt": 95, "running": 1, "fault": 0,
            "pin_value": 0, "pin_oe": 0, "raw": 0xFF},
           {"at_rt": 114, "running": 1, "fault": 0,
            "pin_value": 0, "pin_oe": 0, "raw": 0xFF}],
    expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 114,
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

add("f-pin", "g304-pn-fault-allpins",
    rows=[sc("GPIO", i + 1, i + 1, pin=i, value=(1 if i % 2 == 0 else 0), oe=1) for i in range(8)]
        + [sc("FAULT", 8, 8, reason=0x18),
           sc("END", 9, 9, reason=1)],
    initial_value=0, initial_oe=0, drive_allow=0xFF, open_drain=0,
    probe=[{"at_rt": 171, "running": 1, "fault": 0,
            "pin_value": 0xAA, "pin_oe": 0xFF, "raw": 0xAA}],
    expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 171,
            "pin_term": {"value": 0, "oe": 0, "raw": 255}})

# ============================ f-timer (11) ============================
def tabs_case(name, tick, **exp_kw):
    add("f-timer", name,
        rows=[sc("TABS", 1, 1, tick=tick),
              sc("NOP", 2, 2),
              sc("END", 2, 2, reason=1)],
        expect=exp_kw)

tabs_case("g304-tm-tabs-19-0x13", 19,
          done=0, fault=1, reason="0x13", ticks=19)
tabs_case("g304-tm-tabs-now-0x13", 20,
          done=0, fault=1, reason="0x13", ticks=19)
tabs_case("g304-tm-tabs-now1-0x13", 21,
          done=0, fault=1, reason="0x13", ticks=21)
tabs_case("g304-tm-tabs-fetch-ok", 39,
          done=1, fault=0, reason="0x01", ticks=76)

def wait_case(name, n, limit=20000, **exp_kw):
    add("f-timer", name,
        rows=[sc("LIMITABS", 1, 1, tick=limit),
              sc("LSET", 2, 2, which=0, value=1),
              sc("WAIT", 3, 3, cond=16, invert=0, stable_ticks=n),
              sc("END", 3, 3, reason=1)],
        expect=exp_kw)

wait_case("g304-tm-wait-n0", 0, done=1, fault=0, reason="0x01", ticks=95)
wait_case("g304-tm-wait-n1", 1, done=1, fault=0, reason="0x01", ticks=96)
add("f-timer", "g304-tm-wait-n16383",
    rows=[sc("LIMITABS", 1, 1, tick=20000),
          sc("LSET", 2, 2, which=0, value=1),
          sc("WAIT", 3, 3, cond=16, invert=0, stable_ticks=16383),
          sc("END", 3, 3, reason=1)],
    ticks_bound=17000,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 16478})

# raw WAIT row with stable_ticks field overflow into reserved scalar bits[89:0]
_w = f2lib.row_bytes(f2lib.K_SCALAR, 1, 1,
                     (0x14 << 111) | (1 << 90) | (1 << 89))   # WAIT cond=1 + reserved bit 89
_e = f2lib.row_bytes(f2lib.K_SCALAR, 0, 0, (0x15 << 111) | (1 << 90))  # END reason=1
add("f-timer", "g304-tm-wait-n-overflow-0x13",
    image_bytes=_w + _e,
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 19})

add("f-timer", "g304-tm-wait-n-65535-asmrej",
    rows=[sc("LIMITABS", 1, 1, tick=20000),
          sc("WAIT", 2, 2, cond=16, invert=0, stable_ticks=65535),
          sc("END", 2, 2, reason=1)],
    assembler_reject=True)

wait_case("g304-tm-limit-at-success-0x11", 0, limit=58,
          done=0, fault=1, reason="0x11", ticks=57)
wait_case("g304-tm-limit-after-success-0x11", 0, limit=59,
          done=0, fault=1, reason="0x11", ticks=58)

# ============================ f-gate (3) ============================
GATE_ROWS = [
    {"op": "wcfg"},  # placeholder, replaced per case
]
def gate_case(name, gwl, dur, tb_events=None, **exp_kw):
    rows = [sc("WCFG", 1, 1, busy_reason=0, gate_wait_limit=gwl),
            ph_row(2, 2, phase(dur, gate=1, pin=0), phase(dur, gate=0)),
            sc("END", 2, 2, reason=1)]
    spec = {"rows": rows, "expect": exp_kw}
    if tb_events:
        spec["tb_events"] = tb_events
    add("f-gate", name, **spec)

gate_case("g304-gt-wl-dur-rec-last", 50, 50,
          tb_events=[{"at": 87, "pin": 0, "value": 0, "oe": 1, "until": 250}],
          done=1, fault=0, reason="0x01", ticks=176)
gate_case("g304-gt-wl-dur-expire-0x11", 50, 50,
          done=0, fault=1, reason="0x11", ticks=88)
gate_case("g304-gt-wl-gt-dur-miss-0x13", 60, 50,
          done=0, fault=1, reason="0x13", ticks=89)

# ============================ f-buffer (13) ============================
add("f-buffer", "g304-bf-tx0-req-0x16",
    tx_count=0,
    rows=[sc("TX_REQ", 1, 1), sc("END", 1, 1, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x16", "ticks": 19, "tx": 0})

add("f-buffer", "g304-bf-tx1-ok",
    tx_count=1, tx_pattern=[0xA5],
    rows=[sc("TX_REQ", 1, 1),
          sc("TX_LOAD", 2, 2, collect=0),
          sc("END", 2, 2, reason=1)],
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 76, "tx": 1})

add("f-buffer", "g304-bf-tx1-2nd-req-0x16",
    tx_count=1, tx_pattern=[0xA5],
    rows=[sc("TX_REQ", 1, 1),
          sc("TX_LOAD", 2, 2, collect=0),
          sc("TX_REQ", 3, 3),
          sc("END", 3, 3, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x16", "ticks": 57, "tx": 1})

add("f-buffer", "g304-bf-tx16-loop-ok",
    tx_count=16, tx_pattern=list(range(16)),
    rows=[sc("LSET", 1, 1, which=0, value=16),
          byte_tx(2),
          sc("LOOP", 3, 1, which=0),
          sc("END", 3, 3, reason=1)],
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 1000, "tx": 16})

add("f-buffer", "g304-bf-tx17th-req-0x16",
    tx_count=16, tx_pattern=list(range(16)),
    rows=[sc("LSET", 1, 1, which=0, value=16),
          byte_tx(2),
          sc("LOOP", 3, 1, which=0),
          sc("TX_REQ", 4, 4),
          sc("END", 4, 4, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x16", "ticks_max": 700, "tx": 16})

add("f-buffer", "g304-bf-txload-no-req-0x13",
    rows=[sc("TX_LOAD", 1, 1, collect=0), sc("END", 1, 1, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 19, "tx": 0})

add("f-buffer", "g304-bf-rx1-ok",
    rx_capacity=1,
    rows=[sc("LIT_LOAD", 1, 1, literal=0xFF, collect=1),
          PH8(2, 2),
          sc("RX_PUSH", 3, 3),
          sc("END", 3, 3, reason=1)],
    rx_read=1,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 200,
            "rx": 1, "rxdata": [255]})

add("f-buffer", "g304-bf-rx16-loop-ok",
    rx_capacity=16,
    rows=[sc("LSET", 1, 1, which=0, value=16),
          sc("LIT_LOAD", 2, 2, literal=0xFF, collect=1),
          PH8(3, 3),
          sc("RX_PUSH", 4, 4),
          sc("LOOP", 5, 1, which=0),
          sc("END", 5, 5, reason=1)],
    rx_read=16,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 1500,
            "rx": 16, "rxdata": [255] * 16})

add("f-buffer", "g304-bf-rx17th-0x17",
    rx_capacity=16,
    rows=[sc("LSET", 1, 1, which=0, value=16),
          sc("LIT_LOAD", 2, 2, literal=0xFF, collect=1),
          PH8(3, 3),
          sc("RX_PUSH", 4, 4),
          sc("LOOP", 5, 1, which=0),
          sc("LIT_LOAD", 6, 6, literal=0xFF, collect=1),
          PH8(7, 7),
          sc("RX_PUSH", 8, 8),
          sc("END", 8, 8, reason=1)],
    rx_read=16,
    expect={"done": 0, "fault": 1, "reason": "0x17", "ticks_max": 1500,
            "rx": 16, "rxdata": [255] * 16})

add("f-buffer", "g304-bf-rx0-cap0-0x17",
    rx_capacity=0,
    rows=[sc("LIT_LOAD", 1, 1, literal=0xFF, collect=1),
          PH8(2, 2),
          sc("RX_PUSH", 3, 3),
          sc("END", 3, 3, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x17", "ticks_max": 200, "rx": 0})

add("f-buffer", "g304-bf-rxpush-nbit7-0x13",
    rows=[sc("LIT_LOAD", 1, 1, literal=0xFF, collect=1)]
        + [sc("SHIFT", i + 2, i + 2, src=1, dir=0) for i in range(7)]
        + [sc("RX_PUSH", 8, 8), sc("END", 8, 8, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks_max": 300, "rx": 0})

add("f-buffer", "g304-bf-rxpush-nocollect-0x13",
    rows=[sc("LIT_LOAD", 1, 1, literal=0xFF, collect=0)]
        + [sc("SHIFT", i + 2, i + 2, src=1, dir=0) for i in range(8)]
        + [sc("RX_PUSH", 9, 9), sc("END", 9, 9, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks_max": 300, "rx": 0})

add("f-buffer", "g304-bf-rxread-zero-nodata",
    rows=[sc("END", 0, 0, reason=1)],
    rx_read=2,
    expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 38, "rxdata": []})

n = 0
for fam, cases in sorted(F.items()):
    os.makedirs(os.path.join(ROOT, fam), exist_ok=True)
    for name, spec in cases.items():
        json.dump(spec, open(os.path.join(ROOT, fam, name + ".json"), "w"), indent=1)
        n += 1
print(f"wrote {n} cases in {len(F)} families: " +
      ", ".join(f"{k}={len(v)}" for k, v in sorted(F.items())))
