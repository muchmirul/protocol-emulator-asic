# G2.01 connected model evidence — ongoing

This directory retains the first connected-path work under the owner's request
to complete G2 using ChipSim's new feature. It is not G2 acceptance.

## Established so far

- Actual feature located in `/home/dev/chipsim-sync-20261027`, revision
  `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9`; PATH still uses older checkout.
- Focused feature suite:20/20 pass,0skip with real Icarus/Yosys/Z3. Initial wrong
  cwd test failure retained. No ChipSim source/config changes.
- Reviewed shared serial-path proposal: experimental8-bit Shift +1-bit Driven.
  Primary HDL: `examples/g2-connected-model/g2_serial_slice.sv`; initialized
  zero is a scenario, synchronous clear is not reset-release implementation.
- `serial-import-01`: connected lowering/coverage, original correspondence
  inconclusive because >12-bit domain and no cases supplied. Retained.
- `serial-import-02`:2432 supplied original-HDL correspondence cases pass,
  simulation-only. Complete-scoped rule coverage over23binary domain bits is
  NOT temporal/protocol/property proof.
- `serial-lifetime-01`: regenerated derived HDL recorded an18-edge component
  schedule, TX A6/RX3D with no hierarchical injection. Exact observed source
  lifetime checked; JSON source identity matches the original-HDL import.
- `serial-slice-checker`: independent native checker557056unit cases +4352
  sequences,1917185assertion checkpoints pass. Two wrong new-value expectations
  fail deliberately. Arbitrary-state injection only for isolated unit checks;
  multiedge sequences use public ports. All failed logs/snapshots retained.
- Terminal connected snapshots retained at80x24 and120x40. Bundle validation
  passes, preserving separate identity/coverage/correspondence claims.

## What remains

Connect finite control/image/fetch, condition/time, byte handoff and generic
pin/OE paths; map complete baseline workloads on three bounded candidates;
independently check timing/host/safety/failures; measure full costs and critical
memory/control implementation feasibility; review architecture selection.
Input/filter/pad bounds and pending owner material decisions remain explicit.
No full protocol/G1 timing, physical/analog qualification or architecture pass
follows from this small state-path experiment. G2.01 remains In progress.

The reviewed proposals and exact command artifacts are also retained under
`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/`.

Approved G1 constants, active counter RTL/configuration and earlier evidence
remain unchanged. The9-bit component resources are experimental choices only.
