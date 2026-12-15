# Architecture and Operation Reference — tt_um_g3_c128_256

> **Status: DRAFT for review (G7.01 documentation package).** Not published;
> no gate/status change; not a submission. This document merges the working
> host/pin contract (`docs/interfaces.md`), the operation/configuration
> contract (promoted to v1.0 at the G4.07 freeze with content unchanged —
> `docs/operation-config-contract-v1.0-draft.md`, promotion recorded in
> `evidence/tracking/g701-g705-prep-draft-2026-12-03/g701-claim-map-draft.md`)
> and the architecture specification (`docs/architecture-spec-v1.0-draft.md`)
> into one user-facing reference, checked against the frozen release RTL
> (Set A, `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`).
> Every factual claim carries a repo-relative evidence path or is marked as an
> assumption/estimate; anything unverified is marked VERIFICATION-PENDING.
>
> Companion documents: [README-release.md](README-release.md) (what the chip
> is, release identity), [TOOLS-EXAMPLES.md](TOOLS-EXAMPLES.md) (assembler,
> loading procedure, per-protocol examples), [VERIFICATION.md](VERIFICATION.md)
> (verification write-up), [LIMITATIONS.md](LIMITATIONS.md) (consolidated
> limitations).

## 1. Scope

This reference describes:

- the pin contract of `tt_um_g3_c128_256` (sections 2–3);
- the host wire protocol: framing, CRC, handshake, command set, status
  fields (sections 4–6);
- the program model: image store, 128-bit record format, scalar operations,
  PHASE/SCALAR/BYTE semantics (sections 7–9);
- the internal block architecture, derived from the frozen RTL sources
  (section 10);
- budgets, timers, the fault/completion model (sections 11–12);
- the reprogrammability story and its honest limits (section 13);
- limitations cross-references and source pointers (sections 14–15).

What the chip is, its release identity (design name, tile allocation, GDS
pin) and the competition context are in README-release.md section 1; the
assembler and worked examples are in TOOLS-EXAMPLES.md.

## 2. Design overview

`tt_um_g3_c128_256` is a single-clock, single-reset synchronous design: a
**nibble host loader** (`g303_nibble_host`, wire revision 1 — the framed host
interface of `docs/interfaces.md`) wrapping a **C128 programmable core**
(`g2_c128`, descriptor engine at `IMAGE_BYTES=256`). The chip contains no
hard-wired protocol engine: UART, SPI and I2C behaviour comes from loaded
program images plus a per-run pin-policy configuration. The top-level
wrapper (`candidates/d07-v2/src/tt_um_g3_c128_256.v`) connects the host
loader's `pin_value`/`pin_oe` outputs directly to the `uio_out`/`uio_oe`
pads and routes `uio_in` to the core's `observed_pins` input; no test hooks
are present at the top level (debug taps are test-model observability only).

Data flow (all blocks are in the frozen Set A sources, section 15.1):

```
 ui_in[7:0] ──► g303_nibble_host ──pin_value[7:0]──► uio_out[7:0]
   (host nibble    │  frame parse, CRC16,             pin_oe[7:0] ──► uio_oe[7:0]
    request/       │  host state machine,               ▲
    response)      │  command translation               │ observed_pins[7:0]
 uo_out[7:0] ◄─────┘  (begin_load/image_we/tx_we/      │      (uio_in[7:0],
   (host nibble      seal/arm/start/stop/clear +       │       registered one
    response)        pin-policy masks)                 │       tick behind)
               ┌───────────────────────────────────────┴──────────────┐
               │ g2_c128 (C128 core, IMAGE_BYTES=256)                 │
               │  g2_record_fetch   256 B FF image store, fetch FSM   │
               │  g2_ac_scalar_decode  128-bit record -> op/arg/cond  │
               │  g2_ac_serial_payload  8-bit shifter, 16 B TX + 16 B │
               │                        RX flip-flop FIFOs            │
               │  g2_ac_pins         8-pin drive policy, route,       │
               │                        open-drain enforcement        │
               │  control body       PC, timers E/D/L, watchdog,      │
               │                        WAIT, PHASE pair machine      │
               └──────────────────────────────────────────────────────┘
```

Structural facts above are read directly from the Set A RTL
(`candidates/d07-v2/src/*.sv`, hashes in
`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`), not
inferred.

Design parameters frozen for this release (DISCOVER payload, section 6.2):
architecture ID `0xC128`, image-format revision 1, image capacity 256 bytes
(16 rows x 16-byte records), TX capacity 16 bytes, RX capacity 16 bytes,
nominal clock 20 MHz, run watchdog 2,000,000 cycles.

## 3. Pin contract

Source of record: `docs/interfaces.md` (G1.03 host/pin/external-component
contract, owner-approved provisional baseline 2026-10-16, wire revision 1).
The pin map below matches the frozen top-level wrapper ports
(`candidates/d07-v2/src/tt_um_g3_c128_256.v`).

### 3.1 Platform pins

| Pin | Meaning | Notes |
|---|---|---|
| `ui_in[7:0]` | Host request path (see 3.2) | Driven by the host adapter; never by protocol peers |
| `uo_out[7:0]` | Host response path (see 3.2) | Chip drives; the host never drives these |
| `uio[7:0]` | Eight general-purpose bidirectional protocol pins P0..P7 | `uio_in`/`uio_out`/`uio_oe` are three internal vectors of the same eight pads |
| `clk` | Continuous system clock from the host adapter | Nominal 20 MHz (DISCOVER field); see section 12 for timing context |
| `rst_n` | External active-low reset | Assert before initial use or reselection |
| `ena` | Platform selection (Tiny Tapeout), not an extra user pin | Low: outputs released, session invalid |

Selection/reset policy (frozen RTL, `g303_nibble_host.sv` reset section):
deselect (`ena` low) revokes the session even without a clock; only a reset
sampled while selected can admit a new session — `ena` rising alone cannot.
After reset release the pin outputs are held at 0 (`pin_value`/`pin_oe` gated
by the release pipeline `up`).

### 3.2 Host nibble path (`ui_in` / `uo_out`)

| Pin | Owner and meaning | Reset/inactive value |
|---|---|---|
| `ui_in[3:0]` | Host request nibble, bit 0..3 | Host drives 0 |
| `ui_in[4]` | `H_VALID`: host has a request nibble | Host drives 0 |
| `ui_in[5]` | `R_READY`: host accepts a response nibble | Host drives 0 |
| `ui_in[6]` | `STOP`: active-high synchronous stop / link resynchronization | Assert to abort |
| `ui_in[7]` | Reserved; host shall drive 0; ignored by revision-1 receiver | 0 |
| `uo_out[3:0]` | Response nibble, bit 0..3 | 0 when `R_VALID=0` |
| `uo_out[4]` | `H_READY`: device can accept a request nibble | 0 in reset/STOP/link-blocked |
| `uo_out[5]` | `R_VALID`: stable response nibble available | 0 in reset/STOP/link-blocked |
| `uo_out[6]` | `RUNNING`: live execution-state indication | 0 except RUN |
| `uo_out[7]` | `ALERT`: execution FAULT, sticky host error, or blocked link | 0 on reset |

### 3.3 Protocol pins (`uio`, P0..P7)

The pins are generic; the baseline pin assignments are program/configuration
content, not hardware. Baseline mappings (`docs/interfaces.md` section 2;
verified per-protocol in the G4 reports):

| Pin | UART | SPI | I2C |
|---|---|---|---|
| P0 (`uio[0]`) | TX | SCLK | SCL |
| P1 (`uio[1]`) | RX | MOSI | SDA |
| P2 (`uio[2]`) | reserved | MISO | reserved |
| P3 (`uio[3]`) | reserved | CS_n | reserved |
| P4..P7 | reserved in all baseline workloads | | |

Baseline-reserved pins are not permanently disabled: a later image can use
P0–P7 through the generic pin policy (section 9). New protocols do not
acquire more host pins, analog capability, simultaneous instances, or extra
storage. External component requirements (pull-ups, level translation, no
RS-232 without a transceiver, I2C pull-ups to a qualified supply) are
specified in `docs/interfaces.md` section 7 and summarised for the demo board
in README-release.md.

## 4. Host wire protocol (framing, integrity, handshake)

Source of record: `docs/interfaces.md` sections 3–4; implemented in
`candidates/d07-v2/src/g303_nibble_host.sv` (header comment and frame-parse
section state the same parameters).

### 4.1 Byte and nibble order

- One nibble per clock. Each byte travels **low nibble first**, then high
  nibble. Multibyte integers are **little-endian**. This ordering is host-
  transport only; it does not change UART/SPI/I2C wire ordering.
- Request frame: `OPCODE, LEN, PAYLOAD[LEN], CRC_LO, CRC_HI`; request `LEN`
  is 0–24 and excludes header and CRC.
- Response frame: `OPCODE|0x80, LEN, STATUS, RESULT[LEN-1], CRC_LO, CRC_HI`.
  **Response `LEN` includes the STATUS byte** (`LEN` = STATUS + RESULT byte
  count, 1..24). This is the owner-adopted convention: the G1.03 contract
  defines the response frame with STATUS inside LEN
  (`docs/interfaces.md` section 4), and the release RTL implements
  `LEN = payload_len + 1` accordingly (frozen fix recorded as "G5.03 install
  Option B", owner-approved; the follow-on host-checker alignment is owner
  decision path (A) — both recorded in `docs/work-log.md`, entries of
  2026-12-09 and 2026-12-13/14). Consequence for users: a STATUS reply is
  17 bytes on the wire (STATUS + 16 result bytes, `LEN=17`); a DISCOVER
  reply is 24 bytes (`LEN=24`, STATUS + 23 result bytes). Older external
  checkers written against the pre-fix convention (LEN excluding STATUS)
  are one byte short and will mis-frame; adapt them to LEN-includes-STATUS.

### 4.2 CRC

CRC-16/CCITT-FALSE parameters: 16-bit register initialized `0xFFFF`,
polynomial `0x1021`, input bytes processed MSB-first, no input/output
reflection, final XOR `0x0000`. Check vector: ASCII `123456789` → `0x29B1`.
Request CRC covers OPCODE+LEN+PAYLOAD; response CRC covers
OPCODE|0x80, LEN, STATUS and the RESULT bytes; CRC bytes themselves are
excluded. The image CRC uses the same algorithm over the declared image
bytes and is accumulated incrementally as blocks are accepted. The CRC
detects accidental corruption; it is not authentication and does not prove
instruction semantics.

### 4.3 Handshake and service limits

- At rising edge k, a request nibble transfers exactly when pre-edge
  `H_VALID && H_READY`; a response nibble transfers when pre-edge
  `R_VALID && R_READY`. The producer holds valid and data stable until a
  transfer; the receiver may pause between nibbles.
- One request may be outstanding. After its last nibble, `H_READY=0` until
  its response drains; `H_READY` rises no earlier than the cycle after the
  final response transfer. The device never interleaves responses.
  `R_VALID`/response data stay stable under backpressure; output data when
  `R_VALID=0` is driven to zero, never RAM.
- Response latency (implementation requirements, met by construction in the
  frozen RTL — the response starts one cycle after the last request nibble,
  and the final CRC byte is held until the mapped core action completes, so
  a command is never reported OK before it applied): first response-valid
  within **16 cycles** for discovery/status/begin/arm/read/recover/start/stop
  and ordinary rejections; **256 cycles** for WRITE_IMAGE; **512 cycles** for
  COMMIT (plus, for ARM/READ, the action-completion hold noted above).
- **Link block:** 65,536 consecutive rising edges without progress (no
  accepted request nibble, or no accepted response nibble while a response
  is valid) block the link: both ready/valid deassert, sticky `LINK_TIMEOUT`
  is set, and only physical STOP or reset restores framing. An idle parser
  has no timeout. A blocked START_PENDING cancels the pending start
  (image-valid/arm cleared, STOPPED, link blocked). A running program is
  not stopped by host-link backpressure; it stays bounded by the execution
  watchdog and physical STOP/reset.
- During RUN only DISCOVER, STATUS and framed STOP are accepted; other
  well-framed commands return `BUSY_RUN` without touching the running image,
  buffers or pins.
- Host retries are **not automatically idempotent**: after a lost response,
  issue STOP/RECOVER/reload instead of blindly replaying a mutating command.
- The host adapter, not a PC, must be source-synchronous with `clk`: do not
  place independent synchronizers on individual nibble bits.

### 4.4 STATUS codes

| STATUS | Meaning | | STATUS | Meaning |
|---|---|---|---|---|
| `0x00` | OK | | `0x08` | IMAGE_CRC |
| `0x01` | BAD_OPCODE | | `0x09` | BAD_ENTRY |
| `0x02` | BAD_LENGTH | | `0x0A` | BAD_PIN_POLICY |
| `0x03` | BAD_CRC | | `0x0B` | BUSY_RUN |
| `0x04` | BAD_STATE | | `0x0C` | NOT_ARMED |
| `0x05` | RANGE | | `0x0D` | BAD_START_KEY |
| `0x06` | BAD_ARCH_OR_VERSION | | `0x0E` | LINK_TIMEOUT / SERVICE_TIMEOUT |
| `0x07` | INCOMPLETE | | `0x0F` | NO_DATA |

The first nonzero host error is sticky until RECOVER/reset/physical STOP;
each response still identifies that request's own error. Invalid `LEN>24`
blocks the link immediately (no response can be framed safely). Reserved
values are rejected, not alternative executable modes.

## 5. Command set

Source of record: `docs/interfaces.md` section 5; opcode/status constants and
the action engine in `candidates/d07-v2/src/g303_nibble_host.sv` match the
table (OP_DISC..OP_STOP, S_OK..S_NODATA localparams; DISCOVER/STATUS result
bytes verified byte-by-byte against the payloads in 6.2/6.3).

| Opcode | Request payload | Preconditions and action |
|---|---|---|
| `0x00` DISCOVER | none (`LEN=0`) | Any non-reset/non-blocked state, including RUN. Returns the 24-byte capability payload (6.2). No image required. |
| `0x01` STATUS | none | Any non-reset/non-blocked state. Returns the coherent 17-byte snapshot (6.3). |
| `0x02` RECOVER | none | Not RUN and not START_PENDING. Releases all protocol OEs, sets EMPTY, clears image validity, TX arm/counts, RX count/partial flag, parser errors and execution reason; does not erase RAM (deliberately discards unread results). |
| `0x10` BEGIN_IMAGE | 13-byte envelope (5.1) | EMPTY, LOAD, READY, DONE or STOPPED with no sticky host error. A valid BEGIN invalidates the old image, clears TX/RX valid lengths, stores metadata, starts the CRC and enters LOAD at offset 0. In FAULT, RECOVER/reset first. |
| `0x11` WRITE_IMAGE | offset u16 + 1–16 image bytes (`LEN=3..18`) | LOAD only. Offset must equal the next unwritten byte; the whole block must fit the declared length and physical capacity. The CRC-verified block is written atomically before OK. Duplicate/skipped/wrapped/excess ranges are rejected. |
| `0x12` COMMIT | none | LOAD only. Requires exact declared byte count, image CRC match, supported architecture/version, valid entry boundary and pin policy. Success sets image-valid and READY. Failure never enables execution; recovery is RECOVER/reload. |
| `0x20` ARM_DATA | TX count u8, RX capacity u8, TX bytes (`LEN=2+TX count`) | READY or DONE, valid image, no sticky host error. Counts 0–16. Writes the supplied TX bytes, sets initialized counts, clears consumed/RX counts and the prior terminal result, sets one-shot `tx_armed`, enters READY. Explicitly discards previous RX results. Zero TX still arms explicitly (pin-only workloads). |
| `0x21` START | exactly `C3 3C` (start key) | READY, image-valid, armed, clean host state. Enters START_PENDING with all protocol OEs off; execution begins **on acceptance of the last success-response nibble**, consuming the arm flag. Timeout/STOP/reset before that edge cancels the start. |
| `0x22` READ_RX | offset u8, count u8 | DONE, STOPPED or FAULT only; count 1–16, offset+count ≤ initialized RX count. Nondestructive read of the immutable complete RX prefix; no RUN read, no uninitialized tail. Zero available bytes → NO_DATA. |
| `0x7F` STOP | none | Any usable link state including RUN/LOAD. Stops/releases/invalidates like physical STOP and returns OK. Cannot bypass a stuck parser, so physical STOP remains mandatory. |

### 5.1 BEGIN_IMAGE envelope (13 bytes, little-endian multibyte fields)

`[0:1]` architecture_id u16 (must be `0xC128`), `[2]` image_format_revision
(must be 1), `[3:4]` image_length u16 (1..256, multiple of 16 in this
release), `[5:6]` entry_byte_offset u16 (row-aligned into the committed
image), `[7:8]` image_crc u16, `[9]` drive_allow_mask, `[10]`
open_drain_mask, `[11]` initial_oe_mask, `[12]` initial_output_value.

Pin-policy invariants enforced at BEGIN (frozen RTL check, `S_BADPIN`):
`open_drain_mask` and `initial_oe_mask` must be subsets of `drive_allow_mask`;
initial output values outside the allowed mask must be zero; all initial
open-drain output values must be zero. All initial values and OEs take effect
atomically on RUN entry.

There is no protocol-ID field and no UART/SPI/I2C hardware dispatcher — the
envelope is a host/safety envelope, not an instruction-set definition.

### 5.2 DISCOVER payload (24 bytes on the wire, including STATUS)

Verified byte-for-byte against the frozen RTL DISCOVER result:

| Byte | Field | Value (this release) |
|---|---|---|
| 0 | STATUS | `0x00` OK |
| 1 | wire_revision | 1 |
| 2:3 | architecture_id (LE) | `0xC128` |
| 4 | image_format_revision | 1 |
| 5:6 | image_capacity (LE) | 256 |
| 7 | TX_capacity | 16 |
| 8 | RX_capacity | 16 |
| 9 | max_frame_payload | 24 |
| 10:13 | nominal_clock_hz (LE) | 20,000,000 |
| 14:17 | run_watchdog_cycles (LE) | 2,000,000 |
| 18:19 | short_wait_timeout_cycles (LE) | 22,000 |
| 20:23 | host_gap_timeout_cycles (LE) | 65,536 |

Architecture ID and image revision are compile-time identifiers recorded
with the generated image, never guessed from a filename. Image capacity is
immutable per hardware build: a 256-byte-capacity build never changes to
pass a larger workload.

### 5.3 STATUS payload (17 bytes on the wire, including STATUS)

| Byte | Field | Meaning |
|---|---|---|
| 0 | STATUS | `0x00` OK |
| 1 | state | EMPTY / LOAD / READY / START_PENDING / RUN / DONE / STOPPED / FAULT |
| 2 | flags | bit0 image-valid, bit1 tx-armed, bit2 sticky-host-error, bit3 partial-RX; other bits 0 |
| 3 | execution_reason | terminal reason of the last run (section 12) |
| 4 | sticky_host_error | first sticky host STATUS code, else 0 |
| 5:6 | committed-or-loading image length (LE) | 0 unless loading or image-valid |
| 7:8 | accepted_image_bytes (LE) | |
| 9 | initialized_TX_count | armed TX count |
| 10 | consumed_TX_count | bytes consumed from TX by the program |
| 11 | armed_RX_capacity | |
| 12 | initialized_RX_count | RX bytes committed so far |
| 13:16 | elapsed_RUN_cycles (LE, 21 bits significant) | full 21-bit `run_ticks` contiguous at payload bytes 13..15 + zero byte, relative to start acceptance |

Counts without initialized metadata are zero, never RAM-derived.
STOPPED/FAULT retain last-run counts for diagnostics; counts do not grant
execution permission. The snapshot is captured at the command-dispatch edge
and held until fully consumed; RUN may continue while it drains. The
`RUNNING` pad is live and can differ from an older snapshot. `run_ticks`
placement (payload bytes [13:16], full 21-bit value) is the frozen
G3.03/contract placement referenced as "STAT run_ticks [100:80]" in
`docs/interfaces.md` and the G4.07 freeze record.

## 6. Operation sequence (one transfer)

Source of record: `docs/operation-config-contract-v1.0-draft.md` section 2
(core command sequence) and `docs/interfaces.md` section 6 (host-level
sequence); the loader translates host frames into the core command sequence
automatically (users issue frames, not core strobes).

1. **Select and reset.** Assert `rst_n` on every initial selection/reselection
   or uncertain session; release with clock present.
2. **DISCOVER, then STATUS.** Reject incompatible wire/image formats before
   loading.
3. **BEGIN_IMAGE → WRITE_IMAGE blocks → COMMIT.** Check each response. A
   maximum-size 256-byte image loads as 16 blocks of 16 bytes.
4. **ARM_DATA** supplies the entire finite TX input (≤16 bytes) and the RX
   bound (≤16). **START** with key `C3 3C`; consume its full response before
   the run begins.
5. **During RUN** the adapter must keep the clock running and STOP/reset
   available, but need not service bytes to sustain the workload. STATUS is
   optional; no RX/TX host traffic overlaps execution.
6. **On DONE**, READ_RX the initialized RX prefix and the terminal reason.
   To change image or pin policy, BEGIN only while stopped.
7. **On FAULT or STOP:** inspect partial results if wanted (READ_RX in
   FAULT/STOPPED), then RECOVER and reload. There is no in-place resume:
   recovery is clear + full reload (`docs/operation-config-contract-
   v1.0-draft.md` section 5). Received bytes in the RX buffer remain
   readable; host software marks them partial after fault/stop.

One-time host cost of a load+arm, measured at the 20 MHz tick
(`docs/architecture-spec-v1.0-draft.md` section 6): 128-byte image = 149
ticks, 256-byte image = 277 ticks (one nibble per clock; this cost is
outside `run_ticks`).

## 7. Program image and record format

Source of record: `docs/architecture-spec-v1.0-draft.md` sections 1–3
(field layouts), cross-checked against the frozen core RTL
(`candidates/d07-v2/src/g2_c128.sv` record-field extraction:
`kind = held_record[127:124]`, `next_row = [123:120]`, `alt_row = [119:116]`,
`op = [115:111]`, `stamp = [110]`, `arg = [109:90]`) and the assembler
(`examples/g2-connected-model/candidate-c/assemble.py`, documented in
`examples/g2-connected-model/candidate-c/ASSEMBLER.md`).

### 7.1 Image store

The image is 256 bytes of flip-flop storage (no SRAM, no macros), organised
as **16 rows of 16-byte (128-bit) records**. The host writes the image
byte-serially through WRITE_IMAGE; COMMIT fixes the executable image and its
entry row. Rows are fetched as whole 128-bit records through a fetch
pipeline; the PC is a byte offset (8-bit) over the committed image.

### 7.2 Record header (common, bits 127:96)

| bits | field | meaning |
|---|---|---|
| 127:124 | kind | 0 = SCALAR, 1 = PHASE, 2 = BYTE (values 3..15 are illegal records) |
| 123:120 | next | fall-through successor row (0..15) |
| 119:116 | alt | alternate successor (BRANCH true / LOOP exit) |

Unallocated bits in any row are 0; the assembler emits 0 for every unlisted
field, and nonzero unallocated bits are caught as static-illegal records.

### 7.3 SCALAR rows (kind = 0)

| bits | field | meaning |
|---|---|---|
| 115:111 | op | one of the 28 scalar operations (section 8) |
| 110 | stamp | 1 = stamp the event timer (forwards); timer ops require stamp = 0 |
| 109:90 | arg | op-specific operands (section 8) |

### 7.4 PHASE rows (kind = 1)

| bits | field | meaning |
|---|---|---|
| 115:112 | repeat_minus_one | total phases = 2·(repeat_minus_one+1); executed as even pairs P0/P1 |
| 111 | dir | 0: bit_in → shift bit 0; 1: bit_in → shift bit 7 |
| 110:107 | input_src | shift-bit select used for capture |
| 106:102 | tail_cond | condition code checked after the last phase (0..18) |
| 101 | tail_invert | invert the tail condition |
| 100:98 | exit_pin | 3-bit pin select for the exit pin command |
| 97:96 | exit_cmd | 2-bit pin command applied on exit |
| 95:48 | phase0 | 48-bit phase word (section 7.6) |
| 47:0 | phase1 | 48-bit phase word |

PHASE semantics: P0 and P1 alternate for the programmed number of phases.
Phase entry is previous-row commit + 19 ticks for the first pair, then
contiguous. A phase drives its `pin_cmd` at entry + `drive_at`, samples at
entry + `sample_at`, and retires at entry + `duration`. The row retires at
the end of the last P1; the next row enters at retire + 19. `tail_cond`
gates the exit transition: true → `alt`, false → `next`. PHASE rows are the
timed-wire primitive: every baseline bit-banged protocol (UART/SPI/I2C bit
timing, clock stretching windows) is built from PHASE rows plus the serial
engine.

### 7.5 BYTE rows (kind = 2)

| bits | field | meaning |
|---|---|---|
| 115 | push_rx | push the collected byte into RX |
| 114:113 | load_kind | 0 = none, 1 = TX byte, 2 = literal, 3 = reserved (illegal) |
| 112 | collect | shift the incoming bit into the RX path |
| 111 | drive_after | drive after load |
| 110 | dir | shift direction |
| 109:102 | literal | used when load_kind = 2 |

A TX BYTE (load_kind = 1, drive_after = 1) fires in 5 steps (TX_REQ, step,
TX_LOAD, serial_drive, retire); a literal BYTE (load_kind = 2,
drive_after = 1) fires in 3 steps (LIT_LOAD, serial_drive, retire).
LIT_LOAD/TX_LOAD are illegal when collect = 1 or an RX byte is pending. A
BYTE row's `alt` must equal `next`.

### 7.6 Phase word (48 bits)

| bits | field | meaning |
|---|---|---|
| 47:32 | duration | 1..65535 ticks |
| 31:24 | drive_at | offset from phase entry; 255 = disabled |
| 23:16 | sample_at | offset from phase entry; 255 = disabled |
| 15:13 | pin | 3-bit pin select |
| 12:11 | pin_cmd | 0 = none, 1 = drive Low, 2 = drive High, 3 = release |
| 10:8 | gate | 0 = open (requires origin = 0), else gate selector |
| 7 | origin | update the phase origin at fire |
| 6:5 | sample_mode | 0 = capture+shift, 1 = shift 0, 2 = shift 1, 3 = capture only |
| 4 | stamp_gate | timer-gate stamp |
| 3:2 | route_cmd | route-pin command |
| 1:0 | reserved | — |

## 8. Scalar operation set

Source of record: `docs/architecture-spec-v1.0-draft.md` section 4;
legality masks and condition decode in
`candidates/d07-v2/src/g2_ac_scalar_decode.sv`.

| op | code | arg fields |
|---|---|---|
| NOP | 0x00 | — |
| GPIO | 0x01 | pin[2:0], value[3], oe[4] |
| ROUTE | 0x02 | pin[2:0], mode[4:3], active[5] |
| LIT_LOAD | 0x03 | literal[7:0], collect[8] |
| TX_REQ | 0x04 | — |
| TX_LOAD | 0x05 | collect[0] |
| DRIVE | 0x06 | dir[0] |
| SHIFT | 0x07 | src[3:0], dir[4] |
| RX_PUSH | 0x08 | — |
| DROP | 0x09 | — |
| CMP | 0x0A | cond[4:0] (0..18), invert[5] |
| CMASK | 0x0B | mask[7:0], value[15:8] (no masked-zero bits) |
| LSET | 0x0C | which[0], value[5:1] (1..16) |
| LOOP | 0x0D | which[0] (L0/L1; decrements; counter > 1 → branch to this row's alt, counter == 1 → next) |
| BRANCH | 0x0E | cond[4:0], invert[5] (true → alt) |
| TABS | 0x0F | tick[19:0] (stamp = 0; must be > Now and < 2,000,000) |
| TEVT | 0x10 | offset[19:0] (stamp = 0) |
| LIMITABS | 0x11 | tick[19:0] (stamp = 0; must be > Now at fire) |
| LIMITEVT | 0x12 | offset[19:0] (stamp = 0) |
| TCLEAR | 0x13 | clear_due[0], clear_limit[1] (nonzero) |
| WAIT | 0x14 | cond[4:0], invert[5], stable_ticks[19:6] |
| END | 0x15 | reason[7:0] (0x01 normal, 0x02 stop) |
| FAULT | 0x16 | reason[7:0] |
| WCFG | 0x17 | busy_reason[0], gate_wait_limit[19:1] |

Condition codes (cond 0..18; `condition_value = cond ^ invert` for
CMP/BRANCH/WAIT):

| code | value | code | value |
|---|---|---|---|
| 0 | false | 10 | flag F |
| 1 | true | 11 | loop0 == 0 |
| 2..9 | observed pins [0..7] | 12 | loop1 == 0 |
| 13 | TX not empty (consumed < initialized) | 16 | loop0 == 1 |
| 14 | RX not full (count < capacity) | 17 | loop1 == 1 |
| 15 | (observed & cmask) == cvalue | 18 | byte collected (nbit == 8 && collect) |

SHIFT `src` select (arg[3:0]): 0 → 0, 1 → 1, 2..9 → observed[0..7],
10 → flag F; other codes are illegal.

WAIT rule (frozen decode + core): a valid limit (LIMITABS/LIMITEVT) is
**required** for any WAIT — without one the row is dynamic-illegal (0x13);
with one, expiry faults 0x11/0x12. WAIT with an active due event is
dynamic-illegal. N = 0 succeeds on the first tick the condition is true
(poll); otherwise success at t+N with commit, next row at t+N+19.

## 9. Serial payload engine and pin policy

### 9.1 Serial payload engine (`g2_ac_serial_payload.sv`)

An 8-bit shift register plus two 16-byte flip-flop FIFOs (TX `tx_mem`, RX
`rx_mem`), a serial load/drive/shift/push pipeline and a byte-step state
machine (3-bit `action_count`, 2-bit `host_count`). Program-visible actions:

- **TX side:** LIT_LOAD stages a literal byte; TX_REQ requests the next TX
  FIFO byte (consuming `consumed` count); TX_LOAD moves it into the shifter;
  DRIVE presents `driven` to the pin model; each DRIVE commit shifts one bit
  (`dir` selects bit 0 or bit 7 insertion side). TX op with an empty FIFO is
  a data fault (0x16).
- **RX side:** phase samples / SHIFT capture feed `bit_in` into the shifter
  (`collect` arms the path); RX_PUSH commits the collected byte to `rx_mem`
  (bounded by `rx_capacity`; RX op when full is a data fault 0x17); DROP
  discards the partial byte.
- **Host side:** the loader's ARM_DATA writes TX bytes (`tx_we`), and
  READ_RX reads the immutable committed RX prefix (`rx_re`,
  `rx_read_valid`). `nbit` counts bits shifted in the current byte;
  condition code 18 (`nbit == 8 && collect`) signals a completed byte.

Byte budgets are hard: TX 16 bytes, RX 16 bytes, per run
(`docs/operation-config-contract-v1.0-draft.md` section 1; storage closure
verified 15/15 in `evidence/G4/g405-budgets-2026-11-17/storage-table.md`).
There is no streaming: the finite TX in / RX out bounds every transaction,
which is why baseline UART/SPI/I2C payloads are 16 bytes per host run
(longer transfers are sequences of runs).

### 9.2 Pin model and drive policy (`g2_ac_pins.sv`)

Eight general pins, each independently push-pull or open-drain, with one
**route pin** for the serial engine (ROUTE mode 1 = continuously driven,
mode 2 = open-drain driven; the route pin reflects the driven register after
each DRIVE commit; a GPIO write to the active route pin deactivates the
route). Per-run policy envelope from the BEGIN_IMAGE masks:

- `drive_allow[7:0]`: the only pins a program may ever enable.
- `open_drain[7:0]`: pins restricted to Low-drive / release only.
- `initial_value[7:0]`, `initial_oe[7:0]`: applied atomically at RUN entry.

Policy enforcement is fail-closed **before** the update reaches the pad
(`docs/interfaces.md` section 5; RTL: `proposed_value/proposed_oe` computed
combinationally, `raw_policy` fault 0x15): `proposed_oe & ~drive_allow != 0`
→ policy fault; driving High on an open-drain pin → policy fault. Inputs
remain observable regardless of output policy. All protocol directions are
released in RESET, EMPTY, LOAD, READY, START_PENDING, STOPPED and FAULT;
DONE releases after the program completes its terminal waveform (release is
electrically safe for the stated fixture but does not repair a half-written
peripheral register — `docs/interfaces.md` section 7).

`observed_pins` reaches the core registered one tick behind the physical
pins (`docs/operation-config-contract-v1.0-draft.md` section 1), so
condition codes 2..9 and SHIFT capture see a 1-tick-delayed pad sample —
budgets in the G4/G5 evidence account for this.

## 10. Block-level reference (frozen Set A RTL)

All files below are the frozen release sources listed as Set A in
`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`
(paths + SHA-256 per file). Descriptions are read from the sources.

### 10.1 `tt_um_g3_c128_256.v` — top wrapper (1,132 B)

Tiny Tapeout port list (`ui_in`, `uo_out`, `uio_in/uio_out/uio_oe`, `ena`,
`clk`, `rst_n`). Instantiates `g303_nibble_host #(.IMAGE_BYTES(256))`;
`uio_out = pin_value`, `uio_oe = pin_oe`, `observed_pins = uio_in`. No test
hooks; core debug taps left unconnected.

### 10.2 `g303_nibble_host.sv` — host loader (27,290 B)

Implements wire revision 1 end to end: nibble frame parse (request and
response), CRC-16 (both directions plus incremental image CRC), the host
state machine (EMPTY/LOAD/READY/START_PENDING/RUN/DONE/STOPPED/FAULT),
sticky host error, the 65,536-cycle no-progress link block with STOP/
reset-only recovery, START_PENDING cancellation, and translation of host
frames into the core command interface (`begin_load`, `image_we`, `tx_we`,
`seal`, `arm`, `start`, `stop`, `clear_execution` + pin-policy masks).
Notable implementation facts stated in its header and verified in the body:

- Response starts at T+1 (T = last request nibble) for every opcode, meeting
  the 16/256/512-cycle first-valid budgets by construction; the final CRC
  byte is held until the mapped core action completes (WRITE_IMAGE writes K
  bytes, ARM fast path K+2 / full reload N+K+2, READ_RX count+1).
- COMMIT never seals the core directly: ARM_DATA performs
  tx_we[K] + seal + arm on the first arm of a load session (fast path), or a
  full reload from a 256-byte shadow RAM image on re-arm after DONE.
- Response LEN byte = payload length + 1 (LEN includes STATUS), per section
  4.1.
- Reset/selection policy: deselect revokes the session; only reset-sampled-
  while-selected admits a new session; pads held at 0 until release.
- Core fault or reject transitions the host to FAULT with `partial_rx` set
  and image/arm invalidated.

### 10.3 `g2_record_fetch.sv` — image store and fetch unit (7,564 B)

Byte-wide flip-flop store (256 bytes in this release; parameterised
`STORE_BYTES`, instantiated with `RECORD_BYTES=16` by the C128 core),
16-byte record assembly, and the fetch FSM:
`begin_load` opens the write window, host writes are bounds-checked against
`loaded_count`, `seal` fixes the executable image (`executable_valid`),
`fetch_request` issues row fetches only at row-aligned addresses inside the
committed extent, and `cancel`/`invalidate_session`/`revoke_execution`
inputs support abort paths. The array and data registers are deliberately
not reset (don't-care-until-written; see LIMITATIONS.md L10 and the
gate-level simulation disclosure in VERIFICATION.md section 4).

### 10.4 `g2_ac_scalar_decode.sv` — scalar decode (6,488 B)

Combinational decode of the held 128-bit record: per-op allowed-argument
mask (`allowed_arg`) and `extra_illegal` (static-illegal 0x13), successor
selection (next/alt/branch with committed-image bounds checks —
`static_bounds` 0x14), the 19-code condition evaluator (section 8), SHIFT
bit select, and timer bypass classification for TABS/TEVT/LIMITABS/LIMITEVT.

### 10.5 `g2_ac_serial_payload.sv` — serial engine (7,231 B)

As described in section 9.1: shifter, TX/RX FIFOs, byte-step machine,
TX-empty/RX-full data faults (0x16/0x17), host TX write and RX read ports.

### 10.6 `g2_ac_pins.sv` — pin model (5,006 B)

As described in section 9.2: GPIO/route/serial drive arbitration, policy
masks, `raw_policy` 0x15 / `raw_illegal` 0x13 fault generation, and the
`proposed_value/proposed_oe` outputs consumed by the core and loader.

### 10.7 `g2_c128.sv` — C128 core control (21,722 B)

The execution control body: 8-bit PC, program counters L0/L1 (5-bit, 1..16),
timers E (due) / D / L (limit) (21-bit) with `due_valid`/`limit_valid`,
gate-wait limit and busy-reason (WCFG), WAIT condition + stable-count
machine (`wait_count`, `wait_seen`), flag F, CMASK/CValue registers, the
PHASE pair machine (`phase`, `phase_select`, selected 48-bit phase word,
origin/gate bookkeeping, `phase_finish`, `phase_missed`), byte-step control,
armed/running/done/fault/reason outputs, and the 21-bit `run_ticks`
counter relative to start acceptance. Fault reason selection takes the
**minimum active hex code** with the run watchdog (0x10) overriding all
others (`independent_reason` logic at the 2,000,000-cycle boundary, verified
in the source). `reject_now`/`fire` are debug/arbiter outputs.

## 11. Budgets, timers and timing context

- **Run watchdog:** `run_ticks >= 2,000,000` → fault 0x10 (frozen core RTL;
  advertised in DISCOVER). At the 20 MHz nominal clock this is 100 ms of
  execution. A running program always terminates within the watchdog even if
  the host link blocks.
- **Short-wait timeout:** 22,000 cycles — a DISCOVER capability field
  (G1 baseline constant, `docs/interfaces.md` section 5). Note: the frozen
  RTL advertises this field; the loader's active link-block counter is the
  65,536-cycle host-gap counter (`np_cnt` in `g303_nibble_host.sv`). Where
  the short-wait constant is exercised is described per-scenario in the
  evidence directories (e.g. `evidence/G4/g403-i2c-2026-11-17/`).
- **Host gap timeout:** 65,536 cycles ≈ 3.28 ms at 20 MHz (link block,
  section 4.3). Local adapter bound, not a PC scheduling promise.
- **Row cost:** non-spin row-to-row 19 ticks (fetch pipeline); PHASE
  activity as programmed; host load+arm one-time cost 149/277 ticks for
  128/256-byte images (section 6). All measured at 20 MHz
  (`docs/architecture-spec-v1.0-draft.md` section 6; per-row closure
  `evidence/G4/g405-budgets-2026-11-17/reconciliation.md`, 15/15 EXACT).
- **Timing closure (physical):** sign-off STA at 3 corners, 0 violations,
  worst-case slow corner 4.3313 ns (`evidence/G6/g6-d07v2-run-20261213/`).
  This is post-route screening evidence, not silicon measurement
  (LIMITATIONS.md L4).
- **Clock/speed claims:** the design targets 20 MHz nominal; no on-pad or
  on-silicon speed claim is made (no CMOS5L silicon exists yet). Organizer-
  side figures sometimes quoted for Tiny Tapeout boards — pad round-trip
  ~10 ns and an external ~66 MHz ceiling — are **ESTIMATES** from organizer
  guidance, not measurements of this design (README-release.md;
  LIMITATIONS.md L5). Any host/peer operating assumption beyond the
  contract's conditional package budgets (input setup 10 ns, hold 5 ns,
  output valid within 15 ns, clock widths ≥ 20 ns — `docs/interfaces.md`
  section 3) requires board-level qualification that has not been performed.

## 12. Fault and completion model

Source of record: `docs/architecture-spec-v1.0-draft.md` section 7; frozen
in the core RTL. Completion (done=1, fault=0) carries the END argument as
reason: `0x01` normal, `0x02` stop-requested. Faults freeze execution; the
reported reason is the **minimum hex code among all active fault conditions**
(the run watchdog 0x10 is the minimum and overrides others):

| reason | class |
|---|---|
| 0x10 | run watchdog (run_ticks ≥ 2,000,000) |
| 0x11 / 0x12 | WAIT or phase-gate limit expiry (0x12 with WCFG busy reason) |
| 0x13 | illegal family (host_illegal, static_illegal, dynamic_illegal, data_illegal, pin_illegal, due expiry, phase_missed) |
| 0x14 | boundary (start/static bounds, fetch reject while running) |
| 0x15 | policy (drive beyond allow mask, High drive on open-drain, start without sealed image/arm) |
| 0x16 | data fault (TX op with empty TX FIFO) |
| 0x17 | data fault (RX op with full RX FIFO) |
| 0x18 | programmed (FAULT op argument) |

Abort marker: reason `0x03` is set when a new load begins during execution
or after a clean completion; start/arm are then rejected as host_illegal
(0x13) until the new load sequence completes. Fault details per class, the
full trigger list, and recovery semantics: `docs/architecture-spec-
v1.0-draft.md` section 7 and `docs/interfaces.md`. Known recorded
boundary-case disclosure: a watchdog/STOP deadline-collision case on the
historical B17 stack (CASE 3) is documented and dispositioned in
`PROJECT_CONTEXT.md` and `evidence/G5/g504-sensitivity-2026-11-21/`; the
gate-level CASE-3 diagnostic status is in VERIFICATION.md section 4.

## 13. Reprogrammability (the challenge's primary dimension)

The competition judges post-fabrication flexibility: whether the chip can be
reprogrammed for protocols it was not designed for
(`docs/interfaces.md` section 1; README-release.md section 8). How this
architecture delivers it, stated at the mechanism level:

1. **Protocols are programs, not silicon.** Nothing in the RTL identifies
   UART, SPI or I2C: there is no protocol dispatcher and no protocol-ID
   field (`docs/interfaces.md` section 5 BEGIN envelope). The six baseline
   protocol demonstrations are program images plus pin-policy configurations
   on identical RTL and identical fabricated hardware
   (`evidence/G4/g401-uart-2026-11-16/`, `g402-spi-2026-11-16/`,
   `g403-i2c-2026-11-17/`; switching evidence
   `evidence/G4/g404-switching-2026-11-17/work-report-b17.md`).
2. **A new protocol needs three user-side changes:** (a) a program image —
   new sequences of SCALAR/PHASE/BYTE records assembled with
   `examples/g2-connected-model/candidate-c/assemble.py` (record format and
   op set are sections 7–8; the assembler and the 15 golden programs are in
   TOOLS-EXAMPLES.md); (b) a per-run pin-policy envelope in BEGIN_IMAGE
   (which pins may be driven, open-drain or push-pull, initial state —
   section 5.1); (c) host-side peer behaviour (the adapter/host supplies
   clocks only through `clk`; peer stimulus for e.g. a slave-role or
   asynchronous protocol comes from the external setup — README-release.md).
3. **The fixed substrate is deliberately small and fully documented:** the
   record format (section 7), the 28-op scalar set with 19 condition codes
   (section 8), the phase-word primitive for arbitrary timed waveforms
   (sections 7.4/7.6), the 16B/16B serial FIFOs and 8-pin policy model
   (section 9), and the watchdog/bounds machinery that makes arbitrary
   (including buggy) programs terminate safely (sections 11–12). A protocol
   whose timing fits the PHASE duration granularity (1 tick = 50 ns nominal)
   and whose payloads fit 16 bytes per run is expressible without touching
   the RTL.
4. **Honest limit (disclosure, not a claim):** a held-out (unseen-protocol)
   demonstration was attempted and came back negative on the evidence of
   record; the release discloses this instead of claiming an
   demonstrated-unknown-protocol run (VERIFICATION.md C10,
   LIMITATIONS.md L2, `evidence/G5/g505-held-out-2026-11-25/`). The
   reprogrammability claim therefore rests on the architecture plus the
   six-program and switching evidence — the mechanism, not a demonstrated
   unknown-protocol execution.

## 14. Limitations (cross-references)

This reference does not restate limitations; the consolidated list is
LIMITATIONS.md (L1–L10) and the verification write-up's "What this write-up
does not claim" (VERIFICATION.md section 8). The architecture-relevant ones
to keep in mind while reading the sections above:

- **L4/L5:** physical results are screening evidence, not silicon; pads and
  board are uncharacterized; all speed figures are simulation or estimates.
- **L7/L8/L10:** gate-level simulation is functional zero-delay only
  (SDF-annotated GLS not possible in this environment — disclosed); the
  reset-contract scenario exposed 129 don't-care-until-written datapath FF
  bits (record store and arg/alt registers deliberately un-reset,
  section 10.3); `rst_n` known-state requirement applies.
- **L2:** held-out protocol negative record (section 13.4).
- **L9:** deselected-design state loss (organizer guidance): `ena` low
  revokes the session; reload after reselection.
- Transport limits are architectural, not bugs: 16-byte TX/RX per run,
  24-byte max frame payload, 256-byte image, one outstanding request, no
  streaming, no concurrent protocol instances (sections 4–5;
  `docs/interfaces.md` section 6 storage paragraph).

## 15. Sources and evidence pointers

### 15.1 Frozen RTL (Set A)

`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`,
`artifact_sets.A_rtl_sources` (each entry carries path + SHA-256):
`candidates/d07-v2/src/tt_um_g3_c128_256.v`,
`candidates/d07-v2/src/g303_nibble_host.sv`,
`candidates/d07-v2/src/g2_c128.sv`,
`candidates/d07-v2/src/g2_record_fetch.sv`,
`candidates/d07-v2/src/g2_ac_scalar_decode.sv`,
`candidates/d07-v2/src/g2_ac_serial_payload.sv`,
`candidates/d07-v2/src/g2_ac_pins.sv`.

### 15.2 Contract and specification documents (working docs this merges)

- `docs/interfaces.md` — host/pin/external-component contract (pin map,
  framing, CRC, command set, payloads, service limits, electrical limits).
- `docs/operation-config-contract-v1.0-draft.md` — operation/configuration
  contract, promoted to v1.0 at the G4.07 freeze (content unchanged;
  promotion recorded in
  `evidence/tracking/g701-g705-prep-draft-2026-12-03/g701-claim-map-draft.md`).
- `docs/architecture-spec-v1.0-draft.md` — record format, op set, phase
  word, cost model, fault model.
- `docs/change-record.md` — baseline change control, including the
  info.yaml quoting adoption and the LEN-convention history entries.
- `examples/g2-connected-model/candidate-c/ASSEMBLER.md` — assembler
  reference (tool guide: TOOLS-EXAMPLES.md).

### 15.3 Evidence directories cited above

`evidence/G4/g401-uart-2026-11-16/`, `evidence/G4/g402-spi-2026-11-16/`,
`evidence/G4/g403-i2c-2026-11-17/`, `evidence/G4/g404-switching-2026-11-17/`,
`evidence/G4/g405-budgets-2026-11-17/`, `evidence/G4/g406-hardening-2026-11-18/`,
`evidence/G5/g504-sensitivity-2026-11-21/`, `evidence/G5/g505-held-out-2026-11-25/`,
`evidence/G6/g6-d07v2-run-20261213/` (physical signoff, run phys-d07v2-01),
`evidence/G6/g606-precheck-d07v2-2026-12-14/` (official precheck),
`evidence/G6/g606-release-manifest-2026-12-14/` (manifest of record v1.4 +
external-artifact retrieval instructions),
`evidence/G6/gls-evidence-d07v2-2026-12-14/` (gate-level simulation subset
+ disclosures), `evidence/tracking/u9-infoyaml-adoption-2026-12-14/`
(submission-flow input provenance), `evidence/tracking/g607-case3-gls-
runcard-2026-12-14/` (CASE-3 diagnostic run card), `evidence/tracking/
g701-g705-prep-draft-2026-12-03/` (documentation claim map).

*End of draft ARCHITECTURE-OPERATION.md.*
