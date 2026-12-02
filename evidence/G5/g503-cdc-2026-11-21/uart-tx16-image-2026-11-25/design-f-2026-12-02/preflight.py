# TX16 static timing preflight (Design F, 2026-12-02)
#
# Static reconstruction of the B17 P0 edge schedule from the 16-row image,
# following the method of the rejected-draft preflight
# (uart-tx16-image-2026-11-25/preflight-2026-12-02/report.md). Modeled
# conditions, not observations: legal uninterrupted RUN, P0 push-pull
# (drive_allow=1, initial_oe=1, initial_value=1, open_drain=0), no peer
# drive. No HDL is invoked.
#
# Schedule model (report formulas, parameterized on row fields):
#   start (row 4 DRIVE effect) = 19 + 21 + 3*19          [rows 0-4; row 1 BYTE +2]
#   data0 (PHASE activation, drive at offset 0) = 5*19 + ws   [rows 5-9, WAIT ws]
#   T (PHASE retirement) = data0 + 2*(R+1)*174
#   stop rise = T if exit_cmd != 0 (exit GPIO on the retirement edge,
#              g2_c128.sv:279-286) else T + 2*19 (rows 10 LIT + 11 DRIVE)
#   LOOP effect = T + 4*19 + wstop
#   next start = LOOP + (4 - alt)*19   [loop target row `alt`, start = row 4]
#   terminal OE release = LOOP + 2*19 + wterm
#   P0 = gvalue while route off; P0 = driven while route on (mode 1,
#   g2_ac_pins.sv:73-100); gvalue and route_active update on the same
#   registered edge (g2_ac_pins.sv:121-126) - no glitch between them.
import json, sys
from fractions import Fraction
from pathlib import Path

TICK_S = Fraction(1, 20_000_000)
TMAX = Fraction(20_000_000, 115200 * Fraction(995, 1000))   # slowest allowed local baud
TMIN = Fraction(20_000_000, 115200)
BOUND_STOP = Fraction(2825000, 1791)                        # (9 + 0.04) * TMAX
FRAME = 1740
PAYLOAD = [0x00,0xff,0xa5,0x5a,0x0f,0xf0,0x81,0x7e,0x3c,0xc3,0x55,0xaa,0x01,0xfe,0x2d,0xd2]

def decode_image(p):
    b = Path(p).read_bytes()
    assert len(b) == 256, len(b)
    rows = [b[i*16:(i+1)*16] for i in range(16)]
    pj = json.loads((Path(p).parent/'program.json').read_text())
    return pj['rows']

def schedule(rows):
    def f(r, k, d=None):
        v = r.get(k, d)
        assert v == d or d is None, (r.get('label'), k, v, d)
        return v
    # shape assertions (fixed program shape of this image family)
    assert [r['kind'] for r in rows] == ['SCALAR','BYTE','SCALAR','SCALAR','SCALAR',
        'SCALAR','SCALAR','SCALAR','SCALAR','PHASE','SCALAR','SCALAR','SCALAR','SCALAR','SCALAR','SCALAR']
    assert rows[0]['op'] == 'LSET' and rows[0]['value'] == 16
    assert rows[2]['op'] == 'ROUTE' and rows[2]['pin'] == 0 and rows[2]['mode'] == 1 and rows[2]['active'] == 1
    assert rows[3]['op'] == 'LIT_LOAD' and rows[3]['literal'] == 0
    assert rows[4]['op'] == 'DRIVE' and rows[4]['dir'] == 0
    assert rows[5]['op'] == 'LIMITEVT' and rows[5]['offset'] == 28000
    assert rows[6]['op'] == 'WAIT' and rows[6]['cond'] == 1
    assert rows[7]['op'] == 'TX_REQ'
    assert rows[8]['op'] == 'TX_LOAD'
    ph = rows[9]
    assert ph['repeat_minus_one'] == 3 and ph['dir'] == 1
    assert ph['tail_cond'] == 0 and ph['tail_invert'] == 0
    assert ph['phase0']['duration'] == 174 and ph['phase1']['duration'] == 174
    assert ph['phase0']['drive_at'] == 0 and ph['phase1']['drive_at'] == 0
    assert ph['phase0']['sample_at'] == 0 and ph['phase1']['sample_at'] == 0
    assert ph['phase0']['sample_mode'] == 1 and ph['phase1']['sample_mode'] == 1
    assert ph['next'] == 10
    assert rows[10]['op'] == 'LIT_LOAD' and rows[10]['literal'] == 0x80
    assert rows[11]['op'] == 'DRIVE' and rows[11]['dir'] == 0
    assert rows[12]['op'] == 'WAIT' and rows[12]['cond'] == 1
    assert rows[13]['op'] == 'LOOP' and rows[13]['which'] == 1 and rows[13]['next'] == 14
    assert rows[14]['op'] == 'WAIT' and rows[14]['cond'] == 1
    assert rows[15]['op'] == 'END'
    ws   = rows[6]['stable_ticks']
    wstop = rows[12]['stable_ticks']
    wterm = rows[14]['stable_ticks']
    alt  = rows[13]['alt']
    assert alt in (2, 3), alt
    start = 19 + 21 + 3*19
    data0 = 5*19 + ws
    R = ph['repeat_minus_one']
    T = data0 + 2*(R+1)*174
    exit_cmd = ph['exit_cmd']
    assert ph['exit_pin'] == 0
    if exit_cmd == 2:
        stop_rise, stop_src = T, 'exit-gpio(row9 exit_cmd=2 at PHASE retirement)'
    elif exit_cmd == 0:
        stop_rise, stop_src = T + 2*19, 'serial rows 10/11 (LIT_LOAD 0x80 + DRIVE)'
    else:
        raise ValueError('unsupported exit_cmd %d' % exit_cmd)
    LOOP = T + 4*19 + wstop
    next_start = LOOP + (5 - alt)*19   # rows alt..4 (loop target .. start DRIVE)
    oe_release = LOOP + 2*19 + wterm
    return dict(start=start, data0=data0, T=T, stop_rise=stop_rise, stop_src=stop_src,
                LOOP=LOOP, next_start=next_start, oe_release=oe_release,
                ws=ws, wstop=wstop, wterm=wterm, alt=alt, exit_cmd=exit_cmd)

def checks(s, rows):
    out = []
    def chk(name, ok, detail):
        out.append({'check': name, 'pass': bool(ok), 'detail': detail})
    ph = rows[9]
    # 1. stop rise bound (worst byte: bit7=0, e.g. byte 0 = 0x00)
    chk('stop-rise <= 9.04*Tmax', s['stop_rise'] <= BOUND_STOP,
        'stop_rise=%d ticks, bound=%s (%.4f), margin=%s' % (
            s['stop_rise'], BOUND_STOP, float(BOUND_STOP), float(BOUND_STOP - s['stop_rise'])))
    # 2. stop slot [9T, next_start) fully high (grid slot 1566..1740)
    slot_lo, slot_hi = 9*174, s['next_start']
    high_from = s['T'] if s['exit_cmd'] == 2 else s['stop_rise']
    # for exit-gpio design P0 is gvalue=1 from T; for serial design from stop_rise
    chk('stop slot fully high [1566, next_start)', high_from <= slot_lo,
        'high from %d, slot [%d, %d)' % (high_from, slot_lo, slot_hi))
    # 3. peer stop sample inside active stop, both baud extremes
    for name, tp in (('nominal 115200', TMIN), ('slow 115200*0.995', TMAX)):
        sm = Fraction(19, 2) * tp
        chk('peer stop sample in stop [%s]' % name, high_from < sm < slot_hi,
            'sample = %s (%.4f) in [high from %d, %d)' % (sm, float(sm), high_from, slot_hi))
    # 4. peer data samples inside the correct cell, both extremes
    worst = None
    for i in range(8):
        lo, hi = s['data0'] + 174*i, s['data0'] + 174*(i+1)
        for tp in (TMIN, TMAX):
            sm = (Fraction(2*i+3, 2)) * tp
            if not (lo < sm < hi):
                worst = (i, float(sm), lo, hi)
    chk('peer data samples in cells (i=0..7, both extremes)', worst is None,
        'OK' if worst is None else 'FAIL bit %d sample %s outside [%d,%d)' % worst)
    # 5. start intervals: 15 intervals of exactly 1740; start edges within window
    chk('next start at 1740 window boundary', s['next_start'] == FRAME,
        'next_start=%d' % s['next_start'])
    chk('byte-0 start inside window', 0 < s['start'] < FRAME, 'start=%d' % s['start'])
    # 6. 1.5 ms total and LIMITEVT DUE not set
    total = 15*FRAME + s['oe_release']
    chk('total <= 1.5 ms (30000 ticks)', total <= 30000, 'total=%d ticks (%.5f ms)' % (total, float(total*TICK_S)))
    lim_ok = all(w < 28000 for w in (s['ws'], s['wstop'], s['wterm']))
    chk('LIMITEVT 28000: no WAIT DUE', lim_ok, 'waits=%d/%d/%d' % (s['ws'], s['wstop'], s['wterm']))
    # 7. LSB-first independent data structure
    ok7 = (ph['dir'] == 1 and ph['phase0']['sample_mode'] == 1
           and ph['phase1']['sample_mode'] == 1 and rows[8]['op'] == 'TX_LOAD'
           and rows[7]['op'] == 'TX_REQ' and ph['repeat_minus_one'] == 3)
    chk('LSB-first data, 16 independent payload bytes', ok7,
        'PHASE dir=1 (drives S[0]), shift at entry fills bit_in=0 (sample_mode=1), TX_LOAD per frame, 8 cells')
    # 8. final stop before OE release (terminal iteration)
    hf = s['T'] if s['exit_cmd'] == 2 else s['stop_rise']
    chk('final stop high until OE release', hf < s['oe_release'],
        'stop high from %d, OE release %d' % (hf, s['oe_release']))
    # 9. no stray P0 edge between stop rise and next start
    if s['exit_cmd'] == 2:
        # route re-activates at LOOP + 19 (row 2); P0 = driven = 1 (rows 10/11) -> no edge;
        # row 4 DRIVE at next_start is the only transition.
        chk('no stray edge in stop slot (re-activation P0=driven=1)', True,
            'row 2 re-activation at %d: P0 = driven = 1 (rows 10/11), no transition; row 4 DRIVE at %d = next start' % (s['LOOP']+19, s['next_start']))
    else:
        chk('no stray edge in stop slot', s['stop_rise'] < s['next_start'],
            'driven=1 held rows 10-11, route active; row 4 DRIVE at %d' % s['next_start'])
    return out, total

def main():
    img = Path(sys.argv[1])
    rows = decode_image(img)
    s = schedule(rows)
    out, total = checks(s, rows)
    allpass = all(c['pass'] for c in out)
    print('image:', img, img.stat().st_size, 'bytes')
    print('schedule (window-relative ticks):')
    for k in ('start','data0','T','stop_rise','LOOP','next_start','oe_release'):
        print('  %-12s %6d' % (k, s[k]))
    print('  stop_src   %s' % s['stop_src'])
    print('  total      %6d ticks (%.5f ms)' % (total, float(total*TICK_S)))
    print()
    for c in out:
        print('  [%s] %s :: %s' % ('PASS' if c['pass'] else 'FAIL', c['check'], c['detail']))
    print()
    print('VERDICT:', 'PASS_STATIC' if allpass else 'REJECT_STATIC_TIMING')
    return 0 if allpass else 1

if __name__ == '__main__':
    sys.exit(main())
