# G5.03 D07-v2 install+test — pi-durateam regular-job run-card (PROPOSAL, not submitted) — 2026-12-09

**Status:** PROPOSAL. Prepared to dispatch via the **pi-durateam MCP** (primary tool per owner directive
2026-12-09) the moment the owner confirms (1) the G5.03 install option (a/b/c, see
`ga3-rerun-t5-adjudication-2026-12-09.md` + work-log 2026-12-09) and (2) routing via pi-durateam.
**Not submitted.** No job ID. This is a records-only artifact.

## Why pi-durateam (not chipsim)
- The only live chipsim connection is bound to the fixture root (`/home/dev/chipsim-projects/mcp-workbench`),
  not this ASIC repo. A separate client connection for the ASIC root is required (owner action) — confirmed
  absent via `mcp.list_connections()` 2026-12-09.
- pi-durateam **regular jobs** run in the project cwd with objective/constraints/authorizedActions/tools/criteria
  + an independent reviewer — the correct vehicle for a bounded, grant-scoped native re-evaluation.
- The chipsim *evaluator* (evolution mode) is only available on the fixture connection; not usable for the ASIC DUT.

## Prerequisites (owner decisions, both open)
1. **G5.03 install option:** (a) install on the candidate's own length convention (record the §4
   incompatibility as a known limitation), (b) fix the D07-v2 length byte first (new revision → re-adjudicate), or
   (c) defer the install. **This run-card assumes (a).** For (b) the objective becomes "fix the response length
   byte to the §4 convention, recompile, re-run the no-progress check + re-adjudicate T5." For (c) this job is
   not dispatched.
2. **Routing:** owner confirms pi-durateam is the vehicle (vs. registering a second chipsim connection).

## Job brief (pi-durateam `job_submit`, regular mode)
- **requestId:** `g503-d07v2-install-noprogress-20261209` (stable; reuse on retry)
- **brief.kind:** `coding`
- **brief.cwd:** `/home/dev/protocol-emulator-asic-qwen`
- **objective:** Install the D07-v2 candidate (`candidates/d07-v2/src/`, 7 files, SHA-pinned) as the active
  candidate and re-evaluate the G5.03 host no-progress-at-65,536-edges check on D07-v2 (the reset/deselect/
  handshake path changed vs B17; `g303_nibble_host.sv:449-462`). Run the three directed witnesses (partial
  DISCOVER request; DISCOVER response under full backpressure; START response last nibble withheld) and confirm
  the link blocks at exactly edge 65,536 (saturating check at 65,535). Retain the complete raw dump + log.
  Record a run manifest (source/bench/tool pins + argv/cwd + raw SHAs + rc). Do NOT modify B17 (`57c21a7`), the
  documented interface, or any frozen evidence.
- **constraints:**
  - "B17 frozen `57c21a7` is read-only; do not edit, install into, or re-freeze it."
  - "D07-v2 install is candidate-scoped; do not promote, release, or change the baseline."
  - "Do not modify the documented interface §4, any timing constant, or the frozen bench/fixture."
  - "Single guarded pass per directed witness; no retry; retain the first outcome as-is."
  - "No push, no C3 access, no combined-attempt spend, no hardware run."
- **authorizedActions:** `["read", "edit", "execute"]` (edit is limited to the candidate install + the new
  no-progress bench copy; execute is the iverilog/vvp native run).
- **tools:** `["read", "grep", "find", "ls", "edit"]`
- **criteria:**
  - `{"id":"noprogress-partial-discover","description":"Partial DISCOVER request: link blocks at exactly +65,536","command":[...]}`
  - `{"id":"noprogress-backpressure","description":"DISCOVER response under full backpressure: link blocks at exactly +65,536","command":[...]}`
  - `{"id":"noprogress-start-withheld","description":"START response last nibble withheld: link blocks at +65,536, state STOPPED, image/arm invalidated","command":[...]}`
  - `{"id":"manifest-complete","description":"Run manifest present with source/bench/tool pins + argv/cwd + raw SHAs + rc=0","command":[...]}`

## Out of scope / holds
- TX16 (deferred); host-receiver timing study (pending decision); G4.06 PPA (needs GPU + separate grant);
  full Path B requalification (G5.01 149-case, G5.02 formal, G5.04 all gaps, G4.05 budgets) — each is a separate
  bounded grant.
- The §4 wire-compat incompatibility is recorded as a known limitation (option a), not fixed.

## Boundary
No push, no C3, no combined-attempt, no hardware. B17 frozen. D07-v2 candidate-scoped. This run-card authorizes
nothing; it is a dispatch-ready proposal pending the two owner decisions above.
