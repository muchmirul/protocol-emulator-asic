# G2.02 A32 timing model and cycle budget (UART TX)

Evidence: `uart-tx/` (2-byte), `uart-tx-16byte/` (16-byte),
`uart-tx-16byte-chipsim/run-2/` (chipsim supporting run, identical result).
Date: 2026-11-09. Candidate A (A32), `examples/g2-connected-model/`.

## Clock model

Nominal 20 MHz: `#25 clk=~clk`, 50 ns period, effects visible on posedge at
`t = 25 + 50*tick` ns. One UART bit = 174 ticks = 8.7 us.
Achieved baud = 1e12/(174*50000) = 114,942.5 => **-0.223 %** vs 115,200,
inside the +/-2 % UART standard.

## A32 row cost model (measured, verified against 72/72 and 534/534 FIRE events)

- Every row costs **7 ticks** (fetch pipeline; first row fires at tick 7).
- A `WAIT N` row fires **N+7** ticks after the previous row fires: the wait
  cost is paid **on arrival** at the WAIT row.
- Recurrence: `tick(0) = 7; tick(i) = tick(i-1) + 7 + (N_i if row i is WAIT)`.
- `LOOP`/`END`/`LSET`/`LIT`/`DRIVE`/`SHIFT`/`TX_REQ`/`TX_LOAD` rows: plain 7.
- `arm`/host sequence: not part of run_ticks; run_ticks starts at run start.

## UART TX program (39 rows, 156 bytes, 115200-8N1, LSB-first)

Rows 0-4 prologue: `TLIM 40000`, `LSET loop0=N`, `LIT 0x01` (idle),
`DRIVE` (idle high), `ROUTE pin0 push-pull`.
Loop body rows 5-36 (per byte):

    r5  LIT 0x00        start bit value
    r6  DRIVE           start falling edge
    r7  WAIT NS         NS = 139
    r8  TX_REQ          request next tx byte (addr = consumed)
    r9  NOP             response delivered (tx_response_valid)
    r10 TX_LOAD         shift <= response; consumed++
    r11 DRIVE           D0
    r12..r32  8 x { WAIT ND(153), SHIFT, DRIVE }   D1..D7
    r33 WAIT NT         NT = 146
    r34 LIT 0xFF        stop bit value
    r35 DRIVE           stop high
    r36 WAIT NT2        NT2 = 146 (stop->next start)
    r37 LOOP -> r5      (or r38 END after last byte)
    r38 END 1

Bit spans (fire-to-fire):

    start->D0  = (NS+7) + 4*7          = NS + 35 = 174
    data->data = (ND+7) + 2*7          = ND + 21 = 174
    stop->start= (NT2+7) + 2*7         = NT2 + 28 = 174   (LOOP + LIT + DRIVE)

Per byte = 10 * 174 = 1740 ticks = 87 us (start-to-start, exact in all runs).

Note the stop->start span differs between the in-loop case (28) and a
standalone final stop (NT+7+7 = 160, then pin released high at END). The
final stop bit is therefore 167 ticks to release in the 2-byte run - its
center sample (87 ticks) is covered, and the pin returns idle-high at END.

## Measured totals (native iverilog and chipsim agree)

    case          bytes  run_ticks  duration    fire events  check
    uart-tx         2      3522      176.1 us     72 / 72      PASS
    uart-tx-16byte  16     27882     1.3941 ms    534 / 534    PASS
    chipsim run-2   16     27882     1.3941 ms    534 / 534    PASS

Per-byte increment exactly 1740 ticks (27882 - 3522 = 14 * 1740).
Terminal state in all runs: done=1 fault=0 reason=01, consumed_tx = N,
pin released high (pin_oe=0, pull-up).

## Watchdog and image budget

- `TLIM 40000` (2 ms) bounds the run; 16-byte run uses 27,882 ticks (70 %).
  Headroom for RX work within the same image: ~12,000 ticks (~1.9 bytes of
  UART TX equivalent) before the limit; raise TLIM if combined TX+RX
  programs grow (TLIM < 2,000,000 watchdog is the hard bound).
- Image: 156 bytes of 256 (61 %). A 16-byte TX + 16-byte RX program reuses
  the same 39-row body with a second loop; fits with ~100 bytes margin.

## Cross-tool verification

- `check_uart.py` is independent of the DUT: it recomputes the expected FIRE
  schedule from `program.json` (recurrence above) and center-samples the VCD
  with a frame-locking UART receiver (next start = first falling edge after
  the previous frame's stop window).
- chipsim run (`chipsim hdl run project.json --no-debug --out run-2`) used
  the same sources (SHA-256 pinned in `dut-sha256.json`), stock iverilog
  backend, and produced a VCD that passes the identical checker.
- chipsim import limits: full-hierarchy VCD exceeds the 20,000-sample
  inspection limit; the chipsim tb variant dumps only `top.raw_pins` and
  `top.running` (the FIRE log in stdout carries the full schedule).

## UART RX (evidence: `uart-rx/`, `uart-rx-chipsim/run-1/`, both PASS)

26-row program (104 bytes): TLIM, LSET loop0=16, then a 23-row body per byte
(rows 2-24), LOOP, END. DUT pin0 is input-only (oe=0, no route; pull-up idle).
A behavioral peer in the tb drives 16 frames on the posedge grid, start
falling edges at run ticks 300+1740k, 174 ticks/bit.

WAIT semantics (measured, verified against 371/371 FIRE events):
- `WAIT N` with N>0 fires at `hold + N`, where `hold` = previous fire + 7
  (fetch); it counts only while the predicate holds (count resets otherwise).
- `WAIT 0` = indefinite predicate wait; fires on the first tick the predicate
  is true. Measured observation latency: peer posedge edge at tick S ->
  DUT predicate true at S+1, WAIT0 fires at S+2 (registered `observed_pins`
  + fire evaluation). Bounded by TLIM (WAIT requires limit_valid; expiry
  faults 0x11/0x12).
- Condition codes (arg[4:0]): 0=false, 1=true, 2..9=observed[0..7], arg[5]
  inverts. SHIFT (arg[4]=dir, arg[3:0]=bit source): dir=1 inserts the bit at
  the MSB - required for LSB-first UART (first sample ends up in bit 0 of the
  final register; dir=0 bit-reverses the byte).

Per-byte schedule (S = peer start falling-edge run tick):

    WAIT0 (pin low)      @ S+2
    WAIT86 (pin low)     @ S+95      (start center, +8 vs true center)
    LIT 0x00 collect=1   @ S+102
    8 x { WAIT160 true @ S+269+174j ; SHIFT obs[0] dir=1 @ S+276+174j }
    WAIT160 true         @ S+1661    (stop center)
    WAIT1 (pin high)     @ S+1669    (stop check; fault on framing error)
    RX_PUSH              @ S+1676    (nbit==8, collect; commit next tick)
    LOOP                 @ S+1683    (or END after byte 16)

Per byte exactly 1740 ticks; sampling offset +15 ticks vs bit center (margin
73 ticks). 16-byte run: END @ 28,090 ticks (70 % of TLIM), rx_count=16, all
16 readback bytes exact, chipsim supporting run identical.

Test-vector note: the 16 corner bytes include palindromic values (0xA5, 0x5A,
0x81, 0x7E, 0x3C, 0xC3, 0x55, 0xAA) which cannot detect a bit-reversal fault;
0x01/0xFE/0x2D/0xD2 and 0x0F/0xF0 do. The dir=1 fix was found via exactly
those non-palindromic bytes (initially 0x80/0x7F/0xB4/0x4B received).

## iverilog toolchain quirk (hit during this work)

`$readmemh(file, arr, j, j)` with a single-word range fails silently when the
file has more words than the range ("Too many words in the file for the
requested range") - it reads nothing and leaves the destination unchanged.
Use a whole-file read `$readmemh(file, arr)` sized to the array instead.

## SPI (modes 0 and 3 verified; 1 MHz baseline unreachable on candidate A)

Evidence: `spi0/` + `spi0-chipsim/run-1/` (mode 0, CPOL=0 CPHA=0),
`spi3/` + `spi3-chipsim/run-1/` (mode 3, CPOL=1 CPHA=1). Both: 46-row program,
616/616 fires on schedule, 16/16 peer-captured MOSI bytes, 16/16 DUT RX
readback, TERMINAL done=1 fault=0 run_ticks=4312, chipsim supporting runs
identical.

### Timing conflict (the known A SPI conflict, now quantified)

Baseline contract: SPI 0-3 @ 1 MHz. 1 MHz = 1000 ns/bit = 20 ticks/bit.
Candidate A needs **4 rows per SPI bit** (SCK edge 1, SCK edge 2, MISO
sample via SHIFT, MOSI update via DRIVE) at the 7-tick row cost =
**28 ticks/bit minimum = 714,286 baud (-28.6 % vs 1 MHz)**. The payload's
DRIVE+SHIFT two-action row is unreachable in candidate A (`drive` and
`shift` are selected on separate op codes 0x06/0x07), so 3 rows/bit is not
possible. **Candidate A cannot meet 1 MHz SPI; 714,286 baud is its maximum
full-duplex rate.** Recorded as a failed-mapping evidence item per G2.02.

### Program (46 rows = 184 bytes of the 256-byte image)

    r0  TLIM 40000          r8  TX_LOAD collect=1   r38..r41  bit 7 body
    r1  LSET loop0=16       r9  DRIVE  (MOSI <= TX D7)
    r2  GPIO CSn=0          r10..r41 8x [SCK edge, SCK edge, SHIFT, DRIVE]
    r3  GPIO SCK=<idle>     r42 RX_PUSH             r44 GPIO CSn=1
    r4  GPIO MOSI=0,OE      r43 LOOP loop0 -> r6    r45 END 1
    r5  ROUTE pin1 push-pull
    r6  TX_REQ  r7 NOP

Mode 0: idle low; bit body [SCK fall, SCK rise, SHIFT, DRIVE] (bit 0 fall is
a no-op: SCK already low). Mode 3: idle high; bit body [SCK fall, SCK rise,
SHIFT, DRIVE] (every fall is a real transition). Both use the identical
tick grid: byte k starts at B_k = 49+266k; bit j fall @ B+28+28j, rise @
B+35+28j, SHIFT @ B+42+28j, DRIVE @ B+49+28j; RX_PUSH @ B+252, byte LOOP @
B+259; CS release @ 4305; END @ 4312. SCK bit period 28 ticks = 1400 ns.
MISO sample 14 ticks after its edge (next change 14 ticks later); MOSI
stable 14 ticks before each capture edge.

### A32 constraints hit during the SPI mapping (all verified in RTL)

- **Route-pin OE comes from `goe`**: the pin module's push-pull route
  overrides only the *value* (`driven = shift_data[7]`); the route pin's OE
  must already be set (via `start_oe` or a preceding GPIO row). A GPIO write
  *to the route pin* clears `route_active`, so the OE row must precede the
  ROUTE row. (UART TX worked via `initial_oe`; SPI sets it in-program.)
- **LSET select is arg[0]** (1=loop1, 0=loop0); value in arg[5:1].
- **LOOP decrements unconditionally** and exits to the row's `next` field
  when the old count is 1 (branch target is arg[5:1]). Setting `next` to the
  branch target loops until the counter underflows to 0 (fault 0x14).
- **SHIFT bit_in source is offset by 2**: src 0/1 = constants 0/1,
  src 2..9 = observed[0..7]. MISO on uio2 needs src=4.
- **Single shift register, dir=0** gives MSB-first TX (driven = shift[7],
  bits shift up) and correct MSB-first RX storage (sample j -> bit 7-j...
  first-received bit ends at the MSB): the peer transmits MISO MSB-first.
  dir=1 would give LSB-first TX with a mirrored RX order - dir=0 is the only
  consistent full-duplex configuration.
- `route_cmd` is hardwired to 0 in g2_a32: the "ROUTE" op (0x02) is the
  *profile write* path; route state (pin/mode/active) latches from it.
- Image length: `static_bounds` vetoes any `next`/branch past
  `loaded_count` - the tb must load the full packed image (IMAGE_LEN =
  packed bytes), not a stale shorter length.

Modes 1 and 2: mirror images of 0 and 3 (same 4-row body, same 28-tick
period, sampled/changed on the opposite edges); same rate ceiling. Not
separately simulated - the DUT structure is identical to the two verified
modes; recorded as analysis.


## I2C (standard 100 kHz and fast 400 kHz verified; baseline met)

Evidence: `i2c100/` + `i2c100-chipsim/run-1/`, `i2c400/` +
`i2c400-chipsim/run-1/` - native iverilog and chipsim agree, checkers PASS
(795/795 FIRE on schedule, 16/16 peer-captured bytes, PEER START/STOP,
`done=1 fault=0`).

### Timing (no conflict)

SCL=uio0, SDA=uio1, both open-drain with pull-ups (tb `open_drain=8'h03`).
5-row SCL cycle: DIRIVE (SDA<=shift[7], SCL low), SHIFT (bit_in=0), SCL
release [slave samples], WAIT N, SCL low. Cost = 4*7 + (7+N) = 35+N ticks.

- 100 kHz (200 ticks/bit): N=165. Measured SCL period 200 ticks.
- 400 kHz (50 ticks/bit): N=15. Measured SCL period 50 ticks.
- ACK cycle = same shape (LIT 0x80, DIRIVE, SCL release, WAIT 165/15 on
  obs[1]==0, SCL low): 200/50 ticks. Byte period = 28 + 9*bit = 1828 (100k)
  / 478 (400k) ticks including LOOP + per-byte TX overhead.
- Both baseline rates fit with margin; I2C has no candidate-A rate conflict
  (unlike SPI). run_ticks = 29325 (100 kHz, 16 bytes) / 7725 (400 kHz).

### Program (60 rows = 240 bytes of the 256-byte image, both variants)

Prologue: TLIM, LSET loop0=16, SDA low (START: SDA falls while SCL high),
SCL low, ROUTE pin1 mode2 (open-drain serial), TX_REQ, NOP, TX_LOAD
(collect=0). Bit body x8 (5 rows). ACK (5 rows). LOOP loop0->5.
Tail: LIT 0x00, DIRIVE (SDA low), SCL release, LIT 0x80, DIRIVE (SDA high
while SCL high = STOP), END.

- TX is MSB-first (dir=0 chain, same as SPI). 16 bytes ACKed; byte 0 stands
  in for the address+W phase (the peer ACKs every byte).
- WAIT condition codes: 1 = true (bit body), 3|invert = obs[1]==0 (SDA low =
  ACK). N=0 would be indefinite wait - not used here.

### A32 constraints hit during the I2C mapping (verified in RTL)

- **SHIFT is limited to nbit<8**: payload `raw_illegal` (reason 0x13) on a
  9th shift of one loaded byte. The ACK/STOP "release SDA" step therefore
  cannot be a 9th SHIFT; it uses LIT 0x80 (loads bit7=1, resets nbit=0)
  followed by DIRIVE (driven=shift[7]=1 -> route mode 2 releases SDA).
- **LIT/TX_LOAD require collect==0** (and rx_pending_valid==0): TX_LOAD is
  issued with collect=0 (no RX in this mapping); collect is irrelevant to
  pure TX.
- **Route mode 2 (open-drain) SDA**: driven=shift[7]; pin driven low when
  0, released (pull-up high) when 1 - exactly I2C data semantics. Requires
  `open_drain[1]=1` (else pin policy fault) and goe[1]=1 (a GPIO row on pin
  1 precedes the ROUTE row; a GPIO write to the route pin would also clear
  route_active, so the route row must not carry a GPIO write).
- **GPIO open-drain SCL**: low = (pin0, val0, oe1), released high =
  (pin0, val0, oe0); never driven high (open-drain policy).
- **Peer ACK timing**: the slave drives SDA low from the ACK SCL rise until
  the next fall; the master's WAIT (obs[1]==0) checks 7 ticks after the ACK
  SCL release, well inside the peer's low window.


## G2.02 memory counts and critical-path cycle analysis (card output)

The card's problem statement: "The smallest sequential engine may require too
many instructions or excessive program storage." Counts and analysis below.

### Program storage (image)

256-byte image capacity (`IMAGE_BYTES=256`); 1 row = 4 packed bytes.

| mapping | rows | image bytes | % of 256 |
|---|---|---|---|
| UART TX (2-byte, 115200) | 39 | 156 | 61% |
| UART TX (16-byte, 115200) | 39 | 156 | 61% (looped) |
| UART RX (16-byte, 115200) | 26 | 104 | 41% |
| SPI mode 0 / mode 3 (16-byte) | 46 | 184 | 72% |
| I2C 100 kHz / 400 kHz (16-byte) | 60 | 240 | 94% |

All baseline mappings fit in one 256-byte image; no mapping needs more than
60 rows (240 bytes). A combined multi-protocol image would exceed the budget
(156+104+184+240 = 684 bytes) - the 128-256 B image budget supports one
protocol mapping per image, which is the candidate-A storage answer.

### Datapath memory (candidate A, all mappings)

- TX buffer: 16 x 8-bit (armed by `arm_tx_count`).
- RX buffer: 16 x 8-bit (armed by `arm_rx_capacity`; unused by pure-TX cases).
- Shift register: 8-bit (single; TX data out and MISO/SDA sample in share it).
- Loop counters: 2 x 5-bit (loop0, loop1; 1..16).
- PC: 7-bit row index (+ fetch lane).
- Timer/limit: E, D, L 21-bit each; wait_count 14-bit; gate_wait_limit 19-bit.
- Pin state: gvalue 8-bit, goe 8-bit, route_pin 3-bit, route_mode 2-bit,
  route_active 1-bit; driven 1-bit; shift_valid/collect/flags 1-bit each.

Per-mapping requirement: UART TX = TX buffer + shift + 1 loop; UART RX =
RX buffer + shift + 1 loop; SPI = TX + RX buffers + shift + 2 loops;
I2C = TX buffer + shift + 1 loop. No mapping requires more than the
16/16 buffer pair plus the 8-bit shift register.

### Critical path (ticks per engine step, 20 MHz)

- Row fetch pipeline = 6 ticks; fire on tick +1: **7 ticks per row** is the
  engine's irreducible step (measured on every FIRE of all cases).
- WAIT N adds N ticks (condition true at arrival); N=0 waits indefinitely.
- Engine throughput ceiling: 1 row / 7 ticks.

Per-protocol critical path (ticks per serial bit, 20 MHz):

| protocol | rate | ticks/bit | rows/bit | engine-limited? |
|---|---|---|---|---|
| UART 115200 | -0.228% | 174 | 3 (WAIT 153 + SHIFT + DRIVE) | no - WAIT-limited |
| SPI 1 MHz | -28.57% achieved | 28 (floor) | 4 (SCK fall/rise, SHIFT, DRIVE) | **yes - engine floor** |
| SPI 714,286 (max) | 0% | 28 | 4 | yes (at the floor) |
| I2C 100 kHz | 0% | 200 | 5 (body 28 + WAIT 165) | no - WAIT-limited |
| I2C 400 kHz | 0% | 50 | 5 (body 28 + WAIT 15) | no - WAIT-limited |

Conclusion: candidate A's 7-tick row cost is the only protocol it cannot
meet (SPI 1 MHz needs 20 ticks/bit < 28 floor; the DRIVE+SHIFT combined row
is unreachable in candidate A, so 3 rows/bit is impossible - maximum is
714,286 baud, -28.6%). UART and I2C are WAIT-limited: the protocol rate sets
WAIT N and the engine's 4-5 rows/bit overhead fits inside the bit period with
margin (I2C 400 kHz has 22 of 50 ticks as WAIT, the tightest case, still
meeting 400 kHz exactly).
