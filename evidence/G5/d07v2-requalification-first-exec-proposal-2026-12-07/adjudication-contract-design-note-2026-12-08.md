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

---

## 10. Amendment (2026-12-08, per the GA3 execution review of ad5e128c; records-only)

This amendment appends the corrected rules and paper expectations. It **supersedes** §2 P2/P3, §3, the §4 table rows for W5/W6, §5, and §7 M5 where they conflict; §1–§9 remain preserved as written. No code or run-card change, no controls generated or run; all pins unchanged (verified at handoff: capture `246e9e90…`/`1ba2ea61…`/`d91c33d8…`, r2 `79c14f98…`, note `79742a67…`, tip ad5e128c tracked-clean).

### 10.1 Strict seed, accepted bounds, pre-window, same-timestamp (corrects §2 P2)

- **Strict seed (P2′).** The state the checker consumes is the **last strict predecessor**: for an edge at time t, the last VCD event for that signal with time **< t** (r2:151–153 `val_strict_before`; the drop test at r2:240–242 uses the preceding parsed event). An event **at** lo′ (or at E′) being known does **not** make its predecessor known: at lo′ = E′, an update at E′ can be known even when its predecessor is unknown or missing, and that predecessor can change W1/W4 and W1's peer qualification. Corrected rule: for each counted signal s, **every edge consumed by a count or predicate must have a known last strict predecessor, with no x/z event for s in (pred.t, edge.t]** — the predecessor must be the actual pre-edge state, **proven from the same VCD stream the checker consumes; r2 bridging a dropped X/Z is not relied on**. Within K = [E′, X′], P1's fail-closed known-throughout supplies exactly this. If the strict predecessor of a candidate edge is unknown or absent: that edge is **not countable** as a 1→0 / 0→1 transition; the count proceeds over countable edges; a resulting count of 0 is **NOT ADJUDICATED** (the required transition may exist with unproven pre-state — evidence incomplete), never PASS and never a bare FAIL for absence.
- **Accepted bounds.** The count span of W1 and W4 is **[lo′, hi′] inclusive** at both ends, exactly as the pinned r2 implements it (`lo_ps <= t <= hi_ps`, r2:240, r2:255).
- **[E′, lo′) exclusion (P4′ — checked, not assumed).** The contract does **not** semantically assert that no release can occur in (E′, lo′) (that would be an unproven DUT property). Instead: **P4′ (pre-window scan, recorded per capture):** the VCD is scanned for known pin_oe bit0 1→0 drops in [E′, lo′); expected none. A **known** drop found there contradicts the single-stretch/run-window premise → the pre-STOP verdict is **NOT ADJUDICATED** (premise broken; the drop is recorded as a design finding for review; it is **not** merged into the W1 count). An x/z in [E′, lo′) preventing the scan → NOT ADJUDICATED.
- **Conflicting writes at one timestamp (P5′ — fail-closed).** Parser/event-ordering rule both checks consume: events are consumed in **VCD file order**; the parser retains all known-value events, including multiple events at one timestamp in file order; a same-timestamp consecutive 1→0 pair is counted by the pinned r2 as a drop at that timestamp (r2:240–242). **P5′ (single-write-per-timestamp, recorded per capture):** each counted signal has **at most one** value change per timestamp in [E′, hi′]. If a signal has ≥2 distinct value changes at one timestamp (e.g. 01→00→01): the intra-timestamp transition sequence is file-ordered but physically unproven → **fail-closed: edges at that timestamp are ambiguous → dependent verdicts (W1/W4 counts if the timestamp lies in the span; W5/W6 if it is T*/a) are NOT ADJUDICATED**; the ambiguity is recorded. Net-state (last-write-wins) is deliberately **not** adopted, since it would silently drop a possibly real transition.

### 10.2 Tail coverage and capture trust (corrects §2 P3, §3)

- **P3′ (tail + coverage), recorded per capture:**
  - (a) **Reaches:** the final VCD time marker **≥ hi′** (the log `$finish` ps value) — the paired waveform reaches the end of the run;
  - (b) **Knownness:** every VCD event in (X′, hi′] for the five counted signals is known, or absent; any x/z event in the tail = unverified;
  - (c) **Continuity:** the trace is not truncated — `$dumpvars` present, all five counted signals + uo declared, timescale 1 ps (P0).
- **A complete no-event tail** — (a) and (c) hold and (b) is vacuous (no events after X′) — is a verified tail. **A shortened tail** (final marker < hi′; the trace ends before $finish) makes the capture **untrusted**: every verdict depending on (final marker, hi′] is **NOT ADJUDICATED**, and the truncation is recorded. An empty tail is therefore **not** enough when the trace is truncated. The saved B17 final marker equals the log finish — **control evidence only** (§10.6); candidate captures must record (a) independently.
- **Capture-trust hierarchy (corrects §3 discipline):**
  - **Trusted capture** = P1 ∧ P2′ ∧ P3′(a,c) ∧ P4′ ∧ P5′ all recorded.
  - In a **trusted** capture, a **missing** required event/landmark (no countable drop, no ALERT rise, no WAITEND line, no STOP frame, no BUDGET line, no `$finish`) is **complete evidence of absence → FAIL**. An **x/z at a required state** (a consumed edge's pre-state, a, the release at a) is **evidence incomplete → NOT ADJUDICATED**.
  - In an **untrusted** capture (truncated, missing declaration, bad timescale, missing `$dumpvars`), missing landmarks are **missing evidence in an incomplete capture → NOT ADJUDICATED**, never FAIL; the defect is recorded and no pre-STOP verdict is issued.
  - The §3 rule stands: complete valid evidence of wrong timing or a missing/duplicate **required** event in the count span = **FAIL, never relabeled NOT ADJUDICATED to avoid FAIL**; incomplete evidence = **NOT ADJUDICATED, never PASS**.

### 10.3 W5 / W6 / W7 corrections and dependencies (corrects §4)

- **W5** (r2:263–281) covers the **open** interval **(T\*, a)** — events strictly between T\* and a — **plus** the value at-or-before T\* and the **strict pre-a** sample. It is **not** a hold through the release at a. Table row corrected: violation at a known event in (T\*, a), at-or-before T\*, or at the strict pre-a sample → **FAIL**; any unknown in the required span → **NOT ADJUDICATED**.
- **W6** (r2:285–288): the contract release is a **known 1→0 transition at a** on peer_oe[0]: strict pre-a value = 1 (known — the same strict pre-a sample W5 uses) **and** an event at exactly a with bit0 = 0 (known). Both known and 1→0 → release demonstrated. Pre-a = 0 or post-a = 1 → **FAIL** on complete evidence (release absent or contradicted; the pre-a = 0 case also contradicts W5's strict pre-a requirement and is recorded as a cross-predicate inconsistency). a in the unverified tail or either value unknown → **NOT ADJUDICATED**. Recorded limitation unchanged: the pinned r2 asserts only the post-edge half; the contract's 1→0 definition adds the known pre-edge half from recorded values — no code change.
- **W7** (r2:289–291) is **retained as part of the pre-STOP expiry verdict** (log-derived): 0 STRETCHEND and exactly 1 PEERABORT in the log. Trusted log (complete through `$finish`) → PASS/FAIL on the counts; log truncated or those lines missing due to truncation → **NOT ADJUDICATED** (missing evidence in an incomplete capture), never FAIL.
- **Explicit dependencies** (when W1/W4 cannot supply T\* or a): T\* is supplied only by W1 (a countable drop); a only by W4 (a countable rise). W1 and W4's edge detection are independent (different signals); the delta is joint.
  - W1 NOT ADJUDICATED (T\* unknown) → **W3, W4-delta, W5 NOT ADJUDICATED** (dependency).
  - W4 rise NOT ADJUDICATED (a unknown) → **W4-delta, W5, W6, P6 (§10.5), T5 NOT ADJUDICATED** (dependency).
  - BD1–BD2, T2, W7, T6a, P1–P3 (structural), S-* do not consume T\*/a (log/scenario-derived) and are not dependency-blocked, subject to the trust hierarchy.
  - Dependency NOT ADJUDICATED is recorded with the missing input, distinct from direct NOT ADJUDICATED (unknown evidence).

### 10.4 T5 corrections (corrects §5)

- **The pinned T5 (r2:320–322) is not exact.** It compares `(a − T0)//P − rs` with `we.ticks − 1` using floor division. An off-grid a gives the same quotient: on the saved B17 control, a+1 ps = 1,183,075,001 gives (a − T0)//P = 23,661, unchanged — the pinned T5 would **pass** an off-grid a.
- **Contract T5 (exact) — a contract change, NOT unchanged r2 behavior:** contract T5 passes iff **(a − T0) % P == 0 AND (a − T0)//P − rs′ == we′.ticks − 1** — a on the bench clock grid AND its grid index equal to the log wait-limited tick minus one. The run record evaluates it from **recorded values** (a from r2's W4 detail; rs′ from R-run; we′.ticks from BD1) — no code change needed for record adjudication; implementing it in the checker would be a separate code grant. When W3 (T\* on-grid) and the W4 delta (a − T\* = 22,000·P exact) pass, a is on-grid automatically (T\* + integer multiple of P); the grid conjunct is then redundant with W3∧W4 — recorded as such; the **alignment** conjunct remains independent.
- **Capture/tick alignment must be established separately; a known a is not calibration.** Contract T5 is ADJUDICATED only when a is known **and** the candidate capture's log-tick ↔ waveform-time alignment is established by a **recorded proof**: an observed (event, bench-deterministic tick number, waveform time) triple satisfying t == T0 + tick·P exactly, from a bench event **outside the T\*/a chain**. B17's E′ = T0 + (rs′ − 1)·P and its T5 pass are **control observations of the bench's tick structure, not candidate calibration**. No recorded alignment proof → **T5 = NOT ADJUDICATED** even with a known and on-grid.

### 10.5 Position predicate and M5 correction (corrects §4/§7)

- **P6 (within-RUN position, declared):** **a ≤ X′** — the expiry ALERT edge lands within or before RUN exit. Declared as an explicit pre-STOP predicate (consistent with the saved B17 control where a = X′). P6 is evaluated when a is known; a in the unverified tail → NOT ADJUDICATED. Edge position relative to X′ was previously left unaddressed by the W1–W6 set (the expiry semantics are the T\*→a delta and the single-stretch structure); P6 is the contract's declared within-RUN requirement.
- **M5 corrected (both edges specified):** the original M5 moved only T\*, which does not force a wrong delta. Corrected M5: the OE drop at T\* in (X′, hi′] **and** the ALERT rise at a = T\* + 22,000·P also in (X′, hi′], tail fully known (P3′ holds). Expected: W1/W4 counts complete (1 drop, 1 rise); W4 delta exact → PASS contribution; W5/W6 on the merits (known tail); **P6 → FAIL** (a > X′, complete known evidence — a known timing miss). M6 (missing ALERT, tail known) stands: **FAIL** — complete evidence of absence in a trusted capture.

### 10.6 Paper expectations (each follows from the specified observations; only known complete evidence can pass)

1. **Strict seed at lo′ = E′.** Observation: first pin_oe event in [lo′, hi′] at lo′, known value 0; last event strictly before lo′ is x/z (or absent). Expected: the lo′ edge is not countable as 1→0; with no other countable drop, W1 = **NOT ADJUDICATED** (pre-state unknown — evidence incomplete); not FAIL (the transition's absence is not complete evidence), not PASS.
2. **Ambiguous same-tick values.** Observation: peer_oe writes 01→00→01 within one timestamp t0 in (T\*, a), all else known. Expected: P5′ violated at t0 → W5 at t0 and W6 (if a = t0) **NOT ADJUDICATED**; the ambiguity recorded; unaffected verdicts proceed on the merits.
3. **Shortened tail vs complete no-event tail.** Observation A: final VCD marker < hi′ (trace ends before log $finish). Expected: capture untrusted → W1/W4 (span reaches hi′) **NOT ADJUDICATED**; truncation recorded; no pre-STOP verdict. Observation B: final marker = hi′, no counted-signal events in (X′, hi′]. Expected: tail verified (complete no-event) → counts complete → verdicts proceed on the merits (e.g. 1 drop, 1 rise, exact delta, P6 holds → PASS contributions).
4. **Known timing miss.** Observation: T\* and a both known (in K or verified tail), a − T\* = 22,001·P. Expected: W4 **FAIL** (wrong timing, complete known evidence) — never NOT ADJUDICATED.
5. **Off-grid T5.** Observation: a known = 1,183,075,001 ps (a+1 ps off-grid on the B17 control values), we.ticks = 22,537, rs′ = 1125. Expected: pinned r2 T5 (`//`) **passes** (same quotient — the defect demonstrated); contract T5 (exact): (a − T0) % P = 1 ≠ 0 → **FAIL** on the control capture (alignment established by control; complete known evidence). On a candidate capture without a recorded alignment proof → **NOT ADJUDICATED** (alignment conjunct unmet).
6. **W7 and missing-log handling.** Observation A (trusted complete log): STRETCHEND count = 1, PEERABORT = 1. Expected: W7 **FAIL** (complete evidence: stretch ended, contradicting held-to-fault). Observation B: log truncated (no `$finish`, PEERABORT absent by truncation). Expected: capture untrusted → W7 **NOT ADJUDICATED** (missing evidence in an incomplete capture), not FAIL.

### 10.7 Recorded B17 control values (static, read-only, from the pinned saved capture at this handoff)

- P3′(a): final VCD marker = 4,186,600,000 = log `$finish` (control).
- P3′(b): tail (X′, hi′] = (1,183,075,000, 4,186,600,000]: pin_oe 0 events; peer_oe 0; peer_val 0; alert 0; observed_pins_g 1 known event at 1,183,125,000 ps (0xFF); **no x/z in the tail** → tail verified on the control capture.
- P4′: no known pin_oe bit0 1→0 drop in [E′, lo′) = [56,225,000, 56,275,000) (interval empty of drops).
- P2′: last strict predecessor before E′ is known for all five counted signals (pin_oe: 0 @ 75,000 ps; peer_oe: 0 @ 0 ps; peer_val: 0 @ 0 ps; observed_pins_g: 255 @ 125,000 ps; alert: 0 @ 0 ps); pin_oe has one known event at E′ (value 0).
- P5′: no same-timestamp distinct changes for any counted signal in [E′, hi′].
- W1 seed: last pin_oe event before T\* = 83,025,000 ps, value 1 (bit0 driving), known; no x/z in (83,025,000, 83,075,000] → the T\* drop is a proven 1→0 (pre-edge one period earlier).
- W6: peer_oe strict pre-a = 82,125,000 ps, value 3 (bit0 = 1); exactly one event at a = 1,183,075,000, value 0 (bit0 = 0), known → the release 1→0 at a is fully known on the control capture.
- uo[6]: rises at [56,225,000] ps, falls at [1,183,075,000] ps (confirms E′/X′).
- Contract T5 on the control: (a − T0) % P = 0 and (a − T0)//P − rs = 22,536 = we.ticks − 1 → passes on the control (control observation, not candidate calibration).

### 10.8 Reaffirmations and acceptance

V1–V5 remain **observations**; they do **not** pass the candidate framed STOP verdict; STOP adjudication remains a separate future step with its own grant. Acceptance per the delegation: each §10.6 expected outcome follows from its specified observations under the corrected rules; only known complete evidence can pass; the candidate STOP remains separate. No controls generated or run. Boundary: records-only — no code or run-card change, no tests/replays, no native/candidate execution, no hardware, no baseline/fixture change, no gate move, no push, no disclosure or release; pins unchanged; B17 frozen; C3 owner-reserved; the distinct combined-transfer attempt conditional and unused; no `goal.complete()`.
