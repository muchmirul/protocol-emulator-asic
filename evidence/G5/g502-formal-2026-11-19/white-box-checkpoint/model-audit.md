# G5.02 candidate-model audit — white-box BTOR2 (2026-11-20T14:24:33Z, updated 2026-11-20T17:37:44Z)

Reference: `G502-20261120-white-box-checkpoint`. Input: `flow/design_fml.btor` (289 inputs = 23 named DUT ports + 266 anonymous;
4062 states; 2708 init; 4062 next; 18 bad; **0 cover**). All findings below are read-only audits; no
frozen RTL, design constant, or property was changed.

## 1. The 266 anonymous inputs are dead logic — transition system is sound

Method: parsed the BTOR2 (this build's dialect: every op's second field is a **sort-table reference**,
not a literal width — verified against a generated probe design in
`/tmp/uext-probe/t.btor`; `uext N` = zero-extend-by-N per spec, `slice HI LO` = extract(HI,LO)).
A reverse BFS over the expression graph from all 266 anonymous inputs (using only operand
references — slice HI/LO and uext N are literals and were excluded) reaches **no `next`, no `init`,
no `bad`, no `cover`, and no `output` node**. All 266 are unreferenced by the transition function
and by every property and output. An earlier preliminary pass (buggy literal handling) claimed 38
of them fed `ao1`; the corrected graph disproves that. Consequence: state evolution is a function
of the 23 named inputs and the initial state only; BMC/k-induction results on this file are not
affected by the anonymous inputs. They are writer/pass byproducts (several wide 117/118/168-bit
nodes with no counterpart in the RTLIL netlist), inert in the engine (never enter any solver
constraint).

Cross-check: the RTLIL dump (`/home/dev/.local/share/g502-formal/flat_fml.v`, post `flatten memory
opt`) contains no `$mem` cells (all memories mapped to FFs) and no 117/118/168-bit nets, consistent
with the anonymous inputs not being design nets.

## 2. Covers: this `write_btor` drops `$cover` cells

Probe (`/tmp/uext-probe/t2.sv`, assert + cover, full flow): the `$cover` cell survives
`dffunmap` + `clk2fflogic` (present in the post-pass dump) but the emitted `t2.btor` has a `bad`
line and **no `cover` line**. The main design's dump likewise holds all 8 `$cover` cells yet
`design_fml.btor` (and the earlier `design.btor`) export zero covers. Workaround:
`properties_fml_cov.sv` asserts the 8 cover expressions (cva_*); on that variant, a BMC cex for
cva_X means cover X is reachable within the bound, UNSAT means not reached.
`flow/design_fml_cov.btor` = 26 bad (18 original + 8 cva_*), state/next/init/input/output counts
identical to the safety model. Cover-reachability results arrive with the sweep.

## 3. as4 cex decoded: simultaneous clear+stop is a property-spec gap, not a DUT defect

`as4: assert property (!w_stop || stop_safe)`, `stop_safe = (!running && (reason==3 || done ||
fault))`. Engine cex (bound 3 and bound 10, both `as4`): under this writer's `clk2fflogic`
representation a model clock edge is the step where `clk` rises 0→1 and it commits the D
expression computed on the **previous** step's inputs. Both cex traces reduce to one hardware
event: **a single clock edge with `clear_execution` and `stop` asserted together**. After that
edge `w_stop = 1` while the DUT is cleared (`running=0`, `reason=0`, no done/fault) → `stop_safe=0`
→ as4 fires. The DUT's clear-wins reset priority is the documented behavior (cf. `as5`/`ao3`:
`!w_clear || cleared_safe`, and the G3.02 reset analysis); as4 v1.0 simply does not exclude the
coincident-clear case. Icarus replay (`white-box-checkpoint/replay_as4.sv`, rerun this session,
`as4-replay.log`): `stop_safe=0` reproduced from the reset state under the coincident edge.
Disposition proposed: revise as4 to `!(w_stop && !w_clear) || stop_safe` (as4 v1.1) and re-check;
DUT behavior unchanged. The 3-frame and 10-frame engine traces are archived in
`white-box-checkpoint/candidate-smoke.json` and `sweep-logs/safety-as4-*` respectively.

## 4. Sweep status

`run_sweep.py` (detached, pid in `sweep.pid`): per-label safety BMC bounds 10/20/50 (climb stops
at first cex bound), k-induction 1 (all bads), and per-cover reachability on the cov variant.
Per-run timeout 1800 s; `unknown-timeout` is a reported outcome, not a pass. Results in
`sweep-logs/progress.json` / `results.json`.
