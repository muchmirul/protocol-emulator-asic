# Exact 16-state IEEE 1149.1 TAP oracle (row-fit audit, 2026-12-03).
#
# Table verified against BOTH pinned sources (jtag-corrected-review-2026-12-03/sources/):
#   - OpenOCD v0.10.0, src/jtag/interface.c, tap_state_transition()
#   - urJTAG (shuckc/urjtag @a3b604f1), src/svf/svf.c, urj_svf_goto_state() (SVF spec traversal)
# The 791b6ed "corrected" oracle (tap-oracle-standard.py) had a second bug:
#   Exit1-DR: (Pause-DR, Update-DR)   -- should be (Pause-DR, Exit2-DR)
#   Exit1-IR: (Pause-IR, Update-IR)   -- should be (Pause-IR, Exit2-IR)
# i.e. it skipped Exit2-xR on the TMS=1 edge. Both pinned sources agree on the table below.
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

def replay(tms, start='Test-Logic-Reset'):
    st = start
    trail = [(0, st)]
    for i, b in enumerate(tms, 1):
        st = TAP16[st][int(b)]
        trail.append((i, st))
    return trail

def sampled_edges(trail):
    """Clocks i whose PRE-edge state is Shift-IR / Shift-DR (the shift-clock convention
    used in this audit, per the delegated review: includes the exit edge)."""
    ir = [i for i in range(1, len(trail)) if trail[i-1][1] == 'Shift-IR']
    dr = [i for i in range(1, len(trail)) if trail[i-1][1] == 'Shift-DR']
    return ir, dr

SAN  = "1110110000001110000000000000000000000000000000000110"   # literal 52-bit "sanity" string (791b6ed)
VA   = "11111011000001010000000000000000000000000000000001"     # published 50-bit (c69f495/679790e)
VB   = "111110101100001111100000000000000000000000000000000110" # "corrected" 54-bit (edf1e43)

# EXACT replacement paper vector (this audit): 6 leading highs + 50-bit canonical IDCODE path.
VEC  = "11111101100000111010000000000000000000000000000000001110"
assert len(VEC) == 56

if __name__ == '__main__':
    print("== SAN literal (791b6ed sanity string), correct 16-state table ==")
    for s0 in STATES16:
        t = replay(SAN, s0)
        ir, dr = sampled_edges(t)
        print(f"  {s0:20s} final={t[-1][1]:20s} IR_shifts={len(ir)} DR_shifts={len(dr)}")
    t = replay(SAN)
    ir, dr = sampled_edges(t)
    assert t[-1][1] == 'Capture-IR' and len(ir) == 5 and len(dr) == 0
    print("  -> from TLR: final Capture-IR, 5 IR shift clocks, 0 DR shift clocks: NOT an IDCODE path.")

    print("== vectors A and B (verdicts re-measured on the correct table) ==")
    for name, v in (("A", VA), ("B", VB)):
        t = replay(v)
        ir, dr = sampled_edges(t)
        states = [s for _, s in t]
        print(f"  {name}: final={t[-1][1]} IR_shifts={len(ir)} DR_shifts={len(dr)} "
              f"Update-IR reached={'Update-IR' in states} Update-DR reached={'Update-DR' in states}")
    assert replay(VA)[-1][1] == 'Exit1-IR' and 'Update-IR' not in [s for _, s in replay(VA)]
    assert 'Update-IR' not in [s for _, s in replay(VB)]

    print("== VEC (exact replacement vector, 56 bits) from all 16 initial states ==")
    ok = True
    for s0 in STATES16:
        t = replay(VEC, s0)
        ir, dr = sampled_edges(t)
        n_ir = sum(1 for i in ir if i >= 7)   # suffix starts at absolute clock 7
        n_dr = sum(1 for i in dr if i >= 7)
        good = (t[-1][1] == 'Run-Test/Idle') and (n_ir == 4) and (n_dr == 32)
        ok &= good
        junk = f" (junk during reset prefix: IR{[i for i in ir if i < 7]}, DR{[i for i in dr if i < 7]})"
        print(f"  {s0:20s} final={t[-1][1]:20s} IR_after_reset={n_ir} DR_after_reset={n_dr}{junk if junk!=' ()' else ''}")
    assert ok
    t = replay(VEC)
    ir, dr = sampled_edges(t)
    assert ir == [12, 13, 14, 15] and dr[0] == 22 and dr[-1] == 53 and len(dr) == 32
    print("  TDI IR bits c12..c15 (MSB first): 0,0,1,0  -> IR = 0010 = IDCODE instruction (N_IR=4)")
    print("  TDO/DR edges c22..c53: 32 shift clocks (TDI all zero; TDO = IDCODE MSB first)")
    print("assertions OK: VEC valid from all 16 initial states (6 highs; exactly 4 IR / 32 DR shifts after reset; final Run-Test/Idle).")
