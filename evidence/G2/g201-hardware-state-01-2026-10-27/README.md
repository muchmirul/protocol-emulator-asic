# G2.01 — hardware state 01 proposal — 2026-10-27

Owner request: "ok, lets do g2.1, we define one proposed stored element and its
real control data connections". Previous owner clarification confirmed hardware
truth/next-state tables, not the earlier operations list. ChipSim is the intended
review environment, not evidence that unimplemented hardware has been run.

## Defined, not implemented

`docs/g2-hardware-state-01.md`: one proposed first reset-release bit; existing
clk/rst_n/ena sources, constant D=1, async clear dominance, no write-enable,
Q restricted to a future release stage. Chosen before the input sampler because
sampling needs reset semantics. No selectable routing or architecture allocation.
A binary truth/event table includes clear without clock and hold without an edge.

Parent checked the 10 explicit rows against the equation over all 16 binary
current-Q/rst_n/ena/rising-edge combinations. This is document consistency
analysis, not project HDL execution or physical qualification. Separate read-only
AI review found no bounded mismatch/material G1 conflict. Its "eight table rows"
refers to the eight original clear/rising-edge rows plus a prose hold rule;
parent subsequently made the two hold cases explicit as rows without changing
behavior. Full snapshots and controlled Notion requests remain in the session
artifact directory `g201-hardware-state-01-2026-10-27/`.

The earlier operations draft remains intact with a correction notice; current
next-step pointers in evaluation/representation docs and Notion G2.01/Theses
now identify the actual one-bit proposal and owner-review gate. Other content,
G1/ASIC files, task properties/acceptance/Output and archived work are preserved.
Notion fetch metadata is retained; it is not proof of unseen concurrent changes.

## Limits / next

Owner reviews the bit/connections/priority first. Then build an isolated
SystemVerilog example and inspect real source/RTL connections/waveforms together
in ChipSim. No normalized table tick is claimed to be a physical clock edge.
No PDF is fabricated as evidence for this authored design.

No RTL/config edit, ChipSim launch, HDL simulation, formal, synthesis or physical
run in this step. No numerical contract constant changed. One bit is a proposal,
not an approved resource count. Power-up Q is not assumed initialized. This is
not a complete reset controller, deselection lockout, input synchronizer or
lifecycle safety design. STOP/fault safety remains independent and unimplemented.
Third-edge readiness/reselection reset enforcement/pad masking remain to define.
No metastability, recovery/removal, reset-tree, pad or silicon claim.
G2.01 stays In progress; G2 unaccepted; candidate-scope question unchanged.
