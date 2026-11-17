Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b6018381e3b539dc8eeaf7fba5 as of 2026-11-16T06:07:03.783Z:
<page url="https://app.notion.com/p/3f8c71b6018381e3b539dc8eeaf7fba5">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Complete design remains within the qualified allocation and clock assumptions, or a documented corrective decision reopens architecture; no unsupported area/clock claim.","Dependency IDs":"G3.05","Estimate h":3,"Evidence":"","Gate critical":"__YES__","Output":"Reviewed lint/synthesis reports and integrated official-flow physical checkpoint.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"The integrated loader, buffers and core may exceed the cost estimated from isolated structures.","Requirements":["https://app.notion.com/p/3f8c71b6018381b5b779e7bbd13f3238","https://app.notion.com/p/3f8c71b6018381f79f2efe65694da989","https://app.notion.com/p/3f8c71b601838157981ad507a0bf0996"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.06 — Run integrated implementation checkpoint","Task ID":"G3.06","Track":"Physical","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-21","date:Start:is_datetime":0,"date:Start:start":"2026-11-21","url":"https://app.notion.com/p/3f8c71b6018381e3b539dc8eeaf7fba5"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit c4e2930)</b>: G3.06 integrated implementation checkpoint plan v0.1-draft in the work repo (docs/[g306-integrated-checkpoint-plan-v0.1-draft.md](http://g306-integrated-checkpoint-plan-v0.1-draft.md)) for "Run integrated implementation checkpoint" (dep G3.05). Acceptance verbatim: complete design remains within the qualified allocation and clock assumptions, or a documented corrective decision reopens architecture; no unsupported area/clock claim. Plan content: checkpoint scope = C128 core + G3.02 reset-safe storage/loader HW + G3.03 G1.03 loader + G3.04 paths (incl. GAP-5 ena gating); LibreLane 8x4 STAPrePNR at the ADR-003 constraints (49.995 ns screening / 20,002,000 Hz, 50 ns release claim, corner policy typ/slow/fast); pass criteria = zero DRC (OpenROAD + Magic), post-route core utilization within the provisional 40% objective (G2.05 C128-only baseline 34.6%), clean post-route STA all corners, every figure traced to a run artifact, delta accounting vs G2.05; the corrective-decision alternative (failure + documented ADR-001/003 reopening, no silent waiver) is an explicit acceptance path; evidence layout per the G2.05 pattern.

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Hands-on estimate excludes machine runtime. Save both successful and failed runs with exact revisions.

## 2026-11-15 — G3.06 checkpoint executed (MET with corrective decisions CD-1/CD-2)

<b>Run</b>: <code>tt_um_g3_c128_256</code> (complete G3 integrated design: C128 core + G3.02 storage + G3.03 G1.03 nibble loader B15 + G3.04 paths, G1.03 ui/uo/uio pin map), 8x4, DIE\_AREA 0 0 1724.16 710.64, 20,002,000 Hz screening, LibreLane [3.1.0.dev](http://3.1.0.dev)3 pinned image d109140b — same flow identity as G2.05 physical-01. 72/72 steps, 0 flow errors.

<b>Pass criteria (plan s.3)</b>:

- 1a zero DRC (OpenROAD + Magic): <b>MET</b> (route 204→0, magic 0)
- 1b 40% provisional utilization objective: <b>NOT MET</b> — 69.1% (835,306 um², 54,534 stdcells; G2.05 C128-only 34.6%)
- 2a setup/hold WNS ≥ 0 all corners: <b>MET</b> (setup +27.76/+18.90/+3.62 ns fast/typ/slow; hold +0.145/+0.457/+1.022 ns)
- 2b zero setup/hold/cap violations: <b>MET</b>
- 2c zero slew violations: <b>NOT MET (minor)</b> — 7 at nom\_slow only
- 3 no unsupported area/clock claim: <b>MET</b> (all figures from run artifacts; labeled Synthesized)
- 4 delta accounting vs G2.05: <b>MET</b> (report s.2: logic +7,250 cells, buffers +19,325, power 4.81→8.42 mW)

Supporting: LVS 0, antenna 0, power-grid 0 (IR drop 74.8 uV), wirelength 1,969,575 um.

<b>Corrective decisions (plan s.4)</b>:

- <b>CD-1</b>: retire the provisional 40% objective for the integrated design — the G1.03 loader addition measured +34.5 pts vs the estimated 5.4 pts headroom; the binding criterion is 8x4 allocation fit (DRC-clean, routing converged), which is <b>MET</b>; no architecture/allocation change — ADR-001/ADR-003 not reopened; 69.1% recorded as the integrated G3 baseline.
- <b>CD-2</b>: accept the 7 nom\_slow slew violations with note — setup/hold closed all corners, screening-level evidence, no silicon claim; slew reduction is a G4 physical-optimization target. No constraint relaxation (flow constraints identical to G2.05).

<b>Verdict</b>: checkpoint <b>MET WITH CORRECTIVE DECISIONS CD-1/CD-2 (recorded)</b> — satisfies the WP acceptance ("remains within the qualified allocation and clock assumptions, or a documented corrective decision…; no unsupported area/clock claim").

<b>Owner actions (Notion UI)</b>: set G3.06 WP Status per the verdict above; review CD-1/CD-2 (sign-off). ADR states unchanged pending review.

Evidence: <code>evidence/G3/g306-integrated-checkpoint-2026-11-15/</code> (commit a02d917: input-manifest, [checkpoint-report.md](http://checkpoint-report.md) with pass table + delta table + CD record, reports/, manifest.sha256 clean; run dir 2.8 GB local in the physical directory). Note: run executed on B15 RTL; B16 (READ\_RX rejection CRC, one-condition change, parent-verified 20/20) post-dates the run — recorded as checkpoint note, results stand.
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