// Diagnostic derivative: only the core capacity is changed.
// G5.02 cover-reachability variant: the 8 vacuity covers are plain 1-bit
// outputs (engine cover mode). This yosys build drops cover cells in
// write_btor; asserting them instead is semantically wrong (a cex means the
// expression is FALSE, not reachable) — hence outputs + reachability query.
// G5.02 formal property wrapper — B17 DUT (g2_c128, C128 v0 experimental C branch).
// Target properties per docs/verification-plan.md §"Formal targets (REQ-022 Should)":
//   P-VALID: execute implies committed valid image
//   P-BOUNDS: program/data/RX/TX indices stay within declared lengths
//   P-OE:    safe reset/fault mask and I2C never-drive-high
//   P-STATE: legal transitions / priority
//   P-STOP:  abort/watchdog reaches safe state within stated cycle bound
//
// Method note: multi-cycle properties use one-cycle shadow registers and are
// written as plain boolean assertions (this yosys build parses the bare-boolean
// SVA subset only: no |->, no clocking, no $past). Implications A |-> B are
// encoded as (!A || B); the shadow register supplies the previous-cycle
// antecedent. Checked at the global clock (design is fully synchronous). ALL DUT inputs are FREE (unconstrained)
// in the model — no assumptions on host behavior.
//
// White-box port extension (G5.02, 2026-11-20): the local yosys 0.33 frontend
// does not resolve hierarchical references (dut.<sig>) at all — it silently
// creates undriven 1-bit artifact wires (verified by minimal repro in
// white-box-checkpoint/repro/), so a property reading a dut.<sig> net can see a free
// input. Instead, dut_fml/g2_c128.sv is an instrumented copy of the frozen
// g2_c128 with the 13 internal signals exposed as read-only output ports
// (port hoisting only). The directed rtl-identity/tb_identity2.sv test compares
// original (36-port) and extended (49-port) DUTs. It observed zero mismatches
// across the 13 original outputs and 13 internal taps in a load/run lifecycle.
// This is simulation corroboration, not formal equivalence. The wrapper
// below connects the 13 extended ports explicitly;
// no hierarchical references remain.
module g2_c128_fml (
  input clk, clear_execution, stop, begin_load, image_we, seal, tx_we, arm, start,
  input [7:0] image_address, image_data,
  input [3:0] tx_address,
  input [7:0] tx_data,
  input [4:0] arm_tx_count, arm_rx_capacity,
  input [3:0] entry_row,
  input [7:0] initial_value, initial_oe, drive_allow, open_drain, observed_pins,
  input rx_re,
  input [3:0] rx_read_address,
  output [7:0] rx_read_data, output rx_read_valid,
  output [7:0] pin_value, pin_oe,
  output running, done, fault,
  output [7:0] reason,
  output [4:0] consumed_tx, rx_count,
  output [20:0] run_ticks,
  output reject_now, fire,
  // G5.02 cover-reachability outputs (cex-on-assert semantics are NOT used;
  // these are plain 1-bit predicates reached by the engine's cover mode):
  output cv_valid_o, cv_bounds_o, cv_oe_o, cv_state_o,
  output cv_state2_o, cv_state3_o, cv_stop_o, cv_watch_o
);
  g2_c128 #(.IMAGE_BYTES(256)) dut (
    .clk(clk), .clear_execution(clear_execution), .stop(stop),
    .begin_load(begin_load), .image_we(image_we),
    .image_address(image_address), .image_data(image_data),
    .seal(seal), .tx_we(tx_we), .tx_address(tx_address), .tx_data(tx_data),
    .arm(arm), .arm_tx_count(arm_tx_count), .arm_rx_capacity(arm_rx_capacity),
    .start(start), .entry_row(entry_row),
    .initial_value(initial_value), .initial_oe(initial_oe),
    .drive_allow(drive_allow), .open_drain(open_drain), .observed_pins(observed_pins),
    .rx_re(rx_re), .rx_read_address(rx_read_address),
    .rx_read_data(rx_read_data), .rx_read_valid(rx_read_valid),
    .pin_value(pin_value), .pin_oe(pin_oe),
    .running(running), .done(done), .fault(fault), .reason(reason),
    .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks),
    .reject_now(reject_now), .fire(fire),
    // G5.02 white-box extensions (see header): explicit port connections,
    // replacing the hierarchical references this yosys build cannot resolve.
    .executable_valid(executable_valid),
    .loaded_count(loaded_count),
    .pc(pc),
    .armed_rx_capacity(armed_rx_capacity),
    .initialized_tx_count(initialized_tx_count),
    .proposed_oe(proposed_oe),
    .proposed_value(proposed_value),
    .od_q(od_q),
    .allow_q(allow_q),
    .goe(goe),
    .op(op),
    .start_accept(start_accept),
    .end_intent(end_intent)
  );

  // ---- internal DUT signals (read-only; driven by explicit extended-port
  // connections above — the yosys build cannot resolve hierarchical refs) ----
  wire            executable_valid;
  wire [8:0]      loaded_count;
  wire [7:0]      pc;
  wire [4:0]      armed_rx_capacity;
  wire [4:0]      initialized_tx_count;
  wire [7:0]      proposed_oe;
  wire [7:0]      proposed_value;
  wire [7:0]      od_q;              // committed open-drain mask
  wire [7:0]      allow_q;           // committed drive-allow mask
  wire [7:0]      goe;               // committed OE state
  wire [4:0]      op;                // current record op field
  wire            start_accept;
  wire            end_intent;

  // ---- computed invariant conditions (plain wires; SVA-subset compatibility) ----
  wire pc_in_bounds    = (({1'b0, pc, 4'b0} + 9'd16) <= {1'b0, loaded_count, 4'b0});
  wire no_od_drive_hi  = ((proposed_oe & proposed_value & od_q) == 8'h00);
  wire no_disallow_drv = ((goe & ~allow_q) == 8'h00);
  wire cleared_safe    = ((pin_oe == 8'h00) && !running && !fault && !done && (reason == 8'h00));
  wire stop_safe       = (!running && ((reason == 8'h03) || done || fault));
  wire stop_nodrive    = (!running && (pin_oe == 8'h00));
  wire not_running     = (!running);
  wire tick_in_bounds  = ({1'b0, run_ticks} < 22'd1999999);
  wire tick_long_run   = ({1'b0, run_ticks} > 22'd1000);

  // ---- one-cycle shadow registers ----
  reg w_clear, w_stop, w_reject, w_running, w_startacc, w_fault, w_done, w_endint, w_endop;
  always @(posedge clk) begin
    w_clear   <= clear_execution;
    w_stop    <= stop;
    w_reject  <= reject_now;
    w_running <= running;
    w_startacc<= start_accept;
    w_fault   <= fault;
    w_done    <= done;
    w_endint  <= end_intent;
    w_endop   <= (fire && (op == 5'h15));
  end

  // ================= P-VALID =================
  av1: assert property (!running || executable_valid);
  av2: assert property (!start_accept || executable_valid);
  av3: assert property (!running || (loaded_count != 9'd0));

  // ================= P-BOUNDS =================
  ab1: assert property (consumed_tx <= initialized_tx_count);
  ab2: assert property (rx_count <= armed_rx_capacity);
  ab3: assert property (initialized_tx_count <= 5'd16);
  ab4: assert property (armed_rx_capacity <= 5'd16);
  ab5: assert property (!running || pc_in_bounds);

  // ================= P-OE =================
  // ao1: never request a drive-HIGH on an open-drain (I2C-style) pin while running
  ao1: assert property (!running || no_od_drive_hi);
  // ao2: never drive a pin that is not drive-allowed
  ao2: assert property (!running || no_disallow_drv);
  // ao3: after clear, no drive and no latched execution state
  ao3: assert property (!w_clear || cleared_safe);

  // ================= P-STATE =================
  // as1: running is entered only via an accepted start
  as1: assert property (!running || w_running || w_startacc);
  // as2: fault is set only by a reject
  as2: assert property (!fault || w_fault || w_reject);
  // as3: done is set only by an end (end-intent or END op fire)
  as3: assert property (!done || w_done || w_endint || w_endop);
  // as4: stop priority — after a stop, execution is off and reason is STOPPED(3)
  //      unless a terminal done/fault state was already present (stop leaves it)
  as4: assert property (!w_stop || stop_safe);
  // as5: reset wins over everything
  as5: assert property (!w_clear || cleared_safe);

  // ================= P-STOP =================
  // sp1: a stop reaches a safe (no-execution, no-drive) state within 1 cycle
  sp1: assert property (!w_stop || stop_nodrive);
  // sp2: a reject reaches a non-running state within 1 cycle
  sp2: assert property (!w_reject || not_running);
  // sp3: watchdog — while running the tick counter never reaches the 2M bound
  //      (at Now >= 2000000 the DUT self-rejects with reason 0x10, ending the run)
  sp3: assert property (!running || tick_in_bounds);

  // ================= vacuity covers (as reachable outputs) =================
  assign cv_valid_o  = start_accept;
  assign cv_bounds_o = (running && (consumed_tx != 0) && (rx_count != 0));
  assign cv_oe_o     = (running && (goe != 8'h00) && (od_q != 8'h00));
  assign cv_state_o  = fault;
  assign cv_state2_o = done;
  assign cv_state3_o = (stop && running);
  assign cv_stop_o   = (reject_now && running);
  assign cv_watch_o  = (running && tick_long_run);
endmodule
