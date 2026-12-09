`timescale 1ns/1ps
module tb_timeout;
  localparam integer LIMIT = 65536;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in(8'h00),.uio_out(out),.uio_oe(oe));
  // Edge offsets refer to samples after NBA; inputs only change away from sampling.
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
  task reply; reg [7:0] b,ln; integer i; begin
    getbyte(b); getbyte(ln); getbyte(b);
    // The frozen B17 counts result bytes, followed by two CRC bytes.
    if (ln>24 || b!==0) $fatal(1,"bad setup response len=%h status=%h",ln,b);
    for(i=0; i<ln+2; i=i+1) getbyte(b);
  end endtask

  task discover; begin
    begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h0f); begin_frame(8'h1d);
  end endtask
  task start; begin
    begin_frame(8'h21); begin_frame(8'h02); begin_frame(8'hc3);
    begin_frame(8'h3c); begin_frame(8'h82); begin_frame(8'h1f);
  end endtask
  task blocked(input bit pending_start); begin
    if(uo[7:4] !== 4'b1000 || dut.dut.link_blocked !== 1'b1)
      $fatal(1,"link not blocked: %h",uo);
    if(pending_start && (dut.dut.state !== 4'h7 || dut.dut.image_valid !== 1'b0
        || dut.dut.armed !== 1'b0 || dut.dut.core_start !== 1'b0 || oe !== 0))
      $fatal(1,"START_PENDING was not canceled safely");
  end endtask

  reg [3:0] data;
  reg [7:0] response_byte;
  integer i;
  integer release_cyc;

  initial begin
    // Reach the blocked state (no-progress timeout) with a single partial request.
    reset_host();
    put(4'h0);        // one request nibble accepted; parsing active, no further progress
    tick(LIMIT);      // no-progress timer fires -> link_blocked=1
    blocked(0);
    $display("PROBE: link BLOCKED at +65536 (no-progress timeout reached)");

    // Assert a physical STOP for one cycle, then deassert (same as tb_timeout.sv:85-86).
    @(negedge clk); stop=1; hv=0; rr=0;
    tick(1); @(negedge clk); stop=0; #1;

    // Poll for the host to return to idle; count the release cycles.
    release_cyc=0;
    while (uo[7:4] !== 4'b0001 && release_cyc < 16) begin tick(1); release_cyc=release_cyc+1; end
    if (uo[7:4] !== 4'b0001) $fatal(1,"STOP did not unblock link within 16 cycles: %h", uo);
    $display("PROBE: STOP release -> host idle after %0d tick(s) post-deassert (B17=1, D07-v2 expected 2 via stop_sampled)", release_cyc);

    // Verify the link is genuinely unblocked: DISCOVER must be accepted.
    discover(); reply();
    $display("PROBE: RECOVERY ok - physical STOP restored framing; DISCOVER accepted");
    $display("PASS stop-release probe");
    $finish;
  end
endmodule
