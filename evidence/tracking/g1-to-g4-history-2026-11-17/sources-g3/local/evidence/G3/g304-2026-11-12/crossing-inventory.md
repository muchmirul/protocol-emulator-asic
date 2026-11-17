# G3.04 — Clock-domain / asynchronous crossing inventory (C128 core + nibble host)

WP: G3.04 — "asynchronous paths and synchronization latency documented."
DUT under inventory: `g2_c128 #(.IMAGE_BYTES(256))` + `g2_ac_scalar_decode` +
`g2_ac_serial_payload` + `g2_ac_pins` + `g2_record_fetch` (frozen copies in
`evidence/G3/g304-2026-11-12/common/dut/`, SHA-256 in manifest.sha256;
provenance: work repo `examples/g2-connected-model/`, candidate-C, commit 33d7a99
per G3.01).

## 1. Verdict

**The C128 core has no true asynchronous paths and no internal clock-domain
crossings.** It is a single 50 ns (20 MHz) clock-domain design: every
sequential statement is clocked by the one `clk` input, there is no
asynchronous reset in the core (clear is a synchronous control input), and
there are no synchronizer/debouncer/multi-bit-coherency constructs. All
crossings are at the external boundary and are owned by the integration
level:

| # | path | source -> destination | crossing? | synchronization mechanism | latency (ticks, 20 MHz) | evidence |
|---|---|---|---|---|---|---|
| 1 | `observed_pins` (uio pad -> core condition/gate/shift logic) | external pad (arbitrary device) -> core, combinational | **yes** (external pad -> clk domain); core side is 0 stages | G1.01 qualified conditioner at the integration level: 2-stage FF synchronizer + registered 3-consecutive-sample acceptance (do NOT sync nibble bits independently — interfaces.md section 3); the core contract assumes already-conditioned input | core: 0 stages (combinational use); TB stand-in: 1 clk (50 ns) sample stage; G1.01 conditioner: 2 clk + hold, inside the 750.02 ns / 800 ns project / 900 ns normative data-response budget | grep section 2 (comb use sites); TB `gen_tb.py` (`always @(posedge clk) observed_pins<=raw_pins`); G3.04 cases `t05-wait-n0-poll`, `g01-gate-bound-ok` (pin events land exactly 1 posedge after the TB force, i.e. 50 ns after the pad change in the stand-in model) |
| 2 | `clear_execution` / reset (G1.06) | external async rst_n -> core | **yes** (async level -> clk domain) | G2.05 adapter samples rst_n synchronously (single `if(!rst_n)` stage inside the clk block); G1.06 requires 2-stage deassert + outputs held released through the first two edges after release (G3.02 GAP-3) | adapter: 1 clk stage now; G1.06 target: 2 clk + 2-edge release hold | G3.02 reset analysis (GAP-2/GAP-3); G3.04 case `p01-reset-released` (core-side effect: after a synchronous clear all 8 pins released, no policy residue, pullup reads High); `p09-rerun-noresidue` (clear + reconfigure + re-run) |
| 3 | `ena` (platform selection, G1.03) | external level -> core/adapter | **yes** (async level) | **Not implemented** in the G2.05 adapter (input tied off, lint workaround). Required fix (G3.02 GAP-5): combinational OE mask on uio_oe (`uio_oe &= ena`) + session invalidation of the host state machine on deassert | n/a (gap); after fix: 0 clk (combinational mask) + 1 host-frame invalidation | G3.02 GAP-5; G3.04 prep doc section 4 |
| 4 | host nibble path (G1.03: `ui_in[0:4]`, H_VALID/H_READY, `uo_out[0:5]`, R_VALID/R_READY, STOP) | nibble host -> core | **no** (same domain by contract) | Synchronous request/response handshake, one nibble per clock, on rising edges (interfaces.md section 3: "A local synchronous adapter ... supplies clk, request data, H_VALID, R_READY, and STOP. Do not place independent synchronizers on individual nibble bits ... Any USB/other-clock crossing belongs in the adapter.") | per-frame response budgets (interfaces.md section 4): first response-valid within **16 cycles** for discovery/status/begin/arm/read/recover/start/stop and ordinary responses (256/512-cycle class budgets for long frames); one request outstanding, H_READY rises no earlier than the cycle after the final request nibble | G3.03 host-protocol WP (frame-level runs); G3.04 host-path cases exercise the same-domain command handshake (every case: clear -> begin_load -> image_we -> [tx_we] -> seal -> arm -> start, each sampled 1 clk after the TB pulse) |
| 5 | host data/command strobes (G2.05 fixture: image_we/tx_we/seal/arm/start/stop/rx_re) | host -> core | **no** (same domain; the fixture's dedicated byte path, not the G1.03 nibble path) | Level + posedge sample; exactly one command per cycle (command_count vetoes multi-command cycles, both in the core `host_illegal` and the fetch unit `reject_now`) | 1 clk per command (TB pulses negedge->negedge; DUT samples the following posedge) | every G3.04 case (all 40 load via the host interface — no backdoor memory init, G3 rule); `run_case.py` command sequencer |
| 6 | serial protocol path (shift register, UART bit period, I2C open-drain) | core -> uio pad / uio pad -> core | **no** (in-domain shift/registered logic) | Shift/registered within clk; UART bit period = 174 ticks (50 ns clock); I2C SCL=uio0/SDA=uio1 open-drain with external pullup | UART: 174 clk/bit (8700-ish baud class at 20 MHz); I2C: bit time set by peer SCL (peer ACK/CAP captured in G3.01 f1/f3 peer cases) | G3.01 f1/f3 serial cases (peer `i2c100` behavioral slave); G3.04 `b06/b07/b12/b13` (shift/nbit/collect in-domain mechanics) |
| 7 | `rx_read` (G1.03 READ_RX, off-RUN only) | host -> core | **no** (same domain) | Level + posedge sample; `rx_read_valid = !running && rx_re && addr < rx_count`; returns complete bytes only, nondestructive | 2 clk (TB read pulse) | G3.04 `b13-rx-read-after-fault` (byte 0x5A readable after FAULT 0x18, nondestructive off-RUN read) |

## 2. RTL evidence (grep over the frozen DUT, `common/dut/`)

Complete list of sequential blocks in the 5 DUT files — **every one is
`posedge clk` of the single clock input; no `negedge`, no async-reset
sensitivity, no second clock**:

```
g2_ac_pins.sv:103          always @(posedge clk) begin
g2_ac_scalar_decode.sv     (3x always @* — combinational decode only)
g2_ac_serial_payload.sv:91 always @(posedge clk) begin
g2_c128.sv:367             always @(posedge clk) begin
g2_record_fetch.sv:95      always_ff @(posedge clk) begin
```

Combinational blocks (`always @*`): g2_ac_pins.sv:36,
g2_ac_scalar_decode.sv:60/124/149, g2_ac_serial_payload.sv:40,
g2_c128.sv:201/221/345 — all pure combinational logic on the single domain.

- `grep -nE "negedge" common/dut/*.sv` -> **no matches** in the DUT
  (negedge appears only in the testbench, which is outside the DUT).
- `grep -niE "asynchron|synchroniz|debounce|2ff|two.stage" common/dut/*.sv`
  -> **no matches** (no synchronizers, debouncers, or 2-stage FF chains in
  the core).
- Each module declares exactly one clock: `input wire clk` /
  `input logic clk` (g2_c128.sv:4, g2_ac_pins.sv:3,
  g2_ac_serial_payload.sv:4, g2_record_fetch.sv:10; the decode module has
  none — purely combinational).
- `observed_pins` enters the core **combinationally** (no internal sync
  stage): g2_c128.sv:110/113 (condition decode), 124 (shift source),
  144/145 (phase gate), 164 (decode port). The G2.05 adapter passes
  uio_in[3:0] straight through (0 stages) per the G3.04 prep doc section 4.
  Consequence: the G1.01 qualified conditioner (2-stage + 3-consecutive
  sample acceptance) must live at the integration level, outside this
  frozen core; the core contract assumes conditioned `observed_pins`.
- Clear/reset: `clear_execution` is a **synchronous** control input in the
  core (sampled in the `posedge clk` block, g2_c128.sv:367 ff., and the
  fetch unit's `clear_control`, g2_record_fetch.sv:95 ff.); the core has no
  async reset at all. Async rst_n handling (2-stage release, G1.06) is an
  adapter/integration obligation (G3.02 GAP-3), not core logic.

## 3. Measured latencies (this WP's harness, 20 MHz / 50 ns tick)

- **Pad -> core observation (path 1)**: 1 clk (50 ns) in the TB stand-in
  sample stage. Pinned by `t05-wait-n0-poll`: pin forced at TB t=45
  (negedge), WAIT condition first true at Now=47, success at 47, done at
  66 (exact-tick verdict). The core itself adds 0 stages.
- **Host command -> DUT action (paths 4/5)**: 1 clk per command (command
  High across one negedge->negedge window, sampled at the following
  posedge). Pinned by every case's load sequence and by `p02/p03`
  (initial config visible from run_ticks=0, i.e. applied on the same posedge
  that sets running — atomic RUN entry).
- **G1.01 conditioner budget** (integration level, not in this frozen core):
  2 clk stages + 3-consecutive-sample acceptance; the G1.01 workload report
  (docs/workloads.md) checks the full data-response path at 750.02 ns,
  within the 800 ns project / 900 ns normative budget.
- **G1.03 host handshake**: same domain; first response-valid within 16
  cycles for the standard command set (interfaces.md section 4) — frame- verification is G3.03 scope.

## 4. Gaps carried (cross-refs)

- GAP-1 (G3.02): asynchronous OE release on RESET/UNSELECTED — adapter.
- GAP-2 (G3.02): physical reset does not clear the core — adapter.
- GAP-3 (G3.02): reset-release sequencing (2-stage + 2-edge hold) —
  adapter/integration.
- GAP-5 (G3.04 prep doc): `ena` not implemented in the G2.05 adapter —
  OE mask + session invalidation required at integration.
- Conditioner placement: **integration wrapper** (the core contract assumes
  conditioned observed_pins; placing it in the adapter is the G1.01
  recommendation). Decision: keep the frozen core unmodified; the
  conditioner is an integration-level deliverable, documented here as the
  G3.04 "synchronization latency documented" baseline.

## 5. Close-out re-verification (2026-11-13, G3.04 close-out worker)

Independent re-run of the evidence greps over the frozen `common/dut/`
after the harness revert (dut/ byte-verified identical to
`evidence/G3/g301-2026-11-10/common/dut/`, which is git-HEAD identical):

```
$ grep -nE "always" common/dut/*.sv
common/dut/g2_ac_pins.sv:36:    always @* begin
common/dut/g2_ac_pins.sv:103:    always @(posedge clk) begin
common/dut/g2_ac_scalar_decode.sv:60:    always @* begin
common/dut/g2_ac_scalar_decode.sv:124:    always @* begin
common/dut/g2_ac_scalar_decode.sv:149:    always @* begin
common/dut/g2_ac_serial_payload.sv:40:    always @* begin
common/dut/g2_ac_serial_payload.sv:91:    always @(posedge clk) begin
common/dut/g2_c128.sv:201: always @* begin
common/dut/g2_c128.sv:221: always @* begin
common/dut/g2_c128.sv:345: always @* begin
common/dut/g2_c128.sv:367: always @(posedge clk) begin
common/dut/g2_record_fetch.sv:95:    always_ff @(posedge clk) begin

$ grep -nE "negedge" common/dut/*.sv            -> no matches (exit 1)
$ grep -niE "asynchron|synchroniz|debounce|2ff|two.stage" common/dut/*.sv
                                                    -> no matches (exit 1)
$ grep -nE "input.*(clk|clock)" common/dut/*.sv
common/dut/g2_ac_pins.sv:3:    input wire clk, clear, run_start, cancel, running, action_accept, global_veto,
common/dut/g2_ac_serial_payload.sv:4:    input  logic clk, clear, run_start, cancel,
common/dut/g2_c128.sv:4: input wire clk, clear_execution, stop,
common/dut/g2_record_fetch.sv:10:    input  logic clk,
$ grep -c "posedge clk" common/dut/*.sv
common/dut/g2_ac_pins.sv:1
common/dut/g2_ac_scalar_decode.sv:0
common/dut/g2_ac_serial_payload.sv:1
common/dut/g2_c128.sv:1
common/dut/g2_record_fetch.sv:1
$ grep -niE "rst|reset" common/dut/*.sv
(only comments: g2_c128.sv:2, g2_record_fetch.sv:1, g2_record_fetch.sv:48)
```

**Verdict: none, verified.** The C128 core (5 frozen modules) is a single
50 ns clock-domain design: 5 sequential blocks, all `posedge clk` on the
single `clk` input; 7 combinational `always @*` blocks; no `negedge`, no
async-reset sensitivity list, no second clock, no synchronizer/debouncer
constructs, and no reset port at all (clear is a synchronous control
input). All crossings are external-boundary / integration-level (paths 1-3
of the table above); the G1.03 nibble host handshake (path 4) is the only
host-side interface and is same-domain by contract (interfaces.md section
3: "Any USB/other-clock crossing belongs in the adapter.").
