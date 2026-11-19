# G5.01 — Adversarial and seeded regressions (report v1.0)

Date: 2026-11-19T15:27:42Z | Stage: G5.01 (evidence level; NOT owner acceptance)
DUT: B17 host `rtl/g303_nibble_host.sv` sha256 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10` (+ 5 core files, G3/G4 baseline)
Work repo: /home/dev/protocol-emulator-asic-qwen | Evidence root: `evidence/G5/g501-adversarial-seeded-2026-11-19/`

## 1. Scope and inputs
Per the G5-G7 scope plan (1415c2c): run adversarial + seeded regressions against the
G4 baseline (B17) to (a) confirm baseline behavior under legal-extreme and malformed
stimulus, (b) pin the behavior oracle with measurements, (c) prove the suite detects
injected faults (negative controls), (d) record per-run D05 run-records and coverage holes.

- **149 scenarios** (`scenarios/`, deterministic generator `tb/gen_scenarios.py` + `seeds.json`):
  - H1 ×4 — reset during activity (uart/spi/i2c mid-run, mid-load)
  - H2 ×2 — legal extremes: all-256-tx (16 reprogram runs), I2C stretch 90000
  - H3 ×3 — delay extremes: slow host, peer pause +700, sdel 299/300 A/B
  - H4 ×4 — buffer/state boundaries: ARM-no-image, write-after-commit, IMG-257 (S_RANGE), seal-zero (INCOMPLETE→FAULT)
  - H5 ×5 — malformed requests: badop, CRC8, badkey, after-stop, double-run
  - F1/F2/F3 ×6 — negative-control pairs (clean vs mutated DUT): F1 phase-shift peer, F2 B12 COMMIT-trap removal, F3 OP_START→OP_ARM dispatch
  - S1 ×100 — seeded full 15-program streams (seeds 20261119–20261218)
  - S1b ×25 — seeded streams with one malformed element (type A bad-opcode / B bad-key / C double-START; seeds 20261219–20261243)
- **Oracle**: B17 behavior model in `tb/build_g501.py` + `tb/check_g501.py` (KIND_TERM per-run terminals, per-frame status map with S_OK default, d_result state/flags snapshots, peer capture checks, run/witness counts). All pins in §4 were measured or RTL-audited this session.
- **Runner**: `tb/run_g501.py` (Icarus 12.0, B17 or swapped `rtl_mut/` module for F2/F3).

## 2. Results

| Set | Result | Notes |
|---|---|---|
| Smoke (14 scenarios, first pass) | **14/14 PASS** | 6 first-pass FAILs, all harness-side (§3.1), all fixed + re-verified |
| Directed (H1–H5, F1–F3: 24 scenarios) | **24/24 PASS** | includes all 3 must-detect negative controls |
| S1 seeded (100) | **100/100 PASS** | sweep, ~22 s/run |
| S1b seeded (25) | **25/25 PASS** | 11/25 first sweep + 14/25 re-verified after §3.2 generator fixes |
| **Total** | **149/149 PASS** | 42,720 host frames status/result-checked; 149 D05 run-records |

Per-run D05 records: `out/<scenario>/run-record.txt` (149/149); verdicts `verdict.json`;
native evidence `native.log`; generated TB `tb.sv`; scenario `scenario.json`.
`sim.vvp` excluded from git (regeneratable: `python3 tb/run_g501.py <scenario>.json`).

**Findings: zero DUT defects.** No scenario in any set exhibited behavior outside the
pinned oracle. Every first-sweep failure traced to the harness (generator expectation
model), root-caused and fixed; the DUT's actual responses at every such point were
oracle-consistent (verified frame-by-frame against RTL and measured logs, §3.2).

## 3. Harness-side defects (recorded per event rule)

### 3.1 Smoke-phase fixes (6, pre-directed)
1. F1 peer zero-time `repeat()` no-op (phase-shift fault would have been undetectable) — peer rebuilt on `phase_shift`/`shift_byte`.
2. h5-crc8 sticky-order model (CRC check precedes sticky rejection — corrupted frames return S_BADCRC even with sticky set).
3. tx_capture en-gating (post-reset TX-pin settle edge must not be captured).
4. F2 re-purposed: original mutation (drop `image_valid` gate) unobservable → B12 COMMIT-failure trap removal (state 8 FAULT vs mutated state 2 LOAD).
5. F3 run-count + clean-behavior expectations (OP_START→OP_ARM dispatch inversion).
6. S1b type-C: BUSYRUN(11) sets sticky → following READRX S_BADSTATE(4); pins expect (p_sto_fault alert=1).

### 3.2 S1b type-A/B generator expectation bugs (14 first-sweep FAILs, 3 root causes)
All 14 failures were type-A/B scenarios (all 11 type-C passed first sweep). DUT behavior at
every failure point was oracle-consistent; the generator's expectations were wrong:
1. **Trailing-STAT snapshot off-by-one**: `items += seg_items` executed before the index
   computation, so the {state:7, flags:0} snapshot landed on the re-run's BEGIN (result len 0)
   instead of the segment's own trailing STAT. Fixed: snapshot at last appended frame.
2. **Type-A flat status map**: assumed 16-WRITE templates; i2c_sto (13 WRITEs + RECOVER in
   prefix) and i2c_st (STOP in prefix) broke it. RECOVER/STOP return S_OK (oracle: OP_RECOV
   S_OK except from RUN/SPEND; OP_STOP always S_OK) — the flat map expected S_BADSTATE(4).
   Fixed: oracle-driven per-frame walk (BADOPEC→1 sticky; STOP→0 sticky-cleared; RECOV→0
   sticky-cleared; else 4).
3. **Type-B core length template-dependent**: `f[:19]` (=BEGIN..ARM only for 16-WRITE
   templates) grabbed i2c_sto's START/RECOVER/STAT prefix, so its first START actually ran
   (RUNSTART), the badkey START hit RUN→BUSYRUN(11) instead of ARMED→S_BADKEY(13), and the
   run count became 16 starts / 15 terminals. Fixed: core ends at the template's ARM
   (i2c_sto: offset 15); badkey START from ARMED → 13 as designed; 15/15 counts restored.
   (Plus one review-caught slip: badkey offset measured after the append — `len(core)` →
   captured `n_core`.)
Re-verification: all 14 regenerated scenarios re-run **PASS** (2026-11-19, evidence in
`out/s1b-*`); the other 11 S1b (type C) and all 100 S1 were unaffected (deterministic
regeneration changed only the 14 files — git-verified).

### 3.3 Infrastructure
- Worker `g501-harness` (sub-860b04b3) failed (zombie, zero artifacts) → harness built inline (3rd long-worker failure; inline is default for evidence builds this session).
- Sweep attempt 1 (in-kernel background) killed by kernel compaction at ~13:24Z after 4/125 PASS → relaunched detached (setsid + pid marker); attempt 2 completed 125/125 with 14 expectation FAILs (→ §3.2).

## 4. Oracle pins (measured/audited this session)
1. **Sticky rule**: every non-OK frame sets sticky; RECOVER and STOP clear it (h5-afterstop final STAT flags=4 after rejected ARM; S1b A/B storms).
2. **Frame-validation order**: length → CRC → opcode dispatch; corrupted frames return S_BADCRC(3) even when sticky is set (h5-crc8).
3. **WAIT-row linearity**: window = X − 35 (continuous); stretch 90000 → terminal **91,021 exact** (h2-i2c-stretch-90000).
4. **Peer-grid A/B**: sdel 299 → **28083**, sdel 300 → **28084** exact (+1 host-stack artifact, G4.05 bounded).
5. **B12 trap**: S_INCOMPLETE/S_IMGCRCE/S_BADENTRY in ST_LOAD → ST_FAULT, image_valid=0 (h4-seal-zero; F2 mutation detection).
6. **OP_STOP always S_OK** (f_len check only), from any state; clears sticky; terminates active runs (no WAITEND for stopped runs).
7. **OP_RECOV S_OK except from RUN/SPEND** (BUSYRUN 11); clears sticky.
8. **OP_START priority**: busy (RUN/SPEND) → BUSYRUN(11) before key check → S_BADKEY(13) from ARMED (h5-badkey; S1b type-B after fix).
9. **COMMIT in non-LOAD** → S_BADSTATE(4) (RTL-audited; exercised in S1b type-A storms).
10. **Fault terminals**: i2c_sto stretch-timeout faults by design (ticks=100000, reason=11) in every stream containing it (S1 100/100 + S1b 25/25 WAITEND lines).

## 5. Negative controls (must-detect)
F1 (phase-shift peer), F2 (B12 trap removed), F3 (OP_START→OP_ARM dispatch): clean variants
PASS, mutated variants produce checker errors → verdict INVERTED (pass = errors present).
All 3 mutations **detected**. Semantics: zero errors on a must_detect scenario = NOT detected = FAIL.

## 6. Coverage holes (D05, see `coverage-holes.md`)
1. H2 spi-cs-boundary: excluded (CS timing DUT-internal, not peer-controllable; transfer-level CS behavior exercised in modes 0–3).
2. H2 phase-dur min/max: excluded (oracle must not be invented for durations never executed in baseline).
3. F2/F3 mutated runs are negative controls, not functional coverage.

## 7. Agent self-review disclosure
- Built, run, and checked by the same agent (qwen session); no independent reviewer. Cross-checks: oracle pins re-derived from RTL source + measured logs (not assumed from the generator); every first-sweep failure verified frame-by-frame against `native.log` and RTL before classifying as harness-side; deterministic regeneration git-verified (only the 14 intended files changed); all 149 verdicts re-read from disk (not from runner stdout).
- Limits: RTL simulation only (no formal, no gate-level, no physical); oracle is a behavior model of B17, so a defect that changes *both* DUT and model identically would not be caught; peer-grid reference carries the known +1 sdel artifact (§4.4); Icarus 12.0 semantics (no `break`, `ref` reserved, etc.) apply to TB, not DUT claims.
- Not claimed: owner acceptance, freeze, or tag. G4.07 freeze still pending owner (5 decisions); if any baseline artifact changes at freeze, all seeds re-run (seeds retained in `seeds.json`; regeneration + sweep ≈ 1 h).

## 8. Residual / next
- G4.07 freeze (owner) — gates baseline identity for G5.02+.
- G5.02 next per scope plan (after G5.01 closure + freeze state resolved).
- S1/S1b streams retained for re-run on baseline change (deterministic from seeds).
