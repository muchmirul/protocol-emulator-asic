# G4.05 reconcile timing/memory/host budgets — progress

## 2026-11-18 — worker attempts (context, superseded)
- Worker `g405-budgets` (attempt 1) died early; only /tmp scratch, no repo deliverables.
- Worker `g405-budgets-r2` (attempt 2, incremental-write instructions) ran ~55 min, wrote IN-PROGRESS-notes.md (cost model, measured ticks, partial grids; closed UART TX at 29113) then exited no-reply. Notes preserved as context; no reference values taken from them beyond cross-check.
- Parent resumed G4.05 inline (durable artifacts only).

## 2026-11-18 — G4.05 COMPLETE (evidence level)
- Per-row fire timelines for all 15 baseline programs: instrumented DUT `fire` wire on copies of the G4.01/G4.02/G4.03 generated host-stack TBs (unmodified RTL; one added display block), iverilog 12.0; terminals reproduce exactly (29113/28084/5049/5049/5353/5049/27971/8771/3499/1521/100000-fault-0x11/27654/8454/676/596). `fire-timelines.json`.
- execution-table.md/.json: per-row-execution windows vs 19-ticks/row model; **15/15 close exactly with 0 delta on every row commit** (recon-<prog>.json ×15, verdict EXACT).
- B17 re-verification (C2): 15/15 WAITEND terminals identical to B16 (b17-reverification.json).
- G2.04↔G4 drift (C3): uart-rx +1 (28083 vs 28084) bounded to TB peer-grid reference; proven by start_delay 300→299 experiment (gives 28083). 14/14 other programs identical across TB families (G2.04 standalone vs G4.03 host-stack timelines byte-identical).
- storage-table.md/.json: 15/15 fit (image ≤16 rows; 10 at cap; tx ≤16 B, 7 at cap; rx ≤16 B, 9 at cap; host staging 24 B).
- response-budgets.md: 3188/3188 host frames (G4.01–G4.04) within 16/256/512 budgets; measured cyc=0 everywhere; opcode-class cross-check 0 mismatches; watchdog/short-wait/host-gap headroom 20x–300x+.
- reconciliation.md: C1–C5 + headroom + maturity boundary.
- Independent cross-check via chipsim 0.3.0 (updated 2026-11-16): managed simulation of i2c-rs reproduces terminal 3499 exactly (job bf3dd42c-ae96-4a11-8396-a90d5dbe0a8f, result from job_logs; post-run hdl-debug capture error -> job state `failed`; issues + VCD write-sandbox finding logged in chipsim_feedback.md 2026-11-18).
- Side effect handled: 15 scenario VCDs in G4.01/G4.02/G4.03 out/ overwritten by instrumented re-runs (absolute $dumpfile paths; vvp VCD non-determinism); all re-ran PASS via WP runners; tracked artifacts byte-identical; per-WP vcd-regeneration-2026-11-18.sha256 addenda + append-only PROGRESS notes in the three WP dirs.
- Deliverables: fire-timelines.json, execution-table.md/.json, recon-*.json ×15, storage-table.md/.json, response-budgets.md, reconciliation.md, b17-reverification.json, report.md, manifest.sha256, this file. docs/work-log.md entry; Notion G4.05 actuals appended.