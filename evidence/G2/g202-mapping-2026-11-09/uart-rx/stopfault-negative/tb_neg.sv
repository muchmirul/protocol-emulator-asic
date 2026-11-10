`timescale 1ns/1ps
// G2.02 A32 UART RX mapping testbench. Nominal 50 ns clock (20 MHz).
// Baseline pin contract (G1.02): UART RX = uio1 (pin 1). DUT pin1 is
// input-only (oe=0, no route, pull-up idle); a behavioral peer drives
// UART 115200 8N1 frames (174 ticks/bit) on the posedge grid. Host
// protocol: begin_load -> image_we[104] -> seal -> arm -> start. Passive:
// logs FIRE events and a TERMINAL line; reads back rx_mem after done.
module top;
 parameter integer IMAGE_BYTES=256;
 parameter integer IMAGE_LEN=104;
 parameter integer RXCOUNT=16;
 parameter integer PEER_START=300;
 parameter integer BIT=174;
 reg clk=0;
 always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=0,arm_rx_capacity=16;
 reg [5:0] entry_row=0;
 reg [7:0] initial_value=8'h01,initial_oe=8'h00,drive_allow=8'h01,open_drain=8'h00;
 reg [7:0] observed_pins;
 reg [7:0] peer_value=8'h00,peer_oe=8'h00;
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
 integer i,k;
 string image_path,vcd_path;
 reg [7:0] expected[0:15];
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_path)) $fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) $fatal(1,"VCD required");
  $readmemh(image_path,image,0,IMAGE_LEN-1);
  $dumpfile(vcd_path);$dumpvars(0,top);$dumpvars(0,top.dut.data);
  expected[0]=8'h00;expected[1]=8'hff;expected[2]=8'ha5;expected[3]=8'h5a;
  expected[4]=8'h0f;expected[5]=8'hf0;expected[6]=8'h81;expected[7]=8'h7e;
  expected[8]=8'h3c;expected[9]=8'hc3;expected[10]=8'h55;expected[11]=8'haa;
  expected[12]=8'h01;expected[13]=8'hfe;expected[14]=8'h2d;expected[15]=8'hd2;
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;
  for(i=0;i<IMAGE_LEN;i=i+1) begin
   image_we=1;image_address=i;image_data=image[i];
   @(negedge clk);
  end
  image_we=0;
  seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  repeat(40000) @(negedge clk);
  if(!done&&!fault) $fatal(2,"timeout: done=%b fault=%b reason=%h run_ticks=%0d",done,fault,reason,run_ticks);
  @(negedge clk);
  $display("TERMINAL done=%b fault=%b reason=%02x run_ticks=%0d consumed_tx=%0d rx_count=%0d pin_value=%h pin_oe=%h",
   done,fault,reason,run_ticks,consumed_tx,rx_count,pin_value,pin_oe);
  if(fault) $fatal(1,"fault reason=%h",reason);
  for(k=0;k<RXCOUNT;k=k+1) begin
   rx_re=1;rx_read_address=k[3:0];
   @(posedge clk);@(posedge clk);
   $display("RXREAD %0d=%02x valid=%b",k,rx_read_data,rx_read_valid);
   if(!rx_read_valid || rx_read_data!==expected[k]) $display("RXMISMATCH %0d got=%02x want=%02x",k,rx_read_data,expected[k]);
   rx_re=0;
   @(negedge clk);
  end
  $finish;
 end
 // Behavioral UART TX peer on pin1 (uio1 = baseline UART RX). Edges land on
 // the posedge (run-tick) grid: byte j: start falling @PEER_START+1740j,
 // Dj @ +174(j+1), stop @ +1566.
 initial begin
  peer_oe=8'h00;peer_value=8'h00;
  wait(running);
  @(negedge clk);
  repeat(PEER_START) @(posedge clk);  // now at posedge PEER_START
  for(k=0;k<RXCOUNT;k=k+1) begin
   peer_oe[1]=1'b1;
   peer_value[1]=1'b0;                 // start falling edge (this posedge)
   repeat(BIT) @(posedge clk);
   for(i=0;i<8;i=i+1) begin
    peer_value[1]=expected[k][i];       // D0..D7 (bit i of byte k)
    repeat(BIT) @(posedge clk);
   end
   if(k==5) peer_value[1]=1'b0;        // NEGATIVE TEST: corrupt stop bit of byte 5
   else     peer_value[1]=1'b1;        // stop
   repeat(BIT) @(posedge clk);
  end
  peer_oe[1]=1'b0;
 end
 always @(negedge clk) begin
  if(fire)
   $display("FIRE now=%0d row=%0d op=%x",run_ticks+1,pc_row(),dut.held_record[31:27]);
 end
 function automatic integer pc_row();
  pc_row=dut.pc[7:2];
 endfunction
endmodule
