# G2.03 candidate-B (B64) timing model and baseline mapping (2026-11-09)

Status: in progress. UART TX and SPI mode-0 verified (PASS, native + chipsim +
independent checker). I2C in progress. This is the experimental candidate-B
engine (64-bit compound rows), not the G1 framed host.

## Engine timing model (verified against RTL probe + measured traces)
- Row kinds: 0=ACT (GPIO+drive+shift+due+flow), 1=DATA (LIT/TX_TO_SHIFT/SHIFT_TO_RX/LSET),
  2=WAIT, 3=BRANCH, 4=SET, 5=TERM. 8 bytes/row, 32-row (256-byte) image max.
- `due` is relative to `phase_origin`; `phase_reset` (ACT/DATA bit 44, SET bit 13)
  updates phase_origin on fire.
- Warm pipeline: a due>0 row prefetches its successor -> 1 tick/row.
- Cold fetch: a due=0 row fires immediately and forces an 8-edge cold fetch of the
  next row; a loop/jump target is always cold (not in the fall-through lookahead).
- Measured: within a due-scheduled body, rows fire every `due` ticks exactly.

## UART TX 115200 (evidence: `uart-tx/`, `uart-tx-chipsim/run-1/`, both PASS)
- 18 rows / 144 bytes. Idle-high prologue, SET route pin0, per-byte body =
  LOAD_IMMEDIATE(0) phase_reset -> start ACT(due=174) -> TX_TO_SHIFT -> 8x data-bit
  ACT(drive+SHIFT_ZERO, due=174, lsb_first) -> LOAD_IMMEDIATE(1) -> stop ACT(due=174)
  -> LOOP0 -> TERM.
- 16/16 CAP bytes correct, all stop=1, done=1 fault=0. Intra-byte bit period 174 ticks
  = 115,200 baud (exact, 20 MHz).

## SPI mode 0 (evidence: `spi0/`, `spi0-chipsim/run-1/`, both PASS)
- 22 rows / 176 bytes. Full-duplex master: SCK=pin0 GPIO, MOSI=pin1 route PP
  (driven=shift[7], MSB-first, lsb_first=0), MISO=pin2, CSn=pin3.
- Unrolled 8-bit body (no L1 loop) to keep the byte boundary out of the hot path:
  per byte = TX_TO_SHIFT(phase_reset) -> 8x [SCK-low ACT(drive, due=10), SCK-high
  ACT(SHIFT_INPUT, due=10)] -> SHIFT_TO_RX -> LOOP0. 10-tick half-bit = 20 ticks/bit.
- 16/16 CAP == DUT TX; 16/16 RXREAD == peer MISO; done=1 fault=0.
- **Rate (measured):** within-byte SCK period = 20 ticks = **1 MHz** (112 bits).
  Byte boundary (sck_hi7 -> sck_lo0) = 32 ticks (+12 overhead from the TX_TO_SHIFT
  cold fetch). Average = 22.6 ticks/bit = **~882 kHz**.
- **Key G2.03 result:** candidate B reaches 1 MHz within bytes (the baseline SPI
  contract is met on the SCK clock), versus candidate A's 714,286 baud (-28.6%)
  average. The residual gap to a 1 MHz *average* throughput is the per-byte
  TX-load cold-fetch (+12 ticks/byte), an engine pipeline property, not a mapping
  limit.

## SPI mode 3 (evidence: `spi3/`, PASS)
- 22 rows / 176 bytes. Same structure as mode 0, but SCK idle High (CPOL=1). 16/16 CAP ==
  TX, 16/16 RXREAD == peer MISO, done=1 fault=0. Within-byte 1 MHz, average ~885 kHz
  (same byte-boundary overhead as mode 0). Modes 1-2 are the same structure with CPOL/CPHA
  phase/polarity (analysis; the standard modes 0 and 3 are verified).

## B64 constraints hit (verified in RTL)
- Route drive is gated by the routed pin's GPIO OE: `raw_oe[route_pin]=e_q[route_pin]&&(...)`.
  The routed pin must have OE=1 (W/O mask bit set) or it floats. (SPI MOSI bug, fixed.)
- A DATA row can carry `phase_reset` (kind 1, bit 44) to set phase_origin.
- `due` must be met from phase_origin or the row rejects (ILLEGAL 0x13, due_late).
- SHIFT_INPUT with lsb_first=0 stores the first-sampled bit in the MSB (bit 7):
  peer must transmit MISO MSB-first for SPI MSB-first RX. (RX bit-reverse bug, fixed.)
- Combining DRIVE (read shift[7]) and SHIFT (write shift) on adjacent rows gives
  MSB-first TX / MSB-first RX full-duplex with a single shift register.

## I2C 100 kHz and 400 kHz (evidence: `i2c100/`, `i2c100-chipsim/run-1/`, `i2c400/`; all PASS)
- 19 rows / 152 bytes: SCL=pin0 GPIO (low=W1,D0,O1; release=W1,D0,O0), SDA=pin1 route
  OD (driven0=Low, driven1=release High). Prologue START (SDA 1->0 while SCL High),
  per byte = LOAD_L1(8)+TX_TO_SHIFT + 8x [SCL-low ACT(drive,due), SCL-high
  ACT(SHIFT_ZERO,due)] + ACK (SCL-low+release, SCL-high sample) + LOOP0, tail STOP
  (SCL High then SDA 0->1). 2 rows/bit.
- **100 kHz:** due=100 -> 200-tick bit period. Measured within-byte SCL = 200 ticks =
  **100 kHz** (112 bits); byte boundary 321 ticks (+121 from LOAD_L1+TX_TO_SHIFT+ACK
  cold fetches); average ~93.3 kHz. 16/16 CAP == TX, all ACK, done=1 fault=0.
- **400 kHz:** due=25 -> 50-tick bit period. Measured within-byte SCL = 50 ticks =
  **400 kHz** (112 bits); byte boundary 98 ticks; average ~359 kHz. 16/16 CAP == TX,
  all ACK, done=1 fault=0.
- Both rates meet the baseline I2C contract on the SCL clock (native + chipsim +
  independent checker, all PASS). Residual average-rate gap is the same per-byte
  TX-load cold-fetch property as SPI.
- Testbench note: a module-scope loop counter `k` shared by the peer and host initial
  blocks clobbered the host's tx_address (DUT host_bad 0x13); giving the host its own
  counter fixed it. The peer also flags a spurious START/STOP from the DUT's initial
  SDA (Low) -> idle SDA High transition; a peer artifact, data unaffected.

## UART RX 115200 (evidence: `uart-rx/`, IN PROGRESS)
- 15 rows / 120 bytes: WAIT start (RX Low) -> clear -> 8x SHIFT_INPUT(due=174, first
  due=261) -> WAIT stop (RX High) -> SHIFT_TO_RX -> LOOP0.
- Open issue: the DUT samples each bit 174 ticks apart (correct within a byte) but drifts
  between bytes (waits ~2.3k ticks for the next start bit instead of ~522), receiving
  12-14 of 16 bytes and not completing. A start/stop resync issue; under investigation.
  Not yet a PASS.

## Memory / image budget (candidate B, so far)
- UART TX 18 rows/144 B (56%), SPI mode-0 22 rows/176 B (69%), I2C 19 rows/152 B (59%, both rates).
  Each fits the 256-byte image individually; a combined multi-protocol image is over
  budget (same one-protocol-per-image property as candidate A).
