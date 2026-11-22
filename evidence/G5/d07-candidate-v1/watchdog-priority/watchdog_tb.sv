`timescale 1ns/1ps
// Near-deadline experiment only. Only direct testbench write to DUT state: run_ticks deposit at negedge.
// Public frame helpers and loopback SPI0 program from ../image-buffer-boundaries/buffer_tb.sv.
module watchdog_tb;
  reg clk=0, rst_n=0, hv=0, rr=0, stop=0; reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.ena(1'b1),.rst_n(rst_n),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),
    .uio_in({5'b0,(out[1] & oe[1]),2'b0}),.uio_out(out),.uio_oe(oe));
`define H dut.dut
`define C dut.dut.core
`define D dut.dut.core.data_unit
  integer selected, scenario;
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

  // Bytewise CCITT-FALSE, init FFFF, wire order CRC low byte then high.
  // Never call the DUT's CRC logic. Check the retained requests' CRCs as well.
  function automatic [15:0] crcbyte(input [15:0] oldcrc, input [7:0] b);
    integer k; reg [15:0] c; begin
      c = oldcrc ^ {b,8'h00};
      for(k=0;k<8;k=k+1) c = c[15] ? ((c<<1)^16'h1021) : (c<<1);
      crcbyte=c;
    end
  endfunction
  reg [7:0] payload[0:23], result[0:22];
  task send_req(input [7:0] op, input [7:0] len);
    integer i; reg [15:0] c; begin
      c=crcbyte(crcbyte(16'hffff,op),len);
      putbyte(op); putbyte(len);
      for(i=0;i<len;i=i+1) begin putbyte(payload[i]); c=crcbyte(c,payload[i]); end
      putbyte(c[7:0]); putbyte(c[15:8]);
    end
  endtask
  task response(input [7:0] op, input [7:0] len, input [7:0] status);
    reg [7:0] ro,ln,st,b,lo,hi; reg [15:0] c; integer i; begin
      getbyte(ro); getbyte(ln); getbyte(st);
      if(ro!==(op|8'h80) || ln!==len || st!==status)
        $fatal(1,"case=%0d op=%h expected len=%0d st=%h got %h %h %h",scenario,op,len,status,ro,ln,st);
      c=crcbyte(crcbyte(crcbyte(16'hffff,ro),ln),st);
      for(i=0;i<len;i=i+1) begin getbyte(b); result[i]=b; c=crcbyte(c,b); end
      getbyte(lo); getbyte(hi);
      if((^c)===1'bx || {hi,lo}!==c) $fatal(1,"case=%0d op=%h response CRC",scenario,op);
    end
  endtask
  task saved(input integer id);
    integer i,len; reg [223:0] f; reg [7:0] b; reg [15:0] c; begin
      f=frame[id]; len=f[215:208]; c=16'hffff;
      for(i=0;i<2+len;i=i+1) begin
        b=f[223-8*i -: 8]; c=crcbyte(c,b); putbyte(b);
      end
      if(c[7:0]!==f[223-8*(2+len) -:8] || c[15:8]!==f[223-8*(3+len) -:8])
        $fatal(1,"saved frame CRC[%0d]",id);
      putbyte(c[7:0]); putbyte(c[15:8]);
      response(f[223:216],id==0 ? 23 : id==1 ? 16 : 0,0);
    end
  endtask
  function automatic [7:0] expected_byte(input integer i);
    expected_byte=frame[20][191-8*i -:8]; // ARM TX data starts at frame byte 4
  endfunction
  integer test_id,i,prior_ticks,expected_ticks; reg [7:0] why; reg [127:0] packed_stat;
  initial begin
    if(!$value$plusargs("CASE=%d",test_id) || test_id<0 || test_id>4) $fatal(1,"bad case");
    scenario=test_id; repeat(8) @(negedge clk); rst_n=1; repeat(5) @(negedge clk);
    for(i=0;i<=19;i=i+1) saved(i);
    payload[0]=16; payload[1]=1; for(i=0;i<16;i=i+1) payload[2+i]=expected_byte(i);
    send_req(8'h20,18); response(8'h20,0,0); saved(21);
    @(posedge clk); #1; if(`C.running!==1 || `C.run_ticks!==0) $fatal(1,"bad START");
    @(negedge clk);
    if(test_id!=0) begin
      while(`D.raw_rx_full!==1) @(negedge clk);
      if(`D.rx_count!==1 || `D.rx_mem[0]!==expected_byte(0) || `D.consumed!==2 || `C.rx_push!==1 || `C.reject_reason!==8'h17) $fatal(1,"no genuine isolated RX overflow");
    end
    prior_ticks=`C.run_ticks;
    if(test_id==0 || test_id==4) `C.run_ticks=21'd1999998;
    else if(test_id==2 || test_id==3) `C.run_ticks=21'd1999999;
    #2;
    if(test_id==0) begin
      if(`C.reject_now!==0 || `C.Now!==1999999) $fatal(1,"early watchdog");
      @(posedge clk); #1; if(`C.running!==1 || `C.run_ticks!==1999999 || `C.reason!==0) $fatal(1,"cycle before watchdog");
      @(negedge clk);
    end
    if(test_id==3) stop=1; #2;
    if(`D.raw_rx_full!==(test_id!=0) || (test_id!=0 && (`C.rx_push!==1 || `D.raw_reason!==8'h17))) $fatal(1,"injection lost real overflow");
    expected_ticks=`C.Now; why=(test_id==1||test_id==4)?8'h17:(test_id==3)?8'h03:8'h10;
    if(test_id!=1 && expected_ticks!==(test_id==4?1999999:2000000)) $fatal(1,"epoch mismatch");
    $display("before edge case=%0d actual prior ticks=%0d Now=%0d STOP=%b overflow=%b reject_reason=%h",test_id,prior_ticks,`C.Now,stop,`D.raw_rx_full,`C.reject_reason);
    @(posedge clk); #1;
    $display("after edge ticks=%d running=%b fault=%b reason=%h OE=%h rx=%d consumed=%d",`C.run_ticks,`C.running,`C.fault,`C.reason,oe,`D.rx_count,`D.consumed);
    if(`C.running!==0 || `C.reason!==why || `C.fault!==(test_id!=3) || `C.done!==0 || oe!==0 || `C.run_ticks!==expected_ticks) $fatal(1,"terminal expected %h",why);
    @(negedge clk); stop=0; repeat(4) @(negedge clk);
    saved(1); for(i=0;i<16;i=i+1) packed_stat[8*i+:8]=result[i];
    $display("STATUS state=%h reason=%h ticks=%d partial=%b valid=%b rx=%d",packed_stat[3:0],packed_stat[19:12],packed_stat[100:80],packed_stat[7],packed_stat[4],packed_stat[79:75]);
    if(packed_stat[3:0]!==(test_id==3?4'h7:4'h8) || packed_stat[19:12]!==why || packed_stat[100:80]!==expected_ticks || packed_stat[7]!==1 || packed_stat[6:5]!==0 || packed_stat[79:75]!==(test_id!=0?1:0)) $fatal(1,"bad terminal STATUS");
    if(test_id!=0) begin
      payload[0]=0;payload[1]=1;send_req(8'h22,2);response(8'h22,1,0);
      if(result[0]!==expected_byte(0) || `D.rx_count!==1 || `D.consumed!==2) $fatal(1,"prefix corrupted");
    end
    if(`C.running!==0 || `C.reason!==why || oe!==0 || `C.run_ticks!==expected_ticks) $fatal(1,"terminal not held");
    $display("PASS case %0d",test_id); $finish;
  end
  initial begin #1000000; $fatal(1,"deadline case=%d",test_id); end
endmodule
