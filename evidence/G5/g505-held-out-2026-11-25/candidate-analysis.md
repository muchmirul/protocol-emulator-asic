# G5.05 — Held-out protocol: candidate analysis (REQ-024)

**Package:** G5.05 held-out protocol — candidate analysis and selection (post-freeze).
**Date:** 2026-11-25 (work performed across 2026-11-25..30 under three backend-outage
resumes; on-disk state was absent until this write, so all analysis is from the
frozen sources below, not from any prior partial artifact).
**Status:** ANALYSIS ONLY. No RTL, no simulation, no synthesis, no gate pass, no
publication. This file is a candidate shortlist scored against REQ-024; the
recommendation and plan are in `selection.md`.
**Baseline:** frozen B17 = commit `57c21a7cb1eef068f5973191520fc33b270c0293`
(`baseline-hw-v0.1`). All seven B17 RTL sources were re-hashed read-only against
`evidence/G4/g407-freeze-20261118/freeze-manifest.json`
(`sets.rtl_and_reviewed_semantics.files`) and **all 7/7 matched** (see
`tracking-receipt.json`). No B17 source was modified.

## 1. What REQ-024 actually requires (and does not)

Per `docs/requirements.md` REQ-002/REQ-024 (corrected acceptance method) and the
G4.07 freeze record (`docs/g407-stage-review-record-v1.0.md`, item G4.07-D5:
"held-out protocol selection = owner decision, post-freeze"):

- **Distinct** from UART/SPI/I2C. A *rate, mode, or length variation* of a baseline
  protocol is extra stress evidence, **not** a substitute.
- **Previously unimplemented** in this codebase (only UART/SPI/I2C exist, as load
  programs on the C128 core).
- **Selected only after hardware freeze** — satisfied now (G4.07 frozen; owner blanket
  authorization 2026-11-25, recorded in `PROJECT_CONTEXT.md` and `docs/work-log.md`).
- **Identical RTL, synthesis parameters, mapped hardware and loader** must execute its
  *generic load program*. I.e. **no RTL change**; the protocol must be expressible as a
  C128 image within the implemented resources.
- **Independent data and pin-timing checks must pass within implemented resources:**
  256-byte image = **16 rows of 128-bit descriptors** (`next`/`alt` fields are 4-bit,
  0..15, so 16 rows is the hard maximum — every G4 golden program fills exactly 16 rows
  with NOP padding), TX FIFO 16 B, RX FIFO 16 B, 8 `uio` pins (each push-pull or
  open-drain), one open-drain or push-pull serial "route" pin, 20 MHz (50 ns/tick) clock,
  2,000,000-tick (100 ms) RUN watchdog, 19-tick row-fetch overhead.
- **No offloading to the host**: the timed protocol behavior must be produced by the
  loaded program on the core, not by the host/adapter.

The organizer's public announcement (retained in
`evidence/G0/completion-2026-10-15/official-announcement.txt` and
`evidence/G1/specification-2026-10-16/official-announcement-2026-10-16.txt`) names
"Other interesting protocols to consider: **JTAG, SWD, PS/2, CAN bus**". That is an
*example* list, not a closed set; the REQ-024 text is the authority. Selecting from the
organizer's named list removes any "is this really a distinct protocol?" objection, but
the requirement does not mandate it. USB (low-speed) and 10 Mbit Ethernet are **stretch**
(REQ-028) and are **excluded** from this package by the task.

## 2. C128 capability model used for scoring (from the frozen RTL)

Scoring below rests on the primitives actually present in the frozen B17 core
(`g2_c128.sv`, `g2_ac_scalar_decode.sv`, `g2_ac_serial_payload.sv`, `g2_ac_pins.sv`,
cross-checked against the G4 golden programs `uart_tx/uart_rx`, `spi_mode0..3`,
`i2c100w/i2c100r`):

- **Rows:** up to **16** SCALAR/PHASE/BYTE descriptors (256 B image). A protocol is a
  fixed control-flow graph over these 16 rows; there is no general RAM, no stack, and
  no data-dependent address.
- **SCALAR ops (28):** GPIO (set one pin value+oe), ROUTE (configure/activate the serial
  route pin), LIT_LOAD (load an 8-bit literal into the shift register), TX_REQ/TX_LOAD
  (pull a byte from the 16-B TX FIFO into the shift register), DRIVE (latch the current
  shift bit onto the route pin), SHIFT (shift the register), RX_PUSH (push the completed
  8-bit register into the 16-B RX FIFO), DROP, CMP/CMASK (compare observed pins / flag),
  LSET (set L0 or L1 to 1..16), LOOP (decrement; loop back while old value > 1), BRANCH
  (on a condition), TABS/TEVT/LIMITABS/LIMITEVT/TCLEAR (21-bit timers), WAIT
  (condition + stable_ticks, **requires a valid LIMIT**, expiry → fault 0x11/0x12), END,
  FAULT, WCFG.
- **PHASE rows:** even P0/P1 pairs, up to 16 phases per row. Per phase: `duration`
  (1..65535 ticks), `drive_at` (fire the serial DRIVE), `sample_at` + `sample_mode`
  (capture+shift / shift-0 / shift-1 / capture-only of a chosen input source), `pin` +
  `pin_cmd` (none/low/high/release), `gate`, `origin`, `route_cmd` (activate/deactivate
  the route pin at phase entry). A single PHASE row can therefore clock a whole byte:
  8 bits × (P0/P1 pair), with the route pin driving the TX bit and the phase sampling
  the RX bit — exactly how the SPI/I2C/UART goldens are built.
- **BYTE rows:** the byte-step pipeline (TX_REQ/TX_LOAD or LIT_LOAD, optionally
  RX_PUSH + re-arm in one row).
- **Route pin:** mode 1 = push-pull drive of the latched bit; mode 2 = **open-drain**
  (bit 0 → drive Low, bit 1 → release). A GPIO write to the route pin clears
  `route_active`; `route_cmd` in a phase re-activates it. This is the primitive the I2C
  goldens use for SDA.
- **Timers / WAIT:** WAIT on any condition with `stable_ticks`, bounded by a LIMIT
  (LIMITABS/LIMITEVT); a missing/invalid limit is `dynamic_illegal` (0x13), expiry is a
  fault (0x11/0x12). This is the primitive for bounded "wait for the peer" handshakes
  (e.g. I2C SCL release, 1-Wire presence).
- **Loops:** LSET L0/L1 = 1..16; a loop body runs N times for LSET N (verified against
  the frozen RTL `g2_ac_scalar_decode.sv`: `successor = (old_loop>1) ? branch_row :
  next_row` with the counter decremented on fire; the G4 goldens set L1=16 for 16 bytes).
  Two independent counters → at most two nested loops of ≤16.
- **Conditions:** observed pin values (2..9), flag F (10), loop==0/1 (11/12,16/17),
  TX-not-empty (13), RX-not-full (14), cmask match (15), byte-collected (18).

**Structural limits that drive the scoring (the core is a bit/phase sequencer, not a
CPU):**
- **No general ALU.** No XOR/add/multiply. Therefore **no** wire-level parity, no
  CRC/CCITT computation, no bit-stuffing run-length logic, no NRZI/Differential
  encoding, no stateful line coding — any of these must be *precomputed into literals*
  (only correct for fixed data) or *checked by the independent peer/checker*, never by
  the core.
- **Data reaches the pins only through one route pin** (the 8-bit shift register bit).
  The other pins are driven by literal GPIO/PHASE `pin_cmd` values. So a protocol with a
  **parallel data bus** (multiple data bits changing per cycle from the payload) cannot
  be data-driven; the payload bits cannot be fanned out to several pins.
- **16-row / ≤16-loop / 16-byte** caps bound transaction shape.
- **100 ms watchdog** bounds a single RUN; anything needing a longer on-wire wait (e.g.
  DS18B20 ~750 ms conversion) cannot be a single-RUN case.

## 3. Scoring criteria

Each candidate is scored against:
- **(a) Distinctness** — distinct from UART/SPI/I2C; not a rate/mode/length variant.
- **(b) Novelty** — previously unimplemented in this codebase.
- **(c) Expressibility** — expressible as a *generic* load program on the identical B17
  RTL/loader within the 16-row/16-byte/16-loop/100 ms envelope (which core primitives it
  needs; pin/timer/shifter/store-row fit).
- **(d) Checkability** — independently checkable (data + pin timing) under the existing
  checker discipline (separately-authored checker re-parsing `native.log` + `trace.vcd`;
  byte/ACK/NACK compare; independent VCD pad decode; terminal/pin-release checks).
- **(e) Physical plausibility** — fits the 8-in/8-out/8-bidir pin set + clock/reset,
  with only the permitted external components (pull-ups assumed 4.7 k; no transceiver
  unless disclosed).
- **(f) Effort** — implementation estimate (program authoring + TB peer + checker
  extension; no RTL change).

Score key: ● strong / ◐ partial / ○ weak-or-fails. "Expressible?" is the gate.

## 4. Candidate shortlist and scores

### 4.1 1-Wire (DS18B20/DS24xx family) — RECOMMENDED
Single open-drain bidirectional wire (DQ) + external pull-up. **Time-coded, no clock,
half-duplex**: master-initiated time slots (reset 480–940 µs, presence pulse 60–240 µs,
write/read slots 60–120 µs with a 1–15 µs low pulse and a 15–25 µs sample point), LSB
first, no parity, no on-wire CRC (the CRC8 is a *peer/checker* check).

- **(a) Distinctness ●** — a different *signaling class*: time-coded single wire, no
  clock, master/slave slot handshake with a presence pulse. It is not a rate/mode/length
  variant of UART (async start/stop), SPI (clocked multi-pin), or I2C (clocked 2-wire,
  START/STOP events). No room to argue it is a variant.
- **(b) Novelty ●** — not present in the codebase (grep of docs/evidence finds no
  1-Wire/DS18B20 implementation; only the baseline three).
- **(c) Expressibility ●** — fits (fills the image). A full **bidirectional** case (2
  command bytes TX + 9 data bytes RX in one RUN) is **16 functional rows (structural
  estimate) = the 16-row image maximum, no pad**: ROUTE + LIMITABS + reset PHASE + two
  bounded presence WAITs (start Low / end High) + a **TCLEAR** row (disarms the RUN-WIDE
  limit) + 2 write bytes + 9 read bytes + END. Primitives:
  open-drain route mode 2 (DQ), PHASE rows for the slot template (drive_at/pin_cmd/
  duration/sample_at), WAIT+LIMIT for the presence handshake (bounded fault if no
  slave), TCLEAR to clear the run-wide limit, LOOP for the byte loops, TX FIFO (command
  bytes), RX FIFO + READRX (data bytes). No ALU/parity/encoding needed. Row/tick budget
  (estimate) in `selection.md` §3.
- **(d) Checkability ●** — TB 1-Wire slave peer (presence pulse, slot timing, bit
  capture/decode) + independent VCD decode of slot widths/reset/presence/sample point +
  data checks (peer-decoded TX bytes vs pattern; DUT RX readback vs peer pattern).
  Mirrors the G4 checker discipline exactly.
- **(e) Physical plausibility ●** — 1 open-drain pin (`uio0`) + 4.7 k pull-up. The
  open-drain drive is already in the pin model (proven by the I2C goldens). Trivially
  within the 8/8/8 set.
- **(f) Effort ◐** — medium: a new slot-timing template + a TB 1-Wire peer model + a
  checker extension. No RTL change.
- **Risk:** 1-Wire is *not* on the organizer's named example list (JTAG/SWD/PS2/CAN).
  The REQ-024 text does not restrict the choice to that list, and 1-Wire is at least as
  clearly distinct as any named example, but this is the one point a strict reviewer
  could raise (see `selection.md` §5).

### 4.2 PS/2 (organizer-named) — strong alternative
Two wires: CLK (host push-pull) + DATA (open-drain, both directions), clocked. 11-bit
frame: start(0), 8 data (LSB first), **parity**, stop(1), plus a device **ACK** (device
pulls DATA low in the 11th cycle) and device **clock-stretching** (holds CLK low).

- **(a) Distinctness ●** — clocked, bidirectional, parity + ACK-by-data-manipulation +
  clock-stretching; distinct framing from UART (async), SPI (4-pin, no parity/ACK), I2C
  (2-wire START/STOP, MSB-first, no parity). Organizer-named.
- **(b) Novelty ●** — not in the codebase.
- **(c) Expressibility ◐** — **feasible for a fixed-command + read case, row-tight, with
  a parity limitation.** The host can send a *fixed* command byte (e.g. 0x62 GET ID)
  because its parity is a *known constant* (precomputed literal) — the core needs no ALU
  for a fixed byte. The device response (data bytes) is sampled (the core captures the
  8 data bits; the parity bit is sampled but **not verified by the core** — the
  independent checker verifies it). The 11-bit frame = start slot + 8 data slots (route
  pin) + parity slot (literal) + stop slot (literal) + ACK slot (release + sample), which
  maps to a small number of PHASE rows + the byte pipeline. **Limitation (disclosed):**
  arbitrary PS/2 host TX with *computed* parity is **not** expressible (no ALU); the
  selected case therefore sends a fixed command and reads a response. A bidirectional
  *data* exchange (host writes arbitrary bytes) is out of scope for this core.
- **(d) Checkability ●** — TB PS/2 device peer (CLK/DATA, ACK, stretch, parity) + VCD
  decode of CLK period / frame shape / parity / ACK + data checks.
- **(e) Physical plausibility ●** — CLK push-pull + DATA open-drain + pull-up. Within
  the pin set.
- **(f) Effort ◐** — medium-high: parity/ACK/stretch peer model is more involved than
  1-Wire; row budget is tighter.
- **Risk:** the parity limitation means the implemented case is narrower than 1-Wire's
  (fixed command + read, not a full data exchange).

### 4.3 JTAG (organizer-named) — alternative
Four pins (TCK, TMS, TDI, TDO). TAP **state machine** (16 states) driven by TMS at each
TCK edge; IR/DR shift registers; boundary scan.

- **(a) Distinctness ●** — a state-machine protocol, not a data-framing protocol;
  clearly distinct from UART/SPI/I2C. Organizer-named.
- **(b) Novelty ●** — not in the codebase.
- **(c) Expressibility ◐** — **fixed-transaction only.** A *known* JTAG sequence
  (reset → Run-Test/Idle → Shift-IR → shift a known IR → Update-IR → Shift-DR → …) is a
  deterministic TMS/TDI pattern with TDO sampling, expressible with PHASE rows (TCK as
  the phase clock, TMS/TDI as drive, TDO as capture). **Limitation:** a *general* TAP
  that adapts to TDO feedback needs to track the 4-bit TAP state (16 states) — the core
  has no state register beyond L0/L1 (≤16 each) + flag F, so stateful/feedback-driven
  JTAG is not expressible. Only open-loop (known-sequence) transactions fit.
- **(d) Checkability ●** — TB JTAG TAP peer (state machine, IR/DR) + VCD decode of TCK/
  TMS/TDI/TDO + data checks (shifted-out IR/DR values).
- **(e) Physical plausibility ●** — 4 pins (TCK/TMS/TDI push-pull, TDO bidirectional) +
  pull-ups. Within the pin set.
- **(f) Effort ◐** — medium-high: TAP state-machine peer; the open-loop program is
  straightforward but the case is less "protocol-like" (fixed stimulus + capture).
- **Risk:** the open-loop-only limitation weakens the "protocol" character; it reads
  more as a fixed stimulus/capture than an interactive protocol.

### 4.4 CAN bus (organizer-named) — not viable in envelope
- **(a) Distinctness ●** — distinct (arbitration, bit-stuffing, CRC). Organizer-named.
- **(b) Novelty ●** — not in the codebase.
- **(c) Expressibility ○** — **not viable in the 16-row/100 ms envelope.** CAN requires
  **bit-stuffing** (insert a stuff bit after 5 consecutive identical bits — run-length
  logic, no ALU) and a **15-bit CRC** (polynomial, no ALU) on the *transmit* path, plus
  resynchronization sampling at a fixed TQ. None of these are expressible generically;
  a fixed frame could be pre-stuffed/pre-CRC'd into literals but that is a fixed
  stimulus, not a protocol, and still needs per-TQ sample phasing. Rejected on
  expressibility.
- **(d) Checkability ●** (if it fit) — TB CAN peer + VCD + data. (Moot.)
- **(e) Physical plausibility ◐** — CAN is differential (CANH/CANL); a single-wire
  loopback/termination model would be needed, which is a disclosed non-ideal. (Moot.)
- **(f) Effort ○** — high; likely infeasible.
- **Verdict:** excluded — fails (c).

### 4.5 SWD (organizer-named) — weaker than PS/2
Two wires (SWDIO bidirectional, SWCLK), packet-based: 8-bit request [start=1, 7 data,
parity], response [start=1, 1 data, parity, response], turnaround bit.
- **(a) Distinctness ●** — clocked, bidirectional, parity + turnaround; distinct.
  Organizer-named.
- **(b) Novelty ●** — not in the codebase.
- **(c) Expressibility ○/◐** — **weaker than PS/2**: SWD packets are **7 data bits**
  (not 8), so they do not align with the core's 8-bit shift-register byte pipeline, and
  **parity** is again required (no ALU → fixed-packet only). The 7-bit misalignment plus
  parity makes this the weakest of the named examples. Rejected in favor of PS/2/1-Wire.
- **(d) Checkability ●** (if it fit). **(e) ●** (2 pins + pull-ups). **(f) ◐.**
- **Verdict:** not selected; PS/2 is the stronger clocked/parity example.

### 4.6 RS-485 half-duplex — fails distinctness
Physically a differential pair with a driver-enable (RE/DE); at the *digital* pin level
it is **UART framing with a direction-control pin** (plus an external transceiver, a
disclosed external component per REQ-006).
- **(a) Distinctness ○** — the framing is UART; the difference is electrical + a
  direction pin. A rate/mode/physical variant of the UART baseline → **not a substitute**
  per REQ-024.
- **(c) Expressibility ◐** — UART TX/RX already implemented; adding a DE/RE GPIO is a
  variant, not a new protocol.
- **Verdict:** excluded on distinctness (a UART variant).

### 4.7 LIN — fails distinctness (UART variant)
LIN = **UART physical layer** (async, LSB/MSB, stop bit) + a dominant **sync-break**
(>1 ms) + **sync-delimiter** + ID byte + checksum. The *data phase* is plain UART.
- **(a) Distinctness ○** — the implemented behavior is "UART with a different preamble";
  the ID/checksum are just data. A reviewer can reasonably call this a UART variant →
  high distinctness risk.
- **(c) Expressibility ◐** — the core could do the break (WAIT on observed Low >1 ms) +
  sync delimiter + UART bytes (the UART RX pattern is proven), but the *novel* part is
  thin.
- **Verdict:** excluded (high variant risk); the implemented core behavior is
  substantially UART.

### 4.8 Microwire — viable but weaker than 1-Wire
Three pins (CS, SK, IO). Clocked, LSB-first, 8+1 bits (data + **per-byte ACK**); **CS is
a per-bit frame boundary** (CS high between bits = bit-level handshake); IO is
bidirectional open-drain.
- **(a) Distinctness ◐** — structurally different from SPI (per-bit CS sync, per-byte
  ACK, LSB-first, IO bidirectional) — not just mode flags — but a skeptic can read it as
  "SPI + an extra pin". Distinctness is defensible but less clean than 1-Wire.
- **(b) Novelty ●** — not in the codebase.
- **(c) Expressibility ●** — SPI-like structure with an extra CS phase; a byte loop
  (SK P0/P1 pair, IO route pin, CS GPIO, ACK capture via `sample_mode=3` capture-only)
  fits in ~12–14 rows. Bidirectional (TX byte + ACK) is expressible.
- **(d) Checkability ●** — TB Microwire slave + VCD + data. **(e) ●** (3 pins +
  pull-up). **(f) ◐** — medium.
- **Verdict:** viable fallback; not selected — 1-Wire is more clearly distinct and
  checkable, and Microwire's distinctness from SPI is the weakest of the viable set.

### 4.9 HD44780 LCD (4-bit parallel) — fails expressibility
Parallel bus (RS, E, D4–D7) strobed on E falling edge.
- **(a) Distinctness ●** — a parallel strobed bus, a different class (not a serial line
  protocol).
- **(c) Expressibility ○** — **fails**: the 4 data bits (D4–D7) change per cycle *from
  the payload*, but the core can only reach the pins through **one** route pin (the shift
  register bit); GPIO/PHASE drive *literal* values. The payload bits cannot be fanned out
  to 4 parallel data pins. A parallel data bus is not data-driven on this core.
- **Verdict:** excluded on expressibility. (Also borderline as a "protocol".)

### 4.10 I2S audio — fails distinctness + expressibility
3–4 pins (BCLK, WS/LR, SD[, MCLK]), clocked serial with a word/frame select.
- **(a) Distinctness ○** — clocked serial data with a frame-sync; reads as an SPI
  variant (SPI + a WS interpretation). High variant risk.
- **(c) Expressibility ○** — WS toggles every 16/32 bits; the core cannot count to 16/32
  within the 8-bit byte pipeline (no such counter/condition), so WS framing is not
  generically expressible.
- **Verdict:** excluded.

### 4.11 IRDA — fails expressibility
NRZI line coding + DC balance on an IR carrier.
- **(a) Distinctness ●** — a different line coding (edge/no-edge), not raw bits.
- **(c) Expressibility ○** — **NRZI** requires the output bit = XOR(current data bit,
  previous encoded bit) — stateful, no ALU. Not expressible; the core drives raw bits.
- **Verdict:** excluded on expressibility.

### 4.12 USB (low-speed) / 10 Mbit Ethernet — EXCLUDED (stretch)
Explicitly **stretch** per REQ-028 and the public announcement; deferred, not baseline.
Excluded from this package by the task. (Also: bit-stuffing/CRC/CDR and multi-pin
signaling make them far outside the 16-row envelope.)

## 5. Score matrix

| Candidate | (a) distinct | (b) novel | (c) expressible | (d) checkable | (e) physical | (f) effort | Verdict |
|---|---|---|---|---|---|---|---|
| **1-Wire** | ● | ● | ● (16/16 rows, est., no pad, bidirectional) | ● | ● | ◐ | **RECOMMENDED (provisional)** |
| **PS/2** | ● | ● | ◐ (fixed-cmd + read; parity limit) | ● | ● | ◐ | strong alternative (organizer-named) |
| **JTAG** | ● | ● | ◐ (open-loop only) | ● | ● | ◐ | alternative (organizer-named) |
| Microwire | ◐ | ● | ● (~12–14 rows) | ● | ● | ◐ | viable fallback |
| SWD | ● | ● | ○/◐ (7-bit + parity) | ● | ● | ◐ | not selected |
| CAN | ● | ● | ○ (stuffing+CRC) | ● | ◐ | ○ | excluded (expressibility) |
| RS-485 | ○ (UART variant) | ● | ◐ | ● | ◐ | ◐ | excluded (distinctness) |
| LIN | ○ (UART variant) | ● | ◐ | ● | ● | ◐ | excluded (distinctness risk) |
| HD44780 | ● | ● | ○ (parallel data) | ● | ● | ◐ | excluded (expressibility) |
| I2S | ○ (SPI variant) | ● | ○ (WS framing) | ● | ● | ◐ | excluded |
| IRDA | ● | ● | ○ (NRZI) | ● | ◐ | ○ | excluded (expressibility) |
| USB/ETH | ● | ● | ○ | ● | ◐ | ○ | excluded (stretch, REQ-028) |

## 6. Limitations of this analysis

- **No simulation or RTL change was performed** (task scope). Expressibility scores are
  from a *structural* model of the frozen C128 core (primitives, 16-row/16-byte/16-loop/
  100 ms envelope, no-ALU limit), cross-checked against the proven G4 goldens — they are
  **not** verified by an assembled image or a native run. The implementation phase must
  assemble the image, confirm the row count and tick budget, and run the independent
  checker before any "pass" claim.
- 1-Wire slot-timing constants (reset 480–940 µs, presence 60–240 µs, slot 60–120 µs,
  sample 15–25 µs) are the well-known DS18B20/1-Wire values used for the *budget sketch*;
  the exact normative source (datasheet) must be fetched, extracted and hash-pinned in
  the implementation phase, in the same manner G1.02 pinned the UART/SPI/I2C sources
  (`docs/workloads.md` §2). Until then the tick budget is a *proposal*, not a measured
  contract.
- The organizer's named list (JTAG/SWD/PS2/CAN) is an example set, not a closed set; the
  REQ-024 text is the selection authority. This is noted as the principal reviewer risk
  for the 1-Wire recommendation (`selection.md` §5).
- "Previously unimplemented" was established by a read-only grep over `docs/` and
  `evidence/` (no 1-Wire/DS18B20/PS-2/Microwire implementation found; only the baseline
  UART/SPI/I2C load programs and the organizer's named examples as *text*).
