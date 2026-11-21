`timescale 1ns/1ps
module tb_uart_sample_shift;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  reg rx_pin=1;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in({7'b0,rx_pin}),.uio_out(out),.uio_oe(oe));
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
  wire [7:0] core_pc=dut.dut.core.pc;
  wire selected_shift=dut.dut.core.fire && core_pc==8'h40 && dut.dut.core.serial_shift;
  integer run_tick=0, run_entries=0;
  bit run_before;
  always @(posedge clk) begin
    run_before=uo[6];
    if (run_before && selected_shift) begin
      if ((^{rx_pin,dut.dut.core.serial_bit})===1'bx) $fatal(1,"unknown receive value");
      $display("SHIFT %0d %b %b",run_tick+1,rx_pin,dut.dut.core.serial_bit);
    end
    #1;
    if (uo[6] && !run_before) begin run_entries=run_entries+1; run_tick=0; end
    if (run_before) run_tick=run_tick+1;
    if ((run_before || uo[6]) && oe!==0) $fatal(1,"unexpected output drive on RX-only workload");
  end
  task launch(input integer octet, cell_index,input bit value); begin
    rx_pin=value;
    $display("CELL %0d %0d %0d %b",run_tick,octet,cell_index,value);
    repeat(173) @(negedge clk);
  end endtask
  bit peer_done=0;
  reg [7:0] sent[0:15];
  initial begin
    `include "peer.svh"
    wait (uo[6]===1'b1);
    repeat(300) @(negedge clk);
    for (integer i=0; i<16; i=i+1) begin
      launch(i,0,0);
      for (integer j=0; j<8; j=j+1) launch(i,j+1,sent[i][7-j]);
      launch(i,9,1);
    end
    peer_done=1;
  end
  initial begin
    reset_host();
    `include "frames.svh"
    if (run_entries!=1 || !peer_done || oe!==0 || uo[6]!==0) $fatal(1,"incomplete run");
    $finish;
  end
endmodule
