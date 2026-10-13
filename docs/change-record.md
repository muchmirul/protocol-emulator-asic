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
