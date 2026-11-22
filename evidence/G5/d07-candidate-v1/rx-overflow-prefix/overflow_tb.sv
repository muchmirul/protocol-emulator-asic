`timescale 1ns/1ps
// Directed host buffer boundary checks for candidates/d07-v1 (27a4448).
// Top: overflow_tb plus the seven candidate RTL sources; no other bench or files.
// Saved 256B SPI0 image and host frames 0..21: evidence/G5/d07-candidate-v1/stop_tb.sv.
// G1.03 framing and finite buffer/slice contract: docs/interfaces.md.
// No SPI peer timing claims: digital loopback P1 (MOSI) -> P2 (MISO) returns
// the 16 distinct bytes of this image's TX transaction as a known RX pattern.
// Drive only via pads, never initialize DUT RAM. Internal taps are read-only.
module overflow_tb;
  reg clk=0, rst_n=0, hv=0, rr=0; reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.ena(1'b1),.rst_n(rst_n),
    .ui_in({2'b0,rr,hv,nib}),.uo_out(uo),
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
  integer cap, mode, i, commits=0, reads=0, overflows=0;
  reg monitor=0, frozen=0; reg [127:0] bits; reg [4:0] snap_consumed; reg bad_image,bad_empty;
  always @(posedge clk) begin
    if(monitor && `D.raw_rx_full && `C.running) begin
      overflows=overflows+1;
      if(`D.rx_commit_fire!==0 || `D.action_fire!==0 || `D.rx_count!==cap) $fatal(1,"overflow not vetoed");
    end
    if(monitor && `D.rx_commit_fire) begin
      if(commits>=cap || `D.rx_pending_addr!==commits[3:0] || `D.rx_pending_data!==expected_byte(commits)) $fatal(1,"wrong RX commit");
      commits=commits+1;
    end
    if(`D.rx_re) begin
      if(`D.rx_read_valid!==1 || `D.rx_addr>=cap) $fatal(1,"read uninitialized byte");
      reads=reads+1;
    end
    if(frozen && (`D.rx_count!==cap || `D.consumed!==snap_consumed || `C.running!==0 || oe!==0 || `D.rx_commit_fire!==0)) $fatal(1,"post-terminal effects");
  end
  task stat; integer b; begin saved(1); for(b=0;b<16;b=b+1) bits[8*b+:8]=result[b]; end endtask
  task slice(input integer off,input integer n,input [7:0] st);
    integer k,prev; begin prev=reads; payload[0]=off; payload[1]=n; send_req(8'h22,2); response(8'h22,st==0?n:0,st);
      if(st==0) for(k=0;k<n;k=k+1) if(result[k]!==expected_byte(off+k)) $fatal(1,"wrong wire byte");
      if(reads-prev!==(st==0?n:0)) $fatal(1,"unexpected RAM read count");
      $display("READ_RX off=%0d len=%0d status=%02h RAM_reads=%0d",off,n,st,reads-prev);
    end
  endtask
  initial begin
    if(!$value$plusargs("CAP=%d",cap) || !(cap==0||cap==1||cap==15||cap==16)) $fatal(1,"CAP");
    if(!$value$plusargs("MODE=%d",mode) || mode>2 || mode<0) $fatal(1,"MODE=0 prefix only,1 fault image,2 EMPTY count");
    scenario=cap; repeat(8) @(negedge clk); rst_n=1; repeat(5) @(negedge clk);
    for(i=0;i<=19;i=i+1) saved(i);
    payload[0]=16; payload[1]=cap; for(i=0;i<16;i=i+1) payload[2+i]=expected_byte(i);
    send_req(8'h20,18); response(8'h20,0,0); monitor=1; saved(21);
    @(posedge clk); #1; if(!`C.running) $fatal(1,"no start");
    while(`H.state!==(cap==16?4'h6:4'h8)) @(negedge clk);
    if(`C.reason!==(cap==16?8'h01:8'h17) || `C.fault!==(cap!=16) || commits!=cap || overflows!=(cap==16?0:1) || `D.consumed!==(cap==16?16:cap+1) || `H.armed!==0 || `C.armed!==0) $fatal(1,"terminal integrity cap=%d commits=%d overflows=%d consumed=%d",cap,commits,overflows,`D.consumed);
    snap_consumed=`D.consumed; frozen=1; stat();
    if(bits[3:0]!==(cap==16?4'h6:4'h8) || bits[7]!==(cap!=16) || bits[6:5]!==0 || bits[27:12]!==(cap==16?16'h1:16'h17) || bits[79:75]!==cap || bits[74:70]!==cap || bits[69:65]!==snap_consumed || bits[64:60]!==16) $fatal(1,"wrong terminal STATUS");
    bad_image=bits[4]!==(cap==16);
    $display("terminal cap=%0d state=%h reason=%h valid=%b armed=%b partial=%b TX_consumed=%d RX_count=%d commit_edges=%d overflow_edges=%d",cap,bits[3:0],bits[19:12],bits[4],bits[5],bits[7],snap_consumed,bits[79:75],commits,overflows);
    if(cap>0) begin slice(0,cap,0); slice(cap-1,1,0); end
    slice(cap,1,cap==0?8'h0f:8'h05); stat();
    if(bits[27:20]!==(cap==0?8'h0f:8'h05) || bits[19:12]!==(cap==16?8'h01:8'h17) || bits[79:75]!==cap) $fatal(1,"read rejection changed terminal metadata");
    frozen=0; send_req(2,0); response(2,0,0); stat();
    $display("after RECOVER: state=%h flags=%h accepted=%d init_TX=%d consumed_TX=%d RX_capacity=%d RX_count=%d core_init_TX=%d core_capacity=%d core_rx_count=%d",bits[3:0],bits[7:4],bits[59:44],bits[64:60],bits[69:65],bits[74:70],bits[79:75],`D.initialized_tx_count,`D.rx_capacity,`D.rx_count);
    if(bits[59:0]!==60'h1 || bits[79:75]!==0 || bits[69:65]!==0 || `D.initialized_tx_count!==0 || `D.rx_capacity!==0 || `D.rx_count!==0 || oe!==0) $fatal(1,"recovery validity");
    bad_empty=(bits[64:60]!==0 || bits[74:70]!==0);
    slice(0,1,8'h04);
    if(mode==1 && bad_image) $fatal(1,"FAULT: image-valid not revoked");
    if(mode==2 && bad_empty) $fatal(1,"EMPTY: stale TX count/RX capacity in STATUS after RECOVER");
    $display("PASS cap=%d mode=%d",cap,mode); $finish;
  end
  initial begin #1000000; $fatal(1,"deadline cap=%d mode=%d",cap,mode); end
endmodule
