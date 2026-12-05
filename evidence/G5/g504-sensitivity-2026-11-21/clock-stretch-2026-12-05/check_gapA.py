#!/usr/bin/env python3
"""G5.04 Gap A (REQ-011/016) — independent per-wait counter oracle, final.

Pins the EXACT image, the controller SCL OE release (unique 1->0 with the peer
actively driving low), sampled SCL, and the terminal, and checks the
22,000-edge per-wait expiry as an EXACT RAW DELTA on the saved captures.
No fitted offsets. No native execution: reads the capture directory only.

Pinned absolute timestamps (50 ns grid, first posedge 25 ns):
  P_OE    =  83,075 ns  controller SCL OE[0] 1->0 with peer driving low (run-rel grid 536)
  P_ALERT = 1,183,075 ns GA3 ALERT rise = P_OE + 22,000*50 ns (raw delta 1,100,000 ns)
  P_REL   = 1,082,125 ns GA4 peer stretch release (raw delta 999,050 ns = 19,981 periods)

Observed values come from trace.vcd / native.log. Internal inferences (core
stamp E, limit L) are reported separately and labeled "inferred".

Usage: python3 check_gapA.py <ga3-capture-dir> <ga4-capture-dir>
Exit 0 iff every predicate passes.
"""
import json, re, sys, bisect
from pathlib import Path

PERIOD_NS = 50
T0_NS = 25
P_OE_NS = 83_075
P_ALERT_NS = P_OE_NS + 22_000 * PERIOD_NS      # 1,183,075
P_REL_NS = 1_082_125
IMG_SHA = "2779f0883cd7e4c2dc3d3e28bcd3cd88f60c9f5f1cf9da22c46d561eac62b402"
IMG_CRC = 0x805F
IMG_LEN = 224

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
    """1->0 transitions of `bit` at posedges in [lo_ns, hi_ns]."""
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

def check_common(cap):
    R = []
    d = Path(cap)
    scen = json.loads((d / "scenario.json").read_text())
    img = image_bytes(scen)
    R.append(("C3 image bytes exact (224 B, CRC 0x805F, SHA-256 pinned)",
              len(img) == IMG_LEN and crc16(img) == IMG_CRC and
              __import__("hashlib").sha256(img).hexdigest() == IMG_SHA,
              f"len={len(img)} crc={crc16(img):#06x} sha={__import__('hashlib').sha256(img).hexdigest()[:16]}"))
    log = (d / "native.log").read_text()
    rs = runstart(log)
    ev = vcd_events(d / "trace.vcd", {"pin_oe", "peer_oe", "peer_val", "observed_pins_g", "alert"})
    lo, hi = T0_NS, tick_of(max(1_300_000, (rs + 26_000) * PERIOD_NS)) * PERIOD_NS + T0_NS
    # C1: unique OE[0] 1->0 with peer actively driving low (pre-edge values)
    drops = falls(ev["pin_oe"], 0, lo, hi)
    driven = []
    for t in drops:
        if (val_before(ev["peer_oe"], t) & 1) == 1 and (val_before(ev["peer_val"], t) & 1) == 0:
            driven.append(t)
    R.append(("C1 exactly one SCL OE[0] 1->0 with peer actively driving low",
              len(driven) == 1, f"oe_drops={len(drops)} peer-driven={driven}"))
    if len(driven) == 1:
        tstar = driven[0]
        R.append(("C2 controller SCL OE release at 83,075 ns", tstar == P_OE_NS,
                  f"T*={tstar} ns"))
        R.append(("C4 T* on run-relative grid 536", rs is not None and tstar == T0_NS + PERIOD_NS * (rs + 536),
                  f"runstart={rs} rel={(tstar - T0_NS)//PERIOD_NS - rs}"))
    return R, d, scen, img, log, rs, ev

def check_ga3(cap):
    R, d, scen, img, log, rs, ev = check_common(cap)
    we = waitend(log)
    R.append(("G4 WAITEND present", we is not None, str(we)))
    if we:
        R.append(("G4 WAITEND fields (running=0 done=0 fault=1 ticks=22537 tx=1 rx=0 reason=11)",
                  (we["running"], we["done"], we["fault"], we["ticks"], we["tx"], we["rx"], we["reason"])
                  == (0, 0, 1, 22537, 1, 0, "11"), str(we)))
        R.append(("G5 WAITEND.ticks == ALERT tick + 1", we["ticks"] == tick_of(P_ALERT_NS) - rs + 1,
                  f"alert_tick_rel={tick_of(P_ALERT_NS) - rs} ticks={we['ticks']}"))
    # G1: single ALERT rise at P_OE + 22,000 periods
    ar = rises(ev["alert"], 0, T0_NS, (rs + 26_000) * PERIOD_NS + T0_NS)
    R.append(("G1 ALERT rises exactly once, at 1,183,075 ns (raw delta 1,100,000 ns = 22,000*50 ns)",
              ar == [P_ALERT_NS], f"alert_rises={ar}"))
    # G2: pre-edge at P_ALERT: sampled SCL low, peer holds low
    scl_pre = val_before(ev["observed_pins_g"], P_ALERT_NS)
    pe, pv = val_before(ev["peer_oe"], P_ALERT_NS), val_before(ev["peer_val"], P_ALERT_NS)
    R.append(("G2 pre-edge: sampled SCL low (0) and peer holds low (oe[0]=1,val[0]=0)",
              scl_pre is not None and (scl_pre & 1) == 0 and (pe & 1) == 1 and (pv & 1) == 0,
              f"scl_pre={scl_pre} peer_oe_pre={pe} peer_val_pre={pv}"))
    # G3: post-edge at P_ALERT: peer released as a consequence (same timestamp)
    pe_post = val_after(ev["peer_oe"], P_ALERT_NS)
    R.append(("G3 post-edge: peer released at the same timestamp (TB PEERABORT on DUT fault)",
              pe_post is not None and (pe_post & 1) == 0, f"peer_oe_post={pe_post}"))
    # G6: no STRETCHEND, one PEERABORT
    n_end, n_ab = len(re.findall(r"STRETCHEND \S+", log)), len(re.findall(r"PEERABORT \S+", log))
    R.append(("G6 stretch held to fault (0 STRETCHEND, 1 PEERABORT)", n_end == 0 and n_ab == 1,
              f"STRETCHEND={n_end} PEERABORT={n_ab}"))
    # G7 inferred (labeled)
    if we:
        E = we["ticks"] - 22_000
        R.append(("G7 [inferred] core stamp E = ticks-22000 = 537 rel (= T* grid +1); L = E+22000 = ticks",
                  E == tick_of(P_OE_NS) - rs + 1 and E + 22_000 == we["ticks"],
                  f"E_rel={E} (internal, not directly observed)"))
    return R

def check_ga4(cap):
    R, d, scen, img, log, rs, ev = check_common(cap)
    we = waitend(log)
    R.append(("N5 WAITEND present", we is not None, str(we)))
    if we:
        R.append(("N5 WAITEND fields (running=0 done=1 fault=0 ticks=21021 tx=2 rx=0 reason=01)",
                  (we["running"], we["done"], we["fault"], we["ticks"], we["tx"], we["rx"], we["reason"])
                  == (0, 0, 0, 21021, 2, 0, "01") if False else
                  (we["running"], we["done"], we["fault"], we["ticks"], we["tx"], we["rx"], we["reason"])
                  == (0, 1, 0, 21021, 2, 0, "01"), str(we)))
    hi_ns = (rs + 26_000) * PERIOD_NS + T0_NS
    # N1/N2: peer release at 1,082,125 ns; raw delta 999,050 ns = 19,981 periods < 22,000
    rel = falls(ev["peer_oe"], 0, P_OE_NS, hi_ns)
    R.append(("N1 peer stretch release (unique OE[0] 1->0 after T*) at 1,082,125 ns",
              rel == [P_REL_NS], f"peer_releases={rel}"))
    delta = P_REL_NS - P_OE_NS
    R.append(("N2 raw delta 999,050 ns = 19,981 periods, inside the 22,000 bound",
              delta == 999_050 and delta == 19_981 * PERIOD_NS and 19_981 < 22_000,
              f"delta={delta} ns = {delta//PERIOD_NS} periods"))
    # N3: registered SCL high 50 ns after release
    scl_at_rel = val_after(ev["observed_pins_g"], P_REL_NS)
    scl_at_next = val_after(ev["observed_pins_g"], P_REL_NS + PERIOD_NS)
    R.append(("N3 registered SCL low at the release edge, high 50 ns later (1,082,175 ns)",
              scl_at_rel is not None and scl_at_next is not None
              and (scl_at_rel & 1) == 0 and (scl_at_next & 1) == 1,
              f"scl_at_release={scl_at_rel} scl_next={scl_at_next}"))
    # N4: no ALERT rise anywhere
    ar = rises(ev["alert"], 0, T0_NS, hi_ns)
    R.append(("N4 no ALERT rise in run", ar == [], f"alert_rises={ar}"))
    # N6: one STRETCHEND, no PEERABORT
    n_end, n_ab = len(re.findall(r"STRETCHEND \S+", log)), len(re.findall(r"PEERABORT \S+", log))
    R.append(("N6 stretch released legally (1 STRETCHEND, 0 PEERABORT)", n_end == 1 and n_ab == 0,
              f"STRETCHEND={n_end} PEERABORT={n_ab}"))
    # N7 labeled: stimulus param vs observed
    st = re.search(r"STRETCH \S+ byte=\d+ ticks=(\d+)", log)
    R.append(("N7 [label] stimulus stretch_ticks=%s is the peer's own hold; observed hold from T* is 19,981 periods" % (st.group(1) if st else "?"),
              st is not None and st.group(1) == "20000", f"stimulus={st.group(1) if st else '?'}"))
    return R

def main():
    ga3_dir, ga4_dir = sys.argv[1], sys.argv[2]
    out_json = sys.argv[3] if len(sys.argv) > 3 else None
    all_ok = True
    verdict = {"oracle": "check_gapA.py (G5.04 Gap A, per-wait 22,000-edge expiry, REQ-011/016)",
               "pinned": {"P_OE_ns": P_OE_NS, "P_ALERT_ns": P_ALERT_NS, "P_REL_ns": P_REL_NS,
                          "image_sha256": IMG_SHA, "image_crc16": hex(IMG_CRC), "image_len": IMG_LEN,
                          "grid": "50 ns period, first posedge 25 ns, VCD timescale 1 ps"},
               "runs": {}}
    for label, fn in (("GA3 out-of-bound (stretch 40000t)", check_ga3), ("GA4 in-bound (stretch 20000t)", check_ga4)):
        cap = ga3_dir if "GA3" in label else ga4_dir
        R = fn(cap)
        verdict["runs"][cap] = [{"predicate": n, "pass": bool(ok), "detail": dt} for n, ok, dt in R]
        print(f"== {label} :: {cap}")
        for name, ok, detail in R:
            print(f"  [{'PASS' if ok else 'FAIL'}] {name}  ({detail})")
            all_ok &= ok
    verdict["scope"] = ("verifies exact 22,000-edge per-wait expiry from the SCL controller release and "
                        "legal in-bound release on frozen B17. NOT verified: NACK recovery (no NACK "
                        "stimulus), combined/stretch timing beyond one stretch point, electrical/pad "
                        "timing, G5.04 acceptance, G5 acceptance. Internal stamp E and limit L are "
                        "inferences, labeled as such.")
    verdict["result"] = "PASS" if all_ok else "FAIL"
    if out_json:
        Path(out_json).write_text(json.dumps(verdict, indent=1))
        print(f"verdict written: {out_json}")
    print()
    print("SCOPE: verifies exact 22,000-edge per-wait expiry from the SCL controller release and legal")
    print("in-bound release on frozen B17 (6/6 manifest match). NOT verified here: NACK recovery (no NACK")
    print("stimulus; peer always ACKs), combined/stretch timing beyond one stretch point, electrical/pad")
    print("timing (no SDA/SCL voltage-crossing evidence; G5.03 holds that question), G5.04 acceptance,")
    print("G5 acceptance. Internal stamp E and limit L are inferences, labeled as such.")
    print("RESULT:", "PASS" if all_ok else "FAIL")
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
