`timescale 1ns/1ps
// Untimed SPI loopback at pins; settled STATUS in the candidate G3 layout.
module wire_tb;
  reg clk=0, rst_n=0, hv=0, rr=0; reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.ena(1'b1),.rst_n(rst_n),
    .ui_in({2'b0,rr,hv,nib}),.uo_out(uo),
    .uio_in({5'b0,(out[1] & oe[1]),2'b0}),.uio_out(out),.uio_oe(oe));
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
  reg [7:0] last_status;
  task response(input [7:0] op, input [7:0] len, input [8:0] status);
    reg [7:0] ro,ln,st,b,lo,hi; reg [15:0] c; integer i; begin
      getbyte(ro); getbyte(ln); getbyte(st);
      last_status=st;
      if((^st)===1'bx || ro!==(op|8'h80) || ln!==len || (status<256 && st!==status[7:0]))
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
  localparam [223:0] GOOD_BEGIN=224'h100d28c101200010001ae30b000b0a47c90000000000000000000000;
  localparam [223:0] ROW0=224'h1112000000000000000000000000000800800a00a6e2000000000000;
  localparam [223:0] ROW1=224'h1112100000000000000000000000000400801a012088000000000000;
  localparam [223:0] BAD_CRC_BEGIN=224'h100d28c101200010005cba0b000b0af8930000000000000000000000;
  localparam [223:0] BAD_SPAN_BEGIN=224'h100d28c101200010006e250b000b0a47740000000000000000000000;
  localparam [223:0] BAD_SUCCESSOR=224'h1112100000000000000000000000006400801002544e000000000000;
  localparam [223:0] SHORT_BEGIN_16=224'h100d28c1011100100057d00b000b0af6cd0000000000000000000000;
  localparam [223:0] SHORT_BEGIN_0=224'h100d28c1011100000057d00b000b0a42f00000000000000000000000;
  localparam [223:0] LAST_BYTE=224'h1103100000b867000000000000000000000000000000000000000000;
  localparam [223:0] EMPTY_ARM=224'h20020000eedd00000000000000000000000000000000000000000000;
  localparam [223:0] RECOVER=224'h02006d7b000000000000000000000000000000000000000000000000;

  reg [127:0] bits; reg guard_idle=0, ran=0; integer i,cap; reg [4:0] old_tx,old_rx; reg [7:0] rejected;
  always @(posedge clk) begin
    if(rst_n && uo[6]===1) ran=1;
    if(guard_idle && {uo[6],oe}!==9'b0) $fatal(1,"unexpected external run/drive");
  end
  task packed_cmd(input [223:0] f, input [8:0] code);
    integer b,n; begin n=f[215:208];
      for(b=0;b<4+n;b=b+1) putbyte(f[223-b*8 -:8]); response(f[223:216],0,code);
    end
  endtask
  task snapshot; integer j; begin
    saved(1); for(j=0;j<16;j=j+1) bits[j*8+:8]=result[j];
    $display("STAT state=%h flags=%h reason=%02h sticky=%02h accepted=%0d init_tx=%0d consumed=%0d cap=%0d rx=%0d",bits[3:0],bits[7:4],bits[19:12],bits[27:20],bits[59:44],bits[64:60],bits[69:65],bits[74:70],bits[79:75]);
  end endtask
  task settled; integer k; begin
    for(k=0;k<15000 && !ran;k=k+1) @(negedge clk);
    if(!ran) $fatal(1,"no external RUN");
    for(k=0;k<15000 && uo[6]!==0;k=k+1) @(negedge clk);
    if(uo[6]!==0 || oe!==0) $fatal(1,"run did not finish or release");
    repeat(3) @(negedge clk);
  end endtask
  task valid_end; begin
    packed_cmd(GOOD_BEGIN,0); packed_cmd(ROW0,0); packed_cmd(ROW1,0); saved(19);
    packed_cmd(EMPTY_ARM,0); ran=0; saved(21); settled(); snapshot();
    if(bits[27:0]!==28'h0001016) $fatal(1,"expected DONE valid + END");
  end endtask
  task run_spi(input integer c); integer j; begin
    for(j=2;j<=19;j=j+1) saved(j);
    payload[0]=16;payload[1]=c;for(j=0;j<16;j=j+1)payload[2+j]=expected_byte(j);
    send_req(8'h20,18);response(8'h20,0,0);ran=0;saved(21);settled();snapshot();
    if(bits[3:0] !== (c==16?4'h6:4'h8) || bits[19:12] !== (c==16?8'h01:8'h17) || bits[79:75]!==c || bits[74:70]!==c || bits[64:60]!==16 || bits[7]!==(c!=16)) $fatal(1,"SPI setup");
    payload[0]=0; payload[1]=c; send_req(8'h22,2);response(8'h22,c,0);
    for(j=0;j<c;j=j+1) if(result[j]!==expected_byte(j)) $fatal(1,"wrong SPI prefix[%0d]",j);
  end endtask
  initial begin
    if(!$value$plusargs("CASE=%d",scenario) || scenario<0 || scenario>9) $fatal(1,"CASE=0..9");
    repeat(8) @(negedge clk); rst_n=1; repeat(5) @(negedge clk); snapshot();
    if(bits!==128'h1 || oe!==0) $fatal(1,"not reset EMPTY");
    case(scenario)
      0,1: begin
        guard_idle=1;
        packed_cmd(scenario==0?SHORT_BEGIN_0:SHORT_BEGIN_16,256);
        if(last_status==0) begin
          packed_cmd(ROW0,0);packed_cmd(LAST_BYTE,0);packed_cmd(frame[19],256);
          if(last_status==0) $fatal(1,"ROW: unusable 17-byte image received COMMIT OK");
          if(last_status!=5 && !(scenario==1 && last_status==9)) $fatal(1,"unexpected whole-row rejection code %h",last_status);
          rejected=last_status; snapshot(); if(bits[3:0]!==8 || bits[5:4]!==0 || bits[6]!==1 || bits[19:12]!==8'h19 || bits[27:20]!==rejected) $fatal(1,"semantic rejection not diagnosed");
        end else begin
          if(last_status!=5 && !(scenario==1 && last_status==9)) $fatal(1,"unexpected early rejection %h",last_status);
          rejected=last_status; snapshot(); if(bits[3:0]!==1 || bits[5:4]!==0 || bits[6]!==1 || bits[19:12]!==0 || bits[59:44]!==0 || bits[27:20]!==rejected) $fatal(1,"BEGIN rejection changed load");
        end
        packed_cmd(EMPTY_ARM,4);packed_cmd(frame[21],4);
      end
      2: begin
        packed_cmd(BAD_SPAN_BEGIN,0);packed_cmd(ROW0,0);packed_cmd(BAD_SUCCESSOR,0);saved(19);packed_cmd(EMPTY_ARM,0);saved(21);settled();guard_idle=1;snapshot();
        if(bits[3:0]!==8 || bits[19:12]!==8'h14 || bits[7]!==1) $fatal(1,"not an address FAULT");
        if(bits[5:4]!==0) $fatal(1,"FAULT_VALID: image or arm remains advertised");
        packed_cmd(frame[21],4);
      end
      3,4: begin
        guard_idle=1;packed_cmd(BAD_CRC_BEGIN,0);packed_cmd(ROW0,0);
        if(scenario==4) packed_cmd(ROW1,0);
        packed_cmd(frame[19],scenario==3?7:8);snapshot();
        if(bits[3:0]!==8 || bits[7:4]!==4 || bits[27:20]!==(scenario==3?7:8)) $fatal(1,"status/sticky mismatch");
        if(bits[19:12]!==8'h19) $fatal(1,"LOAD_REASON: missing LOAD_INVALID");
      end
      5: begin
        run_spi(16);guard_idle=1;packed_cmd(RECOVER,0);snapshot();
        if(bits[59:0]!==60'h1 || bits[79:75]!==0 || bits[69:65]!==0) $fatal(1,"expected EMPTY and zero valid data");
        old_tx=bits[64:60];old_rx=bits[74:70];payload[0]=0;payload[1]=1;send_req(8'h22,2);response(8'h22,0,4);
        if(old_tx!==0 || old_rx!==0) $fatal(1,"RECOVER_COUNTS: stale counts on wire");
      end
      6: valid_end();
      7: begin guard_idle=1;packed_cmd(BAD_CRC_BEGIN,0);packed_cmd(ROW0,0);
        payload[0]=8'h77;send_req(8'h12,1);response(8'h12,0,2);snapshot();
        if(bits[3:0]!==2 || bits[7:4]!==4 || bits[19:12]!==0 || bits[27:20]!==2 || bits[59:44]!==16) $fatal(1,"transport rejection changed image/state");end
      8: begin run_spi(15);payload[0]=15;payload[1]=1;send_req(8'h22,2);response(8'h22,0,5);end
      9: begin run_spi(16);packed_cmd(RECOVER,0);valid_end();end
    endcase
    $display("PASS wire case=%0d",scenario);$finish;
  end
  initial begin #1500000;$fatal(1,"bench deadline");end
endmodule
