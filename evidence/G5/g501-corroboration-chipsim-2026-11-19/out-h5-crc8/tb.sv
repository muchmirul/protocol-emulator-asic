// auto-generated G4.04 protocol-switching TB for h5-crc8
`timescale 1ns/1ps
module tb;
 reg clk=0; always #25 clk=~clk;
 reg rst_n=0;
 reg ena=1;
 reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;
 wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];
 wire alert=uo[7];
 wire [7:0] pin_value, pin_oe;   // DUT outputs - never assigned procedurally
 reg [7:0] peer_val=8'h00, peer_oe=8'h00;
 reg [7:0] pin_od_mode=8'h00;   // per-pin: 1 = open-drain pad, 0 = push-pull
 reg [7:0] observed_pins_g=8'h00;   // posedge-sampled pad observation
 wire running, done, fault; wire [7:0] reason;
 wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;
 wire [7:0] raw_pins;
 genvar g;
 generate for(g=0; g<8; g=g+1) begin: plines
  assign raw_pins[g] = pin_od_mode[g]
    ? (((pin_oe[g] && !pin_value[g]) || (peer_oe[g] && !peer_val[g])) ? 1'b0 : 1'b1)
    : (((pin_oe[g] && peer_oe[g]) ? 1'bx : (pin_oe[g] ? pin_value[g] : (peer_oe[g] ? peer_val[g] : 1'b1))));
 end endgenerate
 always @(posedge clk) observed_pins_g<=raw_pins;
 g303_nibble_host #(.IMAGE_BYTES(256)) dut(
  .clk(clk), .rst_n(rst_n), .ena(ena),
  .ui_in({1'b0, hstop, rready, hvalid, hnib}),
  .uo_out(uo), .pin_value(pin_value), .pin_oe(pin_oe), .observed_pins(observed_pins_g),
  .running(running), .done(done), .fault(fault), .reason(reason),
  .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks));
 integer f, b, t, wt, bg, rflag, k, bi, pwait, corr_fh;
 reg [7:0] byt;
 reg [223:0] fr;
 reg [7:0] rb0, rb1, rb2, byt2, byt3;
 reg [7:0] resb [0:23];
 reg [247:0] crcvec;
 reg [15:0] rcrc, blim;
 function [15:0] crc16f; input [247:0] data; input [4:0] nb; integer i, bb; reg [15:0] cc; begin
  cc=16'hFFFF; for(i=0;i<nb;i=i+1) for(bb=7;bb>=0;bb=bb-1) cc=(cc[15]^data[8*i+bb])?(cc<<1)^16'h1021:(cc<<1); crc16f=cc; end endfunction
 task send_nib(input [3:0] n); integer gg; begin
  gg=0; while(!hready) begin @(negedge clk); gg=gg+1; if(gg>200000) $fatal(1,"send_nib: no hready"); end
  hnib=n; hvalid=1;
  @(posedge clk); hvalid=0;
 end endtask
 reg [7:0] rbyte_out;
 task recv_byte; integer gg; reg [3:0] lo, hi; begin
  gg=0; @(negedge clk);
  while(!rvalid) begin @(negedge clk); gg=gg+1; if(gg>600000) $fatal(1,"recv: no rvalid"); end
  lo=rnib; rready=1'b1; @(posedge clk); rready=1'b0;
  gg=0; @(negedge clk);
  while(!rvalid) begin @(negedge clk); gg=gg+1; if(gg>600000) $fatal(1,"recv: no rvalid2"); end
  hi=rnib; rready=1'b1; @(posedge clk); rready=1'b0;
  rbyte_out={hi,lo};
 end endtask
 always @(negedge clk) begin
  if(running) begin if(!rflag) begin rflag=1; $fwrite(corr_fh, "RUNSTART tick=%0d\n", $time/50); $display("RUNSTART tick=%0d", $time/50); end end
  else rflag=0;
 end
 reg [223:0] fdata [0:11];
 initial begin
  corr_fh = $fopen("native.log");
  fdata[0]=224'h00000f1d000000000000000000000000000000000000000000000000;
  fdata[1]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[2]=224'h100d28c10100010000d60301000101089e0000000000000000000000;
  fdata[3]=224'h100d28c10100010000d603010001010b9e0000000000000000000000;
  fdata[4]=224'h100d28c10100010000d603010001010d9e0000000000000000000000;
  fdata[5]=224'h100d28c10100010000d60301000101019e0000000000000000000000;
  fdata[6]=224'h100d28c10100010000d60301000101199e0000000000000000000000;
  fdata[7]=224'h100d28c10100010000d60301000101299e0000000000000000000000;
  fdata[8]=224'h100d28c10100010000d60301000101499e0000000000000000000000;
  fdata[9]=224'h100d28c10100010000d60301000101899e0000000000000000000000;
  fdata[10]=224'h02006d7b000000000000000000000000000000000000000000000000;
  fdata[11]=224'h01003e2e000000000000000000000000000000000000000000000000;
 end
 reg [5:0] fcnt [0:11];
 initial begin
  fcnt[0]=4;
  fcnt[1]=4;
  fcnt[2]=17;
  fcnt[3]=17;
  fcnt[4]=17;
  fcnt[5]=17;
  fcnt[6]=17;
  fcnt[7]=17;
  fcnt[8]=17;
  fcnt[9]=17;
  fcnt[10]=4;
  fcnt[11]=4;
 end
 initial begin
  $dumpfile("trace.vcd"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.pin_od_mode, tb.rst_n, tb.ena);
  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);
  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;
  // pin_value/pin_oe are DUT outputs - never assigned procedurally (iverilog quirk)
  peer_oe=8'h00; peer_val=8'h00;
  begin : fr0
   b=0; while(b<fcnt[0]) begin
    fr=fdata[0] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 0 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 0 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 0 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 0 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr1
   b=0; while(b<fcnt[1]) begin
    fr=fdata[1] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 1 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 1 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 1 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 1 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr2
   b=0; while(b<fcnt[2]) begin
    fr=fdata[2] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 2 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 2 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 2 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 2 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr3
   b=0; while(b<fcnt[3]) begin
    fr=fdata[3] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 3 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 3 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 3 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 3 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr4
   b=0; while(b<fcnt[4]) begin
    fr=fdata[4] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 4 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 4 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 4 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 4 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr5
   b=0; while(b<fcnt[5]) begin
    fr=fdata[5] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 5 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 5 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 5 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 5 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr6
   b=0; while(b<fcnt[6]) begin
    fr=fdata[6] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 6 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 6 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 6 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 6 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr7
   b=0; while(b<fcnt[7]) begin
    fr=fdata[7] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 7 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 7 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 7 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 7 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr8
   b=0; while(b<fcnt[8]) begin
    fr=fdata[8] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 8 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 8 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 8 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 8 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr9
   b=0; while(b<fcnt[9]) begin
    fr=fdata[9] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 9 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 9 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 9 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 9 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr10
   b=0; while(b<fcnt[10]) begin
    fr=fdata[10] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 10 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 10 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 10 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 10 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr11
   b=0; while(b<fcnt[11]) begin
    fr=fdata[11] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $fwrite(corr_fh, "BUDGET 11 cyc=%0d lim=%0d ok=%b\n", bg, blim, (bg<=blim));
   $display("BUDGET 11 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $fwrite(corr_fh, "FRAME 11 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b\n", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("FRAME 11 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $fwrite(corr_fh, "RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h\n", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  @(negedge clk);
  $fclose(corr_fh);
  $finish;
 end
endmodule
