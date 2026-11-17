Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b6018381f0a812ccba4beae86e as of 2026-11-10T12:20:11.278Z:
<page url="https://app.notion.com/p/3f8c71b6018381f0a812ccba4beae86e">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Golden encodings and error cases pass; format version and byte order explicit; generated image is accepted by the real loader model; commands documented.","Dependency IDs":"G3.01","Estimate h":5,"Evidence":"","Gate critical":"__YES__","Output":"Assembler/configuration generator, image validation, host loading script and tool tests.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"Hardware programmability is unusable without a reliable image generator and loading path.","Requirements":["https://app.notion.com/p/3f8c71b6018381e3a89dea837c47b97b","https://app.notion.com/p/3f8c71b60183815a8f33d3abfcf9167c"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.03 — Implement programming tools and host loader","Task ID":"G3.03","Track":"Software","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-15","date:Start:is_datetime":0,"date:Start:start":"2026-11-14","url":"https://app.notion.com/p/3f8c71b6018381f0a812ccba4beae86e"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit b65d48f)</b>: G3.03 host-protocol analysis v0.1-draft in the work repo (docs/[g303-host-protocol-analysis-v0.1-draft.md](http://g303-host-protocol-analysis-v0.1-draft.md)), verified against the owner-approved G1.03 contract ([interfaces.md](http://interfaces.md)), G1.06, the G2.05 adapter RTL and the C128 core. Captured: the dedicated nibble host path (ui\_in/uo\_out), frame format + CRC16 parameters (check vector 123456789 -> 0x29B1), all 9 opcodes, 16 status codes, 16/256/512-cycle response budgets, START key C3 3C with START\_PENDING (RUN begins on acceptance of the last success-response nibble), sticky host error, and the DISCOVER/STATUS/BEGIN\_IMAGE payload layouts (the 13-byte BEGIN envelope carries architecture\_id, image\_format\_revision, length, entry, image CRC and the four pin-policy masks that map to the C128 config inputs). Cross-checks consistent (20 MHz, 2,000,000-cycle watchdog = C128 0x10 = G1.06 100 ms, 22,000-cycle short wait = G1.06 1.1 ms). The G2.05 adapter is characterized as an experiment artifact (byte-strobe 0x01-0x0D, host control multiplexed onto uio\[4:7\] — a G1.03 pin-map deviation to remove in the G3.03 loader), with a full G2.05 -> G1.03 command mapping table and per-command deltas. Also corrected GAP-4 in the G3.02 reset analysis: G1.06 "0x00 RESET/UNSELECTED" is a state code, not a host opcode; the G1.03 opcode set is normative. Status: draft — baselined when this WP starts (G2 gate acceptance pending).

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Use minimal tools compatible with the selected architecture. A custom general-purpose compiler is not required. Do not silently edit generated binary images to make examples pass.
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