Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b601838141bcf5f2b30d2dd8e8 as of 2026-11-12T05:48:37.910Z:
<page url="https://app.notion.com/p/3f8c71b601838141bcf5f2b30d2dd8e8">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Each approved operation/configuration transition has matching traces; legal boundary and invalid-operation behavior is checked; lint/syntax checks pass.","Dependency IDs":"G2.07","Estimate h":6,"Evidence":"","Gate critical":"__YES__","Output":"Synthesizable core RTL and operation-level model/RTL tests.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"RTL state updates can diverge from the architecture model, especially for simultaneous effects and invalid operations.","Requirements":["https://app.notion.com/p/3f8c71b6018381b09fe7cb543ce35bb7","https://app.notion.com/p/3f8c71b60183815a8f33d3abfcf9167c","https://app.notion.com/p/3f8c71b60183815381a6db8c3c6b5594"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.01 — Implement execution state and operation semantics","Task ID":"G3.01","Track":"RTL","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-11","date:Start:is_datetime":0,"date:Start:start":"2026-11-09","url":"https://app.notion.com/p/3f8c71b601838141bcf5f2b30d2dd8e8"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit 6351ec2)</b>: G3.01 operation test matrix v0.1-draft written in the work repo (docs/[g301-operation-test-matrix-v0.1-draft.md](http://g301-operation-test-matrix-v0.1-draft.md)), mapped to this card's acceptance criteria and requirements (REQ-002/013/015). Coverage: all 28 operations (legal state effects, boundary points, invalid-argument results), row-level static legality per kind, control flow (BRANCH/LOOP-via-ALT/PHASE tail), timers/due/limit/gate (incl. the verified rules: WAIT requires a valid limit, N=0 = poll, LOOP counter=0 -> 0x13, gated phase requires WCFG limit, gate expiry -> 0x11/0x12, due expiry -> 0x13, watchdog 0x10), data-path 16-byte boundaries (0x16/0x17), pin/route/policy (0x15), all host configuration transitions (incl. STOP -> 0x03), and the simultaneous-effect cases from this card's problem statement. Every entry is verified against the assembler + RTL as of the G2.07 baseline commit. Status: draft — baselined when this WP starts (G2 gate acceptance pending; dependency G2.07 is delivered).

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Use <mention url="https://app.notion.com/p/3f8c71b601838133a154f5d8de23db46">D04 — Microarchitecture Interfaces and Software Contract</mention>. Preserve exact cycles and state semantics. Record any proposed architecture change before implementing it.

## Evidence record

RTL/model/test revisions and review: pending.

## Close-out — 2026-11-12 (recorded by agent; Status property owner-set)

<b>G3.01 COMPLETE: 176/176 family cases pass.</b>

- F1 (scalar ops, 28/28 ops legal+boundary+invalid): 60/60
- F2 (control flow + timer/due/limit/gate, incl. 2M-tick watchdog): 53/53
- F3 (TX/RX/BYTE data path, pins/routes/policy, host transitions, simultaneous effects): 63/63
- Lint/syntax: iverilog -g2012 -Wall exit 0 at this commit (G2.05 flow-lint precedent carried by unchanged RTL)

Acceptance mapping: every approved operation/configuration transition has a<br />VCD trace + checker verdict (evidence/G3/g301-2026-11-10/\<family>/\<case>/);<br />legal boundary and invalid-operation behavior covered across fault codes<br />0x03, 0x10..0x18 and image bounds; lint pass recorded.

Open items from the matrix (section 9) resolved:

1. Same-tick WAIT success + limit expiry: reject\_now blocks fire — fault wins<br />(0x11 without WCFG busy, 0x12 with busy\_reason=1). Legal pattern:<br />WAIT -> TCLEAR -> continue.
2. Gate expiry with WAIT active: 0x11 (busy\_reason=0) / 0x12 (busy\_reason=1)<br />per the minimum-code fault model; phase\_missed (0x13) preempts gate expiry.

Evidence: evidence/G3/g301-2026-11-10/ (894-file SHA-256 manifest:<br />manifest.sha256); results doc docs/[g301-results-v1.0.md](http://g301-results-v1.0.md); commits ed4ccc5<br />(families + harness) and d378741 (results + manifest + matrix close-out<br />note). RTL unchanged from G2.04 candidate-C selection.

Owner action (Notion UI): G3.01 WP Status -> Done (agent tools cannot set<br />record properties). Next: G3.02 / G3.03 / G3.04 start in parallel.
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