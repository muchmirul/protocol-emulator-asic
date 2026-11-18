# G4.05 working notes — IN-PROGRESS (2026-11-17)

Status: IN-PROGRESS. This file is the worker's scratchpad: captured analysis state so nothing
lives only in agent context. Final deliverables in this dir supersede these notes.

## Task (from scope-plan.md §3, verbatim acceptance)
> Program/configuration storage fits; every critical interval accounts for branches,
> synchronization, memory and stalls; finite transfer/service assumptions match tests.

Deliverables: execution-table.md/.json, storage-table.md/.json, reconciliation.md,
response-budgets.md, report.md, PROGRESS.md, manifest.sha256, docs/work-log.md append.

## Inputs located (repo-verified)
- Scope plan: evidence/tracking/g5-g7-scoping-2026-11-17/scope-plan.md §3 (G4.05).
- Cost model + per-program grids: evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md.
- G4.01: evidence/G4/g401-uart-2026-11-16/ (report + out logs + tools/goldens/uart_tx_fastlimit? — verify dir names).
- G4.02: evidence/G4/g402-spi-2026-11-16/ (tools/goldens/spi_mode0..3).
- G4.03: evidence/G4/g403-i2c-2026-11-17/ (tools/goldens/i2c100w/i2c100r/i2c400w/i2c400r/i2crs/i2cstretch/i2cnackack/i2cnacknack).
- B17 s3 full-baseline log: evidence/G4/g404-switching-2026-11-17/out/s3-full-baseline/native.log (332 frames).
- Contract docs: docs/interfaces.md, docs/workloads.md, docs/resource-budgets.md,
  docs/architecture-spec-v1.0-draft.md §6, docs/adr/ADR-001..003.

## Measured ticks B16 (G4.01/02/03 terminals)
| prog | ticks | term |
|---|---|---|
| UART TX | 29113 | done 0x01 |
| UART RX | 28084 | done 0x01 |
| SPI m0 | 5049 | done 0x01 |
| SPI m1 | 5049 | done 0x01 |
| SPI m2 | 5353 | done 0x01 |
| SPI m3 | 5049 | done 0x01 |
| I2C w100 | 27971 | done 0x01 |
| I2C w400 | 8771 | done 0x01 |
| I2C rs | 3499 | done 0x01 |
| I2C stretch-ok | 1521 | done 0x01 |
| I2C stretch-TO | 100000 | fault 0x11 (by design) |
| I2C r100 | 27654 | done 0x01 |
| I2C r400 | 8454 | done 0x01 |
| i2cack | 676 | done 0x01 |
| i2cnk | 596 | done 0x02 |

NOTE: G2.04 cycle-budget.md records UART RX ticks=28083 (G2.04 program). G4.01 B16 measured
= 28084. Need to reconcile the 1-tick difference (likely TB/program change between G2.04 and
G4.01) — check G4.01 report + goldens before writing execution table.

## B17 re-verification (b17-reverification.json, already generated from B17 s3 log)
All 15 identical to B16. Host B17 sha256 5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10.

## Cost model (cycle-budget.md, arch-spec §6)
- Non-spin row fetch: 19 t/row. WAIT_N (cond true after entry): occupies N+19 t total
  (first fire at t, success at t+N, next row t+N+19).
- PHASE row: entry = prev commit + 19; duration = sum of pair durations.
- Host load one-time, OUTSIDE run_ticks: 21+N+K negedges; 256 B image = 277 t.
- 1 tick = 50 ns @ 20 MHz (±100 ppm → 49.995–50.005 ns).

## G2.04 grids captured so far
### UART TX 115200 (16 rows, 256 B)
rows: 0 ROUTE, 1 LSET16, 2 LIT0, 3 DRIVE, 4 LIMITEVT1625, 5 WAIT60, 6 TX_REQ, 7 TX_LOAD,
8 PHASE 8x174 (1392 t), 9 LIT0x80, 10 DRIVE, 11 LIMITEVT271, 12 WAIT136, 13 LOOP L1,
14 NOP, 15 END1.
Per byte k: t0 = 76 + 1816k (start DRIVE); byte0 start = route-on edge at 19.
t0+19 LIMITEVT, t0+38 WAIT60 (commit t0+98), t0+117 TX_REQ, t0+136 TX_LOAD, t0+155 PHASE entry.
Data bits at t0+155+174j. Stop LIT t0+1566, stop DRIVE t0+1585, LIMITEVT t0+1604,
WAIT136 [t0+1623, t0+1758] (commit), LOOP t0+1778, next start t0+1816.
Byte period 1816 = 10*174 + 76. Bit = 174 t (114942.5 baud, -0.228%).
Check: run_ticks 29113 → 16 bytes: last byte t0 = 76+1816*15 = 27316; t0+1778 LOOP = 29094;
row14 NOP 29113? 29094+19=29113 → END row fires at 29113. ✓ closes (verify exactly below).

### UART RX 115200 (16 rows, 256 B) — G2.04 program
rows: 0 LIMITEVT 0xFFFFE, 1 LSET16, 2 LIT0 collect, 3 WAIT obs[0] Low N=155, 4 PHASE 8 pairs
174 (sample 87), 5 WAIT obs[0] High N=2, 6 RX_PUSH, 7 NOP commit carrier, 8 LIT0 rearm,
9 LOOP (alt=3, next=15), 10-14 NOP pad, 15 END1.
Grid G2.04: start edge E_k = 300 + 1740k. WAIT_start success E+155 → PHASE [E+174, E+1566),
samples E+261+174i → WAIT_stop [E+1585, E+1587] → RX_PUSH E+1606 → commit E+1625 → rearm E+1644
→ LOOP E+1663 → next WAIT_start E+1682. Run ends E15+1683 = 28083 (G2.04 measured).
G4.01 B16 measured 28084 → +1 vs G2.04 grid. Investigate: G4.01 goldens program may differ
by 1 row/param, or TB first-edge offset differs by 1 tick.

### SPI m0 @1MHz (16 rows, 256 B)
rows: 0 ROUTE pin1 a41, 1 LSET16, 2 GPIO CSn Low, 3 TX_REQ, 4 TX_LOAD c1, 5 PHASE rm1=7
(16 pairs x10 t = 160), 6 GPIO CSn High, 7 RX_PUSH, 8 NOP commit, 9 LOOP (alt=2), 10-14 NOP,
15 END1.
Grid: CSn Low at 57+312k, PHASE [217+312k, 377+312k), CSn High 236+312k, RX_PUSH 255+312k,
commit 274+312k, LOOP 293+312k, next CSn Low 312+312k. Byte period 312 = 7*19 + 160.
SCK 20 t/bit = 1 MHz; CSn-Low span 236 t. Last byte CSn High 4897; run ends 5049.
Check: 16 bytes → last CSn Low 57+312*15=4689; CSn High 4808+? (grid says 4897: 236+312*15=4916? recompute: 236+4680=4916 — grid line says 4897; trust log; END = 5049 = 4897+152? 4897+RX_PUSH(19)=4916, commit 4935, LOOP 4954, NOPs 4973,4992,5011,5030, END 5049. ✓ (verify)).

### SPI m3 @1MHz (16 rows, 256 B) — has extra DRIVE row
rows: 0 ROUTE, 1 LSET16, 2 CSn Low, 3 TX_REQ, 4 TX_LOAD, 5 DRIVE (MOSI bit7), 6 PHASE 16 pairs
x10 (160 t), 7 CSn High, 8 RX_PUSH, 9 NOP commit, 10 LOOP, 11-14 NOP, 15 END1.
Grid: CSn Low 57+331k, PHASE [133+331k, 293+331k), CSn High 312+331k, RX_PUSH 331+331k,
commit 350, LOOP 369, next CSn Low 388. Byte period 331 = 8*19+160.
Last PHASE ends 5258, END at 5353.
Check: 8 rows/byte: last byte CSn Low 57+331*15=4972; PHASE [5132? grid 133+4965=5098..5258],
CSn High 312+4965=5277, RX_PUSH 5296, commit 5315, LOOP 5334, NOP 5353? 5334+19=5353 → END at 5353 ✓.

### I2C write (w100/w400) (16 rows, 256 B)
rows: 0 ROUTE pin1 m2 a49, 1 LSET16, 2 BYTE lit 0x80 (SDA High), 3 BYTE lit 0x00 (START),
4 GPIO SCL Low, 5 BYTE TX (load+drive bit7, 4t machine), 6 PHASE rm1=7 16 phases x dur,
7 GPIO SCL Low (ACK fall), 8 GPIO SCL release (ACK High 19t), 9 GPIO SCL Low, 10 RX_PUSH,
11 LOOP (alt=5), 12 BYTE lit 0x00, 13 SCL release, 14 BYTE lit 0x80 (STOP), 15 END1.
dur = 100 (100k) / 25 (400k). Byte period = 23 + 16*dur + 5*19 + 19 = 23+16d+114.
w100: 23+1600+114 = 1737 t/byte; SCL period 200 t. run_ticks 27971 (G2.04 + G4.03 both).
w400: 23+400+114 = 537 t/byte; SCL period 50 t. run_ticks 8771.
First SCL fall at tick 375 (rows 0-4 pre-roll).
Check w100: 16 bytes → need pre-roll + 15*1737 + tail. 27971 - 15*1737 = 27971-26055 = 1916
= pre-roll to first TX-BYTE + last byte + tail. (Compute exactly from row fires below.)

### I2C repeated START / stretch / nack-ack grids
NOT YET READ (rest of cycle-budget.md from offset ~19500). NEXT.

## Open items before writing execution-table.md
1. Read rest of cycle-budget.md (i2c-rs, i2c-stretch ok+to, i2c-nack ack/nack).
2. Read G4.01/02/03 reports: exact measured terminals + goldens program sources (img.rows.hex,
   program.json, img.meta.json) — confirm row counts, image bytes, WAIT args, PHASE durations.
3. Verify UART RX 28084 (G4.01) vs 28083 (G2.04) — find the +1 tick.
4. Parse B17 s3 native.log: WAITEND lines + BUDGET records (332 frames) for response-budgets.md.
5. Read interfaces.md §5 command set, workloads.md peer envelopes, resource-budgets.md FF storage.
6. Close each program's arithmetic to EXACT measured tick; record any delta as deviation.
