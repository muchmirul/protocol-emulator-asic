`timescale 1ns/1ps
// Candidate 27a4448, scratch-only directed digital check. Frames, host helpers,
// and final START response sequence from evidence/G5/d07-candidate-v1/stop_tb.sv.
// Elaborate post_start_tb with the same seven candidate sources as stop_tb.
// STOP is sampled one rising edge AFTER the last response nibble transfers.
module post_start_tb;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0; reg miso=1;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in({5'b0,miso,2'b0}),.uio_out(out),.uio_oe(oe));
`define D07H dut.dut
`define D07C dut.dut.core
`define D07F dut.dut.core.fetch_unit
`define D07D dut.dut.core.data_unit
  integer scenario;
  reg [223:0] frame[0:21]; // left-justified on-wire bytes, LEN in byte 1
  initial begin
    frame[0] = 224'h00000f1d000000000000000000000000000000000000000000000000;
    frame[1] = 224'h01003e2e000000000000000000000000000000000000000000000000;
    frame[2] = 224'h100d28c1010001000000680b000b0a74740000000000000000000000;
    frame[3] = 224'h111200000000000000000000000000a40000010168b4000000000000;
    frame[4] = 224'h1112100000000000000000000000008400001602a4e4000000000000;
    frame[5] = 224'h1112200000000000000000000000004c008020035956000000000000;
    frame[6] = 224'h11123000000000000000000000000000000032044910000000000000;
    frame[7] = 224'h1112400000000000000000000000000400804205d246000000000000;
    frame[8] = 224'h11125000001000ff0a000008ff000a0000205716e723000000000000;
    frame[9] = 224'h1112600000000000000000000000006c008060073ae8000000000000;
    frame[10] = 224'h1112700000000000000000000000000000007408308d000000000000;
    frame[11] = 224'h1112800000000000000000000000000000008009b459000000000000;
    frame[12] = 224'h111290000000000000000000000000040080260f09ce000000000000;
    frame[13] = 224'h1112a0000000000000000000000000000000a00f4bca000000000000;
    frame[14] = 224'h1112b0000000000000000000000000000000b00fc73b000000000000;
    frame[15] = 224'h1112c0000000000000000000000000000000c00f21cf000000000000;
    frame[16] = 224'h1112d0000000000000000000000000000000d00fad3e000000000000;
    frame[17] = 224'h1112e0000000000000000000000000000000e00f183c000000000000;
    frame[18] = 224'h1112f0000000000000000000000000040080fa0f0390000000000000;
    frame[19] = 224'h12001e78000000000000000000000000000000000000000000000000;
    frame[20] = 224'h2012101000ffa55a0ff0817e3cc355aa01fe2dd2bfe2000000000000;
    frame[21] = 224'h2102c33c821f00000000000000000000000000000000000000000000;
  end
  task reset_session; begin
    @(negedge clk); rst_n=0; stop=0; rr=0; hv=0; nib=0;
    repeat(8) @(negedge clk); rst_n=1;
    // Ready-edge timing is covered by a separate bench, not this STOP test.
    repeat(5) @(negedge clk);
    if (uo[6:4]!==3'b001 || oe!==0 || `D07H.state!==4'h1) $fatal(1,"reset setup");
  end endtask
  task put(input [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[4] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"request not ready");
    nib=n; hv=1;
    $display("REQ_N %x",n);
    @(posedge clk); #1; hv=0;
  end endtask
  task get(output [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[5] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"response not valid");
    n=uo[3:0]; rr=1;
    $display("RSP_N %x",n);
    @(posedge clk); #1; rr=0;
  end endtask
  task getbyte(output [7:0] b); reg [3:0] lo,hi; begin get(lo); get(hi); b={hi,lo}; end endtask
  task putbyte(input [7:0] b); begin put(b[3:0]); put(b[7:4]); end endtask

  function automatic [15:0] add_crc(input [15:0] crc, input [7:0] d);
    integer b; reg [15:0] x; begin x=crc;
      for(b=7;b>=0;b=b-1) x=(x[15]^d[b]) ? (x<<1)^16'h1021 : x<<1;
      add_crc=x;
    end
  endfunction
  task send_frame(input [223:0] f); integer i; begin
    for(i=0;i<4+f[215:208];i=i+1) putbyte(f[223-i*8 -: 8]);
  end endtask
  reg [7:0] result0;
  task response(input [7:0] op, input [7:0] length, input [7:0] status);
    reg [7:0] ro,ln,st,b,lo,hi; reg [15:0] crc; integer i; begin
      getbyte(ro); getbyte(ln); getbyte(st);
      if(ro!==(op|8'h80) || ln!==length || st!==status)
        $fatal(1,"response op=%h expected len=%0d st=%h; got %h %h %h",op,length,status,ro,ln,st);
      crc=add_crc(add_crc(add_crc(16'hffff,ro),ln),st); result0=0;
      for(i=0;i<length;i=i+1) begin getbyte(b); if(i==0) result0=b; crc=add_crc(crc,b); end
      getbyte(lo); getbyte(hi);
      if ((^crc)===1'bx || {hi,lo}!==crc) $fatal(1,"op=%h response CRC",op);
    end
  endtask
  task transact(input integer id); begin
    send_frame(frame[id]); response(frame[id][223:216],(id==0)?23:(id==1)?16:0,0);
  end endtask
  task setup_armed(input bit no_capacity); integer i; begin
    reset_session();
    for(i=0;i<20;i=i+1) transact(i);
    if(no_capacity) begin
      // Retained ARM_DATA with RX capacity changed from 16 to zero and new CRC.
      send_frame(224'h2012100000ffa55a0ff0817e3cc355aa01fe2dd2befc000000000000);
      response(8'h20,0,0);
    end else transact(20);
    if (`D07H.state!==4'h3 || !(`D07H.armed===1'b1 && `D07H.image_valid===1'b1))
      $fatal(1,"not READY/armed");
  end endtask
  // Call at the collision negedge after observing a live control. Check veto
  // after combinational settling, renewed post-NBA observations at posedge+1ns.
  task assert_stop; begin
    stop=1; #2;
    if (uo[5:4]!==0 || `D07H.req_accept!==0 || `D07H.resp_accept!==0)
      $fatal(1,"wire STOP accepted a nibble");
  end endtask
  task sampled; begin @(posedge clk); #1; end endtask
  task stopped(input bit partial_expected); begin
    if (uo[6:4]!==0 || out!==0 || oe!==0 || `D07C.running!==0 || `D07C.fault!==0 ||
        `D07C.done!==0 || `D07C.reason!==8'h03 || `D07H.state!==4'h7 ||
        `D07H.image_valid!==0 || `D07H.armed!==0 || `D07C.armed!==0 ||
        `D07H.partial_rx!==partial_expected || `D07H.sticky!==0 ||
        `D07H.parsing!==0 || `D07H.nib_phase!==0 || `D07H.resp_active!==0 ||
        `D07H.resp_is_start!==0 || `D07H.core_start!==0)
      $fatal(1,"STOP case=%d state=%h reason=%h partial=%b run=%b OE=%h link=%b",scenario,
        `D07H.state,`D07C.reason,`D07H.partial_rx,`D07C.running,oe,uo[5:4]);
  end endtask
  task release_stop; begin
    @(negedge clk); rr=0; hv=0; stop=0; sampled();
    if (uo[6:4]!==3'b001 || oe!==0 || `D07H.state!==4'h7) $fatal(1,"link not aligned/idle after STOP");
  end endtask
  // Include registered fetch witnesses as well as combinational work enables.
  task no_work; begin
    if ({uo[6],out,oe,`D07C.running,`D07C.start_accept,`D07C.fire,
         `D07C.fetch_request,`D07C.fetch_accepted,`D07C.read_issued,`D07C.assemble_event,
         `D07C.pin_fire,`D07C.data_fire,`D07C.tx_response_fire,`D07C.rx_commit_fire,
         `D07C.run_ticks,`D07C.consumed_tx,`D07D.rx_count} !== '0)
      $fatal(1,"unexpected start/work/drive at %t: accept=%b run=%b OE=%h ticks=%d RX=%d",
             $time,`D07C.start_accept,`D07C.running,oe,`D07C.run_ticks,`D07D.rx_count);
  end endtask
  task post_start_trial(input bit collide); reg [7:0] b; reg [3:0] low; begin
    setup_armed(0); send_frame(frame[21]);
    // Exact START success reply: A1 00 00 CRC=4630 (little-endian).
    getbyte(b); if(b!==8'ha1) $fatal(1,"START response op");
    getbyte(b); if(b!==0) $fatal(1,"START response LEN");
    getbyte(b); if(b!==0) $fatal(1,"START response status");
    getbyte(b); if(b!==8'h30) $fatal(1,"START CRC low");
    get(low); if(low!==4'h6) $fatal(1,"START CRC high nibble 0");
    @(negedge clk); rr=1;
    // Observe the handshake ON its rising edge, before the DUT's NBAs.
    @(posedge clk);
    if(stop!==0 || rr!==1 || uo[5]!==1 || uo[3:0]!==4'h4 || `D07H.resp_accept!==1 ||
       `D07H.resp_is_start!==1 || `D07H.resp_nib_phase!==1 ||
       `D07H.rbyte!==5'd4 || `D07H.last_rbyte!==5'd4 || `D07H.state!==4'h4 ||
       `D07H.core_start!==0 || `D07C.running!==0 || `D07H.armed!==1 || oe!==0)
      $fatal(1,"missing last START transfer at %t",$time);
    $display("RSP_N %x",uo[3:0]);
    #1; rr=0;
    if(`D07H.state!==4'h5 || `D07H.armed!==0 || `D07H.resp_active!==0 ||
       `D07H.core_start!==1 || `D07C.armed!==1 || `D07C.start_accept!==1 ||
       `D07C.running!==0 || uo[6]!==0 || oe!==0 || out!==0 ||
       `D07H.partial_rx!==0 || `D07D.rx_count!==0)
      $fatal(1,"missing ST_RUN/core_start handoff after last START transfer");
    $display("collide=%0d last START nibble transferred; host=%h core_start=%b running=%b RX=%0d",
             collide,`D07H.state,`D07H.core_start,`D07C.running,`D07D.rx_count);
    @(negedge clk);
    if(collide) begin
      assert_stop(); no_work();
      if (`D07H.core_start!==1 || `D07C.stop!==1) $fatal(1,"not physical STOP against pending core_start");
      sampled(); stopped(1); no_work();
      $display("physical STOP sampled: host=%h reason=%h partial=%b RX=%0d running=%b OE=%h ticks=%0d",
        `D07H.state,`D07C.reason,`D07H.partial_rx,`D07D.rx_count,`D07C.running,oe,`D07C.run_ticks);
      // Single-edge pulse: do not let an extra high STOP hide a late START.
      release_stop();
      repeat(8) begin
        no_work();
        if (`D07H.state!==4'h7 || `D07C.reason!==8'h03 || `D07H.partial_rx!==1 ||
            `D07H.core_start!==0 || `D07C.done!==0 || `D07C.fault!==0)
          $fatal(1,"STOP lost or delayed START after release");
        sampled();
      end
      no_work();
    end else begin
      sampled();
      if(`D07H.state!==4'h5 || `D07H.core_start!==0 || `D07C.running!==1 ||
         uo[6]!==1 || oe!==8'h0b || `D07C.reason!==0 || `D07H.partial_rx!==0 ||
         `D07C.run_ticks!==0 || `D07D.rx_count!==0)
        $fatal(1,"clean handoff did not start SPI at next edge");
      sampled();
      if (`D07C.fetch_accepted!==1 || `D07C.run_ticks!==21'd1 || oe!==8'h0b)
        $fatal(1,"clean RUN did not advance");
      $display("no STOP: host=%h running=%b OE=%h ticks=%0d fetch_accepted=%b",
               `D07H.state,`D07C.running,oe,`D07C.run_ticks,`D07C.fetch_accepted);
    end
  end endtask
  initial begin
    scenario=0; post_start_trial(0);
    scenario=1; post_start_trial(1);
    $display("D07 post_start_tb PASS (paired RTL handoff only)"); $finish;
  end
  // Overall bound: 60,000 clock edges (3ms simulated time, no trace emitted).
  initial begin #3000000; $fatal(1,"post_start_tb deadline collide=%0d state=%h reason=%h count=%d ticks=%d",
    scenario,`D07H.state,`D07C.reason,`D07D.rx_count,`D07C.run_ticks); end
`undef D07H
`undef D07C
`undef D07F
`undef D07D
endmodule
