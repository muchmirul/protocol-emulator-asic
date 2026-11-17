# G1.01 — Requirements classification and initial scope

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Current requirements package: revision1.1, 2026-10-16. Notion remains the master
register; local documents are versioned review artifacts, not a second live board.
The owner approved the G1.01 classification and initial scope in conversation;
Notion records G1.01 Done. Its original revision0.1 review and matrix below are
retained as dated history (including then-Proposed/Not run states), not current
approval status. The original evidence manifest binds commit606f60e, not this
later document revision. G1.02-G1.07 disposition is recorded in `g1-review.md`.

## Current correction — revision 1.1, 2026-10-16

User requested correction after the rules-coverage recheck. This section
supersedes the weaker held-out-case alternative in the historical G1.01 tables
below; it does not rewrite that approved snapshot or imply G1 gate approval.

- **REQ-002 / REQ-024:** new-protocol closure requires at least one previously
  unimplemented protocol distinct from UART/SPI/I2C, selected only after hardware
  freeze. Identical RTL, synthesis parameters, mapped hardware and loader must
  execute its generic loaded program; independent data and pin-timing checks
  must pass within implemented resources. A rate, mode or length variation of a
  baseline protocol is extra stress evidence, not a substitute. Do not select
  the held-out protocol now or offload the ASIC's claimed timed behavior to a host.
- **REQ-005 / REQ-007:** G7 must record team/entry identity, confirm the current
  one-entry-per-team rule, reject duplicate team entries and link the actual
  submission receipt to the entry and release commit.
- These are corrected acceptance methods; the organizer requires new-protocol
  programmability, not this particular freeze/test procedure. Numerical workload,
  memory, pin, clock and timer proposals are unchanged. All design evidence
  remains Not run. See `verification-plan.md` and the revision1.1 matrix in
  `evidence/G1/correction-2026-10-16/`.
- Current Notion MASTER/D09 record a later original-FAQ review. This correction
  reads that source-review record, not the private email itself; it preserves
  the historical source limitations below. Detailed provenance is in
  `g1-correction.md`.

## Complete G1 package

- `workloads.md`: normative source-backed protocol timing/environment contracts.
- `interfaces.md`: host transport, pin map, loading/execute/data service boundary.
- `resource-budgets.md`: finite architecture exploration budgets and owned risks.
- `verification-plan.md`: all28requirement obligations, independent checkers,
  formal scope and explicit failure criteria; design checks remain NOT RUN.
- `reset-recovery.md`: reset/load/run/stop/fault and safe pin/status contracts.
- `g1-decisions.md`: each step's approach, reasoning and selected constants.
- `g1-review.md`: current gate review, exact evidence and limitations.

The following sections preserve the G1.01 review snapshot from2026-10-15.
No physical or design verification is established by any requirements approval.

## Purpose and authority

The fixed fabricated hardware must support new digital protocols by changing
loaded programs/configuration, within finite area, I/O/electrical, memory and
worst-case timing limits. Dedicated UART/SPI/I2C blocks alone do not establish
this flexibility. G1.01 classifies scope; it does not select an instruction set,
a CPU/PIO/hybrid architecture, memory implementation or achievable clock.

Authority: official organizer source > reviewed internal requirement > proposed
design > model assumption. Must is priority, not approval or verified behavior.

## Source revision and limits

- Public announcement: https://blog.janestreet.com/protocol-emulator-asic-competition/,
  published 2026-09-10. Inspected the G0 snapshot fetched 2026-10-15:
  `evidence/G0/completion-2026-10-15/official-announcement.txt` and `.html`.
  This G1.01 review reused that snapshot; no fresh HTTP request is claimed.
- Existing Notion D00/D02 revisions 0.1, D09 revision 0.1, canonical contract
  revision 1.0, and all 28 matrix rows were read on 2026-10-15.
- Several external-baseline entries rely on the source register's organizer FAQ
  dated 2026-10-10. The original private email was NOT reread. Their existing
  classification is retained with this limitation, not newly authenticated.
  No private mailbox URL or private correspondence is copied into this repository.
- Public announcement confirms CMOS5L, official Tiny Tapeout flow, current 6x4
  maximum, open source, new protocols after fabrication and 2027-01-18 deadline.
  It says to start with UART/SPI/I2C, but does not set our rates or detailed roles.
  8x4 remains conditional. Exact cutoff/time zone and final form remain open.
- G0.01 is Done in Notion. G0.06 retains 6x4. The passing G0 counter fixture
  does not qualify protocol hardware, memory capacity or external pad speeds.

## Scope proposed for owner review

| Item | Initial boundary |
| --- | --- |
| UART (REQ-009) | TX and RX operating cases, 8N1, 115200 baud; tolerance, jitter, transfer length and error details follow in G1.02/G1.06 |
| SPI (REQ-010) | Controller modes 0-3, 8-bit full-duplex, initial 1 MHz target; selected-device/CS/setup/hold/gap contract in G1.02 |
| I2C (REQ-011) | Controller, 7-bit, 100/400 kHz, ACK/NACK, repeated start and bounded stretching; pull-ups/loading and timeout contract still required |
| Concurrency (REQ-012) | One active protocol instance; no simultaneous UART+SPI+I2C claim; UART TX/RX simultaneity is not implied and needs a workload decision |
| End-to-end operation | Host loading, image validity, reset/reload, safe outputs, finite buffers/transfers, status/recovery, tools, examples and checkers |
| Architecture comparison (REQ-023) | At least three bounded candidates on common workloads; G2 work, not a selected design |
| Held-out case (REQ-024) | One additional protocol or materially different case selected after hardware freeze on unchanged hardware; remains proposed Must, not stretch |
| Physical boundary | Current 6x4 CMOS5L; documented 8 input, 8 output, 8 bidirectional pins plus clock/reset; external pad characterization remains unverified |

All listed protocol rates are existing PROJECT TARGETS, not organizer-mandated
speeds or measured achievements. No target, priority, allocation, pin constant,
clock constraint or RTL constant is changed by this review.

## Classes and complete classification snapshot

Competition means externally sourced obligations. Project target means our
proposed capability commitments. Engineering control means our tailored quality
and evidence requirements. Stretch means explicitly deferred work.

28/28 entries have a basis, priority, source reference, statement and acceptance
text: 9 Competition, 6 Project target, 12 Engineering control, 1 Stretch.
Priorities: 26 Must, 1 Should, 1 Could. Existing states: 9 External baseline,
18 Proposed, 1 Deferred. Every verification state remains Not run in this
snapshot; G0 task completion is not release-level requirement verification.

| ID | Requirement | Basis | Priority | Existing state | Basis review / limitation |
| --- | --- | --- | --- | --- | --- |
| REQ-001 | Official CMOS5L implementation flow | Competition | Must | External baseline | Public announcement + official flow; release checks not proved by the G0 fixture. |
| REQ-002 | Post-fabrication reprogramming | Competition | Must | External baseline | Public announcement; multiple examples are scoped evidence, not universal coverage. |
| REQ-003 | Digital pin budget | Competition | Must | External baseline | Recorded organizer FAQ; original email not reread. Wrapper can corroborate ports, not all electrical limits. |
| REQ-004 | Programming tools and examples | Competition | Must | External baseline | Recorded organizer FAQ; exact tool packaging not independently revalidated. |
| REQ-005 | Public complete submission | Competition | Must | External baseline | Public open-source rule; detailed submission inventory from recorded FAQ. Publication remains a later authorized release action. |
| REQ-006 | External-component disclosure | Competition | Must | External baseline | Recorded organizer FAQ; exact external-component policy not independently revalidated. |
| REQ-007 | Submission before organizer cutoff | Competition | Must | External baseline | Public deadline 2027-01-18; exact cutoff/form unresolved. January 11 is an internal target. |
| REQ-008 | Reset and loss-of-state recovery | Competition | Must | External baseline | Recorded organizer FAQ; program-valid and test details are our engineering acceptance method. |
| REQ-009 | UART baseline operating case | Project target | Must | Proposed | D00/D02 project choice: 115200 baud, 8N1, TX/RX. Public announcement names UART, not this rate or case. |
| REQ-010 | SPI controller baseline | Project target | Must | Proposed | D00/D02 project choice: modes 0-3, 8-bit full-duplex, initial 1 MHz. Device timing deferred to G1.02. |
| REQ-011 | I2C controller baseline | Project target | Must | Proposed | D00/D02 select controller, 7-bit, 100/400 kHz. NXP defines protocol constraints, not a competition rate mandate; revision extraction in G1.02. |
| REQ-012 | Baseline concurrency boundary | Project target | Must | Proposed | D00/D02 project choice: one active protocol instance; stop and safe-state reconfiguration. |
| REQ-013 | Program-load validity and execution bounds | Engineering control | Must | Proposed | Internal safety control; mechanism selection remains open. |
| REQ-014 | Host and buffer service contract | Engineering control | Must | Proposed | Internal bounded host/buffer control; exact values in G1.03/G1.04. |
| REQ-015 | Defined exceptional behavior | Engineering control | Must | Proposed | Internal fault/recovery control; exact policies in G1.06. |
| REQ-016 | Timed protocol contracts | Engineering control | Must | Proposed | Internal timing discipline, not an organizer clock guarantee; contracts in G1.02. |
| REQ-017 | Qualified tile and memory configuration | Engineering control | Must | Proposed | Internal qualification control over public 6x4 limit; 8x4 conditional. SRAM permitted option, not selected. |
| REQ-018 | Physical timing closure | Engineering control | Must | Proposed | Internal closure criterion supported by official flow guidance; clock not selected by G1.01. |
| REQ-019 | Clock and reset crossings | Engineering control | Must | Proposed | Tailored internal crossing review; cited OpenTitan methodology is not an organizer mandate. |
| REQ-020 | Qualified external-speed claims | Engineering control | Must | Proposed | Internal claim-labeling control; recorded FAQ pad uncertainty not resolved by digital simulation. |
| REQ-021 | Independent verification and traceability | Engineering control | Must | Proposed | Tailored internal verification/traceability policy; obligation mapping belongs to G1.05. |
| REQ-022 | Targeted formal evidence | Engineering control | Should | Proposed | Internal Should for targeted formal; not proof completed or tool capability established. |
| REQ-023 | Measured architecture comparison | Project target | Must | Proposed | Internal Must proposal: compare at least three candidates. Not a competition scoring rule. |
| REQ-024 | Held-out protocol after freeze | Project target | Must | Proposed | Internal Must proposal: additional protocol or materially different case selected after freeze. Not deferred with REQ-028. |
| REQ-025 | Configuration and change control | Engineering control | Must | Proposed | Tailored internal configuration/change policy; no full standards compliance claim. |
| REQ-026 | Evidence-based review and release | Engineering control | Must | Proposed | Tailored internal evidence/review policy; AI review is not independent certification. |
| REQ-027 | AI-use and provenance disclosure | Competition | Must | External baseline | Recorded organizer FAQ; AI-use/provenance detail not independently revalidated from original email. |
| REQ-028 | Controlled stretch scope | Stretch | Could | Deferred | Existing deferred project scope; public announcement names USB/Ethernet as stretch. Extra concurrency/roles/rates require reviewed change. |

## Deferred and excluded work

REQ-028 stays Deferred/Could: multiple simultaneous instances, SPI/I2C target
roles, higher-speed modes, low-speed USB and 10 Mbit Ethernet. Admit any only
through a reviewed change with capacity, timing, electrical and verification
budgets; none may block baseline completion or release. The mandatory change
process is not permission to start optional implementation.

D00 initial non-goals remain: USB/Ethernet compliance, PLL design, custom eFPGA,
safety certification and production-volume qualification. Do not claim arbitrary
protocol support, analog PHY capability, indefinite streaming or guaranteed
silicon speed. SRAM is an option, not a requirement. Public release is eventual;
current work remains local-only and no repository is published or pushed.

## Acceptance assessment and review boundary

1. Every entry has basis and priority: PASS by inspection and structured snapshot
   checks (28 unique IDs, no gaps or blank required classification fields).
2. UART/SPI/I2C target rates explicitly project choices: PASS in the existing
   rows and this review; public source names protocols without these rates.
3. Stretch deferred unless approved: PASS in existing REQ-028 and this scope;
   no stretch work, requirement approval or architecture decision performed.

These are document checks only. Scope approval remains PENDING OWNER REVIEW.
Reviewer: Prime Agent self-review; any separate AI audit is assistance, not
independent human review or certification. G1.01 status: Review; not Done until
review disposition. G1 gate and G1.02-G1.07 remain unapproved.

ChipSim is not the acceptance authority for classification or organizer rules.
No new simulation, formal proof, synthesis, routing, precheck or silicon
measurement is needed or claimed for this documentation-only step. Installed
integration details and their limits are recorded in the source/tool audit.
The G0 counter simulation/debugger is not evidence for protocol feasibility.

## Next decisions, not silently resolved here

Owner to accept or revise the proposed baseline, single-instance boundary,
three-candidate comparison, held-out case and stretch exclusions. G1.02 must
quantify protocol timing/tolerance; G1.03 defines host/pins/external support;
G1.04 sets memory/clock exploration budgets; G1.05 maps obligations; G1.06
specifies fault/reset policy. Review the recorded FAQ limitations when confirming
external rules; exact cutoff/form remain later release follow-ups.
