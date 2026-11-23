#!/usr/bin/env python3
"""Read-only, no DUT. Separate ideal digital counterfactuals from archived controls."""
import argparse
import binascii
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
G4 = ROOT / 'evidence/G4'
G5 = ROOT / 'evidence/G5'
MODELS = HERE.parent / 'host-output-budget'
FIT = G5 / 'g504-sensitivity-2026-11-21/i2c-phase-fit'
PROBE = FIT / 'captures/observe-stable'
GOLD = G4 / 'g403-i2c-2026-11-17/tools/goldens/i2c400r'
S3 = G4 / 'g404-switching-2026-11-17/out/s3-full-baseline'
sha = lambda data: hashlib.sha256(data).hexdigest()
load = lambda path: json.loads(path.read_text())


def liberty(inputs):
    rows, checks = {}, {}
    model_ids = load(MODELS / 'inputs.json')
    for corner, archive_file in model_ids['model_paths'].items():
        p = MODELS / 'models' / Path(archive_file).name
        assert sha(p.read_bytes()) == model_ids['model_sha256'][p.name]
        lib = p.read_text()
        assert re.search(r'time_unit\s*:\s*"1ns"', lib)
        pins = dict(re.findall(r'pin\("uio_in\[(\d)\]"\) \{(.*?)^    \}', lib, re.M | re.S))
        assert set(pins) == set('01234567')
        rows[corner] = {}
        for pin, body in sorted(pins.items()):
            fields = {}
            for arc in body.split('timing() {')[1:]:
                assert 'related_pin : "clk";' in arc
                kind = re.search(r'timing_type : (setup|hold)_rising;', arc)[1]
                for edge, val in re.findall(r'(rise|fall)_constraint\(scalar\)\s*\{\s*values\("([-0-9.]+)"\)', arc):
                    assert kind+'_'+edge not in fields
                    fields[kind+'_'+edge] = D(val)
            assert len(fields) == 4
            rows[corner][pin] = fields
        # Nominal macro rising edges at -50, 0, +50 ns. Polarity is DATA polarity.
        p1 = rows[corner]['1']
        checks[corner] = {k: D(t) - p1[k] for k,t in
                          [('hold_fall',10),('setup_fall',40),('hold_rise',8),('setup_rise',42)]}
    assert len(rows) == 3 and all(v > 0 for r in checks.values() for v in r.values())
    return rows, checks


def vcd(path):
    header, data = path.read_text().split('$enddefinitions $end')
    assert '1ps' in header
    names = {i:n for i,n in re.findall(r'\$var \w+ \d+ (\S+) (\w+)', header)}
    events = {n:[] for n in names.values()}
    t = 0
    for l in data.splitlines():
        if l.startswith('#'):
            t = int(l[1:])
        elif l.startswith('b'):
            v,i = l[1:].split()
            events[names[i]].append((t, int(v,2) if set(v) <= set('01') else None))
    return events


def level(events, name, t):
    return next(v for time, v in reversed(events[name]) if time <= t)


def edges(events, name, bit):
    old = None
    for t,v in events[name]:
        new = None if v is None else (v >> bit) & 1
        if old is not None and new is not None and old != new:
            yield t,new
        old = new


def phase(data, n):
    w = int.from_bytes(data[16*n:16*n+16], 'little')
    def field(hi, lo):
        return (w >> lo) & ((1 << (hi-lo+1))-1)
    assert field(127,124) == 1
    parts = []
    for off in (48,0):
        parts.append(dict(duration=field(off+47,off+32),drive_at=field(off+31,off+24),
                          sample_at=field(off+23,off+16),pin=field(off+15,off+13),
                          cmd=field(off+12,off+11),gate=field(off+10,off+8),
                          origin=field(off+7,off+7),mode=field(off+6,off+5)))
    return dict(word=f'{w:032x}', dir=field(111,111),src=field(110,107),
                repeats=1+field(115,112), next=field(123,120),alt=field(119,116),phases=parts)


def writes(tb):
    out = bytearray()
    for n, v in re.findall(r"exchange\(8'h11, (\d+), 224'h([0-9a-f]+), 0\);", tb):
        raw = int(v,16).to_bytes(int(n),'little')
        assert raw[:2] == bytes([0x11,18]) and int.from_bytes(raw[2:4],'little') == len(out)
        assert binascii.crc_hqx(raw[:-2],65535) == int.from_bytes(raw[-2:],'little')
        out.extend(raw[4:-2])
    assert len(out) == 256
    return bytes(out)


def fast_case(freeze):
    case = next(c for c in freeze['sets']['baseline_loaded_programs']['cases'] if c['case']=='i2c-r400')
    image, pkg = (GOLD/'img.bin').read_bytes(), (GOLD/'img.img').read_bytes()
    assert pkg[7:] == image and sha(pkg) == case['image']['sha256']
    items = load(S3/'scenario.json')['items']
    at = items.index({'type':'peer_on','peer':'i2c_r400'})
    payloads = [x['payload'] for x in items[at+2:at+18] if x['op']==17]
    assert [int.from_bytes(bytes(p[:2]),'little') for p in payloads] == list(range(0,256,16))
    assert b''.join(bytes(p[2:]) for p in payloads) == image
    r = phase(image,6)
    assert (r['src'],r['dir'],r['repeats'],r['next'],r['alt']) == (3,0,8,7,7)
    a,b = r['phases']
    assert (a['cmd'],a['sample_at'],b['cmd'],b['sample_at'],b['mode']) == (1,255,3,0,0)
    assert all(p['pin']==p['gate']==p['origin']==0 and p['duration']==25 for p in (a,b))
    log = (S3/'native.log').read_text(); e = vcd(S3/'trace.vcd')
    runs = list(edges(e,'uo',6)); start, stop = runs[-2][0], runs[-1][0]
    rises = [t for t,lvl in edges(e,'raw_pins',0) if lvl and start<t<stop]
    assert len(rises) == 145 and (stop-start)//50000 == 8454
    t = rises[9]  # eight clocks plus ninth slot, then byte index 1 bit 7
    pre = {k:level(e,k,t-1) for k in ('raw_pins','pin_oe','pin_value','peer_oe','peer_val','observed_pins_g')}
    post = {k:level(e,k,t) for k in pre}
    assert pre['raw_pins'] & 3 == 2 and post['raw_pins'] & 3 == 3
    assert pre['pin_oe'] & 3 == 1 and post['pin_oe'] & 3 == 0
    assert pre['peer_oe'] & 2 and pre['peer_val'] & 2 and pre['observed_pins_g'] & 2
    assert 'DRV i2c_r400=15 b=1' in log and 'WAITEND run_i2c_r400 wt=8456 running=0 done=1 fault=0 ticks=8454 tx=0 rx=16 reason=01' in log
    frame = re.search(r'FRAME 329 status=00 len=10 result=([0-9a-f]{32})[0-9a-f]* crcok=1', log)[1]
    assert frame[2:4] == 'ff'
    return dict(raw_sha256=sha(image), row6=r, archive_run_ps=[start,stop], tenth_rise_ps=t,
                archive_pre=pre,archive_post=post,archive_result=frame,
                direct_top_one_changed_sample_byte1_hex=f'{int(frame[2:4],16)&127:02x}')


def addressed_case(inputs):
    k = inputs['zip_case']; tb = (PROBE/'tb.sv').read_text(); log = (PROBE/'run.log').read_text()
    with ZipFile(FIT/'captures/tt-stable.zip') as z:
        image = z.read(k+'image.bin'); raw_log=z.read(k+'run.log').decode()
        assert image == writes(tb) == writes(z.read(k+'tb.sv').decode())
    r = phase(image,9); r11 = phase(image,11)
    assert (r['dir'], r['src'], r['repeats'],r['next'],r['alt']) == (0,3,7,11,11)
    assert (r['phases'][0]['sample_at'],r['phases'][0]['mode'],r['phases'][0]['gate']) == (10,0,0)
    assert (r['phases'][1]['sample_at'],r['phases'][1]['mode'],r11['src']) == (95,3,10)
    captures = [tuple(map(int,m)) for m in re.findall(r'CAPTURE ps=(\d+) nbit=(\d) src=(\d+) raw=(\d) scl=(\d) serial=(\d) flag=(\d)',log)]
    assert len(captures)==16 and [x[1] for x in captures]==list(range(8))*2
    assert all(x[2:3]==(3,) and x[4]==1 and x[5]==x[3] if x[1]<7 else x[2]==10 and x[5]==x[6] for x in captures)
    e=vcd(PROBE/'trace.vcd'); t=captures[0][0]; assert (t-25000)%50000==0 and captures[0][3:6] == (1,1,1)
    planes = {n:level(e,n,t) for n in ('raw_pins','pin_oe','pin_value','peer_oe','peer_val')}
    assert planes['raw_pins'] & 3 == 3 and not (planes['pin_oe']|planes['peer_oe']) & 3
    assert not any(t-50000<=tick<=t+50000 for n in planes for tick,_ in e[n])
    scl_rise = max(ts for ts,v in edges(e,'raw_pins',0) if ts<t and v)
    assert t-scl_rise == 10*50000
    def receive(bits):
        return bytes(int(''.join(map(str,bits[i:i+8])),2) for i in (0,8)).hex()
    bits = [c[5] for c in captures]; control=receive(bits)
    assert control=='c369' and all('READ_RX offset=0 count=2 data='+control in s and s.count('crcok=1')==22 for s in (log,raw_log))
    def with_low_at(relative_start_ns):
        start = t + 1000*relative_start_ns
        # P1 is overridden at the macro input only. Leave F-source samples alone;
        # the pulse ends well before the next phase1 F capture.
        return receive([0 if x[2]==3 and start<=x[0]<start+48000 else x[5] for x in captures])
    changed = with_low_at(-40)
    off_sample = with_low_at(10)
    assert changed == '4369' and off_sample == control
    return dict(raw_sha256=sha(image),row9=r,row11=r11,sample_ps=t,preceding_scl_rise_ps=scl_rise,
                archive_vectors=planes,archive_read_hex=control,only_sample_changed_hex=changed,
                shifted_one_clock_control_hex=off_sample,pulse_at_macro_ps=[t-40000,t+8000])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-rejection',action='store_true')
    args=parser.parse_args(); inputs=load(HERE/'inputs.json')
    for name,digest in inputs['repo_sha256'].items():
        assert sha((ROOT/name).read_bytes()) == digest, name
    freeze=load(G4/'g407-freeze-20261118/freeze-manifest.json')
    provenance=load(MODELS/'provenance.json'); assert provenance['commit']==inputs['target']
    assert all(provenance['matching_flow_rtl_sha256'][f['name']] == f['sha256'] for f in freeze['sets']['rtl_and_reviewed_semantics']['files'])
    rows,checks=liberty(inputs); frozen=fast_case(freeze); addressed=addressed_case(inputs)
    rejected=(addressed['only_sample_changed_hex']==addressed['archive_read_hex'] and frozen['direct_top_one_changed_sample_byte1_hex']=='ff')
    print(json.dumps(dict(target=inputs['target'], units='ns unless _ps',models=rows,slack_ns=checks,
                          relative_macro_threshold_ns=[-40,8],nominal_period_ns=50,pulse_width_ns=48,
                          frozen_fast=frozen,separate_standard_image=addressed,
                          digital_single_sample_rejects_witness=rejected),indent=2,default=str))
    return 2 if args.require_rejection and not rejected else 0


if __name__=='__main__':
    raise SystemExit(main())
