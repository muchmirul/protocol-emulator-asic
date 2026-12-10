# Owner decision checklist (records-only snapshot, 2026-12-09, basis tip `3776062`)

Every item below is authorization-held. Each lists what is being decided, the
options, and what the decision unblocks. No item here grants itself authority.

1. **G5.03 `83c29e6` one-shot boundary attempt (LEN-fixed wire verification).**
   - Ready state: package execution-ready — 12/12 pins verified at tip `915f13f`,
     one-shot runner `run_once.sh` + read-only supervisor `review_receipts.sh` +
     `reconcile.py` prepared, reserved attempt directory absent (rechecked 2026-12-09).
   - Options: (a) chipsim ASIC-root route — needs the maintainer fix first (server
     currently routes to the `mcp-workbench` fixture only); (b) one new
     pi-durateam regular job with a fresh brief — clean path; (c) authorized
     `amend` on `9f187c30` — fresh brief, invalidates prior verification.
     Plain `resume` is **not recommended**: it preserves the exhausted 3/3
     correction budget (schema readback `e7cab35`).
   - Unblocks: REQ-014/REQ-016 wire evidence, G5.03 closure input.
2. **DISCOVER `nominal_clock_hz` correction (candidate-only).**
   - Change: `8'hD0` → `8'h2D` at `candidates/d07-v2/src/g303_nibble_host.sv:276`;
     recompute DISCOVER CRC (expected trailer `e0 00`); verify LEN 18, 28 wire
     bytes, all other 11 §5 fields byte-identical. B17 stays frozen.
   - Unblocks: spec-conforming DISCOVER capability fields for future G5.03
     evidence and for G6/G7.
3. **MCP maintainer issue-report route.**
   - Three delivery attempts failed (2026-12-09): the family messaging API routes
     only to active sibling sessions; `chipsim dev` and `pi durateam dev` are
     dormant (`isSessionActive=false`). Needs an owner-provided route, an
     intermediary, or the sessions activated.
4. **G5.05 qualified held-out protocol selection.**
   - No qualified held-out candidate exists (tracker *Blocked*; REQ-025
     baseline-identity-only). Needs a new selection/grant: post-freeze protocol,
     not previously implemented, generic loaded program.
   - Unblocks: G5.07 clause 2 ("held-out result checked against freeze").
5. **G5.06 acceptance.**
   - The 28-row requirement-to-evidence delta (incl. the DISCOVER capability-field
     addendum) is ready for review at
     `evidence/G5/g506-closure-prep-2026-12-09/requirement-evidence-delta.md`.
     Decision: accept, or direct changes.
   - Unblocks: G5.07 clause 1 ("required evidence reviewed").
6. **G5.01 acceptance.**
   - Held; REJECT stands. Needs an explicit owner disposition.
7. **Waiver-record clarification.**
   - Awaiting owner: confirm the scope of scoped waiver 1/3 and the open
     deferrals 2/4/5 as recorded in the G5.04 closure.
8. **G6 execution / G7 release grants.**
   - Handoffs ready: G6.01 electrical/constraint (`71e450f`), G6.05 watchdog
     (`7f4baea`), G6.06/G7.01–G7.07 drafts in Backlog. Execution and release are
     authorization-held per the owner rule (no native execution, push or release
     without explicit per-check authorization).

**Dependency order (for planning):** 3 (route) → 1 (route or job grant) → G5.03
closure input → 5 (G5.06 acceptance) → 4 (held-out) → G5.07 → 8 (G6/G7). Item 2
can land any time before the next G5.03 wire evidence is taken.

---

## Addendum 1 (2026-12-09, tip `ab167bf`)

Item 4's state changed this date (superseded claim: "no qualified held-out
candidate exists"). PS/2 was triaged (commit `4ac039e`) and its corrected
static rework completed (commit `ab167bf`,
`evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-corrected-static-2026-12-09/`):
all three 2026-12-03 advisor gaps fixed (device-clocking A' with a real host
ACK transaction; full 11-edge device clock in B' incl. stop=release and the
clock-qualified ACK; gap 3 confirmed a report error — corrected initial config
passes the frozen start-policy) and the tick-level B17 model replay passes
21/21 (rc=0). PS/2 is now a **statically qualified** (model-level,
source-conformant) held-out candidate. The owner action remaining for item 4
is **ratification of the PS/2 selection** (G4.07-D5); HDL/native execution of
the corrected images remains a separate authorization. Items 1, 2, 3, 5–8 are
unchanged as of this addendum. Verification at addendum time: tip `ab167bf`,
37 pi-durateam jobs (25 verified / 10 blocked / 2 cancelled, zero in flight),
designated maintainer sessions still inactive.
