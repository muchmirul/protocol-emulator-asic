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
Owner sets the G2 stage state. We record (step 0 above); we do not set state.

### D2 — ADR-001 approval
- Notion ADR-001 page 3f8c71b6-0183-81e5bb77c37f668f7eac: owner moves the
  record off "NOT SELECTED" (Status property) — agent may not change record
  states without owner instruction.
- Agent inserts at page start: "ACCEPTED (2026-11-<dd>): C128 128-bit
  descriptor engine selected as the provisional architecture baseline;
  20 MHz clock, 256 B FF image store, 16 B/16 B FF buffers, no SRAM.
  Work repo commit <4272f9d..e5c6079>. Reopen triggers per record body."
  (fill date at execution)

### D3 — Record items
1. **info.yaml tiles**: `tiles: "6x4"` -> `tiles: "8x4"` (the confirmed
   8x4 tile baseline; official rules confirmed 2026-11-09). Edit + commit
   in the work repo.
2. **Obsolete cmos5l branch**: delete local branch `cmos5l` (b86a2a7,
   tracked template/cmos5l) — `git branch -D cmos5l`; the template remote
   stays (used for template provenance). Commit: none needed (branch op).
3. **Push approval — work repo**: `origin` =
   https://github.com/muchmirul/protocol-emulator-asic.git; `main` is 15
   commits ahead of origin/main at writing (4272f9d, 9e7eded, 3d25758,
   57690a8, 2d12f77, b8b6c00, 5ad7b73, 6351ec2, e3b2759, fa6e7d4, b65d48f,
   03658dc, e5c6079, c651856 runbook, f754db1 work log; confirm at
   execution with `git rev-list --count origin/main..HEAD`). Push only on
   explicit owner approval: `git push origin main`.
4. **Push approval — G2.05 experiment repo**:
   /home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110,
   commits 494ed1e + 521dc01; **no remote configured** — owner must supply
   the remote URL (or approve local-only retention) before any push.

### D4 — Notion G2 WP status sync (owner action)
Owner sets the G2 WP Status properties; agent supplies (on request) the
per-WP target status + evidence pointer table. The G2 stage page already
carries the owner action item noting this.

## 2. Post-acceptance sequence (agent-executed, in order)

1. **Apply D3 record items** (info.yaml 8x4, cmos5l branch delete) and
   commit; push per D3.3/D3.4 if approved.
2. **Baselined G3.01**: promote
   docs/g301-operation-test-matrix-v0.1-draft.md to the G3.01 baseline
   (v1.0-baseline commit on WP start), then build the operation test suite
   from it using the G2 C128 assets (assembler
   examples/g2-connected-model/candidate-c/assemble.py, TB harness, chipsim
   hdl flow). G3.01 acceptance: the suite covers every matrix row and
   passes on the committed RTL.
3. **After G3.01 — G3.02 / G3.03 / G3.04 (parallelizable per the official
   dependency graph; each depends only on G3.01)**:
   - G3.02 reset path: implement the G1.06-compliant reset path in the
     integration RTL — 2-stage rst_n release, async OE release on fault/stop
     (GAP-1), rst_n reach into the core (GAP-2), release sequencing with
     outputs held through the first two edges (GAP-3) — + tests.
   - G3.03 G1.03 host loader: frame parser, CRC16 engine (init 0xFFFF,
     poly 0x1021, check "123456789" -> 0x29B1), 9-opcode state machine,
     16/256/512-cycle response budgets, DISCOVER constants, START key C3 3C
     + START_PENDING, host-gap timeout 65536; remove the G2.05
     uio[4:7] host multiplexing (G1.03 pin map is normative); programming
     tool for the full begin_load -> image_we -> tx_we -> seal -> arm ->
     start path.
   - G3.04 pin/timer/buffer/crossing: unit suites per the G3.04 analysis
     (pin reset/fault states, timer boundaries, buffer empty/full),
     crossing inventory baselined, ena handling implemented (GAP-5).
4. **G3.05 end-to-end (no backdoor)**: full G1.03 host path load -> seal ->
   arm -> start -> run -> read, no $readmemh / backdoor memory init;
   pattern: G2.05 end-to-end TB reworked onto the G1.03 loader.
5. **G3.06 physical checkpoint**: synthesis + PnR of the G3-integrated
   design at 8x4; pattern: G2.05 c128 full PnR (zero DRC, 418,112 um^2,
   clean STA, Magic DRC 0).
6. **G3.07 stage review**: G2.07 review pattern (self-review recorded, not
   human certification — G0 precedent).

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
- Key docs: g2-gate-decision-brief.md, change-record.md,
  architecture-spec-v1.0-draft.md, operation-config-contract-v1.0-draft.md,
  g301/g302/g303/g304 v0.1-draft analysis docs, interfaces.md (G1.03),
  reset-recovery.md (G1.06).

## 4. What this runbook does NOT do

- Does not change any Notion state (gate state, ADR status, WP status) —
  owner actions only.
- Does not push anything without explicit owner approval (D3.3/D3.4).
- Does not start G3 work before the gate acceptance (section 0 trigger).
