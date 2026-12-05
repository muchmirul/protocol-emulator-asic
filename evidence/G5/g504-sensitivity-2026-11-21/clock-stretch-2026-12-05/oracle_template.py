#!/usr/bin/env python3
"""G5.04 Gap A release-relative 22,000-edge per-wait expiry oracle.

Independent per-wait counter: counts core clock edges on the VCD from the pinned
SCL OE-release (DUT releases SCL drive while the peer still holds SCL Low) and
asserts the gate-expiry fault at exactly entry + 22,000 edges (out-of-bound) or
no spurious expiry inside the legal window (in-bound control). Cross-asserts the
WAITEND terminal from native.log and pins the exact image (SHA-256 + per-row
words), phase entry offset, OE release, sampled SCL, and terminal fault.

Pins (provenance: GA1 legacy run, frozen B17, same evidence directory):
  P_T0_PS=25000, P_PERIOD_PS=50000 (`timescale 1ns/1ps`; posedges at 25+50k ns)
  P_RUNSTART_ABS=1062 (re-verified per run from native.log RUNSTART line)
  P_OE_DROP_REL=536 (first pin_oe[0] 1->0 after RUNSTART; re-verified per run from VCD)
  P_ALERT_TO_TERM=-1 (ALERT posedge == RUNSTART + WAITEND.ticks - 1; from GA1:
                      ALERT abs 101,061, WAITEND ticks 100,000, RUNSTART abs 1,062)
  K = gated-phase entry minus OE-drop (frozen-B17 constant, pinned from measurement/)
  T_POST = window-end to terminal run ticks (frozen-B17 constant, pinned from measurement/)
"""
import json, re, sys, bisect, hashlib
from pathlib import Path

P_T0_PS = 25_000
P_PERIOD_PS = 50_000
P_RUNSTART_ABS = 1062
P_OE_DROP_REL = 536
P_ALERT_TO_TERM = -1
K = None  # filled after measurement
T_POST = None  # filled after measurement
IMG_SHA = "c0a27157becb287929e34fc21c32075fecefb06d2813c7bcb8da26e55265179e"
IMG_CRC = 0x2681
WCFG_WORD = 0x21b82af800000000000000000000000
GPHASE_WORD = 0x1870000000010000000055f0ffff1a00
LEGACY_ROWS = {0: 1334420353302512625515971026666651648, 16: 2785791058607863560734101193048981504, 32: 4156433655064170145204746709926674432, 48: 48197495589349537461834332175985541120, 64: 28366004516036478824738841569819367456, 80: 8393347891628589490085631714570272768, 96: 9805652627246542290762884516925145088, 112: 11267284185496456032481937584205856768, 128: 12630262128193008834966516719213871104, 144: 56671324062478376151596102185272737792, 160: 36839832989165317514500611579106564128, 176: 59506967184345708890227319493068062720, 192: 17002176064510233108908490504930328576}

def crc16(data, init=0xFFFF):
    c = init
    for byte in data:
        for b in range(7, -1, -1):
            c = ((c << 1) ^ 0x1021) if ((c >> 15 & 1) ^ ((byte >> b) & 1)) else (c << 1)
            c &= 0xFFFF
    return c

def image_from_spec(spec):
    img = bytearray()
    for it in spec['items']:
        if it['type'] == 'frame' and it['op'] == 17:
            img += bytes(it['payload'][2:18])
    return bytes(img)

def check_image(spec):
    errs = []
    img = image_from_spec(spec)
    sha = hashlib.sha256(img).hexdigest()
    if sha != IMG_SHA: errs.append(f"image sha {sha[:16]} != pinned {IMG_SHA[:16]}")
    if crc16(img) != IMG_CRC: errs.append(f"image crc16 {crc16(img):#06x} != {IMG_CRC:#06x}")
    for i in range(13):
        w = int.from_bytes(img[i*16:(i+1)*16], 'little')
        if i == 1 and w != WCFG_WORD: errs.append(f"row1 word {w:#x} != WCFG pinned {WCFG_WORD:#x}")
        if i == 7 and w != GPHASE_WORD: errs.append(f"row7 word {w:#x} != gated-PHASE pinned {GPHASE_WORD:#x}")
        if i not in (1, 7) and w != LEGACY_ROWS.get(i*16):
            errs.append(f"row{i} word {w:#x} != legacy pinned {hex(LEGACY_ROWS.get(i*16, 0))}")
    for it in spec['items']:
        if it['type'] == 'frame' and it['op'] == 16:
            p = it['payload']
            if p[0] != 0xC3 or p[1] != 0x28: errs.append(f"op16 arch {p[1]:#02x}{p[0]:#02x} != 0xC128")
            if p[3] != 208 or p[4] != 0: errs.append("op16 len != 208")
            if (p[7] | (p[8] << 8)) != IMG_CRC: errs.append("op16 crc bytes != image crc16")
    return errs

def parse_log(path):
    txt = Path(path).read_text()
    d = {}
    m = re.search(r'RUNSTART tick=(\d+)', txt)
    d['runstart'] = int(m.group(1)) if m else None
    m = re.search(r'WAITEND \S+ wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=(\w+)', txt)
    if m:
        d['waitend'] = dict(wt=int(m.group(1)), running=int(m.group(2)), done=int(m.group(3)),
                            fault=int(m.group(4)), ticks=int(m.group(5)), tx=int(m.group(6)),
                            rx=int(m.group(7)), reason=m.group(8))
    m = re.search(r'STRETCH \S+ byte=(\d+) ticks=(\d+)', txt)
    d['stretch'] = int(m.group(2)) if m else None
    d['finish'] = bool(re.search(r'\$finish', txt))
    return d

def parse_vcd(path):
    varcode = {}
    events = {}
    t = 0
    in_header = True
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if in_header:
                if line.startswith('#'):
                    in_header = False
                    t = int(line[1:])
                elif line.startswith('$var'):
                    parts = line.split()
                    varcode[parts[3]] = (parts[4], int(parts[2]))
                continue
            if line.startswith('#'):
                t = int(line[1:])
            elif line.startswith('$'):
                continue
            elif len(line) > 1 and line[-1] in varcode:
                code = line[-1]
                name, width = varcode[code]
                s = line[0:-1]
                if s.startswith('b'): s = s[1:]
                if width > 1:
                    if s and s[0] not in 'xXzZ': v = int(s, 16)
                    else: continue
                else:
                    if s[0] in '01': v = int(s[0])
                    else: continue
                events.setdefault(name, []).append((t, v))
    return {k: (v, [e[0] for e in v]) for k, v in events.items()}

def val_before(store, t_ps):
    (evs, ts) = store
    i = bisect.bisect_right(ts, t_ps - 1)
    return evs[i-1][1] if i > 0 else None

def val_after(store, t_ps):
    (evs, ts) = store
    i = bisect.bisect_right(ts, t_ps)
    return evs[i-1][1] if i > 0 else None

def posedge_time(tick):
    return P_T0_PS + P_PERIOD_PS * tick

def main(outdir, mode):
    outdir = Path(outdir)
    spec = json.loads((outdir / 'scenario.json').read_text())
    errs = check_image(spec)
    log = parse_log(outdir / 'native.log')
    if log.get('runstart') != P_RUNSTART_ABS:
        errs.append(f"RUNSTART {log.get('runstart')} != pinned {P_RUNSTART_ABS}")
    if not log.get('waitend'):
        errs.append("no WAITEND in native.log")
        return {'pass': False, 'errors': errs, 'oracle': 'gapA-22k'}
    if not log.get('finish'):
        errs.append("no $finish in native.log")
    ev = parse_vcd(outdir / 'trace.vcd')
    need = ('pin_oe', 'observed_pins_g', 'alert', 'peer_oe')
    missing = [n for n in need if n not in ev]
    if missing:
        errs.append(f"VCD missing variables: {missing}")
        return {'pass': False, 'errors': errs, 'oracle': 'gapA-22k'}
    runstart_abs = P_RUNSTART_ABS
    # OE drop: first posedge after RUNSTART with pin_oe[0] 1->0
    oe_drop_tick = None
    for tick in range(runstart_abs, runstart_abs + 2000):
        tp = posedge_time(tick)
        if val_before(ev['pin_oe'], tp) is None: continue
        if (val_before(ev['pin_oe'], tp) & 1) == 1 and (val_after(ev['pin_oe'], tp) & 1) == 0:
            oe_drop_tick = tick
            break
    if oe_drop_tick is None:
        errs.append("no SCL OE drop (pin_oe[0] 1->0) after RUNSTART")
        return {'pass': False, 'errors': errs, 'oracle': 'gapA-22k'}
    oe_rel = oe_drop_tick - runstart_abs
    if oe_rel != P_OE_DROP_REL:
        errs.append(f"OE drop at run-relative {oe_rel} != pinned {P_OE_DROP_REL}")
    fault_edge = oe_drop_tick + (K + 22000)
    we = log['waitend']
    alert_ev = ev['alert'][0]
    rise = [t for t, v in alert_ev if v == 1]
    if mode == 'out':
        want = dict(fault=1, done=0, ticks=P_OE_DROP_REL + K + 22000, tx=1, rx=0, reason='11')
        for k2, v2 in want.items():
            if we.get(k2) != v2: errs.append(f"WAITEND {k2}={we.get(k2)} != {v2}")
        if log.get('stretch') != 40000: errs.append(f"STRETCH ticks {log.get('stretch')} != 40000")
        fe = posedge_time(fault_edge)
        if rise and rise[0] != fe:
            got_tick = (rise[0] - P_T0_PS) // P_PERIOD_PS if rise else None
            errs.append(f"ALERT rise at abs tick {got_tick} (run-rel {got_tick - runstart_abs if got_tick is not None else None}) != pinned entry+22000 abs {fault_edge} (run-rel {fault_edge - runstart_abs})")
        if not rise:
            errs.append("ALERT never rose (no fault observed on waveform)")
        s = val_before(ev['observed_pins_g'], fe)
        if s is not None and (s & 1) != 0:
            errs.append("sampled SCL at fault edge = 1 (expected 0, slave still stretching)")
        po = val_before(ev['peer_oe'], fe)
        if po is not None and (po & 1) != 1:
            errs.append(f"peer OE[0] at fault edge = {po & 1} (expected 1, peer holding SCL Low)")
        if (runstart_abs + we['ticks'] + P_ALERT_TO_TERM) != fault_edge:
            errs.append(f"WAITEND ticks {we['ticks']} vs ALERT edge: pinned relation fails ({runstart_abs}+{we['ticks']}+({P_ALERT_TO_TERM}) != {fault_edge})")
    else:
        want = dict(fault=0, done=1, ticks=P_OE_DROP_REL + K + 22000 + T_POST, tx=2, rx=0, reason='01')
        for k2, v2 in want.items():
            if we.get(k2) != v2: errs.append(f"WAITEND {k2}={we.get(k2)} != {v2}")
        if log.get('stretch') != 20000: errs.append(f"STRETCH ticks {log.get('stretch')} != 20000")
        if rise:
            errs.append(f"ALERT rose at abs {rise[0]} (run-rel {(rise[0] - P_T0_PS) // P_PERIOD_PS - runstart_abs}) — spurious expiry in legal window")
        window_end = oe_drop_tick + (K + 22000)
        release_tick = None
        for tick in range(oe_drop_tick + 1, window_end + 1):
            tp = posedge_time(tick)
            if val_after(ev['observed_pins_g'], tp) is not None and (val_after(ev['observed_pins_g'], tp) & 1) == 1:
                release_tick = tick
                break
        if release_tick is None:
            errs.append("SCL never observed High inside the 22000-edge window (gate never opened)")
        else:
            if (val_before(ev['observed_pins_g'], posedge_time(window_end)) & 1) != 1:
                errs.append("sampled SCL at window end = 0 (expected 1, released in window)")
    return {'pass': not errs, 'errors': errs, 'oracle': 'gapA-22k',
            'oe_drop_rel': oe_rel, 'entry_rel': oe_rel + K,
            'fault_edge_rel': (fault_edge - runstart_abs) if mode == 'out' else None,
            'alert_rise_rel': (((rise[0] - P_T0_PS) // P_PERIOD_PS) - runstart_abs) if rise else None,
            'release_rel': (release_tick - runstart_abs) if (mode == 'in' and release_tick) else None,
            'waitend': we, 'stretch': log.get('stretch')}

if __name__ == '__main__':
    outdir, mode = sys.argv[1], sys.argv[2]
    print(json.dumps(main(outdir, mode), indent=1))
