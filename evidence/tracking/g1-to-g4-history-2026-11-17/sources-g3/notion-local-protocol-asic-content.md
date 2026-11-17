Here is the result of "fetch" for the Page with URL https://app.notion.com/p/414c71b6018381ec95fed62c927da809 as of 2026-11-17T10:07:57.343Z:
<page url="https://app.notion.com/p/414c71b6018381ec95fed62c927da809">
<ancestor-path></ancestor-path>
<properties>
{"title":"local-protocol-asic"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>G2 gate ACCEPTED (2026-11-10 \~15:55Z, owner in session)</b> — baseline confirmed: C128 / 20 MHz / 256 B FF image store / 16 B+16 B FF buffers / no SRAM / 8x4 tiles. ADR-001/002/003 accepted (repo + Notion notes; ADR record property moves left to owner UI). Record items done: info.yaml 8x4, cmos5l branch deleted, work repo pushed 6293e0c..7c7e199; G2.05 repo local-only. Owner asked to drive completion through G7. G3.01 (operation test suite on the C128 baseline) is now executing; G3.02/03/04 follow in parallel per the official dependency graph.

<b>Update (2026-11-10 \~14:20Z)</b>: G3.06 (integrated checkpoint plan) and G3.07 (stage review checklist) pre-gate drafts committed (c4e2930) — all seven G3 WPs now have committed prep docs. G3.06: LibreLane 8x4 STAPrePNR at 49.995 ns screening (20,002,000 Hz), 50 ns release claim; pass = zero DRC + utilization within the provisional 40% objective (C128-only baseline 34.6%) + clean post-route STA all corners + every figure traced to a run artifact + delta vs G2.05; failure is acceptable only with a documented corrective decision reopening ADR-001/003 (no silent waiver). G3.07: per-WP acceptance checklist, four separate status reports (hardware/software/verification/physical), standing known-limitations register, required-changes record; gate state change stays owner action.

<b>Update (2026-11-10 \~14:05Z)</b>: ADR-002 (baseline protocol operating cases) and ADR-003 (memory, clock and tile configuration) are now drafted in the work repo (docs/adr/[ADR-002.md](http://ADR-002.md), docs/adr/[ADR-003.md](http://ADR-003.md), D03 9-field format, commit fb68554) — the two remaining Proposed decision records. Both are DRAFT pending owner review; the acceptance runbook gains a step to finalize them right after gate acceptance (before G3.01). ADR-002 baselines the G2.04 verified case (UART 115200 TX+RX at the 174-tick bit period, SPI0/SPI3 1 MHz within CSn, I2C 100k/400k, 16-byte transfers, 3 extended I2C behaviors; on-pad strict-rate cases rejected per REQ-020/RSK-004). ADR-003 fixes 256B FF image + 16B/16B buffers (no SRAM), 20 MHz (49.995 ns screening; C128 post-route setup WNS +15.58/+26.43/+32.66, zero violations all corners), 8x4 tile (34.6% core utilization \< 40% objective).

<b>Update (2026-11-10 \~13:55Z)</b>: the G2 gate-delay schedule risk from section 4 is now recorded in the Risks Decisions and Changes register as <b>RSK-012 — G2 gate delay compresses the G3 schedule</b> (Status Open, Severity High, Review by 2026-11-11): <mention url="https://app.notion.com/p/414c71b6018381389239f2c8905ef147">RSK-012 — G2 gate delay compresses the G3 schedule</mention>. Register state: 12 risks (RSK-001..012) + 3 ADRs (ADR-001..003, all Proposed).

Dedicated documentation page for the local project (work repo /home/dev/protocol-emulator-asic). Single source of truth for the documented state of the Jane Street protocol-emulator ASIC build. Updated 2026-11-10 (\~13:45Z). Governance: Notion = decision authority, Git = artifact authority. Evidence maturity: Proposed -> Modeled -> Simulated -> Synthesized -> Routed -> Silicon-validated.

## 1. Project

Jane Street protocol-emulator ASIC challenge: a reprogrammable protocol-emulator ASIC on TinyTapeout (ihp-sg13cmos5l PDK, 8x4 tiles, 20 MHz nominal clock; rules confirmed 8x4 on 2026-11-09). Initial protocols: UART, SPI, I2C; extensible to further protocols.

Repositories:

- Work repo (artifact authority): /home/dev/protocol-emulator-asic, origin [https://github.com/muchmirul/protocol-emulator-asic.git](https://github.com/muchmirul/protocol-emulator-asic.git), main is ahead of origin/main and NOT pushed (commit range 4272f9d..45a0a3a at writing).
- G2.05 experiment repo: /home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110 (commits 494ed1e + 521dc01; NO remote configured).
- /home/dev/protocol-emulator-asic-experiment-qwen: earlier experiment repo, NOT to be reused without owner review.

## 2. Stage state (2026-11-10)

- G0: approved 2026-10-16.
- G1: approved 2026-10-16 (G1.01-G1.06; contracts docs/[interfaces.md](http://interfaces.md) rev 0.1 and docs/[reset-recovery.md](http://reset-recovery.md)).
- G2: BLOCKED — owner gate decision pending (planned finish 2026-11-08, now past). Gate package COMPLETE and audited; all agent-side work done.
- G3: Planned 2026-11-09 -> 2026-11-22. Pre-gate preparation COMPLETE for all 7 work packages; start gated on G2 acceptance.
- G4: Planned 2026-11-23 -> 2026-12-06. G5-G7 planned.

## 3. G2 gate package and owner decisions

Provisional architecture baseline (selected candidate C128): 128-bit descriptor engine; 20 MHz (20,002,000 Hz) clock; 256 B FF image store; 16 B TX / 16 B RX FF buffers; no SRAM; 8x4 tiles.

Evidence chain (all in work repo evidence/G2/):

- G2.02 A32: UART TX/RX, SPI0/SPI3, I2C 100k/400k all PASS.
- G2.03 B64: UART TX, SPI0/SPI3, I2C PASS; UART RX 115200 open (inter-byte drift, 12-14 of 16 bytes) -> rejected.
- G2.04 C128: 6/6 baseline + 3 extended I2C probes PASS.
- G2.05: 3/3 adapter sims PASS, 3/3 synthesized at 8x4, C128 full PnR closed (zero DRC, 418,112 um\^2, clean STA, Magic DRC 0); committed-state replay 3/3 exact tick reproduction.
- G2.06: REQ-023 measured comparison -> C128 selected (A32 rejected: SPI 28 ticks/bit minimum = 714,286 baud, -28.57%; B64 rejected: UART RX incomplete + slow-corner violations; C128 +10% area vs A32, +8.0% vs B64 per corrected erratum).
- G2.07: architecture spec v1.0-draft (bit-verified vs RTL), operation/config contract v1.0-draft, hash manifest, review record (agent self-review, G0 precedent).
- Audits: gate brief verified line-by-line (commit 03658dc; 4 consistency defects fixed), G2.06/G2.07 hash manifests fully re-verified, corpus cross-reference + mechanical QA clean.

Owner decision list (4 items):

1. Accept the G2 gate with the provisional baseline above.
2. Approve ADR-001 (Notion record 3f8c71b6-0183-81e5bb77c37f668f7eac currently "NOT SELECTED").
3. Record items: info.yaml tiles 6x4 -> 8x4; delete obsolete local cmos5l branch; push approval — work repo main 4272f9d..45a0a3a, and G2.05 experiment repo (no remote: owner supplies URL or approves local-only retention).
4. Sync G2 WP Status properties in Notion.

On acceptance: execute docs/[g2-acceptance-runbook-v0.1-draft.md](http://g2-acceptance-runbook-v0.1-draft.md) (deterministic post-acceptance sequence; in repo, survives context compaction).

## 4. G3 preparation (all 7 WPs complete)

Official schedule: G3.01 11-09->11; G3.02 11-12->13; G3.03 11-14->15; G3.04 11-16->17; G3.05 11-18->20; G3.06 11-21; G3.07 11-22. Dependencies: G3.01 \<- G2.07; G3.02/03/04 \<- G3.01 (parallelizable); G3.05 \<- G3.02/03/04; G3.06 \<- G3.05; G3.07 \<- G3.05/06.

- G3.01 operation test matrix: docs/[g301-operation-test-matrix-v0.1-draft.md](http://g301-operation-test-matrix-v0.1-draft.md) (28 ops, legal/boundary/invalid, row legality, control flow, timers/due/limit/gate, data-path boundaries, pins/policy, host transitions, simultaneous effects).
- G3.02 reset analysis: docs/[g302-reset-analysis-v0.1-draft.md](http://g302-reset-analysis-v0.1-draft.md) (clear\_execution semantics verified vs G1.06; GAP-1..5 register).
- G3.03 host-protocol analysis: docs/[g303-host-protocol-analysis-v0.1-draft.md](http://g303-host-protocol-analysis-v0.1-draft.md) (G1.03 contract: nibble host path, CRC16 check 0x29B1, 9 opcodes, 16 status codes, 16/256/512-cycle response budgets, START key C3 3C + START\_PENDING, host-gap 65536; G2.05 -> G1.03 command mapping; core-side support confirmed).
- G3.04 pin/timer/buffer/crossing analysis: docs/[g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md](http://g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md) (pin reset/fault contract verified; timer boundaries; buffer empty/full; crossing inventory: observed\_pins combinational in core, G1.01 conditioner 2-stage + 3-sample 750.02 ns at integration level; new GAP-5 ena).
- G3.05 end-to-end test plan: docs/[g305-end-to-end-test-plan-v0.1-draft.md](http://g305-end-to-end-test-plan-v0.1-draft.md) (scenarios S1..S10: reset+DISCOVER, golden load-commit-start-execute-status with 16-byte UART transmission and framing/timing checker, BAD\_CRC, incomplete-image start, bad START key, BUSY\_RUN, reset mid-run, fault mid-run, ena deassert, host-gap timeout; no-backdoor acceptance constraint enforced).
- G3.06 physical checkpoint: pattern = G2.05 c128 full PnR (LibreLane 8x4, ihp-sg13cmos5l, 20,002,000 Hz clock); acceptance allows a documented corrective decision reopening architecture.
- G3.07 stage review: pattern = G2.07 review record (self-review, not human certification — G0 precedent); hardware/software/verification/physical status reported separately.

Schedule risk: G2 is past its planned finish (11-08). Gate acceptance on 11-10 preserves the official G3 schedule (G3.01 compressed to \~1 day; G3.02-04 run parallel). Each further day of gate delay puts G3.05 -> G3.07 (11-18 -> 11-22) at risk.

## 5. Verified technical invariants (from RTL, C128)

- Host load sequence: begin\_load -> image\_we\[N\] -> tx\_we\[16\] (TX writes while loading=1) -> seal -> arm -> start.
- Fault model: final reason = minimum hex code among active conditions: 0x03 abort (begin\_load/STOP), 0x10 watchdog (>= 2,000,000 ticks), 0x11/0x12 WAIT/limit/gate expiry, 0x13 illegal family (incl. due expiry, phase\_missed, LOOP counter=0, TABS bounds, WAIT without limit), 0x14 boundary, 0x15 policy, 0x16 TX empty, 0x17 RX full, 0x18 programmed.
- WAIT: N=0 = poll (success first true tick); N>0 = N ticks after first true; always requires a valid limit; WAIT with active due -> 0x13.
- LOOP: counter>1 -> alt (loop-back); counter==1 -> next (exit); counter=0 -> 0x13.
- Pin contract: reset releases all pins; RUN entry applies initial config atomically with pre-RUN 0x15 policy check; runtime policy vetoes fail closed before the pad; fault/STOP holds pin registers (diagnostic) but releases outputs (requested\_oe = running ? goe : 0).
- PHASE: P0/P1 alternate; total phases = 2\*(repeat\_minus\_one+1); PHASE retires at END of last phase; gated phase requires WCFG gate\_wait\_limit != 0.
- UART: 174-tick bit period at 50 ns clock = 114,942.5 baud (-0.228% vs 115200).
- SPI0/SPI3: 16 rows each, PHASE rm1=7, byte periods 312/331.
- I2C: SDA via route mode 2 (open-drain; driven=0 holds Low, driven=1 releases); SCL=uio0, SDA=uio1; low-drive/release only, external pull-up; open-drain SDA holds b0 through the ACK cycle; STOP edge = SDA edge while SCL High and SCL stable.
- run\_ticks 21-bit (watchdog 2,000,000 \< 2\^21, no wrap before fire); WAIT stable\_ticks arg\[19:6\] (0..16383).
- Image capacity: g2\_c128 #(.IMAGE\_BYTES(256)); assembler hard cap 16 rows.

G1.03 host contract (normative): dedicated nibble path ui\_in\[0:6\]/uo\_out\[0:7\]; uio\[0:7\] are protocol pins only; framed nibbles (OPCODE/LEN/PAYLOAD/CRC16, init 0xFFFF poly 0x1021 MSB-first, check vector "123456789" -> 0x29B1); 9 opcodes (0x00 DISCOVER, 0x01 STATUS, 0x02 RECOVER, 0x10 BEGIN\_IMAGE, 0x11 WRITE\_IMAGE, 0x12 COMMIT, 0x20 ARM\_DATA, 0x21 START with key C3 3C, 0x22 READ\_RX, 0x7F STOP); 16 status codes (0x00 OK .. 0x0F NO\_DATA); response budgets 16/256/512 cycles; host-gap timeout 65536; run watchdog 2,000,000; short-wait timeout 22,000; DISCOVER constants (wire\_revision=1, TX\_cap=16, RX\_cap=16, max\_frame\_payload=24, nominal\_clock\_hz=20000000). G2.05's byte-strobe adapter (commands 0x01..0x0D, host control on uio\[4:7\]) is an experiment artifact and must be removed in G3.

G1.06 reset/recovery: link-state codes (0x00 RESET/UNSELECTED is a STATE, not an opcode); 2-stage reset release; outputs held released through the first two clock edges; partial RX never presented as complete.

## 6. Integration gap register (G3.02 analysis, section 2)

- GAP-1: async OE release on fault/stop (integration RTL).
- GAP-2: rst\_n does not reach the C128 core (adapter only).
- GAP-3: reset-release sequencing (2-stage + output hold per G1.06).
- GAP-4: host protocol — G1.03 normative; G2.05 multiplexing removed in G3 (corrected 2026-11-10: G1.06 "0x00 RESET/UNSELECTED" is a state code, not an opcode).
- GAP-5: ena (platform selection) tied off in the G2.05 adapter (wire \_unused = &\{ena,1'b0\}) while G1.03 requires outputs released + session invalid when low; fix = combinational uio\_oe &= ena + session invalidation.

## 7. Work-repo documentation index (docs/ + evidence/)

- Gate package: [g2-gate-decision-brief.md](http://g2-gate-decision-brief.md), [change-record.md](http://change-record.md), g2-gate-stage-summary (Notion), evidence/G2/g206-comparison/[comparison.md](http://comparison.md), evidence/G2/g206-comparison/[clock-memory-selection.md](http://clock-memory-selection.md), evidence/G2/g207-baseline-2026-11-10/ ([architecture-spec-v1.0-draft.md](http://architecture-spec-v1.0-draft.md), [operation-config-contract-v1.0-draft.md](http://operation-config-contract-v1.0-draft.md), review record, input-manifest.json), ADR-001 draft, G2.05 [report-synthesis.md](http://report-synthesis.md).
- G3 preparation: [g301-operation-test-matrix-v0.1-draft.md](http://g301-operation-test-matrix-v0.1-draft.md), [g302-reset-analysis-v0.1-draft.md](http://g302-reset-analysis-v0.1-draft.md), [g303-host-protocol-analysis-v0.1-draft.md](http://g303-host-protocol-analysis-v0.1-draft.md), [g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md](http://g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md), [g305-end-to-end-test-plan-v0.1-draft.md](http://g305-end-to-end-test-plan-v0.1-draft.md).
- Runbook: [g2-acceptance-runbook-v0.1-draft.md](http://g2-acceptance-runbook-v0.1-draft.md).
- G1 contracts: [interfaces.md](http://interfaces.md) (G1.03), [reset-recovery.md](http://reset-recovery.md) (G1.06).
- Work log: [work-log.md](http://work-log.md) (append-only).

## 8. Notion page index

- MASTER project map: 3f8c71b6-0183-8101-840c-f744c4af3f58
- G2 stage: 3f8c71b6-0183-8168-98a8-dad3876e1550; G3 stage: 3f8c71b6-0183-815db7fad73fb2be2550
- ADR-001: 3f8c71b6-0183-81e5bb77c37f668f7eac
- G3 WPs: G3.01 3f8c71b6-0183-8141bcf5f2b30d2dd8e8; G3.02 3f8c71b6-0183-8171a5c9f53205b1115a; G3.03 3f8c71b6-0183-81f0a812ccba4beae86e; G3.04 3f8c71b6-0183-8152a8b9f80a05d9e963; G3.05 3f8c71b6-0183-814fa451e45453100a52; G3.06 3f8c71b6-0183-81e3b539dc8eeaf7fba5; G3.07 3f8c71b6-0183-81b4b7e8f60fd585a136
- Collections: stage gates <mention url="collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76" />; work packages <mention url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" />; requirements <mention url="collection://385b540b-80f4-4a42-8866-66e90d32854d" />; risks/decisions/changes 6d60eb11-dc30-417b-9572-08695ea70d.

## 9. Current owner action

Accept the G2 gate (item 3.1), approve ADR-001 (3.2), apply the record items (3.3), sync WP statuses (3.4). After that the runbook executes and G3.01 starts from the committed test matrix. This page is kept current at every milestone.

## 2026-11-12 — G3.01 complete (176/176), G3.02/03/04 starting

- G3.01 closed: all three case families pass in full — F1 scalar ops 60/60,<br />F2 control-flow/timer 53/53, F3 data-path/pin/host 63/63. Lint exit 0.<br />Both section-9 open items resolved (same-tick WAIT/limit fault priority;<br />gate-expiry 0x11/0x12 refinement). Evidence:<br />evidence/G3/g301-2026-11-10/ (894-file SHA-256 manifest); results doc<br />docs/[g301-results-v1.0.md](http://g301-results-v1.0.md); commits ed4ccc5 + d378741.
- G3.01 page updated with the close-out note.
- Next: G3.02 (reset/exception), G3.03 (host-protocol loader), G3.04<br />(pin/timer/buffer crossing) start in parallel from their committed prep<br />analyses. G3.05 (no-backdoor end-to-end), G3.06 (integrated PnR), G3.07<br />(stage review) follow in order.
- Owner UI reminders (agent cannot set record properties): G2 stage State,<br />ADR-001/002/003 states, G2.02-G2.07 WP Status, and now G3.01 WP Status.

## 2026-11-16 — G3 COMPLETE: all 7 WPs closed, stage review PASS (B16 implementation revision carried into G4)

- G3.02 36/36 (6194a09, 6fedb69); G3.03 19/19 → 20/20 after B16 (c7d2609, ba572ee); G3.04 40/40 (f887baf, 8796188); G3.05 10/10, 171 frames, no-backdoor clean, chipsim-corroborated (eb3e4fc); G3.06 integrated 8x4 checkpoint 72/72 — 0 DRC/LVS, STA closed all corners, 69.1% util, MET with corrective decisions CD-1/CD-2 (a02d917); G3.07 stage review record v1.0 — checklist + 4 separate status reports + implementation revision & interface compatibility record + limitations (9) + required changes (c48521a).
- Work repo: /home/dev/protocol-emulator-asic-qwen (session work repo; owner main repo remains reference-only). G3.06 run dir (2.8 GB) local-only in /home/dev/protocol-emulator-asic-g3-physical/.
- Implementation revision B16: g303\_nibble\_[host.sv](http://host.sv) 08699ef5ec52b919… + 5 core files (hashes: docs/[g307-stage-review-record-v1.0.md](http://g307-stage-review-record-v1.0.md) s.7). G1.03 nibble/pin/image-format-v1/toolchain compatibility verified end-to-end.
- G3 stage page + G3.05/G3.06/G3.07 WP pages updated with the records above (2026-11-16 entries).

<b>Current owner action (supersedes section 9 above):</b>

1. Accept the G3 gate — G3 stage State → Passed (review record: docs/[g307-stage-review-record-v1.0.md](http://g307-stage-review-record-v1.0.md); recommendation in its s.11).
2. Sign off CD-1/CD-2 (G3.06 page, 2026-11-16 entry).
3. WP Status → Done: G3.01–G3.07 (plus the G2-era sync still pending).
4. ADR-001/002/003 Proposed → accept (G2.06/G2.07 + G3.07 record evidence); RSK-012 closure consideration (trigger resolved by the 2026-11-10 G2 acceptance).
5. Then G4 entry: prerequisites in the review record s.10 (slew-violation reduction, optional B16 checkpoint re-run, SRAM/pad scoping; no architecture change).

<page url="https://app.notion.com/p/41bc71b6018381559afaf8749d4242bf">
G1 to current G4 — append-only progression report (2026-11-17)
</page>
</content>
</page>