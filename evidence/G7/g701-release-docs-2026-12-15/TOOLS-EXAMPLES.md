# Tool and Example Guide — tt_um_g3_c128_256 protocol emulator

Status: DRAFT for G7.01 release documentation (2026-12-15). Not published; not a
gate, status or decision change.

This guide covers: the program image format, the offline assembler, the 15
baseline golden programs, per-protocol examples (UART / SPI / I2C), how a
program image is loaded over the host nibble contract, how to run the
verification locally, and the toolchain versions used for the release evidence.

Scope note: this is the tool/example guide of the release documentation set
(companion documents: release README, architecture/operation reference,
verification write-up — see the claim map in
`evidence/tracking/g701-g705-prep-draft-2026-12-03/g701-claim-map-draft.md`,
internal working draft). Board-level bring-up steps are out of scope here and
belong to the bring-up plan (paper-only draft, see Section 5).

Traceability rule used throughout: every factual statement cites a
repo-relative evidence path or is marked as an ESTIMATE or
VERIFICATION-PENDING.

## 1. Program image format (summary)

The design executes a 128-bit-per-row microprogram ("C128 v0" format,
transport image capacity 256 bytes = 16 rows). The normative description is
`examples/g2-connected-model/candidate-c/ASSEMBLER.md`, which in turn pins the
format definition to
`evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`
(§§1–3). The record format, PHASE/SCALAR semantics, serial engine and STAT
fields are specified in the operation/configuration contract
(`docs/operation-config-contract-v1.0-draft.md`, promoted to v1.0 at the
G4.07 freeze — see the architecture/operation reference document).

Image essentials (all from `examples/g2-connected-model/candidate-c/ASSEMBLER.md`
and `examples/g2-connected-model/candidate-c/assemble.py`):

- The image is exactly (row count x 16) bytes; little-endian within each
  128-bit row. Capacity 128 bytes permits 1..8 rows; 256 bytes permits 1..16.
  There is no fill, implicit fallthrough, inserted waits or reordering.
- Three row kinds, each a complete 128-bit word:
  - **SCALAR** (kind 0): one operation per row — header `KIND|NEXT|ALT`, then
    `OP` (0x00–0x17), `STAMP`, and a 20-bit ARG field. Ops cover GPIO/ROUTE,
    literal/TX loads, DRIVE/SHIFT, RX push/drop, compare/mask/set, loop/branch,
    absolute/event timers and limits, WAIT, END, FAULT and WCFG.
  - **PHASE** (kind 1): a resident serial-timing descriptor — repeat count,
    direction, input source, tail condition, exit pin/command, and two
    48-bit phase descriptors (duration, drive/sample offsets, pin, gate,
    sample mode, route command). PHASE rows implement bit-level protocol
    waveforms (UART/SPI/I2C bit timing) between scalar control rows.
  - **BYTE** (kind 2): one fixed serial byte substep (push RX / load TX or
    literal / collect / drive-after); `alt` must equal `next`.
- `next` and `alt` are row indices or labels; both are required and resolved
  even when unused. Targets address rows, not bytes, and must lie inside the
  actual image. No wrap.
- Every field is explicit; there are no behavioral defaults. Disabled phase
  events use explicit 255; unused fields use explicit 0.
- A minimal valid source is one END row:
  `{"rows":[{"kind":"SCALAR","label":"finish","next":"finish","alt":"finish","op":"END","stamp":0,"reason":1}]}`

The assembler is an offline encoder only. It does not simulate timing or
prove a runnable schedule; dynamic behavior is defined by the reviewed
SystemVerilog model and the verification evidence (see
`examples/g2-connected-model/candidate-c/ASSEMBLER.md`, "What the checks
establish").

## 2. Assembling a program image

The assembler is `examples/g2-connected-model/candidate-c/assemble.py`.
It is runtime stdlib-only (imports: `argparse`, `hashlib`, `json`,
`pathlib`, `sys`), so any Python 3 interpreter works; the project environment
command recorded in `examples/g2-connected-model/candidate-c/ASSEMBLER.md` is
shown below.

### 2.1 Command line

From the repository root:

```text
python3 examples/g2-connected-model/candidate-c/assemble.py SOURCE.json --capacity 128 --output-prefix PATH/program
python3 examples/g2-connected-model/candidate-c/assemble.py SOURCE.json --capacity 256 --output-prefix PATH/program
```

(`ASSEMBLER.md` records the same command via the project venv as
`.venv/bin/python examples/g2-connected-model/candidate-c/assemble.py ...`.)

- `SOURCE.json` — the row-list JSON source (top-level object with only
  `rows`; see Section 1 and the ASSEMBLER.md "Source contract").
- `--capacity` — must be `128` or `256`; the only two choices.
- `--output-prefix` — output files are named `<prefix>.bin`, `.hex`,
  `.rows.hex`, `.lst`, `.meta.json`. The parent directory must exist. The CLI
  refuses to overwrite any existing destination (including symlinks) and uses
  exclusive creation.

Exit code 0 on success; on rejection it prints `assembly rejected: <reason>`
on stderr and exits 1. Duplicate JSON object keys are rejected.

### 2.2 Outputs

| file | content |
|---|---|
| `.bin` | exact image bytes, little-endian within each 128-bit row |
| `.hex` | two hex digits per line in image-byte address order (byte-wide `$readmemh`, not a 128-bit-row memory) |
| `.rows.hex` | one 32-digit 128-bit word per line, high bit first |
| `.lst` | per row: index, byte offset, numeric word, kind, resolved targets, label |
| `.meta.json` | format/capacity, exact size/row count, image SHA-256, CLI source-file SHA-256/path, canonical source SHA-256, row listing |

### 2.3 Assembler self-test

```text
python3 -m unittest discover -s examples/g2-connected-model/candidate-c -p test_assemble.py -v
```

This is an assembler encoding check only (independent complete-128-bit
representative words, byte order, opcode/operand positions, allowlists,
ranges, hashes, non-overwriting CLI output). It is not native-DUT execution
and not protocol evidence
(`examples/g2-connected-model/candidate-c/ASSEMBLER.md`).

A native behavioral consumer of the same format exists at
`examples/g2-connected-model/candidate-c/runtime/g2_c128.sv` (SystemVerilog
model of all SCALAR ops, two resident PHASEs and every legal BYTE substep).

## 3. The 15 baseline golden programs

The baseline is the G4.07-frozen set of 15 workload cases
(`evidence/G4/g407-freeze-20261118/freeze-manifest.json`,
`sets.baseline_loaded_programs`). Several cases share byte-identical image
files but have distinct peer/environment/terminal expectations — these are 15
cases, not 15 unique binaries (shared groups: spi-m0/spi-m3;
i2c-stretch-ok/i2c-stretch-timeout; i2c-ack/i2c-nack).

Terminal expectations below are the B17 s3 baseline reference values recorded
in the freeze manifest and re-verified 15/15 EXACT in G4.05
(`evidence/G4/g405-budgets-2026-11-17/b17-reverification.json` and the
per-case `recon-*.json`, all verdict EXACT). "ticks" are run_ticks at the
terminal (50 ns simulation tick in these scenarios).

| # | case | golden dir (image + program.json) | what it demonstrates | terminal: done/fault/tx/rx | ticks |
|---|---|---|---|---|---|
| 1 | uart-tx | `evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_tx/` | UART TX, 16 bytes, 8N1 MSB-first | 1/0/16/0 | 29113 |
| 2 | uart-rx | `evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_rx/` | UART RX, 16 bytes captured | 1/0/0/16 | 28084 |
| 3 | spi-m0 | `evidence/G4/g402-spi-2026-11-16/tools/goldens/spi_mode0/` | SPI mode 0, 16-byte loopback | 1/0/16/16 | 5049 |
| 4 | spi-m1 | `evidence/G4/g402-spi-2026-11-16/tools/goldens/spi_mode1/` | SPI mode 1, 16-byte loopback | 1/0/16/16 | 5049 |
| 5 | spi-m2 | `evidence/G4/g402-spi-2026-11-16/tools/goldens/spi_mode2/` | SPI mode 2, 16-byte loopback | 1/0/16/16 | 5353 |
| 6 | spi-m3 | `evidence/G4/g402-spi-2026-11-16/tools/goldens/spi_mode3/` | SPI mode 3, 16-byte loopback (image bytes identical to spi-m0; different pin-policy envelope) | 1/0/16/16 | 5049 |
| 7 | i2c-w100 | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2c100w/` | I2C write, 16 bytes @ 100 kHz | 1/0/16/16 | 27971 |
| 8 | i2c-w400 | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2c400w/` | I2C write, 16 bytes @ 400 kHz | 1/0/16/16 | 8771 |
| 9 | i2c-r100 | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2c100r/` | I2C read, 16 bytes @ 100 kHz | 1/0/0/16 | 27654 |
| 10 | i2c-r400 | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2c400r/` | I2C read, 16 bytes @ 400 kHz | 1/0/0/16 | 8454 |
| 11 | i2c-repeated-start | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2crs/` | I2C repeated-start (Sr) transaction | 1/0/2/0 | 3499 |
| 12 | i2c-stretch-ok | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2cstretch/` | I2C clock stretching accepted within limit | 1/0/2/0 | 1521 |
| 13 | i2c-stretch-timeout | same image as case 12 | I2C stretch beyond limit -> fault terminal | 0/1/1/0 | 100000 |
| 14 | i2c-ack | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2cnackack/` | I2C ACK response from peer | 1/0/1/0 | 676 |
| 15 | i2c-nack | `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2cnacknack/` | I2C NACK response from peer | 1/0/1/0 | 596 |

Each golden dir contains the assembled image (`img.bin`/`image.bin`,
`.hex`, `.rows.hex`, `.lst`, `img.meta.json`/`image.meta.json`) and the
assembler source `program.json`. Per-case scenario envelopes (peer behavior
and terminal expectations) live under the corresponding
`evidence/G4/g40*/scenarios/` directories.

Note on image naming: the frozen Set G referenced by the G6 release manifest
(`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`,
`artifact_sets.G_programs`) is the 45-file baseline set of the G4.07 freeze
(all 45 referenced program/scenario/image files re-checked present in-repo
2026-12-14, 0 missing); no new frozen program set was created for D07-v2.

## 4. Per-protocol examples

Each baseline protocol has a frozen golden program (Section 3) plus a scenario
envelope describing the peer and the expected terminal. The examples below use
those artifacts; no new expected values are invented here. Pin roles come from
`docs/interfaces.md` Section 2: P0/P1/P2/P3 are the baseline UART TX / RX,
SPI SCLK / MOSI / MISO / CS_n, and I2C SCL / SDA pins; P4–P7 are reserved in
all baseline workloads but remain programmable on identical silicon.

### 4.1 UART TX

- Program: `evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_tx/program.json`
  (16 rows). Structure: ROUTE pin 0 -> set TX count
  (LSET 16) -> load literal byte -> DRIVE -> LIMITEVT/WAIT start condition ->
  TX_REQ/TX_LOAD -> PHASE row (repeat_minus_one=3, i.e. 4 repeats of the
  174-tick bit-cell pair; MSB-first 8N1) -> stop bit -> LOOP back for the next
  byte -> nop padding -> END.
- Framing: 8N1, MSB-first, 16 bytes, 115200 baud target. Simulated bit period
  is 174 ticks at 50 ns/tick = 114,942.5 baud (-0.228% vs 115200)
  (`evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_tx/check_c128_uart_tx.py`).
- Host pin-policy masks for UART TX (from `docs/interfaces.md` Section 5):
  `drive_allow=0x01, open_drain=0x00, initial_oe=0x01, initial_value=0x01`.
- Expected terminal (frozen B17 reference, re-verified EXACT in G4.05):
  `done=1 fault=0 tx=16 rx=0 reason=01 ticks=29113`
  (`evidence/G4/g407-freeze-20261118/freeze-manifest.json`;
  `evidence/G4/g405-budgets-2026-11-17/recon-uart-tx.json`).
- The TX byte pattern checked in the golden scenario is
  `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2` (checker constant, same
  path as above).

### 4.2 UART RX

- Program: `evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_rx/program.json`;
  scenario `evidence/G4/g401-uart-2026-11-16/scenarios/g2-adjacent-rx.json`
  (behavioral peer drives the line; RX pin P1, host drives 0).
- Masks (interfaces.md Section 5): `drive_allow=0x00, initial_oe=0x00`.
- Expected terminal: `done=1 fault=0 tx=0 rx=16 reason=01 ticks=28084`
  (freeze manifest; `evidence/G4/g405-budgets-2026-11-17/recon-uart-rx.json`).

### 4.3 SPI modes 0–3

- Programs: `evidence/G4/g402-spi-2026-11-16/tools/goldens/spi_mode0..3/program.json`
  (16 rows each; mode-0 row labels: route_mosi, init, cs_low, txreq, txload,
  bits (PHASE), cs_high, push, commit_pad, byte_loop, nop padding, end).
  The program drives SCLK (P0), MOSI (P1), samples MISO (P2), CS_n (P3).
- The mode difference is encoded in the PHASE descriptor edge placement
  (CPOL/CPHA), not in a separate executor: there is no protocol-ID field or
  UART/SPI/I2C hardware dispatcher (`docs/interfaces.md` Section 5).
- Masks (interfaces.md Section 5): SPI controller
  `drive_allow=0x0B, open_drain=0x00, initial_oe=0x0B, initial_value=0x08|CPOL`.
- Expected terminals (all 16-byte loopbacks, `tx=16 rx=16, done=1 fault=0`):
  mode 0 ticks=5049, mode 1 ticks=5049, mode 2 ticks=5353, mode 3 ticks=5049
  (freeze manifest; `evidence/G4/g405-budgets-2026-11-17/recon-spi-m0..m3.json`).
  Mode 0 and mode 3 share byte-identical images; their envelopes differ.
- Scenarios: `evidence/G4/g402-spi-2026-11-16/scenarios/s1-mode0-16.json`
  through `s4-mode3-16.json` (16-byte payloads) and `s5-mode0-all256.json`
  through `s8-mode3-all256.json` (256-byte payload variants).

### 4.4 I2C 100/400 kHz (write, read, ACK/NACK, repeated start, stretch)

- Programs and scenarios:
  - write 16 B @100 kHz: golden `evidence/G4/g403-i2c-2026-11-17/tools/goldens/i2c100w/`,
    scenario `.../scenarios/s1-i2c100-w16.json`; terminal
    `done=1 fault=0 tx=16 rx=16 ticks=27971`.
  - write 16 B @400 kHz: golden `.../i2c400w/`, scenario `s2-i2c400-w16.json`;
    terminal `done=1 fault=0 tx=16 rx=16 ticks=8771`.
  - read 16 B @100 kHz: golden `.../i2c100r/`, scenario `s8-i2c100-r16.json`;
    terminal `done=1 fault=0 tx=0 rx=16 ticks=27654`.
  - read 16 B @400 kHz: golden `.../i2c400r/`, scenario `s9-i2c400-r16.json`;
    terminal `done=1 fault=0 tx=0 rx=16 ticks=8454`.
  - repeated start: golden `.../i2crs/`, scenario `s5-i2c-rs.json`; terminal
    `done=1 fault=0 tx=2 rx=0 ticks=3499`.
  - clock stretch OK: golden `.../i2cstretch/`, scenario `s6-i2c-stretch-ok.json`;
    terminal `done=1 fault=0 tx=2 rx=0 ticks=1521`.
  - clock stretch timeout: same golden image, scenario
    `s7-i2c-stretch-to.json`; terminal `done=0 fault=1 tx=1 rx=0 ticks=100000`
    (fault terminal at the timeout).
  - ACK: golden `.../i2cnackack/`, scenario `s4-i2c-ack.json`; terminal
    `done=1 fault=0 tx=1 rx=0 ticks=676`.
  - NACK: golden `.../i2cnacknack/`, scenario `s3-i2c-nack.json`; terminal
    `done=1 fault=0 tx=1 rx=0 ticks=596`.
  (All terminals: `evidence/G4/g407-freeze-20261118/freeze-manifest.json`;
  per-case recon files `evidence/G4/g405-budgets-2026-11-17/recon-i2c-*.json`,
  verdict EXACT.)
- Pins/masks: SCL = P0, SDA = P1; I2C mask
  `drive_allow=0x03, open_drain=0x03, initial_oe=0x00, initial_value=0x00`
  (`docs/interfaces.md` Section 5). I2C requires external pull-ups on both
  SDA/SCL to a qualified pad-compatible supply (Section 7 of the same
  document); resistor values are an electrical-qualification follow-up, not a
  proven BOM value there.

VERIFICATION-PENDING: the numeric I2C bus rate (exact kHz achieved per
scenario, e.g. measured SCL periods) is not restated here because these
drafts cite the frozen scenario envelopes rather than re-deriving tick
arithmetic per case; the 100/400 kHz labels are the frozen case names and the
rates are demonstrated in the G4.03 scenario evidence
(`evidence/G4/g403-i2c-2026-11-17/`). Same caveat applies to any per-bit
UART/SPI timing restatement beyond the checker constants quoted above.

## 5. Loading a program image (host nibble contract)

The full normative contract is `docs/interfaces.md` (host, pin and
external-component contract, wire revision 1). Summary of how a program image
reaches the core, and what supplies each piece:

### 5.1 Physical connection

- `ui_in[7:0]` / `uo_out[7:0]` are permanently the host interface: request
  nibble + `H_VALID` + `R_READY` + `STOP` on inputs; response nibble +
  `H_READY` + `R_VALID` + `RUNNING` + `ALERT` on outputs. The host never
  drives `uo_out`.
- `uio[7:0]` are the eight bidirectional protocol pins (baseline roles in
  Section 4 above).
- `clk`: a local synchronous adapter supplies a continuous 20 MHz nominal
  clock (20,000,000 Hz +/-100 ppm exploration point; conditional package-level
  host budgets: input setup 10 ns / hold 5 ns, outputs valid within 15 ns,
  clock half-periods >= 20 ns — `docs/interfaces.md` Section 3; these are
  selected constraints to qualify, not measured pad numbers).
- `rst_n`: external active-low reset, asserted on every initial
  selection/reselection. `ena`: platform selection; when low, outputs are
  released and the session is invalid.
- External components: supply/decoupling, common ground, reset control, one
  enabled protocol fixture, logic-level peers, protocol pull-ups per
  `docs/interfaces.md` Section 7 (UART TX and SPI CS_n weak pull-ups; I2C
  pull-ups on SDA/SCL).

### 5.2 Load/execute sequence (preload, commit, arm, then execute)

There is no host payload transfer during RUN. The sequence
(`docs/interfaces.md` Sections 5–6):

1. Assert reset, release with clock present, then `DISCOVER` (0x00) and
   `STATUS` (0x01). Reject incompatible wire/image formats.
2. `BEGIN_IMAGE` (0x10) with the 13-byte envelope: architecture_id u16,
   image_format_revision u8, image_length u16, entry_byte_offset u16,
   image_crc u16, drive_allow_mask, open_drain_mask, initial_oe_mask,
   initial_output_value. A valid BEGIN invalidates the old image and starts
   the incremental CRC.
3. Ordered `WRITE_IMAGE` (0x11) blocks: offset u16 + 1–16 image bytes; offset
   must equal the next unwritten byte; each block is CRC-verified and written
   atomically.
4. `COMMIT` (0x12): requires exact declared byte count and image CRC match,
   supported architecture/version, valid entry boundary and pin policy.
5. `ARM_DATA` (0x20): TX count u8, RX capacity u8 (both 0–16), then the TX
   bytes. This discards prior RX results.
6. `START` (0x21) with payload `C3 3C`. Execution begins on acceptance of the
   last success-response nibble.
7. During RUN only `DISCOVER`, `STATUS` and framed `STOP` are allowed; other
   commands return BUSY_RUN.
8. On DONE, `READ_RX` (0x22) returns the initialized RX prefix and the
   terminal reason. On FAULT/STOP, inspect partial results, `RECOVER` (0x02)
   and reload. `STOP` (0x7F) stops/releases/invalidates from any usable state.

Framing: request bytes `OPCODE, LEN, PAYLOAD[LEN], CRC_LO, CRC_HI` (LEN 0–24);
response bytes `OPCODE|0x80, LEN, STATUS, RESULT[LEN-1], CRC_LO, CRC_HI`.
Each byte travels low nibble first; multibyte integers are little-endian. The
assembled image from Section 2 (`.bin`) is the payload written via
BEGIN_IMAGE/WRITE_IMAGE/COMMIT; the entry offset and CRC in the BEGIN envelope
are computed by the host adapter from that image (entry-offset validity rules
are image-format-defined; for the baseline golden programs the frozen scenario
envelopes record the exact envelope used).

The image byte stream consumed by the core is exactly the assembler `.bin`
output: 16-byte rows, little-endian within a row
(`examples/g2-connected-model/candidate-c/ASSEMBLER.md`).

### 5.3 Board-level steps

Board-level bring-up (fixture build, measurement plan, smallest-test-first
ordering) is out of scope for this guide and belongs to the bring-up plan —
currently a paper-only draft at
`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/g704-draft.md`
(pin table, external-parts list, T0–T7 ordered reset/load/smallest-first
procedure, measurement plan). No board run has been performed; no fabrication
or delivery date is promised.

## 6. Running the verification locally

### 6.1 Assembler self-test (no simulator needed)

```text
python3 -m unittest discover -s examples/g2-connected-model/candidate-c -p test_assemble.py -v
```

### 6.2 RTL scenario simulation (Icarus Verilog)

The G4 scenario runners compile the reviewed RTL with `iverilog -g2012`,
simulate with `vvp`, and check the log against the scenario envelope. Example
(UART TX baseline):

```text
python3 evidence/G4/g401-uart-2026-11-16/tb/run_g401.py \
  evidence/G4/g401-uart-2026-11-16/scenarios/g1-base-tx.json OUTDIR
```

The runner (`evidence/G4/g401-uart-2026-11-16/tb/run_g401.py`) generates the
testbench, compiles
`rtl/g303_nibble_host.sv` + the frozen `rtl/dut/` core set
(`g2_c128.sv`, `g2_record_fetch.sv`, `g2_ac_serial_payload.sv`,
`g2_ac_pins.sv`, `g2_ac_scalar_decode.sv`) with
`iverilog -g2012 -s tb -o sim.vvp`, runs `vvp sim.vvp`, writes
`{tb.sv, sim.vvp, native.log, verdict.json}` and exits 0 on PASS. The SPI and
I2C work packages have the equivalent runners under their own evidence
directories (`evidence/G4/g402-spi-2026-11-16/`,
`evidence/G4/g403-i2c-2026-11-17/`).

The standalone golden checker
`evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_tx/check_c128_uart_tx.py`
validates a captured `native.log` + `trace.vcd` pair (16/16 CAP bytes, stop
bits, TERMINAL fields, VCD bit-grid timing) and exits 0 on PASS.

Note: generated testbenches carry absolute `$dumpfile` paths, so VCD bytes are
not run-to-run deterministic; tracked artifacts are the committed logs/verdicts
(`evidence/G4/g405-budgets-2026-11-17/report.md`).

### 6.3 Gate-level simulation context

Gate-level simulation was performed as functional zero-delay GLS plus 3-corner
STA on the mapped netlist; SDF-annotated GLS is not available in this
environment (no SDF-capable simulator locally — disclosed limitation, see
`evidence/G6/gls-evidence-d07v2-2026-12-14/05-model-limitations.md` and the
evidence README). GLS requires the pinned flow context and the mapped-netlist
tree; it is not reproducible from this repository alone. The RTL-control
subset and verdicts are tracked under
`evidence/G6/gls-evidence-d07v2-2026-12-14/`. Competition guidance treats
gate-level simulation as strongly recommended, not a pass requirement.

### 6.4 Physical/precheck re-run context

The official Tiny-Tapeout precheck run is recorded with self-contained
re-runnable scripts at
`evidence/G6/g606-precheck-d07v2-2026-12-14/attempt1/run-attempt1.sh` and
`.../attempt2/run-attempt2.sh` (attempt 2 = PASS, 10/10 checks, exit 0; see
`evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md`). These
require Docker plus the pinned support tree/PDK cache referenced in the
report; the physical run tree is not modified by precheck.

## 7. Toolchain versions

| tool | version | evidence |
|---|---|---|
| LibreLane (pinned flow image) | 3.1.0.dev3 — `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` | `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` (digest re-verified via `docker image inspect`) |
| KLayout (CLI, inside the pinned image) | 0.30.9 | same precheck report |
| KLayout (python, precheck venv) | 0.30.13 | same precheck report |
| yowasp-yosys (precheck venv) | 0.63.0.0.post1107 (wasmtime 42.0.0) | same precheck report |
| gdstk / PyYAML / Python (precheck venv) | 0.9.52 / 6.0.1 / 3.12.3 | same precheck report |
| Icarus Verilog (`iverilog`/`vvp`) | v12.0 stable | `evidence/G6/gls-evidence-d07v2-2026-12-14/04-harness/toolchain-versions.txt` (captured `iverilog -V`/`vvp -V`) |
| Python (assembler) | any Python 3; stdlib only (no third-party imports) | `examples/g2-connected-model/candidate-c/assemble.py` imports |

The physical signoff run (72/72 steps, 0 flow errors) and the official
precheck (attempt 2 PASS 10/10) used the pinned LibreLane image above; see
`evidence/G6/g6-d07v2-run-20261213/` and
`evidence/G6/g606-precheck-d07v2-2026-12-14/`.

---

Draft note: prepared 2026-12-15 as a G7.01 documentation draft. No gate,
status, decision or frozen artifact was changed. Expected values above come
from the frozen G4.07 baseline references and the recorded G4.05/G6 evidence;
items that could not be re-derived from a repo file are marked
VERIFICATION-PENDING in place.
