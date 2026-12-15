# Model limitations — stated plainly

These limitations apply to the entire gate-level result in this directory.
Decision basis: `D-20261214-g605-gls-evidence-class` and
`D-20261214-g605-x-finding-disposition`
(`evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`,
sha256 `71a69ffd3002f09f0bd3b65f0148835efdac72e465c59558f610ddfb8ac51676`).

1. **No SDF / zero-delay functional GLS.** Icarus Verilog v12.0 (`iverilog`/`vvp`)
   has NO SDF back-annotation support (no `-sdf`/`sdf_annotate` in either tool;
   checked in-tool, recorded in the run report §2). The run was therefore a
   FUNCTIONAL ZERO-DELAY GLS with the IHP sg13cmos5l PDK cell models. No
   SDF-annotated verdict is claimed anywhere. Timing closure rests on 3-corner
   STA (G6.03 PASS, worst slow 4.331 ns) per decision D-20261214-g605-gls-evidence-class.
   What the plan's SDF subset would need: an SDF-capable simulator
   (VCS/Xcelium/Questa-class) or owner acceptance of STA-corner coverage.

2. **X-escape semantics is a simulation artifact.** 129 core datapath FF bits
   (`record_data` 104, `arg` 20, `alt_row` 4, `data_unit.running` 1) are un-reset
   BY DESIGN (cone analysis; `cone_ff_leaves.json`, `out/cone3-run.log`). They are
   X at t=0 in gate-level simulation. In silicon these FFs power up at random
   0/1 — there is no "X" in silicon; the X propagation to pins
   (`uo_out[7:6]`, `uio_oe`/`uio_out`) is a simulator-semantics artifact, not an
   observed silicon behavior. RTL `if(X)` fall-through masks the same registers
   (RTL control 6/6 PASS). Disposition: disclosed observation, not a gate failure
   of the official flow (D-20261214-g605-x-finding-disposition); silicon-facing
   board bring-up disclosure recorded there (host keeps bidir pins tri-state and
   ignores status outputs ~first 1-2 µs after reset until first host configuration).

3. **129 un-reset datapath FF bits are by design.** Confirmed against the RTL
   clear lists (`g2_c128.sv`; `g2_record_fetch.sv` writes `record_data` only on
   assemble). This is a design property, disclosed — not introduced by the
   harness and not "fixed" anywhere in this evidence.

4. **Stock IHP FF models do not simulate under iverilog; a disclosed functional
   variant was used.** The stock PDK sequential models (16 cells incl.
   `sg13cmos5l_dfrbpq_1`, the only sequential cell the netlist uses; 5,613
   instances) route CLK/D/RESET_B through `delayed_*` wires driven ONLY by
   specify timing paths; iverilog ignores specify ("Timing checks are not
   supported and delayed signal will not be driven"), so every flop floats X.
   The harness used `sg13cmos5l_stdcell_func.v` (copied in `04-harness/`) — a
   mechanical variant that direct-connects those signals (zero-delay functional
   equivalence; iverilog ignores specify blocks anyway). Stock models untouched;
   full diff in `04-harness/sg13cmos5l_stdcell_func.diff` (581 lines). The netlist
   has no specify blocks of its own; all specify path delays are (0.0, 0.0).
   The patched FF model passed a unit test (see `04-harness/ff-cell-unit-test-rerun-20261215.txt`;
   the original run's cited `out/cell-run.log` is MISSING from the run dir — the
   re-run of the same compiled `cell.vvp` on 2026-12-15 gives `CELL-DONE errs=0`).

5. **X-monitor scope.** The pin-level X-escape monitor (`xmon_gls.sv`) catches X
   only at DUT-visible pins (`uo_out`, `uio_out`, `uio_oe`, pad); internal-node X
   escape is NOT covered (netlist internal names are unmapped). Stated in the
   monitor's own header comment.

Consequence for interpretation: this evidence class verifies netlist connectivity,
cell instantiation and gate-level reset/pin behavior in zero-delay functional
simulation. It does NOT verify timing (no SDF), and its single gate-level verdict
is a FAIL of the plan's X-escape evidence contract (T1), with the rest of the
matrix not run.
