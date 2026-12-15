# G6.05 D07-v2 gate-level simulation — attempt1 report (2026-12-14)

Scope: functional zero-delay GLS of the frozen D07-v2 netlist per the approved
plan (evidence/tracking/g605-d07v2-gls-plan-2026-12-12/plan.md + 2026-12-14
revision addendum). Run dir: runs/gls-d07v2-20261214/attempt1/. Nothing committed.

## 1. Input verification (all PASS)

| input | sha256 (short) | size | result |
|---|---|---|---|
| final/nl/tt_um_g3_c128_256.nl.v | 164f1be251c3836f... | 7,741,254 | MATCH |
| SDF nom_fast_1p32V_m40C | 805f46190aa68ea5... | 26,735,866 | MATCH |
| SDF nom_typ_1p20V_25C | f9d3d2b3ee0497c... | 26,735,864 | MATCH |
| SDF nom_slow_1p08V_125C | afb54b906915d5c... | 26,735,866 | MATCH |

Pinned against evidence/G6/g6-d07v2-run-20261213/run-artifacts.json
(input-manifest.json holds full hashes). Cell models: IHP sg13cmos5l PDK
(/home/dev/.cache/chipsim/manufacturing/0bb747d.../pdk/ihp-sg13cmos5l/libs.ref/
sg13cmos5l_stdcell/verilog/), copied + hashed into harness/.

## 2. SDF handling (disclosure)

iverilog v12.0 and vvp have NO SDF annotation support (no -sdf/sdf_annotate in
either tool's options; checked `iverilog -h` / `vvp -h`). The plan's SDF-per-corner
subset therefore CANNOT be executed with the available toolchain. This run is a
FUNCTIONAL ZERO-DELAY GLS with the PDK cell models. Timing closure at the 3 corners
is separately covered by STA (G6.03 PASS, worst slow 4.331 ns per the addendum).
What the plan's SDF requirement would need instead: a simulator with SDF
back-annotation (VCS/Xcelium/Questa-class) or an owner disposition accepting
STA-corner coverage (addendum item 3(b) already frames STA as the closure basis).
No SDF-annotated verdict is claimed.

## 3. Cell-model finding + disclosed workaround

The IHP PDK verilog sequential models (16 cells incl. sg13cmos5l_dfrbpq_1, the
only sequential cell the netlist uses; 5,613 instances) route CLK/D/RESET_B
through `delayed_*` wires driven ONLY by specify timing paths ($setuphold etc.).
iverilog ignores specify ("Timing checks are not supported and delayed signal
will not be driven") -> every flop floats X; the design cannot simulate at all
with the stock models. Workaround (disclosed): harness/sg13cmos5l_stdcell_func.v,
a mechanical variant that removes the delayed_* wire declarations and connects
the signals directly (zero-delay functional equivalence; specify blocks are
ignored by iverilog anyway). Diff: harness/sg13cmos5l_stdcell_func.diff
(581 lines, 16 decl removals + renames). Stock models untouched. The patched
FF model passes a unit test (reset-to-0, data follow, async reset): out/cell-run.log.
The netlist has no specify blocks of its own; all specify path delays are (0.0,0.0).

## 4. Results

Clock: 50 ns target period (tb `always #25 clk = ~clk`), per the addendum.
Harness tb: reference 6-case acceptance tb
(/home/dev/chipsim-projects/js-challenge-d07v2/test/tb.sv), copied as harness/tb_gls.sv
with ONE disclosed edit (tb_gls.diff): instantiation of a pin-level X-escape
monitor (harness/xmon_gls.sv; auto-FAIL per the plan evidence contract).

| run | result | evidence |
|---|---|---|
| FF cell unit test | PASS | out/cell-run.log |
| reset/idle probe (gate) | FAIL: uo_out[7:6] X after release | out/probe-run.log, probe5/cone logs |
| RTL control, same tb, D07-v2 RTL | PASS 6/6 cases | rtl_control/rtl_accept-run.log (13.1 ms sim, ~27 s) |
| GLS acceptance T1 reset_idle_contract | FAIL (2 errors: RUNNING/ALERT X) | out/gls_accept-run.log |
| GLS acceptance T2-T6 | NOT RUN | auto-abort by X monitor at t=1.55 us (>20 X events) |
| SDF subset | NOT RUN | toolchain lacks SDF (sec. 2) |

### X root cause (identified, with evidence)

- 129 core datapath FF bits are X at t=0 even DURING reset: record_data (104),
  core.arg (20), core.alt_row (4), data_unit.running (1). These registers are
  NOT cleared by design in the RTL (g2_c128.sv clear list; g2_record_fetch.sv
  record_data only written on assemble) — they are X in RTL simulation too.
- RTL masks them via if(X)-fallthrough semantics; the RTL control run shows
  deterministic pins (6/6 PASS). At gate level the X reaches mux selects in
  the fault/reason/run_ticks and pin-policy cones -> uo_out[7:6] (ALERT/RUNNING)
  X within ~100 ns of release, uio_oe/uio_out fully X by t~1.0 us.
  Evidence: harness/tb_cone3.sv + out/cone3-run.log (555-FF cone snapshot of
  the fault-D cone at PRE/R1/R6), out/probe5 (cone nets over time).
- Partial function witness: during framed_crc_reject the host response nibbles
  moved on uo_out[3:0]/rvalid (gls_accept-run.log t=1.30-1.55 us) — the host
  protocol logic is partially functional at gate level; the failure is X
  determinism at the pins, not total functional failure.

Disposition vs the plan: the plan's X-escape monitor contract (auto-FAIL on any
X/Z outside the reset window) makes this a FAIL of G6.05 GLS as executed. This
is an RTL/gate X-semantics divergence on un-reset datapath registers, NOT a tb
defect (RTL control passes) and NOT an SDF/timing artifact (zero-delay run).

## 5. Performance measurements

- iverilog compile of netlist+models+tb: ~4-5 s (vvp 47 MB).
- vvp throughput (idle clock, speed tb): 100.4 us sim / 12.8 s ~= 7.8 us/s.
- Full 13.1 ms acceptance sim at that rate would be ~30-60 min wall (not reached:
  the X contract aborted at 1.55 us). RTL control full acceptance: ~27 s.
- If a full matrix were re-run after an X fix, it is practical in this environment.

## 6. What remains (clearly stated)

1. T2-T4 remaining directed cases, T6 family (T6.1-T6.4), SDF-typ subset: NOT RUN,
   blocked by the X determinism failure + missing SDF support.
2. Decision needed (owner/coordinator): (a) X-propagation analysis or design fix
   (reset/initialize the datapath regs) before re-running GLS; (b) alternative
   simulator with SDF annotation for the corner subset, or owner acceptance of
   STA-corner coverage per addendum 3(b); (c) whether zero-delay functional GLS
   with the disclosed model variant is an acceptable evidence class for G6.05.
3. Coordinator actions: review, work-log/Notion updates, commit (none done here).

## 7. Paths / versions

- Harness + logs + verdicts: runs/gls-d07v2-20261214/attempt1/ (harness/, out/,
  rtl_control/, gls-run.sh, verdicts.json, input-manifest.json, cone_ff_leaves.json).
- iverilog/vvp v12.0 (stable), /home/dev/.local/bin. Python 3 (REPL) for analysis.
- Frozen inputs read-only; no files outside runs/gls-d07v2-20261214/ modified;
  no chipsim project touched (tb.sv copied, not modified).
