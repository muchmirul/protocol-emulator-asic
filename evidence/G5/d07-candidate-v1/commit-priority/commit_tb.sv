`timescale 1ns/1ps
// Compare response codes and independently decoded STATUS reason in candidate G3 packed layout.
module commit_tb;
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
  reg [7:0] result0; reg [127:0] status_bits;
  task response(input [7:0] op, input [7:0] length, input [7:0] status);
    reg [7:0] ro,ln,st,b,lo,hi; reg [15:0] crc; integer i; begin
      getbyte(ro); getbyte(ln); getbyte(st);
      if(ro!==(op|8'h80) || ln!==length || st!==status)
        $fatal(1,"response op=%h expected len=%0d st=%h; got %h %h %h",op,length,status,ro,ln,st);
      crc=add_crc(add_crc(add_crc(16'hffff,ro),ln),st); result0=0;
      for(i=0;i<length;i=i+1) begin getbyte(b); if(i==0) result0=b; if(i<16) status_bits[i*8 +: 8]=b; crc=add_crc(crc,b); end
      getbyte(lo); getbyte(hi);
      if ((^crc)===1'bx || {hi,lo}!==crc) $fatal(1,"op=%h response CRC",op);
    end
  endtask
  task transact(input integer id); begin
    send_frame(frame[id]); response(frame[id][223:216],(id==0)?23:(id==1)?16:0,0);
  end endtask

  localparam [223:0] BEG_OK=224'h100d28c101200010001ae30b000b0a47c90000000000000000000000, BEG_WRONG=224'h100d28c101200010005cba0b000b0af8930000000000000000000000,
   ROW0=224'h1112000000000000000000000000000800800a00a6e2000000000000, ROW1=224'h1112100000000000000000000000000400801a012088000000000000,
   BADFRAME=224'h120177dedd0000000000000000000000000000000000000000000000, BADLEN=224'h120177dedc0000000000000000000000000000000000000000000000,
   RECOVER=224'h02006d7b000000000000000000000000000000000000000000000000, ARM_ZERO=224'h20020000eedd00000000000000000000000000000000000000000000;
  reg guarding=0; integer active_cycles=0, core_cmds=0; reg sem;
  always @(posedge clk) if(guarding) begin
    if({oe,`D07C.running,`D07C.fetch_accepted,`D07C.read_issued,`D07C.rx_commit_fire} !== '0) active_cycles=active_cycles+1;
    if({`D07H.core_iwe,`D07H.core_begin,`D07H.core_arm,`D07H.core_start,`D07H.core_txwe,`D07H.core_seal} !== '0) core_cmds=core_cmds+1;
  end
  reg [7:0] wanted_rsp, wanted_sticky, wanted_reason; reg [3:0] wanted_state, wanted_flags;
  reg [15:0] pre_accept,pre_count; reg [223:0] commit_request; reg reason_fail;
  initial begin
    if(!$value$plusargs("CASE=%d",scenario) || scenario<0 || scenario>6) $fatal(1,"bad CASE");
    reset_session();
    if(scenario!=2) begin
      send_frame((scenario<=4)?BEG_WRONG:BEG_OK); response(8'h10,0,0);
      send_frame(ROW0);response(8'h11,0,0);
      if(scenario>=4) begin send_frame(ROW1);response(8'h11,0,0);end
    end
    if(scenario==6) begin send_frame(BADLEN);response(8'h12,0,8'h02);end
    @(negedge clk); pre_accept=`D07H.accepted;pre_count=`D07F.loaded_count;
    if(pre_accept!==(scenario==2?16'd0:(scenario<4?16'd16:16'd32)) || pre_count!==pre_accept ||
       `D07H.image_valid!==0 || `D07F.executable_valid!==0 || `D07H.armed!==0 || `D07C.running!==0 ||
       `D07H.state!==(scenario==2?4'h1:4'h2)) $fatal(1,"wrong starting state");
    if(scenario!=2 && ((scenario<=4 && `D07H.img_crc===`D07H.crc_stored) ||
       (scenario>=5 && `D07H.img_crc!==`D07H.crc_stored))) $fatal(1,"wrong CRC precondition");
    sem=(scenario==3||scenario==4); wanted_reason=sem?8'h19:0;
    commit_request=(scenario==0)?BADFRAME:(scenario==1)?BADLEN:frame[19];
    case(scenario)
      0:wanted_rsp=3; 1:wanted_rsp=2; 2,6:wanted_rsp=4; 3:wanted_rsp=7; 4:wanted_rsp=8; 5:wanted_rsp=0;
    endcase
    wanted_state=sem?4'h8:(scenario==5?4'h3:(scenario==2?4'h1:4'h2));
    wanted_sticky=scenario==6?8'h02:wanted_rsp; wanted_flags=scenario==5?4'h1:4'h4;
    guarding=1; send_frame(commit_request);response(8'h12,0,wanted_rsp);
    send_frame(frame[1]);response(8'h01,16,0);
    $display("case=%0d accepted=%0d core_loaded=%0d resp=%02h status_state=%h flags=%h reason=%02h sticky=%02h actual_crc=%h declared_crc=%h exec=%b arm=%b work_edges=%0d command_edges=%0d",scenario,pre_accept,pre_count,wanted_rsp,status_bits[3:0],status_bits[7:4],status_bits[19:12],status_bits[27:20],`D07H.img_crc,`D07H.crc_stored,`D07F.executable_valid,`D07H.armed,active_cycles,core_cmds);
    if(status_bits[3:0]!==wanted_state || status_bits[11:4]!=={4'h0,wanted_flags} || status_bits[27:20]!==wanted_sticky || `D07H.armed!==0 || `D07C.armed!==0 || `D07F.executable_valid!==0 || `D07H.accepted!==pre_accept || `D07F.loaded_count!==pre_count || core_cmds!=0 || active_cycles!=0) $fatal(1,"status/commit side effects");
    reason_fail=(status_bits[19:12]!==wanted_reason);
    guarding=0;
    if(scenario==5) begin
      send_frame(ARM_ZERO); response(8'h20,0,0); transact(21);
      repeat(60) @(negedge clk);
      if(`D07C.done!==1 || `D07C.reason!==8'h01 || `D07H.state!==4'h6 || oe!==0) $fatal(1,"positive end");
      $display("positive control: fresh ARM/START ran entry row to END 01");
    end else begin
      send_frame(RECOVER); response(8'h02,0,0); transact(1);
      if(status_bits[27:0]!==28'h1 || `D07F.loaded_count!==0 || `D07F.executable_valid!==0 || oe!==0) $fatal(1,"RECOVER failed");
      $display("RECOVER restored EMPTY with clear flags/reasons");
    end
    if(reason_fail) $fatal(1,"wire STATUS execution-reason mismatch: expected=%02h (see preceding snapshot)",wanted_reason);
    $display("PASS case=%0d",scenario); $finish;
  end
  initial begin #1000000; $fatal(1,"deadline"); end
endmodule
