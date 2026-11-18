# G4.05 reconciliation — model vs pin trace (C1–C5)

Date: 2026-11-18. Per-program machine-readable recon: `recon-<prog>.json` (15 files, all verdict EXACT). Fire-timeline evidence: `fire-timelines.json`.

## C1 — per-row execution closes exactly to measured run_ticks (15/15)

Every program decomposes into row executions whose windows close the measured tick count with **zero delta on every row commit** (not just the terminal):

| program | rows executed | terminal | max per-row delta | recon verdict |
|---|---|---|---|---|
| uart-tx | 195 | 29113 | 0 t | EXACT |
| uart-rx | 116 | 28084 | 0 t | EXACT |
| spi-m0 | 131 | 5049 | 0 t | EXACT |
| spi-m1 | 131 | 5049 | 0 t | EXACT |
| spi-m2 | 147 | 5353 | 0 t | EXACT |
| spi-m3 | 131 | 5049 | 0 t | EXACT |
| i2c-w100 | 121 | 27971 | 0 t | EXACT |
| i2c-w400 | 121 | 8771 | 0 t | EXACT |
| i2c-rs | 15 | 3499 | 0 t | EXACT |
| i2c-stretch-ok | 13 | 1521 | 0 t | EXACT |
| i2c-stretch-to | 8 | 100000 | 0 t | EXACT |
| i2c-r100 | 106 | 27654 | 0 t | EXACT |
| i2c-r400 | 106 | 8454 | 0 t | EXACT |
| i2c-ack | 14 | 676 | 0 t | EXACT |
| i2c-nack | 10 | 596 | 0 t | EXACT |

Cost model (19-tick row fetch; BYTE-lit +2; BYTE-TX +4; PHASE 16·dur; WAIT spins) is the G2.04 measured model, re-verified 2026-11-18 on the current toolchain. Closing: `run_ticks = 19 + Σ(window_j + 18)`; WAIT-limit fault program closes as `first_fire + N` (100,000 = 556 + 99,444).

## C2 — B17 re-verification (host-only change vs B16 baseline)

`b17-reverification.json`: all 15 WAITEND terminals extracted from the G4.04 s3 B17 matrix log; **15/15 identical to B16 reference ticks**. B17 changed only the OP_STAT `d_result` concatenation (21-bit run_ticks now contiguous at [100:80]); the core (g2_c128 + ac blocks) is unchanged, so run_ticks values are invariant. The 2026-11-18 instrumented re-runs reproduce all 15 terminals on B17-stack RTL (G4.01/02/03 use the B16/B17 host; G4.04 matrix is B17).

## C3 — G2.04 vs G4 drift: one +1-tick case, fully bounded

| program | G2.04 standalone TB | G4 host-stack TB | delta | cause |
|---|---|---|---|---|
| uart-rx | 28083 | 28084 | +1 | peer-grid reference (below) |
| all other 14 | identical | identical | 0 | — |

Evidence chain: (1) program, image (sha256), DUT source and peer envelope are byte-identical between the two TB families; (2) instrumented fire timelines of both families are identical row-for-row except every block after the first WAIT is shifted +1 tick (first WAIT window 381 vs 382, success fire 456 vs 457); (3) re-running the G4.01 TB with peer `start_delay` 300→299 yields terminal 28083 (PASS) — the entire +1 is the peer first-edge reference (G2.04: absolute TB time 300; G4.01: negedges counted after RUN entry). The G4 baseline value **28084 is the host-stack reference and is the one used for G4.05**; the +1 is bounded to the UART-RX peer grid and cannot affect any DUT-internal interval (all per-row deltas remain 0 within a family).

## C4 — response budgets per frame (host)

3188/3188 frames in G4.01–G4.04 logs: cyc=0 (response valid on the first clock edge after the final nibble), 0 violations; lim class assignment cross-checked against scenario opcodes with 0 mismatches (16/256/512 = default/WRITE/COMMIT). Detail: `response-budgets.md`.

## C5 — storage vs caps

All 15 programs fit: image ≤ 16 rows (10 at cap, 0 slack), tx_mem ≤ 16 B (7 at cap), rx_mem ≤ 16 B (9 at cap), host staging 24 B (largest frame 20 B). Detail: `storage-table.md`.

## Watchdog / short-wait / host-gap headroom

| constant | value | measured worst case | headroom |
|---|---|---|---|
| run_watchdog | 2,000,000 | 100,000 (by-design stretch-timeout fault); 29,113 longest successful | 20x / 68.7x |
| short_wait_scl | 22,000 | 464 (stretch-ok SCL wait); 381 (uart-rx start wait) | 47x+ |
| host_no_progress | 65,536 | <200 t (largest 20 B frame transfer) | 300x+ |

## Independent cross-check (chipsim 0.3.0, updated 2026-11-16)

chipsim managed simulation of the i2c-rs program (project `g405-c128-crosscheck`, job `bf3dd42c-ae96-4a11-8396-a90d5dbe0a8f`): native log in job_logs reproduces terminal **3499 exactly** (chipsim-bundled iverilog 12.0). Job state reports `failed` due to the post-run hdl-debug capture error (documented in `chipsim_feedback.md`, 2026-11-18); simulation output is complete and matches. Side effect of in-place TB execution (15 VCD overwrites across G4.01–G4.03) regenerated and documented per-WP on 2026-11-18.

## Maturity boundary

All evidence above is simulation-level (Icarus 12.0, behavioral peers). It reconciles the C128 execution model to simulated pin traces; it is not physical validation. Physical provenance remains the G3.06 checkpoint (B15) and must be re-established on B17 before the G4.07 freeze (carried risk from scoping).