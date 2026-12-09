#!/usr/bin/env python3
"""G5.04 Gap A (REQ-011/016) - D07-v2 single-capture per-wait counter oracle,
revision r2 (2026-12-07). Supersedes check_gapA_d07v2_r1.py (95712e18...,
qualified on the saved B17 capture, preserved) per advisor "fpga chip js"
execution review of 519f9aa: proposal NOT approved for native execution;
decisive blocker: r1 T3/T6 asserted B17 POST-STOP values (execution_reason
0x11, ALERT=1) into a candidate verdict, but on D07-v2 an accepted off-run
framed STOP clears fault and sets reason 0x03 (HOST_STOP):
g2_c128.sv:383-385; the host exposes core_reason
(g303_nibble_host.sv:156), derives ALERT from fault||sticky||link_blocked
(g303_nibble_host.sv:666) and STOP clears sticky (g303_nibble_host.sv:401).
That 0x03/ALERT-clear outcome is a SOURCE-BASED PREDICTION for D07-v2, not
an observed result.

r1 fixes (advisory defects 1-4 + structural findings):
  1. OE/ALERT search now starts at the MEASURED RUN window [RUNSTART tick, $finish],
     not at bench start. (r0: falls/rises scanned from T0.)
  2. G2 is now a CONTINUITY check: sampled SCL low and peer holding low at every
     instant in the open interval (T*, ALERT) - not only the instant before ALERT.
  3. Strict pre-edge sampling: value = last VCD event STRICTLY before t
     (bisect_left). r0's bisect_right(ts, t-1) excluded the last 1 ns in a 1 ps VCD.
  4. G7 no longer double-subtracts the RUNSTART tick: WAITEND.ticks is already
     run-relative, so E = ticks - 22000 (B17: 22537-22000 = 537, NOT 537-1125).
  5. Result is BOUND TO THE PINNED STIMULUS: frame indices exactly 0..n-1 vs the
     scenario's frame items, all responses CRC-ok (command acceptance), all status
     codes S_OK, BUDGET records exact; and host responses are ADJUDICATED WITH THE
     FIXTURE ABI (docs/interfaces.md STATUS payload; state codes
     EMPTY=1 LOAD=2 READY=3 START_PENDING=4 RUN=5 DONE=6 STOPPED=7 FAULT=8; flags
     bit0 image-valid bit1 tx-armed bit2 sticky-host-error bit3 partial-RX) instead
     of importing B17 payload constants. WAITEND is recorded as BENCH DEBUG
     (corroborating); the SETTLED host observation is the post-STOP STATUS frame,
     decoded field-by-field.
  6. Unobserved E/L inference stays SEPARATE and labeled [inferred].

No B17 absolute times are asserted anywhere (no 83,075 ns, no grid 536, no
22537). T* is measured from the capture; the 22,000-edge per-wait bound is the
exact raw delta ALERT - T* on the capture's own grid. Exact VCD ticks (integer
ps, 1 ps timescale) are used throughout.

r2 split (pre-STOP expiry vs post-STOP host observation):
  - Part 1 PRE-STOP per-wait expiry (asserted for the CANDIDATE - the
    requalification target, DUT-agnostic): W1-W7 (VCD: T*, ALERT, raw delta
    exactly 22,000 x 50 ns, continuity, peer abort) + BD1/BD2 (WAITEND = BENCH
    DEBUG, labeled: fault=1 reason=0x11 ticks) + T5 (bench-debug consistency).
  - Part 2 POST-STOP host observation: P1-P3 STRUCTURAL (asserted in both
    modes: final STATUS present len=16 CRC-ok; ABI state = STOPPED; decoded
    fields recorded). Post-STOP VALUES are mode-specific:
      * --mode control (B17 replay): asserts the saved B17 OBSERVED values
        (execution_reason 0x11 retained through STOP, sticky 0, consumed_TX 1,
        STATUS elapsed == WAITEND.ticks, probe alert=1) - reproduces qualified
        r1 semantics (r1: 28/28 on the saved capture, SHA 95712e18...).
      * --mode candidate (D07-v2 run): RECORDS execution_reason,
        sticky/flags, consumed_TX, STATUS elapsed vs WAITEND.ticks, probe
        alert; asserts NOTHING on post-STOP values; reports the source-based
        candidate expectation (STOPPED/0x03/ALERT clear) in the verdict.
        Divergence from B17 control values = candidate-specific behavioral
        finding, REPORTED, not a failure of the expiry check.
  - No B17 payload constant is asserted in candidate mode. WAITEND is bench
    debug in both modes and is never a host STATUS observation.

r2 is UNVALIDATED: parse-verified only, no execution in the producing
follow-up. First action at the next handoff: one control-mode replay on the
saved B17 GA3 capture (expected 29/29: r1's 28 predicate semantics plus one from the T6 split into T6a structural + C5 alert; first outcome recorded).
Candidate mode is unvalidated by design (no candidate capture exists yet).

Usage: python3 check_gapA_d07v2_r2.py <capture-dir> --mode control|candidate [out.json]
Exit 0 iff every predicate passes.
"""
import json, re, sys, bisect, hashlib
from pathlib import Path

PERIOD_PS = 50_000      # bench clock period (50 ns), bench constant
T0_PS = 25_000          # first posedge (25 ns), bench constant
IMG_SHA = "2779f0883cd7e4c2dc3d3e28bcd3cd88f60c9f5f1cf9da22c46d561eac62b402"
IMG_CRC = 0x805F
IMG_LEN = 224
WAIT_LIMIT = 22_000     # per-wait bound, core clock edges (pinned image row 7 LIMITEVT)
# Fixture ABI (docs/interfaces.md, STATUS payload; build_g501.py state table):
ST_EMPTY, ST_LOAD, ST_READY, ST_STARTP, ST_RUN, ST_DONE, ST_STOPPED, ST_FAULT = 1, 2, 3, 4, 5, 6, 7, 8
R_WAIT_TIMEOUT = 0x11   # execution_reason: WAIT limit expiry (pinned scenario desc + image)
R_HOST_STOP = 0x03      # execution_reason: HOST_STOP (D07-v2 source prediction on accepted off-run STOP; g2_c128.sv:383-385)
OP_STOP = 0x7F          # framed STOP (any usable link state)
S_OK = 0x00             # status code OK

FR = re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]{46}) crcok=(\d)$")
BU = re.compile(r"^BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=(\d)$")
WE = re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d) done=(\d) fault=(\d) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]{2})$", re.M)
PIN = re.compile(r"^PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) raw=([01]{8}) run=(\d) alert=(\d) hrdy=(\d) rval=(\d)$", re.M)
PA = re.compile(r"^PEERABORT (\S+)$", re.M)
STE = re.compile(r"^STRETCHEND (\S+)$", re.M)
RS = re.compile(r"^RUNSTART tick=(\d+)$", re.M)
FIN = re.compile(r"\$finish called at (\d+) \(1ps\)")

def crc16(b):
    crc = 0xFFFF
    for x in b:
        crc ^= x << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc

UNIT_TO_PS = {"fs": (1, 1000), "ps": (1, 1), "ns": (1000, 1),
              "us": (10**6, 1), "ms": (10**9, 1), "s": (10**12, 1)}

def vcd_events(path, want):
    """Parse VCD to integer ps for the wanted signals (exact tick arithmetic)."""
    varcode, events = {}, {}
    t = 0; unit = None; in_header = True; expect_unit = False
    for raw in open(path):
        line = raw.strip()
        if in_header:
            if expect_unit:
                m = re.search(r"([a-z]{2})\s*$", line)
                if m:
                    unit = m.group(1)
                    expect_unit = False
            elif line.startswith("$timescale"):
                expect_unit = True
            elif line.startswith("#"):
                in_header = False
            elif line.startswith("$var"):
                p = line.split(); varcode[p[3]] = (p[4], int(p[2]))
            continue
        if unit is None:
            raise ValueError("VCD missing $timescale")
        num, den = UNIT_TO_PS[unit]
        if line.startswith("#"):
            t = int(line[1:]) * num // den
        elif line.startswith("$") or len(line) < 2:
            continue
        code = line[-1]
        if code not in varcode:
            continue
        name, width = varcode[code]
        if name not in want:
            continue
        s = line[:-1]
        if s.startswith("b"):
            s = s[1:]
        if width > 1:
            if not s or s[0] in "xXzZ":
                continue
            v = int(s, 2)
        else:
            if s[0] not in "01":
                continue
            v = int(s[0])
        events.setdefault(name, []).append((t, v))
    return {k: ([e[0] for e in v], [e[1] for e in v]) for k, v in events.items()}

def val_strict_before(ts, vv, t):
    """Value STRICTLY before t: last event with time < t (exact ticks)."""
    i = bisect.bisect_left(ts, t)
    return vv[i-1] if i else None

def val_at_or_before(ts, vv, t):
    """Value at t: last event with time <= t."""
    i = bisect.bisect_right(ts, t)
    return vv[i-1] if i else None

def image_bytes(scen):
    img = b""
    for it in scen["items"]:
        if it.get("type") == "frame" and it.get("op") == 17:
            img += bytes(it["payload"][2:18])
    return img

def decode_status(resb):
    """Fixture ABI, docs/interfaces.md STATUS payload (d_result nibble packing,
    LSB-first; elapsed_RUN_cycles contiguous 21 bits)."""
    return dict(
        state=resb[0] & 0x0F,
        flags=((resb[1] & 0x0F) << 4) | (resb[0] >> 4),
        reason=((resb[2] & 0x0F) << 4) | (resb[1] >> 4),
        sreason=((resb[3] & 0x0F) << 4) | (resb[2] >> 4),
        dlen=((((resb[5] & 0x0F) << 4) | (resb[4] >> 4)) << 8) | (((resb[4] & 0x0F) << 4) | (resb[3] >> 4)),
        acc=((((resb[7] & 0x0F) << 4) | (resb[6] >> 4)) << 8) | (((resb[6] & 0x0F) << 4) | (resb[5] >> 4)),
        atx=((resb[8] & 0x01) << 4) | (resb[7] >> 4),
        ctx=(resb[8] >> 1) & 0x1F,
        arx=((resb[9] & 0x07) << 2) | ((resb[8] >> 6) & 0x03),
        rx=(resb[9] >> 3) & 0x1F,
        ticks=((resb[12] & 0x1F) << 16) | (resb[11] << 8) | resb[10])

def check(cap, mode="control"):
    R = []
    d = Path(cap)
    scen = json.loads((d / "scenario.json").read_text())
    log = (d / "native.log").read_text()

    # --- S: bind to the pinned stimulus (command acceptance)
    img = image_bytes(scen)
    R.append(("S-image image bytes exact (224 B, CRC 0x805F, SHA pinned)",
              len(img) == IMG_LEN and crc16(img) == IMG_CRC and
              hashlib.sha256(img).hexdigest() == IMG_SHA,
              f"len={len(img)} crc={crc16(img):#06x} sha={hashlib.sha256(img).hexdigest()[:16]}"))
    frames = [m.groups() for m in (FR.match(l) for l in log.splitlines()) if m]
    n_expect = sum(1 for it in scen["items"] if it["type"] == "frame")
    idxs = [int(f[0]) for f in frames]
    R.append(("S-frames frame indices exactly 0..n-1 vs pinned scenario (n = scenario frame items)",
              idxs == list(range(n_expect)), f"actual={len(idxs)} expected={n_expect} first/last={idxs[:2]}..{idxs[-2:] if idxs else []}"))
    R.append(("S-accept every host response CRC-ok (crcok=1)",
              bool(frames) and all(f[4] == "1" for f in frames), f"crcok all-1 over {len(frames)} frames"))
    R.append(("S-status every frame status = S_OK (0x00) per G1.03 response codes",
              bool(frames) and all(f[1] == f"{S_OK:02x}" for f in frames),
              "statuses=" + ",".join(f[1] for f in frames)))
    budgets = [m.groups() for m in (BU.match(l) for l in log.splitlines()) if m]
    R.append(("S-budget BUDGET records exact (one per frame) and all ok=1",
              len(budgets) == n_expect and all(b[3] == "1" for b in budgets),
              f"budgets={len(budgets)} frames={n_expect}"))
    for sfi, want in sorted((int(k), v) for k, v in scen.get("expect", {}).get("status_frames", {}).items()):
        fr = next((f for f in frames if int(f[0]) == sfi), None)
        if fr is None:
            R.append((f"S-statusframe STATUS frame {sfi} present", False, "missing")); continue
        resb = [int(fr[3][2*k:2*k+2], 16) for k in range(23)]
        dec = decode_status(resb)
        R.append((f"S-statusframe STATUS frame {sfi} (pinned expect) state/flags",
                  dec["state"] == want["state"] and dec["flags"] == want["flags"],
                  f"state={dec['state']:02x} flags={dec['flags']:02x} expected state={want['state']:02x} flags={want['flags']:02x}"))

    # --- R: measured RUN window
    rs_m = RS.search(log)
    rs = int(rs_m.group(1)) if rs_m else None
    R.append(("R-run RUNSTART present (measures run window start)", rs is not None, f"runstart_tick={rs}"))
    if rs is None:
        return R
    fin_m = FIN.search(log)
    if fin_m is None:
        R.append(("R-window $finish marker present in log (window end)", False, "missing"))
        return R
    hi_ps = int(fin_m.group(1))
    lo_ps = T0_PS + rs * PERIOD_PS
    R.append(("R-window run window [RUNSTART, $finish] justified (run is the only executing interval)",
              hi_ps > lo_ps, f"lo={lo_ps}ps hi={hi_ps}ps"))

    ev = vcd_events(d / "trace.vcd", {"pin_oe", "peer_oe", "peer_val", "observed_pins_g", "alert"})
    po_ts, po_vv = ev["pin_oe"]; pe_ts, pe_vv = ev["peer_oe"]; pv_ts, pv_vv = ev["peer_val"]
    og_ts, og_vv = ev["observed_pins_g"]; al_ts, al_vv = ev["alert"]

    # --- W1: T* = unique SCL OE[0] 1->0 in window with peer actively driving low (strict pre-edge)
    drops = [po_ts[i] for i in range(1, len(po_ts))
             if lo_ps <= po_ts[i] <= hi_ps and (po_vv[i-1] & 1) and not (po_vv[i] & 1)]
    driven = [t for t in drops
              if (val_strict_before(pe_ts, pe_vv, t) & 1) and not (val_strict_before(pv_ts, pv_vv, t) & 1)]
    R.append(("W1 exactly one SCL OE[0] 1->0 in RUN window with peer actively driving low (measures T*)",
              len(driven) == 1, f"oe_drops_in_window={drops} peer_driven={driven}"))
    if len(driven) != 1:
        return R
    tstar = driven[0]
    R.append(("W2 [record] T* measured from capture (no B17 absolute assumed)", True, f"T*={tstar}ps"))
    rel = (tstar - T0_PS) // PERIOD_PS - rs
    R.append(("W3 T* on the 50 ns clock grid; run-relative offset recorded (B17: 536, NOT asserted)",
              (tstar - T0_PS) % PERIOD_PS == 0, f"runstart={rs} rel={rel}"))

    # --- W4: ALERT rises exactly once in window; raw delta exactly 22,000 periods
    ar = [al_ts[i] for i in range(1, len(al_ts)) if lo_ps <= al_ts[i] <= hi_ps and not al_vv[i-1] and al_vv[i]]
    delta = ar[0] - tstar if len(ar) == 1 else None
    R.append(("W4 ALERT rises exactly once in RUN window; ALERT - T* = 22,000 * 50 ns EXACTLY (raw delta, exact ticks)",
              len(ar) == 1 and delta == WAIT_LIMIT * PERIOD_PS,
              f"alert_rises={ar} delta={delta}ps = {delta // PERIOD_PS if delta is not None else '?'} periods"))
    if len(ar) != 1:
        return R
    a = ar[0]

    # --- W5: CONTINUITY (T*, ALERT): sampled SCL low and peer holding low at every instant
    ok_cont = True; bad = []
    for sig, ts, vv, name, test in (
            ("observed_pins_g", og_ts, og_vv, "sampled SCL low", lambda v: (v & 1) == 0),
            ("peer_oe", pe_ts, pe_vv, "peer oe[0] held", lambda v: (v & 1) == 1),
            ("peer_val", pv_ts, pv_vv, "peer val[0] low", lambda v: (v & 1) == 0)):
        v0 = val_at_or_before(ts, vv, tstar)
        if v0 is None or not test(v0):
            ok_cont = False; bad.append(f"{name}@T*={v0}")
        for i in range(len(ts)):
            if tstar < ts[i] < a and not test(vv[i]):
                ok_cont = False; bad.append(f"{name}@{ts[i]}ps={vv[i]}")
    pre_og = val_strict_before(og_ts, og_vv, a)
    pre_pe = val_strict_before(pe_ts, pe_vv, a)
    pre_pv = val_strict_before(pv_ts, pv_vv, a)
    if pre_og is None or (pre_og & 1) or not (pre_pe & 1) or (pre_pv & 1):
        ok_cont = False; bad.append(f"pre-edge@ALERT scl={pre_og} peer_oe={pre_pe} peer_val={pre_pv}")
    R.append(("W5 continuity over (T*, ALERT): sampled SCL low and peer holds low at every instant (strict pre-edge at ALERT)",
              ok_cont, "OK" if ok_cont else f"violations={bad[:6]}"))

    # --- W6: peer released at the ALERT timestamp (TB PEERABORT on DUT fault)
    i_a = bisect.bisect_left(pe_ts, a)
    pe_post = pe_vv[i_a] if i_a < len(pe_ts) and pe_ts[i_a] == a else None
    R.append(("W6 peer released at the ALERT timestamp (post-edge peer_oe[0]=0)",
              pe_post is not None and (pe_post & 1) == 0, f"peer_oe@ALERT={pe_post}"))

    # --- W7: stretch held to fault
    n_end = len(STE.findall(log)); n_ab = len(PA.findall(log))
    R.append(("W7 stretch held to fault (0 STRETCHEND, 1 PEERABORT in log)", n_end == 0 and n_ab == 1,
              f"STRETCHEND={n_end} PEERABORT={n_ab}"))

    # --- T1: WAITEND (bench debug, recorded; NOT the settled host STATUS)
    we_m = WE.search(log)
    we = None
    if we_m:
        g = we_m.groups()
        we = dict(label=g[0], wt=int(g[1]), running=int(g[2]), done=int(g[3]), fault=int(g[4]),
                  ticks=int(g[5]), tx=int(g[6]), rx=int(g[7]), reason=g[8])
    R.append(("BD1 WAITEND present (BENCH DEBUG terminal, recorded; NOT a host STATUS observation)", we is not None, str(we)))
    if we:
        R.append(("BD2 WAITEND bench-debug fields (running=0 done=0 fault=1 tx=1 rx=0 reason=11) - pre-STOP expiry behavior",
                  (we["running"], we["done"], we["fault"], we["tx"], we["rx"], we["reason"]) == (0, 0, 1, 1, 0, "11"),
                  str(we)))
    # --- T2: STOP frame (op 0x7F) accepted (status S_OK)
    fi = 0; stop_fi = None
    for it in scen["items"]:
        if it["type"] == "frame":
            if it["op"] == OP_STOP:
                stop_fi = fi
            fi += 1
    sfr = next((f for f in frames if int(f[0]) == stop_fi), None) if stop_fi is not None else None
    R.append(("T2 framed STOP (op 0x7F) response status = S_OK (DUT accepts STOP after fault)",
              sfr is not None and sfr[1] == f"{S_OK:02x}", f"stop_frame={stop_fi} status={sfr[1] if sfr else None}"))

    # --- T5: bench-debug consistency (PRE-STOP): WAITEND.ticks == ALERT tick (run-relative) + 1
    if we:
        alert_tick_rel = (a - T0_PS) // PERIOD_PS - rs
        R.append(("T5 bench-debug consistency (pre-STOP): WAITEND.ticks == ALERT tick (run-relative) + 1",
                  we["ticks"] == alert_tick_rel + 1, f"alert_tick_rel={alert_tick_rel} waitend_ticks={we['ticks']}"))
    # --- P: POST-STOP host observation, STRUCTURAL (asserted in both modes)
    stat_fi = fi - 1  # last frame in scenario = STATUS (op 1) after pin probe
    tfr = next((f for f in frames if int(f[0]) == stat_fi), None)
    dec = None
    if tfr is not None and tfr[2] == f"{16:02x}":
        dec = decode_status([int(tfr[3][2*k:2*k+2], 16) for k in range(23)])
    R.append(("P1 post-STOP STATUS frame present, len=16, CRC-ok (structural)", tfr is not None and tfr[2] == f"{16:02x}" and tfr[4] == "1",
              f"frame={stat_fi} len={tfr[2] if tfr else None} crcok={tfr[4] if tfr else None}"))
    if dec:
        R.append(("P2 post-STOP STATUS ABI state = STOPPED (0x7) (structural)",
                  dec["state"] == ST_STOPPED, f"state={dec['state']:02x}"))
        R.append(("P3 [record] post-STOP STATUS ABI decoded fields (no post-STOP values asserted in candidate mode)",
                  True, f"reason={dec['reason']:02x} sreason={dec['sreason']:02x} flags={dec['flags']:02x} dlen={dec['dlen']:04x} acc={dec['acc']:04x} atx={dec['atx']} ctx={dec['ctx']} arx={dec['arx']} rx={dec['rx']} elapsed_RUN_cycles={dec['ticks']}"))
        if mode == "control":
            # control mode = B17 replay: assert the saved B17 OBSERVED values (r1 semantics)
            R.append(("C1 [control/B17-observed] post-STOP execution_reason = 0x11 (retained through STOP on B17)",
                      dec["reason"] == R_WAIT_TIMEOUT, f"reason={dec['reason']:02x}"))
            R.append(("C2 [control/B17-observed] post-STOP sticky_host_error = 0", dec["sreason"] == 0, f"sreason={dec['sreason']:02x}"))
            R.append(("C3 [control/B17-observed] post-STOP consumed_TX_count = 1",
                      dec["ctx"] == 1, f"ctx={dec['ctx']}"))
            R.append(("C4 [control/B17-observed] STATUS elapsed_RUN_cycles == WAITEND.ticks (same run_ticks observation)",
                      dec["ticks"] == (we["ticks"] if we else dec["ticks"]),
                      f"status={dec['ticks']} waitend={we['ticks'] if we else None}"))
        else:
            # candidate mode: RECORD post-STOP values; assert NOTHING on them.
            R.append(("V1 [candidate/record] post-STOP execution_reason (source prediction for D07-v2: 0x03 HOST_STOP per g2_c128.sv:383-385; B17 control observed 0x11) - divergence REPORTED, not failed",
                      True, f"reason={dec['reason']:02x}"))
            R.append(("V2 [candidate/record] post-STOP sticky_host_error + flags (STOP clears sticky on D07-v2, g303_nibble_host.sv:401)",
                      True, f"sreason={dec['sreason']:02x} flags={dec['flags']:02x}"))
            R.append(("V3 [candidate/record] post-STOP consumed_TX_count", True, f"ctx={dec['ctx']}"))
            R.append(("V4 [candidate/record] STATUS elapsed_RUN_cycles vs WAITEND.ticks (B17 control: equal; D07-v2 run_ticks frozen at fault edge per g2_c128.sv:375-376) - offset REPORTED, not failed",
                      True, f"status={dec['ticks']} waitend={we['ticks'] if we else None}"
                      + (f" offset={dec['ticks'] - we['ticks']}" if we else "")))
    # --- T6: pin probe after terminal
    pin_m = PIN.search(log)
    if pin_m:
        g = pin_m.groups()
        R.append(("T6a pin probe: released (oe=00 val=00 raw=11111111), run=0 (structural, both modes)",
                  (g[1], g[2], g[3], g[4]) == ("00", "00", "11111111", "0"),
                  f"oe={g[1]} val={g[2]} raw={g[3]} run={g[4]}"))
        if mode == "control":
            R.append(("C5 [control/B17-observed] pin probe alert=1 (sticky on B17)",
                      g[5] == "1", f"alert={g[5]} hrdy={g[6]} rval={g[7]}"))
        else:
            R.append(("V5 [candidate/record] pin probe alert (source prediction for D07-v2: clear per g303_nibble_host.sv:666 fault||sticky||link_blocked after fault-clearing STOP; B17 control observed 1) - divergence REPORTED, not failed",
                      True, f"alert={g[5]} hrdy={g[6]} rval={g[7]}"))
    else:
        R.append(("T6a pin probe present", False, "missing"))
    # --- I: unobserved inference, separate and labeled
    if we:
        E = we["ticks"] - WAIT_LIMIT   # WAITEND.ticks is already run-relative: NO further subtraction
        R.append(("I1 [inferred, NOT directly observed] core stamp E = WAITEND.ticks - 22000 (run-relative, single subtraction); L = WAITEND.ticks; E_rel vs T*_rel",
                  True, f"E_rel={E} L_rel={we['ticks']} T*_rel={rel} (B17 reference: E = T*+1; D07-v2 value measured, not assumed)"))
    return R

def main():
    argv = sys.argv[1:]
    mode = "control"
    if "--mode" in argv:
        i = argv.index("--mode")
        mode = argv[i + 1]
    args = [a for j, a in enumerate(argv) if not (a == "--mode" or (j > 0 and argv[j-1] == "--mode"))]
    assert mode in ("control", "candidate"), f"mode={mode}"
    cap = args[0]
    out_json = args[1] if len(args) > 1 else None
    R = check(cap, mode)
    ok = all(r[1] for r in R)
    verdict = {
        "oracle": "check_gapA_d07v2_r2.py (G5.04 Gap A, D07-v2 single-capture per-wait oracle r2, 2026-12-07; pre-STOP/post-STOP split)",
        "mode": mode,
        "supersedes": "check_gapA_d07v2_r1.py (95712e18730d4d2c8042fff55695698c1f0b1d3be58af4ee587f803bc67faca3, qualified on the saved B17 capture; preserved)",
        "unvalidated": "r2 is UNVALIDATED (parse-verified only; no execution in the producing follow-up). control mode must replay 29/29 on the saved B17 GA3 capture at the next handoff before any candidate use; candidate mode is unvalidated by design (no candidate capture exists yet)",
        "capture": str(Path(cap).resolve()),
        "pass": ok,
        "predicates": [{"name": n, "pass": p, "detail": s} for n, p, s in R]}
    if mode == "candidate":
        verdict["candidate_expected"] = {
            "state": "STOPPED (0x7) - structural, asserted (P2)",
            "execution_reason": "0x03 HOST_STOP - SOURCE-BASED PREDICTION for D07-v2 (g2_c128.sv:383-385: accepted off-run framed STOP clears fault and sets reason 0x03), NOT an observed result; B17 control observed 0x11",
            "alert": "0 (clear) - SOURCE-BASED PREDICTION (g303_nibble_host.sv:666 fault||sticky||link_blocked; fault cleared on STOP per g2_c128.sv:383-385, sticky cleared per g303_nibble_host.sv:401); B17 control observed 1",
            "policy": "post-STOP value divergences from the B17 control are candidate-specific behavioral findings, REPORTED in the run record, not failures of the pre-STOP per-wait expiry check (W1-W7, BD1-BD2, T5)"}
    if out_json:
        Path(out_json).write_text(json.dumps(verdict, indent=1) + "\n")
    for n, p, s in R:
        print(("PASS" if p else "FAIL"), n, "|", s)
    print("VERDICT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
