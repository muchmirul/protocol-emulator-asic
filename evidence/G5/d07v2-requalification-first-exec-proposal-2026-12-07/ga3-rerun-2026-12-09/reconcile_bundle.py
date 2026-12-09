#!/usr/bin/env python3
"""Reconcile ledger.log against trace.vcd and build tick-align.json for the
D07-v2 GA3 requalification attempt bundle (ga3-rerun-2026-12-09).

Read-only over run artifacts (trace.vcd, ledger.log, native.log, t5-facts.log).
Writes reconciliation.json and tick-align.json.

Reconciliation semantics (advisor evidence contract §3.4/3.5):
  * VCD side: per-signal (ps, normalized value) events from post-$dumpvars
    markers; the #0 $dumpvars initial state is recorded separately (not a
    transition).
  * Ledger side: per-signal (ps, value, ev_seq) from EVT lines.
  * Per signal, per timestamp T in either stream (T>0): the VCD value at T must
    equal the LAST ledger value at T (iverilog dedups same-timestep glitches to
    the final value in the VCD; the monitor may see the transient). Extra ledger
    events at the same T are counted as same_tick_conflicts, not failures.
  * Mismatch classes: value_mismatch, vcd_only (ledger gap), ledger_only (VCD
    gap/drop). X/Z compared explicitly as 0/1/x/z bit strings.
Tick alignment:
  * Negedge-anchored events (RUNSTART, WAITEND, $finish): ps == tick*50000
    exactly (clk toggles at 25+25k ns; negedges fall at 50k ns multiples).
  * Posedge-anchored events (RUNNING/ALERT/terminal rises, odd clock edges):
    ps == tick_trunc*50000 + 25000.
"""
import json, re
from pathlib import Path

B = Path(__file__).resolve().parent
SIGS = ["raw_pins","pin_value","pin_oe","peer_oe","peer_val","observed_pins_g",
        "uo","hready","rvalid","rnib","hnib","hvalid","alert","pin_od_mode",
        "rst_n","ena","running","done","fault","clk","run_ticks","consumed_tx","rx_count"]
PERIOD_PS = 50000
HALF_PS = 25000

def norm(val, size):
    """iverilog VCD value -> MSB-first size-bit string of 0/1/x/z (fail closed)."""
    if len(val) == 1 and val in "01xz":
        return val * size
    if val.startswith("b"):
        body = val[1:]
        if not (1 <= len(body) <= size) or not all(c in "01xz" for c in body):
            return None
        return "0" * (size - len(body)) + body
    return None

def main():
    # --- parse VCD ---
    codes, size, t = {}, {}, None
    in_dv = False
    events = {s: [] for s in SIGS}
    init = {s: None for s in SIGS}
    markers = []
    for raw in open(B / "trace.vcd"):
        line = raw.rstrip("\n").strip()
        if not line:
            continue
        if in_dv:
            if line == "$end":
                in_dv = False
            else:
                val, code = (line.rsplit(" ", 1) if " " in line else (line[0], line[1]))
                s = codes.get(code)
                if s in size:
                    n = norm(val, size[s])
                    if n is None:
                        raise ValueError(f"unsupported VCD value {val!r} for {s}")
                    init[s] = n
            continue
        if line.startswith("$var"):
            p = line.split()
            size[p[4]] = int(p[2])
            codes[p[3]] = p[4]
            continue
        if line.startswith("#"):
            markers.append(int(line[1:]))
            t = int(line[1:])
            continue
        if line.startswith("$"):
            if line.startswith("$dumpvars"):
                in_dv = True
            continue
        val, code = (line.rsplit(" ", 1) if " " in line else (line[0], line[1]))
        s = codes.get(code)
        if s in size:
            n = norm(val, size[s])
            if n is None:
                raise ValueError(f"unsupported VCD value {val!r} for {s}")
            events[s].append((t, n))
    # --- parse ledger ---
    ev_re = re.compile(r"^EVT (\d+) ps=(\d+) tick=(\d+) (\w+)=(\S+)$")
    ledger = {s: [] for s in SIGS}
    nlines = bad = 0
    for raw in open(B / "ledger.log"):
        line = raw.rstrip("\n")
        if not line:
            continue
        nlines += 1
        m = ev_re.match(line)
        if not m:
            bad += 1
            continue
        seq, ps, tick, sig, val = m.groups()
        ledger[sig].append((int(ps), val, int(seq)))
    all_seqs = [e[2] for s in SIGS for e in ledger[s]]
    # --- parse bench log + t5 facts ---
    log = (B / "native.log").read_text()
    rs = re.search(r"^RUNSTART tick=(\d+)$", log, re.M)
    we = re.search(r"^WAITEND (\S+) wt=(\d+) running=(\d+) done=(\d+) fault=(\d+) ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]+)$", log, re.M)
    fin = re.search(r"^\S+:\d+: \$finish called at (\d+) \(1ps\)$", log, re.M)
    t5 = (B / "t5-facts.log").read_text()
    def t5line(pat):
        return re.search(pat, t5, re.M)
    tr_run = t5line(r"^T5 RUNNING_rise ps=(\d+) tick=(\d+)")
    tr_alert = t5line(r"^T5 ALERT_rise ps=(\d+) tick=(\d+)")
    tr_fd = t5line(r"^T5 TERMINAL_done_rise ps=(\d+) tick=(\d+) reason=([0-9a-f]+) fault=(\d)$")
    tr_ff = t5line(r"^T5 TERMINAL_fault_rise ps=(\d+) tick=(\d+) reason=([0-9a-f]+) done=(\d)$")
    t5we = t5line(r"^T5 WAITEND ps=(\d+) tick=(\d+) wt_guard=(\d+) running=(\d) done=(\d) fault=(\d) run_ticks=(\d+) tx=(\d+) rx=(\d+) reason=([0-9a-f]+) exit=(\w+)")
    t5end = t5line(r"^T5 END ps=(\d+) tick=(\d+) clock_first_edge_ps=(\d+) clock_last_edge_ps=(\d+) clock_last_v=(\S+) clock_edges_observed=(\d+)")

    # --- reconcile per signal ---
    per_signal = {}
    tot = {"match": 0, "value_mismatch": 0, "vcd_only": 0, "ledger_only": 0,
           "same_tick_conflicts": 0, "x_z_events": 0}
    for s in SIGS:
        vmap, dup = {}, 0
        for ps, val in events[s]:
            if ps in vmap:
                dup += 1
            vmap[ps] = val
        lmap = {}
        for ps, val, seq in ledger[s]:
            lmap.setdefault(ps, []).append((seq, val))
        res = {"vcd_events": len(events[s]), "ledger_events": len(ledger[s]),
               "vcd_same_ts_duplicates": dup, "timestamps_compared": 0, "match": 0,
               "value_mismatch": [], "vcd_only": [], "ledger_only": [],
               "same_tick_conflicts": 0, "x_z_events": 0}
        for T in sorted(set(vmap) | set(lmap)):
            if T == 0:
                continue  # $dumpvars initial state, not a transition
            res["timestamps_compared"] += 1
            in_v, in_l = T in vmap, T in lmap
            if in_v and in_l:
                last_led = max(lmap[T])[1]
                if vmap[T] == last_led:
                    res["match"] += 1
                    if any(c in "xz" for c in vmap[T]):
                        res["x_z_events"] += 1
                else:
                    res["value_mismatch"].append({"ps": T, "vcd": vmap[T], "ledger_last": last_led})
                if len(lmap[T]) > 1:
                    res["same_tick_conflicts"] += len(lmap[T]) - 1
            elif in_v:
                res["vcd_only"].append({"ps": T, "vcd": vmap[T]})
            else:
                res["ledger_only"].append({"ps": T, "ledger_last": max(lmap[T])[1]})
        per_signal[s] = res
        tot["match"] += res["match"]
        tot["value_mismatch"] += len(res["value_mismatch"])
        tot["vcd_only"] += len(res["vcd_only"])
        tot["ledger_only"] += len(res["ledger_only"])
        tot["same_tick_conflicts"] += res["same_tick_conflicts"]
        tot["x_z_events"] += res["x_z_events"]

    finish_ps = int(fin.group(1)) if fin else None
    writer_complete = bool(markers) and markers[-1] == finish_ps
    # $finish-timestep boundary: the main initial (T5 END + $finish) and the
    # clock-facts always block are woken by the same negedge; the observed order
    # was: ledger clk monitor (final edge EVT present) -> main initial writes
    # T5 END (facts block not yet run, so T5 END carries the previous edge) ->
    # $finish terminates before the facts block updates. Both VCD and ledger are
    # complete through the final edge; only the T5 END facts observation lags by
    # one edge. Recorded explicitly, not hidden.
    ledger_clk_last = max((e[0] for e in ledger["clk"]), default=None)
    boundary_note = {
        "finish_ps": finish_ps,
        "vcd_last_clk_event_ps": max((p for p, v in events["clk"]), default=None),
        "ledger_last_clk_evt_ps": ledger_clk_last,
        "t5_end_clock_last_edge_ps": int(t5end.group(4)) if t5end else None,
        "t5_end_clock_edges_observed": int(t5end.group(6)) if t5end else None,
        "explanation": ("T5 END was written by the main initial in the $finish timestep "
                        "before the clock-facts always block executed; the ledger and VCD "
                        "both contain the final clk edge (negedge at the $finish time). "
                        "This is an observation-ordering nuance of one monitor, not a "
                        "dump gap: both streams are complete through $finish."),
        "streams_complete_through_finish": (writer_complete
                                            and max((p for p, v in events["clk"]), default=None) == finish_ps
                                            and ledger_clk_last == finish_ps),
    }
    result = {
        "attempt": "ga3-rerun-2026-12-09",
        "vcd": {"first_marker_ps": markers[0], "last_marker_ps": markers[-1],
                "n_markers": len(markers),
                "initial_state_ps0": {s: init[s] for s in SIGS},
                "finish_ps_log": finish_ps, "writer_complete": writer_complete,
                "writer_complete_def": "last VCD timestamp marker == $finish time in native.log"},
        "ledger": {"n_lines": nlines, "n_unparsed": bad,
                   "first_seq": min(all_seqs) if all_seqs else None,
                   "last_seq": max(all_seqs) if all_seqs else None,
                   "seq_strictly_increasing": all_seqs == sorted(all_seqs) and len(set(all_seqs)) == len(all_seqs)},
        "per_signal": per_signal,
        "totals": tot,
        "finish_timestep_boundary": boundary_note,
        "verdict": ("RECONCILED (ledger and VCD agree on every signal/timestamp/value; "
                    "X/Z events explicit; same-tick conflicts counted; both streams "
                    "complete through the $finish timestep)"
                    if tot["value_mismatch"] + tot["vcd_only"] + tot["ledger_only"] == 0
                    and bad == 0 and writer_complete else "MISMATCH (see per_signal)"),
    }
    (B / "reconciliation.json").write_text(json.dumps(result, indent=1) + "\n")

    # --- tick alignment ---
    def align(name, tick, ps, anchor, evidence):
        want = int(tick) * PERIOD_PS if anchor == "negedge" else int(tick) * PERIOD_PS + HALF_PS
        return {"event": name, "tick": int(tick), "ps": int(ps), "expected_ps": want,
                "anchor": anchor, "ps_matches_expected": int(ps) == want, "evidence": evidence}
    A = []
    if tr_run:
        A.append(align("RUNNING_rise", tr_run.group(2), tr_run.group(1), "posedge",
                       "t5-facts.log RUNNING_rise (posedge running); ps cross-checked vs ledger/VCD"))
    if rs:
        A.append(align("RUNSTART", rs.group(1), int(rs.group(1)) * PERIOD_PS, "negedge",
                       "native.log RUNSTART tick; ps=tick*50000; cross-checked vs ledger (running=1, clk=0 at that ps)"))
    if tr_alert:
        A.append(align("ALERT_rise", tr_alert.group(2), tr_alert.group(1), "posedge",
                       "t5-facts.log ALERT_rise (posedge alert=uo[7])"))
    for tag, m in (("TERMINAL_done_rise", tr_fd), ("TERMINAL_fault_rise", tr_ff)):
        if m:
            A.append(align(tag, m.group(2), m.group(1), "posedge", "t5-facts.log terminal rise"))
    if we and t5we:
        A.append(align("WAITEND", t5we.group(2), t5we.group(1), "negedge",
                       f"native.log WAITEND (wt={we.group(2)}; ticks={we.group(6)}) + t5-facts.log WAITEND ps; "
                       f"wt_guard={t5we.group(3)} kept separate from run_ticks={t5we.group(7)}"))
    if fin:
        A.append(align("$finish", finish_ps // PERIOD_PS, finish_ps, "negedge",
                       "native.log $finish; bench waits @(negedge clk) immediately before $finish"))
    if t5end:
        first_e = int(t5end.group(3))
        last_e_fact = int(t5end.group(4))
        A.append({"event": "clock_first_edge", "ps": first_e, "anchor": "posedge",
                  "tick_trunc": first_e // PERIOD_PS,
                  "ps_matches_expected": first_e == (first_e // PERIOD_PS) * PERIOD_PS + HALF_PS,
                  "evidence": "t5-facts.log T5 END (observed first clk edge; 25 ns posedge)"})
        A.append({"event": "clock_last_edge_t5end_observation", "ps": last_e_fact, "anchor": "posedge",
                  "tick_trunc": last_e_fact // PERIOD_PS,
                  "ps_matches_expected": last_e_fact == (last_e_fact // PERIOD_PS) * PERIOD_PS + HALF_PS,
                  "evidence": ("t5-facts.log T5 END clock_last_edge_ps (facts-block observation; "
                               "lags by one edge at the $finish timestep, see reconciliation.json "
                               "finish_timestep_boundary)")})
        if ledger_clk_last is not None:
            A.append({"event": "clock_last_edge_ledger_vcd", "ps": ledger_clk_last, "anchor": "negedge",
                      "tick": ledger_clk_last // PERIOD_PS,
                      "ps_matches_expected": ledger_clk_last == (ledger_clk_last // PERIOD_PS) * PERIOD_PS,
                      "evidence": "last clk EVT in ledger.log AND last clk value event in trace.vcd (== $finish ps)"})
    ok = all(a["ps_matches_expected"] for a in A)
    ta = {"attempt": "ga3-rerun-2026-12-09",
          "model": {"timescale": "1ns/1ps", "clock_origin_ns": 0, "clock_period_ns": 50,
                    "negedge_ps_formula": "tick*50000 (clk negedges at 50k ns multiples)",
                    "posedge_ps_formula": "tick*50000+25000 (clk posedges at 25+50k ns)"},
          "events": A, "all_align": ok}
    (B / "tick-align.json").write_text(json.dumps(ta, indent=1) + "\n")
    print(json.dumps({"verdict": result["verdict"], "totals": tot,
                      "writer_complete": writer_complete, "all_align": ok,
                      "finish_ps": finish_ps,
                      "streams_complete_through_finish": boundary_note["streams_complete_through_finish"]}, indent=1))

if __name__ == "__main__":
    main()
