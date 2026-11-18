# G4.05 report — Reconcile timing, memory and host budgets

Date: 2026-11-18. WP: G4.05 (P0 Baseline, gate-critical). Status: **COMPLETE (evidence level)** — all deliverables present; per-row reconciliation closes exactly for 15/15 programs.

## Acceptance (Notion G4.05, verbatim)

> Program/configuration storage fits; every critical interval accounts for branches, synchronization, memory and stalls; finite transfer/service assumptions match tests.

## How each acceptance item is met

| item | evidence |
|---|---|
| storage fits | `storage-table.md/.json`: 15/15 programs within image 256 B/16-row, tx_mem 16 B, rx_mem 16 B, host staging 24 B caps |
| critical intervals account for branches, sync, memory, stalls | `execution-table.md/.json` + `recon-*.json`: per-row-execution windows (branch rows incl. CMP/BRANCH/LOOP alt paths, WAIT stalls incl. 464-tick SCL stretch and 99,444-tick limit fault, PHASE programmed durations, BYTE machine) close the measured ticks with 0 delta on every row commit |
| finite transfer/service assumptions match tests | `response-budgets.md`: 3188/3188 host frames within 16/256/512 budgets (measured 0 additional cycles); watchdog/short-wait/host-gap headroom 20x–300x+ |

## Key results

1. **15/15 programs close exactly** (per-row, zero delta; terminals 29113/28084/5049×3/5353/27971/8771/3499/1521/100000-fault/27654/8454/676/596). Method: instrumented DUT `fire` wire on unmodified per-WP RTL; full timelines in `fire-timelines.json`.
2. **B17 re-verification:** 15/15 WAITEND terminals identical to B16 (host-only OP_STAT change; core untouched) — `b17-reverification.json`.
3. **G2.04↔G4 drift:** one case, uart-rx +1 tick (28083 vs 28084), bounded to the TB peer-grid reference (proven by start_delay 300→299 experiment giving 28083). All other 14 programs identical across TB families.
4. **Response budgets:** every host frame responds on the first clock edge after the final nibble (cyc=0, 0 violations across G4.01–G4.04).
5. **Zero-slack storage:** 10 programs at the 16-row image cap; 7 at the 16 B tx_mem cap; 9 at the 16 B rx_mem cap — held-out protocol programs (G5.05) have no growth headroom.
6. **Independent cross-check (chipsim 0.3.0):** managed simulation of i2c-rs reproduces terminal 3499 exactly (chipsim-bundled iverilog 12.0); job-state/debug-capture and write-sandbox issues logged in `chipsim_feedback.md`.

## Side effect handled (2026-11-18)

G4.05 instrumented re-runs (and one chipsim managed job) overwrote 15 scenario VCDs in G4.01/G4.02/G4.03 `out/` dirs (generated TBs carry absolute `$dumpfile` paths; vvp VCD bytes are not run-to-run deterministic). All 15 scenarios re-ran **PASS** via their WP runners; tracked artifacts byte-identical to committed; new VCD hashes in per-WP `vcd-regeneration-2026-11-18.sha256` addenda; append-only PROGRESS notes added in the three WP dirs. No tick, verdict or program change.

## Limitations

- Simulation-level evidence only (Icarus 12.0 + behavioral peers); not physical validation. Physical provenance remains G3.06 (B15) and must be re-fit on B17 before the G4.07 freeze (scoping top risk #1).
- The WAIT-limit fault program (i2c-stretch-to) closes at the fault point (100,000 = 556 + 99,444); post-fault row execution is by design not part of the run.
- chipsim managed job reports `failed` state despite a complete simulation (post-run hdl-debug capture error) — result taken from job_logs; documented in `chipsim_feedback.md`.

## Deliverables (this directory)

fire-timelines.json; execution-table.md/.json; recon-<prog>.json ×15; storage-table.md/.json; response-budgets.md; reconciliation.md; b17-reverification.json; IN-PROGRESS-notes.md (worker attempt 2, superseded by parent inline completion); report.md; manifest.sha256; PROGRESS.md.

## Exit checks (Notion G4.05)

| check | status |
|---|---|
| 15-program execution table reconciles per-row to measured ticks | MET (15/15 exact, 0 per-row delta) |
| storage table vs all caps | MET (15/15 fit) |
| response budgets verified per frame | MET (3188/3188, 0 violations) |
| watchdog/short-wait/host-gap headroom documented | MET (reconciliation C-section, response-budgets.md) |
| report + manifest + work-log + Notion | this file; manifest in dir; docs/work-log.md entry; Notion G4.05 actuals appended |