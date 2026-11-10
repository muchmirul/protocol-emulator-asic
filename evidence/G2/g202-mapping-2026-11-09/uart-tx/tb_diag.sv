`timescale 1ns/1ps
// G2.02 A32 UART TX mapping testbench. Nominal 50ns clock (20MHz).
// Host protocol: begin_load -> image_we[148] -> tx_we[2] -> seal -> arm -> start.
// Passive: logs FIRE events (now/row/op) and a TERMINAL line; dumps full VCD.
module top;
 parameter integer IMAGE_BYTES=256;
 parameter integer IMAGE_LEN=148;
 parameter [7:0] TX0=8'ha5, TX1=8'h5a;
 reg clk=0;
 always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=2,arm_rx_capacity=0;
 reg [5:0] entry_row=0;
 reg [7:0] initial_value=8'h01,initial_oe=8'h01,drive_allow=8'h01,open_drain=8'h00;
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
 reg [7:0] image[0:255];
 integer i;
 string image_path,vcd_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_path)) $fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) $fatal(1,"VCD required");
  $readmemh(image_path,image,0,IMAGE_LEN-1);
  $dumpfile(vcd_path);$dumpvars(0,top);
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;
  for(i=0;i<IMAGE_LEN;i=i+1) begin
   image_we=1;image_address=i;image_data=image[i];
   @(negedge clk);
  end
  image_we=0;
  tx_we=1;tx_address=0;tx_data=TX0;
  @(negedge clk);
  tx_we=1;tx_address=1;tx_data=TX1;
  @(negedge clk);tx_we=0;seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  repeat(8000) @(negedge clk);
  if(!done&&!fault) $fatal(2,"timeout: done=%b fault=%b reason=%h run_ticks=%0d",done,fault,reason,run_ticks);
  @(negedge clk);
  $display("TERMINAL done=%b fault=%b reason=%02x run_ticks=%0d consumed_tx=%0d rx_count=%0d pin_value=%h pin_oe=%h",
   done,fault,reason,run_ticks,consumed_tx,rx_count,pin_value,pin_oe);
  $fclose(32);
  $finish;
 end
 always @(negedge clk) begin
  if(fire)
   $display("FIRE now=%0d row=%0d op=%x",run_ticks+1,pc_row(),dut.held_record[31:27]);
  if(running||reject_now)
   $display("DIAG now=%0d row=%0d op=%x held=%b reject=%b rreason=%h stat_illeg=%b stat_bounds=%b due=%b L=%b nbit=%0d collect=%b shiftv=%b data_r=%h pin_r=%h",
    run_ticks+1,pc_row(),dut.held_record[31:27],dut.held_valid,reject_now,dut.reject_reason,dut.static_illegal,dut.static_bounds,dut.due_valid,dut.limit_valid,dut.nbit,dut.collect,dut.shift_valid,dut.data_reason,dut.pin_reason);
 end
 function automatic integer pc_row();
  pc_row=dut.pc[7:2];
 endfunction
endmodule
