# Standard 16-state IEEE 1149.1 TAP oracle (CORRECTED).
# Supersedes jtag-first-failure-2026-12-02/tap-oracle.py, which inverted TMS=0/1 on
# Select-DR-Scan, Select-IR-Scan, Capture-DR and Capture-IR.
# Table derived from independently pinned sources (see SOURCES.md):
#   - OpenOCD v0.10.0, src/jtag/interface.c, tap_state_transition()  [primary]
#   - urJTAG (shuckc/urjtag @ a3b604f1), src/svf/svf.c, urj_svf_goto_state()  [cross-check]
# state -> (next on TMS=0, next on TMS=1)
TAP = {
 'Test-Logic-Reset': ('Run-Test/Idle',  'Test-Logic-Reset'),
 'Run-Test/Idle':    ('Run-Test/Idle',  'Select-DR-Scan'),
 'Select-DR-Scan':   ('Capture-DR',     'Select-IR-Scan'),
 'Capture-DR':       ('Shift-DR',       'Exit1-DR'),
 'Shift-DR':         ('Shift-DR',       'Exit1-DR'),
 'Exit1-DR':         ('Pause-DR',       'Update-DR'),
 'Pause-DR':         ('Pause-DR',       'Exit2-DR'),
 'Exit2-DR':         ('Shift-DR',       'Update-DR'),
 'Update-DR':        ('Run-Test/Idle',  'Select-DR-Scan'),
 'Select-IR-Scan':   ('Capture-IR',     'Test-Logic-Reset'),
 'Capture-IR':       ('Shift-IR',       'Exit1-IR'),
 'Shift-IR':         ('Shift-IR',       'Exit1-IR'),
 'Exit1-IR':         ('Pause-IR',       'Update-IR'),
 'Pause-IR':         ('Pause-IR',       'Exit2-IR'),
 'Exit2-IR':         ('Shift-IR',       'Update-IR'),
 'Update-IR':        ('Run-Test/Idle',  'Select-DR-Scan'),
}
def replay(tms, start='Test-Logic-Reset'):
    st = start; trail = [(0, start)]
    for i, b in enumerate(tms, 1):
        st = TAP[st][int(b)]
        trail.append((i, st))
    return trail

if __name__ == '__main__':
    VA = "11111011000001010000000000000000000000000000000001"      # published 50-bit (c69f495)
    VB = "111110101100001111100000000000000000000000000000000110"  # "corrected" 54-bit (edf1e43)
    SAN = "1110110000001110000000000000000000000000000000000110"   # 52-clock sanity path
    for name, v in (("A (50-bit published)", VA), ("B (54-bit corrected)", VB), ("sanity (52-clock)", SAN)):
        t = replay(v)
        n_ir = sum(1 for _, s in t[1:] if s == 'Shift-IR')
        n_dr = sum(1 for _, s in t[1:] if s == 'Shift-DR')
        print(f"{name}: final={t[-1][1]}  Shift-IR states={n_ir}  Shift-DR states={n_dr}")
    a = replay(VA); b = replay(VB); s = replay(SAN)
    assert a[-1][1] == 'Exit1-IR' and not any(x in ('Update-IR', 'Shift-DR') for _, x in a)
    assert b[-1][1] == 'Capture-IR' and not any(x in ('Shift-IR', 'Shift-DR') for _, x in b)
    assert s[-1][1] == 'Run-Test/Idle'
    print("assertions OK: A FAILs, B FAILs, sanity path PASSes (standard table).")
