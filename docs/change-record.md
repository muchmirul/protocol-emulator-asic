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

## 2026-10-14 — project naming

User selected `js-challenge`. Project title and README now use that name;
RTL top and testbench instance type are `tt_um_muchmirul_js_challenge`.
The GitHub username prefix is taken from the existing project map. The local
folder stays `/home/dev/protocol-emulator-asic`; no remote was created.
No logic, pins, allocation, clock or tool pins changed. Template simulation
passes (one test, zero errors/failures), and configuration regeneration passes.
Evidence: `evidence/G0/naming-2026-10-14`.
Prior GDS/precheck reports remain evidence for the old `tt_um_example` revision;
they are not a physical signoff for the renamed top. A renamed physical build
and precheck must be rerun before claiming matching current physical artifacts.
G0.02 is not complete solely from naming.

## 2026-10-15 — G0.03 counter smoke test (local only)

Replaced the adder with a synchronous active-low reset, 8-bit counter.
Output is count; bidirectional data/enables stay zero; ena/ui/uio ignored.
info.yaml clock_hz changes 0 to 100000 for the existing 10 us test period;
no silicon frequency claim, PDK/tool pin or allocation change.
ChipSim native cocotb positive run passes 2/2 tests. Isolated +2 increment
mutation with byte-identical tests fails 2/2 with expected 1, observed 2.
Standalone tests and configuration generation also pass. Evidence and
AI static review: evidence/G0/g003-counter-2026-10-15; behavior contract:
docs/g003-smoke-test.md. Prior adder physical evidence is historical only.
No G0 gate, full reset recovery or protocol claim. Human review pending;
G0.02 acceptance remains open. User deleted GitHub repository and requested
local development first; no push or repository recreation performed.

## 2026-10-15 — G1.01 classification review draft (local only)

Added docs/requirements.md and a dated, sanitized 28-row classification snapshot
under evidence/G1/g101-2026-10-15. Notion remains master; this is not a second
live requirement register. Source review reused the same-day public announcement
snapshot and recorded private-FAQ limitations. All 28 rows have basis/priority;
existing protocol rates remain project choices; REQ-028 stays Deferred/Could.
Nine structural document checks pass using the project .venv interpreter.
Scope awaits owner review; no requirements Approved/Verified and no G1 gate pass.
No RTL, tests, clock/area/pin constants, tool pins or project targets changed.
No new hardware/tool-flow verification is claimed and nothing was pushed.

## 2026-10-16 — G1 specification package

Owner-approved G1.01 scope retained; complete protocol timing, host/pin/service,
resource, verification-plan and reset/recovery specifications added for G1.02-
G1.07. See g1-decisions.md for selected values, reasons and alternatives. These
are specification choices, not implemented constants: finite16-byte payloads,
128..256-byte image exploration,20MHz provisional comparison clock +/-100ppm,
2,000,000-cycle run watchdog,65,536-cycle host timeout, bounded I2C stretching.
No architecture selected and no required behavior silently dropped. G1 review
records exact final outcome and remaining scoped external risks.

Existing uncommitted protocol RTL/config/tests and architecture draft belong to
other work and are preserved byte-for-byte. No simulation or physical result
for those files is claimed. No RTL/SDC/tool/PDK/allocation constants changed.
All design verification remains separate from G1 document/calculation checks.
Work local-only; no push or public release. Notion is master, Git contains the
versioned review snapshot and reproducibility evidence.
