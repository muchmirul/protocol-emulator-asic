# G3.01–G3.07 — append-only history and evidence audit

**Captured 2026-11-17.** Scope: retrospective documentation only in `/home/dev/protocol-emulator-asic-qwen`. No new tests, physical runs, RTL changes, historical-report edits, git writes, owner-reference-repo changes or Notion publication were performed. This report adds history; it does not supersede or erase earlier reports.

## Stage disposition and acceptance boundary

- **Live stage:** [G3 — Programmable hardware and toolchain](https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550?pvs=204) — `3f8c71b6-0183-815d-b7fa-d73fb2be2550`; State **Planned**. Planned schedule is 2026-11-09 → 2026-11-22, not actual execution dates.
- **Live WP properties:** all seven are **Backlog**, with blank Evidence properties. G3.01/05/06/07 have later completion notes; G3.02/03/04 individual cards still show preparation-only history. Properties and narrative must not be conflated.
- **Recorded engineering/review disposition:** all seven WPs were reported closed by 2026-11-16 and G3.07 self-review recommended PASS. This is not independent human certification or owner gate acceptance.
- **Owner decision still requested in fetched live sources:** accept G3, sign off CD-1/CD-2 and synchronize record properties. No fetched G3 source establishes that those actions occurred. Later G4 activity does not prove G3 acceptance.

## Corrections and evidence limits that must travel with the history

1. **G3.03 19 → 20:** original B14 closure and B15 synthesis repair each had 19 passing cases. B16 fixes READ_RX rejection CRC and adds `p01rx-reject`: latest suite is **20/20, 108 frames**, under `out-b16/`. Old 19/19 headlines remain historical. The original failing probe remains in `out/p01rx-reject/`.
2. **B15 ≠ B16 physical provenance:** G3.06 phys-01 ran B15. Its input manifest and currently accessible physical-project source match B15 (`e54ec537…`), not B16 (`08699ef5…`). No matching-revision B16 physical rerun is established.
3. **CD-1/CD-2:** original 40% utilization and zero-slew subcriteria were not met. The checkpoint records retiring 40% in favor of DRC-clean 8x4 fit (69.1%) and accepting seven slow-corner slew violations for G4 reduction, without constraint relaxation. Those are recorded corrective decisions awaiting owner sign-off, not silent passes of the original criteria.
4. **Integrity is not uniformly clean today:** G3.01 has 172 missing manifested VCDs and one changed matrix; G3.03 has two changed close-manifest entries. Other inspected manifests match. Exact paths and expected/current hashes are preserved in the source bundle.
5. **Review and test scope:** parent/worker checks and ChipSim corroboration improve evidence but remain agent/tool review. Core-side G3.01/02/04 tests do not alone prove external nibble-host/pad integration; G3.05 supplies later port-only system evidence. No silicon validation is claimed.

## Existing result and manifest summary

| WP | Recorded/current saved result | Current historical-manifest check |
|---|---|---|
| G3.01 | 176/176 canonical saved passes; 3 smoke passes separate; 4 retained F2 development failures outside canonical summary. | 721/894 match; 172 missing; 1 changed |
| G3.02 | 36/36 saved passes, core-side reset/exception scope. | 195/195 match; 0 missing; 0 changed |
| G3.03 | B14 original 19/19 → B15 19/19 → B16 20/20; latest canonical results in out-b16. | 194/196 match; 0 missing; 2 changed |
| G3.04 | 40/40 canonical saved passes; failed round-2 harness incident preserved separately. | 330/330 match; 0 missing; 0 changed |
| G3.05 | 10/10 saved scenarios, 171 frames; recorded parent cross-check and S2 ChipSim corroboration. | 100/100 match; 0 missing; 0 changed |
| G3.06 | B15 72/72 physical steps; DRC/LVS and setup/hold/cap clean; 69.1% utilization, 7 slow-corner slew; CD-1/CD-2 sign-off pending. | 11/11 match; 0 missing; 0 changed |
| G3.07 | Agent self-review PASS/recommendation | Review document/source snapshot, not a test manifest |

G3.01 canonical summaries identify 176 passes; three smoke passes are separate. A recursive count would also include four retained failed F2 development experiments excluded from final F2 `summary.json`. These failures are preserved, not reclassified.

**Audit method:** read-only live Notion search/fetch, existing repository files, saved verdict/summary checks, SHA-256 comparisons and read-only git history/diffs. No historical simulation, lint or physical tool was rerun. Git timestamps below are author timestamps with their original offset. A report/activity date is not silently replaced by the commit date.

## G3.01 — Implement execution state and operation semantics

**Notion:** [3f8c71b6-0183-8141-bcf5-f2b30d2dd8e8](https://app.notion.com/p/3f8c71b601838141bcf5f2b30d2dd8e8?pvs=204). Status `Backlog`; planned 2026-11-09 → 2026-11-11; last edited `2026-11-12T05:48:37.910Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Each approved operation/configuration transition has matching traces; legal boundary and invalid-operation behavior is checked; lint/syntax checks pass.

### Dated milestones and existing commits

- **2026-11-10:** Pre-gate v0.1 operation matrix drafted: operations, legal/boundary/invalid, host transitions and simultaneous effects.
  - Existing commit `6351ec21413714f1e31fe7622fd651c096a8985b` — `2026-11-10T18:36:26+07:00` — Draft G3.01 operation test matrix (28 ops, legality, timers, data path, transitions, simultaneous effects); spec WAIT/fault refinements [skip ci]
  - Sources: [`docs/g301-operation-test-matrix-v0.1-draft.md`](../../../docs/g301-operation-test-matrix-v0.1-draft.md); [`docs/work-log.md:1238`](../../../docs/work-log.md) (line 1238).
- **2026-11-10:** After recorded owner G2 acceptance, operation matrix promoted to v1.0-baseline and G3.01 started.
  - Existing commit `33d7a993880b2fa20911196c400fce3337001069` — `2026-11-10T22:45:11+07:00` — G3.01 start: operation test matrix promoted to v1.0-baseline (G2 gate accepted in session) [skip ci]
  - Sources: [`docs/work-log.md:1613`](../../../docs/work-log.md) (line 1613); [`docs/g301-operation-test-matrix-v1.0-baseline.md`](../../../docs/g301-operation-test-matrix-v1.0-baseline.md).
- **2026-11-11:** Generic host-port C128 harness checkpoint and 3/3 smoke pass.
  - Existing commit `37b0eaa0b3af79f85552f6eace045feebe57835f` — `2026-11-11T08:59:10+07:00` — G3.01: generic C128 op-test harness (gen_tb/run_case/run_dir) + 3/3 smoke pass [skip ci]
  - Sources: [`evidence/G3/g301-2026-11-10/smoke/summary.json`](../../G3/g301-2026-11-10/smoke/summary.json).
- **2026-11-12:** F1 60/60, F2 53/53, F3 63/63 = 176/176 recorded; matrix open items resolved; results and 894-entry manifest committed.
  - Existing commit `ed4ccc53843f6ba78bddb0177bed518666c7c799` — `2026-11-12T12:40:37+07:00` — G3.01: F1/F2/F3 case families 176/176 pass (harness: wall-tick wait loop, host-event probe, TERMINAL2 post-run) [skip ci]
  - Existing commit `d3787418a2e3733310b62b0f1ce73c8384589d9f` — `2026-11-12T12:47:27+07:00` — G3.01 close-out: results v1.0 (176/176), SHA-256 manifest (894 files), matrix open items resolved, work log [skip ci]
  - Sources: [`docs/g301-results-v1.0.md`](../../../docs/g301-results-v1.0.md); [`docs/work-log.md:1627`](../../../docs/work-log.md) (line 1627).
- **2026-11-12:** Session work moved to qwen repo; owner main repo reference-only.
  - Existing commit `bab32f378a853eea0ab39624d998aed4f587ecc8` — `2026-11-12T13:27:04+07:00` — G3: session work repo is protocol-emulator-asic-qwen (owner instruction); fast-forwarded to G3.01 close-out [skip ci]
  - Sources: [`docs/work-log.md:1648`](../../../docs/work-log.md) (line 1648); [`docs/g3-execution-context.md`](../../../docs/g3-execution-context.md).

### Evidence, status and limitations

- **saved simulation results:** Summary-defined canonical families still contain 176 passing saved verdicts; 3 smoke passes separate. Current summary/direct verdict pass fields agree. No simulations re-run by this audit.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/canonical-summary-checks.json`](sources-g3/canonical-summary-checks.json).
- **recorded syntax check:** Results/work log record iverilog -g2012 -Wall exit 0, unchanged C128 RTL; not a fresh lint run.
  - Sources: [`docs/g301-results-v1.0.md`](../../../docs/g301-results-v1.0.md).
- **current hash audit:** 894 historical entries: 721 match, 172 trace.vcd files missing, 1 matrix hash mismatch. Manifest matrix hash equals pre-d378741 matrix; d378741 appended close-out note after the hashed version.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/git-matrix-pre-close.txt`](sources-g3/git-matrix-pre-close.txt); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/git-matrix-close-diff.txt`](sources-g3/git-matrix-close-diff.txt).
- Limitation: Simulated core-side operation evidence, not nibble-loader or physical/silicon acceptance.
- Limitation: 172 manifested waveform files are absent in this active local checkout; historical statement that every case carries a VCD cannot be restated as current availability.
- Limitation: Four retained F2 development failures (f2-gate-expire, f2-gate-tail-neg, f2-simul-L40, f2-simul-L41) are not listed by the final 53-case F2 summary. Preserve them; do not count a recursive verdict glob as the acceptance suite.
- Limitation: Older G3.01 result/context prose has imprecise start-without-arm/seal and mid-run begin_load codes. G3.02 pins 0x13; STOP alone pins nonfault abort 0x03. Historical prose remains unchanged.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g301-operation-test-matrix-v0.1-draft.md`](../../../docs/g301-operation-test-matrix-v0.1-draft.md)
- [`docs/g301-operation-test-matrix-v1.0-baseline.md`](../../../docs/g301-operation-test-matrix-v1.0-baseline.md)
- [`docs/g301-results-v1.0.md`](../../../docs/g301-results-v1.0.md)
- [`evidence/G3/g301-2026-11-10/`](../../G3/g301-2026-11-10)
- [`evidence/G3/g301-2026-11-10/manifest.sha256`](../../G3/g301-2026-11-10/manifest.sha256)

### Next / blocked

- Preserve original manifest and missing-waveform record; locate archived traces or record regeneration as a NEW evidence campaign if needed.
- Owner record-property sync/explicit G3 gate decision remain separate.

## G3.02 — Implement reset-safe storage and loader hardware

**Notion:** [3f8c71b6-0183-8171-a5c9-f53205b1115a](https://app.notion.com/p/3f8c71b601838171a5c9f53205b1115a?pvs=204). Status `Backlog`; planned 2026-11-12 → 2026-11-13; last edited `2026-11-10T11:58:29.784Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Load through external interface; length/address/entry limits checked; incomplete images cannot start; reset clears validity; pin usage matches the contract.

### Dated milestones and existing commits

- **2026-11-10:** Reset analysis prepared against G1.06; recorded adapter gaps for async OE, rst_n reach, release sequencing; initial GAP-4 opcode premise later corrected.
  - Existing commit `fa6e7d434df58c3c63f7542e66315eabb2ff9b15` — `2026-11-10T18:57:52+07:00` — Draft G3.02 reset analysis: clear_execution coverage verified vs G1.06; 4 gaps (async OE, rst_n reach, release sequencing, RESET opcode) with resolutions [skip ci]
  - Sources: [`docs/g302-reset-analysis-v0.1-draft.md`](../../../docs/g302-reset-analysis-v0.1-draft.md); [`docs/work-log.md:1287`](../../../docs/work-log.md) (line 1287).
- **2026-11-10:** G3.03 analysis corrected GAP-4: 0x00 RESET/UNSELECTED is a state code, not a host opcode.
  - Existing commit `b65d48f628e45487f54b317714b2d6d0ca46f9ee` — `2026-11-10T19:19:45+07:00` — Draft G3.03 host-protocol analysis: G1.03 frame/CRC/opcode/status contract vs G2.05 adapter; G2.05->G1.03 command map; correct GAP-4 (state code, not opcode) [skip ci]
  - Sources: [`docs/g303-host-protocol-analysis-v0.1-draft.md`](../../../docs/g303-host-protocol-analysis-v0.1-draft.md); [`docs/work-log.md:1314`](../../../docs/work-log.md) (line 1314).
- **2026-11-12:** 36/36 cases across five families recorded closed; parent re-verified saved verdict/summary agreement and promoted report.
  - Existing commit `6194a09b1be1690ce68b2a6b5ff9ec55a61f4d9d` — `2026-11-13T06:27:15+07:00` — G3.02 closed: 36/36 reset-safe storage/loader cases pass (5 families); results v1.0 + manifest + work log
  - Date note: Report/work-log activity date is Nov 12; git author timestamp is Nov 13 +07:00 (Nov 12 UTC).
  - Sources: [`docs/g302-results-v1.0.md`](../../../docs/g302-results-v1.0.md); [`docs/work-log.md:1663`](../../../docs/work-log.md) (line 1663).
- **2026-11-12:** Follow-up shared-context correction start-without-seal/arm 0x15 → 0x13 (host_illegal); 0x15 is pin policy only.
  - Existing commit `6fedb69a984e1355bdb0ac8c629ba550af66bad1` — `2026-11-13T06:57:39+07:00` — G3.02 follow-up: correct start-without-seal/arm code 0x15 -> 0x13 (host_illegal) in shared context doc
  - Date note: Commit author date Nov 13 +07:00; report/context date Nov 12. These are not collapsed into one time zone.
  - Sources: [`docs/g3-execution-context.md`](../../../docs/g3-execution-context.md); [`docs/g302-results-v1.0.md:section 3`](../../../docs/g302-results-v1.0.md).

### Evidence, status and limitations

- **saved simulation results:** 4 legal + 12 limits + 8 incomplete-start + 6 reset-validity + 6 pin-policy cases = 36/36. Summary/direct saved verdict pass fields agree.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/canonical-summary-checks.json`](sources-g3/canonical-summary-checks.json).
- **current hash audit:** 195/195 manifest entries match; none missing.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json).
- Limitation: Core-side clear_execution and host-port evidence, not a full G1.03 external nibble-loader test. No DUT core changes in this WP.
- Limitation: Report explicitly carries integration gaps to G3.03/G3.04: async OE release, physical reset reach, release sequencing and ena. G3.05 S7/S9 later provides reset/ena system evidence.
- Limitation: Validity/control resets are demonstrated; memory words are intentionally not reset. No SRAM/silicon validation.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g302-reset-analysis-v0.1-draft.md`](../../../docs/g302-reset-analysis-v0.1-draft.md)
- [`docs/g302-results-v1.0.md`](../../../docs/g302-results-v1.0.md)
- [`evidence/G3/g302-2026-11-12/`](../../G3/g302-2026-11-12)
- [`evidence/G3/g302-2026-11-12/PROGRESS.md`](../../G3/g302-2026-11-12/PROGRESS.md)
- [`evidence/G3/g302-2026-11-12/manifest.sha256`](../../G3/g302-2026-11-12/manifest.sha256)

### Next / blocked

- Use G3.05 for later external reset/ena evidence, rather than crediting this core-only WP with physical reset coverage.
- Live card still has only preparation/pending narrative and Backlog; append history/sync is owner/parent publication work, not fresh engineering acceptance.

## G3.03 — Implement programming tools and host loader

**Notion:** [3f8c71b6-0183-81f0-a812-ccba4beae86e](https://app.notion.com/p/3f8c71b6018381f0a812ccba4beae86e?pvs=204). Status `Backlog`; planned 2026-11-14 → 2026-11-15; last edited `2026-11-10T12:20:11.278Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Golden encodings and error cases pass; format version and byte order explicit; generated image is accepted by the real loader model; commands documented.

### Dated milestones and existing commits

- **2026-11-10:** Host-protocol analysis documented G1.03 nibble/CRC/framing/opcode/status/budget contract and G2.05 byte-strobe adapter deviations.
  - Existing commit `b65d48f628e45487f54b317714b2d6d0ca46f9ee` — `2026-11-10T19:19:45+07:00` — Draft G3.03 host-protocol analysis: G1.03 frame/CRC/opcode/status contract vs G2.05 adapter; G2.05->G1.03 command map; correct GAP-4 (state code, not opcode) [skip ci]
  - Sources: [`docs/g303-host-protocol-analysis-v0.1-draft.md`](../../../docs/g303-host-protocol-analysis-v0.1-draft.md); [`docs/work-log.md:1314`](../../../docs/work-log.md) (line 1314).
- **2026-11-12 to 2026-11-15:** Durability/resume log records assembler and loader development, B1–B14 fixes, canonical clean TB replacement, initial failures and later STAT/tick expectation corrections. Intermediate checkpoints retained.
  - Existing commit `06fcc06d20e0c818db6f08cb03e082d01eeb0d80` — `2026-11-15T12:53:16+07:00` — G3.03 WIP checkpoint: nibble-host RTL (B1-B14 incl. per-frame request CRC), clean-gen FRAME/TERMINAL TB + runner, 19 loader/proto/error cases, 14MB out/ (vvp excluded), PROGRESS.md state log [skip ci]
  - Existing commit `89a86fd18ac12cc53aa89c45a9bbee9561efeeb5` — `2026-11-15T12:59:49+07:00` — G3.03 WIP: record chipsim corroboration result (sim+assertions pass on chipsim iverilog; job-level fail = optional hdl-debug capture step) [skip ci]
  - Sources: [`evidence/G3/g303-2026-11-12/PROGRESS.md`](../../G3/g303-2026-11-12/PROGRESS.md); [`docs/g303-results-v1.0-draft.md`](../../../docs/g303-results-v1.0-draft.md).
- **2026-11-15:** Initial close at B14: 19/19 loader/protocol/error cases, 101 frames, eight assembler goldens and selftest green. Four actual golden loader pairs, not all eight golden programs executed as protocol acceptance.
  - Existing commit `c7d26094ef485cb11007d86fc2f6179cdfcb9ad2` — `2026-11-15T15:25:20+07:00` — G3.03 closed: 19/19 golden/proto/error cases through the real G1.03 nibble-host loader; tools + selftest green; STAT layout + tick expectations fixed (case-spec bugs, DUT verified correct); results + manifest
  - Sources: [`docs/g303-results-v1.0-draft.md`](../../../docs/g303-results-v1.0-draft.md); [`docs/work-log.md:1713`](../../../docs/work-log.md) (line 1713); [`evidence/G3/g303-2026-11-12/out/`](../../G3/g303-2026-11-12/out).
- **2026-11-15:** B15 made CRC procedural loop bounds constant i<31 with if(i<nbytes) byte gating to unblock Yosys. Original suite re-verified 19/19.
  - Existing commit `a02d9177531a11156d9b245a3abbb03dd8d13a60` — `2026-11-16T10:48:53+07:00` — G3.06 checkpoint: integrated 8x4 PnR (0 DRC/LVS, STA closed all corners, 69.1% util) with corrective decisions CD-1/CD-2; G3.03 B15 constant CRC loop bound (19/19 re-verified); P3 probe: READ_RX rejection responses carry zeroed CRC (fix pending)
  - Date note: Progress/work-log date Nov 15; git author timestamp Nov 16 +07:00.
  - Sources: [`evidence/G3/g303-2026-11-12/out-b15/`](../../G3/g303-2026-11-12/out-b15); [`evidence/G3/g303-2026-11-12/PROGRESS.md`](../../G3/g303-2026-11-12/PROGRESS.md).
- **2026-11-15 / committed 2026-11-16:** G3.05 probe found READ_RX rejection CRC=0000 vs EE8F. B16 changed response CRC write gate to f_opcode != OP_READRX || d_action != A_READ. Added p01rx-reject; full B16 suite 20/20 (108 frames). Success A_READ path unchanged.
  - Existing commit `ba572ee4c32a32384bdc07397a6ff5f9607c6fe3` — `2026-11-16T12:54:52+07:00` — G3.03 B16: READ_RX rejection responses carry valid CRC (G1.03 fix found by G3.05 probe); suite now 20/20 incl. p01rx-reject; G3.06 checkpoint note: B16 post-dates phys-01 run (one-condition change, results stand)
  - Date note: PROGRESS heading says Nov 15; git commit author timestamp is Nov 16. Both are preserved.
  - Sources: [`evidence/G3/g303-2026-11-12/PROGRESS.md`](../../G3/g303-2026-11-12/PROGRESS.md); [`evidence/G3/g303-2026-11-12/out-b16/`](../../G3/g303-2026-11-12/out-b16); [`docs/work-log.md:1787`](../../../docs/work-log.md) (line 1787).

### Evidence, status and limitations

- **saved simulation results:** out-b15 19/19 (101 frames); out-b16 20/20 (108 frames) with all saved frame crcok=1. Original out/ contains 19 historical passes plus the preserved failing pre-B16 p01rx-reject probe; it is not the current B16 suite.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-verdict-audit.json`](sources-g3/current-verdict-audit.json); [`evidence/G3/g303-2026-11-12/out-b16/p01rx-reject/verdict.json`](../../G3/g303-2026-11-12/out-b16/p01rx-reject/verdict.json).
- **current hash audit:** Original 196-entry close manifest now 194 match / 2 mismatch (PROGRESS.md append and B14-host→B16-host). Historical host hash matches git c7d2609. B16 host current SHA-256 08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/git-g303-close-host.txt`](sources-g3/git-g303-close-host.txt).
- **recorded corroboration:** Chipsim p01 native simulation/assertions passed to $finish for eeabca96/aa85b366; jobs were failed at optional HDL-debug capture. This is simulation corroboration, not clean completed-job evidence.
  - Sources: [`docs/g303-results-v1.0-draft.md:section 7`](../../../docs/g303-results-v1.0-draft.md); [`evidence/G3/g303-2026-11-12/PROGRESS.md`](../../G3/g303-2026-11-12/PROGRESS.md).
- Limitation: Results headline/table/reproduction still say 19/19 despite appended B16 fix log; current count is 20/20 only for out-b16. Preserve historical report, append correction.
- Limitation: G3.03 BEGIN policy 0/0/0/0 exercised terminal taps, not driven UART pads. uart-max16 has empty TX list and is not valid 16-byte UART wire evidence. G3.05 supersedes with uart16-arm + policy 01/00/01/01.
- Limitation: Eight byte-stable assembler goldens are not eight independently pin-checked protocol implementations.
- Limitation: No clean B16 full physical run established here; G3.06 executed B15. No silicon claim.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g303-host-protocol-analysis-v0.1-draft.md`](../../../docs/g303-host-protocol-analysis-v0.1-draft.md)
- [`docs/g303-results-v1.0-draft.md`](../../../docs/g303-results-v1.0-draft.md)
- [`evidence/G3/g303-2026-11-12/PROGRESS.md`](../../G3/g303-2026-11-12/PROGRESS.md)
- [`evidence/G3/g303-2026-11-12/rtl/g303_nibble_host.sv`](../../G3/g303-2026-11-12/rtl/g303_nibble_host.sv)
- [`evidence/G3/g303-2026-11-12/tools/`](../../G3/g303-2026-11-12/tools)
- [`evidence/G3/g303-2026-11-12/out/`](../../G3/g303-2026-11-12/out)
- [`evidence/G3/g303-2026-11-12/out-b15/`](../../G3/g303-2026-11-12/out-b15)
- [`evidence/G3/g303-2026-11-12/out-b16/`](../../G3/g303-2026-11-12/out-b16)
- [`evidence/G3/g303-2026-11-12/manifest.sha256`](../../G3/g303-2026-11-12/manifest.sha256)

### Next / blocked

- Publish 19→20 correction with B14/B15/B16 provenance; do not rewrite old manifest or delete failed probe.
- Link a new B16-specific integrity record if a complete B16 checkpoint is needed; no new run or engineering fix is authorized by this audit.
- Live card remains Backlog and pre-gate preparation text; stage/project pages carry later completion history.

## G3.04 — Implement pin, timer, buffer and crossing paths

**Notion:** [3f8c71b6-0183-8152-a8b9-f80a05d9e963](https://app.notion.com/p/3f8c71b601838152a8b9f80a05d9e963?pvs=204). Status `Backlog`; planned 2026-11-16 → 2026-11-17; last edited `2026-11-10T12:56:44.024Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Reset and fault pin states checked; timer boundaries and buffer empty/full behavior match specification; asynchronous paths and synchronization latency documented.

### Dated milestones and existing commits

- **2026-11-10:** Pin/timer/buffer/crossing analysis drafted; GAP-5 ena tied-off deviation identified.
  - Existing commit `e5c60797061775ac2e5080e2265166cfc194cc77` — `2026-11-10T19:56:17+07:00` — Draft G3.04 pin/timer/buffer/crossing analysis: pin fault-state contract, timer/buffer boundaries, crossing inventory; new GAP-5 (ena tied off) [skip ci]
  - Sources: [`docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md`](../../../docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md); [`docs/work-log.md:1376`](../../../docs/work-log.md) (line 1376).
- **2026-11-12:** Round-1 harness with pin probes/PINSTATE reached 40/40 after timer/buffer expectation fixes; exact chronology is the appended progress/results record, not a new dated commit.
  - Sources: [`docs/g304-results-v1.0-draft.md:sections 3–4`](../../../docs/g304-results-v1.0-draft.md); [`evidence/G3/g304-2026-11-12/PROGRESS.md`](../../G3/g304-2026-11-12/PROGRESS.md).
- **2026-11-13:** Broken round-2 embedded probe check created spurious fault-boundary failures (preserved pins 5/9 run); incomplete f-* migration discarded. Reverted to round-1, kept incident record. p08 case expectation corrected from OE=0F/raw=FF to OE=FF/raw=0F after decoding image.
  - Sources: [`evidence/G3/g304-2026-11-12/harness-incident-2026-11-13/`](../../G3/g304-2026-11-12/harness-incident-2026-11-13); [`docs/g304-results-v1.0-draft.md`](../../../docs/g304-results-v1.0-draft.md).
- **2026-11-14:** Closed canonical 40/40: pins 9, timer 15, gate 3, buffer 13; crossing inventory committed. Manifest refreshed after progress append, 330 entries.
  - Existing commit `f887baf957e4f6c7715d58607e3998e28beb5d92` — `2026-11-14T07:01:00+07:00` — G3.04 closed: 40/40 pin/timer/gate/buffer cases on round-1 harness; harness-incident revert + p08 spec fix; crossing inventory (none internal); results + manifest
  - Existing commit `8796188cc805683d22159d457eafd6b3d8d89f80` — `2026-11-14T10:44:35+07:00` — g304: refresh manifest.sha256 for PROGRESS.md append (330/330 sha256sum -c OK); add final close-out progress line
  - Sources: [`docs/work-log.md:1683`](../../../docs/work-log.md) (line 1683); [`docs/g304-results-v1.0-draft.md`](../../../docs/g304-results-v1.0-draft.md).

### Evidence, status and limitations

- **saved simulation results:** Canonical four summaries and direct verdicts agree: 40/40 saved passes. Failed round-2 5/9 summary retained only under incident path.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/canonical-summary-checks.json`](sources-g3/canonical-summary-checks.json); [`evidence/G3/g304-2026-11-12/harness-incident-2026-11-13/`](../../G3/g304-2026-11-12/harness-incident-2026-11-13).
- **current hash audit:** 330/330 manifest entries match; none missing.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json).
- **documented crossing inventory:** Core is a single clock domain with no internal CDC; observed_pins is combinational in the core. External input/reset/ena conditioning belongs to integration; this is not pad characterization.
  - Sources: [`evidence/G3/g304-2026-11-12/crossing-inventory.md`](../../G3/g304-2026-11-12/crossing-inventory.md).
- Limitation: 40 tests are core/harness unit results, not a fresh external nibble-host or on-pad campaign.
- Limitation: Stage review says GAP-5 resolved, but G3.04 results themselves document external integration ownership. Actual later ena abort/re-entry evidence is G3.05 S9.
- Limitation: Draft filename and promotion language are historical; a parent/self-review close is not independent human sign-off.
- Limitation: Discarded f-* 36-case migration and failed round-2 evidence must not be mistaken for the canonical suite or erased.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md`](../../../docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md)
- [`docs/g304-results-v1.0-draft.md`](../../../docs/g304-results-v1.0-draft.md)
- [`evidence/G3/g304-2026-11-12/`](../../G3/g304-2026-11-12)
- [`evidence/G3/g304-2026-11-12/crossing-inventory.md`](../../G3/g304-2026-11-12/crossing-inventory.md)
- [`evidence/G3/g304-2026-11-12/harness-incident-2026-11-13/`](../../G3/g304-2026-11-12/harness-incident-2026-11-13)
- [`evidence/G3/g304-2026-11-12/manifest.sha256`](../../G3/g304-2026-11-12/manifest.sha256)

### Next / blocked

- Keep canonical/incident distinction in publication; link later G3.05 S9 for ena.
- Live Backlog/preparation card lags result history. Owner sync is separate from engineering review.

## G3.05 — Integrate reset-load-run UART transmission

**Notion:** [3f8c71b6-0183-814f-a451-e45453100a52](https://app.notion.com/p/3f8c71b60183814fa451e45453100a52?pvs=204). Status `Backlog`; planned 2026-11-18 → 2026-11-20; last edited `2026-11-16T16:11:08.924Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Reset-load-commit-start-execute-status works via external interface; checker verifies framing and timing; no testbench backdoor memory initialization is used for this acceptance test.

### Dated milestones and existing commits

- **2026-11-10:** S1–S10 end-to-end plan drafted, explicit no-backdoor acceptance and independent wire/timing checker.
  - Existing commit `45a0a3aa7421ea228505910982e3441d0def320a` — `2026-11-10T20:31:49+07:00` — Draft G3.05 end-to-end test plan (S1..S10, no-backdoor, UART framing/timing checker) + work log [skip ci]
  - Sources: [`docs/g305-end-to-end-test-plan-v0.1-draft.md`](../../../docs/g305-end-to-end-test-plan-v0.1-draft.md); [`docs/work-log.md:1430`](../../../docs/work-log.md) (line 1430).
- **2026-11-15:** Initial B15 probe found P1 uart-max16 empty TX list, P2 zero BEGIN pin policy, P3 invalid CRC on READ_RX rejection. Preserved and corrected stimulus/checker scope; B16 fix belongs to G3.03.
  - Existing commit `a02d9177531a11156d9b245a3abbb03dd8d13a60` — `2026-11-16T10:48:53+07:00` — G3.06 checkpoint: integrated 8x4 PnR (0 DRC/LVS, STA closed all corners, 69.1% util) with corrective decisions CD-1/CD-2; G3.03 B15 constant CRC loop bound (19/19 re-verified); P3 probe: READ_RX rejection responses carry zeroed CRC (fix pending)
  - Sources: [`docs/work-log.md:1747`](../../../docs/work-log.md) (line 1747); [`evidence/G3/g305-end-to-end-2026-11-15/report.md:section 7`](../../G3/g305-end-to-end-2026-11-15/report.md); [`evidence/G3/g305-end-to-end-2026-11-15/PROGRESS.md`](../../G3/g305-end-to-end-2026-11-15/PROGRESS.md).
- **2026-11-16:** Re-froze B16 and closed 10/10 S1–S10, 171 CRC-checked frames. Parent re-run, no-backdoor scan, hash checks and independent UART VCD decode recorded. S2 chipsim managed-Icarus corroboration completed clean.
  - Existing commit `ba572ee4c32a32384bdc07397a6ff5f9607c6fe3` — `2026-11-16T12:54:52+07:00` — G3.03 B16: READ_RX rejection responses carry valid CRC (G1.03 fix found by G3.05 probe); suite now 20/20 incl. p01rx-reject; G3.06 checkpoint note: B16 post-dates phys-01 run (one-condition change, results stand)
  - Existing commit `eb3e4fcf9492401766c35f20c847f92b108006cf` — `2026-11-16T23:10:13+07:00` — G3.05 CLOSED: 10/10 end-to-end scenarios PASS on B16 DUT (171 frames, all CRC-checked, budgets met); parent-verified (manifest 100/100, independent re-run, RTL hash identity, no-backdoor scan, independent VCD UART decode 16/16) + chipsim corroboration (S2 on managed Icarus 12.0, job completed clean, VCD decode 16/16); work-log + .gitignore (G3.05 vvp)
  - Sources: [`docs/work-log.md:1787`](../../../docs/work-log.md) (line 1787); [`evidence/G3/g305-end-to-end-2026-11-15/report.md:sections 1–10`](../../G3/g305-end-to-end-2026-11-15/report.md); [`evidence/G3/g305-end-to-end-2026-11-15/chipsim-corroboration/result.json`](../../G3/g305-end-to-end-2026-11-15/chipsim-corroboration/result.json).

### Evidence, status and limitations

- **saved simulation results:** 10/10 saved verdicts pass; frames sum to 171. S2/S6/S7 independently decode 16-byte pin0 sequence; S8 reports no partial UART byte on TX-empty. Reset-mid-run, ena deassert and 65536-tick timeout have scenario evidence. Not re-run in this audit.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-verdict-audit.json`](sources-g3/current-verdict-audit.json); [`evidence/G3/g305-end-to-end-2026-11-15/report.md`](../../G3/g305-end-to-end-2026-11-15/report.md).
- **current hash audit:** 100/100 historical manifest entries match; host hash matches current B16.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json).
- **saved chip sim result:** S2 candidate 4a8c10a0-0262-4001-a61b-3b74dcb25fde job 1310fdd1-46b8-4320-a9bd-eeb5e88c1b1f completed, simulation.ok true, per saved result; parent recorded 24 frames/16 decoded bytes. This audit did not re-fetch live ChipSim job.
  - Sources: [`evidence/G3/g305-end-to-end-2026-11-15/chipsim-corroboration/result.json`](../../G3/g305-end-to-end-2026-11-15/chipsim-corroboration/result.json); [`evidence/G3/g305-end-to-end-2026-11-15/report.md:section 10`](../../G3/g305-end-to-end-2026-11-15/report.md).
- Limitation: Simulation at 20 MHz internal clock only; no real board/pad/silicon measurements or full general-protocol coverage. UART wire order is C128 MSB-first, 174-tick grid, not a claim of standard LSB-first UART compliance.
- Limitation: Report sections 1–9 say no chipsim (worker constraint); appended section 10 is later parent corroboration. Preserve chronology rather than treat as simultaneous contradictory execution.
- Limitation: STAT run_ticks is lossy (bits 0–4/8–12/16–20); exact 29113-tick result comes from the full terminal output tap, not faithful STATUS wire transmission. Other STATUS fields and UART wire decode are separately checked.
- Limitation: No-backdoor is a recorded static scan plus port-only loading evidence; it is not formal proof. Parent cross-check is independent of worker but still agent self-review.
- Limitation: Frozen copies may be B16 in current directories, but that does not change G3.06 run inputs from B15 to B16.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g305-end-to-end-test-plan-v0.1-draft.md`](../../../docs/g305-end-to-end-test-plan-v0.1-draft.md)
- [`evidence/G3/g305-end-to-end-2026-11-15/report.md`](../../G3/g305-end-to-end-2026-11-15/report.md)
- [`evidence/G3/g305-end-to-end-2026-11-15/out/`](../../G3/g305-end-to-end-2026-11-15/out)
- [`evidence/G3/g305-end-to-end-2026-11-15/scenarios/`](../../G3/g305-end-to-end-2026-11-15/scenarios)
- [`evidence/G3/g305-end-to-end-2026-11-15/tb/`](../../G3/g305-end-to-end-2026-11-15/tb)
- [`evidence/G3/g305-end-to-end-2026-11-15/rtl/`](../../G3/g305-end-to-end-2026-11-15/rtl)
- [`evidence/G3/g305-end-to-end-2026-11-15/chipsim-corroboration/`](../../G3/g305-end-to-end-2026-11-15/chipsim-corroboration)
- [`evidence/G3/g305-end-to-end-2026-11-15/manifest.sha256`](../../G3/g305-end-to-end-2026-11-15/manifest.sha256)

### Next / blocked

- Keep wire checks, terminal taps and STATUS payload claims distinct; preserve lossy tick-field limitation for owner review.
- Live card has completion narrative but remains Backlog; owner G3 gate/CD acceptance not demonstrated.

## G3.06 — Run integrated implementation checkpoint

**Notion:** [3f8c71b6-0183-81e3-b539-dc8eeaf7fba5](https://app.notion.com/p/3f8c71b6018381e3b539dc8eeaf7fba5?pvs=204). Status `Backlog`; planned 2026-11-21 → 2026-11-21; last edited `2026-11-16T06:07:03.783Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Complete design remains within the qualified allocation and clock assumptions, or a documented corrective decision reopens architecture; no unsupported area/clock claim.

### Dated milestones and existing commits

- **2026-11-10:** Integrated checkpoint plan drafted with 40% provisional utilization and zero-slew subcriteria; corrective-decision path required recorded review.
  - Existing commit `c4e293042f351fab1cf5f19b0670435f7ddd8894` — `2026-11-10T21:18:36+07:00` — Draft G3.06 integrated checkpoint plan and G3.07 stage review checklist (pre-gate) [skip ci]
  - Sources: [`docs/g306-integrated-checkpoint-plan-v0.1-draft.md`](../../../docs/g306-integrated-checkpoint-plan-v0.1-draft.md); [`docs/work-log.md:1518`](../../../docs/work-log.md) (line 1518).
- **2026-11-15:** First synthesis failed at Yosys.JsonHeader due nonconstant CRC loop bound. B15 constant bound with byte gating unblocked flow; original loader suite re-verified 19/19.
  - Existing commit `a02d9177531a11156d9b245a3abbb03dd8d13a60` — `2026-11-16T10:48:53+07:00` — G3.06 checkpoint: integrated 8x4 PnR (0 DRC/LVS, STA closed all corners, 69.1% util) with corrective decisions CD-1/CD-2; G3.03 B15 constant CRC loop bound (19/19 re-verified); P3 probe: READ_RX rejection responses carry zeroed CRC (fix pending)
  - Sources: [`evidence/G3/g306-integrated-checkpoint-2026-11-15/PROGRESS.md`](../../G3/g306-integrated-checkpoint-2026-11-15/PROGRESS.md); [`evidence/G3/g303-2026-11-12/PROGRESS.md`](../../G3/g303-2026-11-12/PROGRESS.md).
- **2026-11-15:** B15 phys-01 completed 72 steps with DRC/LVS/antenna/PDN zero; setup/hold/cap closed across 3 corners. 69.1% utilization and 7 slow-corner slew violate two original subcriteria; CD-1/CD-2 recorded, routed for owner sign-off.
  - Existing commit `a02d9177531a11156d9b245a3abbb03dd8d13a60` — `2026-11-16T10:48:53+07:00` — G3.06 checkpoint: integrated 8x4 PnR (0 DRC/LVS, STA closed all corners, 69.1% util) with corrective decisions CD-1/CD-2; G3.03 B15 constant CRC loop bound (19/19 re-verified); P3 probe: READ_RX rejection responses carry zeroed CRC (fix pending)
  - Date note: Run/report date Nov 15; commit author timestamp Nov 16 +07:00.
  - Sources: [`evidence/G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md`](../../G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md); [`docs/work-log.md:1747`](../../../docs/work-log.md) (line 1747).
- **2026-11-16:** B16 post-dates physical run; checkpoint note retained, no B16 physical rerun evidenced. Later stage review carries B16 as implementation revision and B15 physical limitation.
  - Existing commit `ba572ee4c32a32384bdc07397a6ff5f9607c6fe3` — `2026-11-16T12:54:52+07:00` — G3.03 B16: READ_RX rejection responses carry valid CRC (G1.03 fix found by G3.05 probe); suite now 20/20 incl. p01rx-reject; G3.06 checkpoint note: B16 post-dates phys-01 run (one-condition change, results stand)
  - Existing commit `c48521a633ed8db9c6950442ef6d7257d3c1158e` — `2026-11-16T23:20:39+07:00` — G3.07 stage review record v1.0: G3 stage review PASS (self-review, recorded limitation) — checklist G3.01 176/176, G3.02 36/36, G3.03 20/20 (B16 note), G3.04 40/40, G3.05 10/10, G3.06 met with CD-1/CD-2; four separate status reports (hardware/software/verification/physical); B16 implementation revision + interface compatibility record; limitations register (9) + required changes (CD sign-off, RSK/ADR state, G4 prerequisites)
  - Sources: [`docs/g307-stage-review-record-v1.0.md:sections 6, 9`](../../../docs/g307-stage-review-record-v1.0.md); [`evidence/G3/g306-integrated-checkpoint-2026-11-15/input-manifest.json`](../../G3/g306-integrated-checkpoint-2026-11-15/input-manifest.json).

### Evidence, status and limitations

- **saved physical results:** 72/72 reports: 0 flow errors, route+Magic DRC 0, LVS 0; setup WNS +27.7597/+18.9006/+3.6222 ns (fast/typ/slow), hold +0.1451/+0.4570/+1.0224 ns, zero setup/hold/cap; 7 slew violations at slow. 54,534 stdcells / 835,306 um² = 69.1% core, 8.42 mW tool-estimate.
  - Sources: [`evidence/G3/g306-integrated-checkpoint-2026-11-15/reports/sta-postpnr-summary.rpt`](../../G3/g306-integrated-checkpoint-2026-11-15/reports/sta-postpnr-summary.rpt); [`evidence/G3/g306-integrated-checkpoint-2026-11-15/reports/metrics.json`](../../G3/g306-integrated-checkpoint-2026-11-15/reports/metrics.json); [`evidence/G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md`](../../G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md).
- **current input identity:** Actual physical project src/g303_nibble_host.sv still SHA e54ec5370eb3bbd0a41658266a5a4b3be4809922df8de0f848666033907a8c46 (B15), matching frozen input-manifest. B16 SHA 08699ef5... is not the run input. Physical directory exists; full 2.8 GB run contents not revalidated.
  - Sources: [`/home/dev/protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128/src/g303_nibble_host.sv`](../../../../protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128/src/g303_nibble_host.sv); [`evidence/G3/g306-integrated-checkpoint-2026-11-15/input-manifest.json`](../../G3/g306-integrated-checkpoint-2026-11-15/input-manifest.json); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/physical-run-host-B15.sv`](sources-g3/physical-run-host-B15.sv).
- **current hash audit:** 11/11 report manifest entries match; none missing.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json).
- Limitation: Synthesized/routed screening evidence on B15 only. 49.995 ns / 20,002,000 Hz screening is not a silicon or final 50 ns release signoff.
- Limitation: Original 40% and zero-slew subcriteria are NOT met. Recorded corrective decisions are not owner-approved acceptance in fetched sources.
- Limitation: Formal card dependency G3.05; actual physical run/report predates G3.05 closure and B16. This chronology is exposed, not inferred as compliant dependency ordering.
- Limitation: Stage-review shorthand that current frozen copies are B16/hash-identical does not alter B15 run provenance. No area/timing equivalence of B16 is established by the one-condition-change rationale.
- Limitation: Full run directory is local-only outside active repo; reports/hashes are local evidence snapshots, not a full committed GDS artifact bundle.

### Recorded corrective decisions — not owner sign-off

- **CD-1:** Retire provisional 40% objective; binding criterion is DRC-clean converged 8x4 allocation fit, met. Record 69.1% integrated baseline. ADR-001/ADR-003 not reopened; no allocation/architecture change.
  - Owner: not_evidenced; live G3.06/stage/project pages still request sign-off.
  - Boundary: Plan originally framed corrective path as reopening architecture; actual record uses objective retirement without reopening. Audit reports the difference, does not approve the waiver.
- **CD-2:** Accept 7 nom_slow max-slew violations with note; G4 physical-optimization target; no constraint relaxation.
  - Owner: not_evidenced; live pages request sign-off.
  - Boundary: Not zero-slew/complete physical signoff; no silicon-speed claim.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g306-integrated-checkpoint-plan-v0.1-draft.md`](../../../docs/g306-integrated-checkpoint-plan-v0.1-draft.md)
- [`evidence/G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md`](../../G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md)
- [`evidence/G3/g306-integrated-checkpoint-2026-11-15/input-manifest.json`](../../G3/g306-integrated-checkpoint-2026-11-15/input-manifest.json)
- [`evidence/G3/g306-integrated-checkpoint-2026-11-15/reports/`](../../G3/g306-integrated-checkpoint-2026-11-15/reports)
- [`evidence/G3/g306-integrated-checkpoint-2026-11-15/manifest.sha256`](../../G3/g306-integrated-checkpoint-2026-11-15/manifest.sha256)
- [`/home/dev/protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128/runs/phys-01`](../../../../protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128/runs/phys-01)

### Next / blocked

- Owner must decide CD-1/CD-2 and G3 gate; no acceptance is created by publication.
- Future separately authorized physical work: slew reduction and matching-revision B16 checkpoint; historical report calls B16 rerun optional hygiene, not proof already done.
- No constraints/area objective changed by this audit. Recorded historical CD-1 retired 40%; CD-2 did not relax constraints.

## G3.07 — Review the programmable implementation

**Notion:** [3f8c71b6-0183-81b4-b7e8-f60fd585a136](https://app.notion.com/p/3f8c71b6018381b4b7e8f60fd585a136?pvs=204). Status `Backlog`; planned 2026-11-22 → 2026-11-22; last edited `2026-11-16T16:21:29.745Z`. These properties are not actual execution/acceptance.

**Card acceptance criterion:** Stage checklist reviewed; hardware, software, verification and physical status reported separately; known limitations and required changes recorded.

### Dated milestones and existing commits

- **2026-11-10:** Stage-review checklist drafted with per-WP acceptance rows and separate hardware/software/verification/physical reports plus limitations and changes.
  - Existing commit `c4e293042f351fab1cf5f19b0670435f7ddd8894` — `2026-11-10T21:18:36+07:00` — Draft G3.06 integrated checkpoint plan and G3.07 stage review checklist (pre-gate) [skip ci]
  - Sources: [`docs/g307-stage-review-checklist-v0.1-draft.md`](../../../docs/g307-stage-review-checklist-v0.1-draft.md); [`docs/work-log.md:1518`](../../../docs/work-log.md) (line 1518).
- **2026-11-16:** Stage review record v1.0 executed: PASS with self-review limitation, B16 implementation/interface record and CD-1/CD-2. Recommendation is owner acceptance; gate/property change remains owner action.
  - Existing commit `c48521a633ed8db9c6950442ef6d7257d3c1158e` — `2026-11-16T23:20:39+07:00` — G3.07 stage review record v1.0: G3 stage review PASS (self-review, recorded limitation) — checklist G3.01 176/176, G3.02 36/36, G3.03 20/20 (B16 note), G3.04 40/40, G3.05 10/10, G3.06 met with CD-1/CD-2; four separate status reports (hardware/software/verification/physical); B16 implementation revision + interface compatibility record; limitations register (9) + required changes (CD sign-off, RSK/ADR state, G4 prerequisites)
  - Sources: [`docs/g307-stage-review-record-v1.0.md`](../../../docs/g307-stage-review-record-v1.0.md); [`docs/work-log.md:1823`](../../../docs/work-log.md) (line 1823).
- **2026-11-17:** Documentation-only retrospective audits live G3 State Planned/all WPs Backlog, saved test results, manifest gaps, B15 vs B16 and pending owner decisions. No new acceptance or test rerun.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/g3-history.md`](g3-history.md); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/g3-history.json`](g3-history.json).

### Evidence, status and limitations

- **review artifact:** Record exists with 6 prior-WP checklist rows, four separate status reports, B16 revision/interface compatibility, 9 known limitations and required changes. Disposition is an agent self-review PASS/recommendation, not independent human certification.
  - Sources: [`docs/g307-stage-review-record-v1.0.md`](../../../docs/g307-stage-review-record-v1.0.md).
- **live tracker read:** G3 stage State Planned; G3.01–G3.07 Status Backlog; all Evidence properties empty. Later content says COMPLETE/PASS but requests owner acceptance, CD sign-off and UI sync. G3.02–04 individual cards remain preparation-only.
  - Sources: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-capture-index.json`](sources-g3/notion-capture-index.json); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-stage-content.md`](sources-g3/notion-stage-content.md); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-g307-content.md`](sources-g3/notion-g307-content.md); [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-local-protocol-asic-content.md`](sources-g3/notion-local-protocol-asic-content.md).
- Limitation: Reviewer is dev agent/Prime Agent self-review with separately authored checkers and toolchain cross-checks; explicitly not independent human approval. RSK-009 human-review concern is a historical standing item.
- Limitation: Record’s all-claims/current-hash shorthand is limited by present G3.01 missing traces/stale matrix hash, G3.03 stale close manifest/headline, and B15 physical run. This audit appends these findings, does not rewrite the review.
- Limitation: No current owner G3 gate acceptance or CD-1/CD-2 sign-off found in fetched live stage/WP/project sources. Do not infer acceptance from later G4 engineering work.
- Limitation: ADR-001/002/003 Proposed in Notion review notes versus repo accepted/G2 owner acceptance is property synchronization/history, not a fresh rejected architecture. This audit did not fetch all ADR/risk pages and does not assert current risk register counts.

**Owner acceptance:** Backlog property is stale; narrative completion/self-review is not owner acceptance. G3 gate acceptance and CD-1/CD-2 sign-off remain requested in live stage/project pages.

### Artifact links

- [`docs/g307-stage-review-checklist-v0.1-draft.md`](../../../docs/g307-stage-review-checklist-v0.1-draft.md)
- [`docs/g307-stage-review-record-v1.0.md`](../../../docs/g307-stage-review-record-v1.0.md)
- [`docs/work-log.md:1823`](../../../docs/work-log.md) (line 1823)
- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-stage-content.md`](sources-g3/notion-stage-content.md)
- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-g307-content.md`](sources-g3/notion-g307-content.md)

### Next / blocked

- Parent publishes append-only G3 history; owner decides gate/CD acceptance and record-property sync.
- No engineering work is authorized by this report; current G4 work/limits belong to the separate G4 audit.
- Preserve all prior reports, failed attempts, historical counts and source response snapshots.

## Source bundle and assumptions

- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/notion-capture-index.json`](sources-g3/notion-capture-index.json) — page IDs/URLs, live fetch paths and page-edit metadata.
- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/source-snapshots-index.json`](sources-g3/source-snapshots-index.json) — exact source paths, copied small-source paths, SHA-256 and byte sizes.
- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-manifest-audit.json`](sources-g3/current-manifest-audit.json) — every inspected historical manifest entry and present byte/missing/mismatch state.
- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/current-verdict-audit.json`](sources-g3/current-verdict-audit.json) and [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/canonical-summary-checks.json`](sources-g3/canonical-summary-checks.json) — saved-result checks, with canonical-summary boundaries.
- [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/sources-g3/git-log-readonly.tsv`](sources-g3/git-log-readonly.tsv) — read-only existing-commit log. Targeted B15/B16 and matrix diffs are saved alongside it.
- Raw live Notion responses and extracted page contents are in `sources-g3/notion-*-response.*` / `*-content.md`; small source snapshots are under `sources-g3/local/`. Full physical run contents are not copied into this report bundle.
- **Assumptions:** saved results describe their historical execution only; planned dates and stale UI fields do not establish actual status; current matching hashes do not prove test correctness. Report/activity dates and commit author dates remain distinct.
- **Constants changed by this audit:** none. Historical B15 loop-bound change, B16 CRC gate change and CD-1 objective retirement are reported, not performed.
- Machine-readable companion: [`/home/dev/protocol-emulator-asic-qwen/evidence/tracking/g1-to-g4-history-2026-11-17/g3-history.json`](g3-history.json).
