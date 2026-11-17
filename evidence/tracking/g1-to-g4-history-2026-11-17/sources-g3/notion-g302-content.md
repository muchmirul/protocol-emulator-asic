Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b601838171a5c9f53205b1115a as of 2026-11-10T11:58:29.784Z:
<page url="https://app.notion.com/p/3f8c71b601838171a5c9f53205b1115a">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Load through external interface; length/address/entry limits checked; incomplete images cannot start; reset clears validity; pin usage matches the contract.","Dependency IDs":"G3.01, G1.03","Estimate h":6,"Evidence":"","Gate critical":"__YES__","Output":"Program storage, external loader, validity/commit controls and loader tests.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"Unknown initial memory or interrupted loading can enable unintended execution.","Requirements":["https://app.notion.com/p/3f8c71b6018381e58549cf46b5867718","https://app.notion.com/p/3f8c71b60183815a8f33d3abfcf9167c","https://app.notion.com/p/3f8c71b6018381949532c9c9240c00cf"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.02 — Implement reset-safe storage and loader hardware","Task ID":"G3.02","Track":"RTL","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-13","date:Start:is_datetime":0,"date:Start:start":"2026-11-12","url":"https://app.notion.com/p/3f8c71b601838171a5c9f53205b1115a"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit fa6e7d4)</b>: G3.02 reset analysis v0.1-draft written in the work repo (docs/[g302-reset-analysis-v0.1-draft.md](http://g302-reset-analysis-v0.1-draft.md)), verified against the owner-approved G1.06 reset contract and the RTL. Coverage of clear\_execution verified clause-by-clause against G1.06 (image-valid, lengths, indices, arm, OEs, not-every-RAM-word — all satisfied; the byte store array is preserved by explicit store design). Four gaps identified with recommended resolutions: GAP-1 async OE release (core clear is synchronous; adapter uio\_oe unmasked — G1.06 requires "OE=0 asynchronously"); GAP-2 physical rst\_n does not reach the core (adapter resets only its own FSM); GAP-3 reset-release sequencing (2-stage synchronizer + outputs held released through first two edges); GAP-4 host RESET opcode 0x00 (G1.06) vs the G2.05 command set (G3.03 delta). The load/limit acceptance items (external load, sequential-address writes, 16-byte seal boundary, start/static bounds 0x14, start\_policy\_bad 0x15) are already evidenced from G2.05 and re-verified in RTL. Status: draft — baselined when this WP starts (G2 gate acceptance pending).

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Do not assume SRAM starts at zero or can reset every word. Test zero/maximum length, invalid addresses, interrupted transfers and subsequent recovery.

## Evidence record

Loader traces and tests: pending.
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