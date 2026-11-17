# G1 stage history — 2026-11-17

> Documentation/evidence audit only. This appended report does not accept engineering work, alter a gate, rerun tests, or replace historical evidence.

Active repository: `/home/dev/protocol-emulator-asic-qwen`. Observed HEAD: `36a85aabdd2a18be2ca87f76dc4e3e7ae49d3cf4`. [Structured per-WP JSON](g1-history.json). [Exact local-source paths/hashes and copies](sources-g1/local-source-manifest.json).

## Inventory and present disposition

- Live [G1 stage](https://app.notion.com/p/3f8c71b60183813f8f19d0e1dd20e397?pvs=204) Tasks relation contains exactly **G1.01–G1.07**. Search and all seven live cards agree; no G1.08 was inferred. [Stage response](sources-g1/G1-notion-raw-response.json), [search response](sources-g1/notion-search-G1.json).
- Live stage **Passed** and all seven WPs **Done** mean accepted **specification/review deliverables only**. Owner accepted G1.01 scope on **2026-10-15**; final **“ok approve” on 2026-10-16** approved G1 only as a **provisional baseline for G2 comparison**.
- Owner acceptance is not an architecture selection, hardware/interface freeze, hardware verification, independent human certification, generated-test human review or public-release authorization.
- Prime Agent self-review and separate read-only AI reviews are identified as such. No outside human sign-off is evidenced by the G1 package.
- Recorded evidence is **9/9 structural checks** (G1.01), **27/27 document/arithmetic/preservation checks** (revision 1.0), and **12/12 correction/readback/preservation checks** (revision 1.1). These are not hardware tests. No G1 protocol simulation, formal, synthesis, route, precheck, ChipSim job, pad or silicon measurement occurred.
- All 28 design states were **Not run at G1 capture**. G1 matrices/live G1 prose retain that historical state. This audit does not mean later G2–G4 work was untested; later-stage evidence must be read separately.

## Dated progression and existing commits

| Date / recorded author time | Milestone | Existing local commit |
| --- | --- | --- |
| 2026-10-15 21:05:04 +07:00 | G1.01 classification draft and 9 checks; pending owner review in snapshot | `606f60e96d4b3008a1b0130a540fc6216d996f38` |
| 2026-10-15 (exact time not evidenced here) | Owner “ok, approve, whats next step?” accepts G1.01; live card records Done | Same reviewed snapshot; no separate approval commit invented |
| 2026-10-16 10:47:19 +07:00 | Revision 1.0 G1.02–G1.07 specification/review package; 27 document checks; owner approval pending | `8efdccdf64bfc7c5a9056a0f3e21fa7d680ef632` |
| 2026-10-16 18:03:29 +07:00 | Revision 1.1 new-protocol/submission acceptance correction; 12 correction checks; still not gate approval | `40dad9bb6e0e167574ab56b977725e6207d26c3b` |
| 2026-10-16 19:07:33 +07:00 | Owner provisional approval recorded; G1 Passed / WPs Done with conditions, G2 comparison authorized | `8c6c4b8af6b7873207b591cd9059d3e01b3618d6` |
| 2026-10-30 | Dated stage model-first notice and corresponding task method notices preserve completed evidence; no retroactive validation | Notion annotation, not a new local implementation commit |
| 2026-11-10 22:40:50 +07:00 | Later owner G2 baseline record (context only): C128, 20MHz, 256B FF image, TX/RX16, no SRAM, 8x4 | `7c7e1993f3110683ea5c5186261945334c9e4e95` |
| 2026-11-17 | This read-only history audit and new appended reports; no tests or acceptance | No Git write performed |

Git timestamps are commit author times, not inferred approval times. Read-only receipts: [history](sources-g1/git-02.txt), [commit metadata](sources-g1/git-03.txt), [change-record history](sources-g1/git-04.txt). Owner dates/replies come from source prose and approval evidence.

## Baseline corrections, freeze and approval conditions

1. **Revision 1.1 supersedes the older held-out “protocol OR materially different case” acceptance.** A genuinely new, previously unimplemented protocol distinct from UART/SPI/I2C must be selected only after G4 hardware/interface freeze. Record frozen RTL, synthesis parameters, mapped hardware and loader/interface hashes. Execute loaded generic program/configuration on unchanged hardware through the same loader, with independent data and pin-timing checks. Baseline mode/rate/length variants are supplementary stress, not substitutes. V02 baseline evidence is at G4; final closure also requires V24 at G5.
2. No held-out protocol or hardware freeze occurred in G1. If hardware must change for an attempt, preserve failure, re-freeze and choose a different unimplemented protocol. New assembler/checker software may be written after freeze; frozen execution semantics/resources and loader hardware may not change to make the experiment pass. Mapped hardware does not require routed GDS ahead of G6. This is an internal acceptance method, not an organizer-prescribed test.
3. **REQ-005/V05 and REQ-007/V07** gained team/entry identity, current one-entry-per-team check, duplicate/unconfirmed identity rejection and receipt/release/commit linkage at G7. This correction is not evidence of eligibility or actual submission.
4. Owner accepted bounded starting workloads, local adapter/preload–run–read, independent checking and fail-closed safety. **20MHz, 128–256B image exploration, TX/RX16 and 40% area objective remain temporary comparison targets**, not organizer mandates, permanent limits or achieved capabilities. Record mismatches and seek review rather than silently changing contracts or rejecting a useful candidate to preserve unsupported estimates. Detailed timing/electrical/interface proposals remain assumptions to test; material changes return to owner before freeze.
5. Stop/hang/illegal operations release outputs, preserve only complete RX bytes with partial indication and require recovery/reload. Emergency release need not finish a legal protocol waveform. Synchronous STOP/timers need clock; clock loss needs asynchronous reset/selection isolation. Exact timeouts remain provisional.
6. Historical G1 **6x4, unselected architecture/storage and source limitations must not be presented as current implementation facts**. The later 2026-11-10 change record records owner-accepted 8x4/C128/FF baseline. This report cites that later record only to qualify G1 history; detailed G2–G4 audit belongs to the parent report.

Sources: [docs/g1-correction.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-correction.md), [docs/g1-approval.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-approval.md), [evidence/G1/correction-2026-10-16/independent-ai-review.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/correction-2026-10-16/independent-ai-review.md), [docs/change-record.md](/home/dev/protocol-emulator-asic-qwen/docs/change-record.md).

## Schedule properties versus actual progression

Live pages explicitly retain schedule fields. These are **not actual work/acceptance dates**; several start after the actual 2026-10-16 approval. Stage Finish/Review remains 2026-10-25. Earlier pending-review prose and attachments are preserved history, superseded only in approval disposition by the current owner decision.

| WP | Live status | Retained Start → Finish | Evidenced owner acceptance |
| --- | --- | --- | --- |
| G1.01 | Done (spec/review) | 2026-10-15 → 2026-10-16 | 2026-10-15 |
| G1.02 | Done (spec/review) | 2026-10-17 → 2026-10-20 | 2026-10-16 |
| G1.03 | Done (spec/review) | 2026-10-19 → 2026-10-20 | 2026-10-16 |
| G1.04 | Done (spec/review) | 2026-10-21 → 2026-10-21 | 2026-10-16 |
| G1.05 | Done (spec/review) | 2026-10-22 → 2026-10-23 | 2026-10-16 |
| G1.06 | Done (spec/review) | 2026-10-24 → 2026-10-24 | 2026-10-16 |
| G1.07 | Done (spec/review) | 2026-10-25 → 2026-10-25 | 2026-10-16 |

## Work-package history

### G1.01 — Baseline requirements and scope classes

Notion: [3f8c71b6-0183-8158-a5ec-cd8d8297b5d1](https://app.notion.com/p/3f8c71b601838158a5eccd8d8297b5d1?pvs=204); [saved response](sources-g1/G1.01-notion-raw-response.json).

**Progression:** 2026-10-15 draft (`606f60e`), 9 structural checks, then explicit owner scope approval; 2026-10-16 revision 1.1 correction preserves original snapshot; final provisional G1 approval (`8c6c4b8`).

**Result and actual evidence:** Classified all 28 requirements: 9 Competition, 6 Project target, 12 Engineering control, 1 Stretch; priorities 26 Must, 1 Should, 1 Could. Preserved UART 8N1 TX/RX 115200, SPI controller modes 0–3 1MHz, I2C 7-bit controller 100/400kHz, one active protocol, at least three architecture candidates and deferred stretch. Rates are project choices, not organizer mandates or measured achievements.

**Acceptance versus review/tests:** G1.01 owner scope approval is explicit on 2026-10-15; the final G1 provisional acceptance is 2026-10-16. Nine stored structural checks pass. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- Original approved snapshot allowed an additional protocol OR materially different baseline case; revision 1.1 supersedes that weaker alternative without rewriting snapshot 606f60e. Requirement priority/approval/verification are distinct.
- Original FAQ/source and 6x4/pad limits are historical; later rule/allocation changes are not retroactive verification.

**Artifacts:**
- [docs/requirements.md](/home/dev/protocol-emulator-asic-qwen/docs/requirements.md) ([audit copy](sources-g1/local/docs/requirements.md)).
- [evidence/G1/g101-2026-10-15/classification-snapshot.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/g101-2026-10-15/classification-snapshot.json) ([audit copy](sources-g1/local/evidence/G1/g101-2026-10-15/classification-snapshot.json)).
- [evidence/G1/g101-2026-10-15/document-checks.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/g101-2026-10-15/document-checks.json) ([audit copy](sources-g1/local/evidence/G1/g101-2026-10-15/document-checks.json)).
- [evidence/G1/g101-2026-10-15/source-tool-audit.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/g101-2026-10-15/source-tool-audit.md) ([audit copy](sources-g1/local/evidence/G1/g101-2026-10-15/source-tool-audit.md)).
- [evidence/G1/g101-2026-10-15/sha256-manifest.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/g101-2026-10-15/sha256-manifest.json) ([audit copy](sources-g1/local/evidence/G1/g101-2026-10-15/sha256-manifest.json)).
- [docs/g1-correction.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-correction.md) ([audit copy](sources-g1/local/docs/g1-correction.md)).

**Next / blocked:**
- Keep revision 1.1 genuinely-new-protocol acceptance and deferred stretch boundary in later evidence; do not use the older OR alternative to close V24.
- No G1.01 documentation blocker remains evidenced; implementation and source/release qualification belong to later stages.

### G1.02 — Extract protocol timing and environment contracts

Notion: [3f8c71b6-0183-81ee-a3b5-cfa5c7c1f573](https://app.notion.com/p/3f8c71b6018381eea3b5cfa5c7c1f573?pvs=204); [saved response](sources-g1/G1.02-notion-raw-response.json).

**Progression:** 2026-10-16 revision 1.0 package (`8efdccd`) prepared for owner review; revision 1.1 correction (`40dad9b`) did not itself approve the gate; final provisional owner approval (`8c6c4b8`) made this specification/review deliverable Done.

**Result and actual evidence:** Defined bounded UART TX/RX, four SPI modes and Standard/Fast I2C wire/environment contracts from primary sources. UART tolerance/jitter and phase budget; TI MSP430FR2433 SPI peer with inverse UCCKPH mapping, 1MHz within-byte clock and 10–11us byte gaps; I2C 7-bit write/read/combined, ACK/NACK/repeated start, open-drain/pull-ups, 1ms per-stretch and 50ms aggregate limits. Finite 1–16 data bytes, combined I2C total ≤16.

**Acceptance versus review/tests:** Owner accepted this specification/review deliverable on 2026-10-16 under the provisional conditions above. Stored 27 document checks and later 12 correction/readback checks pass at package level, not 39 hardware tests. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- Timing arithmetic is conditional budgeting, not an implemented schedule, pad qualification or universal compatibility. I2C target rates are 95–100kHz / 380–400kHz, not an exact 400.000kHz guarantee.
- Fast-I2C input-latency compensation across corners remains a G2 proof/rejection obligation. SPI 1MHz is within-byte, not sustained payload throughput. Selected peer firmware/readiness and board still need qualification.

**Artifacts:**
- [docs/workloads.md](/home/dev/protocol-emulator-asic-qwen/docs/workloads.md) ([audit copy](sources-g1/local/docs/workloads.md)).
- [evidence/G1/specification-2026-10-16/protocol-source-manifest.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/protocol-source-manifest.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/protocol-source-manifest.json)).
- [evidence/G1/specification-2026-10-16/protocol-source-retrieval-failures.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/protocol-source-retrieval-failures.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/protocol-source-retrieval-failures.json)).
- [evidence/G1/specification-2026-10-16/timing-values.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/timing-values.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/timing-values.json)).
- [evidence/G1/specification-2026-10-16/document-validation.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/document-validation.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/document-validation.json)).

**Next / blocked:**
- Later mappings must prove worst-case observation/output latency, jitter and scheduling against the accepted contracts; obtain pad/board/peer data before unconditional external-speed claims.
- No G1.02 specification approval blocker remains; physical/implementation obligations are not closed by this audit.

### G1.03 — Specify host, pins and external components

Notion: [3f8c71b6-0183-819a-9e32-e948f7ab0f4b](https://app.notion.com/p/3f8c71b60183819a9e32e948f7ab0f4b?pvs=204); [saved response](sources-g1/G1.03-notion-raw-response.json).

**Progression:** 2026-10-16 revision 1.0 package (`8efdccd`) prepared for owner review; revision 1.1 correction (`40dad9b`) did not itself approve the gate; final provisional owner approval (`8c6c4b8`) made this specification/review deliverable Done.

**Result and actual evidence:** Allocated 8 input/8 output/8 bidirectional pins plus clk/reset; dedicated synchronous 4-bit ready/valid host uses input/output buses and leaves all eight bidirectional pins generic for protocols. Defined CRC16 frames, generic BEGIN/WRITE/COMMIT/discovery, image/config masks, physical STOP, finite preload–run–read and TX16/RX16. No protocol-specific dispatcher or ISA selected at G1.

**Acceptance versus review/tests:** Owner accepted this specification/review deliverable on 2026-10-16 under the provisional conditions above. Stored 27 document checks and later 12 correction/readback checks pass at package level, not 39 hardware tests. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- This is a loader/host specification, not executed hardware or driver evidence. CRC16 addresses accidental corruption, not security or program liveness.
- Local MCU/FPGA adapter owns bounded handshakes; an unscheduled PC and runtime refills are not part of the baseline. Exact electrical values remain conditional.

**Artifacts:**
- [docs/interfaces.md](/home/dev/protocol-emulator-asic-qwen/docs/interfaces.md) ([audit copy](sources-g1/local/docs/interfaces.md)).
- [docs/reset-recovery.md](/home/dev/protocol-emulator-asic-qwen/docs/reset-recovery.md) ([audit copy](sources-g1/local/docs/reset-recovery.md)).
- [evidence/G1/specification-2026-10-16/document-validation.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/document-validation.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/document-validation.json)).
- [evidence/G1/specification-2026-10-16/integration-review-closure.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/integration-review-closure.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/integration-review-closure.md)).

**Next / blocked:**
- Later implementation must test valid/invalid image commits, pin allocation, host pauses/backpressure, partial responses and STOP/reset behavior.
- Preserve generic loader/hardware invariance for the future held-out protocol. No G1.03 document blocker remains.

### G1.04 — Set resource budgets and resolve architecture blockers

Notion: [3f8c71b6-0183-81d1-9a89-f113bc6b4ad4](https://app.notion.com/p/3f8c71b6018381d19a89f113bc6b4ad4?pvs=204); [saved response](sources-g1/G1.04-notion-raw-response.json).

**Progression:** 2026-10-16 revision 1.0 package (`8efdccd`) prepared for owner review; revision 1.1 correction (`40dad9b`) did not itself approve the gate; final provisional owner approval (`8c6c4b8`) made this specification/review deliverable Done.

**Result and actual evidence:** Set provisional fair-comparison envelope: 20MHz ±100ppm; image exploration 128–256B (transport max 256B); TX16/RX16; up to 24B request + 24B response staging; finite register/timer accounting; 2,000,000-cycle run watchdog, 65,536-cycle host timeout, 22,000-cycle SCL wait. Initial total standard-cell objective ≤40% of usable area after reservations; whole-system costs include loading, memory, buffers, CDC and safety. Scoped external risks and owners instead of pretending them resolved.

**Acceptance versus review/tests:** Owner accepted this specification/review deliverable on 2026-10-16 under the provisional conditions above. Stored 27 document checks and later 12 correction/readback checks pass at package level, not 39 hardware tests. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- Owner specifically qualified 20MHz, 128–256B, 16B buffers and 40% as temporary exploration targets, not permanent limits, achieved capacity, organizer limits or grounds to reject a useful candidate solely to preserve an unsupported estimate. A mismatch requires recorded review, not silent relaxation or a false pass.
- G0 counter physical geometry and 1130.37um² cell area do not prove protocol-core fit/Fmax. Optional SRAM views are availability evidence, not macro qualification.
- G1 6x4 geometry/allocation and architecture-undecided statements are historical; later owner-approved G2 baseline records 8x4/C128/FF storage on 2026-11-10.

**Artifacts:**
- [docs/resource-budgets.md](/home/dev/protocol-emulator-asic-qwen/docs/resource-budgets.md) ([audit copy](sources-g1/local/docs/resource-budgets.md)).
- [evidence/G1/specification-2026-10-16/project-bounds.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/project-bounds.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/project-bounds.json)).
- [evidence/G1/specification-2026-10-16/resource-calculations.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/resource-calculations.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/resource-calculations.json)).
- [evidence/G1/specification-2026-10-16/resource-source-audit.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/resource-source-audit.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/resource-source-audit.md)).
- [evidence/G1/specification-2026-10-16/sram-availability-only.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/sram-availability-only.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/sram-availability-only.json)).
- [docs/change-record.md](/home/dev/protocol-emulator-asic-qwen/docs/change-record.md) ([audit copy](sources-g1/local/docs/change-record.md)).

**Next / blocked:**
- Use later accepted G2 baseline for current implementation context, preserving old 6x4 evidence as historical. Continue whole-system physical/clock/memory/electrical qualification at its proper stages.
- No G1.04 document blocker remains; numerical feasibility and physical closure were not proved by G1.

### G1.05 — Map requirements to verification obligations

Notion: [3f8c71b6-0183-81f4-bab9-d6f1b270ecc3](https://app.notion.com/p/3f8c71b6018381f4bab9d6f1b270ecc3?pvs=204); [saved response](sources-g1/G1.05-notion-raw-response.json).

**Progression:** 2026-10-16 revision 1.0 package (`8efdccd`) prepared for owner review; revision 1.1 correction (`40dad9b`) did not itself approve the gate; final provisional owner approval (`8c6c4b8`) made this specification/review deliverable Done.

**Result and actual evidence:** Mapped all 28 requirements including all 26 Must to method, environment, pass/fail/negative checks, test/property IDs and planned artifact paths. Separated architectural semantic model from contract-derived independent pin monitors. Planned directed corners, all byte values, reset/host/fault coverage, 10 seeded regressions ×100 applicable finite transfers, and Should formal targets P-VALID/P-BOUNDS/P-OE/P-STATE/P-STOP. Revision 1.1 tightened V02/V24 and submission V05/V07.

**Acceptance versus review/tests:** Owner accepted this specification/review deliverable on 2026-10-16 under the provisional conditions above. Stored 27 document checks and later 12 correction/readback checks pass at package level, not 39 hardware tests. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- A complete plan and planned seed count are not tests run or coverage achieved. G1 matrices/approval readback retain all 28 Not run states at capture; later G2–G4 results must be audited separately.
- Revision 1.1 changed only REQ-002/005/007/024 acceptance; classifications, priorities and verification states preserved. First validator diagnostic retained four whitespace/range-glyph differences; narrow normalization led to 12/12, not a hardware fix.
- Separate AI review is not human review; REQ-027 generated-code-test human review remains a release obligation.

**Artifacts:**
- [docs/verification-plan.md](/home/dev/protocol-emulator-asic-qwen/docs/verification-plan.md) ([audit copy](sources-g1/local/docs/verification-plan.md)).
- [evidence/G1/specification-2026-10-16/verification-matrix.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/verification-matrix.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/verification-matrix.json)).
- [evidence/G1/correction-2026-10-16/verification-matrix.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/correction-2026-10-16/verification-matrix.json) ([audit copy](sources-g1/local/evidence/G1/correction-2026-10-16/verification-matrix.json)).
- [evidence/G1/correction-2026-10-16/correction-validation.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/correction-2026-10-16/correction-validation.json) ([audit copy](sources-g1/local/evidence/G1/correction-2026-10-16/correction-validation.json)).
- [evidence/G1/correction-2026-10-16/correction-validation-initial.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/correction-2026-10-16/correction-validation-initial.json) ([audit copy](sources-g1/local/evidence/G1/correction-2026-10-16/correction-validation-initial.json)).
- [evidence/G1/correction-2026-10-16/independent-ai-review.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/correction-2026-10-16/independent-ai-review.md) ([audit copy](sources-g1/local/evidence/G1/correction-2026-10-16/independent-ai-review.md)).
- [evidence/G1/approval-2026-10-16/design-verification-readback.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/approval-2026-10-16/design-verification-readback.json) ([audit copy](sources-g1/local/evidence/G1/approval-2026-10-16/design-verification-readback.json)).

**Next / blocked:**
- Execute and trace independent checks in later stages; keep negative/unknown results and disclose checker coupling, exclusions and missing tools.
- After actual freeze, select a genuinely new protocol and close V24 at G5; record team/entry identity and one-entry-per-team checks at G7. No new protocol was selected in G1.

### G1.06 — Define reset, invalid requests and recovery

Notion: [3f8c71b6-0183-81e1-9e11-effc144a9cdc](https://app.notion.com/p/3f8c71b6018381e19e11effc144a9cdc?pvs=204); [saved response](sources-g1/G1.06-notion-raw-response.json).

**Progression:** 2026-10-16 revision 1.0 package (`8efdccd`) prepared for owner review; revision 1.1 correction (`40dad9b`) did not itself approve the gate; final provisional owner approval (`8c6c4b8`) made this specification/review deliverable Done.

**Result and actual evidence:** Defined reset/load/run/stop/fault lifecycle, image-valid/initialized-range gating, safe output enables, malformed-command versus semantic faults, priorities and tie-breaking, partial-result rules, independent physical STOP/watchdog and reload/recovery. Reset control/validity rather than all RAM words. STOP or severe faults invalidate execution; preserve only complete received bytes and mark interrupted results partial. Do not automatically drive high to clear an I2C bus.

**Acceptance versus review/tests:** Owner accepted this specification/review deliverable on 2026-10-16 under the provisional conditions above. Stored 27 document checks and later 12 correction/readback checks pass at package level, not 39 hardware tests. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- Specification consistency is not a simulated safety proof or physical reaction-time guarantee. STOP/synchronous timers require clock; clock loss needs asynchronous reset/selection isolation.
- Emergency release need not finish a legal protocol waveform; SPI peer can need reset/reinitialization and external devices can need board recovery. Current numerical timeouts are provisional.

**Artifacts:**
- [docs/reset-recovery.md](/home/dev/protocol-emulator-asic-qwen/docs/reset-recovery.md) ([audit copy](sources-g1/local/docs/reset-recovery.md)).
- [docs/interfaces.md](/home/dev/protocol-emulator-asic-qwen/docs/interfaces.md) ([audit copy](sources-g1/local/docs/interfaces.md)).
- [evidence/G1/specification-2026-10-16/integration-review-findings.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/integration-review-findings.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/integration-review-findings.md)).
- [evidence/G1/specification-2026-10-16/integration-review-closure.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/integration-review-closure.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/integration-review-closure.md)).
- [evidence/G1/specification-2026-10-16/document-validation.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/document-validation.json) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/document-validation.json)).

**Next / blocked:**
- Later tests must exercise each lifecycle/fault path, output safe states, initialized ranges, illegal operations and timeouts with partial RX preserved.
- Use clock-loss/reset isolation and external-device recovery assumptions explicitly. No G1.06 specification approval blocker remains.

### G1.07 — Conduct system requirements review

Notion: [3f8c71b6-0183-8184-bd7e-e889555e06d6](https://app.notion.com/p/3f8c71b601838184bd7ee889555e06d6?pvs=204); [saved response](sources-g1/G1.07-notion-raw-response.json).

**Progression:** 2026-10-16 revision 1.0 package (`8efdccd`) prepared for owner review; revision 1.1 correction (`40dad9b`) did not itself approve the gate; final provisional owner approval (`8c6c4b8`) made this specification/review deliverable Done.

**Result and actual evidence:** Completed cross-document/source/numeric/pin/storage/fault/coverage review, per-step owner report and explicit approval request. Separate AI review first requested R1–R9 revisions; targeted rereview closed contract/report issues plus held-STOP partial-RX wording. Revision 1.1 fixed two acceptance-plan gaps and preserved the original package. Owner final “ok approve” accepted provisional G1 and G2 comparison; record committed separately.

**Acceptance versus review/tests:** Owner accepted this specification/review deliverable on 2026-10-16 under the provisional conditions above. Stored 27 document checks and later 12 correction/readback checks pass at package level, not 39 hardware tests. Separate AI review is not independent human certification. No G1 hardware execution evidence; later-stage results are separate.

**Limits:**
- Gate is Passed only as a provisional specification baseline. Owner approval is not architecture selection, hardware/interface freeze, verification, independent human certification or permission for release.
- Historical pending-approval text remains intentionally below authoritative approval addenda. Historical manifests bind recorded revisions, not approval-annotated current docs.
- Packaging retains upstream whitespace exceptions in three raw source files; authored-file checks passed. No external-speed, program-fit or physical-closure claim follows.

**Artifacts:**
- [docs/g1-review.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-review.md) ([audit copy](sources-g1/local/docs/g1-review.md)).
- [docs/g1-owner-report.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-owner-report.md) ([audit copy](sources-g1/local/docs/g1-owner-report.md)).
- [docs/g1-decisions.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-decisions.md) ([audit copy](sources-g1/local/docs/g1-decisions.md)).
- [docs/g1-correction.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-correction.md) ([audit copy](sources-g1/local/docs/g1-correction.md)).
- [docs/g1-approval.md](/home/dev/protocol-emulator-asic-qwen/docs/g1-approval.md) ([audit copy](sources-g1/local/docs/g1-approval.md)).
- [evidence/G1/specification-2026-10-16/integration-review-findings.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/integration-review-findings.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/integration-review-findings.md)).
- [evidence/G1/specification-2026-10-16/integration-review-closure.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/integration-review-closure.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/integration-review-closure.md)).
- [evidence/G1/specification-2026-10-16/packaging-checks.md](/home/dev/protocol-emulator-asic-qwen/evidence/G1/specification-2026-10-16/packaging-checks.md) ([audit copy](sources-g1/local/evidence/G1/specification-2026-10-16/packaging-checks.md)).
- [evidence/G1/correction-2026-10-16/packaging-closure.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/correction-2026-10-16/packaging-closure.json) ([audit copy](sources-g1/local/evidence/G1/correction-2026-10-16/packaging-closure.json)).
- [evidence/G1/approval-2026-10-16/approval-checks.json](/home/dev/protocol-emulator-asic-qwen/evidence/G1/approval-2026-10-16/approval-checks.json) ([audit copy](sources-g1/local/evidence/G1/approval-2026-10-16/approval-checks.json)).

**Next / blocked:**
- Carry revision 1.1 plus approval qualifications into later stages; return material changes to owner before hardware freeze.
- This audit does not reopen or re-accept G1. Later-stage acceptance, independent human review and final physical/release proof remain separate.

## Source and preservation notes

- Live fetches were made during this audit; returned page edit timestamps are 2026-10-30, not task execution dates. All eight pages report Notion verification metadata **unverified**; that label is separate from project Status and requirement Verification state. Fetch reported no truncation/unknown-block fields; complete page text and source responses are saved. Attachments/private correspondence were not downloaded.
- G1.01 reused the 2026-10-15 public G0 snapshot. Revision 1.0 fetched public announcement and primary vendor sources. Failed ST/Analog URLs and missing websearch key are retained; accessible TI/Microchip/NXP references were used. Full vendor PDFs were historical `/tmp/g1-sources` cache paths; this audit relies on committed manifests/excerpts and does not assert that old cache persists.
- Original October 10 private organizer FAQ was not reread by G1 workers. Revision 1.1 read later MASTER/D09 source-review records, not the email itself. This report preserves that distinction; no private mailbox link/content copied.
- Separate AI review initially found R1–R9 contract/report issues; targeted closure covered RUN-entry timing, BEGIN bound, pending START cancellation, fault priority, narrowed NACK reason-only diagnostics, malformed COMMIT, SPI reinitialization, reciprocal UART arithmetic and report tense. Fast-I2C observation latency remained explicitly open to G2 proof.
- Initial correction validation reported four Markdown/JSON spacing/range-glyph differences. Narrow normalization produced the recorded pass; initial diagnostic remains preserved. Original evidence/manifests bind historical commits; do not compare old manifests against approval-annotated current docs and call the mismatch a new failure.
- Historical packaging preserved upstream whitespace in three raw source files. Authored-file whitespace checks passed; this is not a hardware-test failure. Approval checks recorded 62 preserved files and 28 Not run readbacks. These are historical recorded checks, not a new validation of current RTL.
- This audit added files only under the new dated tracking directory. No historical report/evidence file, owner reference repository, engineering constant, Git state or Notion page was changed. No old validator was rerun because it writes historical output. Parent handles Notion publication.

**Assumptions:** historical receipts accurately describe their stated scope; dates are used only when explicit in source or Git metadata; later-stage evidence must be assessed by its own stage report. **Constants changed: none.**

Exact copied local inputs: [manifest](sources-g1/local-source-manifest.json). Raw live responses: `sources-g1/G1*-notion-raw-response.json`; extracted reading copies: `sources-g1/G1*-notion-page.txt`; tool/read provenance: [audit source index](sources-g1/source-index.json).
