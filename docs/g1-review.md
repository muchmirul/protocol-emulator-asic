# G1 — System requirements review and per-step report

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 1.1 review candidate,2026-10-16. **Disposition: IN REVIEW; OWNER APPROVAL
PENDING.** User explicitly requested each step's main result, reason and impact
on completing the Jane Street challenge, then an approval question. G1.01 was
already approved. No remaining task or G1 gate is marked passed by this draft.

## Objective and reviewed scope

Specify a physically implementable, programmable protocol emulator that can
run new protocols on unchanged fabricated silicon. The baseline is UART TX/RX
8N1/115200; SPI controller four modes/8bit/full-duplex/initial1MHz; I2C controller
7bit/100and400kHz with ACK/NACK/repeated-start/bounded stretching; one active
instance. Physical boundary 6x4CMOS5L. Rates and finite workload envelopes are
project choices. No ISA/architecture, achieved memory capacity or clock selected.

Entry: owner-approved G1.01, G0.07 Done for exact counter/toolflow evidence;
not a qualification of current uncommitted user RTL. Read Notion G1.01–G1.07,
D02/D05/D07/D09 and all 28 requirements, fresh official public source, primary
protocol/device references and final G0 source/physical reports. Source metadata
and reproducible checks are in evidence/G1/specification-2026-10-16.

## Revision 1.1 correction and review scope

The user requested correction after the current-Notion rules recheck. See
`g1-correction.md`. V02 now requires V24 new-protocol evidence for closure:
a previously unimplemented protocol distinct from UART/SPI/I2C, chosen after
hardware freeze, on identical RTL/synthesis parameters/mapped hardware and the
same generic loader, with independent data/pin-timing checks. A baseline
rate/mode/length variation cannot substitute. V05/V07 now explicitly check
team/entry identity and one entry per team before final submission.

This fixes an evidence-plan weakness and a release-check omission; it is not
proof that hardware previously failed. No held-out protocol is selected now.
The original revision1.0 evidence and manifests remain unchanged at commit8efdccd;
current matrix and correction checks are in `evidence/G1/correction-2026-10-16/`.
All design verification remains Not run, and G1 approval remains pending.

## Per-step result, reason and challenge impact

### G1.01 — Scope/classification (owner approved)
Main result:28 requirements classified9Competition/6Project target/12Engineering
control/1Stretch;26 Must/1Should/1Could. Scope/exclusions preserved; exact speeds
not confused with organizer requirements. Output:requirements.md and original
G1.01snapshot606f60e. Reason: prevent optional work or made-up mandates from
controlling implementation. Challenge impact: prioritize post-fabrication
programmability and a complete demonstrable submission rather than many fixed
peripherals. No additional scope approval is inferred for unreviewed details.

### G1.02 — Protocol/environment contracts (for approval)
Main result: versioned operating cases, reference timing tables, edge/data order,
clock tolerance, finite transfer and stretching bounds, real SPI peer, and
conditional electrical budgets. Output:workloads.md and source-manifest.json.
Reason: bit rate alone does not define correct protocol timing; use primary
sources and explicit environment so candidate mappings can actually be checked.
Challenge impact: G2 can compare real worst-case responsiveness rather than
ideal waveforms; later tests can show new programs meet their pin contracts.

### G1.03 — Host/pins/external components (for approval)
Main result: all fixed pins allocated, synchronous nibble host transport, generic
image/config loading, capability discovery, preloaded finiteTX/RX, safe protocol
pin aliases and external support requirements. Output:interfaces.md.
Reason: account for programming traffic and board support within real I/O and
storage; avoid PC scheduling deadlines inside a protocol transfer. Challenge
impact: changing programs after fabrication has a usable end-to-end loading
path and does not depend on adding pins or hardware later.

### G1.04 — Resources and architecture blockers (for approval)
Main result:20 MHz+/-100 ppm provisional comparison,128–256 byte program capacity,
TX16/RX16, bounded host staging/timers, whole-system area objective and explicit
risk owners. Output:resource-budgets.md,project-bounds.json,source audit.
Reason: finite comparable budgets prevent unlimited memory/clock assumptions;
area includes loading/buffers/CDC/control, not just the core. Challenge impact:
reduces chance of choosing an architecture that simulates but cannot fit/route
in 6x4. Mapping and physical feasibility remain G2/G6 evidence, not assumed here.

### G1.05 — Verification obligations (for approval)
Main result:28mapped rows, including all 26 Must; test/property IDs, assumptions,
pass/fail and negative checks, planned artifacts, independent-checker duties,
formal Should targets and coverage exclusions. Output:verification-plan.md and
verification-matrix.json. All design checks remain NOT RUN.
Reason: define failure before implementing; independent pin monitors reduce
shared RTL/checker errors. Challenge impact: supplies credible evidence of
programmable behavior, timing and reproducibility rather than feature claims.

### G1.06 — Reset/invalid requests/recovery (for approval)
Main result: explicit state transitions, validity and status rules, pin safety,
command integrity, independent stop/watchdogs and bounded recovery. No demand
to reset every SRAM word. Output:reset-recovery.md.
Reason: incomplete images and faults must not execute or unexpectedly drive
pins; reset control/validity rather than forcing a costly memory reset.
Challenge impact: fabricated hardware can be safely reloaded/reused with new
programs and has explainable behavior when the host or external device fails.

### G1.07 — System requirements review (approval pending)
Main result: cross-document/source/arithmetic/coverage review and evidence
manifest; open external risks scoped separately from requirements completeness.
Output:this report plus validation and AI review records.
Reason: host, timing, memory and fault contracts must agree before selecting
an architecture. Challenge impact: G2 receives one consistent baseline and
change rules; no later implementation can silently weaken a Must requirement.
Final gate acceptance waits for the owner's requested approval.

## Evidence maturity and boundaries

This is specification/review evidence, not execution of the protocol RTL. No
protocol simulation, formal proof, synthesis, route, official precheck or silicon
measurement was run for G1. Existing ChipSim counter or newer uncommitted P2
artifacts cannot establish these new contracts. Tools/source audit states actual
installed adapter/configuration limits. G0 exact frozen-counter reports provide
only toolflow readiness and baseline geometry.

Reviewer: Prime Agent self-review with separate read-only AI source and technical
review assistance. No outside human reviewer agreed or signed off. The owner
approved G1.01 only; the remaining numerical choices are presented for review.

## External risks kept open

- CMOS5L pad/board voltage, thresholds, delays, slew, sink current and load need
  real data; selected budgets are conditional. No unconditional external speed.
- Historical G1 work did not reread the original private organizer FAQ. Current
  Notion MASTER/D09 record a later original-email review; this correction read
  those records, not the email. The source addendum in g1-correction.md preserves
  that distinction and does not qualify pad electrical behavior.
- Program fit, memory implementation, achieved clock and routed capacity need
  candidate evidence. Failed mapping requires change review, not silent waiver.
- 8x4 still conditional and unused. Official cutoff/timezone and final submission
  form remain release follow-ups. Independent review remains a project risk.
- Existing user-owned modified/untracked RTL/config/test/tools are preserved and
  not qualified here. Current configuration coherence belongs to implementation.

## Approval requested

Approve G1.02–G1.06 contracts and G1.07 requirements review, or name changes.
This authorizes a requirements baseline for G2, NOT a claim of built/verified
hardware. New proposed bounds are listed in g1-decisions.md; no RTL constants,
tool pins, allocation, schedule or external release permissions were changed.
Until approval, Notion tasks remain Review and G1 In review.

## Tools used, and what each was for

| Step | Tools actually used | Purpose / limitation |
| --- | --- | --- |
| G1.01 | Notion MCP; Python document checks in project .venv; Git; separate read-only AI audit | Read/classify28requirements, check required fields, save review snapshot. No hardware test |
| G1.02 | Notion MCP; curl; Poppler pdftotext; Python arithmetic/source hashes; separate AI technical review | Obtain primary vendor PDFs, inspect exact tables/revisions, check timing/pull-up/finite-run arithmetic. Failed alternative downloads retained. No protocol simulation |
| G1.03 | Notion MCP; Markdown specification; Python consistency/pin/storage checks; AI cross-review | Define exact host interface, allocated pins, framing and finite buffer service. No host driver or loader RTL run |
| G1.04 | Read-only G0 official reports/configurations; public HTTP source fetch; installed ChipSim help/metadata/config inspection; Python arithmetic/hashes | Establish exact geometry and evidence scope; bound storage/timers/area; check available optional SRAM views. No new synthesis/route; availability is not macro qualification |
| G1.05 | Notion MCP requirement query; JSON/Markdown matrix; project Python validator; AI review | Map26Must plus2otherrequirements to independent checks, failures and evidence. No formal proof or RTL regression |
| G1.06 | Markdown state/error tables; Python cross-document checks; AI review | Check image validity, safe pin states, timeout and recovery consistency. No simulated safety proof |
| G1.07 | Project Python validator; source/file SHA-256 manifests; git diff --check; separate read-only AI review; Notion MCP; Git | Review exact document revision and recorded limitations; preserve local evidence. Publication/commit receipts are recorded separately. User approval still required |

**ChipSim:** installed capabilities and current project targets were inspected.
No new ChipSim simulation/debugger/formal/physical job was used as G1 acceptance.
Its later combined RTL/source+waveform view remains useful after hardware is
implemented and frozen; it cannot authenticate organizer rules or prove analog
pad behavior. Existing user-edited RTL/test/config was not run or changed.

**Other tools:** VS Code was used earlier to open the G1.01 files at the user's
request, not to verify hardware. Notion MCP supplies project control records;
Git supplies local artifact history. AI assistance is disclosed and is not
independent human certification.

## Revision 1.0 document-review outcome (historical)

27/27 document, arithmetic and preservation checks pass in the project .venv;
`git diff --check` passes. This is not27 hardware tests. Five pre-existing modified
files and six pre-existing implementation/architecture/tool files were hash-
checked unchanged. No design tests or physical jobs were run.

Separate AI review found nine specification/report issues. Targeted corrections
and rereview closed them: execution epoch, BEGIN service bound, pending-start
cancellation, fault priority, NACK diagnostic scope, malformed COMMIT handling,
SPI peer recovery, UART reciprocal arithmetic and reporting tense. See evidence
integration-review-findings.md, integration-clarifications.md and
integration-review-closure.md. The review is not independent human certification.

Revision1.1 correction checks: original27 document checks and12 corrected
document/readback/preservation checks pass; exact outputs are in
`evidence/G1/correction-2026-10-16/`. These are not hardware tests.

Ready for owner review, not gate acceptance. Fast-I2C input latency compensation,
actual peer/board/pad qualification and candidate fit remain explicit G2/physical
proof obligations; numerical pin examples are not implemented schedules.
