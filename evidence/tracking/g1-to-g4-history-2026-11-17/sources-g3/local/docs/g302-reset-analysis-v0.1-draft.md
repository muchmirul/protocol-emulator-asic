# G3.02 — Reset and loader analysis (v0.1-draft, 2026-11-10)

Status: **draft, prepared pre-gate** (G3.02 depends on G3.01 + G1.03; the G2
gate acceptance releases G3 work). Verified this session against the RTL
(g2_c128.sv, g2_record_fetch.sv, g2_ac_pins.sv, g2_ac_serial_payload.sv,
tt_um_g2_c128_256.v) and the owner-approved G1.06 reset contract
(docs/reset-recovery.md, G1 approved 2026-10-16).

Task: G3.02 — Reset-safe storage and loader (RTL). Acceptance (Notion):
"load via external interface; length/address/entry limits; incomplete images
cannot start; reset clears validity; pin usage matches contract."

## 1. Verified: what clear_execution clears in the C128 core

`clear_execution` (synchronous, posedge clk) clears, in one cycle:

- Core execution state: running, done, fault, reason, armed,
  armed_rx_capacity, run_ticks, pc, timers E/D/L, due_valid, limit_valid,
  gate_wait_limit, wait_busy_reason, F, CMask, CValue, L0/L1, wait_count,
  wait_seen, B/O, remaining, phase, gate_seen, started, byte_step.
- Store control (g2_record_fetch.clear_control = clear_execution):
  executable_valid, loading, loaded_count, error, issued/assembled counters.
- TX/RX buffers (g2_ac_serial_payload.clear = clear_execution ||
  accepted_begin_load): both FIFOs and their counters.
- Pin state (g2_ac_pins.clear = clear_execution): gvalue=0, **goe=0 (all
  pins released)**, drive_allow=0, open_drain=0, route_pin/mode/active=0.

G1.06 mapping ("reset validity/control, not every RAM word"):

| G1.06 requirement | C128 clear_execution | status |
|---|---|---|
| image-valid cleared | executable_valid=0 | satisfied |
| lengths cleared | loaded_count=0, TX/RX counts=0 | satisfied |
| indices cleared | pc=0, counters=0 | satisfied |
| arm state cleared | armed=0 | satisfied |
| OEs released | goe=0 (all pins) | satisfied |
| not every RAM word reset | byte store array preserved (explicit store design: "Neither the array nor either data register is reset") | satisfied (matches G1.06 rationale) |

## 2. Verified: gaps against the G1.06 contract

**GAP-1 — asynchronous OE release.** G1.06: RESET/UNSELECTED requires
"OE=0 asynchronously". C128's pin clear is synchronous (posedge clk), and the
G2.05 adapter passes the core OE through unmasked (uio_oe[3:0] = po[3:0], no
rst_n term). Pins therefore hold their last driven state through reset until a
clock edge and a CLEAR command. Resolution options: (a) adapter-level
combinational OE mask (uio_oe = po & reset_released) — smallest change, and
G1.06 places the safety path in the adapter ("the adapter must assert
asynchronous reset or deassert platform selection"); (b) async clear in the
pin unit. Recommendation: (a), with the mask asserted on rst_n and held
through the reset-release sequence.

**GAP-2 — physical reset does not clear the core.** The adapter's rst_n
resets only the adapter's host-side FSM (synchronous, posedge clk, if(!rst_n)
block); it does not assert the core's clear_execution. After reset release,
the core's execution state (running/done/fault/pc/pins) persists until the
host issues CMD_CLEAR (0x01). G1.06's reset path must be complete without host
cooperation ("Hold reset; reselect then perform full reset" describes the
host's re-select flow, not a requirement on the reset path itself).
Resolution options: (a) adapter asserts clear_execution while
!reset_released (e.g., for the first N cycles after deassert) —
recommendation; (b) protocol-mandated CLEAR after reset (weaker, host-dependent).

**GAP-3 — reset-release sequencing.** G1.06: "Deassert reset with clock
running. Synchronize internal reset release through at least two rising-edge
stages. Keep all outputs released and ready/valid low through the first two
rising edges after external deassertion." The G2.05 adapter has a single-stage
synchronous reset (if(!rst_n) in one always block); no 2-stage release
synchronizer and no outputs-held-released window. Resolution: add the
2-stage synchronizer + release window in the G3.02 adapter/core integration
(the G2.05 adapter is a G2 experiment artifact, explicitly not the G1
host/safety interface).

**GAP-4 — host protocol (G1.03).** Correction (2026-11-10): G1.06's
"0x00 RESET/UNSELECTED" is a **state code** in the link-state table (state
outputs: OE=0 asynchronously, value=0, host ready/valid/run/alert=0), not a
host opcode. The normative host command set is G1.03 (interfaces.md): framed
nibbles (OPCODE, LEN, PAYLOAD, CRC16) over the dedicated ui_in/uo_out host
path, opcodes 0x00 DISCOVER .. 0x7F STOP, 16 status codes, 16/256/512-cycle
response budgets, START key C3 3C with START_PENDING, sticky host error, and
the 13-byte BEGIN_IMAGE envelope carrying architecture_id,
image_format_revision, length, entry, image CRC and the four pin-policy
masks. The G2.05 adapter (byte-strobe commands 0x01..0x0D, host control
multiplexed onto uio[4:7]) is an experiment artifact, not a G1.03 loader: the
G3.03 loader implements the full G1.03 protocol (analysis:
docs/g303-host-protocol-analysis-v0.1-draft.md). The reset-state outputs of
GAP-1/2/3 above are the hardware side of state 0x00.


**GAP-5 — ena (platform selection) not implemented in the G2.05 adapter.**
G1.03: "when low, outputs released and session invalid". The G2.05 adapter
ties the ena input off (wire _unused = &{ena,1'b0}, lint workaround). The
G3 integration RTL must add a combinational OE mask (uio_oe &= ena) and
session invalidation on ena deassert. Recorded in the G3.04 crossing-path
analysis (docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md,
section 4) as part of the async-path inventory.
## 3. Positive: load/limit acceptance items already evidenced (G2.05)

- Load via external interface: byte-serial host loader over the 24 chip pins,
  3/3 adapter simulations PASS at committed state (A32 3522 / B64 28037 /
  C128 8771 ticks; G2.05 replay 3/3 exact).
- Length/address/entry limits: image_we requires sequential addresses
  (write_legal: address == loaded_count, loading, capacity), seal requires a
  complete 16-byte record boundary (seal_legal), start entry beyond the
  committed image is start_bounds (0x14), row targets beyond the image are
  static_bounds (0x14) — verified in the RTL this session.
- Incomplete images cannot start: seal_legal requires loaded_count != 0 and a
  record boundary; start without seal/arm is start_policy_bad (0x15);
  arm requires executable_valid and matching TX counts — verified.
- Pin usage vs contract: G2.05 adapter pinout (ui[0:7] write, uo[0:7] read,
  uio[0:3] protocol, uio[4] hwr, uio[5] hrd, uio[6] rvalid, uio[7] fault) —
  the G3.02 delta is the explicit pin-usage-vs-info.yaml check (tile record
  pending owner 6x4 -> 8x4 decision).

## 4. G3.02 delta (what remains when the WP starts)

1. Reset path implementation: 2-stage release synchronizer, async OE mask
   (GAP-1), core clear assertion across reset (GAP-2), outputs held released
   through the first two edges after deassertion (GAP-3).
2. Reset test suite: rst_n during IDLE / during load / during RUN (expect core
   cleared, pins released, no execution from stale state; image array
   contents preserved but executable_valid=0); reset-release timing checks
   (outputs released through first two edges); clock-loss safety path
   (adapter async reset per G1.06 section 2 item 5).
3. Re-run the load/limit suite (section 3) on the G3.02 integration RTL.
4. Pin-usage-vs-contract check (info.yaml, post owner tile decision).
