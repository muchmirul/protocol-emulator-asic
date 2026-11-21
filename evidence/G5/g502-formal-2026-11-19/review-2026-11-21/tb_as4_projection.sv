`timescale 1ns/1ps
// Race-free projection of the sweep2 as4 witness onto three clock edges.
// A synchronous clear is added to establish known execution state in Icarus.
// Model edge semantics (clk2fflogic): real DUT edges = model steps t where
// clk_t=1 && clk_{t-1}=0, committing the previous step's inputs.
// clk=[1,0,1,0,1,1,1,0,1,1] -> edges at t=2,4,8 committing input_1, input_3, input_7.
module tb;
  reg clk = 0, clear_execution=0, stop=0, begin_load=0, image_we=0, seal=0,
      tx_we=0, arm=0, start=0, rx_re=0;
  reg [7:0] image_address=0, image_data=0, tx_data=0, initial_value=0, initial_oe=0,
            drive_allow=0, open_drain=0, observed_pins=0;
  reg [3:0] tx_address=0, rx_read_address=0;
  reg [4:0] arm_tx_count=0, arm_rx_capacity=0;
  reg [3:0] entry_row=0;
  wire [7:0] pin_value, pin_oe, reason, rx_read_data;
  wire running, done, fault, rx_read_valid, reject_now, fire;
  g2_c128 dut (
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
    .consumed_tx(), .rx_count(), .run_ticks(),
    .reject_now(reject_now), .fire(fire)
  );
  // wrapper shadow registers (as in properties_fml.sv)
  reg w_clear, w_stop;
  always @(posedge clk) begin
    w_clear <= clear_execution;
    w_stop  <= stop;
  end
  wire stop_safe = (!running && ((reason == 8'h03) || done || fault));
  initial begin
    clear_execution=1;
    @(negedge clk);
    // edge 1: input_1 (all zeros)
    clear_execution=0; stop=0; begin_load=0; seal=0; tx_we=0; arm=0; start=0;
    image_address=0; image_data=0; tx_address=0; tx_data=0;
    arm_tx_count=0; arm_rx_capacity=0; entry_row=0; rx_re=0;
    @(negedge clk);
    // edge 2: input_3
    clear_execution=0; stop=0; begin_load=1; seal=1; tx_we=1; arm=0; start=1;
    image_address=8'hFF; image_data=0; tx_address=4'd4; tx_data=0;
    arm_tx_count=5'd11; arm_rx_capacity=0; entry_row=4'd15; rx_re=1;
    @(negedge clk);
    // edge 3: input_7 (coincident clear + stop)
    clear_execution=1; stop=1; begin_load=0; seal=0; tx_we=1; arm=1; start=0;
    image_address=8'hFF; image_data=0; tx_address=0; tx_data=0;
    arm_tx_count=5'd30; arm_rx_capacity=0; entry_row=4'd2; rx_re=1;
    @(posedge clk);
    #1;
    $display("PROJECTED_FRAME8 running=%b reason=%02x done=%b fault=%b w_stop=%b w_clear=%b",
             running, reason, done, fault, w_stop, w_clear);
    $display("stop_safe=%b", stop_safe);
    $display("as4_v1.0  = %b  (0 = VIOLATED, reproduces cex)", (!w_stop || stop_safe));
    $display("as4_v1.1  = %b  (1 = HOLDS, fix validated)", (!(w_stop && !w_clear) || stop_safe));
    if ({running, done, fault, reason, w_stop, w_clear, stop_safe} !==
        {1'b0, 1'b0, 1'b0, 8'h00, 1'b1, 1'b1, 1'b0})
      $fatal(1, "Unexpected stop/clear outputs");
    $display("PASS: coincident clear+stop follows clear priority");
    $finish;
  end
  always #5 clk = ~clk;
endmodule
