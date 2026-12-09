# G5.03 test (candidate-scoped) — pi-durateam regular-job run-card (PROPOSAL, not submitted) — 2026-12-09

**Status:** PROPOSAL. A **trimmed** variant of `d07v2-install-test-pi-durateam-run-card-2026-12-09.md`: the
**test-only** half (no install step), runnable as a **candidate-scoped** native run on the D07-v2 DUT in
`candidates/d07-v2/src/`. Dispatch-ready via **pi-durateam** (primary tool per owner directive 2026-12-09).
**Not submitted; no job ID.**

## Grant basis
- Owner grant `c5309d3` (2026-12-09): "(3) G5.03 — owner grants the D07-v2 install + test (execution). Boundary:
  no push / C3 / combined-attempt spend; B17 frozen; D07-v2 candidate-scoped."
- The **test** is explicitly granted. The **no-progress check** exercises the **host link**
  (`g303_nibble_host.sv:449-462`), which is **independent of the wire-compat length-byte defect** (that defect
  affects the documented adapter's reply parsing, not the host-link no-progress counter). So the test can run as
  a **candidate-scoped** run (on the D07-v2 DUT) **without the install step**, within the grant boundary.
- This run-card does **not** install D07-v2; it runs the G5.03 no-progress re-evaluation on the candidate DUT.

## Why this unblocks now (without the install-option a/b/c decision)
- The install-step blocker (wire-compat length byte off-by-one vs §4) does **not** affect the no-progress check.
- So the **test** half can proceed as a candidate-scoped run; the **install** half remains blocked on the
  owner's a/b/c decision (run-card `d07v2-install-test-pi-durateam-run-card-2026-12-09.md`).

## Job brief (pi-durateam `job_submit`, regular mode)
- **requestId:** `g503-d07v2-noprogress-candscoped-20261209` (stable; reuse on retry)
- **brief.kind:** `coding`
- **brief.cwd:** `/home/dev/protocol-emulator-asic-qwen`
- **objective:** Re-evaluate the G5.03 host **no-progress-at-65,536-edges** check on the D07-v2 candidate DUT
  (`candidates/d07-v2/src/`, 7 files, SHA-pinned; `g303_nibble_host.sv:449-462`). Run the three directed
  witnesses (partial DISCOVER request; DISCOVER response under full backpressure; START response last nibble
  withheld) and confirm the link blocks at exactly edge 65,536 (saturating check at 65,535). Compile + run as a
  **candidate-scoped** run (do NOT install D07-v2 as the active candidate; do NOT modify B17 `57c21a7`). Retain
  the complete raw dump + log. Record a run manifest (source/bench/tool pins + argv/cwd + raw SHAs + rc).
- **constraints:**
  - "B17 frozen `57c21a7` is read-only; do not edit, install into, or re-freeze it."
  - "Do NOT install D07-v2 as the active candidate; this is a candidate-scoped run on candidates/d07-v2/src/."
  - "Do not modify the documented interface §4, any timing constant, or the frozen bench/fixture."
  - "Single guarded pass per directed witness; no retry; retain the first outcome as-is."
  - "No push, no C3 access, no combined-attempt spend, no hardware run."
- **authorizedActions:** `["read", "edit", "execute"]` (edit limited to the new no-progress bench copy; execute
  is the iverilog/vvp native run).
- **tools:** `["read", "grep", "find", "ls", "edit"]`
- **criteria:**
  - `{"id":"noprogress-partial-discover","description":"Partial DISCOVER request: link blocks at exactly +65,536","command":[...]}`
  - `{"id":"noprogress-backpressure","description":"DISCOVER response under full backpressure: link blocks at exactly +65,536","command":[...]}`
  - `{"id":"noprogress-start-withheld","description":"START response last nibble withheld: link blocks at +65,536, state STOPPED, image/arm invalidated","command":[...]}`
  - `{"id":"manifest-complete","description":"Run manifest present with source/bench/tool pins + argv/cwd + raw SHAs + rc=0","command":[...]}`

## Out of scope / holds
- The **install** half (blocked on the owner's a/b/c decision — see `d07v2-install-test-pi-durateam-run-card-2026-12-09.md`).
- TX16 (deferred); host-receiver timing study (pending decision); G4.06 PPA (needs GPU + separate grant);
  full Path B requalification (separate bounded grants).

## Boundary
No push, no C3, no combined-attempt, no hardware. B17 frozen. D07-v2 candidate-scoped (NOT installed). This
run-card authorizes nothing; it is a dispatch-ready proposal pending the owner's one-word confirmation
("run the G5.03 test candidate-scoped via pi-durateam").
