// auto-generated G4.04 protocol-switching TB for s4-invalid-requests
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
 integer f, b, t, wt, bg, rflag, k, bi, pwait;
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
  if(running) begin if(!rflag) begin rflag=1; $display("RUNSTART tick=%0d", $time/50); end end
  else rflag=0;
 end
 reg en_uart_tx=0;
 reg peerd_uart_tx=0;
 reg [223:0] fdata [0:55];
 initial begin
  fdata[0]=224'h00000f1d000000000000000000000000000000000000000000000000;
  fdata[1]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[2]=224'h100d28c10100010000d6030100010109610000000000000000000000;
  fdata[3]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[4]=224'h550045ec000000000000000000000000000000000000000000000000;
  fdata[5]=224'h11110000000000000000000000000000000000ed5f00000000000000;
  fdata[6]=224'h20020000eedd00000000000000000000000000000000000000000000;
  fdata[7]=224'h2102c33c821f00000000000000000000000000000000000000000000;
  fdata[8]=224'h02006d7b000000000000000000000000000000000000000000000000;
  fdata[9]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[10]=224'h100d28c10100010000d60301000101099e0000000000000000000000;
  fdata[11]=224'h111200000000000000000000000000a0000001016e3d000000000000;
  fdata[12]=224'h1112100000000000000000000000008400001602a4e4000000000000;
  fdata[13]=224'h1112200000000000000000000000000000c0210386e2000000000000;
  fdata[14]=224'h11123000000000000000000000000000000033047823000000000000;
  fdata[15]=224'h11124000000000000000000000000064190049057e50000000000000;
  fdata[16]=224'h111250000000000000000000000000043c005a061556000000000000;
  fdata[17]=224'h1112600000000000000000000000000000006207f527000000000000;
  fdata[18]=224'h1112700000000000000000000000000000807208cc1c000000000000;
  fdata[19]=224'h1112800030000000ae0030000000ae00000083194f63000000000000;
  fdata[20]=224'h1112900000000000000000000000000002c0910af560000000000000;
  fdata[21]=224'h1112a0000000000000000000000000000000a30b9cdf000000000000;
  fdata[22]=224'h1112b00000000000000000000000003c0400b90c08fc000000000000;
  fdata[23]=224'h1112c0000000000000000000000000048800ca0d55d1000000000000;
  fdata[24]=224'h1112d0000000000000000000000000040080260f9635000000000000;
  fdata[25]=224'h1112e0000000000000000000000000000000d00f8d39000000000000;
  fdata[26]=224'h1112f0000000000000000000000000040080ea0f7093000000000000;
  fdata[27]=224'h12001e78000000000000000000000000000000000000000000000000;
  fdata[28]=224'h2012101000ffa55a0ff0817e3cc355aa01fe2dd2bfe2000000000000;
  fdata[29]=224'h2102c33da30f00000000000000000000000000000000000000000000;
  fdata[30]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[31]=224'h02006d7b000000000000000000000000000000000000000000000000;
  fdata[32]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[33]=224'h100d28c10100010000d60301000101099e0000000000000000000000;
  fdata[34]=224'h111200000000000000000000000000a0000001016e3d000000000000;
  fdata[35]=224'h1112100000000000000000000000008400001602a4e4000000000000;
  fdata[36]=224'h1112200000000000000000000000000000c0210386e2000000000000;
  fdata[37]=224'h11123000000000000000000000000000000033047823000000000000;
  fdata[38]=224'h11124000000000000000000000000064190049057e50000000000000;
  fdata[39]=224'h111250000000000000000000000000043c005a061556000000000000;
  fdata[40]=224'h1112600000000000000000000000000000006207f527000000000000;
  fdata[41]=224'h1112700000000000000000000000000000807208cc1c000000000000;
  fdata[42]=224'h1112800030000000ae0030000000ae00000083194f63000000000000;
  fdata[43]=224'h1112900000000000000000000000000002c0910af560000000000000;
  fdata[44]=224'h1112a0000000000000000000000000000000a30b9cdf000000000000;
  fdata[45]=224'h1112b00000000000000000000000003c0400b90c08fc000000000000;
  fdata[46]=224'h1112c0000000000000000000000000048800ca0d55d1000000000000;
  fdata[47]=224'h1112d0000000000000000000000000040080260f9635000000000000;
  fdata[48]=224'h1112e0000000000000000000000000000000d00f8d39000000000000;
  fdata[49]=224'h1112f0000000000000000000000000040080ea0f7093000000000000;
  fdata[50]=224'h12001e78000000000000000000000000000000000000000000000000;
  fdata[51]=224'h2012101000ffa55a0ff0817e3cc355aa01fe2dd2bfe2000000000000;
  fdata[52]=224'h2102c33c821f00000000000000000000000000000000000000000000;
  fdata[53]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[54]=224'h7f006805000000000000000000000000000000000000000000000000;
  fdata[55]=224'h01003e2e000000000000000000000000000000000000000000000000;
 end
 reg [5:0] fcnt [0:55];
 initial begin
  fcnt[0]=4;
  fcnt[1]=4;
  fcnt[2]=17;
  fcnt[3]=4;
  fcnt[4]=4;
  fcnt[5]=21;
  fcnt[6]=6;
  fcnt[7]=6;
  fcnt[8]=4;
  fcnt[9]=4;
  fcnt[10]=17;
  fcnt[11]=22;
  fcnt[12]=22;
  fcnt[13]=22;
  fcnt[14]=22;
  fcnt[15]=22;
  fcnt[16]=22;
  fcnt[17]=22;
  fcnt[18]=22;
  fcnt[19]=22;
  fcnt[20]=22;
  fcnt[21]=22;
  fcnt[22]=22;
  fcnt[23]=22;
  fcnt[24]=22;
  fcnt[25]=22;
  fcnt[26]=22;
  fcnt[27]=4;
  fcnt[28]=22;
  fcnt[29]=6;
  fcnt[30]=4;
  fcnt[31]=4;
  fcnt[32]=4;
  fcnt[33]=17;
  fcnt[34]=22;
  fcnt[35]=22;
  fcnt[36]=22;
  fcnt[37]=22;
  fcnt[38]=22;
  fcnt[39]=22;
  fcnt[40]=22;
  fcnt[41]=22;
  fcnt[42]=22;
  fcnt[43]=22;
  fcnt[44]=22;
  fcnt[45]=22;
  fcnt[46]=22;
  fcnt[47]=22;
  fcnt[48]=22;
  fcnt[49]=22;
  fcnt[50]=4;
  fcnt[51]=22;
  fcnt[52]=6;
  fcnt[53]=4;
  fcnt[54]=4;
  fcnt[55]=4;
 end
 initial begin
  $dumpfile("/home/dev/protocol-emulator-asic-qwen/evidence/G4/g404-switching-2026-11-17/out/s4-invalid-requests/trace.vcd"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.pin_od_mode, tb.rst_n, tb.ena);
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
   $display("FRAME 0 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   $display("FRAME 1 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   $display("FRAME 2 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  @(negedge clk);
  $display("PIN p_badcrc oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);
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
   $display("FRAME 3 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   $display("FRAME 4 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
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
   $display("FRAME 5 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   $display("FRAME 6 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   $display("FRAME 7 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  @(negedge clk);
  $display("PIN p_ooo oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);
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
   $display("FRAME 8 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  @(negedge clk);
  $display("PIN p_recover oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);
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
   $display("FRAME 9 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   $display("FRAME 10 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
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
   $display("FRAME 11 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr12
   b=0; while(b<fcnt[12]) begin
    fr=fdata[12] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 12 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 12 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr13
   b=0; while(b<fcnt[13]) begin
    fr=fdata[13] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 13 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 13 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr14
   b=0; while(b<fcnt[14]) begin
    fr=fdata[14] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 14 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 14 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr15
   b=0; while(b<fcnt[15]) begin
    fr=fdata[15] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 15 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 15 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr16
   b=0; while(b<fcnt[16]) begin
    fr=fdata[16] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 16 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 16 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr17
   b=0; while(b<fcnt[17]) begin
    fr=fdata[17] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 17 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 17 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr18
   b=0; while(b<fcnt[18]) begin
    fr=fdata[18] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 18 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 18 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr19
   b=0; while(b<fcnt[19]) begin
    fr=fdata[19] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 19 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 19 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr20
   b=0; while(b<fcnt[20]) begin
    fr=fdata[20] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 20 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 20 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr21
   b=0; while(b<fcnt[21]) begin
    fr=fdata[21] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 21 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 21 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr22
   b=0; while(b<fcnt[22]) begin
    fr=fdata[22] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 22 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 22 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr23
   b=0; while(b<fcnt[23]) begin
    fr=fdata[23] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 23 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 23 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr24
   b=0; while(b<fcnt[24]) begin
    fr=fdata[24] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 24 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 24 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr25
   b=0; while(b<fcnt[25]) begin
    fr=fdata[25] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 25 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 25 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr26
   b=0; while(b<fcnt[26]) begin
    fr=fdata[26] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 26 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 26 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr27
   b=0; while(b<fcnt[27]) begin
    fr=fdata[27] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=512;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 27 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 27 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr28
   b=0; while(b<fcnt[28]) begin
    fr=fdata[28] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 28 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 28 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr29
   b=0; while(b<fcnt[29]) begin
    fr=fdata[29] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 29 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 29 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr30
   b=0; while(b<fcnt[30]) begin
    fr=fdata[30] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 30 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 30 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr31
   b=0; while(b<fcnt[31]) begin
    fr=fdata[31] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 31 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 31 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr32
   b=0; while(b<fcnt[32]) begin
    fr=fdata[32] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 32 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 32 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr33
   b=0; while(b<fcnt[33]) begin
    fr=fdata[33] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 33 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 33 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr34
   b=0; while(b<fcnt[34]) begin
    fr=fdata[34] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 34 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 34 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr35
   b=0; while(b<fcnt[35]) begin
    fr=fdata[35] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 35 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 35 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr36
   b=0; while(b<fcnt[36]) begin
    fr=fdata[36] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 36 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 36 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr37
   b=0; while(b<fcnt[37]) begin
    fr=fdata[37] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 37 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 37 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr38
   b=0; while(b<fcnt[38]) begin
    fr=fdata[38] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 38 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 38 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr39
   b=0; while(b<fcnt[39]) begin
    fr=fdata[39] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 39 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 39 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr40
   b=0; while(b<fcnt[40]) begin
    fr=fdata[40] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 40 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 40 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr41
   b=0; while(b<fcnt[41]) begin
    fr=fdata[41] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 41 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 41 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr42
   b=0; while(b<fcnt[42]) begin
    fr=fdata[42] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 42 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 42 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr43
   b=0; while(b<fcnt[43]) begin
    fr=fdata[43] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 43 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 43 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr44
   b=0; while(b<fcnt[44]) begin
    fr=fdata[44] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 44 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 44 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr45
   b=0; while(b<fcnt[45]) begin
    fr=fdata[45] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 45 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 45 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr46
   b=0; while(b<fcnt[46]) begin
    fr=fdata[46] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 46 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 46 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr47
   b=0; while(b<fcnt[47]) begin
    fr=fdata[47] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 47 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 47 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr48
   b=0; while(b<fcnt[48]) begin
    fr=fdata[48] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 48 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 48 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr49
   b=0; while(b<fcnt[49]) begin
    fr=fdata[49] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 49 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 49 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr50
   b=0; while(b<fcnt[50]) begin
    fr=fdata[50] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=512;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 50 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 50 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr51
   b=0; while(b<fcnt[51]) begin
    fr=fdata[51] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 51 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 51 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  pin_od_mode=8'h00;
  en_uart_tx=1'b1;
  begin : fr52
   b=0; while(b<fcnt[52]) begin
    fr=fdata[52] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 52 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 52 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : fr53
   b=0; while(b<fcnt[53]) begin
    fr=fdata[53] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 53 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 53 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : w_run_valid
   t=0; wt=0;
   while(!((done||fault)) && wt<80000) begin
    @(negedge clk); wt=wt+1; if(running) t=t+1;
   end
   $display("WAITEND run_valid wt=%0d running=%b done=%b fault=%b ticks=%0d tx=%0d rx=%0d reason=%02x", wt, running, done, fault, run_ticks, consumed_tx, rx_count, reason);
  end
  en_uart_tx=1'b0;
  begin : fr54
   b=0; while(b<fcnt[54]) begin
    fr=fdata[54] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 54 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 54 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  @(negedge clk);
  $display("PIN p_final oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);
  begin : fr55
   b=0; while(b<fcnt[55]) begin
    fr=fdata[55] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
   bg=0; @(negedge clk);
   while(!rvalid && bg<blim+64) begin @(negedge clk); bg=bg+1; end
   $display("BUDGET 55 cyc=%0d lim=%0d ok=%b", bg, blim, (bg<=blim));
   recv_byte; rb0=rbyte_out;
   recv_byte; rb1=rbyte_out;
   recv_byte; rb2=rbyte_out;
   for(b=0;b<24;b=b+1) resb[b]=8'h00;
   for(b=0;b<rb1;b=b+1) begin recv_byte; resb[b]=rbyte_out; end
   recv_byte; byt2=rbyte_out;
   recv_byte; byt3=rbyte_out;
   crcvec = {32'h0, resb[22],resb[21],resb[20],resb[19],resb[18],resb[17],resb[16],resb[15],resb[14],resb[13],resb[12],resb[11],resb[10],resb[9],resb[8],resb[7],resb[6],resb[5],resb[4],resb[3],resb[2],resb[1],resb[0], rb2, rb1, rb0};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 55 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  pwait=0; while(peerd_uart_tx !== 1'b1 && pwait<60000) begin @(negedge clk); pwait=pwait+1; end
  @(negedge clk);
  $finish;
 end
 initial begin : tx_capture_uart_tx
   localparam int BIT=174; localparam int MAXW=0;
   integer kk, bii, fw; reg [7:0] sr; reg stopv; integer fecnt; reg dc;
   fecnt=0; dc=0;
   while(en_uart_tx !== 1'b1) @(negedge clk);   // enable gate (other-protocol runs)
   for(kk=0;kk<16 && !dc;kk=kk+1) begin
    while(raw_pins[0] !== 1'b1) @(posedge clk);  // wait for defined pad
    while(raw_pins[0]) @(posedge clk);           // falling edge = start
    @(negedge clk);              // S+0.5
    repeat(241) @(negedge clk);  // S+241.5 = data0 center
    for(bii=0;bii<8;bii=bii+1) begin
     sr[7-bii]=raw_pins[0];
     repeat(BIT) @(negedge clk);
    end
    repeat(126) @(negedge clk);  // S+1759.5 = stop
    stopv=raw_pins[0];
    $display("CAP uart_tx=%0d sr=%02x stop=%b", kk, sr, stopv);
    if(!stopv) fecnt=fecnt+1;
   end
   $display("UARTDONE uart_tx count=%0d fe=%0d", kk, fecnt);
   $display("PEERDONE uart_tx");
   peerd_uart_tx=1'b1;
 end
endmodule
