`timescale 1ns/1ps
// Race-free core-only RX count/ARM epoch projection.
module tb;
  reg clk = 0, clear_execution=0, stop=0, begin_load=0, image_we=0, seal=0,
      tx_we=0, arm=0, start=0, rx_re=0;
  reg [7:0] image_address=0, image_data=0, tx_data=0, initial_value=0, initial_oe=0,
            drive_allow=0, open_drain=0, observed_pins=0;
  reg [3:0] tx_address=0, rx_read_address=0;
  reg [4:0] arm_tx_count=0, arm_rx_capacity=0;
  reg [3:0] entry_row=0;
  wire [7:0] pin_value, pin_oe, reason, rx_read_data;
  wire [4:0] rx_count;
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
    .consumed_tx(), .rx_count(rx_count), .run_ticks(),
    .reject_now(reject_now), .fire(fire)
  );
  task tick; begin @(posedge clk); #1; @(negedge clk); end endtask
  reg [7:0] image[0:95];
  string path;
  integer i;
  initial begin
    if(!$value$plusargs("IMAGE=%s",path)) $fatal(1,"image required");
    $readmemh(path,image);
    @(negedge clk); clear_execution=1; tick(); clear_execution=0;
    begin_load=1; tick(); begin_load=0;
    for(i=0;i<96;i=i+1) begin
      image_we=1; image_address=i; image_data=image[i]; tick();
    end
    image_we=0; seal=1; tick(); seal=0;
    arm=1; arm_rx_capacity=1; tick(); arm=0;
    start=1; tick(); start=0;
    if(!running || fault) $fatal(1,"no accepted START");
    for(i=0;i<1000 && running;i=i+1) tick();
    if(!done || fault || reason!==8'h01 || rx_count!==5'd1) $fatal(1,"no valid RX terminal");
    rx_re=1; #1;
    if(rx_read_valid!==1 || rx_read_data!==8'hff) $fatal(1,"old RX byte not valid before ARM");
    rx_re=0; arm_rx_capacity=0; arm=1; #1;
    if(reject_now!==0) $fatal(1,"re-ARM rejected");
    tick(); arm=0; rx_re=1; #1;
    $display("AFTER_ARM count=%0d next_armed_capacity=%0d latched_capacity=%0d valid=%b data=%h reject=%b",rx_count,dut.armed_rx_capacity,dut.data_unit.rx_capacity,rx_read_valid,rx_read_data,reject_now);
    if(running!==0 || fault!==0 || done!==1 || rx_count!==5'd1 || dut.armed_rx_capacity!==5'd0 || dut.data_unit.rx_capacity!==5'd1 || rx_read_valid!==1 || rx_read_data!==8'hff) $fatal(1,"wrong epoch witnesses");
    $display("Original ab2=0 after legal core re-ARM (old RX 1, next ARM cap 0)");
    $finish;
  end
  always #25 clk=~clk;
endmodule
