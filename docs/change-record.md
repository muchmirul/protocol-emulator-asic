# Baseline change record

## 2026-12-14 — U9 submission info.yaml adoption (quoting only; owner-delegated)

Decision **D-20261214-u9-infoyaml-adoption** (owner-delegated technical
review; decision record
evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md):
versioned local submission-flow input info.yaml adopted at SHA-256
9bf435727314260a1072255a44c894f3fa1e938d823aec9c18c2c801c049f521
(evidence/tracking/u9-infoyaml-adoption-2026-12-14/, provenance.md). Change
is exactly two lines (project.title/project.description quoted; inner text
byte-identical) to pass the official precheck's strict YAML load (finding
U9). Historical physical-run pin b836b13e... retained untouched; both
precheck attempts preserved. Quoting only — no architecture, RTL, tests,
configuration, clock, PDK/tool pins, or publication-permission changes. No
submission, push, or refreeze authorized.


## 2026-11-10 — G2 gate accepted by owner; provisional baseline confirmed

Owner accepted the G2 gate in session (2026-11-10, ~15:55Z) with the
provisional baseline confirmed: **C128** 128-bit descriptor engine,
20 MHz clock (49.995 ns), 256-byte FF image store + 16B/16B FF TX/RX
buffers, no SRAM, **8x4 tiles**. ADR-001/002/003 accepted (repo drafts
updated to Accepted; Notion ADR records to be moved off "NOT
SELECTED"/"Proposed" by owner in the Notion UI). Record items applied:
info.yaml tiles 6x4 -> 8x4 (this commit); obsolete local cmos5l branch
deleted; work repo pushed to origin (fast-forward, owner-approved).
G2.05 experiment repo retained local-only (no remote supplied). G3
unblocked: G3.01 starts from the baselined operation test matrix.

## 2026-11-10 — G2 provisional baseline (pending owner acceptance)

G2.06/G2.07 selected **C128** (128-bit descriptor engine) as the provisional
baseline: 20 MHz (49.995 ns screening constraint), 256-byte FF image store +
16B/16B FF TX/RX buffers, no SRAM. Draft ADR-001 at docs/adr/ADR-001.md;
review record docs/g2-architecture-review-2026-11-10.md (self-review
limitation recorded per REQ-026). The G2 gate remains **Blocked** in Notion
pending owner acceptance; until then this baseline is provisional and the G3
work packages stay gated.

**Rule drift (external, rechecked 2026-11-09):** the official challenge rules
confirm **8x4** tiles; the G0.01 baseline was pinned at 6x4. All G2.05
physical evidence was produced at 8x4 (die 1724.16 x 710.64 um). The work
repo `info.yaml` tiles field is still "6x4" — owner decision needed to change
the project record. 6x4 physical results (e.g. record-fetch-20261030
standalone 256B FF store 192,704 um^2) remain historical evidence only and
underpin no current claim.

**Corrections during this period (pre-baseline; no measured evidence
invalidated):** ADR-001 cost erratum (premium vs B64 corrected +2.0% ->
+8.0%, computed from measured 286,154 vs 265,027 um^2); power values
corrected (A32 2.926 / B64 3.507 / C128 3.302 mW); architecture spec
verified field-by-field against the assembler and RTL with seven draft
corrections (PHASE header layout, WAIT arg, condition-code table, fault
model, LOOP target, kind range, host-cost formula).

Affected requirements: REQ-017 (qualified tile/memory — provisional pending
owner), REQ-020 (speed claims at the simulated level; on-pad/silicon claims
explicitly not made), REQ-023 (measured comparison — done), REQ-025 (change
control — this entry), REQ-026 (evidence-based review — done with recorded
self-review limitation).

## 2026-10-16 — G1 owner approval with temporary targets

Owner completed the short questionnaire and answered "ok approve" to the final
G1 provisional-baseline/G2 question. See `g1-approval.md` for exact scope and
conditions. Bounded workloads, host adapter/preload-run-read, independent
verification and fail-closed safety are accepted. Resource figures remain
initial comparison targets; actual budgets must follow evidence. Detailed
numerical timing/electrical/interface proposals are working assumptions, not
certified capabilities; material changes require owner review before freeze.

G1.02–G1.07 specification/review deliverables are approved, and G1 is approved
for progression to G2 with those conditions. All design verification stays Not
run. No architecture selected, constants changed, hardware jobs or public push.
Existing implementation files and historical evidence are preserved. Current
document approval annotations supersede their historical pending-review text;
evidence/G1/approval-2026-10-16 records readbacks and preservation checks.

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

## 2026-10-16 — G1 revision 1.1 acceptance correction

User requested correction of the rules/Notion recheck findings. REQ-002/V02 and
REQ-024/V24 now require at least one previously unimplemented protocol distinct
from UART/SPI/I2C, selected after hardware freeze, through the same generic loader
on identical RTL/synthesis parameters/mapped hardware with independent data and
pin-timing checks. Baseline rate/mode/length variations are supplementary stress
evidence only. No held-out protocol is selected now. REQ-005/V05 and REQ-007/V07
explicitly check team/entry identity and one entry per team before submission.

Current Notion MASTER/D09 record a later original-FAQ source review; this
correction read that record, not the private email. Historical G1.01 and G1
revision1.0 evidence remain immutable at commits606f60e/8efdccd. Current matrix
and check evidence are in evidence/G1/correction-2026-10-16. See g1-correction.md
for rationale, source distinction, affected future checks and limitations.

No numeric constants, workload limits, architecture, RTL, tests, configuration,
PDK/tool pins or publication permission changed. G1.01 remains approved; G1.02–
G1.07 and G1 gate remain owner-approval pending. All design obligations Not run;
no G2 implementation, hardware test, physical run or public push is authorized.
