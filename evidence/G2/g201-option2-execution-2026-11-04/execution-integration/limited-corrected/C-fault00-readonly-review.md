# C128 FAULT00 failed attempt — read/hash-only review

Reviewed: 2026-11-04T08:35:17.416844+00:00

**FAILED, not accepted.** Native exit **0**; checker exit **1**; `accepted:false`; **21,902** recorded checker checks and **4 errors**. No command was run by this review.

Attempt: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/C/limited-corrected-c128-fault00-20261104T080953156152Z`

## Current bytes and provenance

- Completed manifest SHA-256: `67d2d7957eeb616535473c5edd1a604cb940931f5297a1586a143dfd9564f6be`; current length **320311 bytes**.
- Separate checker receipt and result bind that same manifest SHA. Producer manifest contains seven producer commands and no appended checker command. The checker result JSON matches its stdout JSON and receipt SHA.
- **Missing receipt field:** `consumed_completed_producer_manifest` contains only `path` and `sha256`, not byte length. `independent-check-start.json` contains no consumed manifest identity or length. No contemporaneous prechecker byte-length receipt was found in the assigned immediate attempt JSON or frozen receipt-writing source. **320311 bytes is a current read-time observation, not a consumption-time length receipt.** No receipt was fabricated or edited.
- Current root authority is `HOLD_AFTER_LIMITED_TEST_FAILURES`, SHA `0787d635411c405107dfabd89fae16106ca1d61f405893ef769ed0cf5ff0ed25`. A/C allowed cases are empty. Archived execution SHA `9663fc3a67f326a4bf20401818d255191006ade051de8ba30a6b36130e55c794` is historical only.
- All seven recorded producer commands match their exact prepared plan, are ordered before the separate checker, and have exit0. Command authorization SHAs match the archived execution snapshot.
- All listed current-byte joins match:379 manifest source entries,440 preparation inventory entries,28 artifact entries,24 produced-file entries,16 command-log entries,57 tool snapshots. Counts include repeated paths across lists, not944 distinct files.
- Corrected C source SHA `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253`; unchanged profile SHA `a142d8cfa1156906905f2350be173c19b4b233cbe710c9f6ff1e59ea448cb085`. Attempt case/checker/program/readiness copies match the published immutable freeze.
- This is raw source, **not official assembly acceptance**: `raw_record_words_hex`, record_bits128, `official_assembler_accepted:false`, `image_mode:manual-raw`. The produced32-byte image equals the frozen manual image. The plan’s `assemble` label invokes `emit_manual_image.py`; filenames do not imply assembly acceptance.

## All four errors

| Error | Exact evidence | Diagnosis from frozen source and recorded evidence |
|---|---|---|
| `RUN cannot extend beyond fixed window running` | Edge1, seq4, settled time25001ps: pre `clear=1,running=x`; post `running=0`. This is the only pre-RUN/tail nonzero-or-unknown RUN sample. | Checker line149 wrongly demands initialized pre-clear RUN before the first synchronous clear commits. DUT lines367–369 reset RUN on the positive edge. This is not an observed RUN overrun. |
| `immediate callback actual resolved wire` | Seq2 at25000ps: `pin_oe=00`, raw `xxxxxxxx`; seq3 at the same timestamp resolves raw `11111111`. | Immediate callback precedes net resolution at the first clear edge. |
| Same | Seq42 at1875000ps: `pin_oe=01`, raw `11111111`; seq43 at the same timestamp resolves raw `11111110`. | Immediate START callback precedes net resolution. |
| Same | Seq65 at2825000ps: `pin_oe=00`, raw `11111110`; seq66 at the same timestamp resolves raw `11111111`. | Immediate terminal-release callback precedes net resolution. |

The three pin errors come from checker lines244–246 requiring each immediate tuple to satisfy a settled resolution equation. The fixture line193 emits on each output/raw change without debounce; the frozen schema explicitly requires this and says seq order is not delta/source-statement causality. These are **trace-checker expectation defects at valid un-debounced fixture callbacks**, not demonstrated steady-state DUT wire faults. Exact simulator event-region causality is an interpretation supported by source and same-time records; VCD alone does not prove delta ordering. The capture is not filtered or repaired, and the frozen failure remains a failure.

## What the captured narrow case shows

-77 paired edges and12 immediate callbacks; public START edge38; RUN decisions39–57; first OLD-held row0 at tick19. Literal row0 is `011b0000000000000000000000000000`.
- At terminal edge57/time2825001ps, pre: `static_illegal=1`, `static_bounds=0`, selected reason **0x13 (19)**, `global_veto=1`, `fire=0`, `tx_request=0`. The invalid FAULT00 operand does not become reason0.
- Post: `running=0,done=0,fault=1,reason=0x13,run_ticks=19,pin_value=0,pin_oe=0`. Fetch/held/payload validities are zero. No ordinary payload/timer/loop/condition state changes were observed across RUN edges.
- Four tail edges58–61 and all16 public drain addresses0–15 preserve the terminal public state; RX count0 and read-valid0 throughout drain.
- Read-only VCD parsing matches all **1,078** public pre/post endpoint values (seven signals ×77 edges ×2). At START/clear/release timestamps, VCD’s settled value matches the later same-time callback. This endpoint comparison is not a checker rerun.
- Native stdout ends `ticks=19 done=0 fault=1 reason=13`; native stderr is empty. Compile stderr contains an Icarus array-sensitivity warning, not a compile failure.

## Limits and action

This report does **not** convert the result to PASS or corrected-source acceptance. No checker, tests, project, assembler, preparation, compile, simulator, or DUT command was run. No source/evidence/hardware/constants were changed; `constants_changed:[]`.

Only this attempt was reviewed. The other four C narrow cases were reported not run; A was reported failed before freeze with no native results and was not reviewed here. This case has no pending TX response and does not exercise pending-response cancellation or RUN-read veto cases. The A RX_PUSH q+1 RUN-read after an earlier committed RX prefix remains a gap. No exhaustive, protocol, physical, CDC, asynchronous-reset, silicon, or task-completion claim is made.

**PAUSE. No repairs, retries, or new execution authorized.**

Detailed immutable JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent-defect-regressions/c128-fault00-failed-attempt-readonly-review-20261104T083517416691Z.json`

JSON SHA-256: `8d0907347cc4e1fe5aadd0e7342b140094183aaf46ac0e48fab35ca405cc4199`
