# D07-v2 GA3 — bounded offline qualification plan (2026-12-08)

**STATUS: OFFLINE QUALIFICATION PLAN — RECORDS ONLY.** This is the single bounded
offline plan requested by the advisor's GA3 review of the §10 amendment (commit
`acbee2e1`): it resolves the four open gaps together. No code, run-card, fixture,
RTL, baseline, or tool change is made or implied by this document; no control is
generated or run; no native or candidate execution of any kind; no alignment proof
is executed (a designated means is stated, not performed). All pins unchanged
(verified at this handoff: tip `68c7288f` tracked-clean; capture `246e9e90…` /
`1ba2ea61…` / `d91c33d8…`; r2 `79c14f98…`; amended note `f22e02ad…`).

## 1. Gaps resolved (per the advisor's review of `acbee2e1`)

1. **G1 — uniqueness:** one countable edge does not prove uniqueness if another
   possible edge has an unknown predecessor.
2. **G2 — preflight/trust contradiction:** the §10.2 trust hierarchy contained a
   path (untrusted + missing landmarks = NOT ADJUDICATED) that would require the
   fail-closed preflight to ACCEPT captures it REJECTS for missing landmarks.
3. **G3 — T5:** independent timing alignment is still required; known `a` is not
   calibration.
4. **G4 — STOP:** candidate framed STOP conformity still needs a separate verdict.

## 2. C1–C2 — full countability for uniqueness (resolves G1; supersedes the
§10.1 countability wording for count-based verdicts)

- **C1 (countability, unchanged from §10 P2′):** an edge of a signal at time t is
  **countable** iff its last strict predecessor (last VCD event for that signal
  with time < t) is known (not x/z) and no x/z occurs in (pred.t, t], proven from
  the same VCD stream the checker consumes.
- **C2 (uniqueness condition — new):** a count-based verdict (W1 = exactly one
  pin_oe bit0 drop; W4 = exactly one alert rise; W7 = exactly 0 STRETCHEND /
  1 PEERABORT) is **established only if every edge of the target signal within
  its count span is countable** (full countability). If any edge in the span is
  not countable: the recorded count over countable edges is a **lower bound
  only**; the verdict is **NOT ADJUDICATED**, recorded as “k of n edges
  countable” — **never PASS, never a bare FAIL**.
- **Advisor's case, made explicit:** one countable drop at T* plus one other
  possible drop whose predecessor is unknown → the second edge is uncountable →
  W1 is NOT ADJUDICATED (the recorded count of 1 is a lower bound, not a proof
  of uniqueness).
- **B17 control (recorded, from the pinned saved capture at `acbee2e1` §10.7):**
  full countability holds for all five counted signals over [E′, hi′] (every edge
  has a known strict predecessor; no x/z anywhere in the span) — so the control
  capture's W1/W4/W7 counts are established, not lower bounds.

## 3. C3–C5 — preflight/trust consistency (resolves G2; supersedes the §10.2
trust hierarchy)

- **C3 (gate semantics):** the preflight r1 (Phase 0) is the **sole entry gate**
  to adjudication. A capture is adjudicated only if the preflight **ACCEPTs**
  (rc 0). No other path to a verdict exists.
- **C4 (missing landmarks — new):** a capture missing a required **landmark**
  (the uo[6] RUNNING window, the required log lines, $finish, dump
  declarations/timescale) **fails Phase 0**: preflight **REJECT (rc 3,
  fail-closed)** → **no adjudication verdict is produced**; the run record is
  **PREFLIGHT REJECT (class: <landmark>)** and the run stops. The §10.2 outcome
  “untrusted + missing landmarks = NOT ADJUDICATED” is **deleted**: the
  NOT ADJUDICATED label is **not** applied to missing-landmark captures.
- **C5 (revised trust hierarchy — supersedes §10.2):**
  - Preflight **REJECT** (any P0–P4 failure, including missing landmarks) →
    **no verdict** (pre-Phase-0 stop; PREFLIGHT REJECT record).
  - Preflight **ACCEPT** + a required **event** absent within the trusted,
    complete capture (e.g., no pin_oe drop anywhere → no T*; no alert rise → no
    a) → **FAIL** (complete evidence of absence in a trusted capture).
  - Preflight **ACCEPT** + x/z at a required state within the span →
    **NOT ADJUDICATED** (incomplete evidence within a trusted capture; **never
    PASS**; closes nothing).
- **Consistency (recorded, not re-run):** the preflight r1's fail-closed
  acceptance set (known RUNNING window from uo[6]; known values at entry and
  through the window; required lines present; explicit header allow-list) is
  exactly the trusted-capture condition (P1 ∧ P2′ ∧ P3′(a,c) ∧ P4′ ∧ P5′).
  Consequently: (i) no capture the preflight rejects can produce a verdict
  (C3/C4); (ii) no capture the preflight accepts is treated as untrusted (C5).
  The contradiction the advisor identified — rules that would require the
  preflight to accept what it rejects — is removed by C4's deletion of the
  untrusted-missing path and C3's sole-gate semantics.
- **Tiering made explicit:** *landmarks* (preflight's jurisdiction) → REJECT, no
  verdict; *required events* (checker's jurisdiction, inside a trusted capture)
  → FAIL; *x/z at required states* (inside a trusted capture) → NOT ADJUDICATED.

## 4. C6–C8 — T5 independent timing alignment (resolves G3; supersedes the
§10.4 adjudication status)

- **C6 (adjudication condition — tightened):** T5 is adjudicated only when all
  hold: (a) `a` is known (W4 rise, countable per C1); (b) the **contract T5**
  arithmetic holds on recorded values: (a − T0) % P == 0 AND (a − T0)//P − rs′ ==
  we′.ticks − 1; (c) an **independent timing-alignment proof** is on record: a
  (bench event, bench-recorded tick, waveform time) triple from a bench event
  **outside the T*/a chain** with t = T0 + tick·P exactly, where the
  bench-event ↔ tick association is recorded from the bench source or the
  fixture ABI — **not inferred from this one B17 capture**.
- **C7 (current status — stated, not left open):** no valid alignment proof is
  on record. Therefore **T5 = NOT ADJUDICATED for any candidate capture under
  the current record** — never PASS, never FAIL. The B17 control T5 pass (and
  the E′ = T0 + (rs′ − 1)·P observation) remain **control observations of bench
  tick structure, not candidate calibration** (reaffirmed). A known `a` is not
  calibration (reaffirmed).
- **C8 (designated means — stated, NOT executed by this plan):** the alignment
  proof is to be established, if at all, by a **bench-source alignment proof**
  from the pinned TB generator (`evidence/G5/g501-adversarial-seeded-2026-11-19/tb/gen_tb_g501.py`,
  SHA `bfac9365…`) plus the pinned host wrapper
  (`candidates/d07-v2/src/g303_nibble_host.sv`): identifying one bench event
  whose deterministic tick (as logged) and deterministic waveform time (as
  driven) both fall **outside the T*/a chain** (candidate: the uo[6] RUNNING
  rise relative to the `RUNSTART tick=N` log line — the B17 control shows
  uo[6] rising at T0 + (rs′ − 1)·P, one period before the logged RUNSTART tick;
  the source must record *why*, not just *that*), producing the C6 triple. This
  is a bounded follow-up records step requiring the advisor's go-ahead; it is
  **not** performed in this plan, and no conclusion is drawn from the control
  observation alone.

## 5. C9 — candidate STOP separation (resolves G4; reaffirmed, unchanged)

- **C9:** V1–V5 remain unconditional **records only** and do **not** pass the
  candidate framed STOP conformity verdict. STOP adjudication is a **separate
  future step with its own grant**; this plan does not modify, authorize, or
  presuppose it. P2 (state = STOPPED) remains a structural check common to both
  modes.

## 6. Supersession map (plan clause → §10 clause superseded)

| Plan | Supersedes in `adjudication-contract-design-note-2026-12-08.md` |
| --- | --- |
| C2 | §10.1 countability wording as applied to W1/W4/W7 uniqueness verdicts (count over countable edges alone is no longer a verdict when countability is partial) |
| C3, C4, C5 | §10.2 capture-trust hierarchy (the “untrusted + missing landmarks = NOT ADJUDICATED” row is deleted; sole-gate semantics and tiering replace it) |
| C6, C7 | §10.4 T5 adjudication status (tightened to require the C6(c) independent alignment proof; current status stated as NOT ADJUDICATED) |
| — | §10.1 C1-equivalent seed rule, §10.2 P3′ tail/coverage, §10.3 W5/W6/W7/dependencies, §10.5 P6/M5, §10.6 paper expectations, §10.7 control values: **unchanged** |

## 7. Boundary (what this plan does and does not do)

- **Does:** state the corrected rules (C1–C9) that resolve G1–G4 together; record
  the B17 control countability fact; state the T5 status; designate (not
  perform) the alignment-proof means; map supersessions.
- **Does not:** any code/run-card/fixture/RTL/baseline/tool change; generate or
  run any control; execute anything native or candidate (or offline beyond
  reading the pinned records); perform the C8 source proof; move any gate; push,
  disclose, or release. Pins unchanged. B17 frozen at `57c21a7`. C3
  owner-reserved. The separate combined-transfer attempt remains conditional and
  unused. **Checker implementation is NOT approved by this plan or anything in
  this document** — it remains a separate future grant. **Native GA3 and
  candidate-mode execution are NOT approved** — separate future grant(s).
  `goal.complete()` not called.

## 8. Follow-up steps (stated, not executed)

1. Advisor review of this plan (this document is the next-review input).
2. If approved: the C8 bench-source alignment proof as a bounded records step
   (one separately named note; pins unchanged), or the advisor's direction to
   leave T5 NOT ADJUDICATED indefinitely.
3. Checker implementation of C1–C9 (with the existing pinned r2 as the base)
   under its own separate grant — including the r2 post-edge-only W6 limitation
   noted at §10.3.
4. Candidate execution (two invocations under the §5.2 envelope) only under a
   separate explicit grant, applying the Phase-0 gate (C3–C5), full
   countability (C2), and the T5 status (C7) as recorded.
