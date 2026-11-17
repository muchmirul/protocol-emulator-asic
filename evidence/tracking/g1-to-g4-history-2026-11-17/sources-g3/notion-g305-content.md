Here is the result of "fetch" for the Page with URL https://app.notion.com/p/3f8c71b60183814fa451e45453100a52 as of 2026-11-16T16:11:08.924Z:
<page url="https://app.notion.com/p/3f8c71b60183814fa451e45453100a52">
<ancestor-path>
<parent-data-source url="collection://7ad58721-c149-4291-a23b-aeecb6cf597d" name="Engineering Work Packages"/>
<ancestor-2-database url="https://app.notion.com/p/8903aad93c1648faa6995569b2bbfedb" title="Engineering Work Packages"/>
<ancestor-3-page url="https://app.notion.com/p/3f8c71b601838010ae3ef3553fc58c54" title="Development Framework"/>
<ancestor-4-page url="https://app.notion.com/p/3e2c71b601838115a9b3d4a8e4f0e326" title="Jane Street ASIC Challenge — Protocol-Emulator Curriculum & Exercises"/>
<ancestor-5-page url="https://app.notion.com/p/3adc71b6018381edb10ae32704e37393" title="self note"/>
</ancestor-path>
<properties>
{"Acceptance":"Reset-load-commit-start-execute-status works via external interface; checker verifies framing and timing; no testbench backdoor memory initialization is used for this acceptance test.","Dependency IDs":"G3.02, G3.03, G3.04","Estimate h":6,"Evidence":"","Gate critical":"__YES__","Output":"End-to-end programmable UART TX example, independent pin checker and reproducible run command.","Owner":["user://39bd872b-594c-81e0-964f-0002fcb402bc"],"Priority":"P0 Baseline","Problem":"Separate unit tests do not establish that host programming produces the required external waveform.","Requirements":["https://app.notion.com/p/3f8c71b6018381b09fe7cb543ce35bb7","https://app.notion.com/p/3f8c71b6018381e3a89dea837c47b97b","https://app.notion.com/p/3f8c71b6018381ca91d8d46a58e843a5"],"Stage":["https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550"],"Status":"Backlog","Task":"G3.05 — Integrate reset-load-run UART transmission","Task ID":"G3.05","Track":"Verification","date:Finish:is_datetime":0,"date:Finish:start":"2026-11-20","date:Start:is_datetime":0,"date:Start:start":"2026-11-18","url":"https://app.notion.com/p/3f8c71b60183814fa451e45453100a52"}
</properties>
<iconMetadata>null</iconMetadata>
<content>
<b>Pre-gate preparation (2026-11-10, commit 45a0a3a)</b>: G3.05 end-to-end test plan v0.1-draft in the work repo (docs/[g305-end-to-end-test-plan-v0.1-draft.md](http://g305-end-to-end-test-plan-v0.1-draft.md)) for "Integrate reset-load-run UART transmission" (deps G3.02/03/04). Acceptance verbatim: reset-load-commit-start-execute-status works via external interface; checker verifies framing and timing; no testbench backdoor memory initialization. Plan content: DUT = C128 core + G3.03 G1.03 loader + G3.02 reset-safe storage + G3.04 paths; TB = G1.03 nibble host model (frame builder, CRC16 with check vector 0x29B1, 16/256/512-cycle response-budget enforcement) + UART bit-level peer (174-tick bit period = 114,942.5 baud, -0.228%) + framing/timing/state/pin checkers; scenarios S1..S10 covering power-up reset + DISCOVER, the golden load-commit-start-execute-status flow with a 16-byte UART transmission, BAD\_CRC, incomplete-image start reject, bad START key, BUSY\_RUN, reset mid-run (validity cleared), fault mid-run (ALERT + RECOVER), ena deassert (GAP-5), and the 65536-cycle host-gap timeout; the no-backdoor constraint enforced by host-frame-only image/TX entry plus a recorded static grep for \$readmemh/initial/force; reuse of the G2.05 DUT/assembler/peer/chipsim flow; evidence layout evidence/G3/g305-end-to-end-YYYY-MM-DD/. The G2 acceptance runbook was also aligned with the official G3.02-G3.07 Notion acceptance criteria (commit ae8aef0): G3.02 = reset-safe storage AND loader hardware (length/address/entry limits, incomplete images cannot start, reset clears validity, pin usage per contract), G3.03 adds golden encodings + explicit format version/byte order + generated-image-vs-real-loader validation, G3.06 adds the documented-corrective-decision alternative, G3.07 adds the four separate status reports. Status: draft — baselined when this WP starts (G2 gate acceptance pending).

<b>Current design method:</b> follow <mention url="https://app.notion.com/p/3fdc71b601838188b94dd4a0235247f6">All Theses — Core Convictions and Development Rules</mention> and this stage’s application in <mention url="https://app.notion.com/p/3f8c71b60183815db7fad73fb2be2550">G3 — Programmable hardware and toolchain</mention> before work, alongside this card’s existing goals and acceptance. Model connected chip logic first; derive implementation from reviewed semantics and record correspondence, independent checks and feasibility limits. Method adoption is not task completion.

<callout icon="📌" color="gray_bg">
<b>CHALLENGE INVARIANT · canonical scope:</b> This work is only useful insofar as it enables <b>new digital protocols on unchanged fabricated silicon</b>. Account for <b>area, I/O/electrical, storage, loading/reset and worst-case timing</b>. Record its precise contribution, unsupported cases, source revision and <b>real evidence</b>; agent claims or planned tests are not verification. <mention url="https://app.notion.com/p/3f8c71b601838111a1dec76eec64894c">CANONICAL — Challenge Goal, Hard Limits & Agent Evidence Contract</mention>.
</callout>

Use the approved UART contract and the actual generated image. Test a changed payload/program without changing RTL. Keep architectural and protocol checkers separate.

## 2026-11-16 — G3.05 CLOSED: 10/10 end-to-end scenarios PASS (B16 DUT), parent-verified, chipsim-corroborated

<b>Acceptance (WP text)</b>: "Reset→load→commit→start→execute→status via external interface; NO backdoor memory init." — <b>MET</b>.

- <b>DUT</b>: B16 frozen set — <code>g303_nibble_host.sv</code> sha <code>08699ef5ec52b919…</code> (B16 = READ\_RX rejection responses carry a valid CRC, fix for the P3 probe finding; one-condition change, G3.03 suite re-verified 20/20) + 5 core C128 files unchanged. Host stimulus only through G1.03 nibble ports; UART observed on physical pin0.
- <b>Scenarios S1–S10 (all PASS, 171 frames, every frame CRC-checked, all response budgets met)</b>:
  - S1 reset→DISC→STAT (pins released, EMPTY)
  - S2 golden flow: DISC→BEGIN→16×WRITE→COMMIT→ARM(16B)→START→<b>16/16 UART bytes on pin0</b> (8N1 MSB-first, G2.04 grid 174-tick bit / 1816 period)→done ticks=29113 tx=16→STAT→READ\_RX 0x0F (crcok=1)→STOP releases
  - S3 bad-CRC retry (0x03, sticky, RECOVER, retry completes)
  - S4 START-in-LOAD 0x04 + COMMIT 16/32 → 0x07 fault (RECOVER→EMPTY)
  - S5 wrong start key 0x0D, retry completes
  - S6 busy-run 0x0B; DISC/STAT allowed mid-run; run completes identically
  - S7 reset mid-run; reload re-runs (2nd RUNSTART anchor)
  - S8 TX-empty fault 0x16 @19t, ALERT, <b>no partial byte on the wire</b>
  - S9 ena deassert = abort; re-assert operable
  - S10 link timeout: LINKBLOCK at exactly 65536 ticks; STOP→STOPPED (0x03); clean idle does not re-block
- <b>No-backdoor (acceptance static check)</b>: regex scan over DUT + core + all 10 generated TBs (<code>$readmem</code>/<code>$deposit</code>/<code>force</code>/<code>release</code>/memory-peek patterns) = clean (2 comment-only hits in DUT). Exact commands + output recorded in [report.md](http://report.md) §6.
- <b>Parent verification (independent of worker)</b>: manifest 100/100 <code>sha256sum -c</code> clean; full-suite re-run green (10/10, 171 frames); frozen-RTL hash identity vs the G3.03 B16 copy; independent no-backdoor scan; independent VCD UART decode of the S2 pin0 waveform (parent-written decoder) = 16/16 expected bytes.
- <b>chipsim corroboration</b> (owner strategy: chipsim where it helps): S2 under chipsim-managed Icarus 12.0 — candidate <code>4a8c10a0…25fde</code>, job <code>1310fdd1…8c1b1f</code>, state <b>completed</b> (no diagnostics): 24/24 frames crcok=1, WAITEND identical (ticks=29113 tx=16), pins released post-done/post-stop; independent decode of the job VCD 16/16 MATCH. Workbench limit sequence documented ([notes.md](http://notes.md)): debug capture fails on TBs with tasks/initial; waveform-only mode has 512-signal + per-signal sample caps; windowed <code>$dumpon/$dumpoff</code> without <code>run_ticks</code> is the working configuration.
- <b>Findings vs prior evidence</b> ([report.md](http://report.md) §7): P1 <code>uart-max16.json</code> golden has an EMPTY tx list (not a 16-byte UART program) — S2 uses the G2.04-verified C128 16-byte TX program; P2 G3.03 BEGIN envelope pin policy 0/0/0/0 (G3.05 uses the G1.03 §5 baseline); P3 B15→B16 (above); C128 UART is MSB-first (G2.04); requests low-nibble-first on the G1.03 nibble bus; sticky latches on any non-OK status (error→STAT→RECOVER→retry is the legal sequence); STAT run\_ticks is lossy (checker uses the terminal tap).

<b>Evidence</b>: <code>evidence/G3/g305-end-to-end-2026-11-15/</code> (commit eb3e4fc): [report.md](http://report.md) §1–§10, scenarios/, out/ (per-scenario log+VCD+verdict), tb/, rtl/ (B16), tools/ + goldens, images/, chipsim-corroboration/, [PROGRESS.md](http://PROGRESS.md), manifest.sha256 (100 entries, clean; VCD/vvp git-ignored per repo convention, hashes in manifest).

<b>Owner actions (Notion UI)</b>: set G3.05 WP Status → Done; (pending) G3.06 CD-1/CD-2 sign-off; ADR states unchanged.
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