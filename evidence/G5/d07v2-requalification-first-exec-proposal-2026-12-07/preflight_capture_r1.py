#!/usr/bin/env python3
"""preflight_capture_r1.py — standalone READ-ONLY capture preflight, revision r1 (2026-12-08).

Revision of preflight_capture.py (SHA 1b5305f9…, preserved unchanged) per the
advisor's review of the failed first suite attempt (commit 166d2014). Fixes,
and only these:
  F1  scenario opcode decoding: one opv() helper (scenario JSON stores `op`
      as JSON integers; the original called int(<int>, 0) -> TypeError).
  F2  required-event index built from the parsed $var declarations (the
      original unpacked three fields from two-field REQUIRED entries).
  F3  Icarus compact value forms accepted explicitly (b0/b1/bx/bz compact
      all-same for any width; b-binary of length 1..size with Icarus
      leading-zero stripping = left zero-pad). Everything else (other
      radices, over-long binary, bare multi-char) is REJECTED: fail closed
      on ambiguous/unsupported values.
  F4  banner regex matches the actual bench line
      "VCD info: dumpfile <path> opened for output."
  F5  initialization gap closed conservatively: the RUN window is derived
      from the ACTUAL uo[6] (RUNNING, g303_nibble_host.sv:665) waveform in
      the VCD (no log timestamp, no cross-stream claim): exactly one
      0->1 rise and one 1->0 fall with a known-0 baseline. Every required
      signal must be KNOWN AT RUN ENTRY (last event at or before entry is a
      known value) and must hold KNOWN values throughout [entry, exit]
      inclusive; otherwise REJECT as unproven during RUN. (T_settle is
      dropped: a late initialization would have moved it past the interval.)
  F6  behavioral findings recorded, never rejected: SCL (observed_pins_g
      bit0) high intervals within the RUN window, and the peer release
      (peer_oe 1->0) time in the window relative to the first ALERT rise
      (before/simultaneous/after). Recorded under behavior_findings with an
      explicit not-judged note; behavior failure != malformed evidence.
Also: explicit allow-list of VCD header sections (unknown $-section ->
REJECT, fail closed); uo (wire 8) added to the required signals (needed for
the RUNNING bound). No new cross-stream timing claim; no candidate STOP
adjudication; the tool still never judges behavior.

Read-only on all inputs. Writes only the verdict JSON (--out).
rc: 0 = ACCEPT (valid evidence)  3 = REJECT (malformed/incomplete evidence
or required state unproven during RUN)  1 = usage/internal error.
"""
import argparse, hashlib, json, re, sys

REQUIRED = {
    "pin_oe":          ("wire", 8),
    "peer_oe":         ("reg",  8),
    "peer_val":        ("reg",  8),
    "observed_pins_g": ("reg",  8),
    "alert":           ("wire", 1),
    "uo":              ("wire", 8),
}
RUNNING_BIT = 6          # uo[6] = RUNNING (g303_nibble_host.sv:665)
SCL_BIT = 0              # observed_pins_g[0] = SCL
OPS = {"STOP": 0x7F, "STAT": 0x01}
HEADER_SECTIONS = {"$date", "$version", "$timescale", "$scope", "$upscope",
                   "$enddefinitions", "$comment", "$dumpall", "$dumpvars",
                   "$end", "$var"}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def opv(op):
    """F1: scenario `op` is a JSON integer (or, defensively, a hex string)."""
    return int(op, 16) if isinstance(op, str) else int(op)

def dec_val(val, size):
    """F3: decode one Icarus VCD value for an `size`-bit signal.

    Explicitly supported forms (anything else -> None = unsupported):
      "0" "1" "x" "z"                     : all `size` bits that bit
      "b0" "b1" "bx" "bz"                 : compact all-same, any width
      "b[01xz]{L}" with 1 <= L <= size    : Icarus leading-zero-stripped
                                            binary; left zero-pad to size
    Returns an MSB-first string of `size` chars, or None.
    """
    if len(val) == 1 and val in "01xz":
        return val * size
    if val[0] == "b":
        body = val[1:]
        if not (1 <= len(body) <= size):
            return None
        if not all(c in "01xz" for c in body):
            return None
        return "0" * (size - len(body)) + body
    return None

def parse_vcd(path, reasons):
    """Returns (decl, markers, events, first_marker) or None. Appends reasons.
    events: {name: [(t, full_msb_first_or_None, raw_value), ...]} for REQUIRED."""
    with open(path, "r") as f:
        lines = [ln.rstrip("\n") for ln in f]
    n = len(lines)
    decl, codes = {}, {}
    ts_sections, ts_content = 0, None
    dv_start = dv_end = None
    first_header_marker = None
    i = 0
    while i < n:
        s = lines[i].strip()
        if s == "":
            i += 1
            continue
        if re.match(r"^#\d+$", s):
            if first_header_marker is None:
                first_header_marker = int(s[1:])
            i += 1
            continue
        if not s.startswith("$"):
            reasons.append(f"vcd: unsupported header line {s!r} outside a section (malformed)")
            return None
        if s == "$timescale":
            ts_sections += 1
            j, buf = i + 1, []
            while j < n and lines[j].strip() != "$end":
                buf.append(lines[j].strip())
                j += 1
            if j >= n:
                reasons.append("vcd: unterminated $timescale section (malformed)")
                return None
            ts_content = " ".join(buf)
            i = j + 1
            continue
        if s.split()[0] in ("$date", "$version", "$comment"):
            if s != s.split()[0] and s.endswith("$end"):
                i += 1
                continue
            j = i + 1
            while j < n and lines[j].strip() != "$end":
                j += 1
            if j >= n:
                reasons.append(f"vcd: unterminated {s} section (malformed)")
                return None
            i = j + 1
            continue
        if s.startswith("$var"):
            m = re.match(r"^\$var (\S+) (\d+) (\S) (\S+)(?: .*)? \$end$", s)
            if not m:
                reasons.append(f"vcd: malformed $var line: {s!r} (malformed)")
                return None
            vtype, size, code, name = m.group(1), int(m.group(2)), m.group(3), m.group(4)
            if size < 1:
                reasons.append(f"vcd: $var with size 0 for {name!r} (malformed)")
                return None
            if name in decl:
                reasons.append(f"vcd: duplicate $var declaration for {name!r} (ambiguous signal identity)")
                return None
            if code in codes:
                reasons.append(f"vcd: duplicate code {code!r} (used by {codes[code]!r} and {name!r}) (ambiguous signal identity)")
                return None
            decl[name] = (vtype, size, code)
            codes[code] = name
            i += 1
            continue
        if s == "$dumpvars":
            j = i + 1
            while j < n and lines[j].strip() != "$end":
                j += 1
            if j >= n:
                reasons.append("vcd: unterminated $dumpvars block (malformed)")
                return None
            dv_start, dv_end = i + 1, j
            i = dv_end + 1
            break
        tok = s.split()[0]
        if tok in ("$scope", "$upscope"):
            if not s.endswith("$end"):
                reasons.append(f"vcd: malformed {tok} line {s!r} (malformed)")
                return None
            i += 1
            continue
        if tok in ("$enddefinitions", "$dumpall", "$end"):
            i += 1
            continue
        reasons.append(f"vcd: unsupported $-section {s!r} in header (unknown extension, fail closed)")
        return None
    if dv_start is None:
        reasons.append("vcd: no $dumpvars block (malformed)")
        return None
    if ts_sections != 1:
        reasons.append(f"vcd: expected exactly one $timescale section, found {ts_sections} (non-1ps or malformed timescale)")
    elif ts_content != "1ps":
        reasons.append(f"vcd: $timescale content is {ts_content!r}, expected '1ps' (non-1ps timescale)")
    for name, (want_t, want_s) in REQUIRED.items():
        if name not in decl:
            reasons.append(f"vcd: required signal {name!r} not declared (missing signal identity)")
            continue
        t_, s_, _ = decl[name]
        if (t_, s_) != (want_t, want_s):
            reasons.append(f"vcd: required signal {name!r} declared as {t_} {s_}, expected {want_t} {want_s} (ambiguous signal identity)")
    # F2: required-event index from the parsed declarations
    req_codes = {name: decl[name][2] for name in REQUIRED if name in decl}
    events = {name: [] for name in REQUIRED}
    markers = [first_header_marker] if first_header_marker is not None else []
    t = None
    for idx in range(dv_start, n):
        if idx == dv_end:
            continue
        s = lines[idx].strip()
        if not s:
            continue
        in_dump = idx < dv_end
        if s.startswith("#"):
            if in_dump:
                reasons.append(f"vcd: time marker inside $dumpvars block: {s!r} (malformed)")
                return None
            m = re.match(r"^#(\d+)$", s)
            if not m:
                reasons.append(f"vcd: malformed time marker {s!r} (malformed)")
                return None
            tv = int(m.group(1))
            if markers and tv < markers[-1]:
                reasons.append(f"vcd: backward time step {markers[-1]} -> {tv} ps (marker #{len(markers)+1}) (backward time)")
            markers.append(tv)
            t = tv
            continue
        if s.startswith("$"):
            reasons.append(f"vcd: unexpected $-command in data section: {s!r} (malformed)")
            return None
        if " " in s:
            val, code = s.rsplit(" ", 1)
            if len(code) != 1:
                reasons.append(f"vcd: malformed value event {s!r} (code part not one character) (malformed)")
                return None
        else:
            if len(s) != 2:
                reasons.append(f"vcd: malformed value event {s!r} (expected <value><code>) (malformed)")
                return None
            val, code = s[0], s[1]
        if code not in codes:
            reasons.append(f"vcd: value event references undeclared code {code!r} in {s!r} (missing/ambiguous signal identity)")
            return None
        name = codes[code]
        if name in req_codes:
            full = dec_val(val, decl[name][1])   # F3
            if full is None:
                reasons.append(f"vcd: unsupported/ambiguous value {val!r} for {name!r} (declared size {decl[name][1]}) in {s!r} (fail closed)")
                return None
            events[name].append((0 if in_dump else t, full, val))
    if not markers:
        reasons.append("vcd: no time markers (malformed)")
    return decl, markers, events, first_header_marker

def parse_log(path, reasons):
    with open(path, "r") as f:
        lines = [ln.rstrip("\n") for ln in f]
    R = [
        ("banner",     re.compile(r"^VCD info: dumpfile (\S+) opened for output\.$")),   # F4
        ("budget",     re.compile(r"^BUDGET (\d+) cyc=(\d+) lim=(\d+) ok=(\d+)$")),
        ("frame",      re.compile(r"^FRAME (\d+) status=([0-9a-f]{2}) len=([0-9a-f]{2}) result=([0-9a-f]+) crcok=(\d)$")),
        ("respond",    re.compile(r"^RESPEND state=(\d+) armed=(\d+) iv=(\d+) sticky=(\d+) pr=(\d+) acc=([0-9a-f]+) dlen=([0-9a-f]+) atx=(\d+) ctx=(\d+) arx=(\d+) rx=(\d+) ticks=(\d+) reason=([0-9a-f]+) sreason=([0-9a-f]+)$")),
        ("peerstart",  re.compile(r"^PEERSTART (\S+) #(\d+)$")),
        ("runstart",   re.compile(r"^RUNSTART tick=(\d+)$")),
        ("cap",        re.compile(r"^CAP (\S+)=(\d+) sr=([0-9a-f]+)$")),
        ("acks",       re.compile(r"^ACKS (\S+)=(\d+) resp=(\d+)$")),
        ("stretch",    re.compile(r"^STRETCH (\S+) byte=(\d+) ticks=(\d+)$")),
        ("stretchend", re.compile(r"^STRETCHEND (\S+).*")),
        ("peerabort",  re.compile(r"^PEERABORT (\S+)$")),
        ("waitend",    re.compile(r"^WAITEND (\S+) wt=(\d+) running=(\d+) done=(\d+) fault=(\d+) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]+)$")),
        ("pin",        re.compile(r"^PIN (\S+) oe=([0-9a-f]{2}) val=([0-9a-f]{2}) raw=([01xXzZ]{8}) run=(\d) alert=(\d) hrdy=(\d) rval=(\d)$")),
        ("finish",     re.compile(r"^(?:\S+:\d+: )?\$finish called at (\d+) \(1ps\)$")),
    ]
    found = {k: [] for k, _ in R}
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        for k, rx in R:
            m = rx.match(s)
            if m:
                found[k].append((i, m.groups(), s))
                break
        else:
            reasons.append(f"log: unclassifiable line {i+1}: {s[:80]!r} (malformed bench log)")
            return None
    return found

def bit_of(full, bit):
    """bit index (0=LSB) of an MSB-first full string; 'x'/'z' if unknown bit."""
    if full is None:
        return None
    return full[len(full) - 1 - bit]

def transitions(ev, bit, lo=None, hi=None):
    """Consecutive-known transitions of `bit` in event list ev [(t, full, raw)].
    Returns list of (t_from, t_to, from_bit, to_bit)."""
    out, prev_t, prev_b = [], None, None
    for t, full, raw in ev:
        b = bit_of(full, bit)
        if b is None or b in "xz":
            prev_t, prev_b = None, None
            continue
        if prev_b is not None and b != prev_b:
            out.append((prev_t, t, prev_b, b))
        prev_t, prev_b = t, b
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    reasons, obs = [], {}
    obs["cross_stream_alignment"] = ("NOT asserted by this tool: bench log lines carry no "
        "timestamps; the log-tick to VCD-ps alignment is a documented prerequisite of the "
        "run record, not a preflight assertion. The RUN window below is derived from the "
        "VCD uo[6] (RUNNING) waveform itself, not from log records.")
    try:
        scen = json.load(open(a.scenario))
        items = scen["items"]
        peers = [p.get("label") for p in scen.get("peers", [])]
        frame_positions = [i for i, it in enumerate(items) if it.get("type") == "frame"]
        n = len(frame_positions)
        stop_items = [i for i in frame_positions if opv(items[i]["op"]) == OPS["STOP"]]
        if len(stop_items) != 1:
            reasons.append(f"scenario: expected exactly one STOP (0x7F) frame item, found {len(stop_items)} (fixture landmark identity not established)")
        stop_idx = sum(1 for i in range(stop_items[0]) if items[i].get("type") == "frame") if stop_items else None
        last_fp = frame_positions[-1] if frame_positions else None
        status_idx = n - 1
        if last_fp is None or opv(items[last_fp]["op"]) != OPS["STAT"]:
            reasons.append("scenario: last frame item is not STATUS (0x01) (fixture landmark identity not established)")
        wait_labels = [it.get("label") for it in items if it.get("type") == "wait_terminal"]
        pin_labels = [it.get("label") for it in items if it.get("type") == "pin_probe"]
        if len(wait_labels) != 1:
            reasons.append(f"scenario: expected exactly one wait_terminal item, found {len(wait_labels)}")
    except Exception as e:
        print(f"ERROR: scenario unreadable: {e}", file=sys.stderr)
        return 1
    behavior = None
    vcd = parse_vcd(a.trace, reasons)
    if vcd is not None:
        decl, markers, events, _ = vcd
        # ---- F5: RUN window from the actual uo[6] waveform ----
        entry = exit_ = None
        uo_ok = "uo" in events
        if uo_ok:
            tr_up = [(f, t) for (f, t, a0, b0) in transitions(events["uo"], RUNNING_BIT) if (a0, b0) == ("0", "1")]
            tr_dn = [(f, t) for (f, t, a0, b0) in transitions(events["uo"], RUNNING_BIT) if (a0, b0) == ("1", "0")]
            if len(tr_up) != 1:
                reasons.append(f"vcd: RUN entry unproven: expected exactly one uo[{RUNNING_BIT}] 0->1 rise, found {len(tr_up)} (unproven during RUN)")
            if len(tr_dn) != 1:
                reasons.append(f"vcd: RUN exit unproven: expected exactly one uo[{RUNNING_BIT}] 1->0 fall, found {len(tr_dn)} (unproven during RUN)")
            if len(tr_up) == 1 and len(tr_dn) == 1:
                f0, e0 = tr_up[0]
                f1, e1 = tr_dn[0]
                if not (f0 < e0 <= f1 < e1):
                    reasons.append(f"vcd: RUN window unproven: rise {f0}->{e0} and fall {f1}->{e1} not ordered rise-then-fall (unproven during RUN)")
                else:
                    entry, exit_ = e0, e1
        if entry is not None and exit_ is not None:
            obs["run_entry_ps"] = entry
            obs["run_exit_ps"] = exit_
            obs["run_window_source"] = f"uo[{RUNNING_BIT}] (RUNNING) waveform, measured in VCD ps"
            # unknown baseline before entry
            pre_unk = [t for t, full, raw in events["uo"]
                       if t < entry and bit_of(full, RUNNING_BIT) in (None, "x", "z")]
            if pre_unk:
                reasons.append(f"vcd: uo[{RUNNING_BIT}] unknown before RUN entry at t={pre_unk[0]} ps (0-baseline unproven) (unproven during RUN)")
            for name in REQUIRED:
                if name not in decl:
                    continue
                ev = sorted(events[name])
                at_entry = None
                for t, full, raw in ev:
                    if t <= entry:
                        at_entry = (t, full, raw)
                if at_entry is None or any(c in "xz" for c in at_entry[1]):
                    reasons.append(f"vcd: required signal {name!r} not known at RUN entry t={entry} ps (last event {at_entry}) (unproven during RUN)")
                    continue
                bad = [(t, raw) for t, full, raw in ev
                       if entry <= t <= exit_ and any(c in "xz" for c in full)]
                for t, raw in bad:
                    reasons.append(f"vcd: required signal {name!r} holds X/Z at t={t} ps within RUN window [{entry}, {exit_}] ps (value {raw!r}) (unproven during RUN)")
                    break
            # ---- F6: behavioral findings (recorded, never rejected) ----
            # piecewise SCL (observed_pins_g bit0) state over the trace
            timeline = []
            for t, full, raw in sorted(events["observed_pins_g"]):
                timeline.append((t, bit_of(full, SCL_BIT)))
            scl_intervals = []
            cur, seg_start = None, None
            for t1, b1 in timeline:
                if cur == "1" and b1 != "1":
                    hi = min(t1, exit_)
                    lo = max(seg_start, entry) if seg_start is not None else entry
                    if hi > lo:
                        scl_intervals.append((lo, hi))
                    seg_start = None
                elif cur != "1" and b1 == "1":
                    seg_start = t1
                cur = b1
            if cur == "1" and seg_start is not None:
                hi, lo = exit_, max(seg_start, entry)
                if hi > lo:
                    scl_intervals.append((lo, hi))
            alert_ev = sorted(events["alert"])
            alert_rise = None
            prev_b = None
            for t, full, raw in alert_ev:
                b = bit_of(full, 0)
                if b in (None, "x", "z"):
                    prev_b = None
                    continue
                if prev_b == "0" and b == "1" and entry <= t <= exit_:
                    alert_rise = t
                    break
                prev_b = b
            peer_ev = sorted(events["peer_oe"])
            peer_rel = None
            prev_b = None
            for t, full, raw in peer_ev:
                b = bit_of(full, 0)
                if b in (None, "x", "z"):
                    prev_b = None
                    continue
                if prev_b == "1" and b == "0" and entry <= t <= exit_ and peer_rel is None:
                    peer_rel = t
                prev_b = b
            behavior = {
                "note": ("Recorded, NOT judged: behavior failure is not malformed evidence; "
                         "adjudication belongs to the oracle (r2 candidate mode) under a "
                         "separate grant. All times are VCD-internal ps."),
                "scl_high_in_run_window": ({
                    "intervals": len(scl_intervals),
                    "first_start_ps": scl_intervals[0][0] if scl_intervals else None,
                    "last_end_ps": scl_intervals[-1][1] if scl_intervals else None,
                } if scl_intervals else None),
                "peer_release_in_run_window": ({
                    "time_ps": peer_rel,
                    "alert_first_rise_ps": alert_rise,
                    "relation": (None if (peer_rel is None or alert_rise is None)
                                 else ("simultaneous" if peer_rel == alert_rise
                                       else ("before ALERT rise" if peer_rel < alert_rise
                                             else "after ALERT rise"))),
                } if peer_rel is not None else None),
                "alert_first_rise_ps": alert_rise,
            }
        obs.update({
            "vcd_first_marker_ps": markers[0] if markers else None,
            "vcd_last_marker_ps": markers[-1] if markers else None,
            "vcd_marker_count": len(markers),
        })
    F = parse_log(a.log, reasons)
    if F is not None:
        fr_idx = [int(g[0]) for (_, g, _) in F["frame"]]
        if fr_idx != list(range(n)):
            reasons.append(f"log: FRAME indices {fr_idx[:25]}{'...' if len(fr_idx) > 25 else ''} do not equal exactly 0..{n-1} in order (missing/duplicate/misordered FRAME landmark)")
        bud_idx = [int(g[0]) for (_, g, _) in F["budget"]]
        if bud_idx != list(range(n)):
            reasons.append(f"log: BUDGET indices {bud_idx[:25]}{'...' if len(bud_idx) > 25 else ''} do not equal exactly 0..{n-1} in order (missing/duplicate/misordered BUDGET landmark)")
        if len(F["respond"]) != n:
            reasons.append(f"log: RESPEND count {len(F['respond'])} != frame count {n} (missing/duplicate RESPEND landmark)")
        if bud_idx == list(range(n)) and fr_idx == list(range(n)):
            bp = {int(g[0]): pos for (pos, g, _) in F["budget"]}
            fp = {int(g[0]): pos for (pos, g, _) in F["frame"]}
            for i in range(n):
                if not (bp[i] < fp[i] and (i == n - 1 or fp[i] < bp[i + 1])):
                    reasons.append(f"log: BUDGET/FRAME interleaving broken at index {i} (misordered fixture landmark)")
                    break
        if len(F["runstart"]) != 1:
            reasons.append(f"log: RUNSTART count {len(F['runstart'])} != 1 (missing/duplicate RUNSTART landmark)")
        if len(F["waitend"]) != 1:
            reasons.append(f"log: WAITEND count {len(F['waitend'])} != 1 (missing/duplicate WAITEND landmark)")
        elif wait_labels and F["waitend"][0][1][0] != wait_labels[0]:
            reasons.append(f"log: WAITEND label {F['waitend'][0][1][0]!r} != scenario label {wait_labels[0]!r} (misidentified WAITEND landmark)")
        if len(F["pin"]) != len(pin_labels):
            reasons.append(f"log: PIN probe count {len(F['pin'])} != scenario count {len(pin_labels)} (missing/duplicate PIN landmark)")
        elif [g[0] for (_, g, _) in F["pin"]] != pin_labels:
            reasons.append(f"log: PIN probe labels {[g[0] for (_, g, _) in F['pin']]} != scenario {pin_labels} (misidentified PIN landmark)")
        if len(F["finish"]) != 1:
            reasons.append(f"log: $finish count {len(F['finish'])} != 1 (missing/duplicate $finish landmark)")
        ps = F["peerstart"]
        if len(ps) != len(peers) or sorted(g[0] for (_, g, _) in ps) != sorted(peers):
            reasons.append(f"log: PEERSTART labels {[g[0] for (_, g, _) in ps]} != scenario peers {peers} (missing/duplicate PEERSTART landmark)")
        for k in ("stretch", "stretchend", "peerabort", "cap", "acks"):
            for (pos, g, s) in F[k]:
                if g[0] not in peers:
                    reasons.append(f"log: {k.upper()} label {g[0]!r} not a scenario peer (misidentified landmark)")
                    break
        # ---- ordering (directly measured from log line positions) ----
        o_rs = F["runstart"][0][0] if F["runstart"] else None
        o_we = F["waitend"][0][0] if F["waitend"] else None
        o_fin = F["finish"][0][0] if F["finish"] else None
        o_stop = next((p for (p, g, _) in F["frame"] if int(g[0]) == stop_idx), None) if stop_idx is not None else None
        o_status = next((p for (p, g, _) in F["frame"] if int(g[0]) == status_idx), None)
        pin_pos = [p for (p, g, _) in F["pin"]]
        for (p, g, s) in ps:
            if o_rs is not None and p >= o_rs:
                reasons.append(f"log: PEERSTART (line {p+1}) not before RUNSTART (line {o_rs+1}) (misordered fixture landmark)")
        chain = [("RUNSTART", o_rs), ("WAITEND", o_we), ("STOP_FRAME", o_stop),
                 ("STATUS_FRAME", o_status), ("$finish", o_fin)]
        prev = None
        for nm, p in chain:
            if p is None:
                continue
            if prev is not None and p <= prev[1]:
                reasons.append(f"log: ordering violation: {nm} (line {p+1}) not after {prev[0]} (line {prev[1]+1}) (misordered fixture landmark)")
            prev = (nm, p)
        for p in pin_pos:
            if o_stop is not None and o_status is not None and not (o_stop < p < o_status):
                reasons.append(f"log: PIN probe (line {p+1}) not between STOP frame (line {o_stop+1}) and final STATUS frame (line {o_status+1}) (misordered fixture landmark)")
        if o_rs is not None and o_we is not None:
            for k in ("stretch", "stretchend", "peerabort", "cap", "acks"):
                for (p, g, s) in F[k]:
                    if not (o_rs < p < o_we):
                        reasons.append(f"log: {k.upper()} (line {p+1}) outside (RUNSTART, WAITEND) window (misordered fixture landmark)")
                        break
        obs.update({
            "runstart_tick": F["runstart"][0][1][0] if F["runstart"] else None,
            "finish_ps": int(F["finish"][0][1][0]) if F["finish"] else None,
            "waitend_line": F["waitend"][0][2] if F["waitend"] else None,
            "stretch_count": len(F["stretch"]),
            "stretchend_count": len(F["stretchend"]),
            "peerabort_count": len(F["peerabort"]),
            "stop_frame_line": next((s for (p, g, s) in F["frame"] if int(g[0]) == stop_idx), None) if stop_idx is not None else None,
            "status_frame_line": next((s for (p, g, s) in F["frame"] if int(g[0]) == status_idx), None),
            "pin_lines": [s for (_, g, s) in F["pin"]],
            "banner": F["banner"][0][2] if F["banner"] else None,
            "n_frames": n, "stop_frame_index": stop_idx, "status_frame_index": status_idx,
        })
    verdict = "ACCEPT" if not reasons else "REJECT"
    try:
        self_sha = sha256(__file__)
    except Exception:
        self_sha = None
    out = {
        "status": verdict,
        "reasons": reasons,
        "observations": obs,
        "behavior_findings": behavior,
        "inputs": {
            "trace": {"path": a.trace, "sha256": sha256(a.trace)},
            "log": {"path": a.log, "sha256": sha256(a.log)},
            "scenario": {"path": a.scenario, "sha256": sha256(a.scenario)},
        },
        "tool": {"name": "preflight_capture_r1.py", "sha256": self_sha},
    }
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    print(f"PREFLIGHT {verdict}")
    if reasons:
        for r in reasons:
            print(f"  REASON: {r}")
    else:
        print(f"  timescale=1ps; signal identity OK (incl. uo wire 8); time markers OK; "
              f"RUN window from uo[{RUNNING_BIT}] waveform = [{obs.get('run_entry_ps')}, {obs.get('run_exit_ps')}] ps; "
              f"required signals known at RUN entry and throughout the window; fixture landmarks OK (n={n}, STOP=frame {stop_idx}, STATUS=frame {status_idx})")
    print(f"  observations: runstart_tick={obs.get('runstart_tick')}, finish_ps={obs.get('finish_ps')}, vcd_markers={obs.get('vcd_marker_count')} [{obs.get('vcd_first_marker_ps')}..{obs.get('vcd_last_marker_ps')}]; cross-stream alignment NOT asserted; RUN window from VCD uo[{RUNNING_BIT}] waveform")
    return 0 if verdict == "ACCEPT" else 3

if __name__ == "__main__":
    sys.exit(main())
