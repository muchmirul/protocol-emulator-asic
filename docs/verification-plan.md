# G1.05 — Verification plan and requirements matrix

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 1.1, 2026-10-16. Plan only: all design verification obligations below
are NOT RUN. G1 document arithmetic/traceability checks are separate evidence.
Notion remains master for requirements and review state. Machine-readable,
dated current matrix: `evidence/G1/correction-2026-10-16/verification-matrix.json`.
The revision1.0 matrix/evidence stays immutable at commit8efdccd. See
`g1-correction.md` for the user-requested acceptance corrections and source update.

## Approach and reason

Define what would fail before implementing the design. Independent pin monitors
must derive from vendor/standard contracts, not copied RTL, instruction decoder
or assembler logic. The architectural model checks execution semantics; a
separate protocol monitor checks actual pin events, OE, data and timing. Sharing
test stimulus is allowed, sharing the same erroneous algorithm is a blind spot
that must be recorded. This separates implementation progress from verification.

Accountability: project owner is responsible; an executing agent may prepare
checks/results. No outside reviewer is assigned without agreement. Seek a human
reviewer before architecture/physical release; label unavailable independent
review and use the D07 self-review limitation. REQ-027's human-review requirement
for generated-code tests remains a release obligation, not satisfied by this plan.

## Test construction and coverage

- Directed cases cover each protocol mode/direction, all256 byte values,
  lengths1 and16 plus interior cases, adjacent bytes/frames and transaction ends.
- UART phase sweep across at least32 start-edge phases per bit, both mismatch
  extremes/zero and jitter boundaries. Sweep reset around start/data/stop samples.
- SPI every CPOL/CPHA mode; both directions independently driven, not loopback
  alone; minimum setup/hold/CS/gap corners and peer response bounds. Real-device
  coverage must not be expanded to unsupported modes.
- I2C both speeds, read/write/combined, address/data NACK, last-byte controller
  NACK, repeated start, stretch0/limit/over-limit, stuck SDA/SCL and recovery;
  sample actual bus after release rather than assuming high.
- Host partial frames/nibbles, min/max/overmax lengths and image integrity,
  ready/valid pauses, response backpressure, abort/reset in every state and
  program/operand bounds. Check per-state output levels/OE/status.
- Random regression initial plan:10 reproducible seeds (0..9),100 finite
  transfers per applicable case/seed; persist exact seed, case and source hashes.
  This budget is a project target, not proof or a coverage percentage. Add
  directed tests for every missed boundary regardless of random count.
- Fault checks must expose wrong SPI edge, shifted UART sample, illegal I2C
  drive-high, missing program-valid gate, bounds check and watchdog failure.
  Preserve negative results; evaluate mutations only in isolated copies.
- Electrical simulation/modeling is conditional on actual pad/board inputs;
  ideal digital traces cannot prove analog rise time, VOL, metastability or MTBF.

## Formal targets (REQ-022 Should)

Plan properties P-VALID (execute implies committed valid image), P-BOUNDS
(program/data/RX/TX indices stay within declared lengths), P-OE (safe reset/fault
mask and I2C never-drive-high), P-STATE (legal transitions/priority), P-STOP
(abort/watchdog eventually reaches safe state within stated cycle bound).
Record assumptions, engine/version, proof mode and bound, covers proving paths
are reachable, result and trace. Bounded pass is not unbounded proof. Unsupported
syntax/tools or unknown result stays open; no pretend formal pass. Mandatory
safety behavior still needs simulation/inspection even if Should formal is
unavailable. Current ChipSim project does not establish these proofs.

## Per-requirement obligations

Every row lists the assumptions, pass condition, negative check and planned
artifact. There are 26 Must rows,1Should and1Deferred/Could; all are mapped. Source
revisions use the keys below. Historical G1 work did not reread the original FAQ.
Current Notion MASTER/D09 record a later original-email review; this correction
read those records, not the private email. Preserve that distinction and the
original source evidence; no document test authenticates private correspondence.

- **PUB-2026-10-16:** Official public announcement, publication 2026-09-10, refresh 2026-10-16 (source audit records fetch outcome).
- **FAQ-2026-10-10:** Organizer FAQ as recorded in existing Notion D09 revision 0.1; original email not reread; external attribution not independently authenticated here.
- **SCOPE-0.1:** Owner approved G1.01 classification and baseline scope, Notion completion record; local review snapshot606f60e.
- **CONTRACT-1.0:** This G1 specification revision 1.0, project-defined conditions; not organizer constants.
- **D05-0.1:** Notion D05 verification plan revision 0.1; tailored engineering policy, no standard-conformance claim.
- **D07-0.1:** Notion D07 review/change-control revision 0.1; self-review permitted with explicit limitation.
- **FLOW-G0:** Pinned G0 official CMOS5L template/action/PDK plus final counter reports; not current dirty RTL qualification.
- **CORRECTION-1.1:** User-requested acceptance correction,2026-10-16; the held-out procedure is our engineering method, not an organizer-prescribed test.
- **NOTION-FAQ-REVIEW-2026-10-16:** Current MASTER/D09 record the later original FAQ review; read as a source-review record, not a direct email reread or measured electrical qualification.

### REQ-001 — Official CMOS5L implementation flow (Must)
Sources: PUB-2026-10-16. Execution: **NOT RUN**.
- **V01-FLOW**, Physical flow / inspection; stageG6.
- Environment: Release commit; pinned official CMOS5L tools/deck; selected tile allocation.
- Pass: Required current official hardening and precheck pass with matching final GDS/LEF/netlist/constraints hashes; all required reports inspected.
- Failure check: Wrong PDK, stale adder/counter report, missing required check or unresolved violation rejects release.
- Planned artifact: `evidence/G6/<run>/manifest-and-official-reports`.

### REQ-002 — Post-fabrication reprogramming (Must)
Sources: PUB-2026-10-16, CORRECTION-1.1. Execution: **NOT RUN**.
- **V02-FIXED-HW**, Inspection / simulation / demonstration; stageG4 baseline; G5 closure.
- Environment: One exact RTL, synthesis-parameter and mapped-hardware revision; generic loader and finite operating envelope; V24 held-out protocol selection after hardware freeze.
- Pass: Baseline examples run by loaded program/configuration changes only; closure also requires V24: at least one previously unimplemented protocol distinct from UART/SPI/I2C, selected after hardware freeze, passes independent data and pin-timing checks on the same hardware.
- Failure check: Changing RTL, synthesis parameters or mapped hardware; accepting only baseline examples or a rate/mode/length variation; or offloading the claimed timed protocol behavior to the host rejects new-protocol closure.
- Planned artifact: `evidence/G4/<run>/hardware-and-program-hashes+pin-checks; evidence/G5/<run>/heldout-selection-and-results`.

### REQ-003 — Digital pin budget (Must)
Sources: FAQ-2026-10-10. Execution: **NOT RUN**.
- **V03-PINS**, Inspection / RTL simulation; stageG3.
- Environment: Documented8+8+8+clk/rst interface and safe external electrical assumptions.
- Pass: Every allocated/reserved pin matches wrapper, host map and protocol role; direction/OE transitions and reset/fault safe states checked.
- Failure check: Extra port, illegal enable, active-high I2C drive or host/protocol contention fails.
- Planned artifact: `evidence/G3/<run>/pin-map-and-oe-traces`.

### REQ-004 — Programming tools and examples (Must)
Sources: FAQ-2026-10-10. Execution: **NOT RUN**.
- **V04-TOOLS**, Clean-checkout demonstration; stageG7.
- Environment: Pinned native tool environment; declared host adapter; versioned ISA/image from G2/G3.
- Pass: Clean checkout generates images and executes every claimed example without undocumented changes; outputs match checker.
- Failure check: Wrong image/version or missing tool dependency must fail visibly; stale prebuilt-only success rejected.
- Planned artifact: `evidence/G7/<run>/clean-replay.log+image-hashes`.

### REQ-005 — Public complete submission (Must)
Sources: FAQ-2026-10-10, PUB-2026-10-16, CORRECTION-1.1, NOTION-FAQ-REVIEW-2026-10-16. Execution: **NOT RUN**.
- **V05-SUBMISSION**, Inspection; stageG7.
- Environment: Publication separately authorized by owner; current official submission contents and one-entry-per-team rule rechecked.
- Pass: Public links work; source/tests/docs/tools/examples/verification and matching physical reports present; licenses/private-data review recorded; team/entry identity recorded and one-entry-per-team check passes before submission.
- Failure check: Missing artifact/license, inaccessible link, exposed private correspondence, duplicate team entry or unconfirmed team/entry identity blocks release.
- Planned artifact: `evidence/G7/<release>/submission-checklist`.

### REQ-006 — External-component disclosure (Must)
Sources: FAQ-2026-10-10. Execution: **NOT RUN**.
- **V06-EXTERNAL**, Inspection / analysis; stageG4.
- Environment: Defined supply compatibility, pull-up/load limits and host board; no analog pad guarantees invented.
- Pass: BOM/connections/voltage and chip-vs-board responsibilities cover each case; electrical operating point is supported or claim explicitly conditional.
- Failure check: Missing pull-up, incompatible voltage/unknown transceiver assumptions or capacity outside envelope rejects demo claim.
- Planned artifact: `evidence/G4/<board>/electrical-review`.

### REQ-007 — Submission before organizer cutoff (Must)
Sources: FAQ-2026-10-10, PUB-2026-10-16, CORRECTION-1.1, NOTION-FAQ-REVIEW-2026-10-16. Execution: **NOT RUN**.
- **V07-RECEIPT**, Inspection; stageG7.
- Environment: Official final form, exact cutoff/timezone and one-entry-per-team eligibility confirmed before submission; internalJan11 target.
- Pass: Actual official submission receipt and release record unambiguously link the same team/entry, repository/release commit and on-time timestamp within confirmed cutoff; V05 one-entry-per-team check recorded.
- Failure check: Sign-up mistaken for submission, duplicate team entry, missing team/entry identity or late/unknown cutoff rejects completion.
- Planned artifact: `evidence/G7/<release>/receipt-and-cutoff-record`.

### REQ-008 — Reset and loss-of-state recovery (Must)
Sources: FAQ-2026-10-10. Execution: **NOT RUN**.
- **V08-RESET**, RTL simulation / inspection; stageG3.
- Environment: Specified reset pulse, live clock, host transaction phases, ena transitions; RAM initial values arbitrary.
- Pass: Reset/reselect clears validity and control, masks unsafe outputs, aborts load/run and permits fresh load+run; outputs conform to reset contract.
- Failure check: Random nonzero RAM must not execute after reset; reset mid-byte/image/response must not retain active run.
- Planned artifact: `evidence/G3/<run>/reset-results+traces`.

### REQ-009 — UART baseline operating case (Must)
Sources: SCOPE-0.1, CONTRACT-1.0; ATmega328P7810D sections19.4/19.8/Table19-2 for reference framing/tolerance (not RX proof). Execution: **NOT RUN**.
- **V09-UART**, Independent pin-monitor simulation / timing analysis; stageG4.
- Environment: UART-TX/RX contracts; phase/clock/jitter envelope; finite payload and separate direction cases.
- Pass: All256 values in each direction, adjacent frames, boundary lengths, clock/jitter extremes and start phases meet framing and timing; stop error/reset/timeout exact.
- Failure check: Invert a data sample, shift phase beyond bound or remove invalid-stop handling; checker must reject; outside-envelope tests separated.
- Planned artifact: `evidence/G4/<run>/uart-contract-checks`.

### REQ-010 — SPI controller baseline (Must)
Sources: SCOPE-0.1, CONTRACT-1.0; TI SLASE59F Table5-18 and SLAU445I sections23.2-23.4 for selected SPI slave. Execution: **NOT RUN**.
- **V10-SPI**, Independent device/pin-monitor simulation / timing analysis; stageG4.
- Environment: Four modes with specified admissible peers; SPI1MHz target envelope; bounded full-duplex buffers.
- Pass: All256 patterns in both directions across modes and multi-byte transfers pass CPOL/CPHA, bit-order, CS and setup/hold checks; peer coverage explicitly labeled.
- Failure check: Swap edge, shorten CS guard or shift received bit; checker must fail even if loopback could mask it.
- Planned artifact: `evidence/G4/<run>/spi-mode-and-peer-checks`.

### REQ-011 — I2C controller baseline (Must)
Sources: SCOPE-0.1, CONTRACT-1.0; NXP UM10204Rev7.0 sections3.1/6.1Tables10-11/7.1. Execution: **NOT RUN**.
- **V11-I2C**, Independent bus-monitor simulation / timing/electrical analysis; stageG4.
- Environment: UM10204 selected revision; single-controller7bit; bounded stretches, legal rise/fall/load and payload.
- Pass: Read/write/combined repeated-start, ACK/NACK, last-byte NACK, bus-free and all timing limits pass at100/400k target cases; low/release only and timeout/recovery checked.
- Failure check: Drive SDA high, sample ACK wrong, violate low/high or ignore stretch/stuck bus; monitor must reject.
- Planned artifact: `evidence/G4/<run>/i2c-table-and-boundary-checks`.

### REQ-012 — Baseline concurrency boundary (Must)
Sources: SCOPE-0.1, CONTRACT-1.0. Execution: **NOT RUN**.
- **V12-SWITCH**, RTL simulation / inspection; stageG4.
- Environment: Single active instance; quiescent configuration changes only.
- Pass: Stop previous case, establish safe pins, configure/load next case and run; no overlap or stale output enables.
- Failure check: Attempt live reconfiguration/concurrent protocol start; reject with specified status and no unintended pins.
- Planned artifact: `evidence/G4/<run>/protocol-switch-results`.

### REQ-013 — Program-load validity and execution bounds (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V13-LOAD**, Unit/integration simulation / safety property; stageG3.
- Environment: Host framing/length/integrity/commit semantics; declared image format and capacity.
- Pass: Incomplete/invalid/out-of-range/unsupported image cannot execute; zero/max/overmax lengths, addresses, interruptions, corrupt integrity and entry bounds exercised.
- Failure check: Disable valid gating or accept bad checksum/entry; tests/property must expose it.
- Planned artifact: `evidence/G3/<run>/loader-negative-suite`.

### REQ-014 — Host and buffer service contract (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V14-SERVICE**, Integration simulation / resource analysis; stageG3.
- Environment: No host refill/drain during RUN; finite TX/RX lengths and handshake/gap timeouts.
- Pass: Exact capacity/zero/overcapacity, host pauses below/at/above bound and held response backpressure behave per contract; no silent loss/underflow/overflow.
- Failure check: Read unwritten RX, exceed length or withdraw accepted input without framing; deterministic status or specified outside-contract exclusion.
- Planned artifact: `evidence/G3/<run>/host-buffer-boundaries`.

### REQ-015 — Defined exceptional behavior (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V15-FAULT**, Fault-injection simulation; stageG3.
- Environment: State/priority/reset-recovery table and complete error/status code map.
- Pass: Each illegal command/state/index/timeout gets specified first fault, output mask, valid-bit disposition and recovery path.
- Failure check: Run watchdog disabled or errors overwritten by later event; checker catches incorrect bounded-stop/status.
- Planned artifact: `evidence/G3/<run>/fault-transition-suite`.

### REQ-016 — Timed protocol contracts (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V16-TIMING**, Worst-case analysis / trace comparison; stageG2.
- Environment: 20 MHz exploration assumption not achieved; input sync, branch/memory, stalls, output and clock uncertainty included.
- Pass: Each workload critical path has Lin+Cmax/f+Lout<=deadline; pulse minima/maxima use correct worst-case clock; pin monitor agrees with all allowed mappings.
- Failure check: Average-only cycles/bit, hidden memory stall or unscheduled input reaction invalidates mapping.
- Planned artifact: `evidence/G2/<candidate>/worst-case-budget`.

### REQ-017 — Qualified tile and memory configuration (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V17-RESOURCE**, Synthesis / physical flow / inspection; stageG2.
- Environment: 6x4 official baseline;128–256 byte image exploration and complete total-state budget; SRAM optional.
- Pass: Candidate accounts for loader, buffers, timers, memory and clock/reset; selected memory views/power/model/route verified;8x4 never assumed without approval+full build.
- Failure check: Core-only area omission, missing macro views or 8x4 without authorization rejects candidate.
- Planned artifact: `evidence/G2/<candidate>/total-cost-and-memory-audit`.

### REQ-018 — Physical timing closure (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V18-STA**, Post-route timing analysis; stageG6.
- Environment: Selected release clock/corners/constraints; all intended paths and justified crossings.
- Pass: Review setup/hold at supported required corners; no unconstrained intended path or unresolved required violation; clock claim limited to reports.
- Failure check: False-path masks protocol path, wrong corner or reused report after RTL change invalidates closure.
- Planned artifact: `evidence/G6/<run>/sta-and-constraint-review`.

### REQ-019 — Clock and reset crossings (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V19-CDC**, Topology review / phase-sweep simulation; stageG3.
- Environment: Asynchronous protocol inputs/reset; synchronous host contract distinct; metastability not proven by RTL sim.
- Pass: Inventory all crossings; chosen synchronizers/reset-release topology and latency budget reviewed; phase sweeps and reset alignment cases pass.
- Failure check: Bypass synchronizer/unreviewed crossing/assumed zero latency fails review; physical MTBF needs actual library data.
- Planned artifact: `evidence/G3/<run>/cdc-reset-inventory`.

### REQ-020 — Qualified external-speed claims (Must)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V20-CLAIMS**, Inspection / conditional electrical analysis / later silicon measurement; stageG6.
- Environment: Pad/board data unavailable until independently evidenced.
- Pass: Performance table separates modeled/simulated/routed/silicon-measured values, conditions and exclusions; external budget not stated as measured.
- Failure check: Relabel internal STA or ideal waveform as measured external speed; reject claim.
- Planned artifact: `evidence/G6/<release>/claim-evidence-table`.

### REQ-021 — Independent verification and traceability (Must)
Sources: D05-0.1, CONTRACT-1.0. Execution: **NOT RUN**.
- **V21-TRACE**, Coverage audit / independent checker review; stageG5.
- Environment: Contract-derived monitors separate from RTL/assembler; shared assumptions explicitly listed.
- Pass: Every 26 Must has method, environment, fail criterion and reproducible artifact; directed/seeded random/negative obligations complete with justified exclusions.
- Failure check: Orphan requirement, checker copied from RTL or missing intentional-fault detection prevents closure.
- Planned artifact: `evidence/G5/<run>/traceability-and-coverage`.

### REQ-022 — Targeted formal evidence (Should)
Sources: D05-0.1, CONTRACT-1.0. Execution: **NOT RUN**.
- **V22-FORMAL**, Targeted formal analysis (Should); stageG5.
- Environment: Supported syntax/engine; explicit reset/host/environment assumptions; architectural image bounds.
- Pass: Assess valid-gating, memory/buffer indices, reset-safe outputs and legal state transitions; record proof mode/depth/status and vacuity checks.
- Failure check: Overconstrained inputs/vacuous proof or bounded result called unbounded rejected; unsupported/unknown recorded rather than pass.
- Planned artifact: `evidence/G5/<run>/formal-obligations-and-results`.

### REQ-023 — Measured architecture comparison (Must)
Sources: SCOPE-0.1, CONTRACT-1.0. Execution: **NOT RUN**.
- **V23-COMPARE**, Measured mapping and total-cost analysis; stageG2.
- Environment: At least3 bounded architectures, same workloads/clock/resource assumptions; changed assumptions rerun all peers.
- Pass: Table includes mapped program size, worst-case reaction, memory/IO assumptions and synthesis/physical estimates labeled by maturity; selection rationale and rejections recorded.
- Failure check: Candidate gets extra pins/memory/unbounded clock or omitted loader cost; comparison invalid.
- Planned artifact: `evidence/G2/<review>/candidate-comparison`.

### REQ-024 — Held-out protocol after freeze (Must)
Sources: SCOPE-0.1, CONTRACT-1.0, CORRECTION-1.1. Execution: **NOT RUN**.
- **V24-HELDOUT**, Hash inspection / independent protocol demonstration; stageG5.
- Environment: RTL, synthesis parameters, mapped-hardware and loader/interface freeze hashes predate protocol selection; finite implemented resources; no held-out protocol selected at G1.
- Pass: At least one previously unimplemented protocol distinct from UART/SPI/I2C is selected after hardware freeze, mapped using generic loaded operations through the same loader, and meets its declared finite resource/electrical/worst-case timing contract using an independent data/pin-timing checker on identical RTL, synthesis parameters and mapped-hardware hashes; selection, program and checker hashes recorded.
- Failure check: Preselecting the protocol before freeze, changing frozen hardware/parameters/loader, accepting only a UART/SPI/I2C rate/mode/length variation, or host offload of claimed timed behavior invalidates held-out success. Preserve failed attempts; after a hardware change, re-freeze and select a different unimplemented protocol.
- Planned artifact: `evidence/G5/<run>/heldout-selection-and-results`.

### REQ-025 — Configuration and change control (Must)
Sources: D07-0.1, CONTRACT-1.0. Execution: **NOT RUN**.
- **V25-CONFIG**, Manifest/change audit / clean replay; stageG7.
- Environment: Notion master requirements, Git executable/design source; exact commits/tool/program hashes.
- Pass: Controlled revisions complete; each invalidating change identifies affected tests/reports/gates; clean replay reproduces release checks.
- Failure check: Dirty source omitted, stale evidence reused or hash mismatch rejects release.
- Planned artifact: `evidence/G7/<release>/manifest-and-change-audit`.

### REQ-026 — Evidence-based review and release (Must)
Sources: D07-0.1, CONTRACT-1.0. Execution: **NOT RUN**.
- **V26-REVIEW**, Review / release audit; stageG1/G7.
- Environment: D07 explicit self-review or agreed reviewer identity; scoped evidence and active risks.
- Pass: Each gate has written accept/reject/conditional disposition against criteria; release critical bugs closed; no mandatory-flow waiver.
- Failure check: Task count/date/AI confidence treated as test result or anonymous fabricated approval blocks gate.
- Planned artifact: `docs/g1-review.md and evidence/G7/<release>/review`.

### REQ-027 — AI-use and provenance disclosure (Must)
Sources: FAQ-2026-10-10. Execution: **NOT RUN**.
- **V27-PROVENANCE**, Inspection; stageG7.
- Environment: Recorded organizer FAQ attribution unverified; public open-source rule and project privacy/license policy retained.
- Pass: AI-use and third-party provenance/license inventory present; generated-code tests human reviewed before release; no private credentials/correspondence published.
- Failure check: Missing notice/license/AI record or private-data leak blocks release.
- Planned artifact: `evidence/G7/<release>/provenance-review`.

### REQ-028 — Controlled stretch scope (Could)
Sources: CONTRACT-1.0. Execution: **NOT RUN**.
- **V28-STRETCH**, Scope/change inspection; stageAll.
- Environment: Deferred/Could; no approved stretch change currently.
- Pass: No deferred feature blocks baseline; admission includes exact role/rate/PHY and coding/CRC/recovery responsibilities plus budget/review.
- Failure check: Silent scope expansion or removing baseline Must to fit stretch rejected.
- Planned artifact: `docs/change-record.md and Notion change decision`.

## Evidence and release rule

Each future run records requirement/test IDs, source/RTL/program/configuration
hashes, command, native tool/PDK revisions, seeds, environment assumptions,
observed pass/fail/unknown, logs/waveforms/coverage/exclusions and reviewer.
Notion Evidence links must identify the exact result. No report survives an
invalidating source/clock/config change without a recorded revalidation decision.

G1 review requests owner approval of this PLAN, not its future results. G5
closes logic verification; G6 closes the required physical checks; G7 requires
clean replay, publication authorization and receipt. New silicon-speed claims
require chip/board measurements; no such measurements exist in G1.
