# Board Interfaces and Silicon Bring-up Plan — tt_um_g3_c128_256

**Status: DRAFT-FOR-REVIEW (2026-12-15).** Paper-only planning document produced
for the submission documentation package. **No board access, no FPGA/silicon
use, no fabrication or delivery date is promised or assumed anywhere in this
plan.** This document is a plan; a plan is not silicon evidence.

**Design identity (evidence-backed):**

| item | value | source |
|---|---|---|
| top module | `tt_um_g3_c128_256` | frozen RTL set (see release manifest `artifact_sets.A_rtl_sources`) |
| competition | Jane Street Protocol Emulator ASIC Challenge via Tiny Tapeout; shuttle ttihp27a (March 2027, ~4 designs planned) | organizer-published (see §1) |
| process | IHP 130 nm CMOS5L | organizer-published + flow config |
| die boundary | `0 0 1724.16 710.64` um — matches the official `tile_sizes.yaml` 8x4 entry exactly; 8x4 tiles; area ~1.21M um² (`design__instance__area` = 1,208,170 um²); utilization 68.716% | `evidence/G6/g6-d07v2-run-20261213/reports/metrics.json`; live-page recheck recorded in `docs/work-log.md` (2026-12-15) |
| final GDS | sha256 `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36` (40,411,592 B) | `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` |
| mapped netlist | sha256 `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` | `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json` |
| physical signoff (run phys-d07v2-01) | section-4 PASS 72/72 steps, 0 flow errors; STA 3 corners 0 violations (worst slow setup 4.3313 ns); KLayout DRC 0 errors; LVS unique match; manufacturability Passed; antenna clean | `evidence/G6/g6-d07v2-run-20261213/reports/` |
| official Tiny-TT precheck | attempt2 PASS 10/10, exit 0 (KLayout DRC binding: 332 rule categories, 0 violations; yowasp-yosys 0.63 syntax clean) | `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` |
| release lineage | `f70f42e` (release commit, manifest v1.2) -> `927c47a6` (v1.3 fix package) -> `bd018eb0` (v1.4 re-review corrections); manifest of record v1.4; **release NOT approved — human release review pending** | `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` (v1.4) |

**Requirements this plan serves:** REQ-006 (external-component disclosure — §4),
REQ-008 (reset and loss-of-state recovery — §5), REQ-020 (qualified
external-speed claims — §7). REQ/gate labels are internal working labels; see
the scrub flags in §8 before any public reuse of this document.

**Evidence discipline:** every factual claim below traces to a repo-relative
evidence path or is explicitly labeled: `organizer-published` (public
competition pages), `ESTIMATE` (organizer estimates, not measured silicon),
`derived` (arithmetic from cited values), or `VERIFICATION-PENDING` (must be
confirmed on the delivered board; reason given). Nothing here was measured —
no board, FPGA or silicon was accessed to produce this document.

## 1. Board context (organizer-published)

All facts in this section are **organizer-published** on the public competition
pages (`https://blog.janestreet.com/protocol-emulator-asic-competition/` and
`https://tinytapeout.com/competitions/jane-street-tt-protocol-emulator/`),
re-checked live 2026-12-15 and recorded in `docs/work-log.md`. None of them is
a measurement by this project.

| # | organizer-published fact | consequence for this bring-up plan |
|---|---|---|
| B1 | Demo board: Tiny Tapeout demo board; an RP2350 generates the clock. Board clock operation at **60 MHz is OK**; measured duty 50%; one board's crystal error +92 ppm; output-path jitter a few ns (organizer data points). | The bring-up host adapter may use the board clock; §7 qualifies what may be claimed from it. |
| B2 | **No clock frequency target for the design.** | Our design's 20 MHz nominal clock (DISCOVER `nominal_clock_hz` = 20,000,000) is a design reference, not an organizer requirement (§7). |
| B3 | Chip has **24 digital pins: 8 in (`ui_in`), 8 out (`uo_out`), 8 bidirectional (`uio`)**, plus clock and reset. | Matches the design pin map exactly (`docs/interfaces.md` §2); §2 maps them to the board. |
| B4 | **No analog pads.** Internal analog is OK if precheck passes. | No analog bring-up path exists; all interfaces are digital. (This design uses no analog cells; the flow reports macros = 0.) |
| B5 | Board I/O is **3.3 V**; pull-ups, transceivers and level shifting go **on a Pmod** (external board). | §3/§4: pad electrical tolerance is unqualified in repo evidence, so level shifting is a required external component, not optional. |
| B6 | Pad/mux round trip **~10 ns** and max output **~66 MHz** are **ESTIMATES** — no CMOS5L silicon back yet. | Never present these as measured. §7 states the claim boundary: internal-timing evidence exists (STA), external pad/board timing does not. |
| B7 | **Deselected designs power down and LOSE STATE** → program reload needed after re-selection. | §5.4: every session after (re)selection starts at reset and must reload the program image. No non-volatile state is assumed. |
| B8 | "**Flops do not start at 0 on an ASIC** → designs need to use `rst_n` to reach a known state." | Ties directly to our disclosed reset posture (§5.2): control logic resets via `rst_n` and reaches known state (verified at RTL level); **129 datapath FF bits are un-reset by design** (don't-care-until-written) per the disclosed gate-level finding — the bring-up procedure must NOT assume datapath known state before program load. |
| B9 | Official guidance: "**gate-level simulation is strongly recommended**" — a recommendation, not a pass requirement. | Context for §6 step (f): the board plan is the first real silicon-facing validation; the local gate-level record (including its FAIL/adjudication history) is disclosed honestly there. |

Design-side reset posture, stated precisely (evidence: `docs/reset-recovery.md`
(G1.06 reset/lifecycle contract) and the disclosed gate-level finding in
`evidence/G6/gls-evidence-d07v2-2026-12-14/` +
`evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`
(D-20261214-g605-x-finding-disposition)):

- **Control state resets via `rst_n`.** After reset release, the host-facing
  control state machine, handshake outputs (`H_READY`, `R_VALID`, sticky
  error), validity/length metadata and protocol OEs are in their contract
  reset values. This is the G1.06/REQ-008 scope and is verified at RTL level
  (RTL control suite 6/6 PASS:
  `evidence/G6/gls-evidence-d07v2-2026-12-14/03-rtl-control/`).
- **129 core datapath FF bits are un-reset by design** (`record_data` 104,
  `arg` 20, `alt_row` 4, `data_unit.running` 1). In gate-level simulation
  these are X at t=0; in silicon they power up at random 0/1. They are
  don't-care-until-written: the first host configuration/program load
  overwrites the datapath before any execution.
- **Disclosed post-reset window (silicon-facing):** for approximately the
  first 1–2 µs after reset release, and until the first host configuration
  overwrites the datapath, `uo_out[6:7]` (`RUNNING`/`ALERT`) and
  `uio_oe`/`uio_out` may be driven to undefined (random) values. The host
  must keep bidirectional pins tri-state and ignore status outputs during
  that window (§5.3, §6 step a). This is a disclosed observation, not a
  gate failure of the official flow.

## 2. Pinout mapping — design pins to board pins

Design-side pin contract: `docs/interfaces.md` §2 (G1.03, wire revision 1).
Board-side column: the Tiny Tapeout demo board exposes the design's
`ui_in`/`uo_out`/`uio`/`clk`/`rst_n`/`ena` signals on its headers/Pmod
footprint. **Exact board header/Pmod pin numbers are VERIFICATION-PENDING**:
no repo evidence pins the delivered board's logical-to-physical pin mapping,
and this plan does not guess board pinouts. The mapping must be filled in
from the delivered board's documentation (and rechecked against the actually
delivered board revision) before wiring.

| design pin | direction | meaning (contract) | bring-up role | board pin number |
|---|---|---|---|---|
| `ui_in[0..3]` | board -> chip | host request nibble bits 0–3 | adapter drives; 0 at idle | VERIFICATION-PENDING |
| `ui_in[4]` | board -> chip | `H_VALID` (host has request nibble) | adapter drives; 0 at idle | VERIFICATION-PENDING |
| `ui_in[5]` | board -> chip | `R_READY` (host accepts response nibble) | adapter drives; 0 at idle | VERIFICATION-PENDING |
| `ui_in[6]` | board -> chip | `STOP` (active-high, synchronous) | adapter drives; 0 at idle; assert to abort a run | VERIFICATION-PENDING |
| `ui_in[7]` | board -> chip | reserved | host shall drive 0; ignored by rev-1 receiver | VERIFICATION-PENDING |
| `uo_out[0..3]` | chip -> board | response nibble bits 0–3 | observe only; **host never drives these** | VERIFICATION-PENDING |
| `uo_out[4]` | chip -> board | `H_READY` (device accepts a request nibble) | observe; handshake | VERIFICATION-PENDING |
| `uo_out[5]` | chip -> board | `R_VALID` (stable response nibble) | observe; handshake | VERIFICATION-PENDING |
| `uo_out[6]` | chip -> board | `RUNNING` (live execution state) | observe; use to coordinate an external source | VERIFICATION-PENDING |
| `uo_out[7]` | chip -> board | `ALERT` (FAULT / sticky host error / blocked link) | observe | VERIFICATION-PENDING |
| `uio[0]` (P0) | bidirectional pad | UART TX / SPI SCLK / I2C SCL (baseline) | one fixture at a time; §4/§6 | VERIFICATION-PENDING |
| `uio[1]` (P1) | bidirectional pad | UART RX / SPI MOSI / I2C SDA (baseline) | I2C: pull-ups to a qualified supply (§4) | VERIFICATION-PENDING |
| `uio[2]` (P2) | bidirectional pad | SPI MISO (baseline); reserved for UART | SPI fixture | VERIFICATION-PENDING |
| `uio[3]` (P3) | bidirectional pad | SPI CS_n (baseline); reserved for UART | weak pull-up fixture config | VERIFICATION-PENDING |
| `uio[4..7]` (P4–P7) | bidirectional pads | reserved in all baseline workloads | disconnected or safely biased; OE=0 | VERIFICATION-PENDING |
| `clk` | board -> chip | adapter-supplied continuous system clock | 20 MHz nominal design clock (§7); continuous during RUN | VERIFICATION-PENDING |
| `rst_n` | board -> chip | external active-low reset | assert before every initial use/reselection (§5) | VERIFICATION-PENDING |
| `ena` | board -> chip | platform selection (not a user pin) | low = outputs released, session invalid; deselect = power-down + state loss (B7) | VERIFICATION-PENDING |

Pin-budget note (contract): eight dedicated inputs, eight dedicated outputs,
eight bidirectional pads; clock/reset separate. `uio_in`/`uio_out`/`uio_oe`
are three internal vectors over the same eight pads, not 24 extra pins.

Host-interface rules carried into wiring (contract, `docs/interfaces.md`
§§1–2): `ui_in` and `uo_out` are permanently the host interface; the host
never drives `uo_out`; the host does not connect push-pull drivers to `uio`
during an active workload; do not place per-bit synchronizers on the nibble
bits (any clock-domain crossing belongs in the adapter); one request may be
outstanding at a time.

## 3. Voltages and power

| item | value | status / source |
|---|---|---|
| board digital I/O level | **3.3 V** | organizer-published (B5). Level shifting/pull-ups go on a Pmod (external board), per organizer guidance. |
| design core supply | 1.2 V nominal; screening corners 1.32 V / 1.20 V / 1.08 V | organizer-published: 8x4 supply 1.2 V; corners = the STA corners of the physical run (`evidence/G6/g6-d07v2-run-20261213/reports/metrics.json`, corner names `nom_*_1p{32,20,08}V`). Board supply must match the delivered board's regulation. |
| pad/IO voltage tolerance | **unknown — unqualified** | VERIFICATION-PENDING: no pad electrical measurement exists in repo evidence (no CMOS5L silicon back yet). Must be measured/confirmed on the delivered board; add level translators whenever supplies/thresholds are incompatible; **no pad-tolerant-to-any-voltage assumption is allowed** (`docs/interfaces.md` §7). |
| protocol fixture levels | logic-level only | The UART fixture is **not RS-232** and shall not connect to bipolar RS-232 voltage without a transceiver. I2C pull-ups go to a qualified pad-compatible supply (value selection is an electrical-qualification follow-up; exact resistor BOM is not silently asserted here). |
| power sequencing | supply + common ground with the adapter; decoupling per delivered board | `docs/interfaces.md` §7. Board power-down on deselection (B7) means the design must be treated as unpowered/unknown-state whenever `ena` is low. |

## 4. External parts list (REQ-006 disclosure)

Everything below is external to the chip. The chip provides no analog pads
(B4) and its pad electricals are unqualified (§3), so these components are
part of the disclosed interface, not optional extras.

1. **Host adapter** — a source-synchronous MCU/FPGA adapter that generates
   the nibble handshake (`H_VALID`, request data, `R_READY`, STOP) and
   services every host edge, per the G1.03 contract (`docs/interfaces.md`
   §3): a local synchronous adapter rather than an asynchronous USB/PC
   interface; the PC (if used) prepares images and issues adapter requests
   but is not the hard-real-time agent. The adapter design is not built by
   this document.
2. **Level shifting / Pmod carrier** — board I/O is 3.3 V (B5) while pad
   compatibility is unqualified (§3): bi-directional level translation on
   the Pmod between the adapter and the design's `ui_in`/`uo_out`/`uio`
   groups, sized for the nibble bus timing budget (contract values: input
   setup 10 ns / hold 5 ns; device outputs valid within 15 ns; these are
   selected constraints to qualify, not pad measurements — `docs/interfaces.md`
   §3).
3. **Pull-ups (fixture configurations, not simultaneous universal values):**
   - I2C: pull-ups on both SDA (P1) and SCL (P0) to a qualified
     pad-compatible supply; resistor/load inequalities per the G1.02
     workload contract; exact BOM is electrical-qualification follow-up.
   - UART TX: external weak pull-up on P0 (fixture configuration).
   - SPI: weak pull-up on CS_n (P3); SCLK may be pulled to the fixture's
     selected CPOL; MOSI weakly pulled low when released.
   - P0 is multiplexed (UART TX / SPI SCLK / I2C SCL): pulls are chosen per
     active fixture, never all at once (`docs/interfaces.md` §7).
4. **Peer host for the nibble contract** — the adapter of item 1 is the peer
   for `ui_in`/`uo_out`. For protocol fixtures: one UART logic-level peer
   (receiver/sender or loopback), one SPI peer meeting the selected-device
   timing/load contract, one I2C peer with the qualified pull-up network —
   **one enabled fixture at a time**; all others disconnected or safely
   biased; reserved pins P4–P7 stay disconnected/safely biased with OE=0.
5. **Measurement points** — test pads/points on `clk`, `rst_n`, `ena`,
   `ui_in[0..6]`, `uo_out[0..7]`, and the active fixture pins (P0–P3), plus
   supply rails for DMM measurement. Exact probe strategy is recorded per
   test in §6.
6. **Reset and selection wiring** — `rst_n` and `ena` driven by the adapter/
   board control so reset can be asserted before every initial
   use/reselection (§5) and STOP/reset stays available during RUN.
7. **Common ground + decoupling** between adapter, board and fixtures.

Prohibited connections (contract + B7): opposing drivers on any net; host
driving `uo_out`; push-pull drivers on `uio` during an active workload;
RS-232 bipolar levels on a logic-level UART fixture; any assumption that a
deselected chip retains state or that released pads repair an external
peripheral (`docs/interfaces.md` §7; `docs/reset-recovery.md`: the ASIC does
not infer that releasing its pins fixed the peripheral state — supervised
board-level recovery owns reset/power cycle).

## 5. Reset and load procedure (REQ-008)

Contract sources: `docs/reset-recovery.md` (G1.06 reset/invalid-request/recovery
contract) and `docs/interfaces.md` §6 (sequence and service limits). All values
below are contract targets selected for qualification; none is a measured pad
or silicon behavior (no CMOS5L silicon back yet).

### 5.1 Reset assertion and release sequence

1. **Assert:** hold `rst_n=0` for **at least 200 ns and at least four rising
   clock edges, whichever is longer**, with host `H_VALID=R_READY=0`. Reset
   assertion must disable all protocol OEs without waiting for a clock;
   host ready/valid also clear (`docs/reset-recovery.md`, reset and selection
   sequence). This 200 ns/4-edge figure is a selected reset pulse target
   pending pad/reset-cell qualification — record the actually applied pulse
   width per session.
2. **Release:** deassert `rst_n` with `clk` running. Internal reset release
   synchronizes through at least two rising-edge stages; all outputs stay
   released and ready/valid low through the first two rising edges after
   external deassertion; the interface becomes EMPTY and request-ready after
   the **third** rising edge (`docs/reset-recovery.md`).
3. **First commands:** wait the specified reset-release interval, then
   `DISCOVER` (0x00), then `STATUS` (0x01); reject incompatible wire/image
   formats before loading (`docs/interfaces.md` §6 step 2).
4. **Assert reset on every initial selection/reselection or uncertain
   session** (`docs/interfaces.md` §6 step 1), because deselection powers the
   design down and loses state (§5.4).

### 5.2 Known-state posture after reset (ties to B8 and the GLS disclosure)

- **Control state is known** after the release sequence above: state
  RESET/UNSELECTED -> EMPTY on release; image-valid=0, armed=0, all
  counts/indices/reasons=0, parser empty, OE=0 asynchronously
  (`docs/reset-recovery.md` state table). Verified at RTL level by the
  control suite (6/6 PASS:
  `evidence/G6/gls-evidence-d07v2-2026-12-14/03-rtl-control/`).
- **Datapath state is NOT known.** The 129 core datapath FF bits
  (`record_data` 104, `arg` 20, `alt_row` 4, `data_unit.running` 1) are
  un-reset by design (don't-care-until-written); this is the disclosed
  gate-level T1 finding
  (`evidence/G6/gls-evidence-d07v2-2026-12-14/`; disposition
  `evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`).
  In silicon they power up at random 0/1. Validity/length metadata, not RAM
  reset contents, control all accesses (`docs/interfaces.md` §5 frame rules;
  `docs/reset-recovery.md`: reset validity/control, not every RAM word).
- **Bring-up consequence (binding for §6):** no step may assume a known
  datapath state, and no step may treat `uo_out[6:7]`/`uio` activity during
  the post-reset window (until the first host configuration overwrites the
  datapath) as meaningful. The adapter keeps `uio` tri-state and ignores
  status outputs in that window (§1 reset-posture note; §6 step a).

### 5.3 Program load via host (nibble contract)

Ordered sequence per `docs/interfaces.md` §5–§6 and `docs/reset-recovery.md`
state table (frames: request `OPCODE, LEN, PAYLOAD, CRC_LO, CRC_HI`;
response `OPCODE|0x80, LEN, STATUS, RESULT, CRC_LO, CRC_HI`; CRC-16/CCITT,
check vector `123456789` -> `0x29B1`; one request outstanding at a time):

1. `DISCOVER` (0x00, LEN=0) -> verify wire_revision=1, architecture_id,
   image_format_revision, capacities, budget fields (§6 step c). Reject
   incompatible formats; do not proceed.
2. `STATUS` (0x01) -> expect state EMPTY, no sticky host error.
3. `BEGIN_IMAGE` (0x10) with the 13-byte envelope (architecture_id,
   image_format_revision, image_length, entry_byte_offset, image_crc,
   drive_allow_mask, open_drain_mask, initial_oe_mask,
   initial_output_value). Pin-policy checks: OE/OD masks are subsets of
   drive_allow; initial values outside the allowed mask and all initial
   open-drain values are zero (`docs/interfaces.md` §5).
4. `WRITE_IMAGE` (0x11) blocks: offset `u16` + 1–16 bytes each; every offset
   must equal the next unwritten byte; each block CRC-verified and written
   atomically. Check every response OK.
5. `COMMIT` (0x12): requires exact declared byte count, image CRC match,
   supported architecture/version, valid entry boundary and pin policy ->
   state READY, image-valid set. Failure never enables execution; the
   recovery path is RECOVER/reload.
6. **Ambiguity rule:** never START after an ambiguous/lost response —
   issue STOP/RECOVER/reload instead. Host retries are not automatically
   idempotent (`docs/interfaces.md` §5).
7. `ARM_DATA` (0x20): TX count 0–16, RX capacity 0–16, TX bytes; explicitly
   discards prior RX results. Then `START` (0x21) with key `C3 3C`; RUN begins
   on acceptance of the last success-response nibble; `RUNNING` rises.

### 5.4 Loss-of-state recovery (deselection/power-down)

- Deselected designs power down and **lose state** (organizer-published, B7).
  Every session after (re)selection therefore starts at §5.1 and reloads the
  program image per §5.3. No non-volatile state is assumed anywhere in this
  plan.
- `ena` low = outputs released, session invalid (`docs/interfaces.md` §2);
  treat the design as unpowered/unknown-state whenever `ena` is low.
- In-design recovery op: `RECOVER` (0x02) releases all protocol OEs, sets
  EMPTY, clears image validity, TX arm/counts, RX count/partial flag, parser
  errors and execution reason; it does not erase RAM and deliberately
  discards unread results (`docs/interfaces.md` §5). From FAULT: inspect
  STATUS/READ_RX partial results first if wanted, then RECOVER/reset before a
  new BEGIN; never START from FAULT (`docs/reset-recovery.md` state table).
- **External devices are not auto-repaired:** emergency release is safer than
  drive-high recovery; supervised board-level recovery owns reset/power cycle
  and optional bus-clear clocks; the ASIC does not infer that releasing its
  pins fixed a peripheral's state (`docs/reset-recovery.md`). Bring-up
  wiring (§4 item 6) must therefore let the adapter reset/power-cycle the
  fixtures too.
- Link-block recovery: 65,536 consecutive rising edges without progress block
  the link (sticky `LINK_TIMEOUT`); a blocked link accepts only physical STOP
  or reset (`docs/interfaces.md` §5). An already running program is not
  stopped by host-link backpressure; it remains bounded by the execution
  watchdog / physical STOP / reset.

### 5.5 Safety paths (always available, independent of the program)

- Framed STOP (0x7F) and physical `ui_in[6]`: synchronous STOP, next-edge,
  independent of frame parsing and of the instruction engine — a stalled
  program or damaged frame cannot prevent it (`docs/interfaces.md` §0/§5;
  `docs/reset-recovery.md`).
- Run watchdog: independent, 2,000,000 cycles ≈ 100 ms at the 20 MHz nominal
  design clock (DISCOVER field; see the metadata caveat in §7).
- Asynchronous paths: `rst_n` assertion and `ena` selection masking act
  without waiting for a clock (digital contract; not a measured pad reaction
  time — `docs/reset-recovery.md`).

## 6. Bring-up sequence — smallest test first

**Order rule (acceptance item):** (a) -> (b) -> (c) -> (d) -> (e) -> (f). A
failed smallest test stops the sequence: record the failure, diagnose, and do
not skip ahead to full protocols. This plan defines the procedure only — no
step has been executed (no board/FPGA/silicon exists for this work yet).

**Instruments (common to all steps; record model, ID, firmware and settings
per session):**

- Oscilloscope or logic analyzer: channels on `clk`, `rst_n`, `ena`,
  `ui_in[0..6]`, `uo_out[0..7]` and the active fixture pins (P0–P3); trigger
  on the host handshake (`H_VALID` & `H_READY`) and on fixture edges; sample
  rate >= 10x the highest signal rate (>= 200 MS/s target for a 20 MHz-class
  host bus at 1 nibble/clock; record the actual setting). Capture raw waveforms
  and decoded traffic.
- DMM: supply rails (board + any fixture supply) before and during runs.
- Protocol decoders (UART/SPI/I2C) on the fixture pins; record decoder
  settings (baud, SPI mode/CPOL/CPHA, address phase, pull-up values fitted).
- Evidence fields per test (fill at execution time; the template below is the
  minimum):

| field | value (fill at run time) |
|---|---|
| step id + case, date/time (UTC), operator | |
| delivered-board identity/batch (as supplied) | |
| DUT image: case name, image sha256, program.json sha256 (must match the release manifest / freeze-manifest values) | |
| adapter: source identity, config id, clock source + measured frequency | |
| wiring map + photo(s); levels + pull-up values actually fitted | |
| instrument ids + settings (scope trigger/sample rate, decoder config, DMM) | |
| raw capture files + host transcript (opcodes, statuses, CRC results) | |
| measured terminal: state, execution_reason, TX/RX counts, elapsed RUN cycles (raw) | |
| ALERT/STOP/watchdog/link-timeout events observed (expect none in nominal runs) | |
| disposition (pass / fail-with-reason) + follow-up | |

Recording location: a dedicated bring-up evidence directory created at
execution time, hash-pinned like other run evidence (path assigned when the
first board session is authorized; VERIFICATION-PENDING by design — this plan
does not pre-create evidence).

### (a) Idle/reset known-state check — smallest test; no protocol pin exercised

- Setup: power + ground + adapter connected; `ena` per board selection; all
  fixture pins disconnected or safely biased (P4–P7 OE=0); no external device
  drives any pad. Apply the §5.1 reset sequence; observe with scope/LA.
- Check: during reset, all protocol OEs released (`uio_oe` inactive),
  `H_READY`/`R_VALID`/`RUNNING`/`ALERT` at contract reset values (0); after
  release, interface EMPTY and request-ready by the third rising edge.
  Disclosed-window rule (§5.2): `uo_out[6:7]` and `uio` may show undefined
  values until the first host configuration — record what is observed, do not
  treat window activity as a pass/fail datum, but DO record it (it is
  expected-undefined, not expected-clean).
- Then `DISCOVER` + `STATUS`: expect a well-framed OK response; state EMPTY;
  no sticky host error. Reject incompatible wire/image format here and stop.
- Pass criteria: reset values observed as above; DISCOVER/STATUS frames
  CRC-valid with contract field values (§6c); no ALERT after release.
- Evidence fields: template above + reset pulse width actually applied +
  first-command latency + captured DISCOVER/STATUS frames.

### (b) Single-protocol minimal test — UART TX (recommended first protocol)

- Why UART TX: it exercises exactly one bidirectional pad (P0), needs no peer
  response (a receiver or decoder suffices), and has a fixed 16-byte frame —
  the smallest observable protocol behavior in the frozen set.
- Golden program (cite this one): frozen baseline case **`uart-tx`** —
  `evidence/G4/g401-uart-2026-11-16/tools/goldens/uart_tx/` (`image.bin`
  sha256 `a86b709c74422c3c041453b736fc5d8f12a6f9ed6f2f6030c5ed8d78ad5041a5`,
  `program.json` sha256
  `22be12418cfff1210a05b34694c02494c023284f7e8ecd2a5c1131521857548d`), per the
  G4.07 freeze manifest
  `evidence/G4/g407-freeze-20261118/freeze-manifest.json`
  (`sets.baseline_loaded_programs.cases`). Reference terminal (B17 s3,
  simulation): `terminal_ticks 29113, done=1, fault=0, tx=16, rx=0,
  reason 01`.
- Procedure: load per §5.3 with that image; `ARM_DATA` TX=16 with the golden
  TX bytes; `START` key `C3 3C`; use `RUNNING` to coordinate the receiver
  (`docs/interfaces.md` §6 step 4 — external source coordination happens only
  after RUN entry); capture P0 with the UART decoder; on DONE read STATUS +
  `READ_RX` (not used for TX-only, RX count must be 0).
- Instruments/settings: decoder baud/parity/stop per the golden program's
  configured format (read from `program.json` at run time; do not assume);
  weak pull-up on P0 per fixture config (§4 item 3).
- Pass criteria: decoded byte stream equals the golden TX bytes exactly;
  STATUS terminal `done=1, fault=0, tx=16, rx=0`; elapsed RUN cycles recorded
  raw against the 29113 reference (see §6c for the comparison caveat).
- Evidence fields: template above + decoded stream + per-bit waveform of at
  least one full frame.

### (c) Budget/STAT readback

- `STATUS` (0x01) payload is 17 bytes including STATUS
  (`docs/interfaces.md` §5): `[1] state; [2] flags (bit0 image-valid, bit1
  tx-armed, bit2 sticky-host-error, bit3 partial-RX); [3] execution_reason;
  [4] sticky_host_error; [5:6] committed/loading image length; [7:8] accepted
  image bytes; [9] initialized_TX_count; [10] consumed_TX_count; [11]
  armed_RX_capacity; [12] initialized_RX_count; [13:16] elapsed_RUN_cycles`.
- Read back after (b) and after each later step: verify counters match what
  was armed/consumed, flags match the terminal state, and
  `elapsed_RUN_cycles` is recorded raw.
- Budget cross-check against DISCOVER fields (`docs/interfaces.md` §5
  DISCOVER payload): `run_watchdog_cycles=2000000` (~100 ms at the 20 MHz
  nominal design clock), `short_wait_timeout_cycles=22000`,
  `host_gap_timeout_cycles=65536` (~3.2768 ms nominal).
- **Comparison caveat (carried from the archived plan):** the 29113-class
  reference terminals are simulation values; silicon comparison tolerances are
  NOT defined in repo evidence and must be decided with the owner at bring-up
  time. Record raw elapsed cycles; do not declare pass/fail on cycle counts
  until a tolerance is agreed. VERIFICATION-PENDING by design.
- **Metadata caveat:** the DISCOVER `nominal_clock_hz` field is a hard-coded
  design-reference literal, not a measurement — and the shipped literal is
  20,041,728 Hz, not the 20,000,000 the contract text states
  (`evidence/G5/g503-cdc-2026-11-21/discover-clock-field/capability-field-audit-2026-12-09.md`).
  Never derive a cycle-to-time conversion or any speed claim from this field
  (§7).
- Evidence fields: full STATUS frame hex per readback + derived field table.

### (d) STOP/START switching

- Two STOP paths to exercise separately during RUN: framed STOP (0x7F) and
  physical `ui_in[6]`. Both are synchronous, independent of the instruction
  engine (§5.5). During RUN only DISCOVER/STATUS/framed STOP are legal; other
  commands return BUSY_RUN without mutating state (`docs/interfaces.md` §5).
- Check after STOP: state STOPPED; protocol OEs released; `RUNNING` low;
  terminal reason recorded (framed STOP reason per contract; the emergency
  stop reason code is `0x02` in the C128 operation contract —
  `docs/operation-config-contract-v1.0-draft.md` §2; record the actually
  observed reason byte rather than assuming).
- Re-run: `RECOVER` -> EMPTY, then `ARM_DATA`/`START` again with the same
  image (ARM_DATA explicitly discards prior RX results —
  `docs/interfaces.md` §5). Also exercise image switching: `BEGIN_IMAGE` is
  only legal while stopped.
- Instruments/settings: scope on `ui_in[6]` + `uo_out[6]` (RUNNING) + P0;
  measure STOP-to-OE-release latency (record raw; contract gives no measured
  pad reaction time — `docs/reset-recovery.md`).
- Pass criteria: both STOP paths return to STOPPED with OEs released; re-run
  reproduces the (b) terminal; no pin drives after STOP.
- Evidence fields: template above + STOP-edge waveforms + both terminal
  STATUS frames.

### (e) Full protocol suite — 15 frozen baseline cases

- Cases (freeze manifest `sets.baseline_loaded_programs`): `uart-tx`,
  `uart-rx`; `spi-m0`..`spi-m3`; I2C `w100`, `w400`, `r100`, `r400`,
  `repeated-start`, `stretch-ok`, `stretch-timeout`, `ack`, `nack`. Several
  cases share image bytes but have distinct peer/environment/terminal
  expectations — they are not 15 unique binaries (freeze-manifest
  description).
- One fixture at a time (§4 item 4): rewire pulls/peers between UART, SPI and
  I2C groups; reserved pins stay disconnected/safely biased. Record the
  wiring map and fitted pull-up values per case.
- Per-case references: each case's frozen `image.bin`/`program.json` hashes
  and `reference_terminal_B17_s3` values are in
  `evidence/G4/g407-freeze-20261118/freeze-manifest.json`; the 45 program/
  scenario/image files were re-checked present in-repo 2026-12-14 (release
  manifest `artifact_sets.G_programs.frozen_reference`).
- Instruments/settings: SPI decoder with the per-case mode (CPOL/CPHA from
  the case program); I2C decoder with recorded pull-up values and observed
  rise times (I2C limits used in this project — 1 ms/50 ms/1.1 ms/100 ms —
  are project restrictions, not standard maxima: `docs/reset-recovery.md`);
  switching between workloads follows the freeze manifest's one-active-
  instance switching envelopes (`sets.baseline_loaded_programs.
  switching_matrix_envelopes_g404_b17`).
- Pass criteria: per case, terminal `done/fault/tx/rx/reason` recorded raw vs
  the B17 reference (tolerance decision pending per §6c); decoded bus
  activity matches the case scenario.
- Evidence fields: template above per case + per-case capture bundle.

### (f) Watchdog/deadline behavior — board-level CASE-3-style near-deadline STOP test

- Scenario: a bounded program steered to approach the 2,000,000-cycle run
  watchdog deadline (~100 ms at the 20 MHz nominal clock), with STOP asserted
  near the deadline edge, plus a natural-deadline expiry run (reason for
  watchdog expiry per contract). Pre-register expected terminal values BEFORE
  the run, like the gate-level run card did
  (`evidence/tracking/g607-case3-gls-runcard-2026-12-14/runcard.md`).
- **Gate-level status, stated honestly (do not overstate in any report):**
  - The authorized gate-level CASE-3 attempt is adjudicated
    **INCONCLUSIVE / not exercised**: the first scored run aborted on a harness
    LEN assertion before the collision edge, which spent the one-attempt grant
    (adjudication D-20261215-case3-verdict-adjudication, recorded in
    `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`;
    addendum in `evidence/tracking/g607-case3-gls-runcard-2026-12-14/verdicts.md`).
  - A later **outside-grant** diagnostic (run6) observed the collision behavior
    on the mapped netlist under functional zero-delay GLS, with overflow
    INFERRED from a preregistered named-state proxy rather than directly
    observed; it is corroborating evidence only — **no signoff**.
  - The gate-level T1 reset-contract FAIL (129 un-reset datapath bits,
    §5.2) and the T2–T6 HOLD remain on record. Official competition guidance
    treats gate-level simulation as strongly recommended, not a pass
    requirement (organizer-published, B9).
  - Consequence for this step: the board test is the FIRST exercised
    near-deadline observation on real hardware for this design; it must be
    treated as exploratory safety-path validation with pre-registered
    expectations, not as confirmation of a prior pass.
- Instruments/settings: scope/LA on `uo_out[6]` (RUNNING), fixture pin, and
  the host bus; long-duration capture covering the full ~100 ms window
  (record depth/sample rate so the whole window is covered at adequate
  resolution); watchdog budget cross-checked from DISCOVER (§6c).
- Pass criteria (proposed, to be pre-registered): STOP near deadline yields
  STOPPED with OEs released and a consistent terminal reason; natural expiry
  ends the run within the watchdog bound with the contract reason; no pin
  remains driven; no X/undefined behavior propagates to observable outputs
  after terminal state.
- Evidence fields: template above + pre-registration record + full-window
  capture + terminal STATUS frames.

## 7. Speed-claim qualification (REQ-020)

Rule: **no external-speed claim beyond the evidence that exists.** The
evidence inventory below is the complete boundary; anything outside it is
VERIFICATION-PENDING or an estimate and must be labeled as such.

### 7.1 What evidence exists (internal, signoff-domain)

- STA at 3 corners with 0 violations: setup and hold WNS = 0 across
  `nom_fast_1p32V_m40C`, `nom_typ_1p20V_25C`, `nom_slow_1p08V_125C`; worst
  setup slack at the slow corner is **+4.3313 ns**
  (`timing__setup__ws__corner:nom_slow_1p08V_125C` = 4.331316;
  `evidence/G6/g6-d07v2-run-20261213/reports/metrics.json`). This is internal
  signoff margin on the mapped design at the design clock — it is **not** a
  maximum operating frequency, says nothing about pad or board timing, and
  must not be converted into an external rate claim.
- KLayout DRC 0 errors; LVS unique match (same run evidence directory).

### 7.2 What evidence does NOT exist (external, silicon-domain)

- **No CMOS5L silicon has been measured** — none exists yet. Every pad,
  board-level or end-to-end timing number is therefore an estimate or
  VERIFICATION-PENDING.
- Organizer-published **ESTIMATES**: pad/mux round trip ~10 ns and maximum
  output ~66 MHz. These are the organizers' estimates for the platform, not
  measurements of this design and not measurements of any CMOS5L silicon.
  They may be cited only as "organizer estimate."
- Pad electrical characteristics (thresholds, drive, loading, tolerance) are
  unqualified in repo evidence (§3) — no speed claim may assume them.

### 7.3 Board clock vs design nominal clock

- Organizer-published: the demo board's RP2350-generated clock runs fine at
  60 MHz for Tiny Tapeout designs generally, and there is **no clock
  frequency target for this design** (B1/B2). Board capability at 60 MHz is
  not a claim that this design runs at 60 MHz.
- The design's exploration point is a 20 MHz nominal clock (DISCOVER
  `nominal_clock_hz` design-reference field; adapter clock source per §4).
  "Operates at the board clock" may only be stated after a measured board
  run (§6) with instrument settings recorded.

### 7.4 The `nominal_clock_hz` metadata caveat (do not use it for claims)

The DISCOVER `nominal_clock_hz` field is a **hard-coded RTL literal**, not a
measurement or a tuned parameter. The capability-field audit records that the
shipped literal is **20,041,728 Hz**, not the 20,000,000 Hz stated in the
contract text (+2,086.4 ppm), on both the frozen baseline and the current
candidate; no host-side tool in the repository validates the field or uses it
for timing
(`evidence/G5/g503-cdc-2026-11-21/discover-clock-field/capability-field-audit-2026-12-09.md`).
It is a design reference field. Cycle-to-time conversions in this plan use
"20 MHz nominal" as a labeled approximation only, never as a precision
basis.

### 7.5 Claim language boundary (REQ-020 operational rule)

- **Allowed now (evidence-backed):** "the design passed signoff STA at three
  corners with zero violations (worst slow-corner setup slack +4.33 ns,
  metrics path above)"; "the design targets a 20 MHz nominal clock"; "the
  organizer estimates ~10 ns pad round trip / ~66 MHz max output for the
  platform (estimate, not measured)."
- **Allowed only after measured board runs (§6):** any statement of the form
  "the design ran at frequency X on the board," with instrument settings,
  board identity and captures recorded.
- **Never:** presenting ~10 ns / ~66 MHz as measured; deriving a frequency
  from the STA slack number; using the DISCOVER clock field as timing
  evidence; quoting simulation throughput as silicon speed; claiming any
  external rate before silicon exists.

## 8. Publication scrub flags (before any public reuse of this document)

Approach: follow the release review packet's allowlist + license/provenance/
privacy-scan process (G7.02 draft:
`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/g702-draft.md`,
including its privacy-scan checklist). Flags for THIS document:

| # | flag | sections affected | action before public release |
|---|---|---|---|
| S1 | internal working labels (REQ-0xx, gate IDs, decision IDs, "adjudication"/"disposition" jargon) | header, §1, §6f, §7 | remove or restate in plain public wording; keep the facts, drop the internal labels |
| S2 | internal-process references inside cited decision records (delegated-session adjudications, coordinator routing) | §6f, §5.2 | cite only the decision ID + the technical fact; never quote the process narrative; verify the cited tracking file is on the public allowlist or describe the fact without citing it |
| S3 | "release NOT approved — human release review pending" and lineage status | header table | re-check at release time; the lineage/status will have moved — update, do not copy the pending state into a public doc |
| S4 | `docs/work-log.md` live-recheck mentions | §1 | replace with a date-only note ("organizer pages re-checked 2026-12-15") or drop; the work log is an internal journal |
| S5 | VERIFICATION-PENDING markers (board pin numbers §2; pad electricals §3; pull-up BOM §4/§6e; silicon cycle tolerances §6c; evidence dir §6) | §2–§6 | resolve each against the delivered board/evidence before publication, or keep an explicit "unverified" statement — never silently delete the marker |
| S6 | evidence directories cited here must be on the public release allowlist | all | check every cited path against the G7.02/G7.03 release tree before the repo goes public; drop or re-point citations to files that stay private |
| S7 | absolute local paths | §6b source check | this document already cites repo-relative paths only (the freeze manifest itself stores absolute paths — cite the manifest, not its internal paths); re-scan before release |
| S8 | Notion links/IDs, emails, operator aliases, session/agent IDs | all | none present in this document as written — keep it that way; the privacy scan must confirm zero hits |
| S9 | this section itself | §8 | internal-only; remove §8 from any public variant |

## 9. Assumptions and non-claims

- **Paper only.** No board, FPGA or silicon was accessed to produce this
  document; no bring-up step was performed; no measurement was taken. This is
  a plan, not silicon evidence.
- **No fabrication or delivery date is promised or assumed;** no claim that
  the entry will be selected; hardware exists for this plan only if the entry
  is selected and hardware is supplied.
- **No gate/status/decision was changed** by this document.
- Estimates are labeled `ESTIMATE`; unverifiable items are labeled
  `VERIFICATION-PENDING` with the reason; organizer-published facts are
  labeled as such; nothing else in this document is a measurement.
- Open verification items, consolidated: board logical-to-physical pin
  mapping (§2); delivered board revision/voltages (§3); pad electrical
  tolerance (§3); I2C/UART/SPI pull-up BOM values (§4, §6e); silicon cycle-count
  comparison tolerances (§6c); bring-up evidence directory path (§6).

*End of draft — G7.04 board interfaces and silicon bring-up plan
(2026-12-15). DRAFT-FOR-REVIEW; not for publication without the §8 scrub.*
