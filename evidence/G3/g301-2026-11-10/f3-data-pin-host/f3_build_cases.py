#!/usr/bin/env python3
"""F3 case builder: generates all f3-*.json case files for matrix sections 4-8.

Timing model (calibrated 2026-11-11, f3-calib-row1/2/3-tick):
  row k (first-row-entry) fires at Now = T_k = 19 + 19*k.
  TB host_event with "at": A is sampled by the DUT at the posedge where Now = A+1
  (verified empirically: event at=38 lands one cycle after the row-1 fire at
  Now=38; the loop also exits on done before t reaches A when A >= the done
  tick).
  => to hit row k's fire cycle exactly, set at = T_k - 1 = 18 + 19*k.
"""
import json, os

F3 = os.path.dirname(os.path.abspath(__file__))
T0, T1, T2, T3 = 19, 38, 57, 76  # calibrated fire ticks (Now at fire posedge)

def scalar(op, nxt=0, alt=0, stamp=0, **kw):
    r = {"kind": "SCALAR", "op": op, "stamp": stamp, "next": nxt, "alt": alt}
    r.update(kw)
    return r

def byte(push_rx, lk, collect, drive_after, dir_, literal, nxt, alt, label=None):
    r = {"kind": "BYTE", "push_rx": push_rx, "load_kind": lk, "collect": collect,
         "drive_after": drive_after, "dir": dir_, "literal": literal,
         "next": nxt, "alt": alt}
    return r

def phase0(duration=2, drive_at=255, sample_at=255, pin=0, pin_cmd=0, gate=0,
           origin=0, sample_mode=0, stamp_gate=0, route_cmd=0):
    return {"duration": duration, "drive_at": drive_at, "sample_at": sample_at, "pin": pin,
            "pin_cmd": pin_cmd, "gate": gate, "origin": origin, "sample_mode": sample_mode,
            "stamp_gate": stamp_gate, "route_cmd": route_cmd}

def phase_row(rm1, nxt, alt, p0, p1, dir_=0, input_src=0, tail_cond=0, tail_invert=0,
              exit_pin=0, exit_cmd=0, label=None):
    return {"kind": "PHASE", "repeat_minus_one": rm1, "dir": dir_, "input_src": input_src,
            "tail_cond": tail_cond, "tail_invert": tail_invert, "exit_pin": exit_pin,
            "exit_cmd": exit_cmd, "phase0": p0, "phase1": p1, "next": nxt, "alt": alt}

CASES = {}

def add(name, rows, **kw):
    spec = {"name": name, "rows": rows}
    spec.update(kw)
    CASES[name] = spec

def add_raw(name, words, **kw):
    img = b"".join(w.to_bytes(16, "little") for w in words)
    spec = {"name": name, "image_bytes": list(img)}
    spec.update(kw)
    CASES[name] = spec

def shifts(n, src=0, dir_=0):
    out = []
    for i in range(n):
        out.append(scalar("SHIFT", nxt=0, alt=0, src=src, dir=dir_))
    return out

# ---------------- Section 4: data path (TX/RX) ----------------
# TX_REQ non-empty: byte consumed, shift loaded (MSB observed on route pin via DRIVE dir=0)
add("f3-txreq-nonempty",
    [scalar("LIMITABS", nxt=1, alt=1, tick=4000),
     scalar("ROUTE", nxt=2, alt=2, pin=0, mode=1, active=1),
     scalar("TX_REQ", nxt=3, alt=3),
     scalar("TX_LOAD", nxt=4, alt=4, collect=0),
     scalar("DRIVE", nxt=5, alt=5, dir=0),
     scalar("WAIT", nxt=6, alt=6, cond=2, invert=0, stable_ticks=0),
     scalar("END", nxt=6, alt=6, reason=1)],
    tx_count=1, tx_pattern=[0x80],
    initial_value=0x00, initial_oe=0x01, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 1})

add("f3-txreq-empty",
    [scalar("TX_REQ", nxt=0, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x16", "tx": 0})

add("f3-txload-collect0",
    [scalar("TX_REQ", nxt=1, alt=1),
     scalar("TX_LOAD", nxt=2, alt=2, collect=0),
     scalar("END", nxt=2, alt=2, reason=1)],
    tx_count=1, tx_pattern=[0xAB],
    expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 1})

add("f3-txload-collect1",
    [scalar("TX_REQ", nxt=1, alt=1),
     scalar("TX_LOAD", nxt=2, alt=2, collect=1),
     scalar("END", nxt=2, alt=2, reason=1)],
    tx_count=1, tx_pattern=[0xAB],
    expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 1})

# TX empty -> 0x16 (faults at TX_REQ of the TX_REQ/TX_LOAD pair)
add("f3-txload-empty",
    [scalar("TX_REQ", nxt=1, alt=1),
     scalar("TX_LOAD", nxt=2, alt=2, collect=0),
     scalar("END", nxt=2, alt=2, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x16", "tx": 0})

# TX_LOAD without a pending TX response -> raw_illegal 0x13 (extra datapoint)
add("f3-txload-no-req",
    [scalar("TX_LOAD", nxt=0, alt=0, collect=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    tx_count=1,
    expect={"done": 0, "fault": 1, "reason": "0x13", "tx": 0})

# RX_PUSH with space: LIT_LOAD(collect) + 8 zero shifts -> nbit=8, push, commit
add("f3-rxpush-space",
    [scalar("LIT_LOAD", nxt=1, alt=1, literal=0xFF, collect=1)] +
    [scalar("SHIFT", nxt=2+i, alt=2+i, src=0, dir=0) for i in range(8)] +
    [scalar("RX_PUSH", nxt=10, alt=10),
     scalar("END", nxt=10, alt=10, reason=1)],
    rx_read=1,
    expect={"done": 1, "fault": 0, "reason": "0x01", "rx": 1, "rxdata": [0x00]})

# 17th RX push -> 0x17 (RX full 16)
def od_phase():
    return phase_row(3, 0, 0,
        phase0(duration=1, sample_at=0, sample_mode=1),
        phase0(duration=1, sample_at=0, sample_mode=1))
# PHASE rows need concrete next/alt; build the loop image below with fixed indices
add("f3-rxpush-full-17th",
    [scalar("LSET", nxt=1, alt=1, which=0, value=16),
     scalar("LIT_LOAD", nxt=2, alt=2, literal=0xFF, collect=1),
     phase_row(3, 3, 3, phase0(duration=1, sample_at=0, sample_mode=1),
                              phase0(duration=1, sample_at=0, sample_mode=1)),
     scalar("RX_PUSH", nxt=4, alt=4),
     scalar("LOOP", nxt=5, alt=1, which=0),
     scalar("LIT_LOAD", nxt=6, alt=6, literal=0xFF, collect=1),
     phase_row(3, 7, 7, phase0(duration=1, sample_at=0, sample_mode=1),
                              phase0(duration=1, sample_at=0, sample_mode=1)),
     scalar("RX_PUSH", nxt=8, alt=8),
     scalar("END", nxt=8, alt=8, reason=1)],
    rx_capacity=16,
    expect={"done": 0, "fault": 1, "reason": "0x17", "rx": 16})

# DROP of a partial byte: 3 shifts, DROP, then a fresh byte must complete legally
add("f3-drop-partial",
    [scalar("LIT_LOAD", nxt=1, alt=1, literal=0x5A, collect=1),
     scalar("SHIFT", nxt=2, alt=2, src=0, dir=0),
     scalar("SHIFT", nxt=3, alt=3, src=0, dir=0),
     scalar("SHIFT", nxt=4, alt=4, src=0, dir=0),
     scalar("DROP", nxt=5, alt=5),
     scalar("LIT_LOAD", nxt=6, alt=6, literal=0xFF, collect=1)] +
    [scalar("SHIFT", nxt=7+i, alt=7+i, src=0, dir=0) for i in range(8)] +
    [scalar("RX_PUSH", nxt=15, alt=15),
     scalar("END", nxt=15, alt=15, reason=1)],
    rx_read=1,
    expect={"done": 1, "fault": 0, "reason": "0x01", "rx": 1, "rxdata": [0x00]})

# BYTE load_kind=1 (TX) 16-byte boundary: 16 TX bytes consumed exactly
add("f3-byte-tx-16",
    [scalar("LSET", nxt=1, alt=1, which=0, value=16),
     byte(0, 1, 0, 0, 0, 0, 2, 2),
     scalar("LOOP", nxt=3, alt=1, which=0),
     scalar("END", nxt=3, alt=3, reason=1)],
    tx_count=16,
    expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 16})

# 17th TX request -> 0x16
add("f3-byte-tx-17th",
    [scalar("LSET", nxt=1, alt=1, which=0, value=16),
     byte(0, 1, 0, 0, 0, 0, 2, 2),
     scalar("LOOP", nxt=4, alt=1, which=0),
     byte(0, 1, 0, 0, 0, 0, 4, 4),
     scalar("END", nxt=4, alt=4, reason=1)],
    tx_count=16,
    expect={"done": 0, "fault": 1, "reason": "0x16", "tx": 16})

# BYTE load_kind=2 (literal) in a 16-row (256-byte, full store) boundary image
nops14 = [scalar("NOP", nxt=i+1, alt=i) for i in range(14)]
add("f3-byte-lit-16row",
    nops14 + [byte(0, 2, 0, 0, 0, 0x55, 15, 15),
              scalar("END", nxt=15, alt=15, reason=1)],
    expect={"done": 1, "fault": 0, "reason": "0x01"})

# load_kind=0 (push_rx only) legal: push the collected byte
add("f3-byte-pushrx-legal",
    [scalar("LIT_LOAD", nxt=1, alt=1, literal=0xFF, collect=1)] +
    [scalar("SHIFT", nxt=2+i, alt=2+i, src=0, dir=0) for i in range(8)] +
    [byte(1, 0, 0, 0, 0, 0, 10, 10),
     scalar("END", nxt=10, alt=10, reason=1)],
    rx_read=1,
    expect={"done": 1, "fault": 0, "reason": "0x01", "rx": 1, "rxdata": [0x00]})

# load_kind=0 illegal combos -> assembler rejects
add("f3-byte-lk0-nopush-reject",
    [byte(0, 0, 0, 0, 0, 0, 1, 1), scalar("END", nxt=1, alt=1, reason=1)],
    assembler_reject=True)
add("f3-byte-lk0-collect-reject",
    [byte(1, 0, 1, 0, 0, 0, 1, 1), scalar("END", nxt=1, alt=1, reason=1)],
    assembler_reject=True)
add("f3-byte-lk0-drive-reject",
    [byte(1, 0, 0, 1, 0, 0, 1, 1), scalar("END", nxt=1, alt=1, reason=1)],
    assembler_reject=True)

# decode-level illegal BYTE rows via raw image bytes (assembler cannot express)
END_WORD = (1 << 120) | (1 << 116) | (0x15 << 111) | (1 << 90)
add_raw("f3-byte-nopush-raw13",
    [(2 << 124) | (1 << 120) | (1 << 116), END_WORD],
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": T0})
add_raw("f3-byte-lit-lk1-raw13",
    [(2 << 124) | (1 << 120) | (1 << 116) | (1 << 113) | (0x55 << 102), END_WORD],
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": T0})
add_raw("f3-byte-dir-nodrive-raw13",
    [(2 << 124) | (1 << 120) | (1 << 116) | (2 << 113) | (1 << 110), END_WORD],
    expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": T0})

# dir bit order: dir=0 drives bit 7 (MSB) first; dir=1 drives bit 0 (LSB) first
# (route mode 1 on pin0 continuously reflects the driven register)
for dir_, wait_inv, name in ((0, 0, "f3-byte-dir0-msb"), (1, 1, "f3-byte-dir1-lsb")):
    add(name,
        [scalar("LIMITABS", nxt=1, alt=1, tick=4000),
         scalar("ROUTE", nxt=2, alt=2, pin=0, mode=1, active=1),
         byte(0, 2, 0, 1, dir_, 0x80, 3, 3),
         scalar("WAIT", nxt=4, alt=4, cond=2, invert=wait_inv, stable_ticks=0),
         scalar("END", nxt=4, alt=4, reason=1)],
        initial_value=0x00, initial_oe=0x01, drive_allow=0xFF, open_drain=0x00,
        expect={"done": 1, "fault": 0, "reason": "0x01"})

# ---------------- Section 5: pins / routes / policy ----------------
def gpio_all(value):
    return [scalar("GPIO", nxt=2+i, alt=2+i, pin=i, value=value, oe=1) for i in range(8)]

add("f3-gpio-all-low",
    [scalar("LIMITABS", nxt=1, alt=1, tick=4000)] + gpio_all(0) +
    [scalar("CMASK", nxt=10, alt=10, mask=0xFF, value=0x00),
     scalar("WAIT", nxt=11, alt=11, cond=15, invert=0, stable_ticks=0),
     scalar("END", nxt=11, alt=11, reason=1)],
    initial_value=0x00, initial_oe=0x00, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 1, "fault": 0, "reason": "0x01"})

add("f3-gpio-all-high",
    [scalar("LIMITABS", nxt=1, alt=1, tick=4000)] + gpio_all(1) +
    [scalar("CMASK", nxt=10, alt=10, mask=0xFF, value=0xFF),
     scalar("WAIT", nxt=11, alt=11, cond=15, invert=0, stable_ticks=0),
     scalar("END", nxt=11, alt=11, reason=1)],
    initial_value=0x00, initial_oe=0x00, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 1, "fault": 0, "reason": "0x01"})

for p in range(8):
    c = 2 + p
    add(f"f3-gpio-release-p{p}",
        [scalar("LIMITABS", nxt=1, alt=1, tick=4000),
         scalar("GPIO", nxt=2, alt=2, pin=p, value=0, oe=1),
         scalar("WAIT", nxt=3, alt=3, cond=c, invert=1, stable_ticks=0),
         scalar("GPIO", nxt=4, alt=4, pin=p, value=0, oe=0),
         scalar("WAIT", nxt=5, alt=5, cond=c, invert=0, stable_ticks=0),
         scalar("END", nxt=5, alt=5, reason=1)],
        initial_value=0x00, initial_oe=0x00, drive_allow=0xFF, open_drain=0x00,
        expect={"done": 1, "fault": 0, "reason": "0x01"})

# ROUTE mode 1: route pin continuously reflects the driven register
add("f3-route-mode1-continuous",
    [scalar("LIMITABS", nxt=1, alt=1, tick=4000),
     scalar("ROUTE", nxt=2, alt=2, pin=0, mode=1, active=1),
     scalar("LIT_LOAD", nxt=3, alt=3, literal=0x80, collect=0),
     scalar("DRIVE", nxt=4, alt=4, dir=0),
     scalar("WAIT", nxt=5, alt=5, cond=2, invert=0, stable_ticks=0),
     scalar("LIT_LOAD", nxt=6, alt=6, literal=0x01, collect=0),
     scalar("DRIVE", nxt=7, alt=7, dir=0),
     scalar("WAIT", nxt=8, alt=8, cond=2, invert=1, stable_ticks=0),
     scalar("END", nxt=8, alt=8, reason=1)],
    initial_value=0x00, initial_oe=0x01, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 1, "fault": 0, "reason": "0x01"})

# ROUTE mode 2 (open-drain pin): driven=1 -> release, driven=0 -> Low
add("f3-route-mode2-od",
    [scalar("LIMITABS", nxt=1, alt=1, tick=4000),
     scalar("ROUTE", nxt=2, alt=2, pin=0, mode=2, active=1),
     scalar("LIT_LOAD", nxt=3, alt=3, literal=0x80, collect=0),
     scalar("DRIVE", nxt=4, alt=4, dir=0),
     scalar("WAIT", nxt=5, alt=5, cond=2, invert=0, stable_ticks=0),
     scalar("LIT_LOAD", nxt=6, alt=6, literal=0x01, collect=0),
     scalar("DRIVE", nxt=7, alt=7, dir=0),
     scalar("WAIT", nxt=8, alt=8, cond=2, invert=1, stable_ticks=0),
     scalar("END", nxt=8, alt=8, reason=1)],
    initial_value=0x00, initial_oe=0x01, drive_allow=0xFF, open_drain=0x01,
    expect={"done": 1, "fault": 0, "reason": "0x01"})

add("f3-route-mode3-reject",
    [scalar("ROUTE", nxt=1, alt=1, pin=0, mode=3, active=1),
     scalar("END", nxt=1, alt=1, reason=1)],
    assembler_reject=True)
add("f3-route-active-mode0-reject",
    [scalar("ROUTE", nxt=1, alt=1, pin=0, mode=0, active=1),
     scalar("END", nxt=1, alt=1, reason=1)],
    assembler_reject=True)

# pin policy 0x15: drive beyond drive_allow (SPI0 preset 0A/0B/0B/00)
add("f3-pinpolicy-beyond-allow-spi0",
    [scalar("GPIO", nxt=1, alt=1, pin=5, value=0, oe=1),
     scalar("END", nxt=1, alt=1, reason=1)],
    initial_value=0x0A, initial_oe=0x0B, drive_allow=0x0B, open_drain=0x00,
    expect={"done": 0, "fault": 1, "reason": "0x15"})

# pin policy 0x15: High drive on open-drain pin (I2C preset 00/02/03/03)
add("f3-pinpolicy-high-on-od-i2c",
    [scalar("GPIO", nxt=1, alt=1, pin=1, value=1, oe=1),
     scalar("END", nxt=1, alt=1, reason=1)],
    initial_value=0x00, initial_oe=0x02, drive_allow=0x03, open_drain=0x03,
    expect={"done": 0, "fault": 1, "reason": "0x15"})

# GPIO write to the active route pin deactivates the route
add("f3-route-gpio-deactivates",
    [scalar("LIMITABS", nxt=1, alt=1, tick=4000),
     scalar("ROUTE", nxt=2, alt=2, pin=0, mode=1, active=1),
     scalar("LIT_LOAD", nxt=3, alt=3, literal=0x80, collect=0),
     scalar("DRIVE", nxt=4, alt=4, dir=0),
     scalar("GPIO", nxt=5, alt=5, pin=0, value=0, oe=1),
     scalar("WAIT", nxt=6, alt=6, cond=2, invert=1, stable_ticks=0),
     scalar("END", nxt=6, alt=6, reason=1)],
    initial_value=0x00, initial_oe=0x01, drive_allow=0xFF, open_drain=0x00,
    expect={"done": 1, "fault": 0, "reason": "0x01"})

# PHASE route_cmd=3 -> phase_bad (assembler rejects route_cmd > 2)
add("f3-phase-routecmd3-reject",
    [phase_row(0, 1, 1,
         phase0(duration=2, route_cmd=3),
         phase0(duration=2, route_cmd=0)),
     scalar("END", nxt=1, alt=1, reason=1)],
    assembler_reject=True)

# ---------------- Section 6: configuration transitions (REQ-013) ----------------
add("f3-config-legal-9step",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    tx_count=1,
    expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 0, "rx": 0})

# begin_load while running: matrix says abort 0x03; RTL host_illegal -> expect 0x13
add("f3-config-beginload-midrun",
    [scalar("LIMITABS", nxt=1, alt=1, tick=5000),
     scalar("WAIT", nxt=1, alt=1, cond=0, invert=0, stable_ticks=0)],
    host_events=[{"at": 50, "action": "begin_load"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

add("f3-config-start-before-seal",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "start"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

add("f3-config-arm-before-seal",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "arm"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

add("f3-config-start-no-arm",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "seal"}, {"op": "start"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

# genuine start_policy_bad -> 0x15 (initial_oe bit outside drive_allow)
add("f3-config-start-policy-bad",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    initial_value=0x00, initial_oe=0x01, drive_allow=0x00, open_drain=0x00,
    expect={"done": 0, "fault": 1, "reason": "0x15"})

add("f3-config-txwe-after-seal",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "seal"}, {"op": "tx_we", "n": 1}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

add("f3-config-imagewe-after-seal",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 32},
                 {"op": "seal"}, {"op": "image_we", "n": 1}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

add("f3-config-dual-cmd",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "dual_image_tx"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

# host STOP while running -> 0x03 done=0 fault=0 (F3 bounded TB: common loop never
# terminates after a mid-run stop because t freezes)
add("f3-config-stop-midrun",
    [scalar("LIMITABS", nxt=1, alt=1, tick=5000),
     scalar("WAIT", nxt=1, alt=1, cond=0, invert=0, stable_ticks=0)],
    host_events=[{"at": 50, "action": "stop", "probe": 1}],
    f3tb={"bound": 100},
    expect={"done": 0, "fault": 0, "reason": "0x03",
            "probe": {"done": 0, "fault": 0, "reason": "0x03", "running": 0}})

# clear_execution mid-run: full reset, then a fresh legal run in the same TB
add("f3-config-clear-restart",
    [scalar("LSET", nxt=1, alt=1, which=0, value=4),
     scalar("NOP", nxt=2, alt=2),
     scalar("LOOP", nxt=3, alt=1, which=0),
     scalar("END", nxt=3, alt=3, reason=1)],
    host_events=[{"at": 30, "action": "clear", "probe": 1}],
    f3tb={"bound": 100,
          "post_script": [{"op": "begin_load"}, {"op": "image_we", "n": 64},
                          {"op": "seal"}, {"op": "arm"}, {"op": "start"}],
          "post_run": 1, "post_bound": 500},
    expect={"done": 1, "fault": 0, "reason": "0x01",
            "probe": {"done": 0, "fault": 0, "reason": "0x00", "running": 0}})

# begin_load after clean done: matrix says "0x03 marker"; RTL clears reason to 0
add("f3-config-beginload-after-done",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    f3tb={"bound": 100, "post_script": [{"op": "begin_load"}], "post_run": 0},
    expect={"done": 0, "fault": 0, "reason": "0x00"})

# ---------------- Section 7: simultaneous effects ----------------
# STOP + row fire same cycle (row 1 = FAULT 0x18 would fire at Now=38)
add("f3-simul-stop-fire",
    [scalar("NOP", nxt=1, alt=0),
     scalar("FAULT", nxt=0, alt=0, reason=0x18),
     scalar("END", nxt=2, alt=2, reason=1)],
    host_events=[{"at": T1 - 1, "action": "stop", "probe": 1}],
    f3tb={"bound": 100},
    expect={"done": 0, "fault": 0, "reason": "0x03",
            "probe": {"done": 0, "fault": 0, "reason": "0x03", "running": 0}})

# END (end_intent) + STOP same cycle: STOP precedes END in the chain -> 0x03, not done
add("f3-simul-end-stop",
    [scalar("NOP", nxt=1, alt=0),
     scalar("END", nxt=1, alt=1, reason=1)],
    host_events=[{"at": T1 - 1, "action": "stop", "probe": 1}],
    f3tb={"bound": 100},
    expect={"done": 0, "fault": 0, "reason": "0x03",
            "probe": {"done": 0, "fault": 0, "reason": "0x03", "running": 0}})

# clear_execution + fire: clear wins (global veto), full reset
add("f3-simul-clear-fire",
    [scalar("NOP", nxt=1, alt=0),
     scalar("FAULT", nxt=0, alt=0, reason=0x18),
     scalar("END", nxt=2, alt=2, reason=1)],
    host_events=[{"at": T1 - 1, "action": "clear", "probe": 1}],
    f3tb={"bound": 100},
    expect={"done": 0, "fault": 0, "reason": "0x00",
            "probe": {"done": 0, "fault": 0, "reason": "0x00", "running": 0}})

# reject (limit expiry) + fire of a legal row, same cycle: reject vetoes fire
add("f3-simul-reject-fire",
    [scalar("LIMITABS", nxt=1, alt=1, tick=T1),
     scalar("NOP", nxt=2, alt=2),
     scalar("END", nxt=2, alt=2, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x11", "ticks": T1})

add("f3-simul-reject-fire-control",
    [scalar("LIMITABS", nxt=1, alt=1, tick=100),
     scalar("NOP", nxt=2, alt=2),
     scalar("END", nxt=2, alt=2, reason=1)],
    expect={"done": 1, "fault": 0, "reason": "0x01"})

# WAIT success and limit expiry on the same tick: which wins? (RTL: reject wins)
add("f3-simul-wait-limit-same",
    [scalar("LIMITABS", nxt=1, alt=1, tick=T1),
     scalar("WAIT", nxt=2, alt=2, cond=1, invert=0, stable_ticks=0),
     scalar("END", nxt=2, alt=2, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x11"})

add("f3-simul-wait-limit-control",
    [scalar("LIMITABS", nxt=1, alt=1, tick=100),
     scalar("WAIT", nxt=2, alt=2, cond=1, invert=0, stable_ticks=0),
     scalar("END", nxt=2, alt=2, reason=1)],
    expect={"done": 1, "fault": 0, "reason": "0x01"})

# ...with WCFG busy_reason=1 -> 0x12 instead of 0x11 (WAIT row is row 2, fires T2=57)
add("f3-simul-wait-limit-busy-same",
    [scalar("WCFG", nxt=1, alt=1, busy_reason=1, gate_wait_limit=1),
     scalar("LIMITABS", nxt=2, alt=2, tick=T2),
     scalar("WAIT", nxt=3, alt=3, cond=1, invert=0, stable_ticks=0),
     scalar("END", nxt=3, alt=3, reason=1)],
    expect={"done": 0, "fault": 1, "reason": "0x12"})

# host command + row fire same cycle: begin_load at row-1 fire tick (Now=38)
# (any host command while running is host_illegal -> 0x13; fire vetoes)
add("f3-simul-hostcmd-fire",
    [scalar("NOP", nxt=1, alt=0),
     scalar("NOP", nxt=2, alt=1),
     scalar("END", nxt=2, alt=2, reason=1)],
    host_events=[{"at": T1 - 1, "action": "begin_load"}],
    expect={"done": 0, "fault": 1, "reason": "0x13"})

written = 0
for name, spec in CASES.items():
    with open(os.path.join(F3, name + ".json"), "w") as f:
        json.dump(spec, f, indent=1)
    written += 1
print(f"written {written} case files")
