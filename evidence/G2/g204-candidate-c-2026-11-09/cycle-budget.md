# G2.04 Candidate C (C128) cycle budget and timing model

Date: 2026-11-09 (I2C sections 2026-11-10). Scope: C128 descriptor engine
timing model + UART TX 115200, UART RX 115200, SPI mode 0 @ 1 MHz, SPI mode
3 @ 1 MHz, I2C master 100/400 kHz, and the G2.04 acceptance
extended tests (repeated START, clock stretching, conditional NACK/ACK)
+ configuration storage and control overhead.
Clock: 50 ns (20 MHz), 1 tick = 1 clock. Evidence: `uart-tx/` (native + checker),
`uart-tx-chipsim/run-1/`, `uart-rx/` (native + checker),
`uart-rx-chipsim/run-1/`, `spi0/` (native + checker), `spi0-chipsim/run-1/`,
`spi3/` (native + checker), `spi3-chipsim/run-1/`, `i2c100/` (native + checker),
`i2c100-chipsim/run-1/`, `i2c400/` (native + checker), `i2c400-chipsim/run-1/`,
`i2c-rs/` (repeated START, native + checker + chipsim run-1),
`i2c-stretch/` (clock stretching, native + checker + chipsim run-1),
`i2c-nack/ack/` and `i2c-nack/nack/` (conditional NACK/ACK, native + checker
+ chipsim run-1 each).

## C128 execution cost model (measured)

- Row-to-row cost (non-spin rows): **19 ticks** (fetch pipeline latency; consecutive
  rows fire at +19: e.g. ROUTE@19, LSET@38, LIT@57, ...).
- WAIT row (cond=1, N spins): first fire at t, spins every tick, commit at t+N,
  next row at t+N+19. WAIT requires a valid limit (`LIMITABS`/`LIMITEVT`) or
  `dynamic_illegal` faults (reason 0x11 family).
- PHASE row (kind=1, 8 pairs, duration 174, drive_at=0, sample_mode=1):
  8 x 174 = **1392 ticks**. Each phase: drive `shift[7]` onto the routed pin at
  phase entry, then serial shift `{shift[6:0], 0}` (MSB-first).
- Routed pin (ROUTE mode 1): pin follows `driven` continuously; a GPIO write to the
  routed pin deactivates the route. Serial DRIVE commits `driven <= shift_data[7]`
  (dir=0). `driven` resets to 0 at run start, so the pin goes Low as soon as the
  route activates (byte-0 start bit).

## UART TX 115200 mapping (16 rows, 256 B image = full image)

| row | op              | note |
|-----|-----------------|------|
| 0   | ROUTE pin0 m1   | activate serial route on TX pin |
| 1   | LSET L1=16      | byte counter |
| 2   | LIT_LOAD 0      | start-bit literal (bit 7 = 0) |
| 3   | DRIVE dir=0     | start bit Low |
| 4   | LIMITEVT 1625   | L = E+1625 (survives byte + next LIMITEVT) |
| 5   | WAIT 60         | start-bit tail |
| 6   | TX_REQ          | request tx_mem[consumed] |
| 7   | TX_LOAD         | byte into shift register, nbit=0 |
| 8   | PHASE 8x174     | 8 data bits, drive+shift per phase |
| 9   | LIT_LOAD 0x80   | stop-bit literal (bit 7 = 1, MSB-first) |
| 10  | DRIVE dir=0     | stop bit High |
| 11  | LIMITEVT 271    | L = E+271 (survives until next byte LIMITEVT) |
| 12  | WAIT 136        | stop-bit tail |
| 13  | LOOP L1         | >1 -> row 2, else row 15 |
| 14  | NOP             | pad |
| 15  | END 1           | done, reason 0x01 |

Per-byte layout (relative to start DRIVE at t0; t0 = 76 + 1816k for byte k,
byte 0 start is the route-on edge at 19):

- t0+19 LIMITEVT, t0+38 WAIT60 (commit t0+98), t0+117 TX_REQ, t0+136 TX_LOAD,
  t0+155 PHASE entry.
- Data bits b7..b0 driven at t0+155+174j (j=0..7) -- exactly 174 ticks apart.
- Stop LIT t0+1566, stop DRIVE t0+1585, LIMITEVT t0+1604, WAIT136 t0+1623..t0+1758,
  LOOP t0+1778, next start t0+1816.
- **Byte period: 1816 ticks** = 10 x 174 + 76. Bit period 174 ticks =
  114,942.5 baud (-0.228% vs 115200, within UART tolerance).
- Start bit: 155 ticks (bytes 1-15), 212 ticks (byte 0, route-on to first drive).
  Stop bit: 231 ticks. A peer that resyncs on each falling start edge samples
  data at start+261+174k and stop at start+1672; margins >= 11 ticks.

## Result

- Native: 16/16 CAP == TX pattern, 16/16 stop bits, TERMINAL done=1 fault=0
  reason=01 ticks=29113 tx=16. Checker `check_c128_uart_tx.py` PASS (log + VCD
  timing: 16 start edges, 1816 period, 174 grid, stop ok).
- Chipsim (run-1): identical result, ok=true, 16/16 CAP, TERMINAL done=1 fault=0.

## Lessons (C128)

- MSB-first literal: with dir=0 the driven bit is `shift_data[7]`; a stop-bit
  literal of `1` (0x01) drives 0. Use `0x80`.
- Byte-order mirror (same as A32/B64): DUT transmits MSB-first; the testbench
  peer must assemble `sreg[7-k] = kth received bit`.
- `LIMITABS` (absolute from t=0) breaks inside loops; use `LIMITEVT` (E+arg)
  where E is the last stamped tick.

## C128 UART RX 115200 (16 bytes) — PASS (2026-11-10)

Evidence: `uart-rx/` (native + chipsim `uart-rx-chipsim/run-1`, identical).
16/16 RXREAD == expected, TERMINAL done=1 fault=0 reason=01 rx=16 ticks=28083,
no REJECT. Checker `check_c128_uart_rx.py` PASS (log + VCD peer-grid 174/1740).

### Program (16 rows, 256 B)

| row | op | notes |
|---|---|---|
| 0 | LIMITEVT 0xFFFFE | L = E+1048574 (E=0 at reset); covers whole run |
| 1 | LSET L1=16 | byte counter |
| 2 | LIT_LOAD 0x00 collect=1 | shift_valid=1, nbit=0, collect=1 |
| 3 | WAIT obs[0] Low, N=155 | **start alignment**: entry lands exactly at bit-0 edge |
| 4 | PHASE 8 pairs {174, sample 87, src=obs[0], mode 0, dir=0} | b0..b7 at bit centers |
| 5 | WAIT obs[0] High, N=2 | stop bit |
| 6 | RX_PUSH | nbit=8, collect=1 |
| 7 | NOP | **commit carrier**: rx_mem write happens on this fire |
| 8 | LIT_LOAD 0x00 collect=1 | rearm (legal: collect already cleared by commit) |
| 9 | LOOP L1 | alt=3 (wait_start), next=15 |
| 10-14 | NOP | pad |
| 15 | END 1 | |

### Key semantics discovered (from `g2_c128.sv` / `g2_ac_serial_payload.sv`)

- **PHASE even-pair machine**: pairs alternate P0,P1,P0,...; `remaining =
  repeat_minus_one+1`; decrement only after a **P1** finish; retire only when a
  P1 finishes with `remaining==1`. Total pairs = 2×(repeat_minus_one+1). An
  odd pair count never retires (walks into extra phases); a 1-pair row runs 2
  phases. 8 pairs ⇒ `repeat_minus_one=3` (as in TX).
- **WAIT N**: success on the (N+1)-th... precisely: fire 1 (cond true) sets
  `wait_seen`; `wait_success = count >= N-1` where count increments per further
  true fire ⇒ success = first_true + N, retire same tick, next row +19.
  N=155 ⇒ PHASE entry = start_edge + 174 exactly (start bit is 174 Long:
  156 consecutive Low fires fit with 18-tick margin). This removes any
  residual-phase row entirely — one 8-pair PHASE row samples b0..b7 at
  bit centers (phase k: [E+174+174k, +174), sample at +87).
- **LIT_LOAD legality**: `raw_illegal` if `load_literal && (collect ||
  rx_pending_valid)`. After RX_PUSH the pending must be committed (on the next
  row fire) before any LIT_LOAD/TX_LOAD — hence the NOP commit carrier at
  row 7.
- **Byte order**: DUT shifts observed bit into bit 0 (dir=0). Peer sends
  **MSB-first** (bit 7 first) ⇒ rx_mem holds the byte as sent (consistent with
  the C128 UART TX MSB-first wire convention). An LSB-first peer would store
  the bit-reversed byte.
- **RX read**: `rx_read_valid = !running && rx_re && addr < rx_count`; read
  after done.

### Timing grid (byte k, start edge E_k = 300 + 1740k in run_ticks)

WAIT_start success E+155 → PHASE [E+174, E+1566) samples at E+261+174i →
WAIT_stop [E+1585, E+1587] → RX_PUSH E+1606 → commit E+1625 → rearm E+1644 →
LOOP E+1663 → next WAIT_start E+1682 (spins 58 ticks before next edge).
Run ends E15+1683 = 28083. Bit period 174 ticks = 114,942.5 baud (−0.228%).

## SPI mode 0 (CPOL=0, CPHA=0) @ 1 MHz mapping (16 rows, 256 B image)

Pin contract (G1.02 baseline): SCLK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3.
Initial pin params: `initial_value=0x0a` (SCK Low, MOSI/MISO/CSn High),
`initial_oe=0x0b` (SCK/MOSI/CSn output-enabled, MISO input),
`drive_allow=0x0b`, `open_drain=0`.

| row | op | note |
|-----|----|----|
| 0   | ROUTE pin1 m1 a1 | serial route on MOSI (arg = 1 + 8 + 32 = 41) |
| 1   | LSET L1=16        | byte counter |
| 2   | GPIO pin3 v0 oe1 | CSn Low (arg = 19) |
| 3   | TX_REQ            | request tx_mem[consumed] |
| 4   | TX_LOAD c1        | byte into shift register, nbit=0, collect=1 |
| 5   | PHASE rm1=7       | 16 pairs, dir=0, input_src=4 (obs[2]=MISO) |
| 6   | GPIO pin3 v1 oe1 | CSn High (arg = 27) |
| 7   | RX_PUSH           | push shift byte to rx pending (nbit=8, collect=1) |
| 8   | NOP               | commit carrier (clears rx_pending_valid, writes rx_mem) |
| 9   | LOOP L1           | alt=2 -> row 2 (next byte), else row 15 |
| 10-14 | NOP x5         | pad |
| 15  | END 1             | done, reason 0x01 |

PHASE pair encoding (48-bit each):
- P0 = {dur=10, drive_at=0, sample_at=255, pin=0, pin_cmd=1, mode=0}: SCK Low
  (drive, value=0, oe=1) at entry; MOSI = shift[7] via the serial route (MSB).
- P1 = {dur=10, drive_at=255, sample_at=0, pin=0, pin_cmd=2, mode=0}: SCK High
  (drive, value=1, oe=1) at entry; capture MISO = obs[2] and shift
  (bit_in -> bit 0, dir=0).

**pin_cmd encoding (verified against RTL + trace)**: 0 = no GPIO write,
1 = drive Low (value=0, oe=1), 2 = drive High (value=1, oe=1), 3 = **release**
(value=0, oe=0). The first SPI0 attempt used pin_cmd=3 for SCK Low; SCK floated
to the pull-up High and the peer saw no edges (RXREAD all 0xff) — fixed by
pin_cmd=1.

### Timing grid (byte k)

CSn Low at 57+312k, PHASE [217+312k, 377+312k) (16 pairs x 10 ticks = 160),
CSn High at 236+312k, RX_PUSH 255+312k, commit 274+312k, LOOP 293+312k,
next CSn Low 312+312k. Byte period = 312 ticks (7 rows x 19 + 160 PHASE).
SCK: 20 ticks/bit within every CSn-Low window = exactly 1 MHz on the wire
(128 rising edges measured; intra-byte rise gap 20, inter-byte gap 172;
CSn-Low span 236 ticks = 160 PHASE + 5 rows x 4... measured 236).
Last byte: CSn High 4897, run ends at 5049 (TERMINAL ticks=5049).

### Wire/bit-order notes

- DUT TX: shift[7] first on MOSI (MSB-first); DUT RX: observed bit -> bit 0
  (dir=0); an MSB-first peer therefore stores the byte as sent.
- Peer MISO schedule (mode 0, per-byte CS pattern): byte 0 SCK is already Low
  at CSn fall, so its first P0 shows no falling edge and the DUT samples
  [CS-drive, fall1..fall7]; bytes k>=1 start with SCK High, so all 8 P0s are
  real falling edges and the DUT samples [fall1..fall8]. The TB drives
  miso[0][7] at byte-0 CSn fall + bits 1..7 on the 7 falling edges, and for
  byte k>=1 drives bits 8k..8k+7 on the 8 falling edges (CSn-fall drive
  overwritten, harmless).
- Verilog index pitfall hit in the TB: `miso[(fcnt-1)>>3]` with 8-bit fcnt
  computes `fcnt-1` in 32 bits (literal 1) -> index 0xFFF...7 -> out-of-range
  -> X. Use part-selects on a properly-offset counter (`miso[mbit[7:3]][...]`)
  instead of arithmetic on 8-bit values.
- TB host must load the image from `+IMAGE=image.hex` via $fopen/$fscanf
  (hardcoding 8'h00 stores an all-zero program; the DUT then loops a zeroed
  NOP row forever with no fault).

### Result

16/16 CAP == TX pattern, 16/16 RXREAD == MISO pattern (0x80+k), TERMINAL
done=1 fault=0 reason=01 ticks=5049 tx=16 rx=16, no REJECT. Native + checker +
chipsim (identical results).

## SPI mode 3 (CPOL=1, CPHA=1) @ 1 MHz mapping (16 rows, 256 B image)

Same pin contract as SPI0. Mode 3: SCK idle High, master drives MOSI on SCK
rising, both sides sample on SCK falling. Initial pin params:
`initial_value=0x0b` (SCK **High**), `initial_oe=0x0b`, `drive_allow=0x0b`.

| row | op | note |
|-----|----|----|
| 0   | ROUTE pin1 m1 a1 | serial route on MOSI (arg = 41) |
| 1   | LSET L1=16        | byte counter |
| 2   | GPIO pin3 v0 oe1 | CSn Low (arg = 19) |
| 3   | TX_REQ            | request tx_mem[consumed] |
| 4   | TX_LOAD c1        | byte into shift register, nbit=0, collect=1 |
| 5   | **DRIVE dir=0**   | MOSI = shift[7] = bit 7 (must be valid before the first SCK fall) |
| 6   | PHASE rm1=7       | 16 pairs, dir=0, input_src=4 (obs[2]=MISO) |
| 7   | GPIO pin3 v1 oe1 | CSn High (arg = 27) |
| 8   | RX_PUSH           | push shift byte to rx pending |
| 9   | NOP               | commit carrier |
| 10  | LOOP L1           | alt=2 -> row 2, else row 15 |
| 11-14 | NOP x4         | pad |
| 15  | END 1             | done, reason 0x01 |

PHASE pair encoding (vs SPI0: the two halves are **swapped**):
- P0 = {dur=10, drive_at=255, sample_at=0, pin=0, pin_cmd=1, mode=0}: SCK Low
  (falling edge) at entry; capture MISO = obs[2] and shift (bit_in -> bit 0).
- P1 = {dur=10, drive_at=0, sample_at=255, pin=0, pin_cmd=2, mode=0}: SCK High
  (rising edge) at entry; MOSI = shift[7] via the serial route (next bit).

The extra row vs SPI0 (row 5, DRIVE) sets MOSI = bit 7 during the initial SCK
High so the slave's first falling-edge sample is valid; the 16 PHASE pairs
then drive bits 6..0 on the 8 rising edges.

### Timing grid (byte k)

CSn Low at 57+331k, PHASE [133+331k, 293+331k) (16 pairs x 10 = 160),
CSn High at 312+331k, RX_PUSH 331+331k, commit 350+331k, LOOP 369+331k, next
CSn Low 388+331k. Byte period = 331 ticks (8 rows x 19 + 160 PHASE).
SCK: falls at 133+20i (i=0..7), rises at 143+20i; intra-byte fall gap 20
ticks (1 MHz), inter-byte fall gap 191 (SCK idle High between bytes),
CSn-Low span 255. Last PHASE ends 5258, END at 5353 (TERMINAL ticks=5353).

### Wire/bit-order notes

- Peer (mode 3 slave): drive miso[k][7] at CSn fall (valid during initial
  SCK High); drive bit 8k+i on rising edge i (i=1..7); rising edge 8 holds
  (CSn High follows). Sample MOSI on each SCK falling edge, MSB-first.
- DUT samples MISO on the 8 falling edges = [CS-drive, rise1..rise7] =
  bits 8k..8k+7 MSB-first; dir=0 shift stores the byte as sent (same
  convention as SPI0 / UART RX).
- DUT MOSI timeline: bit 7 from the DRIVE row (row 5), bits 6..0 from P1
  entries (rising edges 1..8); the last P1 (rising edge 8) drives the next
  byte's bit 7 one tick pattern later, harmless (CSn High follows, slave
  stopped sampling).

### Result

16/16 CAP == TX pattern, 16/16 RXREAD == MISO pattern (0x80+k), TERMINAL
done=1 fault=0 reason=01 ticks=5353 tx=16 rx=16, no REJECT. Native + checker
(`check_c128_spi3.py`: 128 SCK falls / 128 rises in CSn-Low, spans 255,
fall gaps 20/191) + chipsim run-1 (ok=true, identical results).

## I2C master (100 kHz and 400 kHz, standard-mode open-drain)

### Pin contract and initial state

SCL = uio0, SDA = uio1 (G1.02 baseline). Both open-drain with pull-ups:
`initial_value=0x00, initial_oe=0x02, drive_allow=0x03, open_drain=0x03`.
SCL is driven Low / released (never driven High). SDA is on the serial route
in mode 2 (open-drain): driven=0 -> Low, driven=1 -> released; the route
drives only when goe[SDA]=1 (initial_oe[1]=1), so the DUT pin init drives
SDA Low at run_start.

### The BYTE record (kind 2)

The I2C mapping fits 16 rows because of the assembler's microcoded BYTE
record: one row loads a byte and drives its bit 7 in the same record.
- TX BYTE (load_kind=1, collect=1, drive_after=1): TX_REQ -> (1t) ->
  TX_LOAD -> serial_drive -> retire. 4 ticks after entry, 1 row.
- Literal BYTE (load_kind=2, literal, drive_after=1): LIT_LOAD ->
  serial_drive -> retire. 2 ticks after entry.

The BYTE machine's TX path has no legality conflict: TX_REQ at entry sets
tx_pending; the response fires 1 tick later; TX_LOAD runs at step 4 with
tx_response_valid=1; serial_drive at step 5 sets driven = shift[7] (dir=0).
(Literal loads are load_kind=2; load_kind=3 is reserved; the push_rx BYTE
path is not used - a scalar RX_PUSH row is used instead.)

### 16-row program (same for both rates; only PHASE durations differ)

| Row | Row | Purpose |
|-----|-----|---------|
| 0   | ROUTE pin1 mode2 active1 (arg=49) | SDA serial route, open-drain mode |
| 1   | LSET L1=16 | byte counter |
| 2   | BYTE lit=0x80 + drive | SDA released (High) |
| 3   | BYTE lit=0x00 + drive | SDA Low = START (SCL High) |
| 4   | GPIO SCL Low (arg=16) | SCL Low before bit 7 |
| 5   | BYTE TX (load_kind=1, collect=1, drive) | byte load + SDA=bit 7 in one row |
| 6   | PHASE rm1=7 (16 phases), dir=0 | 8 SCL cycles: SDA=bit k, shift 0 |
| 7   | GPIO SCL Low (arg=16) | ACK cycle: fall (peer drives ACK Low) |
| 8   | GPIO SCL release (arg=8) | ACK cycle: High (19t) |
| 9   | GPIO SCL Low (arg=16) | back to Low before next byte |
| 10  | RX_PUSH | push 0x00 (nbit=8 after the 8 shifts) |
| 11  | LOOP L1 (alt=5, next=12) | carries the rx commit, decrements, branches |
| 12  | BYTE lit=0x00 + drive | SDA Low before STOP |
| 13  | GPIO SCL release (arg=8) | SCL High before STOP |
| 14  | BYTE lit=0x80 + drive | SDA released = STOP |
| 15  | END 1 | done, reason 0x01 |

PHASE pair encoding: P0 = {dur, drive_at=0, sample_at=255, pin=0,
pin_cmd=1 (SCL Low), mode=0}; P1 = {dur, drive_at=255, sample_at=0, pin=0,
pin_cmd=3 (SCL release), mode=1 (shift 0)}. Durations: 100 (100 kHz) or 25
(400 kHz) ticks. rm1=7 -> 16 phases = 8 SCL cycles; the last phase (P1#8)
leaves SCL High and nbit=8, so row 7's SCL Low is the ACK fall.

### Timing grid (byte k)

Row 5 (TX BYTE) fires at T: machine 4t, PHASE entry T+23, PHASE span
[ T+23, T+23+16*dur ), rows 7-11 at +19 each, next TX BYTE at
T + 23 + 16*dur + 5*19 + 19.
- 100 kHz (dur=100): byte period = 1737 ticks; SCL period 200 (100 kHz);
  run_ticks = 27971.
- 400 kHz (dur=25): byte period = 537 ticks; SCL period 50 (400 kHz);
  run_ticks = 8771.
First SCL fall at tick 375 (rows 0-4 pre-roll).

### Wire behavior notes

- The DUT pin init (initial_oe[1]=1, initial_value[1]=0) drives SDA Low at
  run_start, then row 2 releases it: a compliant slave sees START/STOP
  (an empty transfer) before the real START at row 3. Both are expected;
  the peer handles them with re-START. This is why the log shows
  PEER START #1 / PEER STOP #1 before the real pair.
- ACK cycle: the 3 scalar rows (7-9) compress the ACK SCL-High to 19 ticks
  (row fetch cost) instead of a full SCL-High period. The behavioral peer
  drives ACK on the 9th SCL fall and releases on the 10th; no DUT logic
  reads the ACK (TX-only I2C, parity with the A32 mapping).
- DUT RX: all data bits shift out (P1 mode=1 forces bit_in=0), so RX_PUSH
  stores 0x00 per byte; the peer CAP verifies the wire byte-for-byte.

### Peer (behavioral I2C slave, edge-driven on raw_pins)

- START = SDA 1->0 while SCL High (re-START resets the byte counter);
  STOP = SDA 0->1 while SCL High while started.
- SCL rises 1..8: sample SDA (MSB-first into sreg). SCL fall after the 8th
  rise: drive SDA Low (ACK). Next SCL fall: release SDA, emit CAP.
- `===` x-guards on the raw bus; SDA-edge and SCL-edge blocks are
  separate (no posedge polling, race-free vs the DUT commits).

### Result

100 kHz: 16/16 CAP == TX pattern, 16/16 RXREAD == 00, TERMINAL done=1
fault=0 reason=01 ticks=27971 tx=16 rx=16, PEER OK bytes=16 starts=2 stops=2.
400 kHz: same, ticks=8771. Native + checkers (check_c128_i2c100.py: 4
SDA-while-SCL-High edges = 2 START + 2 STOP; 128 data SCL-High windows
(112 x 100t + 16 x 119t per-byte last); 16 ACK windows of 19t; 8 data
cycles per byte at 200t; byte period 1737t) and (check_c128_i2c400.py:
windows 25t/44t, 50t cycles, 537t period) + chipsim run-1 for both (ok=true,
identical results).

## I2C extended tests (G2.04 acceptance: conditional responses, repeated START,
## clock stretching, runtime input dependencies) — 2026-11-10

All extended programs are <= 16 rows (the C128 v0 assembler hard limit:
"rows must be a list of 1..16 descriptors"), which forced the compact designs
below. All use the baseline pin contract (SCL=uio0, SDA=uio1, open-drain,
initial_value=0x00, initial_oe=0x02, drive_allow=0x03, open_drain=0x03) and
the host sequence begin_load -> image_we[N] -> tx_we[16] -> seal -> arm -> start.

### Open-drain SDA-hold insight (found while designing these tests)

- Route mode 2 (open-drain): `driven=0` -> SDA driven Low; `driven=1` -> SDA
  released (High via pull-up). The wire is the AND of DUT-drive, peer-drive,
  pull-up.
- After the PHASE (8 P0/P1 pairs), `driven` still holds b0 (the bit driven at
  P0#8; `driven` only changes on DRIVE/serial-drive actions, not on the P1
  shifts). So during the ACK cycle the DUT's SDA = b0: b0=1 -> released High,
  b0=0 -> driven Low.
- Peer ACK (drive Low) is visible in both cases. Peer NACK (release) is only
  visible when the DUT also releases: a literal BYTE row (literal=0x80,
  drive_after=1) sets driven=1 (LIT_LOAD + serial-drive) and opens SDA for the
  slave's ACK/NACK on the ACK SCL-High.
- A STOP edge (SDA 0->1 while SCL High) needs SDA Low just before it: choose
  an even byte (b0=0) or drive Low first. If the peer still holds the ACK
  (Low) from the ACK cycle, the DUT's release cannot create the STOP edge:
  either complete the 10th SCL fall (the peer releases SDA on it) or stop
  right after the 8th data bit (no ACK cycle), which is electrically a valid
  abort-style STOP and the peer CAPs the full byte at the STOP.

### Repeated START (i2c-rs/, 100 kHz, 15 rows)

Program: ROUTE -> SCL-L -> TX(0x05) -> PHASE -> SCL-L/SCL-rel (ACK cycle) ->
SCL-L -> BYTE(lit 0x80, drive) (SDA High, SCL Low) -> SCL-rel (SCL High) ->
BYTE(lit 0x00, drive) (SDA 1->0 while SCL High = REPEATED START) -> SCL-L ->
TX(0xA4) -> PHASE -> BYTE(lit 0x80, drive) (SDA 0->1 while SCL High = STOP) ->
END(1).

- The prelude has no lit80/lit00 rows: SDA is already Low from pin init, so
  the run-start pin-init edge IS the transfer START (peer arms at t=260) and
  no spurious START/STOP pair appears.
- The RS SCL-High (row SCL-rel) is sampled by the peer as a spurious data bit,
  discarded by the re-START re-arm (nd=0, sreg=0).
- Wire: 3 SDA edges while SCL High (START 260, repeated-START 2057, STOP 3739);
  15 bounded data windows (14x100t + byte0-last 119t); RS SCL-High window 20t;
  intra-byte 200t; byte period r1-to-r1 1779t (boundary gap 379t).
- TERMINAL done=1 fault=0 reason=01 ticks=3499 tx=2 rx=0; PEER OK bytes=2
  starts=2 stops=1. PASS: native + check_c128_i2c_rs.py + chipsim run-1.

### Clock stretching (i2c-stretch/, 400 kHz, 13 rows)

Program: ROUTE -> LIMITABS(100000) -> SCL-L -> TX(0x05) -> PHASE(25t) ->
SCL-L (F9) -> SCL-rel (masked) -> WAIT(cond=observed[0]=SCL, invert=0,
stable_ticks=0) -> SCL-L (F10) -> TX(0xA4) -> PHASE(25t) -> BYTE(lit 0x80,
drive) (STOP after the 8th bit, no ACK cycle) -> END(1).

- The behavioral peer stretches byte 0: on F9 it drives SDA Low (ACK) and
  holds SCL Low for 500 ticks, then releases. The DUT's SCL-rel row is masked
  (peer holds), the WAIT row spins (1 tick per fire) until SCL rises, F10
  completes the cycle, and the peer releases SDA and CAPs the byte.
- LIMITABS(100000) arms the limit the WAIT row requires; the run (1521 ticks)
  finishes far inside it, so no limit fault.
- Wire: SCL-Low stretch window exactly 500t (746->1246); stretched ACK
  SCL-High window 21t (19t + WAIT success offset); data cycles 50t; byte 1
  STOP at 1729. TERMINAL done=1 fault=0 reason=01 ticks=1521 tx=2 rx=0;
  PEER OK bytes=2 starts=1 stops=1. PASS: native + check_c128_i2c_stretch.py
  + chipsim run-1.

### Conditional NACK/ACK (i2c-nack/{ack,nack}/, 400 kHz, 15 rows, 2 runs)

Program: ROUTE -> SCL-L -> TX(0x05) -> PHASE(25t) -> SCL-L (F9) ->
BYTE(lit 0x80, drive) (DUT releases SDA: peer's ACK/NACK becomes visible) ->
SCL-rel (ACK High) -> CMP(cond=observed[1]=SDA, invert=1 -> F = (SDA==0) =
ACK) -> BRANCH(cond=flag F): ACK -> SCL-L (F10) / BYTE(lit 0x00, drive) /
SCL-rel / BYTE(lit 0x80, drive) (STOP) / END(1); NACK -> END(2).

- ACK control run (peer drives ACK Low): DUT samples SDA=0, F=1, takes the
  STOP path. CAP 0=05 at F10, STOP at 916, TERMINAL done=1 fault=0 reason=01
  ticks=676; PEER OK bytes=1 starts=1 stops=1.
- NACK run (peer releases SDA, NACK High): DUT samples SDA=1, F=0, aborts.
  No STOP on the wire (run ends SCL High, SDA High), TERMINAL done=1 fault=0
  reason=02 ticks=596; peer CAPs the in-flight byte at finish (0x05);
  PEER OK-NACK bytes=1 starts=1 stops=0.
- The DUT control flow (rows taken, terminal reason, STOP presence, run
  length) depends on the peer's runtime pin input: this is the conditional
  response / runtime-input-dependency evidence. The ACK SCL-High window is 57t
  (CMP + BRANCH + SCL-L row fetches) instead of 19t.
- PASS (both runs): native + check_c128_i2c_nack_{ack,nack}.py + chipsim
  run-1 for each.

## Configuration storage and control overhead (G2.04 acceptance item)

- Image storage: 128 B (16 rows) or 256 B (32 row slots) register array in
  g2_record_fetch (testbenches instantiate .IMAGE_BYTES(256)). Every G2.04
  C128 program fits the 16-row assembler limit: baseline I2C 16 rows (128 B),
  repeated-START 15, stretch 13, conditional 15.
- Data storage: tx_mem 16 B and rx_mem 16 B (behavioral, g2_ac_serial_payload).
- Static pin configuration (host, before start): initial_value[7:0],
  initial_oe[7:0], drive_allow[7:0], open_drain[7:0] (4x8 b = 32 b).
- Arm configuration: arm_tx_count[4:0], arm_rx_capacity[4:0], entry_row[3:0]
  (14 b).
- Runtime control: stop (1 b, -> reason[7:0]), clear_execution (1 b),
  rx_re (1 b), rx_read_address[3:0].
- DUT control state: ~366 b in the main register group (timers E/D/L 3x21 b,
  phase machine selected_phase 48 b + selected_origin/selected_entry/old_origin
  3x22 b, loops 2x5 b, wait_count 14 b, byte_step 3 b, pc 8 b,
  CMask/CValue 2x8 b, literal_data 8 b, gpio/profile pins ~20 b, timer_target
  22 b, successor/next_byte_step 11 b, gate_wait_limit 19 b, remaining 5 b,
  armed_rx_capacity 5 b) plus the serial-payload state (~300 b, dominated by
  tx_mem/rx_mem 256 b).
- Host protocol cost: 21 + N ticks where N = image bytes written (1 negedge
  each for clear, begin_load, N x image_we, 16 x tx_we, seal, arm, start).
  128 B image: 149 ticks; full 256 B: 277 ticks. One-time per run; not
  counted in run_ticks.
- Per-row control overhead: the measured 19-tick row fetch dominates program
  execution and is accounted for in the cost model above.
