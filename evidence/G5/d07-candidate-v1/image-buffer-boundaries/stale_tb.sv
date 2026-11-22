`timescale 1ns/1ps
// Top stale_tb + the seven candidates/d07-v1/src files (-g2012); no runtime files.
// +CASE=1 wire STOP, 2 framed STOP, 3 selected reset (default 0 = all).
// SPI image and host/CRC helpers: evidence/G5/d07-candidate-v1/stop_tb.sv.
// Distinct UART image: evidence/G5/g501-adversarial-seeded-2026-11-19/out/h1-uart-midrun/tb.sv.
// Only DUT inputs are driven. Unreset RAM contents are not invalidity oracles.
module stale_tb;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0; reg miso=1;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in({5'b0,miso,2'b0}),.uio_out(out),.uio_oe(oe));
`define D07H dut.dut
`define D07C dut.dut.core
`define D07F dut.dut.core.fetch_unit
  localparam WIRE_STOP=1, FRAME_STOP=2, SELECTED_RESET=3;
  integer scenario, selected, probe, k;
  reg guarding=0;
  reg [223:0] spi[1:21], uart_img[1:21];
  initial begin
    spi[1] = {32'h01003e2e,192'd0};
    spi[2] = {136'h100d28c1010001000000680b000b0a7474,88'd0};
    spi[3] = {176'h111200000000000000000000000000a40000010168b4,48'd0};
    spi[4] = {176'h1112100000000000000000000000008400001602a4e4,48'd0};
    spi[5] = {176'h1112200000000000000000000000004c008020035956,48'd0};
    spi[6] = {176'h11123000000000000000000000000000000032044910,48'd0};
    spi[7] = {176'h1112400000000000000000000000000400804205d246,48'd0};
    spi[8] = {176'h11125000001000ff0a000008ff000a0000205716e723,48'd0};
    spi[9] = {176'h1112600000000000000000000000006c008060073ae8,48'd0};
    spi[10] = {176'h1112700000000000000000000000000000007408308d,48'd0};
    spi[11] = {176'h1112800000000000000000000000000000008009b459,48'd0};
    spi[12] = {176'h111290000000000000000000000000040080260f09ce,48'd0};
    spi[13] = {176'h1112a0000000000000000000000000000000a00f4bca,48'd0};
    spi[14] = {176'h1112b0000000000000000000000000000000b00fc73b,48'd0};
    spi[15] = {176'h1112c0000000000000000000000000000000c00f21cf,48'd0};
    spi[16] = {176'h1112d0000000000000000000000000000000d00fad3e,48'd0};
    spi[17] = {176'h1112e0000000000000000000000000000000e00f183c,48'd0};
    spi[18] = {176'h1112f0000000000000000000000000040080fa0f0390,48'd0};
    spi[19] = {32'h12001e78,192'd0};
    spi[20] = {176'h2012101000ffa55a0ff0817e3cc355aa01fe2dd2bfe2,48'd0};
    spi[21] = {48'h2102c33c821f,176'd0};
    for(k=1;k<=21;k=k+1) uart_img[k]=spi[k];
    uart_img[2] = {136'h100d28c10100010000d60301000101099e,88'd0};
    uart_img[3] = {176'h111200000000000000000000000000a0000001016e3d,48'd0};
    uart_img[5] = {176'h1112200000000000000000000000000000c0210386e2,48'd0};
    uart_img[6] = {176'h11123000000000000000000000000000000033047823,48'd0};
    uart_img[7] = {176'h11124000000000000000000000000064190049057e50,48'd0};
    uart_img[8] = {176'h111250000000000000000000000000043c005a061556,48'd0};
    uart_img[9] = {176'h1112600000000000000000000000000000006207f527,48'd0};
    uart_img[10] = {176'h1112700000000000000000000000000000807208cc1c,48'd0};
    uart_img[11] = {176'h1112800030000000ae0030000000ae00000083194f63,48'd0};
    uart_img[12] = {176'h1112900000000000000000000000000002c0910af560,48'd0};
    uart_img[13] = {176'h1112a0000000000000000000000000000000a30b9cdf,48'd0};
    uart_img[14] = {176'h1112b00000000000000000000000003c0400b90c08fc,48'd0};
    uart_img[15] = {176'h1112c0000000000000000000000000048800ca0d55d1,48'd0};
    uart_img[16] = {176'h1112d0000000000000000000000000040080260f9635,48'd0};
    uart_img[17] = {176'h1112e0000000000000000000000000000000d00f8d39,48'd0};
    uart_img[18] = {176'h1112f0000000000000000000000000040080ea0f7093,48'd0};
  end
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
  reg [183:0] result;
  task response(input [7:0] op, input [7:0] length, input [7:0] status);
    reg [7:0] ro,ln,st,b,lo,hi; reg [15:0] crc; integer i; begin
      getbyte(ro); getbyte(ln); getbyte(st);
      if(ro!==(op|8'h80) || ln!==length || st!==status)
        $fatal(1,"response op=%h expected len=%0d st=%h; got %h %h %h",op,length,status,ro,ln,st);
      crc=add_crc(add_crc(add_crc(16'hffff,ro),ln),st); result=0;
      for(i=0;i<length;i=i+1) begin getbyte(b); result[8*i +: 8]=b; crc=add_crc(crc,b); end
      getbyte(lo); getbyte(hi);
      if ((^crc)===1'bx || {hi,lo}!==crc) $fatal(1,"op=%h response CRC",op);
    end
  endtask
  task command(input [223:0] f, input [7:0] st); begin
    send_frame(f); response(f[223:216],(f[223:216]==8'h01)?16:0,st);
  end endtask
  task sample; begin @(posedge clk); #1; end endtask
  task init_session; begin
    @(negedge clk); rst_n=0; stop=0; rr=0; hv=0; nib=0;
    repeat(8) @(negedge clk); rst_n=1; repeat(4) sample();
    if ({uo[7:4],oe,out}!==20'h10000 || `D07H.state!==4'h1) $fatal(1,"reset setup");
  end endtask
  task stat(input [3:0] state_want, input [3:0] flags, input [7:0] why,sticky_why); begin
    command(spi[1],0);
    // STATUS result is little-endian, BIT-packed. STOP needn't erase the
    // historical accepted/armed sizes; neither is an execution permission.
    if (result[7:0]!=={flags,state_want} || result[19:12]!==why || result[27:20]!==sticky_why ||
        result[43:28]!==(flags[0]?16'd256:16'd0) || result[69:65]!==0 || result[100:75]!==0 ||
        (state_want==4'h1 && result[79:44]!==0) ||
        (flags[0] && (result[59:44]!==16'd256 || result[64:60]!==16 || result[74:70]!==16)))
      $fatal(1,"case=%d probe=%d STATUS=%h wanted state=%h flags=%h reason=%h sticky_reason=%h",
             scenario,probe,result[127:0],state_want,flags,why,sticky_why);
  end endtask
  task load_armed(input bit fresh); integer i; begin
    for(i=2;i<=20;i=i+1) command(fresh?uart_img[i]:spi[i],0);
    if ({`D07H.image_valid,`D07H.armed,`D07C.armed,`D07F.executable_valid,`D07F.loading}!==5'b11110 ||
        `D07F.loaded_count!==9'd256 || `D07C.initialized_tx_count!==5'd16 ||
        `D07F.byte_store[11]!==(fresh?8'ha0:8'ha4) || oe!==0 || uo[6]!==0)
      $fatal(1,"case=%d probe=%d expected fully loaded sealed and armed",scenario,probe);
    stat(4'h3,4'b0011,0,0);
  end endtask
  task invalid_metadata; begin
    if ({`D07F.executable_valid,`D07F.loading,`D07F.loaded_count,`D07F.busy,`D07F.response_valid,
         `D07F.record_valid,`D07F.issued_count,`D07F.assembled_count} !== '0)
      $fatal(1,"case=%d probe=%d stale fetch metadata exec=%b loading=%b count=%d",scenario,probe,
             `D07F.executable_valid,`D07F.loading,`D07F.loaded_count);
    if ({`D07H.image_valid,`D07H.armed,`D07C.armed}!==3'b000)
      $fatal(1,"case=%d probe=%d stale host/core permission",scenario,probe);
  end endtask
  // Check every sampled edge throughout STATUS, refused stale command and
  // response drain, not merely final counters. Link activity itself is legal.
  always @(posedge clk) if (guarding) begin
    invalid_metadata();
    if ({`D07H.core_begin,`D07H.core_iwe,`D07H.core_txwe,`D07H.core_seal,`D07H.core_arm,
         `D07H.core_start,`D07H.core_rxre,`D07H.resp_is_start,`D07H.a_op,`D07C.fetch_request,
         `D07F.read_issued,`D07C.fire,`D07C.rx_commit_fire,`D07C.running,`D07C.done,`D07C.fault,
         `D07C.run_ticks,`D07C.consumed_tx,`D07C.rx_count,uo[6],oe,out} !== '0)
      $fatal(1,"case=%d probe=%d work during invalid session",scenario,probe);
  end
  task invalidate_session; begin
    case(scenario)
      WIRE_STOP: begin @(negedge clk); stop=1; sample(); end
      FRAME_STOP: send_frame({32'h7f006805,192'd0}); // returns dispatch posedge+1
      SELECTED_RESET: begin @(negedge clk); rst_n=0; sample(); end // ena held high
    endcase
    invalid_metadata(); // first sampled edge, before any reset/reload can mask a STOP bug
    guarding=1;
    case(scenario)
      WIRE_STOP: begin @(negedge clk); stop=0; sample(); end
      FRAME_STOP: response(8'h7f,0,0);
      SELECTED_RESET: begin repeat(7) sample(); @(negedge clk); rst_n=1; repeat(4) sample(); end
    endcase
  end endtask
  task fresh_start; integer n; begin
    load_armed(1); command(uart_img[21],0); sample();
    if ({uo[6],`D07C.running,oe}!=={2'b11,8'h01}) $fatal(1,"case=%d fresh UART START",scenario);
    n=0;
    while (`D07F.record_valid!==1 && n<32) begin sample(); n=n+1; end
    if (`D07F.record_valid!==1 || `D07F.record_data!==128'h01010000a00000000000000000000000 ||
        `D07C.running!==1 || `D07C.run_ticks===0)
      $fatal(1,"case=%d fresh UART did not fetch its distinct first row",scenario);
  end endtask
  initial begin
    if(!$value$plusargs("CASE=%d",selected)) selected=0;
    if(selected<0 || selected>3) $fatal(1,"+CASE must be 0..3");
    for(scenario=1;scenario<=3;scenario=scenario+1) if(selected==0 || selected==scenario) begin
      // First error is sticky. Independent starting states prevent one BADSTATE
      // from masking a broken arm/start guard or contaminating the positive trial.
      for(probe=0;probe<3;probe=probe+1) begin
        init_session(); load_armed(0); invalidate_session();
        stat(scenario==SELECTED_RESET?4'h1:4'h7,0,scenario==SELECTED_RESET?0:3,0);
        if(probe<2) begin
          command(spi[20+probe],8'h04); // genuine ARM_DATA or C3 3C START, expected BADSTATE
          stat(scenario==SELECTED_RESET?4'h1:4'h7,4'b0100,scenario==SELECTED_RESET?0:3,4);
          repeat(3) sample(); guarding=0;
        end else begin
          guarding=0; fresh_start(); // no intervening reset or RECOVER, including after STOP
        end
        $display("stale_tb case=%0d probe=%0d PASS",scenario,probe);
      end
    end
    $display("stale_tb PASS selected=%0d",selected); $finish;
  end
  initial begin #3000000; $fatal(1,"stale_tb deadline case=%d probe=%d",scenario,probe); end
`undef D07H
`undef D07C
`undef D07F
endmodule
