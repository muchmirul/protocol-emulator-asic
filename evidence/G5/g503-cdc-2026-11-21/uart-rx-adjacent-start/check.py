"""Exact edge arithmetic for 16 adjacent FF frames. Not an RTL simulation."""
from fractions import Fraction as F
from math import ceil
from pathlib import Path
import binascii
import hashlib
import json

here = Path(__file__).resolve().parent
fit = here.parent / 'uart-rx-first-byte-fit'
manifest = {name: digest for digest, name in (l.split(maxsplit=1) for l in (fit/'manifest.sha256').read_text().splitlines())}
def checked(name):
    raw = (fit/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest[name]
    return raw
image = checked('image/image.bin')
assert binascii.crc_hqx(image, 0xffff) == 0x1f6d
assert hashlib.sha256(image).hexdigest() == 'e6c9004bc8e2e46df659433df4e24b91c8cc32ef91702ce15497e2138ba5f111'
program = json.loads(checked('image/program.json'))['rows']
log = checked('capture/after_start_ok.log').decode().splitlines()
assert 'RUN 1127 0 16 0' in log and any(l.startswith('START_OK 1126 ') for l in log)
# Derive offsets from the existing successful capture, not from a new DUT run.
wait = [list(map(int, l.split()[1:3])) + [l.split()[-1]] for l in log if l.startswith('WAIT ')]
h0 = next(t for t,b,pc in wait if pc == 'a0' and b == 0)
ready = next(t for t,b,pc in wait if pc == '30') - h0
samples = [int(l.split()[1])-h0 for l in log if l.startswith('SHIFT ') and l.split()[-1]=='0']
hi_checks = [t-h0 for t,b,pc in wait if pc=='50' and b==1][:2]
assert h0==38 and ready==1682 and samples==list(range(261,1480,174))
assert hi_checks==[1585,1587]
assert program[10]['stable_ticks']==117 and program[3]['stable_ticks']==155
assert program[1]['value']==16 and program[7]['offset']==239950

def check_case(period, displacement, first):
    # first = actual first falling edge measured from S. The grid is shifted
    # back by displacement; each falling/rising edge is displaced +d/-d.
    assert displacement <= period/50
    rows = []
    next_wait = 1+h0  # R = S+1
    for i in range(16):
        fall = first + 10*i*period
        rise = fall + period - 2*displacement  # FF: only start is low
        assert fall.denominator != 1 and rise.denominator != 1
        h = max(next_wait, ceil(fall))
        need = 1 + program[10 if not rows else 3]['stable_ticks']
        low = ceil(rise)-h
        accepted = low >= need
        row = dict(frame=i+1, fall=str(fall), rise=str(rise), first_low=h,
                   last_low=ceil(rise)-1, low_samples=low, required=need, start_qualified=accepted)
        if accepted:
            for k,offset in enumerate(samples):
                # Even away from FF's two visible edges, the samples lie inside
                # the numbered data cells. Use the actual rise for bit 0.
                left = rise if k==0 else fall+(k+1)*period-displacement
                right = fall+(k+2)*period-displacement
                assert left < h+offset < right
            assert fall+9*period-displacement < h+hi_checks[0] <= h+hi_checks[1] < fall+10*period
            row['commit'] = h+1607
            next_wait = h+ready
        rows.append(row)
    count = sum(r['start_qualified'] for r in rows)
    return dict(period_clocks=str(period), edge_displacement_clocks=str(displacement),
                actual_first_start_from_S=str(first), rx_count=count,
                predicted_reason='01' if count==16 else '11',
                terminal_from_S=next_wait if count==16 else 1+program[7]['offset'],frames=rows)
period = F(19998000, 116928)
edge = F(27,8)
first = F(1,8)
# Controls keep the same fast peer and local clock; change one quantity.
results = dict(bounded_jitter=check_case(period,edge,first),
               zero_jitter=check_case(period,F(0),first),
               later_first_start=check_case(period,edge,first+1000))
print(json.dumps(results,indent=2))
