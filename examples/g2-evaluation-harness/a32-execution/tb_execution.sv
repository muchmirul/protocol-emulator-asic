`timescale 1ns/1ps
module top;
 parameter integer IMAGE_BYTES=128;
 reg clk=0;
 always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=1,arm_rx_capacity=1;
 reg [5:0] entry_row=0;
 reg [7:0] initial_value=0,initial_oe=1,drive_allow=1,open_drain=0;
 reg [7:0] observed_pins;
 reg [7:0] peer_value=0,peer_oe=0;
 wire [7:0] pin_value,pin_oe,rx_read_data;
 wire running,done,fault,rx_read_valid,reject_now,fire;
 wire [7:0] reason;
 wire [4:0] consumed_tx,rx_count;
 wire [20:0] run_ticks;
 tri [7:0] raw_pins;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: lines
  pullup(raw_pins[g]);
  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  assign raw_pins[g]=peer_oe[g]?peer_value[g]:1'bz;
 end endgenerate
 always @(posedge clk) observed_pins<=raw_pins;
 g2_a32 #(.IMAGE_BYTES(IMAGE_BYTES)) dut(.*);
 `include "observer_initial79.svh"
 reg [7:0] image[0:255];
 integer i;
 string image_path,vcd_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_path)) $fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) $fatal(1,"VCD required");
  $readmemh(image_path,image,0,23);
  $dumpfile(vcd_path);$dumpvars(0,top);
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;
  for(i=0;i<24;i=i+1) begin
   image_we=1;image_address=i;image_data=image[i];
   @(negedge clk);
  end
  image_we=0;tx_we=1;tx_address=0;tx_data=8'ha6;
  @(negedge clk);tx_we=0;seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  repeat(46) @(negedge clk);
  rx_re=1;
  for(i=0;i<16;i=i+1) begin
   rx_read_address=i;
   @(negedge clk);
  end
  if(!done||fault||running||reason!==8'h01||run_ticks!==42||consumed_tx!==1||rx_count!==0)
   $fatal(1,"smoke terminal mismatch ticks=%0d reason=%h",run_ticks,reason);
  if(dut.shift_q!==8'h4d||dut.driven_q!==1'b1||pin_value!==0||pin_oe!==0)
   $fatal(1,"smoke old endpoint/release mismatch");
  $display("A32 scalar-smoke native selfchecks PASS edges=%0d",edge_id);
  $fclose(trace_fd);$finish;
 end
endmodule
