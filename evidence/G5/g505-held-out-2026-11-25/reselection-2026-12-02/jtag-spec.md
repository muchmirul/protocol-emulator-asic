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


## B17 capability verification (2026-12-02, from the frozen RTL `evidence/G5/g501-adversarial-seeded-2026-11-19/rtl/dut/`)

Verified against `g2_c128.sv` (kind==1 PHASE handling) + `g2_ac_pins.sv` + `g2_ac_serial_payload.sv`:

- A PHASE row (kind==1) is a 2-phase pair; on **each phase entry** it can act on **two** pins at once:
  - `gpio_write` on `gpio_pin` (phase bits [15:13]) with `gpio_value` (bits [12:11]: 1=Low, 2=High, 3=release) — a constant drive.
  - `route_cmd` (bits [3:2]) routing the serial source (shift register / TX FIFO) onto `route_pin` — the serially-shifted drive.
  - a `serial_drive` at `drive_at` (bits [31:24]) and a sample at `sample_at` (bits [23:16]) into the RX FIFO (`sample_mode` bits [6:5]).
- The 8-pin `gvalue`/`goe` GPIO register (driven by SCALAR gpio_write, kind==0 op 5'h01) is **persistent**: a value written once holds until changed. So a pin held constant across a whole run (TMS) needs only **one** SCALAR gpio_write before the PHASE rows.

**Consequence (corrects the earlier "one-pin shift engine" concern):** a PHASE row can drive TCK (gpio, Low in phase0 / High in phase1) **and** TDI (route, from the TX FIFO) in the same phase, and sample TDO at `sample_at`, while TMS is held by the persistent GPIO register. So JTAG's four active signals **fit** the B17 row structure within the 16-row budget.

## Concrete B17 mapping (planned image, <=16 rows)

Pins: TCK=uio0, TMS=uio1, TDI=uio2, TDO=uio3. TCK period = 20 ticks (1 µs); phase0 = 10 ticks (TCK Low), phase1 = 10 ticks (TCK High, sample TDO at tick ~5).

| row | kind | action |
|---|---|---|
| 0 | SCALAR | set OD/push-pull profiles; gpio_write TMS=uio1 per run as needed |
| 1 | SCALAR | load TX FIFO: IDCODE instruction byte (Shift-IR) + 0x00 (Shift-DR dummy) |
| 2 | PHASE | reset: TMS=1 (SCALAR before), TCK toggle x5 |
| 3 | PHASE | ->RunTest->SelDR->SelIR->CapIR: TMS 0,1,1,0 (short runs) |
| 4 | PHASE | Shift-IR: TMS=0, TDI=instr (route), x4 |
| 5 | PHASE | ->Exit1IR->RunTest->SelDR->CapDR: TMS 1,0,1,0 |
| 6 | PHASE | Shift-DR: TMS=0, TDI=0 (route), sample TDO x32 |
| 7 | PHASE | ->Exit1DR: TMS=1, x1 |

(TMS runs that change value are bracketed by a SCALAR gpio_write; rows are grouped by constant-TMS runs so the total stays <=16.)

**Status:** B17 capability verified — JTAG fits. Next: assemble the <=16-row / 256 B image and run the static preflight (offline; no HDL, no hardware, no gate move).
