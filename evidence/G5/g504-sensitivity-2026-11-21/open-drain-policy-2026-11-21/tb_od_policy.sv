`timescale 1ns/1ps
module tb_od_policy;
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
  task reply(input string label); reg [7:0] b, ln; integer i; begin
    $write("REPLY %s", label);
    getbyte(b); $write(" %02x", b);
    getbyte(ln); $write(" %02x", ln);
    if (ln>24 || $isunknown(ln)) $fatal(1,"bad result length %h",ln);
    for(i=0; i<ln+3; i=i+1) begin
      getbyte(b); $write(" %02x", b);
    end
    $display("");
  end endtask
  integer scenario=0;
  integer raises[0:1], lows[0:1], high_drive[0:1];
  reg monitor=0, was_running=0;
  always @(posedge clk) begin
    #1;
    if(monitor) begin
      if ((^{uo[6],oe,out}) === 1'bx) $fatal(1,"unknown top-level observation");
      if(uo[6] && !was_running) raises[scenario]=raises[scenario]+1;
      if(oe[0] && !out[0]) lows[scenario]=lows[scenario]+1;
      if(oe[0] && out[0]) high_drive[scenario]=high_drive[scenario]+1;
      if(oe[7:1]!==0) $fatal(1,"unrelated output drives");
      was_running=uo[6];
    end
  end
  task scenario_frames(input bit illegal); begin
    if(illegal) begin
      `include "bad.svh"
    end else begin
      `include "good.svh"
    end
  end endtask
  initial begin
    for(integer j=0;j<2;j=j+1) begin raises[j]=0; lows[j]=0; high_drive[j]=0; end
    reset_host();
    @(negedge clk); monitor=1;
    scenario_frames(0);
    @(negedge clk); monitor=0;
    reset_host();
    @(negedge clk); scenario=1; monitor=1; was_running=0;
    scenario_frames(1);
    @(negedge clk); monitor=0;
    if(oe!==0) $fatal(1,"terminal fails to release pins");
    for(integer j=0;j<2;j=j+1)
      $display("DRIVE case=%0d run_entries=%0d lows=%0d highs=%0d",j,raises[j],lows[j],high_drive[j]);
    $finish;
  end
endmodule
