# G5.05 held-out protocol re-selection — candidate analysis (2026-12-02)

Supersedes the DS18B20 selection (see `../ds18b20-preflight-2026-12-02/qualified-negative-2026-12-02.md`).
DS18B20 1-Wire is NOT statically feasible within the 16-row/256 B budget: the >=1 us High
recovery between write slots needs a third electrical period per slot, which the B17 2-phase
PHASE pair cannot express within the budget (TREC = 0 after a write0 slot). This is a structural
blocker, not a parameter error.

## Selection constraints (G1 held-out requirement + B17 budget)

- Genuinely new, previously unimplemented; **distinct from UART / SPI / I2C** (and subsets such as SMBus).
- Executable on the unchanged B17 hardware via loaded program/configuration only.
- **Statically feasible within the 16-row / 256 B budget** (B17 PHASE = strict 2-phase pair
  `[phase0, phase1]` xN; back-to-back slots have no gap). A protocol whose bit/slot timing needs a
  third period (recovery / idle) between back-to-back units exceeds the budget (the DS18B20 lesson).
- Hardware: 8 bidirectional open-drain pins (uio0..uio7); 20 MHz core (tick = 50 ns);
  SCALAR=19 t, BYTE=21 t, PHASE=2-phase pair; WAIT (observe+debounce), LIMITABS, LOOP;
  TX/RX FIFO 16 B; CRC8 (0x31).

## Discriminator

A protocol fits the B17 2-phase PHASE pair when each bit/slot is a fixed
`[phase0 = setup/drive][phase1 = clock edge + sample]` cycle with **no required 3rd period**
between back-to-back units. Clocked, edge-defined protocols fit; protocols that need a
master-release-then-recovery High between back-to-back units (1-Wire class) do not.

## Candidates

| protocol | pins | structure | 2-phase fit | 3rd-period need | preliminary feasibility |
|---|---|---|---|---|---|
| **Microwire** (National/Philips) | CS, SCLK, IO (3) | clocked, half-duplex, open-drain IO | each bit = `[SCLK Low + IO setup][SCLK edge + sample]` | none (clock defines bit boundary) | **HIGH** — open-drain IO fits; simple CS-delimited transaction; fits well under 16 rows |
| PS/2 | CLK, DATA (2) | clocked, half-duplex, **slave clock-stretching** | master must follow variable slave clock | clock-follow (WAIT) complicates fixed 2-phase | MEDIUM-LOW — stretching breaks the fixed 2-phase cadence |
| JTAG (IDCODE read) | TCK, TMS, TDI, TDO (4) | clocked, TAP state machine | each TCK = `[TCK Low + TMS/TDI][TCK High + sample TDO]` | none, but fixed TMS sequence across pins | MEDIUM — fixed sequence is encodable; 4 pins + long TCK count is tighter |

Excluded: UART/SPI/I2C/SMBus (G1), 1-Wire class (TREC structural), CAN/RS-485 (differential, not open-drain).

## Recommendation

**Primary candidate: Microwire.** It is the strongest fit: clocked 2-phase structure maps directly
onto the B17 PHASE pair, open-drain IO matches the OD pins, CS delimits the transaction, and a
minimal (write N bytes + read M bytes) transaction fits comfortably within 16 rows with timing
margin at both clock bounds. **Alternatives:** JTAG (IDCODE read), then PS/2.

**Next:** detailed static-feasibility verification of Microwire — pin the datasheet/spec, derive
worst-case timing at fmin/fmax, assemble a <=16-row / 256 B image, and run the static preflight
(offline only; no HDL, no hardware, no gate move). If Microwire is not feasible, fall back to JTAG, then PS/2.


## Correction (2026-12-02): JTAG is the primary candidate, not Microwire

On pinning the references, the Wikipedia Microwire article is a section inside the SPI
article and describes Microwire as **"a strict subset of SPI: half-duplex"** (a 3-pin SPI
variant). The G1 held-out requirement is a protocol **distinct from UART/SPI/I2C**; a strict
SPI subset is not distinct enough. **Microwire is therefore excluded.**

**Corrected ranking:**
1. **JTAG (primary)** — genuinely distinct (multi-pin test-access state machine, IEEE 1149.1);
   **master-clocked** (TCK), so each TCK cycle is a fixed 2-phase `[TCK Low + TMS/TDI][TCK High +
   sample TDO]` that maps directly onto the B17 PHASE pair; a basic IDCODE read is a short fixed
   TMS/TCK sequence that fits within the 16-row budget (reset + Shift-DR + exit, each a repeated
   PHASE row). Well-documented (IEEE 1149.1; TAP state machine + IDCODE format).
2. **PS/2 (alternative)** — genuinely distinct, but **slave-clocked** (clock-stretching), so the
   master must follow a variable slave clock, which breaks the fixed 2-phase PHASE cadence.

**Next:** detailed static-feasibility verification of JTAG — pin the IEEE 1149.1 TAP state machine
and IDCODE read sequence, derive the TCK/TMS/TDI/TDO timing at the 20 MHz core (tick = 50 ns),
assemble a <=16-row / 256 B image, and run the static preflight (offline only; no HDL, no
hardware, no gate move). Fallback: PS/2.
