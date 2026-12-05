#!/usr/bin/env python3
"""Throwaway measurement run (NOT a record): pins K (gated-phase entry minus SCL
OE-drop) and T_POST (window-end to terminal run ticks) on frozen B17 for the
Gap A 22,000-edge per-wait oracle. Same native commands + envelope as driver.py.
Outputs go to measurement/ and are kept for provenance of the pinned constants;
the official first attempts (attempt-1/) are the records."""
import json, subprocess, sys, time, bisect
from pathlib import Path

ROOT = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19")
EVD = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tb"))
import gen_tb_g501 as gen

LOCK = "/home/dev/protocol-emulator-asic-qwen/evidence/G5/native.lock"
SRCS = ["rtl/g303_nibble_host.sv", "rtl/dut/g2_c128.sv", "rtl/dut/g2_record_fetch.sv",
        "rtl/dut/g2_ac_serial_payload.sv", "rtl/dut/g2_ac_pins.sv", "rtl/dut/g2_ac_scalar_decode.sv"]
P_T0_PS, P_PERIOD_PS = 25_000, 50_000

def native(cmd, outlog, errlog):
    line = (f"( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 "
            f"{' '.join(cmd)} ) 9>{LOCK} 1>{outlog} 2>{errlog}")
    t0 = time.monotonic()
    r = subprocess.run(line, shell=True, cwd=str(ROOT), capture_output=True, text=True)
    return r.returncode, round(time.monotonic() - t0, 3)

def vcd_events(path, want):
    varcode = {}; events = {}; t = 0; in_header = True
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if in_header:
                if line.startswith('#'): in_header = False; t = int(line[1:])
                elif line.startswith('$var'):
                    parts = line.split(); varcode[parts[3]] = (parts[4], int(parts[2]))
                continue
            if line.startswith('#'): t = int(line[1:])
            elif line.startswith('$'): continue
            elif len(line) > 1 and line[-1] in varcode and varcode[line[-1]][0] in want:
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
    return {k: ([e[0] for e in v], v) for k, v in events.items()}

def val_before(evs, t_ps):
    ts, vv = evs
    i = bisect.bisect_right(ts, t_ps - 1)
    return vv[i-1][1] if i > 0 else None

def val_after(evs, t_ps):
    ts, vv = evs
    i = bisect.bisect_right(ts, t_ps)
    return vv[i-1][1] if i > 0 else None

def one(spec_path, name):
    spec = json.loads(Path(spec_path).read_text())
    outdir = EVD / "measurement" / name
    outdir.mkdir(parents=True, exist_ok=True)
    spec = dict(spec); spec["vcd"] = str(outdir / "trace.vcd")
    (outdir / "scenario.json").write_text(json.dumps(spec, indent=1))
    gen.build(spec, outdir / "tb.sv")
    rc, wall = native(["iverilog", "-g2012", "-s", "tb", "-o", str(outdir / "sim.vvp")] + SRCS + [str(outdir / "tb.sv")],
                      str(outdir / "compile.log"), str(outdir / "compile.stderr"))
    rc2, wall2 = native(["vvp", str(outdir / "sim.vvp")], str(outdir / "native.log"), str(outdir / "native.stderr"))
    return rc, rc2, wall, wall2, outdir

def analyze(outdir, name):
    txt = (outdir / "native.log").read_text()
    import re
    m = re.search(r'WAITEND \S+ wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=(\w+)', txt)
    we = dict(zip(('wt','running','done','fault','ticks','tx','rx','reason'), m.groups()))
    runstart = int(re.search(r'RUNSTART tick=(\d+)', txt).group(1))
    ev = vcd_events(outdir / "trace.vcd", {'pin_oe', 'alert', 'observed_pins_g', 'peer_oe'})
    oe_drop = None
    for tick in range(runstart, runstart + 2000):
        tp = P_T0_PS + P_PERIOD_PS * tick
        if val_before(ev['pin_oe'], tp) is None: continue
        if (val_before(ev['pin_oe'], tp) & 1) == 1 and (val_after(ev['pin_oe'], tp) & 1) == 0:
            oe_drop = tick; break
    alert_rise = None
    for t, v in ev['alert'][1]:
        if v == 1: alert_rise = t; break
    res = {'name': name, 'runstart': runstart, 'oe_drop_abs': oe_drop, 'oe_drop_rel': oe_drop - runstart,
           'waitend': we, 'alert_rise_abs': alert_rise,
           'alert_rise_rel': (alert_rise - P_T0_PS) // P_PERIOD_PS - runstart if alert_rise else None}
    return res

def main():
    out = one(str(EVD / "scenarios/ga3-gate22k-out-of-bound.json"), "ga3-gate22k-out-of-bound")
    print("GA3 measure:", out[:4])
    r3 = analyze(out[4], "ga3-gate22k-out-of-bound")
    print(json.dumps(r3, indent=1))
    inb = one(str(EVD / "scenarios/ga4-gate22k-in-bound.json"), "ga4-gate22k-in-bound")
    print("GA4 measure:", inb[:4])
    r4 = analyze(inb[4], "ga4-gate22k-in-bound")
    print(json.dumps(r4, indent=1))
    # pin constants
    K = int(r3['waitend']['ticks']) - 22536
    T_POST = int(r4['waitend']['ticks']) - 536 - K - 22000
    # cross-checks
    chk = {
        'K': K, 'T_POST': T_POST,
        'alert_rise_rel_eq_ticks_minus_1': r3['alert_rise_rel'] == int(r3['waitend']['ticks']) - 1,
        'alert_rise_rel_eq_oe_plus_K_plus_22000': r3['alert_rise_rel'] == r3['oe_drop_rel'] + K + 22000,
        'oe_drop_rel': r3['oe_drop_rel'],
    }
    print(json.dumps(chk, indent=1))
    (EVD / "measurement" / "pinned-constants.json").write_text(json.dumps({'K': K, 'T_POST': T_POST, 'ga3': r3, 'ga4': r4, 'crosschecks': chk}, indent=1))

if __name__ == '__main__':
    main()
