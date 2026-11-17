# G3.04 — Pin, timer, buffer and crossing-path analysis (v0.1-draft, 2026-11-10)

Status: **draft, prepared pre-gate** (G3.04 depends on G3.01; the G2 gate
acceptance releases G3 work). Verified this session against the RTL
(g2_c128.sv, g2_ac_pins.sv, g2_ac_serial_payload.sv, g2_record_fetch.sv,
tt_um_g2_c128_256.v), the G1.03 host contract (interfaces.md), G1.06
(reset-recovery.md), and the G1.01 observation-conditioning search report.

Task: G3.04 — Implement pin, timer, buffer and crossing paths. Acceptance
(Notion): "reset and fault pin states checked; timer boundaries and buffer
empty/full behavior match specification; asynchronous paths and synchronization
latency documented."

## 1. Verified: pin state contract (reset / fault / run)

From g2_ac_pins.sv (full read this session):

- **Reset (clear)**: gvalue=0, goe=0, drive_allow=0, open_drain=0,
  route_pin/mode/active=0 — pins released, no policy residue.
- **RUN entry (run_start)**: gvalue<=start_value, goe<=start_oe,
  drive_allow<=start_allow, open_drain<=start_od, route cleared — initial
  config applied **atomically on RUN entry** (G1.03 requirement). Pre-RUN
  policy check: (start_od|start_oe|start_value) & ~start_allow != 0 or
  start_value & start_od != 0 -> raw_policy (0x15) before any side effect.
- **RUN**: pins = gvalue/goe with route override (mode 1 push: value=driven;
  mode 2 open-drain: value=0, oe=goe&&!driven). Runtime policy veto:
  (proposed_oe & ~drive_allow) != 0 or (proposed_oe & proposed_value &
  open_drain) != 0 -> 0x15 **before the update reaches the pad** (fail
  closed). action_fire gated by !cancel && !global_veto && !raw_fault.
- **Fault / STOP (running->0)**: the core's fault terminal path sets
  running<=0 (verified: reject_now/fault blocks). Pin registers are
  **held** (not cleared — diagnostic state), but the output path is
  `requested_oe = running ? goe : 8'h00`, `requested_value = running ?
  gvalue : 8'h00` — so **all pins release when execution is not active**,
  including after fault. No further pin action can fire (action_fire gated).

G3.04 test list: reset pin state (all released, no residue); fault pin state
(released, registers held, no action fires); STOP pin state; RUN-entry atomic
config application (incl. the 0x15 pre-RUN policy rejects); runtime 0x15
veto (OE outside allow; driven-high open-drain) never reaches the pad.

## 2. Verified: timer boundaries

- run_ticks: 21 bits (max 2,097,151); watchdog 0x10 fires at Now >=
  2,000,000 — no wrap before the watchdog can fire.
- WAIT: stable_ticks = arg[19:6] (0..16383); N=0 = poll (success on first
  true tick); N>0 = success N ticks after first true; WAIT always requires a
  valid limit (else 0x13); WAIT with an active due -> 0x13; limit expiry
  (Now >= L) -> 0x11.
- due: due_valid && Now > D -> 0x13 (due expiry); row not active by
  phase_origin + due -> phase_missed 0x13.
- gate: gated phase (gate != 0) requires WCFG gate_wait_limit != 0 (else
  0x13 dynamic); gate expiry (Now >= phase_entry + gate_wait_limit) ->
  0x11/0x12.
- TABS: programmed tick <= Now or >= 2M -> 0x13.
- PHASE: duration >= 1; sample_at/drive_at within duration or 255; P0/P1
  alternate; PHASE retires at END of last phase; total phases =
  2*(repeat_minus_one+1).

G3.04 test list: boundary values at WAIT N = 0/1/16383; due/limit/gate
expiry at the exact boundary ticks (Now == D, Now == L, Now ==
phase_entry + gate_wait_limit); TABS at 2M-1 / 2M; run_ticks watchdog at
1,999,999 / 2,000,000; phase duration 1 and 255 with sample_at/drive_at at
the edges.

## 3. Verified: buffer empty/full behavior

- TX (16B): arm_tx_count 0..16 (>16 -> host reject); ARM requires
  arm_tx_count == initialized_tx_count (else host reject); shift/UART-TX on
  an empty TX -> 0x16; consumed_tx counts; begin_load clears TX (the data
  unit's clear = clear_execution || accepted_begin_load).
- RX (16B): armed_rx_capacity 0..16 (>16 -> host reject); push when full ->
  0x17; rx_pending_valid blocks LIT_LOAD (legality); READ_RX (G1.03) is
  off-RUN only, returns complete bytes, nondestructive, NO_DATA when zero
  available; partial RX never presented as complete (G1.06).
- Zero-TX/zero-RX arm is legal (pin-only workloads), not an indefinite
  stream (G1.03 ARM_DATA).

G3.04 test list: TX 0/1/16-byte arms; TX-empty shift 0x16 at the boundary;
RX 0/1/16-byte commits; RX-full 0x17 at the 16th byte; LIT_LOAD with
rx_pending_valid (0x13 family) and without; ARM count mismatches (host
reject, not a core fault).

## 4. Crossing paths and synchronization latency (the "documented" deliverable)

| path | implementation (verified) | crossing? | sync latency |
|---|---|---|---|
| observed_pins (uio -> core) | **combinational in the core** (condition decode, shift src, phase gate, static legality all use it directly; no internal sync stage); G2.05 adapter passes uio_in[3:0] straight through (0 stages) | yes (external pad -> clk domain) | core: 0 stages; integration level must provide the G1.01 qualified conditioner (2-stage synchronizer + registered 3-consecutive-sample acceptance; budget 750.02 ns <= 800 ns project / 900 ns normative, per the G1.01 search report) -> 2 clk stages + hold |
| rst_n | external async active-low; G2.05 adapter samples it synchronously (single-stage if(!rst_n) in the clk block) | yes (async -> clk) | 1 stage now; G1.06 requires 2-stage release + outputs held released through the first two edges (G3.02 GAP-3) |
| ena (platform selection) | G1.03: "when low, outputs released and session invalid". G2.05 adapter **does not implement it** (input tied off: wire _unused = &{ena,1'b0}) | yes (async level) | new GAP-5 (below) |
| host path (G1.03 nibble) | synchronous handshake H_VALID/R_READY + H_READY/R_VALID, same clk domain | no | n/a (same domain) |
| serial protocol path | shift/registered within the clk domain | no | n/a (same domain) |

**GAP-5 (new) — ena not implemented in the G2.05 adapter.** G1.03 requires
platform-selection outputs released + session invalid when ena is low. The
G2.05 adapter ties the input off (lint workaround). The G3.02/G3.04
integration RTL must add: combinational OE mask on uio_oe (uio_oe &= ena)
plus session invalidation (host state machine to EMPTY/reset on ena
deassert). Recorded here; cross-referenced from the G3.02 gap list.

## 5. G3.04 delta (what remains when the WP starts)

1. Unit test suites per sections 1-3 (pin reset/fault states; timer
   boundaries; buffer empty/full) — each entry maps to a G3.01 matrix row
   where it is operation-level, or a new unit-level test.
2. Crossing inventory document (section 4 table) baselined as the G3.04
   "synchronization latency documented" evidence, with the G1.01 conditioner
   placement decided (adapter vs integration wrapper).
3. ena handling implementation (GAP-5) + tests (deassert during IDLE / LOAD
   / RUN: outputs released, session invalid, recovery per G1.06).
4. Conditioner stage: implement or document its integration-level placement
   (the core contract assumes conditioned observed_pins).

Cross-refs: G3.01 matrix (docs/g301-operation-test-matrix-v0.1-draft.md),
G3.02 reset analysis (docs/g302-reset-analysis-v0.1-draft.md, GAP-1/2/3),
G3.03 host-protocol analysis (docs/g303-host-protocol-analysis-v0.1-draft.md).
