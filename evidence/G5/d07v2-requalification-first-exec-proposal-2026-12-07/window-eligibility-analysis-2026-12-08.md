# D07-v2 GA3 — window-eligibility analysis (2026-12-08, ANALYSIS ONLY; no implementation; no new grant claimed)

**Purpose:** prepare the material the execution review needs for the blocker stated in the advisor's GA3 review on 30aca16f (retained in the 5205d06f reconciliation): *"preflight r1 checks known values only over its VCD-derived RUNNING interval, while unchanged r2 searches from its log-derived lower bound until $finish and skips X/Z… Eligibility needs one justified, covered window or a proven restriction on every edge used, and the candidate STOP adjudication is still separate. No implementation is authorized now."* This document is a read-only analysis of the pinned tools and the pinned saved capture, plus decision options. It changes nothing: no code, no fixtures, no runs, no card changes.

## 1. The two windows, exactly as defined by the pinned tools

**Phase-0 preflight r1** (`preflight_capture_r1.py`, SHA `ef803601…`, 30aca16f): derives the RUNNING interval from the **VCD uo[6] (RUNNING) waveform itself** — exactly one 0→1 rise and one 1→0 fall with a known-0 baseline; requires **every** required signal (pin_oe, peer_oe, peer_val, observed_pins_g, alert, uo) to be **known at RUN entry E and to hold known values throughout [E, X] inclusive**, else REJECT (fail closed on X/Z gaps, unknown extensions, compact-form ambiguity). No log timestamp is used for the window (no cross-stream claim).

**r2** (`check_gapA_d07v2_r2.py`, SHA `79c14f98…`; control mode replay-verified at afccc6a, rc 0, 29/29; candidate mode unvalidated by design): `lo_ps = T0_PS + rs * PERIOD_PS` (line 231; T0 = 25,000 ps, P = 50,000 ps — bench constants, lines 72–73), `hi_ps = $finish` (line 227–231); justified in-code as "run is the only executing interval" (line 232). Its VCD parser (`vcd_events`, lines 105–143) **drops all X/Z values silently** (width>1: leading x/z or empty → skip; width 1: anything but 0/1 → skip).

On the pinned saved B17 GA3 capture: **E = 56,225,000 ps** (= T0 + (rs−1)·P, with rs = RUNSTART tick 1125), **lo = 56,275,000 ps** (= T0 + rs·P; lo − E = exactly one period), **X = 1,183,075,000 ps** (uo[6] fall = first ALERT rise), **$finish = 4,186,600,000 ps**. So r1 covers [E, X]; r2 searches [E+P, $finish] — r2's lower bound is one period inside r1's entry, and r2's upper bound extends ≈ 3.0 billion ps past r1's exit.

## 2. Every VCD edge r2 uses (candidate mode), enumerated from source

r2's **VCD** usage is confined to the pre-STOP block W1–W6. All post-STOP and structural checks (S-*, R-*, BD1–BD2, T2, T5, P1–P3, T6a, V1–V5, I1) are **log-derived text lines or scenario/image arithmetic** — no VCD edges — and are therefore outside the VCD-window question. (In candidate mode V1–V5 are records only; the candidate STOP adjudication stays separate, as required.)

| edge (source) | what it is | covered by Phase 0? |
|---|---|---|
| W1 (lines ~237–245): T* = unique pin_oe bit0 1→0 in [lo, hi] with peer actively driving low (strict pre-edge peer_oe[0]=1, peer_val[0]=0) | the expiry stretch-start edge | T* ≥ lo > E is automatic; covered **iff T* ≤ X** |
| W1 strict pre-edge samples: last peer_oe/peer_val event before T* | values just before T* | covered **iff T* ≤ X** (see §3 argument — the "last event before T*" is either inside [E, T*) or is the same last-event-at-or-before-E that Phase 0 pins known) |
| W3: (T* − T0) % P == 0 | clock-grid arithmetic | no VCD edge |
| W4 (lines ~253–259): ALERT rises exactly once in [lo, hi]; a − T* = 22,000·P exactly | the fault/ALERT edge a | covered **iff a ≤ X** |
| W5 (lines ~262–281): continuity over (T*, a) — observed_pins_g[0]=0, peer_oe[0]=1, peer_val[0]=0 at every event in (T*, a), value at-or-before T*, strict pre-edge at a | the stretch-hold interval | (T*, a) ⊂ [E, X] **iff a ≤ X** |
| W6 (lines ~283–287): peer_oe[0]=0 at exactly time a | peer release at ALERT | covered **iff a ≤ X** |

Since a = T* + 22,000·P (W4's exact-delta requirement), **a ≤ X ⟺ T* ≤ X − 22,000·P**.

## 3. The proven restriction (every edge used)

**Claim:** in a candidate GA3 run, if Phase-0 preflight r1 ACCEPTs the candidate capture (fail-closed knownness over [E′, X′]) and the measured T* satisfies **T* ≤ X′ − 22,000·P**, then **every VCD value and edge r2 consumes in W1–W6 is known per Phase 0**.

Proof sketch (no new evidence; interval logic over the pinned definitions):
1. T* ∈ [lo′, X′] (lo′ = E′ + P < X′ when the inequality holds), so the pin_oe drop edge, and every event of observed_pins_g/peer_oe/peer_val in (T*, a) with a ≤ X′, lies inside Phase 0's covered interval → known throughout (fail closed).
2. "Last event at or before / strictly before" samples (W1 peer pre-edge, W5 at-or-before T* and pre-edge at a): for any probe time t ≤ X′, the last event before t is either an event inside [E′, t) ⊆ [E′, X′] (→ known), or there is no event in (E′, t), in which case it is the same last event at or before E′ that Phase 0's "known at RUN entry" pins as known. Either way: known.
3. The ALERT rise at a ≤ X′ is inside the covered interval → its exact time is exact (no X/Z between sampled events, since Phase 0 requires known values throughout — X/Z drops in r2 cannot fabricate or displace a transition inside [E′, X′]).

**Residual, outside the covered interval (stated, not papered over):**
- **W4's uniqueness count spans [lo′, $finish]** — beyond X′. r2 silently drops X/Z there; a corrupted or genuinely re-asserted ALERT past X′ would be counted from known events only. A second ALERT rise past X′ is a candidate-specific behavioral finding (reported in the run record, not a pre-STOP coverage defect); a trace that is X past X′ is a run-record anomaly to be flagged, not a silent pass.
- **If the measured T* > X′ − 22,000·P** (stretch starts so late that the ALERT fault edge a lands past RUN exit X′), then the expiry edges are **outside** the Phase-0 covered interval and their knownness is **not proven**: the pre-STOP verdict must then be recorded as **NOT ADJUDICATED (expiry edges outside the covered interval; knownness not proven)** — no pass/fail on W1–W6. This is a labeling rule on the run record, not a code change.
- In the pinned saved B17 capture the boundary is met **exactly**: T* = 83,075,000 = X − 22,000·P, a = X = 1,183,075,000 (verified arithmetically from the pinned evidence; consistent with preflight r1 pos ACCEPT rc 0 and r2 control replay 29/29 at afccc6a).

## 4. Decision options for the execution review (no decision made here)

- **Option A — record-only (no code change):** a run-card addendum adopting the proven restriction: (i) Phase-0 preflight r1 must ACCEPT the candidate capture; (ii) the pre-STOP expiry verdict (W1–W6, BD1–BD2, T5) is ADJUDICATED only when the measured T* ≤ X′ − 22,000·P; otherwise it is recorded NOT ADJUDICATED per §3; (iii) W4's beyond-X′ count is recorded as §3 residual; (iv) candidate post-STOP values (V1–V5) stay records; candidate STOP adjudication remains separate. This needs only a card addendum + run-record fields — records work.
- **Option B — implementation change (requires a separate grant):** extend Phase-0 coverage past X′ (e.g., through $finish or X′ + M·P) and/or make r2's VCD parsing fail-closed on X/Z within its search window instead of dropping; then the restriction becomes coverage-by-construction. Not authorized now; nothing implemented.
- The advisor may also define a **single covered window** in the card (a specific W with justification) — that is the other branch of the stated criterion; either branch requires the advisor's call and, if it entails code, a new grant.

## 5. Boundary

Analysis only: no code edits, no tests, no replays, no native or candidate execution, no trace generation, no fixture/RTL/baseline change, no card change, no C3, no gate move, no push, no disclosure or release. Pins unchanged (r1 `ef803601…`, r2 `79c14f98…`, capture `246e9e90…/1ba2ea61…/d91c33d8…`, tool sources read-only). Combined-transfer attempt remains conditional and unused; B17 frozen; G5.01 acceptance held; `goal.complete()` not called.
