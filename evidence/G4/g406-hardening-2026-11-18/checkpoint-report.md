# G4.06 checkpoint report — Harden the complete baseline design (B17)

- **Date:** 2026-11-19 (run completed ~05:13Z; report written 05:40Z)
- **Run:** LibreLane `phys-01` (attempt 2 / re-run after host-power-off interruption of attempt 1's partial run — see `interrupted-run-20261118T1101Z/` and work-log 2026-11-19T03:35Z)
- **Flow identity (unchanged from G3.06):** LibreLane 3.1.0.dev3 (pinned image sha256 `d109140b…`), PDK `ihp-sg13cmos5l`, 72 steps, run-tag `phys-01`, top `tt_um_g3_c128_256`, 8×4 tiles, core 1,208,170 um², die 1,225,260 um², 49.995 ns period (20.002 MHz), 3 corners (nom_fast_1p32V_m40C / nom_typ_1p20V_25C / nom_slow_1p08V_125C).
- **Only design delta vs G3.06:** host `g303_nibble_host.sv` B15 → **B17** (B17 `5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10`; OP_STATUS carries full 21-bit run_ticks + READ_RX CRC fix). All 7 RTL source hashes verified in `input-manifest.json`; wrapper/core/config/user_config/constraints/tt byte-identical to G3.06.
- **Result: 72/72 steps, 0 flow errors.** `manufacturability.rpt`: **Antenna Passed ✅, LVS Passed ✅, DRC Passed ✅.** `error.log` empty.
- **Wall time:** ~11 h 45 m (container 2026-11-18 ~17:28Z → step 72 2026-11-19 ~05:13Z); sum of step runtimes 11 h 10 m vs G3.06 4 h 45 m — host was at ~0.9–1.0 GHz (`powersave`) for the whole run; not a design effect. Single-core routing in both runs (LibreLane `openroad.py:519` `str(None)` threads bug, pre-existing).

## Verdict

**G4.06 checkpoint MET — B17 hardening confirmed.** The complete G4 baseline (B17 host + C128 core + loader path) fits the same 8×4 die with clean DRC/LVS/antenna and passing setup/hold timing at all three corners. Deltas vs G3.06/B15 are small (table below). This re-establishes the physical baseline on B17 and unblocks G4.07 (`baseline-hw-v0.1` freeze).

**Status: checkpoint passed at evidence level. Not an owner acceptance; G4.07 review + freeze is the next gate. The provisional 40%-utilization objective remains NOT MET (69.2% vs 40%) — same recorded limitation as G3.06; carried into the G4.07 freeze record as an accepted deviation pending owner decision.**

## Metrics — B17 (G4.06) vs B15 (G3.06)

Both columns from each run's LibreLane `final/metrics.json`/`metrics.csv` (B17: `reports/metrics.json` in this dir; B15: `evidence/G3/g306-integrated-checkpoint-2026-11-15/reports/metrics.csv`). No G3.06 numbers were copied into the B17 column — B17 values were re-measured in this run.

| Metric | B17 (G4.06) | B15 (G3.06) | Δ |
|---|---|---|---|
| stdcell count | 54,520 | 54,534 | −14 |
| stdcell area (um²) | 836,337 | 835,306 | +1,031 (+0.12%) |
| **core utilization** | **69.2233%** | 69.1380% | **+0.085 pt** |
| worst setup slack, fast (ns) | +28.796 | +27.760 | +1.036 |
| worst setup slack, typ (ns) | +20.133 | +18.901 | +1.232 |
| worst setup slack, slow (ns, binding) | **+3.112** | +3.622 | **−0.510** |
| worst hold slack, fast (ns) | +0.118 | +0.145 | −0.027 |
| worst hold slack, typ (ns) | +0.420 | +0.457 | −0.037 |
| worst hold slack, slow (ns) | +0.960 | +1.022 | −0.062 |
| setup violations (all corners) | 0 | 0 | — |
| hold violations (all corners) | 0 | 0 | — |
| power total (mW) | 8.480 | 8.422 | +0.058 (+0.69%) |
| power internal (mW) | 6.937 | 6.920 | +0.017 |
| power switching (mW) | 1.512 | 1.471 | +0.041 |
| power leakage (W) | 3.0686e-05 | 3.0680e-05 | ≈0 |
| detailed-route wirelength (um) | 1,963,893 | 1,969,575 | −5,682 (−0.29%) |
| global-route wirelength (um) | 2,722,039 | 2,720,757 | +1,282 (+0.05%) |
| **magic DRC errors (final)** | **0** | 0 | — |
| **LVS** | **Circuits match uniquely; 0 unmatched device/net/pin, 0 errors, 0 property fails** | same | — |
| antenna violating nets/pins | 0 / 0 | 0 / 0 | — |
| **hold buffers** | **12,332** | 12,276 | **+56 (+0.46%)** |
| timing-repair buffers (DRT-end) | 16,364 | 16,360 | +4 (+0.02%) |
| max-slew violations (slow corner only) | 18 | 7 | +11 (both within flow-checker tolerance; checker passed both runs) |
| max-fanout violations | 376 | 382 | −6 (both within flow-checker tolerance) |
| max-cap violations | 0 | 0 | — |
| power-grid violations | 0 | 0 | — |
| worst IR drop (V, abs) | 2.03e-04 | 7.48e-05 | 2.7× (0.2 mV abs; checker passed) |
| fill cells | 51,905 | 52,160 | −255 |

Notes:
- "worst setup/hold slack" = LibreLane `timing__setup__ws` / `timing__hold__ws` (worst slack; positive = met). Both runs have **zero setup/hold violations** — the G3.06 report's "+27.76/+18.90/+3.62 ns" figures are these worst-slack values, confirmed against G3.06 `metrics.csv`.
- DRT convergence (step 44, `DRT-0199` log markers): B17 133 → 20 → 10 → **0** (3 iterations to zero; final `route__drc_errors` 0). B15 (G3.06): 22,430 → 11,283 → 10,144 → 461 → 13 → 1 → 1 → 0. Both end at 0.
- B17 DRT-end buffer table (step 44 log): Clock buffer 521 / 12,288.93 um²; Timing Repair Buffer 16,364 / 230,639.27; Inverter 751 / 4,087.84; Clock inverter 218 / 1,524.10; Sequential 5,611 / 274,876.16; Multi-input comb 30,948 / 312,334.44; **Total 54,520 cells / 836,336.79 um²** (vs B15 54,534 / 835,306.21).
- Hold-buffer insertion (step 37, `RSZ-0032`): B17 **12,332** inserted vs B15 **12,276** — the anticipated B17 hold-repair growth is +0.46%, not the +33% misread logged earlier (see Corrections).

## Corrections (append-only)

1. **"B17 hold-repair buffers +33%" is a misread** (work-log 2026-11-19T03:35Z, Notion card 03:35Z entry). It compared B17's DRT-end *timing-repair-buffer total* (16,364) against G3.06's *RSZ-inserted hold-buffer* count (12,276) — different metrics. Like-for-like: timing-repair buffers 16,364 vs 16,360 (**+0.02%**); hold buffers 12,332 vs 12,276 (**+0.46%**). No hold-repair anomaly. The superseded +33% claim is void; this entry supersedes it.
2. Terminology: the G3.06 setup "WNS +27.76/+18.90/+3.62 ns" figures are worst-setup-slack values (`timing__setup__ws`), not violation counts; both runs have 0 setup violations.

## Evidence in this directory

- `input-manifest.json` — 7 RTL source hashes + flow config hashes (verified at launch); `run-artifacts.json` (this update) — hashes of the run's output artifacts.
- `reports/metrics.json`, `reports/metrics.csv` — copied from `runs/phys-01/final/` (unmodified).
- `reports/manufacturability.rpt` — Antenna/LVS/DRC pass summary (step 72).
- `reports/netgen-lvs-tail.log` — LVS "Circuits match uniquely."
- `reports/drt-end-summary.txt` — step-44 DRT tail (buffer table, final artifacts).
- `interrupted-run-20261118T1101Z/` — preserved partial run of attempt 1 (pre-re-run snapshot).
- `runtime-diagnosis-20261118T0743Z/` — stuck-process diagnosis + G4.07 prerequisite checklist (commit 9c999c6).
- `PROGRESS.md`, `manifest.sha256`.

## Follow-ups

- G4.07: review + freeze `baseline-hw-v0.1` (prerequisite checklist in `runtime-diagnosis-20261118T0743Z/freeze-prerequisite-review.md`; draft docs being prepared — see work-log 2026-11-19T05:45Z).
- Open owner decisions: held-out protocol (G5.05) post-freeze; G3 owner acceptance + CD-1/CD-2 sign-off not evidenced locally.
- Later runs: set explicit validated integer `OPENROAD_THREADS` to avoid the LibreLane single-core routing bug.
