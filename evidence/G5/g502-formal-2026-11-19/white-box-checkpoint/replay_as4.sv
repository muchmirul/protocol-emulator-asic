`timescale 1ns/1ps
module replay_as4;
  reg clk = 0;
  reg clear_execution, stop, begin_load, image_we, seal, tx_we, arm, start, rx_re;
  reg [7:0] image_address, image_data, tx_data, initial_value, initial_oe, drive_allow, open_drain, observed_pins;
  reg [3:0] tx_address, entry_row, rx_read_address;
  reg [4:0] arm_tx_count, arm_rx_capacity;
  wire [7:0] rx_read_data, pin_value, pin_oe, reason;
  wire rx_read_valid, running, done, fault, reject_now, fire;
  wire [4:0] consumed_tx, rx_count;
  wire [20:0] run_ticks;
  g2_c128 dut (
    .clk(clk), .clear_execution(clear_execution), .stop(stop),
    .begin_load(begin_load), .image_we(image_we), .image_address(image_address),
    .image_data(image_data), .seal(seal), .tx_we(tx_we), .tx_address(tx_address),
    .tx_data(tx_data), .arm(arm), .arm_tx_count(arm_tx_count),
    .arm_rx_capacity(arm_rx_capacity), .start(start), .entry_row(entry_row),
    .initial_value(initial_value), .initial_oe(initial_oe), .drive_allow(drive_allow),
    .open_drain(open_drain), .observed_pins(observed_pins), .rx_re(rx_re),
    .rx_read_address(rx_read_address), .rx_read_data(rx_read_data),
    .rx_read_valid(rx_read_valid), .pin_value(pin_value), .pin_oe(pin_oe),
    .running(running), .done(done), .fault(fault), .reason(reason),
    .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks),
    .reject_now(reject_now), .fire(fire)
  );
  wire start_accept = dut.start_accept;
  wire executable_valid = dut.executable_valid;
  always #5 clk = ~clk;
  initial begin
    // frame 0 inputs (cex): begin_load=1 clear_execution=1 stop=1 tx_address=15
    clear_execution=1; stop=1; begin_load=1; image_we=0; seal=0; tx_we=0;
    arm=0; start=0; rx_re=0;
    image_address=0; image_data=0; tx_data=0; initial_value=0; initial_oe=0;
    drive_allow=0; open_drain=0; observed_pins=0;
    tx_address=4'd15; entry_row=0; rx_read_address=0; arm_tx_count=0; arm_rx_capacity=0;
    @(negedge clk);
    // frame 1 inputs (cex): begin_load=1, rest 0
    begin_load=1; clear_execution=0; stop=0;
    @(posedge clk);
    #1;
    $display("FRAME1 running=%b reason=%h done=%b fault=%b reject_now=%b fire=%b", running, reason, done, fault, reject_now, fire);
    $display("stop_safe=%b (expected VIOLATED: 0)", (!running) && (reason==8'h03 || done || fault));
    $display("start_accept=%b executable_valid=%b", start_accept, executable_valid);
    $finish;
  end
endmodule
