`timescale 1ns/1ps
// G5.03 Option B — LEN-fix verification bench (candidate-only).
// Drives the fixed D07-v2 with DISCOVER/STATUS/rejected-op and captures each
// raw response byte stream for the documented G1.03 sec.4 adapter check.
// No DUT modification; reads only the ui_in/uo_out wire.
module tb_lenfix;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in(8'h00),.uio_out(out),.uio_oe(oe));
  task tick(input integer count); begin
    repeat(count) @(posedge clk);
    #1;
  end endtask
  task reset_host; begin
    @(negedge clk); rst_n=0; hv=0; rr=0; stop=0;
    tick(6); @(negedge clk); rst_n=1;
    tick(5);
    if(uo[7:4] !== 4'b0001) $fatal(1,"host not idle after reset: %h",uo);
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
  task begin_frame(input [7:0] b); begin put(b[3:0]); put(b[7:4]); end endtask
  // Read a full documented response: OPCODE|0x80, LEN, then LEN+2 more bytes
  // (STATUS + (LEN-1) RESULT + CRC_LO + CRC_HI). Total = LEN+4.
  task read_reply(input string tag); reg [7:0] b,op,ln; integer i; begin
    getbyte(op); getbyte(ln);
    if(ln < 8'd1 || ln > 8'd24) $fatal(1,"%s: illegal LEN=%0d",tag,ln);
    $write("REPLY %s %02x %02x", tag, op, ln);
    for(i=0; i<ln+2; i=i+1) begin getbyte(b); $write(" %02x", b); end
    $write("\n");
  end endtask
  initial begin
    reset_host();
    // DISCOVER (op=0x00, len=0) -> d_len=23, documented LEN=24
    begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h0f); begin_frame(8'h1d);
    read_reply("DISC");
    // STATUS (op=0x01, len=0) -> d_len=16, documented LEN=17
    begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h3e); begin_frame(8'h2e);
    read_reply("STAT");
    // Invalid opcode 0x30 -> BAD_OPCODE, d_len=0, documented LEN=1
    begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h9a); begin_frame(8'h18);
    read_reply("REJ");
    $display("PASS lenfix reply capture");
    $finish;
  end
endmodule
