`timescale 1ns/1ps
// stop_tb: directed digital D07 candidate test; no force, backdoor writes or file I/O.
// Elaborate ONLY this top + candidates/d07-v1/src/{tt_um_g3_c128_256.v,
// g303_nibble_host.sv,g2_c128.sv,g2_record_fetch.sv,g2_ac_scalar_decode.sv,
// g2_ac_serial_payload.sv,g2_ac_pins.sv} as SystemVerilog. No other bench,
// includes, generated images, plusargs or runtime files are required.
// Optional +CASE=1..8 selects one group; default=all groups in series. Fatal
// first failure (including deadline). The author has NOT compiled/run this file.
// Sources: evidence/G5/g501-adversarial-seeded-2026-11-19/out/h1-spi-midrun/tb.sv
// (frames 0..21, SPI0 image, TX and masks); evidence/G5/g503-cdc-2026-11-21/
// tb_release_edges.sv (nibble helpers). P2 (MISO) is held constant per trial:
// these tests check D07 collisions, not SPI protocol correctness or pad timing.
module stop_tb;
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
  wire fetch_write = `D07F.write_enable && !`D07F.clear_control && !`D07F.cancel &&
    !`D07F.reject_now && !`D07F.execution_active && !`D07F.begin_load;
  integer scenario, selected;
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
    @(posedge clk); #1; hv=0;
  end endtask
  task get(output [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[5] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"response not valid");
    n=uo[3:0]; rr=1;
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
  task setup_run(input bit no_capacity); begin
    setup_armed(no_capacity); transact(21);
    repeat(2) @(negedge clk);
    if (uo[6]!==1 || `D07C.running!==1 || `D07H.state!==4'h5 || oe!==8'h0b)
      $fatal(1,"SPI setup did not reach driving RUN");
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
  task loader_trial(input bit collide); begin
    // Prime both RAMs via the wire, not a deposit or assumed reset contents.
    reset_session(); transact(2);
    send_frame({64'h110400005ac369d0,160'd0}); response(8'h11,0,0);
    transact(2); send_frame(frame[3]); // response deliberately left outstanding
    @(negedge clk); while(fetch_write!==1'b1) @(negedge clk);
    if (`D07F.write_address!==0 || `D07F.write_data!==0 || `D07F.loaded_count!==0 ||
        `D07F.byte_store[0]!==8'h5a || `D07H.shadow[1]!==8'hc3 || uo[5]!==1)
      $fatal(1,"did not reach primed WRITE[0] + shadow[1] opportunity");
    if(collide) begin
      assert_stop(); if(fetch_write!==0) $fatal(1,"same-edge fetch RAM WE");
      sampled(); stopped(0);
      if (`D07F.loaded_count!==0 || `D07F.byte_store[0]!==8'h5a || `D07H.shadow[1]!==8'hc3)
        $fatal(1,"loader wrote count/RAM/shadow across STOP");
      release_stop(); transact(0); // new complete frame, not old WRITE response
    end else begin
      sampled();
      if (`D07F.loaded_count!==1 || `D07F.byte_store[0]!==0 || `D07H.shadow[1]!==0)
        $fatal(1,"clean loader did not write to both stores");
      response(8'h11,0,0);
    end
    $display("loader collide=%0d checked first core RAM WE + next host shadow byte",collide);
  end endtask
  task pending_trial(input bit collide); reg [7:0] b; reg [3:0] low; begin
    setup_armed(0); send_frame(frame[21]);
    // Exact START success reply: A1 00 00 CRC=4630 (little-endian).
    getbyte(b); if(b!==8'ha1) $fatal(1,"START response op");
    getbyte(b); if(b!==0) $fatal(1,"START response LEN");
    getbyte(b); if(b!==0) $fatal(1,"START response status");
    getbyte(b); if(b!==8'h30) $fatal(1,"START CRC low");
    get(low); if(low!==4'h6) $fatal(1,"START CRC high nibble 0");
    @(negedge clk); rr=1; #1;
    if(uo[5]!==1 || uo[3:0]!==4'h4 || `D07H.resp_accept!==1 || `D07H.resp_nib_phase!==1 ||
       `D07H.rbyte!==`D07H.last_rbyte || `D07H.state!==4'h4 || `D07H.armed!==1 ||
       `D07C.running!==0 || oe!==0) $fatal(1,"not START final-nibble transfer opportunity");
    if(collide) begin
      assert_stop(); sampled(); stopped(0);
      repeat(2) begin sampled(); stopped(0); end
      release_stop(); transact(0);
    end else begin
      sampled(); rr=0;
      if(`D07H.state!==4'h5 || `D07H.armed!==0 || `D07H.resp_active!==0)
        $fatal(1,"clean final START transfer");
      sampled(); if(uo[6]!==1 || `D07C.running!==1 || oe!==8'h0b) $fatal(1,"clean START lost");
    end
    $display("pending START collide=%0d checked final response handshake",collide);
  end endtask

  task pin_trial(input bit collide); reg [7:0] wanted_v,wanted_oe; begin
    setup_run(0);
    while (!(`D07C.pin_fire===1'b1 && oe!==0 &&
          ((`D07C.proposed_value & oe) != (out & oe)))) @(negedge clk);
    wanted_v=`D07C.proposed_value; wanted_oe=`D07C.proposed_oe;
    if((^{out,oe,wanted_v,wanted_oe})===1'bx) $fatal(1,"unknown active-pin witness");
    if(collide) begin
      assert_stop(); if(`D07C.pin_fire!==0 || `D07C.fire!==0) $fatal(1,"active pin fired under STOP");
      sampled(); stopped(1);
    end else begin
      sampled(); if (uo[6]!==1 || out!==wanted_v || oe!==wanted_oe) $fatal(1,"clean live pin update");
    end
    $display("pin collide=%0d proposed value/OE=%h/%h, observed=%h/%h",collide,wanted_v,wanted_oe,out,oe);
  end endtask
  task rx_trial(input bit collide); reg [7:0] expected_data; begin
    // First the clean trial writes 00 at slot 1. The paired collision uses
    // a fresh RUN with MISO high, so an illegal FF write is visible in RAM
    // even if the count were incorrectly repaired after the store.
    miso=collide; expected_data=collide ? 8'hff : 8'h00;
    setup_run(0);
    while(!(`D07C.rx_commit_fire===1 && `D07D.rx_pending_addr===4'd1)) @(negedge clk);
    if(`D07D.rx_count!==1 || `D07D.rx_mem[0]!==expected_data || `D07D.rx_pending_data!==expected_data)
      $fatal(1,"second RX commit precondition count=%d prefix=%h pending=%h",`D07D.rx_count,`D07D.rx_mem[0],`D07D.rx_pending_data);
    if(collide) begin
      if(`D07D.rx_mem[1]!==0) $fatal(1,"slot 1 sentinel lost");
      assert_stop(); if(`D07C.rx_commit_fire!==0) $fatal(1,"same-edge RX RAM WE");
      repeat(4) begin // first edge vetoes; three further high edges must not erase partial
        sampled(); stopped(1);
        if(`D07D.rx_count!==1 || `D07D.rx_mem[0]!==8'hff || `D07D.rx_mem[1]!==0 ||
           `D07D.rx_pending_valid!==0 || `D07C.rx_commit_fire!==0) $fatal(1,"held STOP RX prefix/veto");
      end
      release_stop(); send_frame({48'h22020001a720,176'd0}); response(8'h22,1,0);
      if(result0!==8'hff || `D07H.partial_rx!==1 || `D07D.rx_count!==1) $fatal(1,"released STOP lost prefix");
    end else begin
      sampled(); if(`D07D.rx_count!==2 || `D07D.rx_mem[1]!==0 || `D07D.rx_pending_valid!==0)
        $fatal(1,"clean RX commit");
    end
    $display("RX collide=%0d count=%0d prefix=%h slot1=%h partial=%b",collide,`D07D.rx_count,
        `D07D.rx_mem[0],`D07D.rx_mem[1],`D07H.partial_rx);
  end endtask
  task terminal_trial(input bit collide, input bit overflow); begin
    setup_run(overflow);
    if(overflow) begin
      while(`D07C.reject_now!==1) @(negedge clk);
      if(`D07C.reject_reason!==8'h17 || `D07C.rx_push!==1 || `D07D.rx_count!==0)
        $fatal(1,"not newly detected RX overflow");
    end else begin
      while(`D07C.end_intent!==1) @(negedge clk);
      if(`D07C.arg[7:0]!==8'h01 || `D07C.reject_now!==0 || `D07D.rx_count!==16)
        $fatal(1,"not clean complete END");
    end
    if (collide) begin
      assert_stop(); sampled(); stopped(1);
      if(`D07D.rx_count!==(overflow?0:16)) $fatal(1,"STOP terminal collision count");
    end else begin
      sampled();
      if (`D07C.reason!==(overflow?8'h17:8'h01) || `D07C.done!==!overflow || `D07C.fault!==overflow ||
          `D07C.running!==0 || oe!==0) $fatal(1,"no-STOP terminal control");
      sampled(); if(`D07H.state!==(overflow?4'h8:4'h6)) $fatal(1,"no-STOP terminal host state");
    end
    $display("terminal overflow=%0d wire_STOP=%0d state=%h reason=%h",overflow,collide,`D07H.state,`D07C.reason);
  end endtask
  task framed_errors; begin
    setup_run(0);
    send_frame({32'h7f006905,192'd0}); // one bit flipped in CRC_LO
    if (`D07C.running!==1 || `D07H.state!==4'h5 || `D07H.sticky!==1 || `D07H.image_valid!==1 || oe===0)
      $fatal(1,"bad CRC acted as STOP");
    response(8'h7f,0,8'h03);
    send_frame({40'h7f0100940b,184'd0}); // valid CRC, one forbidden payload byte
    response(8'h7f,0,8'h02);
    if (`D07C.running!==1 || `D07H.state!==4'h5 || `D07H.image_valid!==1 || oe===0) $fatal(1,"bad length acted as STOP");
    send_frame({32'h7f006805,192'd0}); // returns just AFTER the CRC dispatch edge
    if (`D07C.running!==0 || `D07C.reason!==8'h03 || `D07H.state!==4'h7 || `D07H.image_valid!==0 ||
        `D07H.armed!==0 || `D07H.partial_rx!==1 || `D07H.sticky!==0 || oe!==0 || out!==0 || uo[5]!==1)
      $fatal(1,"valid framed STOP did not abort on dispatch");
    response(8'h7f,0,0); transact(0);
    $display("framed BAD_CRC/BAD_LEN then valid dispatch, OK response and new aligned DISCOVER");
  end endtask
  task framed_vs_fault; begin
    setup_run(1);
    putbyte(8'h7f); putbyte(0); putbyte(8'h68); put(4'h5); // last high nibble remains
    @(negedge clk); while(`D07C.reject_now!==1) @(negedge clk);
    if (`D07C.reject_reason!==8'h17 || uo[4]!==1 || `D07H.state!==4'h5 || `D07C.running!==1)
      $fatal(1,"missing new fault at final STOP request nibble");
    nib=0; hv=1; #2;
    if (`D07H.disp_edge!==1 || `D07H.d_status!==0 || stop!==0) $fatal(1,"not CRC-valid STOP dispatch");
    sampled(); hv=0;
    if (`D07C.running!==0 || `D07C.fault!==1 || `D07C.reason!==8'h17 || `D07H.state!==4'h8 ||
        `D07H.partial_rx!==1 || oe!==0 || `D07D.rx_count!==0) $fatal(1,"framed STOP obscured new fault");
    response(8'h7f,0,0);
    if (`D07H.state!==4'h8 || `D07C.fault!==1 || `D07C.reason!==8'h17) $fatal(1,"delayed STOP obscured fault");
    $display("framed STOP coincident with RX overflow returned OK but retained FAULT/17");
  end endtask
  task parser_partial; begin
    reset_session(); put(4'hf); @(negedge clk); // next nibble would finish opcode
    hv=1; nib=4'h7; #1;
    if (`D07H.req_accept!==1 || `D07H.parsing!==1 || `D07H.nib_phase!==1)
      $fatal(1,"not live partial opcode");
    assert_stop(); sampled(); stopped(0); // no request transfer despite H_VALID
    @(negedge clk); hv=0; sampled(); stopped(0); release_stop(); transact(0);
    $display("interrupted host half-byte discarded; DISCOVER aligned");
  end endtask
  initial begin
    if(!$value$plusargs("CASE=%d",selected)) selected=0;
    if(selected<0 || selected>8) $fatal(1,"+CASE must be 0 (all) or 1..8");
    for(scenario=1;scenario<=8;scenario=scenario+1) if(selected==0 || selected==scenario) begin
      $display("D07 stop_tb group %0d start",scenario);
      case(scenario)
        1: begin loader_trial(0); loader_trial(1); parser_partial(); end
        2: begin pending_trial(0); pending_trial(1); end
        3: begin pin_trial(0); pin_trial(1); end
        4: begin rx_trial(0); rx_trial(1); end
        5: begin terminal_trial(0,0); terminal_trial(1,0); end
        6: begin terminal_trial(0,1); terminal_trial(1,1); end
        7: framed_errors();
        8: framed_vs_fault();
      endcase
      $display("D07 stop_tb group %0d PASS",scenario);
    end
    $display("D07 stop_tb PASS selected=%0d (bounded directed RTL only)",selected); $finish;
  end
  // Overall bound: 60,000 clock edges (3ms simulated time, no trace emitted).
  initial begin #3000000; $fatal(1,"stop_tb deadline group=%0d state=%h reason=%h count=%d ticks=%d",
    scenario,`D07H.state,`D07C.reason,`D07D.rx_count,`D07C.run_ticks); end
`undef D07H
`undef D07C
`undef D07F
`undef D07D
endmodule
