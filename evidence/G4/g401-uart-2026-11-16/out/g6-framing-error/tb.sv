// auto-generated G4.01 UART TB for g6-framing-error
`timescale 1ns/1ps
module tb;
 reg clk=0; always #25 clk=~clk;
 reg rst_n=0;
 reg ena=1;
 reg [3:0] hnib=0; reg hvalid=0, rready=0, hstop=0;
 wire [7:0] uo; wire hready=uo[4]; wire rvalid=uo[5]; wire [3:0] rnib=uo[3:0];
 wire alert=uo[7];
 reg [7:0] pin_value, pin_oe;
 reg [7:0] peer_val=8'h00, peer_oe=8'h00;   // external pin driver (peer)
 reg [7:0] observed_pins_g=8'h00;   // posedge-sampled pad observation (uio_in path)
 wire running, done, fault; wire [7:0] reason;
 wire [4:0] consumed_tx, rx_count; wire [20:0] run_ticks;
 wire [7:0] raw_pins;   // released pad = 1'b1 (pulled up); iverilog pullup+tri-vector bug (X) avoided
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: lines
  assign raw_pins[g] = pin_oe[g] ? pin_value[g] : (peer_oe[g] ? peer_val[g] : 1'b1);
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
 reg [183:0] dispvec;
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
reg run2_go = 1'b0;
reg peerd_fe = 1'b0;
reg peerd_rx2 = 1'b0;
 reg [223:0] fdata [0:44];
 initial begin
  fdata[0]=224'h00000f1d000000000000000000000000000000000000000000000000;
  fdata[1]=224'h100d28c101000100002413010000019eb30000000000000000000000;
  fdata[2]=224'h11120000000000000000000000000000350c09016e7b000000000000;
  fdata[3]=224'h1112100000000000000000000000008400001602a4e4000000000000;
  fdata[4]=224'h1112200000000000000000000000000004802103da35000000000000;
  fdata[5]=224'h111230000000000000000000000000889b003a049d61000000000000;
  fdata[6]=224'h11124000000057ffae00000057ffae00001043154c02000000000000;
  fdata[7]=224'h1112500000000000000000000000000802005a068d53000000000000;
  fdata[8]=224'h1112600000000000000000000000000000006407538d000000000000;
  fdata[9]=224'h1112700000000000000000000000000000007008f441000000000000;
  fdata[10]=224'h11128000000000000000000000000000048081092e9b000000000000;
  fdata[11]=224'h111290000000000000000000000000040080360f7acd000000000000;
  fdata[12]=224'h1112a0000000000000000000000000000000a00f4bca000000000000;
  fdata[13]=224'h1112b0000000000000000000000000000000b00fc73b000000000000;
  fdata[14]=224'h1112c0000000000000000000000000000000c00f21cf000000000000;
  fdata[15]=224'h1112d0000000000000000000000000000000d00fad3e000000000000;
  fdata[16]=224'h1112e0000000000000000000000000000000e00f183c000000000000;
  fdata[17]=224'h1112f0000000000000000000000000040080fa0f0390000000000000;
  fdata[18]=224'h12001e78000000000000000000000000000000000000000000000000;
  fdata[19]=224'h20020010dfcf00000000000000000000000000000000000000000000;
  fdata[20]=224'h2102c33c821f00000000000000000000000000000000000000000000;
  fdata[21]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[22]=224'h02006d7b000000000000000000000000000000000000000000000000;
  fdata[23]=224'h100d28c101000100007ad50100000194bd0000000000000000000000;
  fdata[24]=224'h111200000000000000000000000000f8ff3f0901ef01000000000000;
  fdata[25]=224'h1112100000000000000000000000008400001602a4e4000000000000;
  fdata[26]=224'h1112200000000000000000000000000004802103da35000000000000;
  fdata[27]=224'h111230000000000000000000000000889b003a049d61000000000000;
  fdata[28]=224'h11124000000057ffae00000057ffae00001043154c02000000000000;
  fdata[29]=224'h1112500000000000000000000000000802005a068d53000000000000;
  fdata[30]=224'h1112600000000000000000000000000000006407538d000000000000;
  fdata[31]=224'h1112700000000000000000000000000000007008f441000000000000;
  fdata[32]=224'h11128000000000000000000000000000048081092e9b000000000000;
  fdata[33]=224'h111290000000000000000000000000040080360f7acd000000000000;
  fdata[34]=224'h1112a0000000000000000000000000000000a00f4bca000000000000;
  fdata[35]=224'h1112b0000000000000000000000000000000b00fc73b000000000000;
  fdata[36]=224'h1112c0000000000000000000000000000000c00f21cf000000000000;
  fdata[37]=224'h1112d0000000000000000000000000000000d00fad3e000000000000;
  fdata[38]=224'h1112e0000000000000000000000000000000e00f183c000000000000;
  fdata[39]=224'h1112f0000000000000000000000000040080fa0f0390000000000000;
  fdata[40]=224'h12001e78000000000000000000000000000000000000000000000000;
  fdata[41]=224'h20020010dfcf00000000000000000000000000000000000000000000;
  fdata[42]=224'h2102c33c821f00000000000000000000000000000000000000000000;
  fdata[43]=224'h22020010b72200000000000000000000000000000000000000000000;
  fdata[44]=224'h7f006805000000000000000000000000000000000000000000000000;
 end
 reg [5:0] fcnt [0:44];
 initial begin
  fcnt[0]=4;
  fcnt[1]=17;
  fcnt[2]=22;
  fcnt[3]=22;
  fcnt[4]=22;
  fcnt[5]=22;
  fcnt[6]=22;
  fcnt[7]=22;
  fcnt[8]=22;
  fcnt[9]=22;
  fcnt[10]=22;
  fcnt[11]=22;
  fcnt[12]=22;
  fcnt[13]=22;
  fcnt[14]=22;
  fcnt[15]=22;
  fcnt[16]=22;
  fcnt[17]=22;
  fcnt[18]=4;
  fcnt[19]=6;
  fcnt[20]=6;
  fcnt[21]=4;
  fcnt[22]=4;
  fcnt[23]=17;
  fcnt[24]=22;
  fcnt[25]=22;
  fcnt[26]=22;
  fcnt[27]=22;
  fcnt[28]=22;
  fcnt[29]=22;
  fcnt[30]=22;
  fcnt[31]=22;
  fcnt[32]=22;
  fcnt[33]=22;
  fcnt[34]=22;
  fcnt[35]=22;
  fcnt[36]=22;
  fcnt[37]=22;
  fcnt[38]=22;
  fcnt[39]=22;
  fcnt[40]=4;
  fcnt[41]=6;
  fcnt[42]=6;
  fcnt[43]=6;
  fcnt[44]=4;
 end
 initial begin
  $dumpfile("/home/dev/protocol-emulator-asic-qwen/evidence/G4/g401-uart-2026-11-16/out/g6-framing-error/trace.vcd"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.running, tb.done, tb.fault, tb.reason, tb.consumed_tx, tb.rx_count, tb.rst_n, tb.ena);
  rst_n=0; repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);
  hvalid=0; rready=0; hstop=0; hnib=0; ena=1; rflag=0;
  // pin_value/pin_oe are DUT outputs — never assigned procedurally (iverilog output-to-reg quirk); default 0 is the released state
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 0 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 1 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr2
   b=0; while(b<fcnt[2]) begin
    fr=fdata[2] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 2 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr3
   b=0; while(b<fcnt[3]) begin
    fr=fdata[3] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 3 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr4
   b=0; while(b<fcnt[4]) begin
    fr=fdata[4] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 4 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 5 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr6
   b=0; while(b<fcnt[6]) begin
    fr=fdata[6] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 6 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr7
   b=0; while(b<fcnt[7]) begin
    fr=fdata[7] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 7 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr8
   b=0; while(b<fcnt[8]) begin
    fr=fdata[8] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 8 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr9
   b=0; while(b<fcnt[9]) begin
    fr=fdata[9] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 9 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr10
   b=0; while(b<fcnt[10]) begin
    fr=fdata[10] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 10 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 11 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 12 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 13 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 14 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 15 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 16 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 17 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr18
   b=0; while(b<fcnt[18]) begin
    fr=fdata[18] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=512;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 18 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr19
   b=0; while(b<fcnt[19]) begin
    fr=fdata[19] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 19 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr20
   b=0; while(b<fcnt[20]) begin
    fr=fdata[20] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 20 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : w_run1
   t=0; wt=0;
   while(!((done||fault)) && wt<230000) begin
    @(negedge clk); wt=wt+1; if(running) t=t+1;
   end
   $display("WAITEND run1 wt=%0d running=%b done=%b fault=%b ticks=%0d tx=%0d rx=%0d reason=%02x", wt, running, done, fault, run_ticks, consumed_tx, rx_count, reason);
  end
  begin : fr21
   b=0; while(b<fcnt[21]) begin
    fr=fdata[21] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 21 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr22
   b=0; while(b<fcnt[22]) begin
    fr=fdata[22] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 22 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  run2_go=1'b1;
  begin : fr23
   b=0; while(b<fcnt[23]) begin
    fr=fdata[23] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 23 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 24 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 25 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 26 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr27
   b=0; while(b<fcnt[27]) begin
    fr=fdata[27] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 27 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr28
   b=0; while(b<fcnt[28]) begin
    fr=fdata[28] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 28 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr29
   b=0; while(b<fcnt[29]) begin
    fr=fdata[29] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 29 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr30
   b=0; while(b<fcnt[30]) begin
    fr=fdata[30] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 30 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr31
   b=0; while(b<fcnt[31]) begin
    fr=fdata[31] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 31 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr32
   b=0; while(b<fcnt[32]) begin
    fr=fdata[32] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 32 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr33
   b=0; while(b<fcnt[33]) begin
    fr=fdata[33] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=256;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 33 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 34 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 35 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 36 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 37 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 38 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 39 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr40
   b=0; while(b<fcnt[40]) begin
    fr=fdata[40] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=512;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 40 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr41
   b=0; while(b<fcnt[41]) begin
    fr=fdata[41] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 41 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr42
   b=0; while(b<fcnt[42]) begin
    fr=fdata[42] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 42 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : w_run2
   t=0; wt=0;
   while(!((done||fault)) && wt<100000) begin
    @(negedge clk); wt=wt+1; if(running) t=t+1;
   end
   $display("WAITEND run2 wt=%0d running=%b done=%b fault=%b ticks=%0d tx=%0d rx=%0d reason=%02x", wt, running, done, fault, run_ticks, consumed_tx, rx_count, reason);
  end
  begin : fr43
   b=0; while(b<fcnt[43]) begin
    fr=fdata[43] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 43 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  begin : fr44
   b=0; while(b<fcnt[44]) begin
    fr=fdata[44] >> (8*(27-b));
    byt=fr[7:0];
    send_nib(byt[3:0]);
    send_nib(byt[7:4]);
    b=b+1;
   end
   blim=16;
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
   dispvec = {resb[0],resb[1],resb[2],resb[3],resb[4],resb[5],resb[6],resb[7],resb[8],resb[9],resb[10],resb[11],resb[12],resb[13],resb[14],resb[15],resb[16],resb[17],resb[18],resb[19],resb[20],resb[21],resb[22]};
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 44 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
  end
  @(negedge clk);
  $display("PIN post-done oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);
  pwait=0; while(peerd_fe !== 1'b1 && pwait<40000) begin @(negedge clk); pwait=pwait+1; end
  pwait=0; while(peerd_rx2 !== 1'b1 && pwait<40000) begin @(negedge clk); pwait=pwait+1; end
  @(negedge clk);
  $finish;
 end
 initial begin : rx_drive_fe
   localparam int BIT=174; localparam int GAP=0;
   reg [7:0] txbuf [2:0];
   integer rk, bk, bii;
   txbuf[0]=0;
   txbuf[1]=165;
   txbuf[2]=15;
   for(rk=0;rk<1;rk=rk+1) begin
     while(running === 1'b1) @(negedge clk);   // wait out in-progress run (no-op on first)
     while(running !== 1'b1) @(negedge clk);   // wait for RUN entry (G1.02: arming = RUN entry); !== guards t=0 X
     repeat(300) @(negedge clk);
     peer_oe[0]=1'b1;
     for(bk=0;bk<3;bk=bk+1) begin
      peer_val[0]=1'b0;
      repeat(BIT) @(negedge clk);
      for(bii=0;bii<8;bii=bii+1) begin peer_val[0]=txbuf[rk*3+bk][7-bii]; repeat(BIT) @(negedge clk); end
      if(rk*3+bk==2) peer_val[0]=1'b0;   // framing error: stop bit Low
      else peer_val[0]=1'b1;
      repeat(BIT+GAP) @(negedge clk);
      $display("TXDRIVE fe=%0d b=%02x", rk*3+bk, txbuf[rk*3+bk]);
     end
     if(1) begin
      peer_val[0]=1'b0;   // hold Low (persistent break) — run must die on limit, not resync
      while(fault !== 1'b1) @(negedge clk);   // wait for the bounded-limit fault
      peer_oe[0]=1'b0; peer_val[0]=1'b1;   // release for the fresh run
     end else begin
      peer_val[0]=1'b1;
      peer_oe[0]=1'b0;
     end
   end
   $display("UARTTXDONE fe count=3");
   $display("PEERDONE fe");
   peerd_fe=1'b1;
 end
 initial begin : rx_drive_rx2
   localparam int BIT=174; localparam int GAP=0;
   reg [7:0] txbuf [15:0];
   integer rk, bk, bii;
   txbuf[0]=0;
   txbuf[1]=255;
   txbuf[2]=165;
   txbuf[3]=90;
   txbuf[4]=15;
   txbuf[5]=240;
   txbuf[6]=129;
   txbuf[7]=126;
   txbuf[8]=60;
   txbuf[9]=195;
   txbuf[10]=85;
   txbuf[11]=170;
   txbuf[12]=1;
   txbuf[13]=254;
   txbuf[14]=45;
   txbuf[15]=210;
   while(run2_go !== 1'b1) @(negedge clk);   // wait for the main block's gate
   for(rk=0;rk<1;rk=rk+1) begin
     while(running === 1'b1) @(negedge clk);   // wait out in-progress run (no-op on first)
     while(running !== 1'b1) @(negedge clk);   // wait for RUN entry (G1.02: arming = RUN entry); !== guards t=0 X
     repeat(300) @(negedge clk);
     peer_oe[0]=1'b1;
     for(bk=0;bk<16;bk=bk+1) begin
      peer_val[0]=1'b0;
      repeat(BIT) @(negedge clk);
      for(bii=0;bii<8;bii=bii+1) begin peer_val[0]=txbuf[rk*16+bk][7-bii]; repeat(BIT) @(negedge clk); end
      if(rk*16+bk==-1) peer_val[0]=1'b0;   // framing error: stop bit Low
      else peer_val[0]=1'b1;
      repeat(BIT+GAP) @(negedge clk);
      $display("TXDRIVE rx2=%0d b=%02x", rk*16+bk, txbuf[rk*16+bk]);
     end
     if(0) begin
      peer_val[0]=1'b0;   // hold Low (persistent break) — run must die on limit, not resync
     end else begin
      peer_val[0]=1'b1;
      peer_oe[0]=1'b0;
     end
   end
   $display("UARTTXDONE rx2 count=16");
   $display("PEERDONE rx2");
   peerd_rx2=1'b1;
 end
endmodule
