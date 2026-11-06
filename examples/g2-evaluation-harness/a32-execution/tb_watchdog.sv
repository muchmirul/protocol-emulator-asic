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
 reg capture_enable=1;
 `include "observer_watchdog.svh"
 reg [7:0] image[0:3];
 integer i;
 integer checked_run_edges=0,accepted_actions=0;
 integer old_tick;
 reg old_running;
 string image_path,vcd_path,assert_path;
 integer assert_fd;
 initial begin
  arm_tx_count=0;arm_rx_capacity=0;
  if(!$value$plusargs("IMAGE=%s",image_path)) $fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) $fatal(1,"VCD required");
  if(!$value$plusargs("ASSERT=%s",assert_path)) $fatal(1,"ASSERT required");
  assert_fd=$fopen(assert_path,"w");
  $readmemh(image_path,image,0,3);
  $dumpfile(vcd_path);$dumpvars(0,top);
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;
  for(i=0;i<4;i=i+1) begin
   image_we=1;image_address=i;image_data=image[i];
   @(negedge clk);
  end
  image_we=0;seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  repeat(2000004) @(negedge clk);
  rx_re=1;
  for(i=0;i<16;i=i+1) begin rx_read_address=i;@(negedge clk);end
  if(checked_run_edges!=2000000||accepted_actions!=285714) $fatal(1,"watchdog count mismatch");
  if(running!==0||fault!==1||done!==0||reason!==8'h10||run_ticks!==21'd2000000)
   $fatal(1,"watchdog terminal mismatch");
  $fwrite(assert_fd,"{\"checked_run_edges\":%0d,\"accepted_NOP_actions\":%0d,\"total_positive_edges\":%0d,\"terminal_elapsed\":%0d,\"reason\":%0d,\"accelerated\":false,\"private_writes\":false}\n",checked_run_edges,accepted_actions,edge_id,run_ticks,reason);
  $fclose(assert_fd);$fclose(trace_fd);$finish;
 end
 // Fixed publicclock capturewindows only. No PC/fire/terminal polling.
 always @(negedge clk) begin
  if(edge_id==74) begin capture_enable=0;$dumpoff;end
  if(edge_id==1999989) begin capture_enable=1;$dumpon;end
 end
 always @(posedge clk) begin
  old_running=running;
  old_tick=checked_run_edges+1;
  if(old_running) begin
   if(run_ticks!==checked_run_edges||dut.now22!==old_tick)
    $fatal(1,"elapsed discontinuity before tick%0d",old_tick);
   if(stop!==0||clear_execution!==0) $fatal(1,"hidden watchdog acceleration");
   if(old_tick<2000000) begin
    if(reject_now!==0||fire!==(old_tick%7==0)) $fatal(1,"NOP/watchdog schedule tick%0d",old_tick);
    if(fire) accepted_actions=accepted_actions+1;
   end else if(reject_now!==1||dut.reject_reason!==8'h10||fire!==0)
    $fatal(1,"real watchdog did not veto tick2M");
   checked_run_edges=checked_run_edges+1;
  end
  #0.001;
  if(old_running) begin
   if(run_ticks!==old_tick) $fatal(1,"elapsed commit tick%0d",old_tick);
   if(dut.shift_q!==0||dut.driven_q!==0||rx_count!==0||consumed_tx!==0)
    $fatal(1,"fabricated payload effect tick%0d",old_tick);
   if(dut.E!==0||dut.due_valid!==0||dut.limit_valid!==0)
    $fatal(1,"fabricated timer effect tick%0d",old_tick);
   if(old_tick<2000000) begin
    if(running!==1||fault!==0||done!==0||pin_value!==0||pin_oe!==1)
     $fatal(1,"early terminal/output mismatch tick%0d",old_tick);
   end else if(running!==0||fault!==1||reason!==8'h10||pin_value!==0||pin_oe!==0)
    $fatal(1,"watchdog outputrelease mismatch");
  end
 end
endmodule
