# 16-state IEEE 1149.1 TAP oracle (paper reference).
# Transition on each TCK rising edge by TMS sampled at that edge. state -> (TMS=0 next, TMS=1 next)
TAP = {
 'Test-Logic-Reset': ('Run-Test/Idle', 'Test-Logic-Reset'),
 'Run-Test/Idle':    ('Run-Test/Idle', 'Select-DR-Scan'),
 'Select-DR-Scan':   ('Select-IR-Scan','Capture-DR'),
 'Capture-DR':       ('Exit1-DR',      'Shift-DR'),
 'Shift-DR':         ('Shift-DR',      'Exit1-DR'),
 'Exit1-DR':         ('Pause-DR',      'Update-DR'),
 'Pause-DR':         ('Pause-DR',      'Exit2-DR'),
 'Exit2-DR':         ('Shift-DR',      'Update-DR'),
 'Update-DR':        ('Run-Test/Idle', 'Select-DR-Scan'),
 'Select-IR-Scan':   ('Select-DR-Scan','Capture-IR'),
 'Capture-IR':       ('Exit1-IR',      'Shift-IR'),
 'Shift-IR':         ('Shift-IR',      'Exit1-IR'),
 'Exit1-IR':         ('Pause-IR',      'Update-IR'),
 'Pause-IR':         ('Pause-IR',      'Exit2-IR'),
 'Exit2-IR':         ('Shift-IR',      'Update-IR'),
 'Update-IR':        ('Run-Test/Idle', 'Select-DR-Scan'),
}
def replay(tms, start='Test-Logic-Reset'):
    st=start; trail=[(0,start)]
    for i,b in enumerate(tms,1):
        st = TAP[st][int(b)]
        trail.append((i,st))
    return trail
if __name__=='__main__':
    pub=[1]*5+[0,1,1,0]+[0]*4+[1,0,1,0]+[0]*32+[1]
    print('published 50-bit vector ->', replay(pub)[-1][1], '(FAIL: never reaches Update-DR)')
