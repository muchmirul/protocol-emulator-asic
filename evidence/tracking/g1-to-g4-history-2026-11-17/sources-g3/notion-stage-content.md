Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550 as of 2026-11-16T16:23:01.937Z:
<page url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">
<ancestor-path>
<parent-data-source url="collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76" name="Stage Gates and Milestones"/>
<ancestor-2-database url="https://app.notion.com/p/da35983c527c4706915f27745c847113" title="Stage Gates and Milestones"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Code":"G3","Evidence":"","Exit criteria":"Reset-load-run-status sequence passes through real pins; model/RTL checks pass; no execution from uninitialized program storage.","Order":3,"Output":"Synthesizable execution core, loader, assembler/configuration tool, UART TX program and integration tests.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Problem":"Can reset, external program loading and execution work end to end on the selected hardware?","Stage":"G3 — Programmable hardware and toolchain","State":"Planned","Tasks":["https://app.notion.com/p/3f8c71b601838141bcf5f2b30d2dd8e8","https://app.notion.com/p/3f8c71b601838171a5c9f53205b1115a","https://app.notion.com/p/3f8c71b6018381f0a812ccba4beae86e","https://app.notion.com/p/3f8c71b601838152a8b9f80a05d9e963","https://app.notion.com/p/3f8c71b60183814fa451e45453100a52","https://app.notion.com/p/3f8c71b6018381e3b539dc8eeaf7fba5","https://app.notion.com/p/3f8c71b6018381b4b7e8f60fd585a136"],"date:Finish:is_datetime":0,"date:Finish:start":"2026-11-22","date:Review:is_datetime":0,"date:Review:start":"2026-11-22","date:Start:is_datetime":0,"date:Start:start":"2026-11-09","url":"https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>G3 START (2026-11-10 \~16:00Z)</b> — G2 gate accepted in session; entry condition met. G3.01 executing: operation test matrix v0.1-draft promoted to v1.0-baseline, operation test suite built from the G2 C128 assets (assembler + TB harness + chipsim hdl flow), target: every matrix row covered, passing on the committed RTL. G3.02/03/04 parallelizable after G3.01 (each depends only on G3.01 per the official dependency graph); G3.05 no-backdoor end-to-end per the committed test plan; G3.06 integrated 8x4 STAPrePNR checkpoint; G3.07 stage review with the four separate status reports.

<b>G3 pre-gate preparation complete (2026-11-10)</b> — all seven work packages have committed planning/analysis documents in the work repo (protocol-emulator-asic), ready to be baselined as each WP starts after the G2 gate is accepted:

- G3.01 operation test matrix: docs/[g301-operation-test-matrix-v0.1-draft.md](http://g301-operation-test-matrix-v0.1-draft.md)
- G3.02 reset analysis (GAP-1..5 register): docs/[g302-reset-analysis-v0.1-draft.md](http://g302-reset-analysis-v0.1-draft.md)
- G3.03 host-protocol analysis (G1.03 contract): docs/[g303-host-protocol-analysis-v0.1-draft.md](http://g303-host-protocol-analysis-v0.1-draft.md)
- G3.04 pin/timer/buffer/crossing analysis: docs/[g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md](http://g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md)
- G3.05 end-to-end test plan (S1..S10, no-backdoor constraint): docs/[g305-end-to-end-test-plan-v0.1-draft.md](http://g305-end-to-end-test-plan-v0.1-draft.md)
- G3.06 integrated checkpoint plan: docs/[g306-integrated-checkpoint-plan-v0.1-draft.md](http://g306-integrated-checkpoint-plan-v0.1-draft.md)
- G3.07 stage review checklist: docs/[g307-stage-review-checklist-v0.1-draft.md](http://g307-stage-review-checklist-v0.1-draft.md)

Entry condition: G2 gate acceptance (currently Blocked; gate package complete and audited — see the G2 stage page and docs/[g2-gate-decision-brief.md](http://g2-gate-decision-brief.md)). Per the official dependency graph, G3.02/G3.03/G3.04 depend only on G3.01 and can run in parallel after it. Deterministic post-acceptance sequence: docs/[g2-acceptance-runbook-v0.1-draft.md](http://g2-acceptance-runbook-v0.1-draft.md). Standing project documentation: the local-protocol-asic page (under the MASTER project map).

## Current model-first application — <date start="2026-10-30" />

Implement the external programming path and execution hardware from the reviewed connected logic model. Preserve next-state, concurrency, storage/loader, pin and safety semantics; check model-to-implementation correspondence and independent pin behavior. Keep the integrated physical checkpoint. Missing model semantics are resolved in model review, not invented in implementation.

Governing rule: <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention>. All task cards in this stage follow that rule with their existing acceptance. This method update does not change gate/task properties, numerical contracts, completion evidence or approval state.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> Gate success must support <b>post-fabrication protocol changes without modifying silicon</b>, within <b>area, I/O/electrical, memory and timing</b> limits. A simulator-only pass, unsupported architecture coverage, or agent-generated assertion does <b>not</b> satisfy a physical/reprogrammability claim. Record exact evidence scope, unresolved gaps and formal review. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

## Problem to solve

Implement the complete programming path from the reviewed executable chip model, preserving its state-update and loaded-control semantics. Direct testbench writes into internal memory do not establish that the host loader works.

## Planned outputs

<code>src/</code>, <code>tools/</code>, <code>host/</code>, <code>programs/uart_tx.*</code>, unit tests, architecture-model comparisons, loader-interface documentation, and an early integrated physical build.

## Entry

G2 architecture review passed. Programming format and operation semantics are versioned.

## Exit review

- [ ] Reset initializes control, output enables and program-valid state.
- [ ] Host loads a program through the documented external interface.
- [ ] Start, stop and status behavior match the interface contract.
- [ ] A programmable UART transmission passes an independent pin checker.
- [ ] Interrupted loading and invalid start requests cannot execute unknown program words.
- [ ] Lint, synthesizability and early area/timing reports are reviewed.

## Key concept

A programmable core, its programming tools and its host interface are one implementation deliverable.

## Review record

Detailed implementation review: NOT REVIEWED. Evidence: none. Reviewer: unassigned.

## Handoff

G4 can implement additional protocols without changing fundamental execution semantics. Record any required hardware change as an architecture revision.

## Stage Kanban

<database url="https://app.notion.com/p/3f8c71b60183816e9fb5dd8307e239cc" data-source-url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" inline="true"></database>

<b>G3 COMPLETE — stage review PASS (2026-11-16, agent self-review, G0 D07 recorded limitation)</b> — all seven WPs executed and recorded:

| WP | Result | Evidence (work repo protocol-emulator-asic-qwen) |
| --- | --- | --- |
| G3.01 | 176/176 operation matrix (legal/boundary/invalid), host-interface only | evidence/G3/g301-2026-11-10/ (ed4ccc5, d378741) |
| G3.02 | 36/36 reset-safe storage/loader (external-interface load, limits, incomplete-image rejection, reset clears validity) | evidence/G3/g302-2026-11-12/ (6194a09, 6fedb69) |
| G3.03 | 19/19 at close → 20/20 after B16 (READ\_RX rejection CRC), goldens + error cases through the real G1.03 loader, image format v1, command docs | evidence/G3/g303-2026-11-12/ (c7d2609, ba572ee) |
| G3.04 | 40/40 pin/timer/gate/buffer + crossing inventory; GAP-5 ena resolved | evidence/G3/g304-2026-11-12/ (f887baf, 8796188) |
| G3.05 | 10/10 end-to-end scenarios, 171 frames, all CRC-checked, no-backdoor grep clean, chipsim-corroborated (S2, managed Icarus 12.0, VCD decode 16/16) | evidence/G3/g305-end-to-end-2026-11-15/ (eb3e4fc) |
| G3.06 | integrated 8x4 checkpoint 72/72: 0 DRC/LVS, STA closed all corners (setup WNS +3.62 ns slow), 69.1% util, 8.42 mW — MET with corrective decisions CD-1 (40% provisional objective retired; allocation fit is the binding criterion, met) / CD-2 (7 nom\_slow slew, G4 target) | evidence/G3/g306-integrated-checkpoint-2026-11-15/ (a02d917) |
| G3.07 | stage review record v1.0: checklist + four separate status reports (hardware/software/verification/physical) + B16 implementation revision & interface compatibility record + limitations register (9) + required changes | docs/[g307-stage-review-record-v1.0.md](http://g307-stage-review-record-v1.0.md) (c48521a) |

<b>Exit criteria check</b> (all evidenced, not asserted): reset initializes control/OE/program-valid (G3.02, S1, S9); host loads via the documented external interface only (G3.03/G3.05, no-backdoor records); start/stop/status match the contract (G3.05 S2/S4/S5/S8 + G3.03 error cases); programmable UART transmission passes an independent pin checker (G3.05 S2: 16/16 bytes, independently decoded, chipsim-corroborated); interrupted loading / invalid starts cannot execute unknown words (G3.02 limits + G3.05 S3/S4/S5); lint/synthesizability/area-timing reviewed (B15 yosys-compat fix, G3.06 72-step physical checkpoint).

<b>Implementation revision carried into G4: B16</b> (g303\_nibble\_[host.sv](http://host.sv) 08699ef5ec52b919… + 5 core files; hashes in the review record s.7).

<b>Owner actions (Notion UI):</b> G3 State → Passed (upon acceptance); WP Status → Done for G3.01–G3.07; ADR-001/002/003 Proposed → accept (evidence: G2.06/G2.07 + this record); CD-1/CD-2 sign-off (G3.06 page, 2026-11-16 entry); RSK-012 closure consideration (its trigger — G2 gate delay — resolved by the 2026-11-10 acceptance).
</content>
</page>

<parent-data-source-schema url="collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76">
The SQLite table definition for this page's parent data source. Use these column names and option values to set this page's properties, create sibling pages, or query the data source.
<sqlite-table>
CREATE TABLE IF NOT EXISTS "collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76" (
	url TEXT UNIQUE,
	createdTime TEXT, -- ISO-8601 datetime string, automatically set. This is the canonical time for when the page was created.
	"date:Finish:start" TEXT, -- ISO-8601 date or datetime string. Use the expanded property (date:<column_name>:start) to set this value.
	"date:Finish:end" TEXT, -- ISO-8601 date or datetime string, can be empty. Must be NULL if the date is a single date, and must be present if the date is a range. Use the expanded property (date:<column_name>:end) to set this value.
	"date:Finish:is_datetime" INTEGER, -- 1 if the date is a datetime, 0 if it is a date, NULL defaults to 0. Use the expanded property (date:<column_name>:is_datetime) to set this value.
	"Exit criteria" TEXT,
	"Order" FLOAT,
	"Owner" TEXT, -- JSON array of zero or more user IDs
	"Tasks" TEXT, -- JSON array of page URLs relating to {{collection://7ad58721-c149-4291-a23b-aeecb6cf597d}} data source, you must "view" {{collection://7ad58721-c149-4291-a23b-aeecb6cf597d}} to query this column
	"date:Review:start" TEXT, -- ISO-8601 date or datetime string. Use the expanded property (date:<column_name>:start) to set this value.
	"date:Review:end" TEXT, -- ISO-8601 date or datetime string, can be empty. Must be NULL if the date is a single date, and must be present if the date is a range. Use the expanded property (date:<column_name>:end) to set this value.
	"date:Review:is_datetime" INTEGER, -- 1 if the date is a datetime, 0 if it is a date, NULL defaults to 0. Use the expanded property (date:<column_name>:is_datetime) to set this value.
	"date:Start:start" TEXT, -- ISO-8601 date or datetime string. Use the expanded property (date:<column_name>:start) to set this value.
	"date:Start:end" TEXT, -- ISO-8601 date or datetime string, can be empty. Must be NULL if the date is a single date, and must be present if the date is a range. Use the expanded property (date:<column_name>:end) to set this value.
	"date:Start:is_datetime" INTEGER, -- 1 if the date is a datetime, 0 if it is a date, NULL defaults to 0. Use the expanded property (date:<column_name>:is_datetime) to set this value.
	"Problem" TEXT,
	"Code" TEXT,
	"Evidence" TEXT,
	"State" TEXT, -- one of ["Planned", "In review", "Passed", "Blocked", "Reopened"]
	"Output" TEXT,
	"Stage" TEXT
)
</sqlite-table>
</parent-data-source-schema>