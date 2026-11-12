#!/usr/bin/env python3
"""Generate F1 (matrix section 1: 28 scalar ops) case JSON files. v2 (fixed chaining/oe/cond).
Raw image bytes (f1lib) so decode-level illegal args are testable.
Pin model: pin0 = route/GPIO pin (drive_allow bit0; initial_oe bit0 where route must drive);
pin7 = RX input (TB-driven).
Row i fires at Now = 20 + 19*i (row 0 held at run_ticks=19).
Trailer(base, cond): CMP(cond) -> F; BRANCH cond=10: F=1 -> ALT=FAULT(0x18), F=0 -> NEXT=END(0x01).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f1lib import *

CASES = {}
def case(name, rows, **kw):
    flat = [b for row in rows for b in row]
    assert len(flat) % 16 == 0, (name, len(flat))
    CASES[name] = {"name": name, "image_bytes": flat, **kw}

def S(nxt, alt, opname, arg=0, stamp=0, opcode=None):
    op = OP[opname] if opname is not None else opcode
    return row_bytes(K_SCALAR, nxt, alt, (op << 111) | (stamp << 110) | (arg << 90))

def a_gpio(pin, val, oe):    return pin | (val << 3) | (oe << 4)
def a_route(pin, mode, act): return pin | (mode << 3) | (act << 5)
def a_lit(lit, coll):        return lit | (coll << 8)
def a_shift(src, d):         return src | (d << 4)
def a_cmp(cond, inv):        return cond | (inv << 5)
def a_cmask(mask, val):      return mask | (val << 8)
def a_lset(which, val):      return (val << 1) | which

def trailer(base, cond, inv=0):
    # rows base..base+3: CMP, BRANCH, FAULT, END
    return [S(base+1, base, "CMP", a_cmp(cond, inv)),
            S(base+3, base+2, "BRANCH", a_cmp(10, 0)),
            S(base+2, base+2, "FAULT", 0x18),
            S(base+3, base+3, "END", 1)]

EXP_F18 = {"fault": 1, "reason": "0x18", "ticks_max": 400}
EXP_DONE = {"done": 1, "fault": 0, "reason": "0x01", "ticks_max": 400}
EXP_13 = {"fault": 1, "reason": "0x13", "ticks_max": 200}

# ---------- NOP ----------
case("f1-nop-ok", [S(1, 0, "NOP"), S(1, 1, "END", 1)], expect=EXP_DONE)
case("f1-nop-arg", [S(0, 0, "NOP", arg=1)], expect=EXP_13)
# ---------- GPIO ----------
case("f1-gpio-p0-hi", [S(1, 0, "GPIO", a_gpio(0, 1, 1))] + trailer(1, 2),
     drive_allow=0x01, expect=EXP_F18)
case("f1-gpio-p0-lo", [S(1, 0, "GPIO", a_gpio(0, 0, 1))] + trailer(1, 2, 1),
     drive_allow=0x01, expect=EXP_F18)
case("f1-gpio-p7-hi", [S(1, 0, "GPIO", a_gpio(7, 1, 1))] + trailer(1, 9),
     drive_allow=0x80, expect=EXP_F18)
case("f1-gpio-oe0", [S(1, 0, "GPIO", a_gpio(0, 1, 0))] + trailer(1, 2),
     drive_allow=0x01, expect=EXP_F18)
case("f1-gpio-routed", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                        S(2, 1, "GPIO", a_gpio(0, 0, 1))] + trailer(2, 2, 1),
     drive_allow=0x01, initial_oe=0x01, expect=EXP_F18)
case("f1-gpio-arg", [S(0, 0, "GPIO", a_gpio(0, 1, 0) | 0x20)], expect=EXP_13)
# ---------- ROUTE ----------
case("f1-route-m1", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                     S(2, 1, "LIT_LOAD", a_lit(0x01, 0)),
                     S(3, 2, "DRIVE", 1)] + trailer(3, 2),
     drive_allow=0x01, initial_oe=0x01, expect=EXP_F18)
case("f1-route-m2-low", [S(1, 0, "ROUTE", a_route(0, 2, 1)),
                         S(2, 1, "LIT_LOAD", a_lit(0x00, 0)),
                         S(3, 2, "DRIVE", 1)] + trailer(3, 2, 1),
     drive_allow=0x01, initial_oe=0x01, open_drain=0x01, expect=EXP_F18)
case("f1-route-m2-rel", [S(1, 0, "ROUTE", a_route(0, 2, 1)),
                         S(2, 1, "LIT_LOAD", a_lit(0x01, 0)),
                         S(3, 2, "DRIVE", 1)] + trailer(3, 2),
     drive_allow=0x01, initial_oe=0x01, open_drain=0x01, expect=EXP_F18)
case("f1-route-m3", [S(0, 0, "ROUTE", a_route(0, 3, 1))], expect=EXP_13)
case("f1-route-a1m0", [S(0, 0, "ROUTE", a_route(0, 0, 1))], expect=EXP_13)
case("f1-route-arg", [S(0, 0, "ROUTE", 0x40)], expect=EXP_13)
# ---------- LIT_LOAD ----------
case("f1-lit-ff", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                   S(2, 1, "LIT_LOAD", a_lit(0xFF, 0)),
                   S(3, 2, "DRIVE", 0)] + trailer(3, 2),
     drive_allow=0x01, initial_oe=0x01, expect=EXP_F18)
case("f1-lit-00", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                   S(2, 1, "LIT_LOAD", a_lit(0x00, 0)),
                   S(3, 2, "DRIVE", 0)] + trailer(3, 2, 1),
     drive_allow=0x01, initial_oe=0x01, expect=EXP_F18)
case("f1-lit-arg", [S(0, 0, "LIT_LOAD", a_lit(0xFF, 1) | 0x200)], expect=EXP_13)
# ---------- TX_REQ / TX_LOAD ----------
case("f1-tx-req", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                   S(2, 1, "TX_REQ"), S(3, 2, "TX_LOAD"),
                   S(4, 3, "DRIVE", 1)] + trailer(4, 2),
     drive_allow=0x01, initial_oe=0x01, tx_count=1, tx_pattern=[0xA5],
     expect={**EXP_F18, "tx": 1})
case("f1-tx-req-empty", [S(0, 0, "TX_REQ")], expect={"fault": 1, "reason": "0x16", "ticks_max": 100})
case("f1-tx-req-arg", [S(0, 0, "TX_REQ", arg=1)], expect=EXP_13)
case("f1-tx-load-noresp", [S(0, 0, "TX_LOAD")], expect=EXP_13)
case("f1-tx-load-arg", [S(0, 0, "TX_LOAD", arg=2)], expect=EXP_13)
# ---------- DRIVE ----------
case("f1-drive-noshift", [S(1, 0, "ROUTE", a_route(0, 1, 1)), S(0, 1, "DRIVE", 0)],
     drive_allow=0x01, initial_oe=0x01, expect=EXP_13)
case("f1-drive-arg", [S(0, 0, "DRIVE", arg=2)], expect=EXP_13)
# ---------- SHIFT ----------
def shifts8(base, src, d, end_next):
    rows = []
    for i in range(8):
        rows.append(S(end_next if i == 7 else base + i + 1, base + i, "SHIFT", a_shift(src, d)))
    return rows
case("f1-shift-dir1", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                       S(2, 1, "LIT_LOAD", a_lit(0x01, 0)),
                       S(3, 2, "SHIFT", a_shift(1, 1)),
                       S(4, 3, "DRIVE", 0)] + trailer(4, 2),
     drive_allow=0x01, initial_oe=0x01, expect=EXP_F18)
def shifts7(base, src, d, end_next):
    rows = []
    for i in range(7):
        rows.append(S(end_next if i == 6 else base + i + 1, base + i, "SHIFT", a_shift(src, d)))
    return rows
case("f1-shift-dir0", [S(1, 0, "ROUTE", a_route(0, 1, 1)),
                       S(2, 1, "LIT_LOAD", a_lit(0x01, 0))] +
                      shifts7(2, 0, 0, 9) +
                      [S(10, 9, "DRIVE", 0)] + trailer(10, 2),
     drive_allow=0x01, initial_oe=0x01, expect=EXP_F18)
case("f1-shift-full", [S(1, 0, "LIT_LOAD", a_lit(0x01, 0))] +
                      shifts8(1, 0, 1, 9) + [S(9, 8, "SHIFT", a_shift(0, 1))],
     expect=EXP_13)
case("f1-shift-src11", [S(1, 0, "LIT_LOAD", a_lit(0x01, 0)), S(0, 1, "SHIFT", a_shift(11, 0))],
     expect=EXP_13)
# ---------- RX_PUSH ----------
bits_A5 = [1, 0, 1, 0, 0, 1, 0, 1]
evs = [{"at": 33 + 19 * k, "pin": 7, "value": b, "oe": 1} for k, b in enumerate(bits_A5)]
case("f1-rx-push", [S(1, 0, "LIT_LOAD", a_lit(0x00, 1))] +
                      shifts8(1, 9, 0, 9) +
                      [S(10, 9, "RX_PUSH"), S(10, 10, "END", 1)],
     tb_events=evs, rx_read=1,
     expect={**EXP_DONE, "rx": 1, "rxdata": [0xA5]})
case("f1-rx-nocoll", [S(1, 0, "LIT_LOAD", a_lit(0x00, 0))] +
                      shifts8(1, 0, 0, 9) + [S(9, 8, "RX_PUSH")], expect=EXP_13)
rows = [S(1, 0, "LSET", a_lset(0, 8)),
        S(2, 1, "LIT_LOAD", a_lit(0x00, 1)),
        S(3, 2, "SHIFT", a_shift(9, 0)),
        S(4, 2, "LOOP", 0),
        S(5, 4, "RX_PUSH"),
        S(6, 5, "LIT_LOAD", a_lit(0x00, 1))] + shifts8(6, 9, 0, 14) + [S(14, 13, "RX_PUSH")]
case("f1-rx-full", rows,
     tb_events=[{"at": 5, "pin": 7, "value": 1, "oe": 1}],
     rx_capacity=1, rx_read=1,
     expect={"fault": 1, "reason": "0x17", "rx": 1, "rxdata": [0xFF], "ticks_max": 800})
# ---------- DROP ----------
case("f1-drop", [S(1, 0, "LIT_LOAD", a_lit(0x55, 0)),
                 S(2, 1, "DROP"),
                 S(0, 2, "DRIVE", 1)], expect=EXP_13)
case("f1-drop-arg", [S(0, 0, "DROP", arg=1)], expect=EXP_13)
# ---------- CMP ----------
def cmp_case(name, rows_prefix, cond, inv, expect, **kw):
    b = len(rows_prefix)
    rows = rows_prefix + trailer(b, cond, inv)
    case(name, rows, expect=expect, **kw)
cmp_case("f1-cmp-true", [], 1, 0, EXP_F18)
cmp_case("f1-cmp-false", [], 0, 0, EXP_DONE)
cmp_case("f1-cmp-inv", [], 0, 1, EXP_F18)
case("f1-cmp-obs", [S(1, 0, "GPIO", a_gpio(0, 1, 1))] + trailer(1, 2),
     drive_allow=0x01, expect=EXP_F18)
case("f1-cmp-cmask", [S(1, 0, "GPIO", a_gpio(0, 1, 1)),
                      S(2, 1, "CMASK", a_cmask(0x01, 0x01))] + trailer(2, 15),
     drive_allow=0x01, expect=EXP_F18)
case("f1-cmp-cmask-neg", [S(1, 0, "GPIO", a_gpio(0, 0, 1)),
                          S(2, 1, "CMASK", a_cmask(0x01, 0x01))] + trailer(2, 15),
     drive_allow=0x01, expect=EXP_DONE)
cmp_case("f1-cmp-cond19", [], 19, 0, EXP_13)
case("f1-cmp-l0", [S(1, 0, "LSET", a_lset(0, 1))] + trailer(1, 11),
     expect=EXP_DONE)
case("f1-cmp-tx", [S(1, 0, "CMP", a_cmp(13, 0))] + trailer(1, 10),
     tx_count=1, tx_pattern=[0x01], expect=EXP_F18)
case("f1-cmp-nbit", [S(1, 0, "LIT_LOAD", a_lit(0x01, 1))] +
                    shifts8(1, 0, 1, 9) + trailer(9, 18),
     expect=EXP_F18)
# ---------- CMASK ----------
case("f1-cmask-subset", [S(0, 0, "CMASK", a_cmask(0x01, 0x02))], expect=EXP_13)
case("f1-cmask-arg", [S(0, 0, "CMASK", 0x10000)], expect=EXP_13)
# ---------- LSET ----------
case("f1-lset-0", [S(0, 0, "LSET", a_lset(0, 0))], expect=EXP_13)
case("f1-lset-17", [S(0, 0, "LSET", a_lset(0, 17))], expect=EXP_13)
case("f1-lset-which1", [S(1, 0, "LSET", a_lset(1, 1))] + trailer(1, 12),
     expect=EXP_DONE)
# ---------- LOOP / BRANCH arg ----------
case("f1-loop-arg", [S(0, 0, "LOOP", arg=2)], expect=EXP_13)
case("f1-branch-arg", [S(0, 0, "BRANCH", a_cmp(19, 0))], expect=EXP_13)
# ---------- timer-op stamp / WCFG ----------
case("f1-tabs-stamp", [S(0, 0, "TABS", 100, stamp=1)], expect=EXP_13)
case("f1-wcfg-stamp", [S(0, 0, "WCFG", 10 << 1, stamp=1)], expect=EXP_13)
case("f1-wcfg-nolimit", [S(0, 0, "WCFG", 0)], expect=EXP_13)
case("f1-wcfg-mismatch", [S(1, 0, "LIMITABS", 500), S(0, 1, "WCFG", (10 << 1) | 1)], expect=EXP_13)
case("f1-wait-cond19", [S(1, 0, "LIMITABS", 500), S(0, 1, "WAIT", a_cmp(19, 0))], expect=EXP_13)
# ---------- END / FAULT ----------
case("f1-end-02", [S(0, 0, "END", 2)], expect={"done": 1, "fault": 0, "reason": "0x02", "ticks_max": 100})
case("f1-end-03", [S(0, 0, "END", 3)], expect=EXP_13)
case("f1-fault-0x13", [S(0, 0, "FAULT", 0x13)], expect={"fault": 1, "reason": "0x13", "ticks_max": 100})
case("f1-fault-0x01", [S(0, 0, "FAULT", 0x01)], expect=EXP_13)
# ---------- illegal opcode ----------
case("f1-op-0x18", [row_bytes(K_SCALAR, 0, 0, (0x18 << 111))], expect=EXP_13)

out = os.path.dirname(os.path.abspath(__file__))
for name, spec in sorted(CASES.items()):
    json.dump(spec, open(os.path.join(out, name + ".json"), "w"), indent=1)
print(f"generated {len(CASES)} cases")
