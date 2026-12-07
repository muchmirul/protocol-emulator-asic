# D07-v2 GA3 — adjudication contract design note (2026-12-08, RECORDS-ONLY, separately named)

**Status:** produced under the advisor's delegated approval (2026-12-08) on the GA3 execution review of `49d51ecc` ("window coverage not established… Option A as written is not approved; no Option B implementation is approved now"). Records work only: no code or card edits, no scripts/checkers/replays, no new traces, no simulations, no hardware, no candidate or B17 changes, no gate movement, no push, no disclosure or release. The original analysis (`window-eligibility-analysis-2026-12-08.md`, commit `49d51ecc`) and all prior reports are **preserved unchanged**; this note corrects and supersedes its §2–§4 where they conflict, and is the single design record for the next review. All pins unchanged (r1 `ef803601…`, r2 `79c14f98…`, capture `246e9e90…`/`1ba2ea61…`/`d91c33d8…`, fixtures, candidate, baseline).

## 1. Corrections to the original analysis (per the execution review)

1. **T5 is not log-only.** r2:320–322: T5 compares log `WAITEND.ticks` with the **VCD** ALERT edge `a` (`alert_tick_rel = (a − T0)//P − rs`). The original §2 table misclassified it. T5 is a cross-stream check whose waveform side is the expiry ALERT edge.
2. **W1's uniqueness count also spans [lo, $finish].** r2:240–247 counts pin_oe bit0 1→0 drops over `lo_ps..hi_ps` (hi = $finish, r2:230), testing each against the **preceding parsed state** (`po_vv[i-1]`). The original §3 treated W1 via the T* position alone; the count span is the same issue as W4's (r2:255–261). Both counts consume the post-RUN tail outside Phase-0 knownness.
3. **B17's `lo = E + P` is a property of that one capture, not an unconditional candidate-capture proof.** lo′ is log-derived (RUNSTART tick), E′ is VCD-derived (uo[6] rise); their relationship is cross-stream and must be a per-capture condition, not an assumption.
4. **W6 checks a post-event value, not a demonstrated 1→0 release.** r2:285–288 takes the first peer_oe event at exactly `a` and asserts bit0 == 0. Run card v3 asks for *release* at expiry; release is the pair (pre-edge peer_oe[0]=1, post-edge peer_oe[0]=0). W6 alone establishes only the second half.
5. **Bounding an expected endpoint is not enough.** The original restriction (T* ≤ X′ − 22,000·P) bounds where the expiry edges fall; it does not make the count spans, the seed state, or the tail known. The contract below does that via preconditions + verdict discipline.

## 2. Exact window contract (WC-1)

Per candidate capture, with all quantities **measured and recorded in the run record** (no cross-stream inference):

- **E′** = uo[6] (host RUNNING) first 0→1 rise on the VCD; **X′** = its 1→0 fall (Phase-0 preflight r1, fail-closed: single rise, single fall, known-0 baseline, required bits known at entry and throughout).
- **K = [E′, X′]** — the Phase-0 known interval.
- **lo′** = T0 + rs′·P (r2:231; T0 = 25,000 ps, P = 50,000 ps — bench constants) from the log RUNSTART tick rs′.
- **hi′** = $finish (r2:230) from the log.
- **Count span of W1 (r2:240–247) and W4 (r2:255–261): [lo′, hi′]** — as the pinned r2 implements it. The post-RUN tail **(X′, hi′] is deliberately NOT covered by Phase 0**; it is **verified per capture by precondition P3** (below), not silently dropped. This is the "excluded or verified" answer: it is **verified or the dependent verdicts are NOT ADJUDICATED** — it is never assumed.

**Preconditions (all recorded in the run record; the pre-STOP expiry verdict is ADJUDICATED only when all hold):**

- **P1 (Phase 0):** preflight r1 ACCEPTs the candidate capture → K = [E′, X′] is known for the required signals (pin_oe, peer_oe, peer_val, observed_pins_g, alert, uo) fail-closed (known at entry and throughout; any X/Z gap, missing signal, malformed or ambiguous value → REJECT).
- **P2 (seed at the lower bound):** **lo′ ≥ E′**. Then the pre-edge seed state for every counted signal — the last VCD event at or before lo′ — is known: it is either an event inside [E′, lo′] ⊆ K or the same last event at-or-before E′ that P1 pins known. This proves the seed consumed by W1's drop test (`po_vv[i-1]`), W4's rise test (`al_vv[i-1]`), and W1's peer strict pre-edge sample. If lo′ < E′ the seed is unproven (cross-stream misalignment) → dependent verdicts NOT ADJUDICATED. B17: lo = E + P satisfies P2 on that capture — recorded, not assumed.
- **P3 (tail verification):** in (X′, hi′], for each of the five counted signals, every VCD event is **known** (no x/z) — or there are no events. A tail with any x/z event is **unverified**. P3 is a knownness condition only; what a verified tail *contains* is decided by the verdict discipline (§3): a real extra transition in a verified tail is complete FAIL evidence, not a NOT ADJUDICATED escape.

A VCD value/edge at time t ∈ [lo′, hi′] is **known** iff t ≤ X′ (P1 ∧ P2) or t > X′ (P3).

## 3. Verdict discipline (FAIL / NOT ADJUDICATED / PASS) — the controlling rule

1. **Complete evidence decides on the merits.** When P1–P3 all hold, every value the pinned r2 consumes in the count span is known. A predicate whose complete evidence contradicts its requirement is **FAIL** — including wrong timing (delta ≠ 22,000·P with a, T* known), an absent required event (0 drops / 0 rises), or a duplicate required event (≥2 drops / ≥2 rises). **Complete valid evidence of wrong timing or a missing/duplicate required event must never be relabeled NOT ADJUDICATED to avoid a FAIL.**
2. **Incomplete evidence is never PASS.** When the predicate's evidence is incomplete — X/Z inside its required span, unproven seed (P2 fails), unverified tail (P3 fails), missing line or signal — the predicate is **NOT ADJUDICATED**. NOT ADJUDICATED is an outcome, not a pass: it closes nothing, does not count toward acceptance, and is recorded with the exact reason (which precondition failed, which span/values are unknown).
3. **PASS** requires the predicate's requirement met on known evidence with P1–P3 recorded. A full pre-STOP PASS (all of W1–W6, BD1–BD2, T5 adjudicated PASS) supports only the **pre-STOP per-wait expiry verdict**. Candidate framed STOP conformity is separate (§6); V1–V5 do not pass it.

## 4. Per-predicate outcomes (absent / duplicate, early / late, unknown / uncovered)

| predicate | evidence complete (P1–P3 hold) | evidence incomplete |
|---|---|---|
| **W1** (r2:240–247) exactly one driven OE drop; measures T* | 1 drop → T* = that drop (known). 0 drops → **FAIL** (missing). ≥2 drops → **FAIL** (duplicate) — including a second drop in a verified tail. | P2 or P3 fails → **NOT ADJUDICATED** (seed or tail unknown; a hidden or spurious second drop cannot be excluded). r2's raw count does not decide. |
| **W3** (r2:249–252) T* on 50 ns grid | T* known → PASS/FAIL on the arithmetic. | T* unknown → **NOT ADJUDICATED**. |
| **W4** (r2:255–261) exactly one ALERT rise; a − T* = 22,000·P exactly | 1 rise and delta exact → PASS contribution. delta ≠ 22,000·P (a, T* known) → **FAIL** (wrong timing — early or late, complete evidence). 0 rises → **FAIL** (missing). ≥2 rises → **FAIL** (duplicate). | P2 or P3 fails (a or T* unknown, e.g. a > X′ with unverified tail) → **NOT ADJUDICATED**. |
| **W5** (r2:263–281) continuity over (T*, a] | Violation at a known event → **FAIL**. No violation → PASS contribution. | Any part of (T*, a] unknown → **NOT ADJUDICATED** (e.g. a > X′, tail unverified). |
| **W6** (r2:285–288) release at a | Contract "release" = pre-edge peer_oe[0]=1 (from the W5 knownness chain) AND post-edge peer_oe[0]=0 (r2's check) with an event at exactly a. Both known: 1→0 → release demonstrated; post = 1 → **FAIL** (no release, complete); pre = 0 → **FAIL** (peer not holding — contradicts W5, complete). | a in unverified tail → **NOT ADJUDICATED**. Recorded limitation: r2 as pinned asserts only the post-edge half; the contract's release definition adds the pre-edge half from the knownness chain. No code change made. |
| **BD1–BD2, T2, T6a, P1–P3 (structural), S-*** | Log/structural, no VCD edges → adjudicated on log evidence (present/absent, exact/incorrect). | Line missing → the affected predicate FAILs on absence per r2 (complete evidence of absence in the log) — no NOT ADJUDICATED here; these do not consume X/Z. |
| **T5** (r2:320–322) WAITEND.ticks == ALERT tick (run-relative) + 1 | See §5. | a unknown → **NOT ADJUDICATED**. |
| **V1–V5** (candidate records) | Recorded only; no assertion. They do **not** pass candidate STOP conformity (§6). | — |
| **I1** (inferred E) | Recorded as inference, not adjudicated (r2 semantics). | — |

## 5. T5 — the tick-to-waveform relationship it needs

T5 asserts `we.ticks == (a − T0)//P − rs + 1`, i.e. **a = T0 + (rs′ + we′.ticks − 1)·P exactly**. That is the proven tick-to-waveform relationship T5 requires: the ALERT edge must fall **exactly on the bench clock grid** (first posedge T0, period P) **one period after the last wait-limited run-relative tick**. On the saved B17 capture this holds exactly (a = 1,183,075,000 = 25,000 + (1125 + 22537 − 1)·50,000; alert_tick_rel = 22,536 = we.ticks − 1) — **a single-capture observation, NOT a candidate alignment proof; candidate alignment is not inferred from it.** Contract treatment: T5 is ADJUDICATED only when `a` is known (t ≤ X′ via P1∧P2, or via P3); then T5 passes or fails on the two known quantities. If `a` is unknown, T5 is **NOT ADJUDICATED**. (A T5 FAIL with a known a is complete cross-stream misalignment evidence — FAIL, never relabeled.)

## 6. Candidate framed STOP conformity — separate

P2 (post-STOP STATUS state = STOPPED) is structural and asserted in both modes. **V1–V5 are records only and do NOT pass candidate framed STOP conformity.** STOP adjudication is a separate future step with its own grant; nothing in this contract, WC-1, or any pre-STOP verdict settles it.

## 7. Proposed offline control matrix (PAPER ONLY — not constructed, not run)

Construction and execution require a separate grant. Columns: input, precondition expectation, expected per-predicate verdict, expected outcome. All inputs would be hash-pinned synthetic or saved captures in a fresh output location; negative inputs archived as named text copies per the preflight-r1 practice.

| ID | input (description) | P1–P3 | expected verdict |
|---|---|---|---|
| M1 | saved B17 GA3 capture (positive control) | P1 ✓ (r1 ACCEPT, 30aca16f); P2 ✓ (lo = E + P, recorded); P3 to be **recorded at execution** from the saved trace tail (not assumed) | pre-STOP block ADJUDICATED **PASS** (r2 control 29/29 replay-verified at afccc6a); rc 0. If P3 records unverified → W1/W4 NOT ADJUDICATED on the B17 control (would itself be a review finding) |
| M2 | synthetic: alert x/z event inside (X′, hi′] | P3 ✗ (unverified tail) | W4 (and W1 if pin_oe affected) **NOT ADJUDICATED** — never PASS; demonstrates why raw r2 counts cannot stand without the precondition record |
| M3 | synthetic: second ALERT rise in (X′, hi′], all values known | P3 ✓ (verified tail) | W4 **FAIL** (duplicate required event, complete evidence — must NOT become NOT ADJUDICATED) |
| M4 | synthetic: log RUNSTART tick inconsistent with uo[6] rise such that lo′ < E′ | P2 ✗ (seed unproven) | W1/W4 **NOT ADJUDICATED**; demonstrates the cross-stream condition is per-capture |
| M5 | synthetic: OE drop at T* > X′, tail fully known | P1–P3 ✓ | count complete; W4 delta evaluated on known a → **FAIL** (late expiry edge, complete evidence) |
| M6 | synthetic: no ALERT rise anywhere, tail fully known | P1–P3 ✓ | W4 **FAIL** (missing required event, complete evidence) |
| M7 | synthetic: a known but a ≠ T0 + (rs + we.ticks − 1)·P | P1–P3 ✓ | T5 **FAIL** (cross-stream misalignment, complete evidence) |

## 8. Intended first-result / no-retry procedure (for the future granted execution)

Fresh output location; all inputs hash-pinned (tools, captures, scenario, fixtures); each matrix case executed **once**, in order; the **first** result per case recorded verbatim as final (per-case invocation, input/tool SHAs, stdout, stderr, rc, verdict, and the P1–P3 precondition record). **Stop** on the first guard drift (pin/revision mismatch), parser error, or result differing from the expected column — no fixes, no second run under the same grant; return for review with Git and Notion read back. Early outputs preserved as-is; unavailable items marked, never reconstructed.

## 9. Boundary (held)

Records-only: no code or card edits (this note is a design record, not a card change), no scripts/checkers/replays, no new traces, no simulations, no hardware, no candidate or B17 changes, no gate movement, no push, no disclosure or release. Pins unchanged. C3 owner-reserved. Combined-transfer attempt conditional and unused. B17 frozen. G5.01 acceptance held. No `goal.complete()`.
