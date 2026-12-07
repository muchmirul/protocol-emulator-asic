# D07-v2 requalification — static prerequisite pin verification (2026-12-07, records-only)

**Status: records-only static verification. NOT a run grant, no native execution, no status change.**
Performs the static part of checklist prerequisite 3 (`evidence/G5/g504-sensitivity-2026-11-21/d07v2-requalification-checklist-2026-12-05/report.md` §5.3) under the owner's Path B decision (2026-12-06: keep B17 `57c21a7` frozen; requalify D07-v2 per the checklist). Machine-readable results: [`pin-verification.json`](pin-verification.json).

## 1. Verification results (all read-only sha256, 2026-12-07)

| set | pinned against | result |
|---|---|---|
| D07-v2 source set, `candidates/d07-v2/src/` (7 files) | `evidence/G5/d07-candidate-v2/candidate-source-sha256.json` | **7/7 MATCH** |
| B17 set (7 RTL at the 2026-12-05 collision-run paths) + bench `watchdog_tb.sv` | `watchdog-collision-b17-2026-12-05/provenance.json` + freeze manifest | **8/8 MATCH** |
| G5.01 B17 RTL set, `evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/` (6 files) | B17 freeze-manifest hashes | **6/6 MATCH** |
| GA3 v2 224 B image `clock-stretch-2026-12-05/images/ga3-gate22k-v2-224B.bin` | `clock-stretch-2026-12-05/capture-manifest.json` | **MATCH** (`2779f088…62b402`) |
| D07-v2 CASE 3 run inputs (provenance of 2026-12-05) | current on-disk D07-v2 set | consistent (covered by 7/7 above) |

Full SHA-256 values per file: [`pin-verification.json`](pin-verification.json). No file was modified; hashes computed read-only.

## 2. Checklist §5 prerequisite status

| # | prerequisite | status |
|---|---|---|
| 1 | owner decision to move the baseline **or** explicit per-check grant | Path B **program** approved (2026-12-06); every MUST-REPEAT native check still needs its **own explicit per-check grant** (§5.1/§7) — **GATED** |
| 2 | fresh `evidence/G5/native.lock` envelope (20 s / 512 MiB) per native check | ready at run time; nothing executed now |
| 3 | D07-v2 source set re-pinned against `candidate-source-sha256.json` | **SATISFIED** for the current on-disk state (7/7); re-verify at each run |
| 4 | G4.06: chipsim/GPU access + re-freeze decision | **NOT approved** — G4.06 MUST-RE-RUN stays gated |
| 5 | no duplicate job / cap bump / fix / hardware | n/a — no runs performed |

## 3. Gated native items (checklist §3, each pending its own per-check grant)

G5.01 149-case (MUST REPEAT); G5.03 host/no-progress/TX16 (MUST RE-EVALUATE); G5.04 Gap A 22,000-edge expiry (MUST REPEAT); Gap A LIMITABS GA1/GA2 (MUST REPEAT); Gap B CASE set 0–4 (MUST REPEAT; D07-v2 CASE 3 precedent PASS exists); Gap D START/STOP order/count (MUST REPEAT); loader/STOP 12/12 + boundary/branch 5/5 (MUST REPEAT); G4.05 per-row budgets (MUST RE-VERIFY); G4.06 PPA (MUST RE-RUN, plus §5.4 gate).

Carry-forward (checklist §8 + G5.02 qualification note): unchanged pin/electrical files, bench + fixture images, B17 freeze manifest + G0/G1 evidence, Gap C runs already on D07-v2 (`e366083`), and the reusable exact G5.02 candidate observations (`ffe5f64` + `797df2b` + `189bcbe`).

## 4. Limitations

- Static hash verification only: no compile, no simulation, no native execution, no functional claims.
- Pins verified against on-disk state at 2026-12-07; §5.3 requires re-verification at each run.
- Sequencing of the gated native checks is an owner/advisor decision; the checklist does not mandate an order. This report does not propose one.

**Boundary:** B17 `57c21a7` frozen; D07-v2 uninstalled; no install/re-freeze/waiver; local-only, no push; no `goal.complete()`.
