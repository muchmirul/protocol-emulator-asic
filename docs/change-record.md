# Baseline change record

## 2026-10-13 — G0.01 development baseline

Created a local project from the official CMOS5L template. Pinned the official
GDS action, support tools, LibreLane and PDK inputs; set the contest allocation
to 6x4. The RTL remains the template's combinational adder. It is a toolchain
fixture and does not implement a programmable protocol emulator.

Affected requirements: REQ-001 (correct process and flow inputs), REQ-007
(rule/deadline source review), REQ-025 (version control and reproducibility).
See build-baseline.md and evidence/G0 for actual results and unresolved items.

Changing the tool/template/PDK pins, tile size, RTL, constraints or tests requires
repeating the affected configuration, simulation and physical checks. A later
RTL change invalidates the template simulation result as evidence for that RTL.
No physical signoff result exists at this baseline.

## 2026-10-14 — G0.01 baseline recheck

Re-ran template simulation, CMOS5L 6x4 configuration generation and machine
inventory. Simulation XML has one testcase, zero failures/errors. Replaced
missing `rg` uses in the wrapper/inventory with `grep`; original warning logs
are retained. No RTL, design constants or tool/PDK pins changed. Evidence is in
`evidence/G0/recheck-2026-10-14`. G0.01 remains in Review; physical G0 acceptance
is not established. Rule updates and weekly capacity were not reconfirmed.
