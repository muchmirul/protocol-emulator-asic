#!/usr/bin/env python3
"""
preflight_capture.py — standalone READ-ONLY capture preflight for the
G5.04 Gap A 22,000-edge directed per-wait expiry check (fixed GA3 bench).

Decides whether a capture (trace.vcd + native.log + scenario.json) is
VALID EVIDENCE — structurally sound — before any behavioral predicate
(oracle) is applied. It checks evidence validity only:

  VCD:  exactly one $timescale section with content 1ps; signal identity
        (each required signal declared exactly once with exact type/size,
        all codes unique single characters); time markers well-formed
        (non-negative integers) and non-decreasing; value events
        well-formed (declared code, iverilog value-first convention,
        single 0/1/x/z or b-prefixed binary of exact width); required
        signals settle (each eventually holds a known value, dumpvars
        counts as t=0) and hold known values at all times from
        T_settle (the last required signal's first-known time) through
        the final marker.
  LOG:  fixture landmarks present, un-duplicated, and in the fixed-bench
        order: every PEERSTART before RUNSTART; RUNSTART before WAITEND;
        WAITEND before the STOP frame; STOP frame before every PIN
        probe; every PIN probe before the final STATUS frame; final
        STATUS frame before $finish; STRETCH/STRETCHEND/PEERABORT/CAP/
        ACKS (if any) inside the (RUNSTART, WAITEND) window with
        scenario peer labels; FRAME indices exactly 0..n-1 in order;
        BUDGET indices exactly 0..n-1 in order, interleaved before each
        FRAME; RESPEND count == n; RUNSTART/WAITEND/$finish unique;
        WAITEND label and PIN labels exactly the scenario's.

It NEVER judges behavior (bit values, reason codes, timing deltas,
alert levels) — an observed SCL high or an early peer release on a
valid trace is a behavior finding for the oracle, not a preflight
failure. It NEVER performs cross-stream timestamp comparison: the
bench log lines carry no timestamps, and the log-tick to VCD-ps
alignment (source-supported tick*50,000 ps + 25,000 ps offset for this
bench) is a documented prerequisite of the run record, asserted nowhere
in this tool.

Read-only on all inputs. Writes only the verdict JSON (--out).
rc: 0 = ACCEPT (valid evidence)  3 = REJECT (malformed/incomplete
evidence)  1 = usage/internal error.
"""
import argparse, hashlib, json, re, sys

REQUIRED = {
    "pin_oe":          ("wire", 8),
    "peer_oe":         ("reg",  8),
    "peer_val":        ("reg",  8),
    "observed_pins_g": ("reg",  8),
    "alert":           ("wire", 1),
}
OPS = {"STOP": 0x7F, "STAT": 0x01}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def parse_vcd(path, reasons):
    """Returns (decl, markers, req_events) or None. Appends to reasons."""
    with open(path, "r") as f:
        lines = [ln.rstrip("\n") for ln in f]
    n = len(lines)
    decl, codes = {}, {}
    ts_sections, ts_content = 0, None
    dv_start = dv_end = None   # 0-based: $dumpvars at dv_start-? , block i+1..j-1, $end at j
    i = 0
    while i < n:
        s = lines[i].strip()
        if s == "$timescale":
            ts_sections += 1
            j = i + 1
            buf = []
            while j < n and lines[j].strip() != "$end":
                buf.append(lines[j].strip())
                j += 1
            if j >= n:
                reasons.append("vcd: unterminated $timescale section")
                return None
            ts_content = " ".join(buf)
            i = j + 1
            continue
        if s.startswith("$var"):
            m = re.match(r"^\$var (\S+) (\d+) (\S) (\S+)(?: .*)? \$end$", s)
            if not m:
                reasons.append(f"vcd: malformed $var line: {s!r}")
                return None
            vtype, size, code, name = m.group(1), int(m.group(2)), m.group(3), m.group(4)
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
                reasons.append("vcd: unterminated $dumpvars block")
                return None
            dv_start, dv_end = i + 1, j
            i = dv_end + 1
            break
        i += 1
    if dv_start is None:
        reasons.append("vcd: no $dumpvars block")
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
    markers = []
    req_events = {c: [] for (_, _, c) in REQUIRED.values()}
    t, last_t = None, None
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
                reasons.append(f"vcd: malformed time marker {s!r}")
                return None
            t = int(m.group(1))
            if last_t is not None and t < last_t:
                reasons.append(f"vcd: backward time step {last_t} -> {t} ps (marker #{len(markers)+1}) (backward time)")
            last_t = t
            markers.append(t)
            continue
        if s.startswith("$"):
            reasons.append(f"vcd: unexpected $-command in data section: {s!r} (malformed)")
            return None
        if " " in s:
            val, code = s.rsplit(" ", 1)
            if len(code) != 1:
                reasons.append(f"vcd: malformed value event {s!r} (code part not one character)")
                return None
        else:
            if len(s) != 2:
                reasons.append(f"vcd: malformed value event {s!r} (expected <value><code>)")
                return None
            val, code = s[0], s[1]
        if code not in codes:
            reasons.append(f"vcd: value event references undeclared code {code!r} in {s!r} (missing/ambiguous signal identity)")
            return None
        name = codes[code]
        _, size, _ = decl[name]
        ok_val = (len(val) == 1 and val in "01xz") or \
                 (val[0] == "b" and len(val) == 1 + size and all(c in "01xz" for c in val[1:]))
        if not ok_val:
            reasons.append(f"vcd: malformed value {val!r} for {name!r} (declared size {size}) in {s!r} (unknown radix or width mismatch)")
            return None
        if code in req_events:
            known = not any(c in "xz" for c in val)
            req_events[code].append((0 if in_dump else t, known))
    if not markers:
        reasons.append("vcd: no time markers in data section (malformed)")
    return decl, markers, req_events

def parse_log(path, reasons):
    with open(path, "r") as f:
        lines = [ln.rstrip("\n") for ln in f]
    R = [
        ("banner",     re.compile(r"^VCD info: dumpfile (\S+)$")),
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

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trace", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    reasons, obs = [], {}
    obs["cross_stream_alignment"] = ("NOT asserted by this tool: bench log lines carry no "
        "timestamps; the log-tick to VCD-ps alignment (source-supported "
        "tick*50,000 ps + 25,000 ps offset for this bench) is a documented "
        "prerequisite of the run record, not a preflight assertion.")
    try:
        scen = json.load(open(a.scenario))
        items = scen["items"]
        peers = [p.get("label") for p in scen.get("peers", [])]
        frame_positions = [i for i, it in enumerate(items) if it.get("type") == "frame"]
        n = len(frame_positions)
        stop_items = [i for i in frame_positions
                      if int(items[i]["op"], 16 if isinstance(items[i]["op"], str) else 0) == OPS["STOP"]]
        if len(stop_items) != 1:
            reasons.append(f"scenario: expected exactly one STOP (0x7F) frame item, found {len(stop_items)} (fixture landmark identity not established)")
        stop_idx = sum(1 for i in range(stop_items[0]) if items[i].get("type") == "frame") if stop_items else None
        last_fp = frame_positions[-1] if frame_positions else None
        status_idx = n - 1
        if last_fp is None or int(items[last_fp]["op"], 16 if isinstance(items[last_fp]["op"], str) else 0) != OPS["STAT"]:
            reasons.append("scenario: last frame item is not STATUS (0x01) (fixture landmark identity not established)")
        wait_labels = [it.get("label") for it in items if it.get("type") == "wait_terminal"]
        pin_labels = [it.get("label") for it in items if it.get("type") == "pin_probe"]
        if len(wait_labels) != 1:
            reasons.append(f"scenario: expected exactly one wait_terminal item, found {len(wait_labels)}")
    except Exception as e:
        print(f"ERROR: scenario unreadable: {e}", file=sys.stderr)
        return 1
    vcd = parse_vcd(a.trace, reasons)
    if vcd is not None:
        decl, markers, req_events = vcd
        first_known = {}
        for name in REQUIRED:
            if name not in decl:
                continue
            code = decl[name][2]
            fk = next((t for (t, known) in req_events[code] if known), None)
            if fk is None:
                reasons.append(f"vcd: required signal {name!r} never holds a known value (unknown/uninitialized required bit)")
            else:
                first_known[name] = fk
        if first_known:
            t_settle = max(first_known.values())
            obs["t_settle_ps"] = t_settle
            for name in REQUIRED:
                if name not in decl:
                    continue
                code = decl[name][2]
                for (t, known) in req_events[code]:
                    if not known and t >= t_settle:
                        reasons.append(f"vcd: required signal {name!r} holds X/Z at t={t} ps >= T_settle={t_settle} ps (X/Z interruption in relevant interval)")
                        break
        obs.update({
            "vcd_first_marker_ps": markers[0] if markers else None,
            "vcd_last_marker_ps": markers[-1] if markers else None,
            "vcd_marker_count": len(markers),
            "required_first_known_ps": first_known or None,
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
    out = {
        "status": verdict,
        "reasons": reasons,
        "observations": obs,
        "inputs": {
            "trace": {"path": a.trace, "sha256": sha256(a.trace)},
            "log": {"path": a.log, "sha256": sha256(a.log)},
            "scenario": {"path": a.scenario, "sha256": sha256(a.scenario)},
        },
    }
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    print(f"PREFLIGHT {verdict}")
    if reasons:
        for r in reasons:
            print(f"  REASON: {r}")
    else:
        print(f"  timescale=1ps; signal identity OK; time markers OK; required signals settled at T_settle={obs.get('t_settle_ps')} ps, known through final marker; fixture landmarks OK (n={n}, STOP=frame {stop_idx}, STATUS=frame {status_idx})")
    print(f"  observations: runstart_tick={obs.get('runstart_tick')}, finish_ps={obs.get('finish_ps')}, vcd_markers={obs.get('vcd_marker_count')} [{obs.get('vcd_first_marker_ps')}..{obs.get('vcd_last_marker_ps')}]; cross-stream alignment NOT asserted")
    return 0 if verdict == "ACCEPT" else 3

if __name__ == "__main__":
    sys.exit(main())
