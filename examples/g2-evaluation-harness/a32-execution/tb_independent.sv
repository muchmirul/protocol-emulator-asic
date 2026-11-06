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
 `include "observer.svh"
 reg [7:0] image[0:255],tx_image[0:15];
 reg [23:0] stimulus[0:2047];
 integer i,t,nimage,ntx,nrun,iv,io,al,od,erc,rxcap;
 string image_path,tx_path,vcd_path,stim_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_path)) $fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) $fatal(1,"VCD required");
  if(!$value$plusargs("STIM=%s",stim_path)) $fatal(1,"STIM required");
  if(!$value$plusargs("NIMAGE=%d",nimage)) $fatal(1,"NIMAGE required");
  if(!$value$plusargs("NTX=%d",ntx)) $fatal(1,"NTX required");
  if(!$value$plusargs("NRUN=%d",nrun)) $fatal(1,"NRUN required");
  if(!$value$plusargs("IV=%d",iv)) $fatal(1,"IV required");
  if(!$value$plusargs("IO=%d",io)) $fatal(1,"IO required");
  if(!$value$plusargs("ALLOW=%d",al)) $fatal(1,"ALLOW required");
  if(!$value$plusargs("OD=%d",od)) $fatal(1,"OD required");
  if(!$value$plusargs("ENTRY=%d",erc)) $fatal(1,"ENTRY required");
  if(!$value$plusargs("RXCAP=%d",rxcap)) $fatal(1,"RXCAP required");
  initial_value=iv;initial_oe=io;drive_allow=al;open_drain=od;
  entry_row=erc;arm_tx_count=ntx;arm_rx_capacity=rxcap;
  $readmemh(image_path,image,0,nimage-1);
  if(ntx) begin
   if(!$value$plusargs("TX=%s",tx_path)) $fatal(1,"TX required");
   $readmemh(tx_path,tx_image,0,ntx-1);
  end
  $readmemh(stim_path,stimulus,0,nrun+3);
  {rx_re,stop,begin_load,image_we,seal,tx_we,arm,start,peer_value,peer_oe}=stimulus[0]&24'h00ffff;
  $dumpfile(vcd_path);$dumpvars(0,top);
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;
  for(i=0;i<nimage;i=i+1) begin
   image_we=1;image_address=i;image_data=image[i];
   @(negedge clk);
  end
  image_we=0;
  for(i=0;i<ntx;i=i+1) begin
   tx_we=1;tx_address=i;tx_data=tx_image[i];
   @(negedge clk);
  end
  tx_we=0;seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  rx_read_address=0;
  for(t=0;t<nrun+4;t=t+1) begin
   {rx_re,stop,begin_load,image_we,seal,tx_we,arm,start,peer_value,peer_oe}=stimulus[t];
   @(negedge clk);
  end
  stop=0;begin_load=0;image_we=0;seal=0;tx_we=0;arm=0;start=0;rx_re=1;
  for(i=0;i<16;i=i+1) begin
   rx_read_address=i;
   @(negedge clk);
  end
  $display("A32 independent public-case native completed edges=%0d",edge_id);
  $fclose(trace_fd);$finish;
 end
endmodule
