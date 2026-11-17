Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b6018381b4b7e8f60fd585a136 as of 2026-11-16T16:21:29.745Z:
<page url="https://app.notion.com/p/3f8c71b6018381b4b7e8f60fd585a136">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Stage checklist reviewed; hardware, software, verification and physical status reported separately; known limitations and required changes recorded.","Dependency IDs":"G3.05, G3.06","Estimate h":2,"Evidence":"","Gate critical":"__YES__","Output":"G3 review record, implementation revision and interface compatibility record.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"Baseline protocol development needs a stable programming and execution implementation.","Requirements":["https://app.notion.com/p/3f8c71b601838182a613efd92c749c2b","https://app.notion.com/p/3f8c71b6018381f989fcf9a1df1b1928"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.07 — Review the programmable implementation","Task ID":"G3.07","Track":"Release","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-22","date:Start:is_datetime":0,"date:Start:start":"2026-11-22","url":"https://app.notion.com/p/3f8c71b6018381b4b7e8f60fd585a136"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit c4e2930)</b>: G3.07 stage review checklist v0.1-draft in the work repo (docs/[g307-stage-review-checklist-v0.1-draft.md](http://g307-stage-review-checklist-v0.1-draft.md)) for "Review the programmable implementation" (deps G3.05/06). Acceptance verbatim: stage checklist reviewed; hardware, software, verification and physical status reported separately; known limitations and required changes recorded. Checklist content: per-WP acceptance rows G3.01-G3.06 (criterion -> evidence -> committed path -> status); the four separate status reports (hardware: RTL completeness, reset-safe storage, pin contract, GAP-1..5 state; software: assembler/configuration tool, G1.03 programming tool, golden encodings, command documentation; verification: G3.01 matrix execution, G3.04 unit suites, G3.05 S1..S10, checker independence, no-backdoor evidence; physical: G3.06 checkpoint results with evidence-level labels); review method with the recorded self-review limitation (G0 D07 precedent); standing known-limitations register (REQ-020 pad claims, screening/release split, A32/B64 pre-route-only, open record items); required-changes record (open risks RSK-001..012, open ADRs, deferred work, G4 prerequisites); stage gate state change remains owner action.

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Use D07 review template. Passing UART transmission alone does not establish RX, SPI, I²C or generic protocol support.

## 2026-11-16 — G3.07 EXECUTED: stage review record v1.0 (G3 stage review PASS, recorded limitations + CD-1/CD-2)

Record: <code>docs/g307-stage-review-record-v1.0.md</code> (work repo, commit c48521a), baselined from the 2026-11-10 checklist draft.

<b>Stage checklist (section 2 of the record):</b>

- G3.01 176/176 — <b>met</b> (evidence/G3/g301-2026-11-10/, ed4ccc5, d378741)
- G3.02 36/36 — <b>met</b> (g302-2026-11-12/, 6194a09, 6fedb69; 0x15→0x13 correction recorded)
- G3.03 19/19 → 20/20 (B16) — <b>met with note</b> (g303-2026-11-12/, c7d2609, ba572ee; READ\_RX rejection CRC fixed post-close, suite re-verified)
- G3.04 40/40 — <b>met</b> (g304-2026-11-12/, f887baf, 8796188)
- G3.05 10/10, 171 frames, no-backdoor, chipsim-corroborated — <b>met</b> (g305-end-to-end-2026-11-15/, eb3e4fc)
- G3.06 checkpoint 72/72, 0 DRC/LVS, STA closed all corners, 69.1% util — <b>met with corrective decisions CD-1/CD-2 (recorded)</b> (g306-integrated-checkpoint-2026-11-15/, a02d917)

<b>Four separate status reports (s.3–s.6):</b> hardware (B16 frozen RTL hash-identical across G3.03/G3.05/G3.06, reset-safe storage, pin contract, GAP-1..5 resolved), software (assembler image format v1, G1.03 programming path, goldens incl. uart16-arm, command docs), verification (G3.01/G3.04/G3.05 execution, checker independence, chipsim corroboration G3.03+G3.05, no-backdoor grep records, parent independent re-run + VCD decode), physical (G3.06 checkpoint with evidence-level labels: Synthesized/Routed, no silicon claims; CD-1/CD-2; B15-run note).

<b>Implementation revision + interface compatibility (s.7):</b> B16 revision — host <code>08699ef5ec52b919…</code> + 5 core files (hashes in record); G1.03 nibble/pin/image-format-v1/toolchain-identity compatibility verified end-to-end.

<b>Known limitations (s.9, 9 items):</b> REQ-020/RSK-004 no pad/silicon claims; self-review limitation (RSK-009); 49.995 ns screening vs 50 ns release (ADR-003); A32/B64 pre-route-only; 69.1% util baseline (CD-1); 7 nom\_slow slew (CD-2); B15-run note; SRAM/pad deferred (RSK-003); G3.03 envelope pin-policy superseded.

<b>Required changes (s.10):</b> owner sign-off CD-1/CD-2; register state at review (RSK-001..012 Open, ADR-001..003 Proposed); WP status sync (owner UI); G4 prerequisites (slew reduction, optional B16 checkpoint re-run, SRAM/pad scoping, no architecture change).

<b>Disposition (s.11):</b> G3 stage review <b>PASS</b> (agent self-review, G0 D07 recorded limitation). <b>Recommendation: accept the G3 gate and the B16 revision as the G4 baseline.</b> Gate state change + record property updates remain owner actions (Notion = decision authority).
</content>
</page>

<parent-data-source-schema url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d">
The SQLite table definition for this page's parent data source. Use these column names and option values to set this page's properties, create sibling pages, or query the data source.
<sqlite-table>
CREATE TABLE IF NOT EXISTS "collection://7ad58721-c149-4291-a23b-aeecb6cf597d" (
	url TEXT UNIQUE,
	createdTime TEXT, -- ISO-8601 datetime string, automatically set. This is the canonical time for when the page was created.
	"Status" TEXT, -- one of ["Backlog", "Ready", "In progress", "Review", "Blocked", "Done"]
	"Stage" TEXT, -- JSON array of page URLs relating to {{collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76}} data source, you must "view" {{collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76}} to query this column
	"Estimate h" FLOAT,
	"Priority" TEXT, -- one of ["P0 Baseline", "P1 Assurance", "P2 Stretch"]
	"Problem" TEXT,
	"Gate critical" TEXT, -- "__YES__" = true, "__NO__" = false, NULL defaults to false
	"Track" TEXT, -- one of ["Requirements", "Architecture", "RTL", "Software", "Verification", "Physical", "Release"]
	"Owner" TEXT, -- JSON array of zero or more user IDs
	"Reviewer" TEXT, -- JSON array of zero or more user IDs
	"date:Finish:start" TEXT, -- ISO-8601 date or datetime string. Use the expanded property (date:<column_name>:start) to set this value.
	"date:Finish:end" TEXT, -- ISO-8601 date or datetime string, can be empty. Must be NULL if the date is a single date, and must be present if the date is a range. Use the expanded property (date:<column_name>:end) to set this value.
	"date:Finish:is_datetime" INTEGER, -- 1 if the date is a datetime, 0 if it is a date, NULL defaults to 0. Use the expanded property (date:<column_name>:is_datetime) to set this value.
	"Dependency IDs" TEXT,
	"Evidence" TEXT,
	"Acceptance" TEXT,
	"date:Start:start" TEXT, -- ISO-8601 date or datetime string. Use the expanded property (date:<column_name>:start) to set this value.
	"date:Start:end" TEXT, -- ISO-8601 date or datetime string, can be empty. Must be NULL if the date is a single date, and must be present if the date is a range. Use the expanded property (date:<column_name>:end) to set this value.
	"date:Start:is_datetime" INTEGER, -- 1 if the date is a datetime, 0 if it is a date, NULL defaults to 0. Use the expanded property (date:<column_name>:is_datetime) to set this value.
	"Task ID" TEXT,
	"Output" TEXT,
	"Requirements" TEXT, -- JSON array of page URLs relating to {{collection://385b540b-80f4-4a42-8866-66e90d32854d}} data source, you must "view" {{collection://385b540b-80f4-4a42-8866-66e90d32854d}} to query this column
	"Task" TEXT
)
</sqlite-table>
</parent-data-source-schema>