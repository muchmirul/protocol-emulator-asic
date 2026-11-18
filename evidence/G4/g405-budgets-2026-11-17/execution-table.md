# G4.05 execution table — 15 baseline programs, per-row decomposition

Date: 2026-11-18. Method: instrumented DUT `fire` wire on copies of the G4.01/02/03 generated host-stack TBs (unmodified RTL; one added display block). Full per-row-execution windows: `fire-timelines.json`; per-program recon files: `recon-<prog>.json`.

## Cost model (measured, G2.04 cycle-budget + re-verified 2026-11-18)

| row kind | window (ticks) | commit cost to next row |
|---|---|---|
| generic row (ROUTE/LSET/LIMITEVT/TX_REQ/TX_LOAD/RX_PUSH/NOP/LOOP/END/CMP/BRANCH/GPIO) | 1 | +19 |
| BYTE lit+drive (kind 2, literal) | 3 | +21 |
| BYTE TX load+drive (kind 2, load_kind=1) | 5 | +23 |
| PHASE (16 phases × dur) | 16·dur+1 | +19+16·dur |
| WAIT (success) | spins+1 | +19+spins+1 |
| WAIT (limit fault) | N | fault at first_fire+N |

**Closing formula:** `run_ticks = 19 + Σ(window_j + 18)` over row executions j = 1..R−1 (R = number of row executions). For the WAIT-limit fault program: `run_ticks = last_wait_first_fire + N`.

## Program summary (all 15 close exactly)

| # | program | ref | rows executed | measured run_ticks | closing |
|---|---|---|---|---|---|
| 1 | uart-tx | G4.01 g1-base-tx | 195 | 29113 | exact (19 + sum(window+18) = 29113 = measured) |
| 2 | uart-rx | G4.01 g2-adjacent-rx | 116 | 28084 | exact (19 + sum(window+18) = 28084 = measured) |
| 3 | spi-m0 | G4.02 s1-mode0-16 | 131 | 5049 | exact (19 + sum(window+18) = 5049 = measured) |
| 4 | spi-m1 | G4.02 s2-mode1-16 | 131 | 5049 | exact (19 + sum(window+18) = 5049 = measured) |
| 5 | spi-m2 | G4.02 s3-mode2-16 | 147 | 5353 | exact (19 + sum(window+18) = 5353 = measured) |
| 6 | spi-m3 | G4.02 s4-mode3-16 | 131 | 5049 | exact (19 + sum(window+18) = 5049 = measured) |
| 7 | i2c-w100 | G4.03 s1-i2c100-w16 | 121 | 27971 | exact (19 + sum(window+18) = 27971 = measured) |
| 8 | i2c-w400 | G4.03 s2-i2c400-w16 | 121 | 8771 | exact (19 + sum(window+18) = 8771 = measured) |
| 9 | i2c-rs | G4.03 s5-i2c-rs | 15 | 3499 | exact (19 + sum(window+18) = 3499 = measured) |
| 10 | i2c-stretch-ok | G4.03 s6-i2c-stretch-ok | 13 | 1521 | exact (19 + sum(window+18) = 1521 = measured) |
| 11 | i2c-stretch-to | G4.03 s7-i2c-stretch-to | 8 | 100000 | exact (fault at WAIT limit: last block first_fire=556, N=99444, run_ticks = 556+99444 = 100000) |
| 12 | i2c-r100 | G4.03 s8-i2c100-r16 | 106 | 27654 | exact (19 + sum(window+18) = 27654 = measured) |
| 13 | i2c-r400 | G4.03 s9-i2c400-r16 | 106 | 8454 | exact (19 + sum(window+18) = 8454 = measured) |
| 14 | i2c-ack | G4.03 s4-i2c-ack | 14 | 676 | exact (19 + sum(window+18) = 676 = measured) |
| 15 | i2c-nack | G4.03 s3-i2c-nack | 10 | 596 | exact (19 + sum(window+18) = 596 = measured) |

### uart-tx — 29113 ticks (reason 0x01)

**pre (2):** ROW 19t@19, ROW 19t@38

**unit (12) ×16:** ROW 19t → ROW 19t → ROW 19t → WAIT (window 61) → ROW 19t → ROW 19t → PHASE 8x174t → ROW 19t → ROW 19t → ROW 19t → WAIT (window 137) → ROW 19t

**tail (1):** ROW 19t@29113

**closing:** 19 + sum(window+18) = 29113 = measured

### uart-rx — 28084 ticks (reason 0x01)

- pre (4): ROW 19t@19, ROW 19t@38, ROW 19t@57, WAIT (window 382)@76
- byte unit (7) ×16, WAIT_stop interleaved ×15 after bytes 0–14: PHASE 8x174t → BYTE-lit 21t → ROW 19t → ROW 19t → ROW 19t → ROW 19t
- tail: ROW 19t@28084
- total 3+1+16×6+15+1 = 116 row executions; closing: 19 + Σ(window+18) = 28084 ✓
### spi-m0 — 5049 ticks (reason 0x01)

**pre (5):** ROW 19t@19, ROW 19t@38, ROW 19t@57, ROW 19t@76, ROW 19t@95

**unit (8) ×15:** PHASE 16x10t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t

**tail (6):** PHASE 16x10t@4794, ROW 19t@4973, ROW 19t@4992, ROW 19t@5011, ROW 19t@5030, ROW 19t@5049

**closing:** 19 + sum(window+18) = 5049 = measured

### spi-m1 — 5049 ticks (reason 0x01)

**pre (5):** ROW 19t@19, ROW 19t@38, ROW 19t@57, ROW 19t@76, ROW 19t@95

**unit (8) ×15:** PHASE 16x10t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t

**tail (6):** PHASE 16x10t@4794, ROW 19t@4973, ROW 19t@4992, ROW 19t@5011, ROW 19t@5030, ROW 19t@5049

**closing:** 19 + sum(window+18) = 5049 = measured

### spi-m2 — 5353 ticks (reason 0x01)

**pre (5):** ROW 19t@19, ROW 19t@38, ROW 19t@57, ROW 19t@76, ROW 19t@95

**unit (9) ×15:** PHASE 16x10t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t

**tail (7):** PHASE 16x10t@5079, ROW 19t@5258, ROW 19t@5277, ROW 19t@5296, ROW 19t@5315, ROW 19t@5334, ROW 19t@5353

**closing:** 19 + sum(window+18) = 5353 = measured

### spi-m3 — 5049 ticks (reason 0x01)

**pre (5):** ROW 19t@19, ROW 19t@38, ROW 19t@57, ROW 19t@76, ROW 19t@95

**unit (8) ×15:** PHASE 16x10t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t

**tail (6):** PHASE 16x10t@4794, ROW 19t@4973, ROW 19t@4992, ROW 19t@5011, ROW 19t@5030, ROW 19t@5049

**closing:** 19 + sum(window+18) = 5049 = measured

### i2c-w100 — 27971 ticks (reason 0x01)

**pre (5):** ROW 19t@19, ROW 19t@38, BYTE-lit 21t@57, BYTE-lit 21t@78, ROW 19t@99

**unit (7) ×16:** BYTE-TX 23t → PHASE 16x100t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t

**tail (4):** BYTE-lit 21t@27910, ROW 19t@27931, BYTE-lit 21t@27950, ROW 19t@27971

**closing:** 19 + sum(window+18) = 27971 = measured

cross-check: G2.04 standalone-TB timeline []identical (see fire-timelines.json).

### i2c-w400 — 8771 ticks (reason 0x01)

**pre (5):** ROW 19t@19, ROW 19t@38, BYTE-lit 21t@57, BYTE-lit 21t@78, ROW 19t@99

**unit (7) ×16:** BYTE-TX 23t → PHASE 16x25t → ROW 19t → ROW 19t → ROW 19t → ROW 19t → ROW 19t

**tail (4):** BYTE-lit 21t@8710, ROW 19t@8731, BYTE-lit 21t@8750, ROW 19t@8771

**closing:** 19 + sum(window+18) = 8771 = measured

cross-check: G2.04 standalone-TB timeline []identical (see fire-timelines.json).

### i2c-rs — 3499 ticks (reason 0x01)

| exec | commit | window | kind |
|---|---|---|---|
| 0 | 19 | 1 | ROW 19t |
| 1 | 38 | 1 | ROW 19t |
| 2 | 57 | 5 | BYTE-TX 23t |
| 3 | 80 | 1601 | PHASE 16x100t |
| 4 | 1699 | 1 | ROW 19t |
| 5 | 1718 | 1 | ROW 19t |
| 6 | 1737 | 1 | ROW 19t |
| 7 | 1756 | 3 | BYTE-lit 21t |
| 8 | 1777 | 1 | ROW 19t |
| 9 | 1796 | 3 | BYTE-lit 21t |
| 10 | 1817 | 1 | ROW 19t |
| 11 | 1836 | 5 | BYTE-TX 23t |
| 12 | 1859 | 1601 | PHASE 16x100t |
| 13 | 3478 | 3 | BYTE-lit 21t |
| 14 | 3499 | 1 | ROW 19t |
**closing:** 19 + sum(window+18) = 3499 = measured

cross-check: G2.04 standalone-TB timeline []identical (see fire-timelines.json).

### i2c-stretch-ok — 1521 ticks (reason 0x01)

| exec | commit | window | kind |
|---|---|---|---|
| 0 | 19 | 1 | ROW 19t |
| 1 | 38 | 1 | ROW 19t |
| 2 | 57 | 1 | ROW 19t |
| 3 | 76 | 5 | BYTE-TX 23t |
| 4 | 99 | 401 | PHASE 16x25t |
| 5 | 518 | 1 | ROW 19t |
| 6 | 537 | 1 | ROW 19t |
| 7 | 556 | 465 | WAIT (window 465) |
| 8 | 1039 | 1 | ROW 19t |
| 9 | 1058 | 5 | BYTE-TX 23t |
| 10 | 1081 | 401 | PHASE 16x25t |
| 11 | 1500 | 3 | BYTE-lit 21t |
| 12 | 1521 | 1 | ROW 19t |
**closing:** 19 + sum(window+18) = 1521 = measured

cross-check: G2.04 standalone-TB timeline []identical (see fire-timelines.json).

### i2c-stretch-to — 100000 ticks (reason 0x11)

| exec | commit | window | kind |
|---|---|---|---|
| 0 | 19 | 1 | ROW 19t |
| 1 | 38 | 1 | ROW 19t |
| 2 | 57 | 1 | ROW 19t |
| 3 | 76 | 5 | BYTE-TX 23t |
| 4 | 99 | 401 | PHASE 16x25t |
| 5 | 518 | 1 | ROW 19t |
| 6 | 537 | 1 | ROW 19t |
| 7 | 556 | 99444 | WAIT-limit N=99444 (fault at first_fire+N) |
**closing:** fault at WAIT limit: last block first_fire=556, N=99444, run_ticks = 556+99444 = 100000

### i2c-r100 — 27654 ticks (reason 0x01)

**pre (7):** ROW 19t@19, ROW 19t@38, BYTE-lit 21t@57, BYTE-lit 21t@78, ROW 19t@99, BYTE-lit 21t@118, PHASE 16x100t@139

**unit (6) ×15:** ROW 19t → ROW 19t → ROW 19t → ROW 19t → BYTE-lit 21t → PHASE 16x100t

**tail (9):** ROW 19t@27498, ROW 19t@27517, ROW 19t@27536, ROW 19t@27555, ROW 19t@27574, BYTE-lit 21t@27593, ROW 19t@27614, BYTE-lit 21t@27633, ROW 19t@27654

**closing:** 19 + sum(window+18) = 27654 = measured

### i2c-r400 — 8454 ticks (reason 0x01)

**pre (7):** ROW 19t@19, ROW 19t@38, BYTE-lit 21t@57, BYTE-lit 21t@78, ROW 19t@99, BYTE-lit 21t@118, PHASE 16x25t@139

**unit (6) ×15:** ROW 19t → ROW 19t → ROW 19t → ROW 19t → BYTE-lit 21t → PHASE 16x25t

**tail (9):** ROW 19t@8298, ROW 19t@8317, ROW 19t@8336, ROW 19t@8355, ROW 19t@8374, BYTE-lit 21t@8393, ROW 19t@8414, BYTE-lit 21t@8433, ROW 19t@8454

**closing:** 19 + sum(window+18) = 8454 = measured

### i2c-ack — 676 ticks (reason 0x01)

| exec | commit | window | kind |
|---|---|---|---|
| 0 | 19 | 1 | ROW 19t |
| 1 | 38 | 1 | ROW 19t |
| 2 | 57 | 5 | BYTE-TX 23t |
| 3 | 80 | 401 | PHASE 16x25t |
| 4 | 499 | 1 | ROW 19t |
| 5 | 518 | 3 | BYTE-lit 21t |
| 6 | 539 | 1 | ROW 19t |
| 7 | 558 | 1 | ROW 19t |
| 8 | 577 | 1 | ROW 19t |
| 9 | 596 | 1 | ROW 19t |
| 10 | 615 | 3 | BYTE-lit 21t |
| 11 | 636 | 1 | ROW 19t |
| 12 | 655 | 3 | BYTE-lit 21t |
| 13 | 676 | 1 | ROW 19t |
**closing:** 19 + sum(window+18) = 676 = measured

cross-check: G2.04 standalone-TB timeline []identical (see fire-timelines.json).

### i2c-nack — 596 ticks (reason 0x02)

| exec | commit | window | kind |
|---|---|---|---|
| 0 | 19 | 1 | ROW 19t |
| 1 | 38 | 1 | ROW 19t |
| 2 | 57 | 5 | BYTE-TX 23t |
| 3 | 80 | 401 | PHASE 16x25t |
| 4 | 499 | 1 | ROW 19t |
| 5 | 518 | 3 | BYTE-lit 21t |
| 6 | 539 | 1 | ROW 19t |
| 7 | 558 | 1 | ROW 19t |
| 8 | 577 | 1 | ROW 19t |
| 9 | 596 | 1 | ROW 19t |
**closing:** 19 + sum(window+18) = 596 = measured

cross-check: G2.04 standalone-TB timeline []identical (see fire-timelines.json).
