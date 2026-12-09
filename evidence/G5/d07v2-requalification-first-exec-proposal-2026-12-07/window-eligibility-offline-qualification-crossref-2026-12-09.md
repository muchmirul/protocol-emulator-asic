# D07-v2 GA3 — window-eligibility cross-reference against the offline qualification (2026-12-09, ANALYSIS ONLY; no implementation; no new grant claimed)

**Purpose:** tie the deterministic offline qualification first pass (2026-12-09, commits `c11c1d5` + `ce44dfd`; `runs/`) to the [window-eligibility analysis](window-eligibility-analysis-2026-12-08.md) (2026-12-08). This is a read-only cross-reference: it adds the measured values the offline run produced to the window-eligibility record and states what the run does and does not establish. It changes nothing: no code, no fixtures, no new runs, no card change. It claims no new grant.

## 1. What the offline qualification established (2026-12-09)

`psaw_checker.py` ran the six-case deterministic offline (pre-STOP) suite once, first outcomes final (`runs/program-record.json`, SHA `a1afbd8d…`). All six cases **MATCH** the corrected PSAW contract; expected stops honored (Check B terminates its check; Check C terminal guard drift); **no unexpected STOP**. The run uses only the unchanged pinned r1 (`ef803601…`) and r2 (`79c14f98…`) on the pinned saved B17 GA3 capture and its derived fixtures (T2/T3/T4/T6).

## 2. Uninterrupted waveform coverage — the §3 boundary, confirmed with measured values

The window-eligibility analysis §3 claims that, in the pinned saved B17 capture, the proven-restriction boundary is met **exactly**: T* = X − 22,000·P and a = X. The S1 (baseline) offline run **measures** these values from the pinned capture and confirms the claim:

| quantity | window-eligibility §3 (claimed) | S1 offline run (measured) | match |
|---|---|---|---|
| E (r1 run entry) | 56,225,000 ps | r1 `run_entry_ps` = **56,225,000** | ✓ |
| X (r1 run exit = uo[6] fall) | 1,183,075,000 ps | r1 `run_exit_ps` = **1,183,075,000** | ✓ |
| $finish | 4,186,600,000 ps | r1 `finish_ps` = **4,186,600,000** | ✓ |
| T* (pin_oe[0] drop, peer driving low) | 83,075,000 ps | r2 W1 `peer_driven=[83075000]`, W2 `T*=83075000ps` | ✓ |
| a (ALERT rise) | 1,183,075,000 ps (= X) | r2 W4 `alert_rises=[1183075000]` | ✓ |
| 22,000·P | 1,100,000,000 ps | r2 W4 `delta=1100000000ps = 22000 periods` | ✓ |
| **boundary** T* = X − 22,000·P | 83,075,000 = 1,183,075,000 − 1,100,000,000 | **83,075,000 = 1,183,075,000 − 1,100,000,000** | ✓ exactly |
| a = X | 1,183,075,000 = 1,183,075,000 | **1,183,075,000 = 1,183,075,000** | ✓ exactly |

So the offline run **confirms, with measured values, the window-eligibility §3 claim that the pinned B17 capture sits exactly on the proven-restriction boundary**: every VCD value/edge r2 consumes in W1–W6 lies inside Phase-0's covered interval [E, X], and the pre-STOP expiry verdict (W1–W6, BD1–BD2, T5) is adjudicable on this capture. S1 r1 **ACCEPT** (Phase-0 fail-closed knownness over [E, X]) and S1 r2 **29/29** (control mode) are consistent with the window-eligibility analysis §1 (r1 covers [E, X]; r2 searches [lo, $finish], lo = E + P).

## 3. Same-attempt T5 alignment — NOT ADJUDICATED in every case

Two distinct "T5" must not be conflated:

- **pre-STOP T5 predicate** (bench-debug consistency: WAITEND.ticks == ALERT tick (run-relative) + 1) — one of r2's 29 control-mode predicates, part of the pre-STOP verdict. S1 (baseline): **pass**. S4 (known-wrong-timing T4): **fail** (with W4/W5/W6; 25/29) — the injected fault is detected, as intended.
- **candidate T5 adjudication** (the D07-v2 candidate's STOP adjudication) — **separate** from the pre-STOP verdict, and it **requires a same-attempt alignment record**. The offline run is **offline / pre-STOP** and uses the pinned saved B17 capture (and derived fixtures), not a candidate attempt; it **does not produce a same-attempt candidate alignment record**. Therefore the **candidate T5 remains NOT ADJUDICATED in every case** (S1, S2, S3, S4; Check B/C have no behavior verdict). This is the named residual gap for full GA3 requalification, unchanged by the offline run.

The offline run therefore **does not adjudicate the D07-v2 candidate** and **does not** supply the same-attempt alignment record the candidate STOP adjudication needs.

## 4. Tooling soundness (supports the window-eligibility assumptions)

The remaining cases confirm the pinned tools behave as the window-eligibility analysis assumes:
- **S2 (incomplete tail T2):** behavior **NOT ADJUDICATED — not PASS** (tail unverified; recorded divergence) — the run does not overclaim coverage past the recorded extent.
- **S3 (missing landmark T3):** r1 **REJECT rc3** (fail-closed on the missing `$finish` landmark); r2 NOT RUN.
- **S4 (known-wrong-timing T4, corrected 0x10):** r2 **rc1**, W4/W5/W6/T5 (pre-STOP) **FAIL** (25/29) — **sensitivity** (an injected timing fault is detected).
- **Check B (Class B T6):** r1 **rc1** TOOL ERROR (INVOKED, NO JSON) — **bounded** Class B handling; expected stop terminates Check B only.
- **Check C (guard B1, wrong digest):** **GUARD DRIFT** before any tool — the guard fires as specified; expected terminal stop.

## 5. What this does and does not establish

**Establishes:** the window-eligibility §3 boundary is met exactly on the pinned B17 capture, confirmed with measured values from the offline run; the pre-STOP expiry verdict is adjudicable on that capture; the verification tooling is sound (sensitivity, fail-closed, bounded Class B, guard).

**Does not establish:** the D07-v2 candidate (candidate T5 NOT ADJUDICATED; same-attempt alignment record ABSENT); uninterrupted dump coverage for a **candidate** attempt (the offline run is on the pinned saved capture, not a candidate capture); or any native/candidate execution result.

## 6. Boundary

Analysis only: no code edits, no tests, no replays, no native or candidate execution, no trace generation, no fixture/RTL/baseline change, no card change, no C3, no gate move, no push, no disclosure or release. Pins unchanged (r1 `ef803601…`, r2 `79c14f98…`, capture `246e9e90…/1ba2ea61…/d91c33d8…`). B17 frozen `57c21a7`; D07-v2 uninstalled; Glasgow C3 owner-reserved; combined-transfer attempt unused. The window-eligibility analysis §4 decision options (Option A record-only / Option B implementation / advisor-defined covered window) remain open for the execution review; **no decision is made here** and **no new grant is claimed**. `goal.complete()` not called.

## 7. Correction (2026-12-09) — §2 overstates coverage; §3 boundary confirmed only arithmetically

**Superseded claim (from §2):** the heading "Uninterrupted waveform coverage" and the sentence *"every VCD value/edge r2 consumes in W1–W6 lies inside Phase-0's covered interval [E, X], and the pre-STOP expiry verdict (W1–W6, BD1–BD2, T5) is adjudicable on this capture."*

**Why it is corrected:** that sentence conflates two distinct things. (a) The **§3 arithmetic boundary** (T* = X − 22,000·P, a = X) **is** confirmed by the S1 measured values in the §2 table — that part stands. (b) **Uninterrupted waveform coverage is NOT established** by the offline run, for two stated reasons:
1. **W4's uniqueness scan spans [lo, $finish], beyond Phase-0's covered [E, X]** — the exact residual the window-eligibility analysis §3 already states ("W4's uniqueness count spans [lo′, $finish] — beyond X′. r2 silently drops X/Z there"). The ALERT edge *a* lands at X (inside [E, X]), but the "exactly once" count is evaluated over [lo, $finish], so knownness of that count is not proven by Phase-0.
2. **S2 (incomplete tail) demonstrates r2 returns 29/29 without the tail:** S2 r1 **ACCEPT** with `vcd_last_marker_ps` = 1,183,125,000 < `finish_ps` = 4,186,600,000, yet r2 raw **rc0 29/29** (recorded divergence; behavior **NOT ADJUDICATED — not PASS**, tail unverified). So r2's 29/29 is **not** a proof of uninterrupted coverage to $finish.
3. The S1 recorded **extent** [0, $finish] (1,007 markers) is first-to-last, **not** proven gap-free.

**Corrected statement:** the offline run confirms, with measured values, that the pinned B17 capture sits **exactly on the §3 proven-restriction boundary** (T* = X − 22,000·P, a = X). The pre-STOP expiry verdict (W1–W6, BD1–BD2, T5) is **adjudicable on this capture under that proven restriction**, with the W4 beyond-X′ uniqueness-count residual **stated, not papered over**. The offline run does **not** establish uninterrupted dump coverage (S2 divergence; §3 residual; extent ≠ coverage) and does **not** qualify D07-v2 (candidate T5 NOT ADJUDICATED; §3). §5 already states the offline run does not establish uninterrupted coverage for a candidate attempt; §2's stronger wording is superseded by this correction.

**Effect:** no change to the six-case MATCH results, the first-outcome records, the pins, the holds, or the gate. This narrows one analytical sentence to what the evidence supports. The window-eligibility §4 decision options remain open for the execution review.
