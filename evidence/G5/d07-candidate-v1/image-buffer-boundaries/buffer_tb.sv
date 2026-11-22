`timescale 1ns/1ps
// Directed host buffer boundary checks for candidates/d07-v1 (27a4448).
// Top: buffer_tb plus the seven candidate RTL sources; no other bench or files.
// Saved 256B SPI0 image and host frames 0..21: evidence/G5/d07-candidate-v1/stop_tb.sv.
// G1.03 framing and finite buffer/slice contract: docs/interfaces.md.
// No SPI peer timing claims: digital loopback P1 (MOSI) -> P2 (MISO) returns
// the 16 distinct bytes of this image's TX transaction as a known RX pattern.
// Drive only via pads, never initialize DUT RAM. Internal taps are read-only.
module buffer_tb;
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
  task prepare_done;
    integer i; begin
      @(negedge clk); rst_n=0; repeat(8) @(negedge clk); rst_n=1;
      repeat(5) @(negedge clk);
      if(uo[6:4]!==3'b001 || oe!==0 || `H.state!==4'h1) $fatal(1,"reset setup");
      for(i=0;i<=19;i=i+1) saved(i); // wire DISC, STATUS, BEGIN, WRITE*16, COMMIT
      if(`H.armed!==0 || `H.state!==4'h3 || `H.image_valid!==1) $fatal(1,"image not READY");
      saved(20); // Valid TX=16, RX=16, LEN=18.
      if(`H.state!==4'h3 || `H.armed!==1 || `C.armed!==1 || `H.sticky!==0 ||
         `H.armed_tx!==16 || `H.armed_rx!==16 || `D.initialized_tx_count!==16 ||
         `C.armed_rx_capacity!==16) $fatal(1,"capacity ARM");
      for(i=0;i<16;i=i+1) if(`D.tx_mem[i]!==expected_byte(i)) $fatal(1,"ARM tx[%0d]",i);
      saved(21); // START; core start follows final response transfer.
      @(posedge clk); #1; if(uo[6]!==1) $fatal(1,"did not start SPI");
      while(`H.state!==4'h6) @(negedge clk); // bounded by deadline
      if(`C.reason!==1 || `C.done!==1 || `C.fault!==0 || `H.partial_rx!==0 ||
         `D.consumed!==16 || `D.rx_capacity!==16 || `D.rx_count!==16 || oe!==0)
        $fatal(1,"SPI completion counts consumed=%0d capacity=%0d rx=%0d",`D.consumed,`D.rx_capacity,`D.rx_count);
      for(i=0;i<16;i=i+1) if(`D.rx_mem[i]!==expected_byte(i))
        $fatal(1,"SPI loopback byte[%0d]=%h expected=%h",i,`D.rx_mem[i],expected_byte(i));
    end
  endtask
  task good_slice(input integer off, input integer count);
    integer i; begin
      payload[0]=off; payload[1]=count; send_req(8'h22,2); response(8'h22,count,0);
      for(i=0;i<count;i=i+1) if(result[i]!==expected_byte(off+i))
        $fatal(1,"READ_RX offset=%0d byte=%0d got=%h expected=%h",off,i,result[i],expected_byte(off+i));
      if(`D.rx_count!==16) $fatal(1,"READ_RX consumed data");
      $display("READ_RX off=%0d count=%0d checked all bytes and CRC; final=%h",off,count,result[count-1]);
    end
  endtask
  // Start each error trial from DONE with both 16-byte stores initialized via
  // the pads, nonzero validity counts, no arm, and a clean sticky latch. DONE
  // is arm-eligible. Failed re-arm must not clear/reload the prior result.
  // Guard every rising edge (including the request and draining its reply)
  // and sample again after the reply. Sticky error/response staging may change.
  reg guarding=0;
  task unchanged;
    integer i; begin
      if({`H.core_clear,`H.core_begin,`H.core_iwe,`H.core_txwe,`H.core_seal,
          `H.core_arm,`H.core_start,`D.rx_re,`D.rx_commit_fire} !== 9'b0 ||
         `H.state!==4'h6 || `H.image_valid!==1 || `H.partial_rx!==0 ||
         `H.armed!==0 || `C.armed!==0 || `C.running!==0 || `C.done!==1 ||
         `C.reason!==1 || `C.fault!==0 || `H.core_tx_count!==16 ||
         `H.armed_tx!==16 || `H.armed_rx!==16 || `C.armed_rx_capacity!==16 ||
         `D.initialized_tx_count!==16 || `D.consumed!==16 || `D.rx_count!==16 ||
         `D.rx_capacity!==16 || oe!==0)
        $fatal(1,"case=%0d rejected command issued strobe or changed metadata",scenario);
      for(i=0;i<16;i=i+1) if(`D.tx_mem[i]!==expected_byte(i) || `D.rx_mem[i]!==expected_byte(i))
        $fatal(1,"case=%0d rejected command changed TX/RX slot %0d",scenario,i);
    end
  endtask
  always @(posedge clk) if(guarding) unchanged();
  task reject_req(input [7:0] op, input [7:0] len, input [7:0] status);
    begin
      if(`H.sticky!==0 || `H.sticky_reason!==0) $fatal(1,"error case not isolated");
      unchanged(); guarding=1;
      send_req(op,len); response(op,0,status);
      repeat(3) @(negedge clk); unchanged(); guarding=0;
      if(`H.sticky!==1 || `H.sticky_reason!==status || uo[7:4]!==4'b1001)
        $fatal(1,"case=%0d missing sticky reason/aligned idle",scenario);
    end
  endtask
  task bad_arm(input integer declared_tx,input integer rx_cap,input integer supplied_tx,input [7:0] status);
    integer i; begin
      payload[0]=declared_tx; payload[1]=rx_cap;
      // Deliberately unlike the existing RAM contents, even if addr 16 wraps.
      for(i=0;i<supplied_tx;i=i+1) payload[2+i]=~expected_byte(i%16);
      reject_req(8'h20,2+supplied_tx,status);
      $display("ARM_DATA tx=%0d rx=%0d supplied=%0d LEN=%0d status=%h; old DONE buffers unchanged",
               declared_tx,rx_cap,supplied_tx,2+supplied_tx,status);
    end
  endtask
  task bad_slice(input integer off,input integer count);
    begin
      payload[0]=off; payload[1]=count; reject_req(8'h22,2,8'h05);
      $display("READ_RX off=%0d count=%0d RANGE, empty error reply; no core read/count change",off,count);
    end
  endtask
  initial begin
    if(!$value$plusargs("CASE=%d",selected)) selected=0;
    if(selected<0 || selected>6) $fatal(1,"CASE=0 (all) or 1..6");
    for(scenario=1;scenario<=6;scenario=scenario+1) if(selected==0 || selected==scenario) begin
      prepare_done();
      case(scenario)
        1: begin good_slice(0,16); good_slice(15,1); end
        2: bad_arm(17,16,17,8'h02); // consistent LEN=19; exceeds ARM command-specific max 18, not max frame 24
        3: bad_arm(16,17,16,8'h05); // legal LEN=18; RX capacity alone is out of range
        4: bad_arm(17,16,16,8'h02); // malformed ARM payload control: TX count disagrees with LEN=18
        5: bad_slice(15,2);         // starts in range, crosses end
        6: bad_slice(16,1);         // first byte already one past
      endcase
      $display("D07 buffer_tb case=%0d PASS",scenario);
    end
    $display("D07 buffer_tb PASS selected=%0d (directed SPI0 loopback, not a general bounds proof)",selected);
    $finish;
  end
  initial begin #6000000; $fatal(1,"buffer_tb deadline case=%0d state=%h reason=%h",scenario,`H.state,`C.reason); end
`undef H
`undef C
`undef D
endmodule
