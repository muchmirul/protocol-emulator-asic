Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b601838152a8b9f80a05d9e963 as of 2026-11-10T12:56:44.024Z:
<page url="https://app.notion.com/p/3f8c71b601838152a8b9f80a05d9e963">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Reset and fault pin states checked; timer boundaries and buffer empty/full behavior match specification; asynchronous paths and synchronization latency documented.","Dependency IDs":"G3.01","Estimate h":6,"Evidence":"","Gate critical":"__YES__","Output":"Integrated I/O/timing/storage paths with unit tests and crossing inventory.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"Pin enable, synchronization, timing and buffer behavior can violate contracts despite correct instruction execution.","Requirements":["https://app.notion.com/p/3f8c71b6018381949532c9c9240c00cf","https://app.notion.com/p/3f8c71b601838160b465c7183ff5d187","https://app.notion.com/p/3f8c71b6018381199bd2c6f4dde6625f"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.04 — Implement pin, timer, buffer and crossing paths","Task ID":"G3.04","Track":"RTL","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-17","date:Start:is_datetime":0,"date:Start:start":"2026-11-16","url":"https://app.notion.com/p/3f8c71b601838152a8b9f80a05d9e963"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit e5c6079)</b>: G3.04 pin/timer/buffer/crossing analysis v0.1-draft in the work repo (docs/[g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md](http://g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md)), verified against the RTL (g2\_ac\_[pins.sv](http://pins.sv) read in full) and the G1.01/G1.03/G1.06 contracts. Pin state contract verified: reset releases all pins; RUN entry applies initial config atomically with a pre-RUN 0x15 policy check; runtime policy vetoes fail closed before the pad; on fault/STOP the pin registers are held (diagnostic) but outputs release (requested\_oe = running ? goe : 0). Timer boundaries (21-bit run\_ticks watchdog 2,000,000 \< 2\^21; WAIT stable\_ticks 0..16383 with N=0 poll; due/limit/gate expiry at exact boundaries; TABS 2M) and buffer behavior (TX 16B 0x16 / RX 16B 0x17, arm count bounds, LIT\_LOAD vs rx\_pending, READ\_RX off-RUN) are mapped to concrete test lists. Crossing inventory documented: observed\_pins is combinational in the core (the G1.01 qualified conditioner — 2-stage sync + 3-sample acceptance, 750.02 ns budget — belongs at the integration level); host nibble and serial paths are same-domain. New GAP-5: ena (platform selection) is tied off in the G2.05 adapter while G1.03 requires outputs released + session invalid when low — cross-referenced into the G3.02 gap list. Status: draft — baselined when this WP starts (G2 gate acceptance pending).

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Pin-data and output-enable control must be checked together. Account for synchronization latency rather than bypassing synchronizers to improve a claimed rate.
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