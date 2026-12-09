# D07-v2 GA3 requalification — next native run proposal (run-card) — 2026-12-09

**Status:** PROPOSAL. Owner grant 2026-12-09 ("do all the recommended") authorizes the bench/instrumentation modification (Phase A) and the native run (Phase B) described here, scoped to closing the named bench gap and adjudicating candidate T5 under the advisor's evidence contract. **No push, no C3 access, no combined-attempt spend. B17 remains frozen (`57c21a7`); D07-v2 install is scoped by the run and is candidate work.**

**Governing contract:** `advisor-evidence-contract-review-2026-12-09.md` §3 (attempt bundle) + T5 record requirements + §4 (named bench gap). This run-card is the concrete plan to satisfy that contract.

## A. Phase A — bench/instrumentation modification (closes the named gap)

The current bench cannot record the contract without modification. The modification adds, **to the same attempt**:

1. **Sequenced monitor / event ledger** covering the consumed signals (RUNNING, RUNSTART, release/enable state, terminal state/fault transition, ALERT source, WAITEND, clock) with transition semantics, **reconciled with the VCD** (same signals, same transitions, same ordering). This is the **continuity/coverage proof**; a clock-only sentinel is explicitly insufficient. It must cover `[E', $finish]` (and the actual `[lo', $finish]` search) and record **X/Z, ordering, same-tick conflicts, and gaps explicitly**.
2. **Run manifest** (new artifact) pairing the hashes of source/bench/image/scenario/tool pins + argv/cwd + raw VCD/log/stdout/stderr/rc to **one run ID** with **acquisition timestamp, completion timestamp, and writer completion** (the complete raw dump is kept through the independently logged finish).
3. **Tick<->timestamp alignment record**: binds each log tick index (RUNSTART tick, WAITEND ticks, BUDGET/FRAME/RESPEND ticks) to its VCD waveform timestamp (ps) in the same attempt; records **actual timescale, clock origin/period, and observed start/terminal clock edges**.
4. **T5 fact record** (same-attempt, timestamped): RUNNING rise, RUNSTART, release/enable state, terminal state/fault transition + ALERT source, WAITEND sample time, exit cause, core ticks. **WAITEND.wt (guard only) is kept separate from WAITEND.ticks.** Tick-index/log offsets are labeled as such.

## B. Phase B — native run (single guarded pass, no retry)

1. Build Phase A (bench + monitor/ledger + manifest + alignment + T5 record). Pin the modified bench (record its SHA).
2. Run the GA3 scenario **natively** (single guarded pass, no retry), retaining the **complete raw dump through the independently logged finish**.
3. Emit the run manifest + event ledger + alignment record + T5 fact record.
4. Run r1 + r2 (pinned) against the bundle; record first outcomes.
5. **Adjudicate per the contract:**
   - Establish **uninterrupted RUN, stable up, unique fresh expiry, and no competing terminal cause independently**, then apply exact modulo/quotient timing.
   - **An ALERT edge, end marker, or paired hashes alone prove none of these.**
   - **Missing/ambiguous evidence => NOT ADJUDICATED (not a pass); a real mismatch on independently complete evidence => FAIL.**
   - **A new shorter search window changes the oracle; it does not qualify the unchanged r2.**
6. Candidate T5 verdict + dependent uniqueness/hold/release checks recorded from the same-attempt bundle.

## C. Out of scope / holds
- No push, no C3 access, no combined-attempt spend.
- B17 frozen; D07-v2 install is candidate-scoped by this run (the G5.03 closure path).
- Framed STOP remains a separate host-visible verdict.
- `5205d06f` remains the Dec 8 reconciliation, not new authority.

## D. Sequencing
Phase A (bench modification) -> pin -> Phase B (native run) -> adjudicate. G5.03 closure (D07-v2 install + test) reuses the same attempt-bundle + instrumentation.
