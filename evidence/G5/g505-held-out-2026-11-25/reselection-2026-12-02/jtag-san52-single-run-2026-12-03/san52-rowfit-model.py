# G5.05 — 52-clock JTAG sanity path: single-RUN B17 row-fit paper model.
# Paper-only transcription of the frozen B17 (C128) core semantics, re-derived
# 2026-12-03 from the frozen RTL (G4.07 manifest, sha256-verified):
#   g2_c128.sv            (1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253)
#   g2_ac_serial_payload.sv, g2_ac_pins.sv (same freeze set)
# and the pinned JTAG reference:
#   OpenOCD v0.10.0 tap_state_transition() (jtag-corrected-review-2026-12-03/sources/)
# NOT a simulation of the RTL (no HDL run under the standing stop); it is the tick-level
# model against which the row tables in the audit doc are checked.

# --- frozen-core semantics transcribed (record = 16 B = 128 bits) ---
# kind0 SCALAR: op=[115:111], arg=[109:90], [108:0]==0. One action per record:
#   0x01 gpio_write (pin=arg[2:0], value=arg[3], oe=arg[4])
#   0x03 load_literal (data=arg[7:0], collect=arg[8])
#   0x08 rx_push (requires shift_valid && collect && nbit==8; 1 byte/record)
#   0x15 END (done, reason=arg[7:0])
#   (0x02,0x04..0x07,0x09..0x14,0x16,0x17 = profile/tx/serial/timer/wait ops, unused here)
# kind1 PHASE: repeat = [115:112]+1 (1..16 pairs); phase0=[47:0], phase1=[95:48];
#   serial_dir=[111]; capture source=[110:107] (0->0, 1->1, 2..9->observed_pins[0..7], >9 illegal);
#   per phase (48 b): duration=[47:32] (nonzero); pin=[15:13] written on phase entry with
#   value code [12:11] (01=drive 0, 10=drive 1, 11=release, 00=no write); gate=[10:8]
#   (0=always open); route=[3:2] (must be 0 here: route_pin/mode only set via profile_write);
#   sample at origin+[23:16] (255=off): capture bit, sample_mode [6:5] (0=shift in captured
#   bit, 1=shift 0, 2=shift 1, 3=capture only); on the FINAL phase1 (retire) one extra
#   gpio write: pin=[100:98], value code [97:96] (same encoding); successor =
#   (cond([106:102])^[101]) ? alt_row : next_row.
# serial engine: shift_data 8 b; shift dir=1: {bit_in, sd[7:1]} (bit_in -> [7]);
#   dir=0: {sd[6:0], bit_in}; nbit++ per shift (shift illegal at nbit==8);
#   load resets nbit/collect (illegal while collect active); rx_push commits 1 byte to the
#   RX FIFO (capacity armed by host, max 16; rx read only when !running).
# pins: gvalue/goe seeded from host initial_value/initial_oe at run start; TCK/TMS/TDI are
#   driven gpio pins; TDO is an input pin (observed_pins[3]); no route used.
# TAP: rising edge of TCK (phase1 entry tick) samples TMS; TDI sampled in Shift-IR;
#   TDO = pre-shift MSB during Shift-DR (stable before the edge; from TLR power-up exact).

TCK_PIN, TMS_PIN, TDI_PIN, TDO_PIN = 0, 1, 2, 3
IDCODE = 0xC0000001
N_IR = 4
OPCODE_IDCODE = 0b0010

# Pinned reference TAP table — transcribed verbatim 2026-12-03 from
# sources/openocd-v0.10.0-src-jtag-interface.c tap_state_transition() AND cross-checked
# edge-for-edge (32/32) against the independent pinned source
# sources/urjtag-state.c urj_tap_state_clock(). The two agree on every edge, including
# SDR+1->SIS, SDR+0->CDR, SIS+1->TLR, SIS+0->CIR, Ex1DR+1->UpDR, Ex1IR+1->UpIR.
# States: TLR, RTI, SDR, SIS, CDR, ShDR, Ex1DR, PsDR, Ex2DR, UpDR,
#         CIR, ShIR, Ex1IR, PsIR, Ex2IR, UpIR.
# TAP[state] = (TMS0_target, TMS1_target) — index directly by the TMS bit.
TAP = {
 'TLR':  ('RTI',  'TLR'),
 'RTI':  ('RTI',  'SDR'),
 'SDR':  ('CDR',  'SIS'),
 'SIS':  ('CIR',  'TLR'),
 'CDR':  ('ShDR', 'Ex1DR'),
 'ShDR': ('ShDR', 'Ex1DR'),
 'Ex1DR':('PsDR', 'UpDR'),
 'PsDR': ('PsDR', 'Ex2DR'),
 'Ex2DR':('ShDR', 'UpDR'),
 'UpDR': ('RTI',  'SDR'),
 'CIR':  ('ShIR', 'Ex1IR'),
 'ShIR': ('ShIR', 'Ex1IR'),
 'Ex1IR':('PsIR', 'UpIR'),
 'PsIR': ('PsIR', 'Ex2IR'),
 'Ex2IR':('ShIR', 'UpIR'),
 'UpIR': ('RTI',  'SDR'),
}

# The literal 52-clock sanity vector (jtag-corrected-review trace file, 8 TMS runs
# 111|0|11|000000|111|0^34|11|0), 1-based TCK cycles.
V52 = "1110110000001110000000000000000000000000000000000110"
assert len(V52) == 52
RUNS = [(1,3),(0,1),(1,2),(0,6),(1,3),(0,34),(1,2),(0,1)]
assert sum(n for v,n in RUNS) == 52
assert "".join(str(v)*n for v,n in RUNS) == V52

def replay(tms, tap_start='TLR'):
    """Per-edge replay of a TMS vector under the pinned table from a declared start state.
    Returns (states_after, ir_shifts_preedge, dr_shifts_preedge, internal counts, tdo_samples).
    Convention: 1-based edges; a shift is counted when the PRE-edge state is Shift-xR
    (includes the exit edge; the entry edge CDR->ShDR / CIR->ShIR is not counted)."""
    st = tap_start
    ir = IDCODE & ((1 << N_IR) - 1)
    DR = IDCODE          # captured DR register (IDCODE path); MSB = bit 31
    states = [st]; ir_pre = 0; dr_pre = 0; ir_int = 0; dr_int = 0
    tdo = []
    for c in range(1, len(tms)+1):
        t = int(tms[c-1])
        if st == 'ShIR':
            ir_pre += 1; ir_int += 1
            # IR shift-in value = host TDI (not fixed by the literal TMS vector); state path unaffected
        if st == 'ShDR':
            dr_pre += 1; dr_int += 1
            tdo.append((DR >> 31) & 1)        # pre-shift MSB sampled at the rising edge
            DR = (DR << 1) | t                # TDI junk in, ignored (IDCODE read-only)
        st = TAP[st][t]
        states.append(st)
    return states, ir_pre, dr_pre, ir_int, dr_int, tdo

def check_vector(tms, label):
    states, ir_pre, dr_pre, ir_int, dr_int, tdo = replay(tms)
    print(f"{label}: len={len(tms)} final={states[-1]} IR pre-edge={ir_pre} (internal {ir_int}) "
          f"DR pre-edge={dr_pre} (internal {dr_int}) TDO={''.join(map(str,tdo))[:40]}...")
    return states, ir_pre, dr_pre, ir_int, dr_int, tdo

# --- record encoders (frozen layout) ---
def SCALAR(op, arg=0):
    rec = 0
    rec |= (0 << 124)                    # kind0
    rec |= (0 << 120)                    # next_row (filled by the chain builder)
    rec |= (0 << 116)                    # alt_row
    rec |= (op << 111)
    rec |= (arg << 90)
    return rec, "SCALAR"

def PHASE(pairs, final_pin=None, final_code=0, sample=False):
    """pairs: 1..16. phase0: TCK=0 10 ticks; phase1: TCK=1 10 ticks, sample at origin+0
    when sample=True (TDO -> serial engine, dir=1). final_pin/final_code: retire-time
    gpio write (final_code: 1=drive 0, 2=drive 1, 0=none)."""
    assert 1 <= pairs <= 16
    def phase(dur, val):
        p = dur << 32
        p |= (TCK_PIN << 13)             # pin field [15:13]
        p |= (val << 11)                 # value code [12:11]
        p |= (0 << 8)                    # gate 0 = always open
        p |= (0 << 2)                    # route 0
        return p
    p0 = phase(10, 1)                    # TCK=0
    p1 = phase(10, 2)                    # TCK=1
    if sample:
        p1 |= (0 << 16)                  # sample at origin+0
        p1 |= (0 << 5)                   # sample_mode 0 = shift in captured bit
        # capture source [110:107] = 5 -> observed_pins[3] = TDO
    rec = 0
    rec |= (1 << 124)                    # kind1
    rec |= (0 << 120)                    # next_row (chain)
    rec |= (0 << 116)                    # alt_row
    rec |= ((pairs-1) << 112)            # repeat = [115:112]+1
    rec |= (1 << 111)                    # serial_dir = 1 (bit_in -> [7]: natural byte order)
    if sample:
        rec |= (5 << 107)                # capture source = observed_pins[3] = TDO
    if final_pin is not None:
        rec |= (final_pin << 98)
        rec |= (final_code << 96)
    rec |= (p1 << 48) | p0
    return rec, "PHASE"

OP_GPIO, OP_LOAD, OP_RXPUSH, OP_END = 0x01, 0x03, 0x08, 0x15
def gpio(pin, v):   return SCALAR(OP_GPIO, ( (1<<4) if v else 0 ) | (1<<3) | pin)  # oe=1
def load_collect(): return SCALAR(OP_LOAD, 1 << 8)
def rpush():        return SCALAR(OP_RXPUSH, 0)
def endr(reason=1): return SCALAR(OP_END, reason)

# --- the two candidate single-RUN row tables (entry_row=0, records chained in order) ---
# Complete protocol (stimulus + 4-byte IDCODE readout), 24 records. A TMS/TDI change at
# edge c is applied by the RETIRE gpio write of the record whose last edge is c-1.
COMPLETE = [
  PHASE(3, final_pin=TMS_PIN, final_code=1),          # 0: c1-c3   retires TMS=0
  PHASE(1, final_pin=TMS_PIN, final_code=2),          # 1: c4      retires TMS=1
  PHASE(2, final_pin=TMS_PIN, final_code=1),          # 2: c5-c6   retires TMS=0
  PHASE(2, final_pin=TDI_PIN, final_code=1),          # 3: c7-c8   retires TDI=0 (IR bits 3,2)
  PHASE(2, final_pin=TDI_PIN, final_code=2),          # 4: c9-c10  retires TDI=1 (IR bit 1)
  PHASE(1, final_pin=TDI_PIN, final_code=1),          # 5: c11     retires TDI=0 (IR bit 0)
  PHASE(1, final_pin=TMS_PIN, final_code=2),          # 6: c12     retires TMS=1
  PHASE(3, final_pin=TMS_PIN, final_code=1),          # 7: c13-c15 retires TMS=0
  PHASE(2),                                           # 8: c16-c17
  load_collect(),                                     # 9
  PHASE(8, sample=True),                              # 10: c18-c25 byte 1
  rpush(),                                            # 11
  load_collect(),                                     # 12
  PHASE(8, sample=True),                              # 13: c26-c33 byte 2
  rpush(),                                            # 14
  load_collect(),                                     # 15
  PHASE(8, sample=True),                              # 16: c34-c41 byte 3
  rpush(),                                            # 17
  load_collect(),                                     # 18
  PHASE(8, sample=True, final_pin=TMS_PIN, final_code=2),  # 19: c42-c49 byte 4, retires TMS=1
  rpush(),                                            # 20
  PHASE(2, final_pin=TMS_PIN, final_code=1),          # 21: c50-c51 retires TMS=0
  PHASE(1),                                           # 22: c52
  endr(),                                             # 23
]
# Stimulus only (no IDCODE readout), 14 records:
STIM = [
  PHASE(3, final_pin=TMS_PIN, final_code=1),          # c1-c3   retires TMS=0
  PHASE(1, final_pin=TMS_PIN, final_code=2),          # c4      retires TMS=1
  PHASE(2, final_pin=TMS_PIN, final_code=1),          # c5-c6   retires TMS=0
  PHASE(2, final_pin=TDI_PIN, final_code=1),          # c7-c8   retires TDI=0
  PHASE(2, final_pin=TDI_PIN, final_code=2),          # c9-c10  retires TDI=1
  PHASE(1, final_pin=TDI_PIN, final_code=1),          # c11     retires TDI=0
  PHASE(1, final_pin=TMS_PIN, final_code=2),          # c12     retires TMS=1
  PHASE(3, final_pin=TMS_PIN, final_code=1),          # c13-c15 retires TMS=0
  PHASE(16),                                          # c16-c31
  PHASE(16),                                          # c32-c47
  PHASE(2, final_pin=TMS_PIN, final_code=2),          # c48-c49 retires TMS=1
  PHASE(2, final_pin=TMS_PIN, final_code=1),          # c50-c51 retires TMS=0
  PHASE(1),                                           # c52
  endr(),
]
assert len(COMPLETE) == 24 and len(STIM) == 14

# --- tick-level single-RUN simulator (paper model of the frozen core + TAP peer) ---
def simulate(table, label):
    pins = {TCK_PIN: 0, TMS_PIN: 1, TDI_PIN: 1}   # host initial_value (TCK low, TMS=1, TDI=1)
    st = 'TLR'; IR = 0; DR = IDCODE
    sd = 0; nbit = 0; collect = 0; rx = []; pending = None   # pending = uncommitted rx byte
    tick = 0; edges = []          # (c, TMS, TDI, pre_state)
    tdo_samples = []
    log = []
    def commit_pending():
        """rx_commit fires on the tick after rx_push (frozen RTL: collect cleared by commit)."""
        nonlocal pending, collect
        if pending is not None:
            b = pending
            rx.append(b); pending = None; collect = 0
            log.append(f"    rx_commit {b:#04x} -> rx[{len(rx)-1}] @t{tick+1}")
    def rising_edge():
        nonlocal st, IR, DR, sd, nbit
        c = len(edges) + 1
        pre = st
        tms = pins[TMS_PIN]; tdi = pins[TDI_PIN]
        tdo_bit = (DR >> 31) & 1 if pre == 'ShDR' else None
        if sample_at_edge:
            assert pre == 'ShDR' and tms == 0, f"edge {c}: sample in non-Shift-DR state {pre} (tms={tms})"
            tdo_samples.append(tdo_bit)
            sd = ((sd << 1) | tdo_bit) & 0xFF   # dir=1: bit_in -> [7]
            nbit = nbit + 1
            assert nbit <= 8
        # a scan register shifts only on Shift-xR + TMS=0 (exit edges do not shift)
        if pre == 'ShIR' and tms == 0:
            IR = ((IR << 1) | tdi) & 0xF
        if pre == 'ShDR' and tms == 0:
            DR = ((DR << 1) | tdi) & 0xFFFFFFFF
        st = TAP[pre][tms]
        edges.append((c, tms, tdi, pre, st))
    for idx, (rec, kind) in enumerate(table):
        commit_pending()
        if kind == 'SCALAR':
            op = (rec >> 111) & 0x1F
            arg = (rec >> 90) & 0xFFFFF
            tick += 2
            if op == OP_GPIO:
                pin = arg & 0x7; v = (arg >> 3) & 1
                assert pin != TCK_PIN, "TCK must come from PHASE records only"
                pins[pin] = v
                log.append(f"r{idx:02d} SCALAR gpio pin={pin} v={v} @t{tick}")
            elif op == OP_LOAD:
                assert pending is None and not collect, f"load while collect/pending active @r{idx}"
                sd, nbit, collect = 0, 0, 1
                log.append(f"r{idx:02d} SCALAR load(collect=1) @t{tick}")
            elif op == OP_RXPUSH:
                assert pending is None and collect and nbit == 8, f"rpush illegal state nbit={nbit} collect={collect} @r{idx}"
                pending = sd
                log.append(f"r{idx:02d} SCALAR rx_push {sd:#04x} (pending) @t{tick}")
            elif op == OP_END:
                log.append(f"r{idx:02d} SCALAR END reason={arg & 0xFF} @t{tick}")
                break
            else:
                raise AssertionError(f"unexpected op {op:#x}")
        else:
            pairs = ((rec >> 112) & 0xF) + 1
            sample = (rec >> 107) & 0xF == 5
            final_pin = (rec >> 98) & 0x7
            final_code = (rec >> 96) & 0x3
            for i in range(pairs):
                tick += 1; pins[TCK_PIN] = 0            # phase0 entry (TCK low), 10 ticks
                tick += 10
                tick += 1; pins[TCK_PIN] = 1            # phase1 entry (TCK high) = rising edge
                sample_at_edge = sample
                rising_edge()
                sample_at_edge = False
                tick += 10                              # phase1 duration
            if final_code:
                assert final_pin in (TMS_PIN, TDI_PIN)
                pins[final_pin] = (final_code == 2)
                log.append(f"r{idx:02d} PHASE retire gpio pin={final_pin} v={final_code==2} @t{tick}")
    # report
    tms_seq = "".join("1" if e[1] else "0" for e in edges)
    print(f"\n=== {label} ===")
    print(f"records={len(table)} TCK edges={len(edges)} ticks={tick}")
    print(f"TMS sequence matches V52: {tms_seq == V52}")
    sim_trace = ['TLR'] + [e[4] for e in edges]
    expected_trace = ['TLR','TLR','TLR','TLR','RTI','SDR','SIS','CIR','ShIR','ShIR','ShIR','ShIR','ShIR',
                      'Ex1IR','UpIR','SDR','CDR','ShDR'] + ['ShDR']*32 + ['Ex1DR','UpDR','RTI']
    print("sim state trace == canonical:", sim_trace == expected_trace)
    if sim_trace != expected_trace:
        for i,(a,b) in enumerate(zip(sim_trace, expected_trace)):
            if a != b: print(f"  state diverge at {i}: sim={a} canonical={b}")
    tdi_at = {e[0]: e[2] for e in edges if e[3] == 'ShIR'}
    print(f"TDI at internal IR shift edges: {[(c, tdi_at[c]) for c in sorted(tdi_at) if c in (9,10,11,12)]}")
    for i,(a,b) in enumerate(zip(tms_seq, V52)):
        if a != b:
            print(f"first TMS mismatch at edge {i+1}: table={a} V52={b}")
            print("table:", tms_seq)
            print("V52:  ", V52)
            break
    print(f"loaded IR = 0b{IR:04b} (expect 0b0010): {IR == 0b0010}")
    print(f"final TAP state: {st}")
    print(f"RX bytes: {[hex(b) for b in rx]}")
    expected = [0xC0, 0x00, 0x00, 0x01]
    print(f"RX == expected IDCODE bytes {expected}: {rx == expected}")
    return tms_seq, st, rx

sample_at_edge = False
if __name__ == "__main__":
    print("--- pinned-table replay of the literal 52-clock vector (declared start TLR) ---")
    states, ir_pre, dr_pre, ir_int, dr_int, tdo = check_vector(V52, "V52 (52-bit literal)")
    # state trace cross-check against the corrected-review trace file
    expected_trace = ['TLR','TLR','TLR','TLR','RTI','SDR','SIS','CIR','ShIR','ShIR','ShIR','ShIR','ShIR',
                      'Ex1IR','UpIR','SDR','CDR','ShDR'] + ['ShDR']*32 + ['Ex1DR','UpDR','RTI']
    print("state trace matches corrected-review file:", states == expected_trace)
    ir_seq = "".join(map(str, tdo[:4])); dr_seq = tdo
    print("TDO sample count (DR):", len(dr_seq), "first4:", ''.join(map(str, dr_seq[:4])))
    print()
    tms_c, st_c, rx_c = simulate(COMPLETE, "COMPLETE: 24-record single RUN (stimulus + 4-byte IDCODE readout)")
    tms_s, st_s, rx_s = simulate(STIM, "STIM: 14-record single RUN (stimulus only, no readout)")

# spot-check: 4 OpenOCD short_tms_seqs entries (LSB-first -> reverse) must replay to the target
def path_check(name, seq_lsb_first, frm, to):
    seq = seq_lsb_first[::-1]
    st = frm
    for ch in seq:
        st = TAP[st][int(ch)]
    ok = (st == to)
    print(f"path {name}: from={frm} tms={''.join(seq)} -> {st} (expect {to}) {'OK' if ok else 'FAIL'}")
    return ok
path_check("IDLE->DRSHIFT", "001", "RTI", "ShDR")
path_check("IDLE->IRSHIFT", "0011", "RTI", "ShIR")
path_check("RESET->DRSHIFT", "0010111", "TLR", "ShDR")
path_check("RESET->IRSHIFT", "0011011", "TLR", "ShIR")
path_check("DRSHIFT->IDLE", "011", "ShDR", "RTI")
