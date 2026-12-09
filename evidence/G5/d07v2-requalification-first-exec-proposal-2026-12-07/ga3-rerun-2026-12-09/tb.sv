// auto-generated G4.04 protocol-switching TB for ga3-gate22k-out-of-bound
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

 // ===== D07-v2 GA3 requalification instrumentation (2026-12-09; attempt bundle ga3-rerun-2026-12-09) =====
 // Phase A per owner-granted run card ga3-next-run-proposal-2026-12-09.md (advisor contract:
 // sequenced event ledger reconciled with the VCD = continuity/coverage proof; T5 fact record;
 // clock facts; same-attempt ps timestamps). All original $display lines, stimulus and timing
 // are unchanged; new records go to ledger.log / t5-facts.log, never to the bench stdout.
 integer lgfd=0, t5fd=0, ev_seq=0, clk_edges=0, clk_first_ps=-1, clk_last_ps=-1, clk_last_v;
 initial begin
  lgfd=$fopen("/home/dev/protocol-emulator-asic-qwen/evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/ga3-rerun-2026-12-09/ledger.log");
  t5fd=$fopen("/home/dev/protocol-emulator-asic-qwen/evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/ga3-rerun-2026-12-09/t5-facts.log");
  $fwrite(t5fd,"T5 START ps=0 tick=0 timescale=1ns/1ps clock_origin=0ns clock_period=50ns first_clock_edge_expected_ps=25000 (clk=0 at t=0; reg clk=0; always #25 clk=~clk)\n");
 end
 always @(posedge clk) begin
  clk_edges=clk_edges+1; if(clk_first_ps<0) clk_first_ps=$time*1000;
  clk_last_ps=$time*1000; clk_last_v=1'b1;
 end
 always @(negedge clk) begin
  clk_edges=clk_edges+1; if(clk_first_ps<0) clk_first_ps=$time*1000;
  clk_last_ps=$time*1000; clk_last_v=1'b0;
 end
 // sequenced event ledger: one EVT line per transition of every dumped/consumed signal
 // (ev_seq is the monitor-side global order; X/Z values are explicit in the %b fields)
 always @(raw_pins) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d raw_pins=%b\n", ev_seq, $time*1000, $time/50, raw_pins); end
 always @(pin_value) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d pin_value=%b\n", ev_seq, $time*1000, $time/50, pin_value); end
 always @(pin_oe) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d pin_oe=%b\n", ev_seq, $time*1000, $time/50, pin_oe); end
 always @(peer_oe) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d peer_oe=%b\n", ev_seq, $time*1000, $time/50, peer_oe); end
 always @(peer_val) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d peer_val=%b\n", ev_seq, $time*1000, $time/50, peer_val); end
 always @(observed_pins_g) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d observed_pins_g=%b\n", ev_seq, $time*1000, $time/50, observed_pins_g); end
 always @(uo) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d uo=%b\n", ev_seq, $time*1000, $time/50, uo); end
 always @(hready) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d hready=%b\n", ev_seq, $time*1000, $time/50, hready); end
 always @(rvalid) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d rvalid=%b\n", ev_seq, $time*1000, $time/50, rvalid); end
 always @(rnib) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d rnib=%b\n", ev_seq, $time*1000, $time/50, rnib); end
 always @(hnib) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d hnib=%b\n", ev_seq, $time*1000, $time/50, hnib); end
 always @(hvalid) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d hvalid=%b\n", ev_seq, $time*1000, $time/50, hvalid); end
 always @(alert) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d alert=%b\n", ev_seq, $time*1000, $time/50, alert); end
 always @(pin_od_mode) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d pin_od_mode=%b\n", ev_seq, $time*1000, $time/50, pin_od_mode); end
 always @(rst_n) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d rst_n=%b\n", ev_seq, $time*1000, $time/50, rst_n); end
 always @(ena) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d ena=%b\n", ev_seq, $time*1000, $time/50, ena); end
 always @(running) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d running=%b\n", ev_seq, $time*1000, $time/50, running); end
 always @(done) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d done=%b\n", ev_seq, $time*1000, $time/50, done); end
 always @(fault) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d fault=%b\n", ev_seq, $time*1000, $time/50, fault); end
 always @(clk) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d clk=%b\n", ev_seq, $time*1000, $time/50, clk); end
 always @(run_ticks) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d run_ticks=%b\n", ev_seq, $time*1000, $time/50, run_ticks); end
 always @(consumed_tx) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d consumed_tx=%b\n", ev_seq, $time*1000, $time/50, consumed_tx); end
 always @(rx_count) begin ev_seq=ev_seq+1; $fwrite(lgfd,"EVT %0d ps=%0d tick=%0d rx_count=%b\n", ev_seq, $time*1000, $time/50, rx_count); end
 // T5 key events (same-attempt, ps = $time*1000, tick = $time/50 truncated)
 always @(posedge running) begin $fwrite(t5fd,"T5 RUNNING_rise ps=%0d tick=%0d src=running(test-model obs; pad uo[6]=up?running:0)\n", $time*1000, $time/50); end
 always @(posedge alert)   begin $fwrite(t5fd,"T5 ALERT_rise ps=%0d tick=%0d source=uo[7](=up?(fault||sticky||link_blocked):0)\n", $time*1000, $time/50); end
 always @(posedge done)    begin $fwrite(t5fd,"T5 TERMINAL_done_rise ps=%0d tick=%0d reason=%02x fault=%b\n", $time*1000, $time/50, reason, fault); end
 always @(posedge fault)   begin $fwrite(t5fd,"T5 TERMINAL_fault_rise ps=%0d tick=%0d reason=%02x done=%b\n", $time*1000, $time/50, reason, done); end
 // ===== end instrumentation =====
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
  if(running) begin if(!rflag) begin rflag=1; $display("RUNSTART tick=%0d", $time/50); $fwrite(t5fd,"T5 RUNSTART ps=%0d tick=%0d (negedge-observed running=1; the running rise itself is at the preceding posedge, see RUNNING_rise)\n", $time*1000, $time/50); end end
  else rflag=0;
 end
 reg en_i2c_st=0;
 reg peerd_i2c_st=0;
 reg [223:0] fdata [0:21];
 initial begin
  fdata[0]=224'h00000f1d000000000000000000000000000000000000000000000000;
  fdata[1]=224'h01003e2e000000000000000000000000000000000000000000000000;
  fdata[2]=224'h100d28c101e00000005f8003030200837b0000000000000000000000;
  fdata[3]=224'h111200000000000000000000000000c400000101b4ad000000000000;
  fdata[4]=224'h111210000000000000000000000000000000200241e0000000000000;
  fdata[5]=224'h111220000000000000000000000000400080200372dd000000000000;
  fdata[6]=224'h11123000000000000000000000000000008042242807000000000000;
  fdata[7]=224'h11124000201800ff19000008ff00190000185715850a000000000000;
  fdata[8]=224'h11125000000000000000000000000040008050063179000000000000;
  fdata[9]=224'h1112600000000000000000000000002000c06007d46f000000000000;
  fdata[10]=224'h111270000000000000000000000000c05701890833c8000000000000;
  fdata[11]=224'h1112800000000000000000000000000800009a0921b7000000000000;
  fdata[12]=224'h111290000000000000000000000000400080a00afcb7000000000000;
  fdata[13]=224'h1112a0000000000000000000000000000080b22be6f0000000000000;
  fdata[14]=224'h1112b000201800ff19000008ff0019000018c71ce798000000000000;
  fdata[15]=224'h1112c00000000000000000000000000000a0d42d2ab9000000000000;
  fdata[16]=224'h1112d0000000000000000000000000040080da0d7843000000000000;
  fdata[17]=224'h12001e78000000000000000000000000000000000000000000000000;
  fdata[18]=224'h2004020005a4ed550000000000000000000000000000000000000000;
  fdata[19]=224'h2102c33c821f00000000000000000000000000000000000000000000;
  fdata[20]=224'h7f006805000000000000000000000000000000000000000000000000;
  fdata[21]=224'h01003e2e000000000000000000000000000000000000000000000000;
 end
 reg [5:0] fcnt [0:21];
 initial begin
  fcnt[0]=4;
  fcnt[1]=4;
  fcnt[2]=17;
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
  fcnt[17]=4;
  fcnt[18]=8;
  fcnt[19]=6;
  fcnt[20]=4;
  fcnt[21]=4;
 end
 initial begin
  $dumpfile("/home/dev/protocol-emulator-asic-qwen/evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/ga3-rerun-2026-12-09/trace.vcd"); $dumpvars(1, tb.raw_pins, tb.pin_value, tb.pin_oe, tb.peer_oe, tb.peer_val, tb.observed_pins_g, tb.uo, tb.hready, tb.rvalid, tb.rnib, tb.hnib, tb.hvalid, tb.alert, tb.pin_od_mode, tb.rst_n, tb.ena, tb.running, tb.done, tb.fault, tb.clk, tb.run_ticks, tb.consumed_tx, tb.rx_count);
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
  pin_od_mode=8'h03;
  en_i2c_st=1'b1;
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
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 7 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 8 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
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
   blim=512;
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
   blim=16;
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
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 19 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  begin : w_run_i2c_st
   t=0; wt=0;
   while(!((done||fault)) && wt<80000) begin
    @(negedge clk); wt=wt+1; if(running) t=t+1;
   end
   $display("WAITEND run_i2c_st wt=%0d running=%b done=%b fault=%b ticks=%0d tx=%0d rx=%0d reason=%02x", wt, running, done, fault, run_ticks, consumed_tx, rx_count, reason);
   $fwrite(t5fd,"T5 WAITEND ps=%0d tick=%0d wt_guard=%0d running=%b done=%b fault=%b run_ticks=%0d tx=%0d rx=%0d reason=%02x exit=%s (wt_guard=bench wait-loop guard count, kept separate from run_ticks core ticks; negedge-observed)\n", $time*1000, $time/50, wt, running, done, fault, run_ticks, consumed_tx, rx_count, reason, done ? "done" : (fault ? "fault" : "guard"));
  end
  en_i2c_st=1'b0;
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
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 20 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  @(negedge clk);
  $display("PIN p_i2c_st oe=%02x val=%02x raw=%b run=%b alert=%b hrdy=%b rval=%b", pin_oe, pin_value, raw_pins, running, alert, hready, rvalid);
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
   rcrc = crc16f(crcvec, 3'd3+rb1[4:0]);
   $display("FRAME 21 status=%02x len=%02x result=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x crcok=%b", rb2, rb1, resb[0], resb[1], resb[2], resb[3], resb[4], resb[5], resb[6], resb[7], resb[8], resb[9], resb[10], resb[11], resb[12], resb[13], resb[14], resb[15], resb[16], resb[17], resb[18], resb[19], resb[20], resb[21], resb[22], (rcrc[7:0]==byt2 && rcrc[15:8]==byt3));
   $display("RESPEND state=%h armed=%b iv=%b sticky=%b pr=%b acc=%h dlen=%h atx=%0d ctx=%0d arx=%0d rx=%0d ticks=%0d reason=%h sreason=%h", dut.state, dut.armed, dut.image_valid, dut.sticky, dut.partial_rx, dut.accepted, dut.declared_len, dut.armed_tx, dut.consumed_tx, dut.armed_rx, dut.rx_count, run_ticks, dut.reason, dut.sticky_reason);
  end
  pwait=0; while(peerd_i2c_st !== 1'b1 && pwait<60000) begin @(negedge clk); pwait=pwait+1; end
  @(negedge clk);
  $fwrite(t5fd,"T5 END ps=%0d tick=%0d clock_first_edge_ps=%0d clock_last_edge_ps=%0d clock_last_v=%b clock_edges_observed=%0d (timescale=1ns/1ps origin=0ns period=50ns)\n", $time*1000, $time/50, clk_first_ps, clk_last_ps, clk_last_v, clk_edges);
  $fclose(lgfd); $fclose(t5fd);
  $finish;
 end
 // I2C target peer (write mode): 2 bytes, resp list 00 (0=ACK 1=NACK)
 // stretch: byte 0, 40000 ticks
 reg [7:0] pdata_i2c_st [0:15];
 initial begin
  pdata_i2c_st[0]=0;
  pdata_i2c_st[1]=0;
 end
 reg [7:0] sreg_i2c_st=0; reg [3:0] sbit_i2c_st=0, fcl_i2c_st=0;
 reg [4:0] wbyte_i2c_st=0, rbyte_i2c_st=0; reg [3:0] rbit_i2c_st=4'd7; reg [5:0] nackn_i2c_st=0;
 reg started_i2c_st=0, in_ack_i2c_st=0, await_fall_i2c_st=0, scl_p_i2c_st=1, sda_p_i2c_st=1;
 reg [15:0] nstart_i2c_st=0, nstop_i2c_st=0;
 reg stretch_active_i2c_st=0; integer stretch_t0_i2c_st; reg stretch_off_i2c_st=0; reg [7:0] capn_i2c_st=0;
 integer ntot_i2c_st;
 initial ntot_i2c_st=2;
 always @(posedge clk) begin
  if(stretch_active_i2c_st && $time >= stretch_t0_i2c_st) begin
   stretch_active_i2c_st=1'b0; peer_oe[0]=1'b0;
   $display("STRETCHEND i2c_st");
  end
 end
 always @(fault) begin
  if(fault===1'b1) begin
   stretch_active_i2c_st=1'b0; peer_oe[0]=1'b0; peer_oe[1]=1'b0;
   started_i2c_st=0; in_ack_i2c_st=0; await_fall_i2c_st=0;
   $display("PEERABORT i2c_st");
  end
 end
 always @(raw_pins[1]) begin
  if(raw_pins[0]===1'b1 && raw_pins[1]!==1'bx) begin
   if(en_i2c_st) begin
   if(sda_p_i2c_st===1'b1 && raw_pins[1]===1'b0) begin
    started_i2c_st=1; in_ack_i2c_st=0; fcl_i2c_st=0;
    wbyte_i2c_st=0; sbit_i2c_st=0; sreg_i2c_st=0;
    nstart_i2c_st=nstart_i2c_st+1;
    $display("PEERSTART i2c_st #%0d", nstart_i2c_st);
   end
   else if(sda_p_i2c_st===1'b0 && raw_pins[1]===1'b1 && started_i2c_st) begin
    started_i2c_st=0; nstop_i2c_st=nstop_i2c_st+1;
    peer_oe[1]=1'b0; peer_oe[0]=1'b0; stretch_active_i2c_st=1'b0;
    $display("PEERSTOP i2c_st #%0d", nstop_i2c_st);
    if(wbyte_i2c_st>=ntot_i2c_st || nackn_i2c_st>=ntot_i2c_st || capn_i2c_st>=ntot_i2c_st) begin peerd_i2c_st=1'b1; $display("PEERDONE i2c_st"); end
   end
   end
  end
  if(sda_p_i2c_st !== raw_pins[1]) sda_p_i2c_st=raw_pins[1];
 end
 always @(raw_pins[0]) begin
  if(raw_pins[0]!==1'bx) begin
   if(en_i2c_st) begin
   if(scl_p_i2c_st===1'b0 && raw_pins[0]===1'b1) begin
    if(started_i2c_st && !in_ack_i2c_st) begin
     if(sbit_i2c_st<4'd8) begin
      sreg_i2c_st={sreg_i2c_st[6:0], raw_pins[1]}; sbit_i2c_st=sbit_i2c_st+1;
      if(sbit_i2c_st==4'd8) begin
       capn_i2c_st=capn_i2c_st+1;
       $display("CAP i2c_st=%0d sr=%02x", wbyte_i2c_st, sreg_i2c_st);
      end
     end
    end
   end else if(scl_p_i2c_st===1'b1 && raw_pins[0]===1'b0) begin
    if(started_i2c_st) begin
     if(in_ack_i2c_st) begin
      peer_oe[1]=1'b0; in_ack_i2c_st=1'b0; sbit_i2c_st=0; wbyte_i2c_st=wbyte_i2c_st+1;
     end else if(sbit_i2c_st==4'd8) begin
      in_ack_i2c_st=1;
      if(pdata_i2c_st[wbyte_i2c_st[3:0]]==1'b0) begin
       peer_oe[1]=1'b1; peer_val[1]=1'b0;
       $display("ACKS i2c_st=%0d resp=0", wbyte_i2c_st);
      end else begin
       peer_oe[1]=1'b0;
       $display("ACKS i2c_st=%0d resp=1", wbyte_i2c_st);
      end
      if(wbyte_i2c_st==0 && !stretch_off_i2c_st) begin
       stretch_off_i2c_st=1'b1;   // one-shot: only the first occurrence stretches
       peer_oe[0]=1'b1; peer_val[0]=1'b0; stretch_active_i2c_st=1;
       stretch_t0_i2c_st = $time + 40000*50;
       $display("STRETCH i2c_st byte=%0d ticks=%0d", wbyte_i2c_st, 40000);
      end
      end
    end
   end
   end
  end
  if(scl_p_i2c_st !== raw_pins[0]) scl_p_i2c_st=raw_pins[0];
 end
endmodule
