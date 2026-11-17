# G2 acceptance runbook (v0.1-draft, 2026-11-10)

Purpose: the exact, deterministic sequence to execute the moment the owner
accepts the G2 gate. This document is in the repo so it survives context
compaction; memory is not required. **Execute nothing here before explicit
owner acceptance of the G2 gate** (Notion = decision authority).

## 0. Trigger

Owner accepts the G2 gate (G2 stage page state moves off "Blocked", or the
owner states acceptance in the session). Immediately:

1. Re-query the stage-gate data source to confirm the state change; record
   the acceptance with timestamp in docs/work-log.md (append-only).
2. Append a one-line acceptance note to the Notion G2 stage page
   (3f8c71b6-0183-8168-98a8-dad3876e1550) via notion-update-page
   insert_content at start.
3. Proceed to section 1 in order.

## 1. Owner decisions to apply (4 items, in order)

### D1 — Gate acceptance (owner action; we only record it)
Owner sets the G2 stage state. We record it (section 0, step 1 above); we do not set state.

### D2 — ADR-001 approval
- Notion ADR-001 page 3f8c71b6-0183-81e5bb77c37f668f7eac: owner moves the
  record off "NOT SELECTED" (Status property) — agent may not change record
  states without owner instruction.
- Agent inserts at page start: "ACCEPTED (2026-11-<dd>): C128 128-bit
  descriptor engine selected as the provisional architecture baseline;
  20 MHz clock, 256 B FF image store, 16 B/16 B FF buffers, no SRAM.
  Work repo commit <HEAD at execution; gate package from 4272f9d onward>. Reopen triggers per record body."
  (fill date at execution)

### D3 — Record items
1. **info.yaml tiles**: `tiles: "6x4"` -> `tiles: "8x4"` (the confirmed
   8x4 tile baseline; official rules confirmed 2026-11-09). Edit + commit
   in the work repo. Pre-state verified 2026-11-10T14:40Z: info.yaml line
   12 is exactly `  tiles: "6x4"`.
2. **Obsolete cmos5l branch**: delete local branch `cmos5l` (b86a2a7,
   tracked template/cmos5l) — `git branch -D cmos5l`; the template remote
   stays (used for template provenance). Commit: none needed (branch op).
   Pre-state verified 2026-11-10T14:40Z: branch at b86a2a7 tracking
   template/cmos5l; remotes origin + template as listed.
3. **Push approval — work repo**: `origin` =
   https://github.com/muchmirul/protocol-emulator-asic.git; `main` is ahead
   of origin/main by all G2 evidence + gate package + G3 preparation
   commits (range 4272f9d..cdb28fb at writing; confirm the exact set at
   execution with `git log --oneline origin/main..HEAD`). Push only on
   explicit owner approval: `git push origin main`.
   Verified 2026-11-10T14:24Z (git fetch): origin/main = 6293e0c
   (unchanged since clone), HEAD 895c55d is 27 commits ahead, 0
   behind — a clean fast-forward; re-verify at execution if the
   window is long.
4. **Push approval — G2.05 experiment repo**:
   /home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110,
   commits 494ed1e + 521dc01; **no remote configured** — owner must supply
   the remote URL (or approve local-only retention) before any push.
   Pre-state verified 2026-11-10T14:48Z: single branch `main` at 521dc01,
   no tags; on URL supply: `git remote add origin <URL> && git push -u
   origin main`.

### D4 — Notion G2 WP status sync (owner action)
Owner sets the G2 WP Status properties (agent may not change record states
without owner instruction). Table ready for execution (statuses fetched
2026-11-10T14:47Z):

| WP | page | Status now | Status target | evidence (work repo unless noted) |
|---|---|---|---|---|
| G2.01 | 3f8c71b6-0183-8140-89b5-f88f87d82319 | Done | Done (no change) | evidence/G2/g201-completion-2026-11-09/ |
| G2.02 | 3f8c71b6-0183-8184-8e04-f4454f44ef9b | In progress | Done | evidence/G2/g202-mapping-2026-11-09/ (6/6 PASS) |
| G2.03 | 3f8c71b6-0183-814e-a013-e8219e0cf7d3 | In progress | Done | evidence/G2/g203-mapping-2026-11-09/ (5/6; UART RX drift retained as evidence per acceptance) |
| G2.04 | 3f8c71b6-0183-81ce-8f30-c864e1a7149e | In progress | Done | evidence/G2/g204-candidate-c-2026-11-09/ (6/6 + 3/3 PASS) |
| G2.05 | 3f8c71b6-0183-8190-8a7b-ecf2812f5bf2 | In progress | Done | G2.05 repo report-synthesis.md + c128/runs/physical-01 |
| G2.06 | 3f8c71b6-0183-81e3-889f-d0ccdb663d23 | In progress | Done | evidence/G2/g206-comparison-2026-11-10/ (comparison + clock-memory-selection) |
| G2.07 | 3f8c71b6-0183-8195-8356-e710552341ba | Blocked | Done | evidence/G2/g207-baseline-2026-11-10/ + docs/architecture-spec-v1.0-draft.md + docs/operation-config-contract-v1.0-draft.md |

The G2 stage page already carries the owner action item noting this.

## 2. Post-acceptance sequence (agent-executed, in order)

1. **Apply D3 record items** (info.yaml 8x4, cmos5l branch delete) and
   commit; push per D3.3/D3.4 if approved.
2. **Finalize ADR-002 / ADR-003** (drafts committed: docs/adr/ADR-002.md
   "Baseline protocol operating cases", docs/adr/ADR-003.md "Memory, clock
   and tile configuration", both D03 9-field format): owner review; on
   approval the agent inserts the acceptance note at the Notion ADR-002 /
   ADR-003 page starts and the owner moves the records off "Proposed".
   These fix the operating case and the memory/clock/tile configuration
   that G3.05/G3.06 run against.
3. **Baselined G3.01**: promote
   docs/g301-operation-test-matrix-v0.1-draft.md to the G3.01 baseline
   (v1.0-baseline commit on WP start), then build the operation test suite
   from it using the G2 C128 assets (assembler
   examples/g2-connected-model/candidate-c/assemble.py, TB harness, chipsim
   hdl flow). G3.01 acceptance: the suite covers every matrix row and
   passes on the committed RTL.
4. **After G3.01 — G3.02 / G3.03 / G3.04 (parallelizable per the official
   dependency graph; each depends only on G3.01)**:
   - **G3.02 reset-safe storage and loader hardware** (acceptance: load
     through external interface; length/address/entry limits checked;
     incomplete images cannot start; reset clears validity; pin usage
     matches the contract): integrate the C128 image store (256 B) + TX/RX
     buffers with the G1.03 load path (BEGIN_IMAGE/WRITE_IMAGE/COMMIT with
     arch/version/length/entry/CRC checks); implement the G1.06 reset path
     (2-stage rst_n release, async OE release GAP-1, rst_n reach GAP-2,
     release sequencing GAP-3, reset clears seal/commit validity) + tests.
   - **G3.03 programming tools and host loader** (acceptance: golden
     encodings and error cases pass; format version and byte order
     explicit; generated image accepted by the real loader model; commands
     documented): G1.03 loader RTL — frame parser, CRC16 engine (init
     0xFFFF, poly 0x1021, check "123456789" -> 0x29B1), 9-opcode state
     machine, 16/256/512-cycle response budgets, DISCOVER constants, START
     key C3 3C + START_PENDING, host-gap timeout 65536; remove the G2.05
     uio[4:7] host multiplexing (G1.03 pin map is normative); assembler
     golden encodings + documented format version/byte order + command
     documentation; generated images validated against the real loader
     model.
   - **G3.04 pin, timer, buffer and crossing paths** (acceptance: reset
     and fault pin states checked; timer boundaries and buffer empty/full
     behavior match specification; asynchronous paths and synchronization
     latency documented): unit suites per the G3.04 analysis (pin
     reset/fault states, timer boundaries, buffer empty/full), crossing
     inventory baselined, ena handling implemented (GAP-5).
5. **G3.05 integrate reset-load-run UART transmission (no backdoor)** —
   execute the test plan docs/g305-end-to-end-test-plan-v0.1-draft.md
   (scenarios S1..S10: reset state + DISCOVER; golden
   load-commit-start-execute-status with 16-byte UART transmission and
   framing/timing checks; BAD_CRC; incomplete-image start; bad START key;
   BUSY_RUN; reset mid-run; fault mid-run; ena deassert; host-gap
   timeout). Acceptance: reset-load-commit-start-execute-status works via
   external interface; checker verifies framing and timing; no testbench
   backdoor memory initialization.
6. **G3.06 run integrated implementation checkpoint** (acceptance:
   complete design remains within the qualified allocation and clock
   assumptions, or a documented corrective decision reopens architecture;
   no unsupported area/clock claim): synthesis + PnR of the G3-integrated
   design at 8x4 (pattern: G2.05 c128 full PnR — zero DRC, 418,112 um^2,
   clean STA, Magic DRC 0); if out of allocation, draft the corrective
   ADR that reopens architecture (owner decision).
7. **G3.07 review the programmable implementation** (acceptance: stage
   checklist reviewed; hardware, software, verification and physical
   status reported separately; known limitations and required changes
   recorded): G2.07 review pattern (self-review recorded, not human
   certification — G0 precedent) with the four separate status reports.

## 3. Reference IDs (for determinism)

- Notion tools: notion-fetch {id}, notion-update-page {page_id,
  command: insert_content, content, position: {type: start}},
  notion-query-data-sources (stage gates:
  collection://b6c2b9c5-6ecd-4f98-bde1-7b8905ef8a76; work packages:
  collection://7ad58721-c149-4291-a23b-aeecb6cf597d).
- Pages: MASTER 3f8c71b6-0183-8101-840c-f744c4af3f58; G2 stage
  3f8c71b6-0183-8168-98a8-dad3876e1550; ADR-001
  3f8c71b6-0183-81e5bb77c37f668f7eac; G3 stage
  3f8c71b6-0183-815db7fad73fb2be2550; G3.01
  3f8c71b6-0183-8141bcf5f2b30d2dd8e8; G3.02
  3f8c71b6-0183-8171a5c9f53205b1115a; G3.03
  3f8c71b6-0183-81f0a812ccba4beae86e; G3.04
  3f8c71b6-0183-8152a8b9f80a05d9e963.
- Repos: work repo /home/dev/protocol-emulator-asic (origin
  muchmirul/protocol-emulator-asic); G2.05 experiment repo
  /home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110
  (no remote).
- Key docs: g2-gate-decision-brief.md, change-record.md, docs/adr/ADR-001.md, docs/adr/ADR-002.md, docs/adr/ADR-003.md,
  architecture-spec-v1.0-draft.md, operation-config-contract-v1.0-draft.md,
  g301/g302/g303/g304 v0.1-draft analysis docs, interfaces.md (G1.03),
  reset-recovery.md (G1.06).

## 4. What this runbook does NOT do

- Does not change any Notion state (gate state, ADR status, WP status) —
  owner actions only.
- Does not push anything without explicit owner approval (D3.3/D3.4).
- Does not start G3 work before the gate acceptance (section 0 trigger).
