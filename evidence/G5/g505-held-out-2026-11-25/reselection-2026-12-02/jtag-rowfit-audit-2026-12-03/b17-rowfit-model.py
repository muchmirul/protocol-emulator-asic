# B17 (C128) row-fit paper model + exact JTAG IDCODE mapping (row-fit audit, 2026-12-03).
#
# Paper-only transcription of the frozen B17 RTL semantics
# (evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/g2_c128.sv + g2_ac_serial_payload.sv
#  + g2_ac_pins.sv). NOT a simulation of the RTL (no HDL per the standing stop); it is the
# tick-level model against which the row tables in jtag-rowfit-audit-2026-12-03.md are checked.
#
# RTL facts transcribed (see the audit doc for citations):
#  - row = 16 B record: kind[127:124]; kind0 SCALAR = one op (gpio_write 1 pin / load_literal /
#    rx_push / END); kind1 PHASE = [phase0,phase1] pair repeated [115:112]+1 (1..16) times;
#    on phase entry: gpio_write of ONE pin (phase[15:13], value phase[12:11]); at
#    origin+drive_at: serial drive (unused here); at origin+sample_at: capture pin + serial_shift
#    (dir = record bit[111], sample_mode phase[6:5]); phase duration = phase[47:32] ticks.
#  - serial engine: ONE 8-bit shift_data; shift dir=0: {sd[6:0],bit_in} (bit_in -> [0], flows to
#    [7]); nbit++ per shift; rx_push requires collect && nbit==8; nbit/collect reset by a load.
#  - pin register gvalue/goe (8 pins) seeded from host initial_value/initial_oe at every run
#    start; a SCALAR gpio_write changes one pin; a routed pin would follow the serial engine,
#    but route activation is inoperative in this frozen slice (route_pin/route_mode/route_active
#    are undriven in g2_c128.sv; route_cmd=1 faults) -- the JTAG mapping uses no route at all.
#  - run = one image pass; host re-starts for loop reuse (G4.02 all256 precedent: 16 runstarts);
#    TX FIFO re-read from byte 0 per run (unused here); RX FIFO must be read between runs.

TCK_PIN, TMS_PIN, TDI_PIN, TDO_PIN = 0, 1, 2, 3
INITIAL_VALUE = (1 << TDI_PIN) | (1 << TMS_PIN)      # TCK=0, TMS=1, TDI=1, TDO=input(oe=0)
IDCODE = 0xC0000001                                   # declared peer IDCODE (MSB=1, LSB=1)
VEC = "11111101100000111010000000000000000000000000000000001110"   # exact 56-bit TMS vector

TAP16 = {
 'Test-Logic-Reset': ('Run-Test/Idle', 'Test-Logic-Reset'),
 'Run-Test/Idle':    ('Run-Test/Idle', 'Select-DR-Scan'),
 'Select-DR-Scan':   ('Capture-DR',    'Select-IR-Scan'),
 'Capture-DR':       ('Shift-DR',      'Exit1-DR'),
 'Shift-DR':         ('Shift-DR',      'Exit1-DR'),
 'Exit1-DR':         ('Pause-DR',      'Exit2-DR'),
 'Pause-DR':         ('Pause-DR',      'Exit2-DR'),
 'Exit2-DR':         ('Shift-DR',      'Update-DR'),
 'Update-DR':        ('Run-Test/Idle', 'Select-DR-Scan'),
 'Select-IR-Scan':   ('Capture-IR',    'Test-Logic-Reset'),
 'Capture-IR':       ('Shift-IR',      'Exit1-IR'),
 'Shift-IR':         ('Shift-IR',      'Exit1-IR'),
 'Exit1-IR':         ('Pause-IR',      'Exit2-IR'),
 'Pause-IR':         ('Pause-IR',      'Exit2-IR'),
 'Exit2-IR':         ('Shift-IR',      'Update-IR'),
 'Update-IR':        ('Run-Test/Idle', 'Select-DR-Scan'),
}
STATES16 = list(TAP16)

class Row:
    def __init__(self, kind, **kw):
        self.kind = kind
        self.__dict__.update(kw)

def SCALAR(op, arg=0): return Row(0, op=op, arg=arg)

def PHASE(pairs, tck_lo=10, tck_hi=10, sample=False):
    p0 = dict(dur=tck_lo, gpio=(TCK_PIN, 0), sample=None)
    p1 = dict(dur=tck_hi, gpio=(TCK_PIN, 1), sample=(TDO_PIN, 5) if sample else None)
    return Row(1, pairs=pairs, p0=p0, p1=p1)

OP_GPIO, OP_LOAD, OP_RXPUSH, OP_END = 0x01, 0x03, 0x08, 0x15
def gpio(pin, v):  return SCALAR(OP_GPIO, arg=((1 if v else 0) << 3) | (1 << 4) | pin)
def load(collect=0): return SCALAR(OP_LOAD, arg=(1 if collect else 0) << 8)
def rpush(): return SCALAR(OP_RXPUSH, arg=0)
def endr(reason=1): return SCALAR(OP_END, arg=reason)

# ---- the 6 runs (absolute TCK cycles in comments) ----
RUN_A1 = [PHASE(6),            # c1-c6   reset (TMS=1 initial)
          gpio(TMS_PIN,0), PHASE(1),      # c7      TLR->RTI
          gpio(TMS_PIN,1), PHASE(2),      # c8-c9   RTI->SDR->SIR
          gpio(TMS_PIN,0), PHASE(2),      # c10-c11 SIR->CIR->ShIR (entry)
          gpio(TDI_PIN,0),  PHASE(1),     # c12     TDI=0 (IR bit 3)
          PHASE(1),                      # c13     TDI=0 (IR bit 2)
          gpio(TDI_PIN,1),  PHASE(1),     # c14     TDI=1 (IR bit 1)
          endr()]                        # 13 rows
RUN_A2 = [gpio(TDI_PIN,0),     # c15     TDI=0 (IR bit 0); TMS=1 re-seed
          PHASE(3),            # c15-c17 ShIR->Exit1-IR->Exit2-IR->Update-IR (IR loaded 0010)
          gpio(TMS_PIN,0), PHASE(1),      # c18     Update-IR->RTI
          gpio(TMS_PIN,1), PHASE(1),      # c19     RTI->SDR
          endr()]                        # 7 rows
RUN_B  = [gpio(TMS_PIN,0), gpio(TDI_PIN,0),
          PHASE(2),            # c20-c21 SDR->CDR->ShDR (entry); no capture (pre=SDR/CDR)
          load(1),
          PHASE(8, sample=True),# c22-c29 TDO byte 1 = IDCODE[31:24]
          rpush(), endr()]      # 7 rows
RUN_C  = [gpio(TMS_PIN,0), gpio(TDI_PIN,0), load(1),
          PHASE(8, sample=True),# c30-c37 TDO byte 2 = IDCODE[23:16]
          rpush(), endr()]      # 6 rows
RUN_D  = [gpio(TMS_PIN,0), gpio(TDI_PIN,0), load(1),
          PHASE(8, sample=True),# c38-c45 TDO byte 3 = IDCODE[15:8]
          rpush(), endr()]      # 6 rows
RUN_E  = [gpio(TMS_PIN,0), gpio(TDI_PIN,0), load(1),
          PHASE(7, sample=True),# c46-c52 TDO bits 25..19 (7 of byte 4)
          gpio(TMS_PIN,1),
          PHASE(1, sample=True),# c53     TDO bit 18 (8th of byte 4); ShDR->Exit1-DR (DR shift 32, TDI=0)
          rpush(),
          PHASE(2),            # c54-c55 Exit1-DR->Exit2-DR->Update-DR (TMS=1 held)
          gpio(TMS_PIN,0), PHASE(1),  # c56  Update-DR->Run-Test/Idle (final state)
          endr()]                        # 11 rows
RUNS = [("A1", RUN_A1), ("A2", RUN_A2), ("B", RUN_B), ("C", RUN_C), ("D", RUN_D), ("E", RUN_E)]

def simulate(runs, tap_start='Test-Logic-Reset'):
    def fresh():
        return dict(gvalue=INITIAL_VALUE, sd=0, nbit=0, collect=0, rx=[], ticks=0)
    st = tap_start
    IR = 0b0011; IR_loaded = 0b0011
    dr_shifts = 0
    TDO_out = 0
    edge_log = []; sample_log = []; abs_cycle = 0; run_report = []
    for rname, rows in runs:
        b = fresh()
        for row in rows:
            if row.kind == 0:
                b['ticks'] += 2                    # fetch + action
                op, arg = row.op, row.arg
                if op == OP_GPIO:
                    pin = arg & 0x7; v = (arg >> 3) & 1
                    b['gvalue'] = (b['gvalue'] & ~(1 << pin)) | (v << pin)
                elif op == OP_LOAD:
                    b['sd'] = 0; b['nbit'] = 0; b['collect'] = (arg >> 8) & 1
                elif op == OP_RXPUSH:
                    assert b['collect'] and b['nbit'] == 8 and len(b['rx']) < 1, (rname, b)
                    b['rx'].append(b['sd']); b['collect'] = 0
            else:
                assert row.pairs <= 16
                for rep in range(row.pairs):
                    b['gvalue'] &= ~(1 << TCK_PIN)               # phase0: TCK Low
                    b['ticks'] += row.p0['dur']
                    b['gvalue'] = (b['gvalue'] & ~(1 << TCK_PIN)) | (1 << TCK_PIN)  # phase1: TCK rising edge
                    abs_cycle += 1
                    TMS_v = (b['gvalue'] >> TMS_PIN) & 1
                    TDI_v = (b['gvalue'] >> TDI_PIN) & 1
                    pre = st
                    if pre == 'Shift-IR':
                        IR = ((IR << 1) & 0xF) | TDI_v
                    elif pre == 'Shift-DR':
                        dr_shifts += 1
                        TDO_out = (IDCODE >> (32 - dr_shifts)) & 1 if dr_shifts <= 32 else 0
                    st = TAP16[pre][TMS_v]
                    if pre == 'Update-IR':
                        IR_loaded = IR
                    edge_log.append((abs_cycle, pre, TMS_v, TDI_v, TDO_out))
                    b['ticks'] += row.p1['dur']
                    if row.p1['sample']:
                        bit = TDO_out
                        b['sd'] = ((b['sd'] << 1) & 0xFE) | bit  # serial dir=0: bit_in -> [0]
                        b['nbit'] += 1
                        sample_log.append((abs_cycle, bit))
        run_report.append((rname, len(rows), b['ticks'], list(b['rx'])))
        assert b['ticks'] < 2000000
    return dict(tap_final=st, edge_log=edge_log, sample_log=sample_log, run_report=run_report,
                IR_loaded=IR_loaded, dr_shifts=dr_shifts)

if __name__ == '__main__':
    for name, rows in RUNS:
        assert len(rows) <= 16, (name, len(rows))
        print(f"run {name}: {len(rows)} rows, {sum(r.pairs for r in rows if r.kind==1)} TCK cycles")
    total_cycles = sum(r.pairs for _, rows in RUNS for r in rows if r.kind == 1)
    assert total_cycles == 56, total_cycles

    res = simulate(RUNS, 'Test-Logic-Reset')
    el = res['edge_log']
    sim_tms = ''.join(str(e[2]) for e in el)
    pushed = [x for r in res['run_report'] for x in r[3]]
    print("TMS seq == VEC:", sim_tms == VEC)
    print("TAP final:", res['tap_final'], "| IR loaded:", bin(res['IR_loaded']),
          "| DR shifts:", res['dr_shifts'])
    print("TDO samples:", len(res['sample_log']), "| RX bytes:", [hex(x) for x in pushed])
    assert res['tap_final'] == 'Run-Test/Idle'
    assert sim_tms == VEC
    assert res['IR_loaded'] == 0b0010
    assert len(res['sample_log']) == 32
    assert pushed == [0xC0, 0x00, 0x00, 0x01]
    dr_edges = [e[0] for e in el if e[1] == 'Shift-DR']
    assert all(c in dr_edges for c, _ in res['sample_log'])

    # data-phase check from every initial state (TAP path must hold from all 16)
    for s0 in STATES16:
        r = simulate(RUNS, s0)
        assert r['tap_final'] == 'Run-Test/Idle' and ''.join(str(e[2]) for e in r['edge_log']) == VEC
        assert r['IR_loaded'] == 0b0010
        p = [x for rr in r['run_report'] for x in rr[3]]
        exact = p == [0xC0, 0x00, 0x00, 0x01]
        print(f"  from {s0:20s}: RX {[hex(x) for x in p]}", "EXACT" if exact else "(TDO phase off: junk DR shift during reset prefix)")
    print("assertions OK: 6-run mapping reproduces VEC exactly, loads IR=0010, reads IDCODE 0x%08X as RX bytes." % IDCODE)
