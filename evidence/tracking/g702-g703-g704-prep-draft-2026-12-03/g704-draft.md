# G7.04 draft — paper-only board interfaces and silicon bring-up plan (2026-12-03)

**Scope: DRAFT ONLY.** Paper-only bring-up procedure for the released
artifact. **No board access, no FPGA/silicon use** — the Glasgow C3 is
owner-reserved (`evidence/G5/glasgow-c3-planning/owner-reservation.md`) and
this draft performs no board operation. No fabrication or delivery date is
promised (G7 stage: "Post-submission boundary"). G7.04 remains Backlog; G7
stays Planned. Local working draft; the "publication scrub flags" section
marks what would need scrubbing before any part of it could ever be public.

**Task card (live-fetched 2026-12-03):** G7.04 — "Prepare board interfaces
and silicon bring-up plan"
(https://app.notion.com/p/3f8c71b6-0183-817c-9a90-f8d1-675e-df6a), P0
Baseline, gate-critical YES, Status Backlog, dependency G7.01, requirements REQ-006 —
External-component disclosure (3f8c71b6018381ecb77de515089c1c30), REQ-008 —
Reset and loss-of-state recovery (3f8c71b6018381e58549cf46b5867718), REQ-020 —
Qualified external-speed claims (3f8c71b601838146a464cd4fbd2da9d7) (labels
verified by live fetch 2026-12-03; card text not re-fetched for this draft). Acceptance: "Board voltage/pins/components explicit;
smallest test precedes full protocols; instruments/settings and evidence
fields specified; no fabrication or delivery date promised." Output:
"Pinout, external-parts list, reset/load procedure and measurement plan."
Card body references D08 — Submission Release and Silicon Bring-up and
states: "Silicon validation occurs only if hardware is supplied; this card
creates its documentation."

Content sources (all frozen/recorded documents, no new evidence):
`docs/interfaces.md` (G1.03, sha256 `fce995ad…`, wire revision 1),
`docs/reset-recovery.md` (G1.06), `docs/g303-host-protocol-analysis-v0.1-draft.md`,
freeze-manifest `sets.baseline_loaded_programs` (15 reference terminals),
G4.06 checkpoint report (physical baseline B17).

## 1. Bring-up environment (what exists on paper)

- **DUT:** the frozen B17 design `tt_um_g3_c128_256`, 8x4 tiles, IHP CMOS5L,
  as fabricated by the organizer's shuttle **if the entry is selected and
  hardware is delivered** (no dates promised).
- **Host:** a local source-synchronous MCU/FPGA adapter (the G1.03 contract
  assigns the PC the role of image preparation + request issuance only; the
  adapter generates the system clock and services every host edge). Candidate
  adapter vehicle from the archived plan: offline iCE40HX8K fit with a
  separate FPGA wrapper for clock/reset/enable, host transport and the
  bidirectional pins (`evidence/G5/glasgow-c3-planning/report.md`). The
  adapter design is **not built** by this draft.
- **Fixtures:** one enabled protocol fixture at a time (UART logic-level
  loopback/peer, SPI peer, I2C peer); all others disconnected or safely
  biased. Reserved baseline pins P4–P7 stay disconnected/safely biased, OE=0.
- **Prohibited:** connecting opposing drivers; driving `uo_out` from the
  host; connecting push-pull drivers to `uio` during an active workload;
  RS-232 bipolar levels on the UART fixture (logic-level only, no
  transceiver).

## 2. Pinout (explicit; from interfaces.md §2)

| Pin | Meaning | Bring-up note |
|---|---|---|
| `ui_in[0..3]` | Host request nibble bits 0–3 | host drives 0 at idle |
| `ui_in[4]` | `H_VALID` | host drives 0 at idle |
| `ui_in[5]` | `R_READY` | host drives 0 at idle |
| `ui_in[6]` | `STOP` (active-high, synchronous) | host drives 0; assert to abort |
| `ui_in[7]` | Reserved | host shall drive 0 |
| `uo_out[0..3]` | Response nibble bits 0–3 | 0 when `R_VALID=0`; **host never drives** |
| `uo_out[4]` | `H_READY` (device accepts request nibble) | observe |
| `uo_out[5]` | `R_VALID` | observe |
| `uo_out[6]` | `RUNNING` | 0 except RUN; use to coordinate external source |
| `uo_out[7]` | `ALERT` (FAULT / sticky host error / blocked link) | observe |
| `uio[0]` | P0: UART TX / SPI SCLK / I2C SCL | one fixture at a time; weak pull-up fixture (UART TX / SPI CS_n case) |
| `uio[1]` | P1: UART RX / SPI MOSI / I2C SDA | I2C: pull-up to qualified supply |
| `uio[2]` | P2: SPI MISO | — |
| `uio[3]` | P3: SPI CS_n | weak pull-up fixture |
| `uio[4..7]` | P4–P7 reserved in baseline workloads | disconnected / safely biased |
| `clk` | Adapter-supplied continuous system clock | 20 MHz ±100 ppm target (nominal, not achieved value) |
| `rst_n` | External active-low reset | assert before every initial use/reselection |
| `ena` | Platform selection (not a user pin) | low = outputs released, session invalid |

Budget: 8 dedicated inputs, 8 dedicated outputs, 8 bidirectional pads,
clock/reset separate. `uio_in/out/oe` are internal vectors over the same
8 pads, not extra pins.

## 3. Voltages (explicit, with the unresolved part flagged)

| item | value | status |
|---|---|---|
| core supply (CMOS5L) | nominal 1.20 V; screening corners 1.32 V / 1.20 V / 1.08 V (G4.06 timing corners) | flow-specified; board supply must match the delivered board's regulation |
| pad/IO voltage tolerance | **unknown — unqualified** (no pad measurement in the release evidence) | must be measured on the delivered board; add level translators whenever supplies/thresholds are incompatible; no pad-tolerant-to-any-voltage assumption |
| protocol fixtures | logic-level only (UART fixture is NOT RS-232); I2C pull-ups to a qualified pad-compatible supply | electrical-qualification follow-up per interfaces.md §7 |

## 4. External-parts list (from interfaces.md §7)

1. Supported power/decoupling and **common ground** with the adapter.
2. Source-synchronous clock source: 20 MHz ±100 ppm (adapter-generated),
   clock high/low widths ≥20 ns.
3. Reset control (`rst_n`) and selection (`ena`) wiring.
4. One enabled protocol fixture (UART/SPI/I2C peer), compatible logic levels,
   level translators as needed.
5. Pull-ups: I2C SDA/SCL to qualified supply (resistor values from G1.02
   inequalities — not silently asserted); weak pull-up on UART TX and SPI
   CS_n as fixture configuration (P0 is multiplexed — pulls are per-fixture,
   not simultaneous); SPI SCLK may be pulled to the selected CPOL, MOSI
   weakly pulled low when released. Exact resistor BOM is an
   electrical-qualification follow-up.
6. Reserved pins: disconnected or safely biased.

## 5. Reset / load procedure (ordered; smallest test first)

Sequence contract: interfaces.md §6; state machine per G1.06. Nibble bus:
request bytes `OPCODE, LEN, PAYLOAD[LEN], CRC_LO, CRC_HI` (CRC-16/CCITT,
init `0xFFFF`, poly `0x1021`, MSB-first, no reflection, no final XOR; check
vector `123456789` → `0x29B1`); responses `OPCODE|0x80, LEN, STATUS,
RESULT, CRC_LO, CRC_HI`; low nibble first, little-endian; one request
outstanding.

1. **T0 — reset + discovery (smallest test; no protocol pins exercised).**
   Power on; connect one selected fixture + adapter; assert `rst_n` before
   first use; release `rst_n` with `clk` running; wait the specified
   reset-release interval. Issue `DISCOVER` (0x00, LEN=0) → expect 24-byte
   payload: `wire_revision=1`, architecture_id, image_format_revision,
   image_capacity (128–256), TX=16, RX=16, max_frame_payload=24,
   nominal_clock_hz=20000000, run_watchdog_cycles=2000000
   (≈100 ms nominal), short_wait_timeout=22000, host_gap_timeout=65536
   (≈3.2768 ms). Then `STATUS` (0x01) → expect state EMPTY, no sticky error.
   Reject incompatible wire/image format here; do not proceed.
2. **T1 — image load (no RUN).** `BEGIN_IMAGE` (0x10) with the 13-byte
   envelope (architecture_id, image_format_revision, image_length,
   entry_byte_offset, image_crc, drive_allow_mask, open_drain_mask,
   initial_oe_mask, initial_output_value); then ordered `WRITE_IMAGE` (0x11)
   blocks, offset `u16` + 1–16 bytes each, each offset equal to the next
   unwritten byte; then `COMMIT` (0x12). Check every response OK; COMMIT
   requires exact declared byte count, image CRC match, supported
   architecture/version, valid entry and pin policy → state READY,
   image-valid flag set. On any failure: RECOVER (0x02) and reload — never
   START after an ambiguous/lost response.
3. **T2 — one minimal protocol run.** `ARM_DATA` (0x20): TX count 0–16, RX
   capacity 0–16, TX bytes (explicitly discards prior RX results). `START`
   (0x21) with key `C3 3C`; execution begins on acceptance of the last
   success-response nibble; `RUNNING` rises. During RUN only DISCOVER/
   STATUS/framed STOP are legal (others → BUSY_RUN). Coordinate the external
   source (e.g. UART sender) with `RUNNING`.
4. **T3 — full baseline matrix.** Repeat T2–T3 per case for the 15 baseline
   workloads (uart-tx, uart-rx, spi-m0…m3, i2c w100/w400/r100/r400/
   repeated-start/stretch-ok/stretch-timeout/ack/nack) using the frozen
   images (G7.03 step 3/4 hashes), comparing each terminal against
   freeze-manifest `reference_terminal_B17_s3` (e.g. uart-tx:
   terminal_ticks 29113, done=1, fault=0, tx=16, rx=0, reason `01`).
5. **Terminal handling.** On DONE: `STATUS` (state, execution_reason,
   counts) + `READ_RX` (0x22, offset/count ≤ initialized RX count,
   nondestructive). To rerun the same image: RECOVER (or rely on
   ARM_DATA's explicit discard) → ARM → START. To change image/pin policy:
   BEGIN only while stopped. On FAULT/STOP: inspect available partial
   results, RECOVER, reload.
6. **Safety paths (always available).** Synchronous `STOP` (0x7F framed or
   physical `ui_in[6]`); independent run watchdog (2,000,000 cycles ≈
   100 ms nominal); host-link no-progress block after 65,536 edges (link
   then accepts only physical STOP or reset); clock loss uses the
   documented asynchronous reset/selection-isolation path (`rst_n`/`ena`).
   External devices may need their own reset after emergency release.

## 6. Measurement plan (instruments, settings, evidence fields)

**Instruments (record each: model, ID, firmware, settings):**
- Oscilloscope or logic analyzer: channels for `clk`, `rst_n`, `ui_in[0..6]`,
  `uo_out[0..7]`, the active `uio` fixture pins; trigger on `H_VALID` &
  `H_READY` (host bus) and on protocol edges (fixture-specific); sample rate
  ≥10× the highest signal rate (≥200 MS/s target for 20 MHz-class host bus;
  record actual). Capture both raw and decoded.
- DMM/multimeter: supply voltages (core + board rails), quiescent and
  running supply current (if board instrumentation permits).
- Optional: protocol decoders (UART/SPI/I2C) on the fixture pins — decoder
  settings recorded (baud, mode, polarity, pull-up values).

**Evidence fields per test (fill on the board; the form below is the
template):**

| field | value |
|---|---|
| test id (T0…T3 + case), date/time (UTC), operator | |
| delivered-board id / shuttle batch (as supplied) | |
| DUT image: case, image sha256, program.json sha256 (must match G7.03 manifest) | |
| adapter/wrapper: source identity, bitstream/config id, clock source + measured frequency | |
| wiring map + photo(s), levels + pull-up resistor values actually fitted | |
| instrument ids + settings (scope/trigger/sample rate, decoders, DMM) | |
| raw capture file + host transcript (opcodes, statuses, CRC results) | |
| measured terminal: state, execution_reason, TX/RX counts, elapsed RUN cycles vs reference terminal_ticks | |
| ALERT/STOP/watchdog events observed (expect none in T2–T3 nominal runs) | |
| disposition (pass / fail-with-reason) + follow-up | |

**Order rule (acceptance item):** T0 → T1 → T2 → T3. A failed smallest test
stops the sequence; record the failure and do not skip to full protocols.
FPGA edges (e.g. an iCE40HX8K adapter loopback) cannot establish ASIC pad
timing or selection/power behavior — keep that boundary stated in any
result report.

## 7. Assumptions

- Hardware is supplied only if the entry is selected; **no fabrication or
  delivery date is promised or assumed** (G7 post-submission boundary).
- Pad electrical characteristics (thresholds, drive, loading, tolerance)
  are unqualified in the release evidence; §3/§4 values that depend on them
  are conditional and must be re-verified on the delivered board.
- The 20 MHz clock is the nominal/selected exploration point from the G1
  baseline, not an achieved silicon frequency.
- The adapter (iCE40HX8K or equivalent) is a candidate vehicle from the
  archived Glasgow planning note; it is not designed or built by this draft.
- Baseline reference terminals are B17 simulation values (G4.04/G4.05
  re-verified 15/15 EXACT); silicon comparison tolerances are not defined
  here and must be decided at bring-up time with the owner.
- The TT board's logical-to-physical pin mapping, voltages and board
  revision must be rechecked against the actually delivered board before
  reuse (per the archived plan's G7.04 note).

## 8. Non-claims

- **Paper only.** No board, FPGA or silicon was accessed; no bring-up step
  was performed; the Glasgow C3 was not touched (owner-reserved). No
  measurement was taken. This document is a plan, not silicon evidence
  (G7: "a plan is not silicon evidence").
- No fabrication or delivery date promised; no claim the entry will be
  selected. No gate/REQ/status change (G7.04 remains Backlog, G7 stays
  Planned). No publication. No new HDL, simulation, fixture or mutation was
  produced by this draft.

## 9. Publication scrub flags (for any future public use of this plan)

- Notion card/requirement/D08 URLs and IDs; local absolute paths and
  evidence directory names (`/home/dev/…`, `evidence/G5/glasgow-c3-planning/`);
  owner-reservation details and the operator alias (`fpga chip js`); private
  commit refs; internal gate/REQ labels and statuses; B17 internal revision
  naming; host-identity details.
