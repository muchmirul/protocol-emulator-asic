#!/usr/bin/env python3
"""G3.04 case generator: pin, timer, buffer and crossing-path unit tests.

Emits case JSONs (raw image_bytes via f2lib row encoding) into four family
dirs: pins/, timer/, gate/, buffer/. Timing model (pinned empirically vs
G3.01 calibrations f3-calib-rowN, f2-tabs-*, f2-gate-*, f3-gpio-all-high):

- Row i (no delay) held+effective at Now = 19+19*i; terminal (done/fault)
  run_ticks R = Now of the effect posedge.
- due expiry: fault at R = D+1. Due-delayed row: effective at max(H, D).
- limit expiry: fault at R = L. Gate expiry: fault at R = B+limit
  (B = PHASE row hold Now). phase_missed: fault at R = B+dur+1.
- WAIT N=0: success first true tick (>= H). N>0: success at H+N (cond
  continuously true). WAIT with active due -> 0x13 at H.
- TB tb_event at t=X: pin visible from Now = X+2 (observed_pins 1-stage).
- PINSTATE/probe pin fields: pin_value/pin_oe = DUT requested pads,
  raw = pullup-resolved pin (released pin reads 1).
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f2lib import (K_SCALAR, K_PHASE, K_BYTE, scalar_payload, phase_payload,
                   phase_word, byte_payload, row_bytes, img, sc, ph, by, OP)

OUT = os.path.dirname(os.path.abspath(__file__))

CASES = {}
def case(fam, name, rows, **kw):
    CASES[(fam, name)] = {"name": name, **kw}
    CASES[(fam, name)]["image_bytes"] = rows

def srow(op, n, a, stamp=0, **f):
    """Scalar row bytes with named operand fields (encoded per g2_ac_scalar_decode)."""
    arg = 0
    for k, v in f.items():
        if k == "tick":           arg |= v                      # TABS/TEVT/LIMITABS/LIMITEVT
        elif k == "cond":         arg |= (v & 0x1f)             # CMP/WAIT/BRANCH [4:0]
        elif k == "invert":       arg |= (v & 1) << 5
        elif k == "stable_ticks": arg |= (v & 0x3fff) << 6      # WAIT [19:6]
        elif k == "pin":          arg |= (v & 7)                # GPIO/ROUTE [2:0]
        elif k == "value":        arg |= (v & 1) << 3           # GPIO [3]
        elif k == "oe":           arg |= (v & 1) << 4           # GPIO [4]
        elif k == "mode":         arg |= (v & 3) << 3           # ROUTE [4:3]
        elif k == "active":       arg |= (v & 1) << 5           # ROUTE [5]
        elif k == "literal":      arg |= (v & 0xff)             # LIT_LOAD [7:0]
        elif k == "collect":      arg |= (v & 1) << 8           # LIT_LOAD [8]
        elif k == "dir":          arg |= (v & 1) << 4           # DRIVE/SHIFT [4]
        elif k == "bit":          arg |= (v & 0xf)              # SHIFT [3:0]
        elif k == "which":        arg |= (v & 1)                # LSET/LOOP [0]
        elif k == "value16":      arg |= (v & 0x1f) << 1        # LSET [5:1]
        elif k == "gate_wait_limit": arg |= (v & 0x7ffff) << 1  # WCFG [19:1]
        elif k == "busy_reason":  arg |= (v & 1)                # WCFG [0]
        elif k == "reason":       arg |= (v & 0xff)             # END/FAULT [7:0]
        else: raise ValueError(k)
    return row_bytes(K_SCALAR, n, a, scalar_payload(op, stamp, arg))

def PH(n, a, rm1=0, dur0=2, dur1=2, gate0=0, gate1=0, pin=0,
       sa0=255, sa1=255, sm0=0, sm1=0):
    p0 = phase_word(dur0, pin, 0, gate0, 0, sm0, 255, sa0, 0, 0)
    p1 = phase_word(dur1, pin, 0, gate1, 0, sm1, 255, sa1, 0, 0)
    return ph(n, a, rm1=rm1, p0=p0, p1=p1)

def shift_phase(n, a, nshift):
    # nshift = 2*(rm1+1), even; shifts bit 0 at sample_at=0 each iteration
    rm1 = nshift // 2 - 1
    return PH(n, a, rm1=rm1, dur0=1, dur1=1, sa0=0, sa1=0, sm0=1, sm1=1)

def BY(n, **kw):
    return by(n, **kw)

# ============================ PINS (9) ============================
# p01: RESET state: after clear (no start), all pins released, no residue,
#      pullup reads High, even though host ports carry a driven config.
case("pins", "p01-reset-released",
     img(srow("NOP", 1, 0), srow("END", 1, 1, reason=1)),
     initial_value=0xFF, initial_oe=0xFF, drive_allow=0xFF,
     host_script=[{"op": "clear"}, {"op": "begin_load"}, {"op": "image_we", "n": 2},
                  {"op": "seal"}, {"op": "set_config", "value": 0xFF, "oe": 0xFF, "allow": 0xFF},
                  {"op": "arm"}],
     ticks_bound=300,
     expect={"done": 0, "fault": 0,
             "pin_pre":  {"value": "0x00", "oe": "0x00", "raw": "0xFF"},
             "pin_term": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# p02/p03: RUN entry: initial config applied atomically (probes at rt=0 and rt=1)
case("pins", "p02-run-entry-rt0",
     img(srow("NOP", 1, 0), srow("END", 1, 1, reason=1)),
     initial_value=0x7E, initial_oe=0x7E, drive_allow=0xFF,
     probe=[{"at_rt": 0, "pin_value": "0x7E", "pin_oe": "0x7E", "raw": "0xFF"}],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 38})
case("pins", "p03-run-entry-rt1",
     img(srow("NOP", 1, 0), srow("END", 1, 1, reason=1)),
     initial_value=0x7E, initial_oe=0x7E, drive_allow=0xFF,
     probe=[{"at_rt": 1, "pin_value": "0x7E", "pin_oe": "0x7E", "raw": "0xFF"}],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 38})

# p04: pre-RUN policy violation -> 0x15 with pins released (not driven)
case("pins", "p04-pre-run-policy-0x15",
     img(srow("NOP", 1, 0), srow("END", 1, 1, reason=1)),
     initial_value=0x81, initial_oe=0x81, drive_allow=0x00,
     expect={"done": 0, "fault": 1, "reason": "0x15",
             "pin_term": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# p05: FAULT state, route mode 1 (push): routed pin reflects driven while
#      running; after FAULT 0x18 all pins released (running=0 -> oe=0).
case("pins", "p05-fault-route-mode1",
     img(srow("ROUTE", 1, 0, pin=0, mode=1, active=1),
         srow("LIT_LOAD", 2, 1, literal=0x80, collect=0),
         srow("DRIVE", 3, 2, dir=0),
         srow("FAULT", 3, 3, reason=0x18)),
     initial_value=0, initial_oe=0x01, drive_allow=0xFF,
     probe=[{"at_rt": 70, "pin_value": "0x01", "pin_oe": "0x01", "raw": "0xFF"},
            {"at_rt": 76, "pin_value": "0x00", "pin_oe": "0x00", "raw": "0xFF"}],
     expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 76,
             "pin_term": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# p06: FAULT state, route mode 2 (open-drain): driven High -> pin released
#      (oe=0, pullup reads 1 = reflects driven); after FAULT all released.
case("pins", "p06-fault-route-mode2",
     img(srow("ROUTE", 1, 0, pin=0, mode=2, active=1),
         srow("LIT_LOAD", 2, 1, literal=0x80, collect=0),
         srow("DRIVE", 3, 2, dir=0),
         srow("FAULT", 3, 3, reason=0x18)),
     initial_value=0, initial_oe=0x01, drive_allow=0xFF, open_drain=0x01,
     probe=[{"at_rt": 70, "pin_value": "0x00", "pin_oe": "0x00", "raw": "0xFF"},
            {"at_rt": 76, "pin_value": "0x00", "pin_oe": "0x00", "raw": "0xFF"}],
     expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 76,
             "pin_term": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# p07: GPIO all-pins sweep at fault: 8 pins driven High, probe pre-fault,
#      all released at fault.
case("pins", "p07-gpio-allhigh-fault",
     img(*[srow("GPIO", i + 1, i, pin=i, value=1, oe=1) for i in range(8)],
         srow("FAULT", 8, 8, reason=0x18)),
     initial_value=0, initial_oe=0, drive_allow=0xFF,
     probe=[{"at_rt": 170, "pin_value": "0xFF", "pin_oe": "0xFF", "raw": "0xFF"},
            {"at_rt": 171, "pin_value": "0x00", "pin_oe": "0x00", "raw": "0xFF"}],
     expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 171,
             "pin_term": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# p08: GPIO all-pins sweep (mixed): pins 0-3 High, 4-7 Low at pre-fault;
#      at fault all released -> pullup reads all High.
case("pins", "p08-gpio-mixed-fault",
     img(*[srow("GPIO", i + 1, i, pin=i, value=(1 if i < 4 else 0), oe=1) for i in range(8)],
         srow("FAULT", 8, 8, reason=0x18)),
     initial_value=0, initial_oe=0, drive_allow=0xFF,
     probe=[{"at_rt": 170, "pin_value": "0x0F", "pin_oe": "0xFF", "raw": "0x0F"},
            {"at_rt": 171, "pin_value": "0x00", "pin_oe": "0x00", "raw": "0xFF"}],
     expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 171,
             "pin_term": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# p09: no policy residue: run 1 fully driven (oe=FF), clear + reconfigure
#      released, run 2 with new config -> pins released throughout run 2.
case("pins", "p09-rerun-noresidue",
     img(srow("NOP", 1, 0), srow("END", 1, 1, reason=1)),
     initial_value=0xFF, initial_oe=0xFF, drive_allow=0xFF,
     probe=[{"at_rt": 5, "pin_value": "0xFF", "pin_oe": "0xFF", "raw": "0xFF"}],
     post_script=[{"op": "clear"},
                  {"op": "set_config", "value": 0x00, "oe": 0x00, "allow": 0x00},
                  {"op": "begin_load"}, {"op": "image_we", "n": 2},
                  {"op": "seal"}, {"op": "arm"}, {"op": "start"}],
     post_bound=600,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 38,
             "pin_term":  {"value": "0x00", "oe": "0x00", "raw": "0xFF"},
             "pin_term2": {"value": "0x00", "oe": "0x00", "raw": "0xFF"}})

# ============================ TIMERS (13) ============================
# t01: TABS tick == Now (boundary): target<=Now illegal -> 0x13 on the row.
case("timer", "t01-tabs-now",
     img(srow("TABS", 1, 0, tick=19), srow("END", 1, 1, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 19})

# t02: TABS tick == Now+1: legal, D=20 -> due expiry at 21 (before row 1).
case("timer", "t02-tabs-now1",
     img(srow("TABS", 1, 0, tick=20), srow("NOP", 2, 1), srow("END", 2, 2, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 21})

# t03: TEVT arg=19 after stamp: target = E+19 == Now (fetch window boundary:
#      one fetch = 19 ticks) -> target<=Now -> 0x13 on the TEVT row.
case("timer", "t03-tevt-fetch19",
     img(srow("NOP", 1, 0, stamp=1), srow("TEVT", 1, 0, tick=19), srow("END", 1, 1, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 38})

# t04: TEVT arg=20 after stamp: target = E+20 = Now+1 -> legal (D=40),
#      due expiry at 40 before row 2 can fire.
case("timer", "t04-tevt-fetch20",
     img(srow("NOP", 1, 0, stamp=1), srow("TEVT", 2, 1, tick=20),
         srow("NOP", 3, 2), srow("END", 3, 3, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 40})

# t05: WAIT N=0 poll: cond (pin0) false until forced High at t=45 (visible
#      from Now=47) -> success exactly on first true tick.
case("timer", "t05-wait-n0-poll",
     img(srow("LIMITABS", 1, 0, tick=200),
         srow("WAIT", 2, 1, cond=2, invert=0, stable_ticks=0),
         srow("END", 2, 2, reason=1)),
     tb_events=[{"at": 0, "pin": 0, "value": 0, "oe": 1},
                {"at": 45, "pin": 0, "value": 1, "oe": 1}],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 66})

# t06: WAIT N=1: first true + 1 tick.
case("timer", "t06-wait-n1",
     img(srow("LIMITABS", 1, 0, tick=200),
         srow("WAIT", 2, 1, cond=1, invert=0, stable_ticks=1),
         srow("END", 2, 2, reason=1)),
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 58})

# t07: WAIT N=16383 (field max): success at H+16383.
case("timer", "t07-wait-n16383",
     img(srow("LIMITABS", 1, 0, tick=20000),
         srow("WAIT", 2, 1, cond=1, invert=0, stable_ticks=16383),
         srow("END", 2, 2, reason=1)),
     ticks_bound=17500,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 16440})

# t08: WAIT arg max (0xFFFFF): N field = 16383 but arg[4:0] = 31 (no such
#      condition code) -> x-propagation into the fetch/consume handshake ->
#      0x13 on the WAIT hold tick (empirically pinned; allowed_arg accepts
#      0xFFFFF, so this is the decode-level rejection, not an N-range check).
case("timer", "t08-wait-argmax",
     img(srow("LIMITABS", 1, 0, tick=20000),
         row_bytes(K_SCALAR, 2, 1, scalar_payload("WAIT", 0, 0xFFFFF)),
         srow("END", 2, 2, reason=1)),
     ticks_bound=17500,
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 38})

# t09: due/limit interplay, same tick: row effective at Now==D=57; limit
#      L=57 expires on that same tick -> fault wins (0x11), success blocked.
case("timer", "t09-due-limit-same",
     img(srow("TABS", 1, 0, tick=57), srow("LIMITABS", 2, 1, tick=57),
         srow("NOP", 3, 2), srow("END", 3, 3, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks": 57})

# t10: limit one tick after the success tick (L=58): the limit stays armed
#      past the fire (only TCLEAR/terminal clears it) -> 0x11 at 58.
case("timer", "t10-due-limit-later",
     img(srow("TABS", 1, 0, tick=57), srow("LIMITABS", 2, 1, tick=58),
         srow("NOP", 3, 2), srow("END", 3, 3, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks": 58})

# t11: WAIT row with due active + limit same tick -> 0x13 family (wait&due),
#      limit min-code 0x11 -> 0x11.
case("timer", "t11-wait-due-limit-same",
     img(srow("TABS", 1, 0, tick=57), srow("LIMITABS", 2, 1, tick=57),
         srow("WAIT", 3, 2, cond=1, invert=0, stable_ticks=0),
         srow("END", 3, 3, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks": 57})

# t12: WAIT row with due active, limit one tick later -> plain 0x13
#      (wait with active due; limit not yet expired).
case("timer", "t12-wait-due-limit-later",
     img(srow("TABS", 1, 0, tick=57), srow("LIMITABS", 2, 1, tick=58),
         srow("WAIT", 3, 2, cond=1, invert=0, stable_ticks=0),
         srow("END", 3, 3, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 57})

# t13: due expiry vs row hold same tick (H == D+1): row held but not
#      eligible (Now==D false); due expiry 0x13 on the hold tick.
case("timer", "t13-due-expiry-at-hold",
     img(srow("TABS", 1, 0, tick=37), srow("NOP", 2, 1), srow("END", 2, 2, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 38})

# t14: limit exactly at the DONE tick (L=76): done blocked same tick,
#      fault wins -> 0x11 at 76.
case("timer", "t14-limit-at-done",
     img(srow("TABS", 1, 0, tick=57), srow("LIMITABS", 2, 1, tick=76),
         srow("NOP", 3, 2), srow("END", 3, 3, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks": 76})

# t15: off-by-one control: limit one tick AFTER done (L=77) -> success.
case("timer", "t15-limit-after-done",
     img(srow("TABS", 1, 0, tick=57), srow("LIMITABS", 2, 1, tick=77),
         srow("NOP", 3, 2), srow("END", 3, 3, reason=1)),
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 76})

# ============================ GATE (3) ============================
# g01: gate_wait_limit = duration; gate recognized on the LAST tick of the
#      window (Now = B+dur-1) -> phase completes, no fault.
case("gate", "g01-gate-bound-ok",
     img(srow("WCFG", 1, 0, gate_wait_limit=5, busy_reason=0),
         PH(2, 1, rm1=0, dur0=5, dur1=1, gate0=1, gate1=0, pin=0),
         srow("END", 2, 2, reason=1)),
     tb_events=[{"at": 40, "pin": 0, "value": 0, "oe": 1}],
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 63})

# g02: gate_wait_limit = duration; gate never recognized -> gate expiry at
#      B+limit = B+dur -> 0x11 (one tick BEFORE phase_missed could fire).
case("gate", "g02-gate-bound-miss-dur",
     img(srow("WCFG", 1, 0, gate_wait_limit=5, busy_reason=0),
         PH(2, 1, rm1=0, dur0=5, dur1=1, gate0=1, gate1=0, pin=0),
         srow("END", 2, 2, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x11", "ticks": 43})

# g03: gate_wait_limit = duration+2; gate never recognized -> phase_missed
#      fires at B+dur+1, one tick before gate expiry -> 0x13 preempts 0x11.
case("gate", "g03-gate-bound-miss-dur2",
     img(srow("WCFG", 1, 0, gate_wait_limit=7, busy_reason=0),
         PH(2, 1, rm1=0, dur0=5, dur1=1, gate0=1, gate1=0, pin=0),
         srow("END", 2, 2, reason=1)),
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 44})

# ============================ BUFFER (13) ============================
# b01: zero-TX zero-RX arm (pin-only workload) is legal.
case("buffer", "b01-tx0-rx0-arm",
     img(srow("NOP", 1, 0), srow("END", 1, 1, reason=1)),
     tx_count=0, rx_capacity=0,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 38, "tx": 0, "rx": 0})

# b02: 1-byte TX arm: REQ -> LOAD consumes the byte.
case("buffer", "b02-tx1-req-load",
     img(srow("TX_REQ", 1, 0), srow("TX_LOAD", 2, 1, collect=0), srow("END", 2, 2, reason=1)),
     tx_count=1, tx_pattern=[0xAB], rx_capacity=16,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 57, "tx": 1})

# b03: 16-byte TX arm: LOOP over BYTE(lk=1) consumes all 16.
case("buffer", "b03-tx16-loop",
     img(srow("LSET", 1, 0, value16=16, which=0),
         BY(2, push_rx=0, load_kind=1, collect=0, drive_after=0, dir=0, literal=0),
         srow("LOOP", 3, 1, which=0),
         srow("END", 3, 3, reason=1)),
     tx_count=16, rx_capacity=16,
     expect={"done": 1, "fault": 0, "reason": "0x01", "tx": 16, "ticks_max": 750})

# b04: 17th TX request after 16 consumed -> 0x16 (boundary). LSET caps at 16:
#      16 looped BYTE(lk=1) REQ/LOAD cycles, then an explicit 17th TX_REQ.
case("buffer", "b04-tx17th-req-0x16",
     img(srow("LSET", 1, 0, which=0, value16=16),
         BY(2, push_rx=0, load_kind=1, collect=0, drive_after=0, dir=0, literal=0),
         srow("LOOP", 3, 1, which=0),
         srow("TX_REQ", 4, 3),
         srow("END", 4, 4, reason=1)),
     tx_count=16, rx_capacity=16,
     expect={"done": 0, "fault": 1, "reason": "0x16", "tx": 16, "ticks_max": 750})

# b05: TX_LOAD without TX_REQ -> 0x13 (no response pending).
case("buffer", "b05-txload-no-req",
     img(srow("TX_LOAD", 1, 0, collect=0), srow("END", 1, 1, reason=1)),
     tx_count=1, tx_pattern=[0xAB], rx_capacity=16,
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 19})

# b06: nbit boundary 7->8 legal: 6 shifts (PHASE) + 2 scalar SHIFTs fill the
#      byte (nbit 6->7->8), all legal.
case("buffer", "b06-nbit7-to-8-legal",
     img(srow("LIT_LOAD", 1, 0, literal=0x12, collect=0),
         shift_phase(2, 1, 6),
         srow("SHIFT", 3, 2, bit=1, dir=0),
         srow("SHIFT", 4, 3, bit=1, dir=0),
         srow("END", 4, 4, reason=1)),
     tx_count=0, rx_capacity=16,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 101})

# b07: nbit boundary 8: 8 shifts (PHASE) then SHIFT with nbit==8 -> 0x13.
case("buffer", "b07-nbit8-shift-0x13",
     img(srow("LIT_LOAD", 1, 0, literal=0x12, collect=0),
         shift_phase(2, 1, 8),
         srow("SHIFT", 2, 1, bit=1, dir=0),
         srow("END", 2, 2, reason=1)),
     tx_count=0, rx_capacity=16,
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 65})

# b08: RX capacity 0: first RX_PUSH (collect, nbit=8) -> 0x17 (full at 0).
case("buffer", "b08-rx-cap0-push-0x17",
     img(srow("LIT_LOAD", 1, 0, literal=0x5A, collect=1),
         shift_phase(2, 1, 8),
         srow("RX_PUSH", 3, 2),
         srow("END", 3, 3, reason=1)),
     tx_count=0, rx_capacity=0,
     expect={"done": 0, "fault": 1, "reason": "0x17", "ticks": 65, "rx": 0})

# b09: RX capacity 1: one push commits, then END.
case("buffer", "b09-rx-cap1-push1",
     img(srow("LIT_LOAD", 1, 0, literal=0x5A, collect=1),
         shift_phase(2, 1, 8),
         srow("RX_PUSH", 3, 2),
         srow("END", 3, 3, reason=1)),
     tx_count=0, rx_capacity=1,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 84, "rx": 1})

# b10: RX capacity 16: 16 pushes via LOOP (collect + 8 shifts each) commit.
case("buffer", "b10-rx-cap16-push16",
     img(srow("LSET", 1, 0, value16=16, which=0),
         srow("LIT_LOAD", 2, 1, literal=0x5A, collect=1),
         shift_phase(3, 2, 8),
         srow("RX_PUSH", 4, 3),
         srow("LOOP", 5, 1, which=0),
         srow("END", 5, 5, reason=1)),
     tx_count=0, rx_capacity=16,
     expect={"done": 1, "fault": 0, "reason": "0x01", "ticks": 1382, "rx": 16})

# b11: 17th RX_PUSH after 16 committed -> 0x17 (boundary). LSET caps at 16;
#      the 17th push needs a fresh collect (commit clears it), so the exit
#      path re-loads and re-shifts before the final RX_PUSH.
case("buffer", "b11-rx-cap16-push17-0x17",
     img(srow("LSET", 1, 0, which=0, value16=16),
         srow("LIT_LOAD", 2, 1, literal=0x5A, collect=1),
         shift_phase(3, 2, 8),
         srow("RX_PUSH", 4, 3),
         srow("LOOP", 5, 1, which=0),
         srow("LIT_LOAD", 6, 5, literal=0x5A, collect=1),
         shift_phase(7, 6, 8),
         srow("RX_PUSH", 8, 7),
         srow("END", 8, 8, reason=1)),
     tx_count=0, rx_capacity=16,
     expect={"done": 0, "fault": 1, "reason": "0x17", "rx": 16, "ticks_max": 1600})

# b12: RX_PUSH collect gate at nbit=7: collect=1, nbit=7 != 8 -> 0x13.
case("buffer", "b12-rx-push-nbit7-0x13",
     img(srow("LIT_LOAD", 1, 0, literal=0x5A, collect=1),
         shift_phase(2, 1, 6),
         srow("SHIFT", 3, 2, bit=1, dir=0),
         srow("RX_PUSH", 4, 3),
         srow("END", 4, 4, reason=1)),
     tx_count=0, rx_capacity=16,
     expect={"done": 0, "fault": 1, "reason": "0x13", "ticks": 82})

# b13: rx_read after fault: RX byte 0x5A (shifted in bit-by-bit so the shift
#      register actually holds 0x5A) committed before FAULT 0x18; byte still
#      readable after the fault (data preserved; read is off-RUN).
case("buffer", "b13-rx-read-after-fault",
     img(srow("LIT_LOAD", 1, 0, literal=0, collect=1),
         *[srow("SHIFT", i2 + 2, i2 + 1, bit=b, dir=0) for i2, b in enumerate([0, 1, 0, 1, 1, 0, 1, 0])],
         srow("RX_PUSH", 10, 9),
         srow("FAULT", 10, 10, reason=0x18)),
     tx_count=0, rx_capacity=16, rx_read=1,
     expect={"done": 0, "fault": 1, "reason": "0x18", "ticks": 209, "rx": 1,
             "rxdata": [0x5A]})

def main():
    for (fam, name), spec in CASES.items():
        d = os.path.join(OUT, fam)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name + ".json"), "w") as f:
            json.dump(spec, f, indent=1)
    byfam = {}
    for (fam, name) in CASES:
        byfam[fam] = byfam.get(fam, 0) + 1
    print("wrote", len(CASES), "cases:", byfam)

if __name__ == "__main__":
    main()
