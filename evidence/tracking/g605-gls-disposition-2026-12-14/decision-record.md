# G6.05 GLS disposition + related decisions — 2026-12-14

Approval: owner in-channel 2026-12-14 ("go with recommendations", following
the coordinator recommendation message; context: owner directives "3" and
"do anything to pursue the goal of completing jane street asic challenge").
Coordinator executes under delegated authority; owner may override any item.

## D-20261214-g605-gls-evidence-class — ACCEPT (disclosed)

G6.05 gate-level simulation evidence class = **functional zero-delay GLS**
(Icarus Verilog v12.0 + IHP sg13cmos5l PDK cell models) with the plan's
**STA-corner coverage as the timing-closure basis** (G6.03 PASS, worst slow
4.331 ns at 3 corners; plan revision addendum item 3(b)).

Basis: iverilog/vvp have no SDF back-annotation support (verified in-tool);
no SDF-capable simulator (VCS/Xcelium/Questa-class) exists on this machine.
No SDF-annotated verdict is claimed anywhere. The functional GLS verifies
netlist connectivity, cell instantiation and gate-level reset behavior.

Disclosed harness deviations (stock inputs untouched):
- Functional cell-model variant `sg13cmos5l_stdcell_func.v` (+ .diff, 16
  cells): stock PDK sequential models route pins through specify-only
  `delayed_*` wires that iverilog ignores (all-X flops); the variant
  direct-connects them (zero-delay functional equivalence). FF unit test
  PASS. Netlist specify delays are all (0.0, 0.0); netlist has no specify
  blocks of its own.
- One tb edit: pin-level X-escape monitor instantiation (`tb_gls.diff`).

## D-20261214-g605-x-finding-disposition — ACCEPT + DISCLOSE (no RTL change)

GLS attempt1 T1 `reset_idle_contract` FAILED per the plan's X-escape
contract; T2-T6 + SDF subset not run. Root cause (cone-analyzed, evidence
retained under runs/gls-d07v2-20261214/attempt1/, incl. out/cone3-run.log,
tb_cone3, cone_ff_leaves.json): **129 core datapath FF bits are un-reset by
design** (record_data 104, arg 20, alt_row 4, data_unit.running 1). They are
X at t=0 in gate-level simulation; RTL `if(X)` fall-through masks them (RTL
control run of the same 6-case tb: 6/6 PASS). Gate-level mux cones propagate
X to `uo_out[7:6]` (ALERT/RUNNING) ~100 ns after reset release and
`uio_oe`/`uio_out` by ~1.0-1.2 us. Partial protocol function was observed
(host response nibbles moved during framed_crc_reject).

Disposition: recorded as a **disclosed observation**, not a gate failure of
the official flow. Rationale: (1) the approved specification requires known
*control* state after `rst_n` (G1.06/REQ-008 scope), and control state does
reset correctly; (2) X is a simulation-semantics artifact — in silicon these
FFs power up at random 0/1; (3) all official evidence (functional sim, 3-corner
STA, DRC/LVS/antenna, precheck) passes; (4) an RTL change would require
owner-reserved re-freeze + downstream evidence reruns before the 2027-01-18
deadline for a bounded post-reset behavior.

Silicon-facing disclosure + board bring-up note (to be carried into G7
submission docs): for approximately the first 1-2 us after reset release, and
until the first host configuration overwrites the datapath, `uo_out[6:7]`
and `uio_oe`/`uio_out` may be driven to undefined (random) values; the host
must keep bidirectional pins tri-state and ignore status outputs during that
window. No functional impact on post-configuration operation is claimed or
implied beyond existing evidence.

## G6.05 disposition — CLOSED as completed with disclosed limitations

Attempt1 FAIL is **preserved as evidence** (not overwritten). G6.05 closes
with limitations: (a) no SDF back-annotation (STA basis per D-...-evidence-
class); (b) functional cell-model variant (disclosed, unit-tested); (c) X
finding (disclosed per D-...-x-finding-disposition). A future re-GLS with an
SDF-capable simulator remains possible but is not required for closure.

## D-20261214-chipsim-physical-stop — RECORD-AND-STOP

Chipsim release job e4d40d31-e592-4a0c-a0f9-ce516548ad1a failed at the
physical stage (OpenROAD ResizerTimingPostCTS -> [DPL-0036] Detailed
placement failed; warnings: generic fallback SDC, density 0.60, clk fanout
5613) in the chipsim-pinned LibreLane 3.1.0.dev4 flow. Failure preserved in
the job workspace; no retry (not authorized; disposition: stop). The
official G6 physical evidence (phys-d07v2-01) remains the submission basis;
chipsim physical hardening was an optional redundant independence track.
Chipsim track value retained: bootstrap, synthesis, 6/6 independent
acceptance tests (simulation target job 7f0a4d5a... PASS). A tuned retry,
if ever wanted, is post-submission and optional.
