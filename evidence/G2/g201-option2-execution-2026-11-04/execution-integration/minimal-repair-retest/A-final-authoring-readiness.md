# A minimal repair: authoring ready, no DUT execution

Only `a32-execution/freeze.py` changed. Existing `ivl/include` is excluded from regular-file extras; required files remain fail-closed. Required **12 vs prior 8** includes existing `ivl`, `ivlpp`, `vvp.conf`, `vvp.tgt`. Inventory remains **53 tool aliases**.

- Before source: `907a389312e277a62e0f415f1759c9030b5362b7af65b915f894ef86131245d9`.
- Final source: `1e4d4b5b89814a9e3cf8ed25331d15233e406fc6e3ff78a7bfe0ff71c1acaab8`.
- Constants changed: `[]`. Hardware/TB/observer/assembler/program/schema/profile unchanged.

Both A routes already create an exclusive separate completed-manifest receipt with exact path, SHA and byte length before launching the checker. The recorder joins all three against the same bytes it read, then checks exact bytes unchanged afterward. Final record contains shared path/SHA but omits length; the prechecker receipt supplies it. Receipt code remains unchanged.

## Bounded tests, not HDL

First five synthetic/discovery methods pass. The one focused final rerun passes the same five methods, including twelve missing-required-file subtests. A single project-native authoring pass verifies readiness/plan/source/tool joins. All three commands exit **0**; argv/cwd/start/logs/exit receipts are retained. No tool version, assembler, compiler, vvp, HDL or checker-on-DUT invocation occurred.

Initial oracle `2dd00f68…` remains unchanged. New narrow readiness is `b2c47e10…` with 91 joins; its synthetic results are not native coverage. Final proposal has initial **155 sources / 207 canonical files**, each narrow **230 / 282**, and 53 tool aliases. Source/tool/protected readback drift: **0**.

## Fresh exact six-case proposal only

Order: scalar-smoke, a32-fault00, a32-fault01, a32-fault-unused11, a32-runread-gpio, a32-runread-tx-response. All use fresh unique attempt paths and claim IDs. Exact outer/internal argv/cwd, output/log paths, full source/tool closures and inactive grant objects are in:

`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/A/final-inventory-plans-proposal.json`
SHA256 `83a6717543403b5de135f08fb0a3dc57f0dd8b73c0c50e523c03a71a7a285007`

No attempt, claim, image or fixture input was created. Root remains HOLD, A allowed_cases empty. Historical failure `30e7f7fd4abd0461b3fc9132cc255b0206378a782e6a712c28e26762e31287e0` and old frozen sources remain unchanged. No old result is repaired or relabeled.

Immutable full readiness report: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/A/A-final-authoring-readiness-20261104T085610Z.json`
SHA256 `1a2e88a3e97e15f25584a7a8c9531b4104d421027ad64a63eb968353f4102c54`

**WAIT for one passive source review and fresh exact root grant. No corrected-native acceptance, broader coverage, timing or G2 completion claim.**
