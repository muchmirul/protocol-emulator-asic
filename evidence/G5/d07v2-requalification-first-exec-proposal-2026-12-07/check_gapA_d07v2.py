#!/usr/bin/env python3
"""G5.04 Gap A (REQ-011/016) — D07-v2 single-capture per-wait counter oracle.

Derived from check_gapA.py (a591d3ce0dccd940ada020d25aed037aa8f325a36348ebd2f7c9d6cfcc66b48d)
for the first D07-v2 execution proposal (2026-12-07). Differences from the B17 checker,
per advisor correction 2026-12-07:
  - SINGLE capture input (the D07-v2 GA3 out-of-bound capture). The B17 checker
    requires GA3 + GA4 capture dirs; the B17 GA4 control is NOT a substitute for a
    D07-v2 in-bound control (separate check, separate grant).
  - NO B17 absolute timestamps. B17 pinned T* = 83,075 ns (run-rel grid 536),
    ALERT = 1,183,075 ns, WAITEND.ticks = 22537. D07-v2 changes core internals
    (g2_c128.sv, g2_record_fetch.sv, g303_nibble_host.sv); its absolute times are
    not assumed. T* is MEASURED from the D07-v2 capture; the 22,000-edge per-wait
    expiry is checked as the EXACT RAW DELTA ALERT - T* on the capture's own grid.
  - WAITEND.ticks is recorded, not asserted against B17's 22537; the asserted
    relation is WAITEND.ticks == ALERT tick + 1.
No fitted offsets. No native execution: reads the capture directory only.

Usage: python3 check_gapA_d07v2.py <ga3-capture-dir> [out.json]
Exit 0 iff every predicate passes.
"""
import json, re, sys, bisect, hashlib
from pathlib import Path

PERIOD_NS = 50          # bench clock period (bench constant, not a DUT assumption)
T0_NS = 25              # first posedge (bench constant)
IMG_SHA = "2779f0883cd7e4c2dc3d3e28bcd3cd88f60c9f5f1cf9da22c46d561eac62b402"
IMG_CRC = 0x805F
IMG_LEN = 224
WAIT_LIMIT = 22_000     # per-wait bound in core clock edges (image LIMITEVT row 7)

def crc16(b):
    crc = 0xFFFF
    for x in b:
        crc ^= x << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc

def tick_of(ns): return (ns - T0_NS) // PERIOD_NS

UNIT_NS = {"s": 1e9, "ms": 1e6, "us": 1e3, "ns": 1.0, "ps": 1e-3, "fs": 1e-6}

def vcd_events(path, want):
    varcode, events = {}, {}
    t = 0.0
    scale = 1.0
    in_header = True
    want_timescale = False
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if in_header:
                if want_timescale:
                    scale = UNIT_NS[line[-2:]]
                    want_timescale = False
                elif line.startswith("$timescale"):
                    want_timescale = True
                elif line.startswith("#"):
                    in_header, t = False, int(line[1:]) * scale
                elif line.startswith("$var"):
                    p = line.split(); varcode[p[3]] = (p[4], int(p[2]))
                continue
            if line.startswith("#"): t = int(line[1:]) * scale
            elif line.startswith("$") or len(line) < 2: continue
            code = line[-1]
            if code not in varcode: continue
            name, width = varcode[code]
            if name not in want: continue
            s = line[:-1]
            if s.startswith("b"): s = s[1:]
            if width > 1:
                if not s or s[0] in "xXzZ": continue
                v = int(s, 2)
            else:
                if s[0] not in "01": continue
                v = int(s[0])
            events.setdefault(name, []).append((t, v))
    return {k: (a, b) for k, (a, b) in ((n, ([e[0] for e in v], v)) for n, v in events.items())}

def val_before(evs, ns):
    ts, vv = evs; i = bisect.bisect_right(ts, ns - 1); return vv[i-1][1] if i else None
def val_after(evs, ns):
    ts, vv = evs; i = bisect.bisect_right(ts, ns); return vv[i-1][1] if i else None
def falls(evs, bit, lo_ns, hi_ns):
    ts, vv = evs; out = []
    for i in range(1, len(ts)):
        if ts[i] > hi_ns: break
        if ts[i] >= lo_ns and (vv[i-1][1] >> bit) & 1 and not ((vv[i][1] >> bit) & 1):
            out.append(ts[i])
    return out
def rises(evs, bit, lo_ns, hi_ns):
    ts, vv = evs; out = []
    for i in range(1, len(ts)):
        if ts[i] > hi_ns: break
        if ts[i] >= lo_ns and not ((vv[i-1][1] >> bit) & 1) and ((vv[i][1] >> bit) & 1):
            out.append(ts[i])
    return out

def image_bytes(scen):
    img = b""
    for it in scen["items"]:
        if it.get("type") == "frame" and it.get("op") == 17:
            img += bytes(it["payload"][2:18])
    return img

def waitend(log):
    m = re.search(r"WAITEND \S+ wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=(\w+)", log)
    if not m: return None
    g = m.groups()
    return dict(wt=int(g[0]), running=int(g[1]), done=int(g[2]), fault=int(g[3]),
                ticks=int(g[4]), tx=int(g[5]), rx=int(g[6]), reason=g[7])

def runstart(log):
    m = re.search(r"RUNSTART tick=(\d+)", log); return int(m.group(1)) if m else None

def check(cap):
    R = []
    d = Path(cap)
    scen = json.loads((d / "scenario.json").read_text())
    img = image_bytes(scen)
    R.append(("C3 image bytes exact (224 B, CRC 0x805F, SHA-256 pinned)",
              len(img) == IMG_LEN and crc16(img) == IMG_CRC and
              hashlib.sha256(img).hexdigest() == IMG_SHA,
              f"len={len(img)} crc={crc16(img):#06x} sha={hashlib.sha256(img).hexdigest()[:16]}"))
    log = (d / "native.log").read_text()
    rs = runstart(log)
    R.append(("C0 RUNSTART present", rs is not None, f"runstart={rs}"))
    if rs is None:
        return R
    ev = vcd_events(d / "trace.vcd", {"pin_oe", "peer_oe", "peer_val", "observed_pins_g", "alert"})
    hi = (rs + 26_000) * PERIOD_NS + T0_NS
    # C1: unique OE[0] 1->0 with peer actively driving low (pre-edge values) -> defines T*
    drops = falls(ev["pin_oe"], 0, T0_NS, hi)
    driven = []
    for t in drops:
        if (val_before(ev["peer_oe"], t) & 1) == 1 and (val_before(ev["peer_val"], t) & 1) == 0:
            driven.append(t)
    R.append(("C1 exactly one SCL OE[0] 1->0 with peer actively driving low (measures T*)",
              len(driven) == 1, f"oe_drops={len(drops)} peer-driven={driven}"))
    if len(driven) != 1:
        return R
    tstar = driven[0]
    R.append(("C2 [record] T* measured from capture (B17 value 83,075 ns NOT assumed)",
              True, f"T*={tstar} ns"))
    rel = (tstar - T0_NS) // PERIOD_NS - rs
    R.append(("C4 T* on the 50 ns clock grid; run-relative offset recorded (B17: 536, NOT asserted)",
              (tstar - T0_NS) % PERIOD_NS == 0, f"runstart={rs} rel={rel}"))
    # G1: single ALERT rise; raw delta T* -> ALERT exactly 22,000 periods
    ar = rises(ev["alert"], 0, T0_NS, hi)
    delta = ar[0] - tstar if len(ar) == 1 else None
    R.append(("G1 ALERT rises exactly once; ALERT - T* = 1,100,000 ns = 22,000*50 ns (raw delta)",
              len(ar) == 1 and delta == WAIT_LIMIT * PERIOD_NS,
              f"alert_rises={ar} delta={delta} ns = {delta // PERIOD_NS if delta is not None else '?'} periods"))
    if len(ar) != 1:
        return R
    a = ar[0]
    # G2: pre-edge at ALERT: sampled SCL low, peer holds low
    scl_pre = val_before(ev["observed_pins_g"], a)
    pe, pv = val_before(ev["peer_oe"], a), val_before(ev["peer_val"], a)
    R.append(("G2 pre-edge: sampled SCL low (0) and peer holds low (oe[0]=1, val[0]=0)",
              scl_pre is not None and (scl_pre & 1) == 0 and (pe & 1) == 1 and (pv & 1) == 0,
              f"scl_pre={scl_pre} peer_oe_pre={pe} peer_val_pre={pv}"))
    # G3: post-edge at ALERT: peer released at the same timestamp (TB PEERABORT on DUT fault)
    pe_post = val_after(ev["peer_oe"], a)
    R.append(("G3 post-edge: peer released at the same timestamp (TB PEERABORT on DUT fault)",
              pe_post is not None and (pe_post & 1) == 0, f"peer_oe_post={pe_post}"))
    # G6: no STRETCHEND, one PEERABORT
    n_end, n_ab = len(re.findall(r"STRETCHEND \S+", log)), len(re.findall(r"PEERABORT \S+", log))
    R.append(("G6 stretch held to fault (0 STRETCHEND, 1 PEERABORT)", n_end == 0 and n_ab == 1,
              f"STRETCHEND={n_end} PEERABORT={n_ab}"))
    # G4: WAITEND terminal fields (ticks recorded, not asserted against B17's 22537)
    we = waitend(log)
    R.append(("G4 WAITEND present", we is not None, str(we)))
    if we:
        R.append(("G4 WAITEND fields (running=0 done=0 fault=1 tx=1 rx=0 reason=11)",
                  (we["running"], we["done"], we["fault"], we["tx"], we["rx"], we["reason"])
                  == (0, 0, 1, 1, 0, "11"), str(we)))
        R.append(("G5 WAITEND.ticks == ALERT tick + 1",
                  we["ticks"] == tick_of(a) - rs + 1,
                  f"alert_tick_rel={tick_of(a) - rs} ticks={we['ticks']} (B17 value 22537 NOT assumed)"))
        E = we["ticks"] - WAIT_LIMIT
        R.append(("G7 [inferred, record-only] core stamp E = ticks-22000; L = ticks; E_rel vs T*_rel (B17: E = T*+1)",
                  True, f"E_rel={E - rs} T*_rel={rel} (internal, not directly observed)"))
    return R

def main():
    cap = sys.argv[1]
    out_json = sys.argv[2] if len(sys.argv) > 2 else None
    R = check(cap)
    ok = all(r[1] for r in R)
    verdict = {"oracle": "check_gapA_d07v2.py (G5.04 Gap A, D07-v2 single-capture per-wait oracle, 2026-12-07 proposal)",
               "capture": str(Path(cap).resolve()),
               "pass": ok,
               "predicates": [{"name": n, "pass": p, "detail": s} for n, p, s in R]}
    if out_json:
        Path(out_json).write_text(json.dumps(verdict, indent=1) + "\n")
    for n, p, s in R:
        print(("PASS" if p else "FAIL"), n, "|", s)
    print("VERDICT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
