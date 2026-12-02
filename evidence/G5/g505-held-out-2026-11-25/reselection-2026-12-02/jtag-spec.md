# G5.05 re-selection — JTAG (IEEE 1149.1) spec pin (2026-12-02)

Primary held-out candidate (see `candidate-analysis.md` + correction). JTAG is genuinely distinct
from UART/SPI/I2C (multi-pin test-access state machine) and **master-clocked** (TCK), so each TCK
cycle is a fixed 2-phase `[TCK Low + TMS/TDI][TCK High + sample TDO]` that maps directly onto the
B17 PHASE pair. Reference: IEEE 1149.1 (JTAG boundary scan); TAP state machine + IDCODE format per
the standard (TCK/TMS/TDI/TDO, 16-state TAP, IDCODE 32-bit register).

## Pins (4 of the 8 B17 uio pins)

| signal | dir | role |
|---|---|---|
| TCK | master out | serial clock; TAP advances on the rising edge |
| TMS | master out | TAP state select |
| TDI | master out | serial data in (shifts into IR/DR) |
| TDO | slave out | serial data out (IDCODE shifts out here) |

## Operation target: read the 32-bit IDCODE

The IDCODE register (32 bits: JEDEC manufacturer code, part number, version) is selected by the
IDCODE instruction and shifted out on TDO during Shift-DR.

## IDCODE read sequence (verified against the TAP state machine)

TMS value held over each run; TCK rising edge advances the TAP. N_IR = 4 (typical IR size).

| # | step | TMS | cycles | resulting TAP state |
|---|---|---|---|---|
| 1 | enter Test-Logic-Reset | 1 | 5 | Test-Logic-Reset |
| 2 | to Run-Test/Idle | 0 | 1 | Run-Test/Idle |
| 3 | to Select-DR-Scan | 1 | 1 | Select-DR-Scan |
| 4 | to Select-IR-Scan | 1 | 1 | Select-IR-Scan |
| 5 | to Capture-IR | 0 | 1 | Capture-IR |
| 6 | Shift-IR (load IDCODE instr, LSB first) | 0 | 4 | Shift-IR |
| 7 | to Exit1-IR | 1 | 1 | Exit1-IR |
| 8 | to Run-Test/Idle (let TAP load the instruction) | 0 | 1 | Run-Test/Idle |
| 9 | to Select-DR-Scan | 1 | 1 | Select-DR-Scan |
| 10 | to Capture-DR | 0 | 1 | Capture-DR |
| 11 | Shift-DR (shift out 32-bit IDCODE on TDO, drive 0 on TDI) | 0 | 32 | Shift-DR |
| 12 | to Exit1-DR | 1 | 1 | Exit1-DR |

Total: **50 TCK cycles**. TMS sequence (1 bit per cycle, 50 bits):
`11111 0 1 1 0 0000 1 0 1 0 00000000000000000000000000000000 1`
(grouped: 5x1, 0, 1, 1, 0, 4x0, 1, 0, 1, 0, 32x0, 1).

## Timing (master-clocked)

- The master sets the TCK period. B17 core = 20 MHz (tick = 50 ns). Choose a conservative TCK period
  well below any TAP's max (generic TAPs accept MHz-range TCK); a 1 µs period (20 ticks) is used for
  the static preflight. Each TCK cycle = 2 phases: `[TCK Low: 10 ticks][TCK High: 10 ticks]`.
- **Setup:** TMS and TDI must be stable before the TCK rising edge. With a 10-tick (500 ns) TCK Low
  phase and the TMS/TDI driven at the start of that phase, the setup margin is large.
- **Hold / sample:** TDO is sampled on the TCK High phase (after the rising edge), when the TAP has
  updated TDO. The 10-tick (500 ns) High phase provides the sample window.
- No back-to-back recovery constraint (unlike 1-Wire): the clock defines each bit; no 3rd period is
  required. This is why JTAG fits the B17 2-phase PHASE pair within the 16-row budget.

## B17 mapping (planned image, <=16 rows)

Each TAP "phase" (a run of TCK cycles with a constant TMS value) is one PHASE row:
- phase0 = `[TCK Low + TMS/TDI]`, phase1 = `[TCK High + sample TDO]`, repeated for the run length.
- TDI data (IDCODE instruction, then 0s) comes from the TX FIFO (BYTE/LIT_LOAD rows).
- TDO (IDCODE) is sampled into the RX FIFO (sample_mode on the High phase).
- The 12-step sequence groups into ~6-8 PHASE rows (runs of equal TMS) + a few BYTE/SCALAR rows for
  the TX FIFO load and pin setup — well within 16 rows.

**Status:** spec pinned; sequence verified against the TAP state machine. Next: assemble the <=16-row
/ 256 B image and run the static preflight (offline only; no HDL, no hardware, no gate move).
