`timescale 1ns/1ps
// Host-to-core image tests. Inputs sent over the nibble link only.
module image_tb;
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

  integer i, fetches, reads, first_pc, pin_fires; reg checking=0;
  always @(posedge clk) if(checking) begin
    if (`D07C.fetch_accepted) begin fetches=fetches+1; if(fetches==1) first_pc=`D07C.pc; end
    if (`D07C.read_issued) begin
      if(`D07C.read_address<16 || `D07C.read_address>31) $fatal(1,"read outside entry row");
      reads=reads+1;
    end
    if (`D07C.pin_fire) pin_fires=pin_fires+1;
  end
  initial begin
    if(!$value$plusargs("CASE=%d",scenario)) $fatal(1,"need CASE"); reset_session();
    case(scenario)
     0:begin
send_frame(224'h100d28c10101010000ffff0b000b0ad00e0000000000000000000000); response(8'h10,0,8'h05);
      if(`D07H.state!==1 || `D07F.loaded_count!==0) $fatal(1,"257 accepted");
      reset_session();
send_frame(224'h100d28c10120002000ffff0b000b0ad3c80000000000000000000000); response(8'h10,0,8'h09); reset_session();
send_frame(224'h100d28c10120000f00ffff0b000b0a796a0000000000000000000000); response(8'h10,0,8'h09);
      if(`D07H.state!==1 || `D07F.loaded_count!==0 || `D07H.image_valid!==0) $fatal(1,"bad entry");
     end
     1,2,3:begin
      if(scenario==1) begin
send_frame(224'h100d28c101200010001ae30b000b0a47c90000000000000000000000); response(8'h10,0,8'h00);
send_frame(224'h1112000000000000000000000000000800800a00a6e2000000000000); response(8'h11,0,0);
send_frame(224'h1112100000000000000000000000000400801a012088000000000000); response(8'h11,0,0);
transact(19); end else if(scenario==2) begin
send_frame(224'h100d28c101200010006e250b000b0a47740000000000000000000000); response(8'h10,0,8'h00);
send_frame(224'h1112000000000000000000000000000800800a00a6e2000000000000); response(8'h11,0,0);
send_frame(224'h1112100000000000000000000000006400801002544e000000000000); response(8'h11,0,0);
transact(19); end else begin
send_frame(224'h100d28c101200010000d150b000b0a51e90000000000000000000000); response(8'h10,0,8'h00);
send_frame(224'h1112000000000000000000000000000800800a00a6e2000000000000); response(8'h11,0,0);
send_frame(224'h1112100000000000000000000000006400801001377e000000000000); response(8'h11,0,0);
transact(19); end
send_frame(224'h20020000eedd00000000000000000000000000000000000000000000); response(8'h20,0,8'h00);
      if(`D07F.loaded_count!==32 || `D07F.executable_valid!==1 || `D07H.armed!==1) $fatal(1,"setup");
      reads=0;fetches=0;first_pc=-1;pin_fires=0;checking=1;transact(21);
      if(scenario==3) begin
        for(i=0;i<90 && pin_fires==0;i=i+1) @(negedge clk);
        if(pin_fires==0 || fetches<1 || first_pc!=16 || `D07C.running!==1) $fatal(1,"legal GPIO control");
      end else begin
        for(i=0;i<90 && `D07C.done!==1 && `D07C.fault!==1;i=i+1) @(negedge clk);
        if(fetches!=1 || reads!=16 || first_pc!=16 || pin_fires!=0 || oe!==0 ||
           `D07C.reason!==(scenario==1?8'h01:8'h14) || `D07C.done!==(scenario==1) || `D07C.fault!==(scenario==2)) $fatal(1,"wrong span/entry outcome");
      end
      $display("row entry=%0d reads=%0d fetches=%0d reason=%02h pin_fire=%0d OE=%02h",first_pc,reads,fetches,`D07C.reason,pin_fires,oe);
     end
     4:begin // entry starts at 16 but its 16-byte span cannot fit in 17 bytes
send_frame(224'h100d28c1011100100057d00b000b0af6cd0000000000000000000000); response(8'h10,0,8'h00);
send_frame(224'h1112000000000000000000000000000800800a00a6e2000000000000); response(8'h11,0,0);
send_frame(224'h1103100000b867000000000000000000000000000000000000000000); response(8'h11,0,0);

      send_frame(frame[19]); response(8'h12,0,8'h09);
      if(`D07H.image_valid!==0 || `D07H.armed!==0 || oe!==0) $fatal(1,"incomplete entry marked valid");
     end
     default:$fatal(1,"unknown CASE");
    endcase
    $display("PASS image case=%0d",scenario); $finish;
  end
  initial begin #1000000; $fatal(1,"timeout"); end
endmodule
