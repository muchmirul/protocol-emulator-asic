`timescale 1ns/1ps
module tb_uart_missing_frame;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  reg rx=1;
  wire [7:0] rx_bus={7'b0,rx};
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in(rx_bus),.uio_out(out),.uio_oe(oe));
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
  integer accepted_edge=0;
  task get(output [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[5] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"response not valid");
    n=uo[3:0]; rr=1;
    @(posedge clk); #1; accepted_edge=edge_number; rr=0;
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
  integer edge_number=0, start_last=-1, run_edge=-1;
  localparam [7:0] PEER_BYTE=8'hA5;
  integer commits=0, i;
  reg fired;
  wire [19:0] flight={uo[6],dut.dut.done,dut.dut.fault,dut.dut.reason,oe,dut.dut.core.rx_re};
  reg watching=0;
  // Edge-change capture at the integrated top input, independent of the peer task.
  always @(dut.uio_in[0]) if ($time>1) $display("PIN ns=%0d value=%b",$time,dut.uio_in[0]);
  initial begin #1; $display("PIN ns=%0d value=%b",$time,dut.uio_in[0]); end
  always @(posedge clk) begin
    edge_number=edge_number+1;
    fired=dut.dut.core.rx_commit_fire;
    if (watching && fired===1'bx) $fatal(1,"unknown commit enable");
    if (watching && fired) begin
      commits=commits+1;
      $display("WRITE edge=%0d addr=%0d data=%02x old_count=%0d",edge_number,dut.dut.core.rx_pending_addr,dut.dut.core.rx_pending_data,dut.dut.rx_count);
    end
    #1;
    if(watching) begin
      if(run_edge<0 && uo[6]===1'b1) begin
        run_edge=edge_number;
        $display("RUN_ENTRY %0d ticks=%0d cap=%0d count=%0d",edge_number,dut.dut.run_ticks,dut.dut.core.rx_capacity,dut.dut.rx_count);
      end
      if(run_edge>=0 && flight !== {1'b1,19'b0}) $fatal(1,"terminal, unknown, OE or read while observing: %h",flight);
      if(dut.dut.rx_count!==commits[4:0]) $fatal(1,"count/commit mismatch");
      if(fired) $display("STORED edge=%0d mem0=%02x new_count=%0d",edge_number,dut.dut.core.data_unit.rx_mem[0],dut.dut.rx_count);
    end
  end
  task snapshot(input integer target); begin
    if (run_edge<0 || edge_number!=run_edge+target || dut.dut.run_ticks!==21'(target))
      $fatal(1,"RUN epoch drift at %0d (edge=%0d run_edge=%0d ticks=%0d)",target,edge_number,run_edge,dut.dut.run_ticks);
    $display("BOUND %0d start_plus=%0d run=%b done=%b fault=%b reason=%0d rx_count=%0d oe=%0d pc=%0d limit_valid=%b limit=%0d",target,edge_number-start_last,uo[6],dut.dut.done,dut.dut.fault,dut.dut.reason,dut.dut.rx_count,oe,dut.dut.core.pc,dut.dut.core.limit_valid,dut.dut.core.L);
  end endtask
  initial begin
    reset_host();
    watching=1;
    `include "load_start.svh"
    start_last=accepted_edge;
    $display("START_ACCEPT %0d run=%b start=%b",start_last,uo[6],dut.dut.core_start);
    // Observe settled values at negedge, without racing the edge monitor.
    @(negedge clk);
    while (run_edge<0 && edge_number<start_last+4) @(negedge clk);
    if (run_edge!=start_last+1 || edge_number!=run_edge) $fatal(1,"unexpected RUN handoff");
    repeat(1000) @(negedge clk);
    rx=0; repeat(174) @(negedge clk);
    for(i=0; i<8; i=i+1) begin rx=PEER_BYTE[i]; repeat(174) @(negedge clk); end
    rx=1; repeat(174) @(negedge clk);
    $display("FRAME_END ns=%0d", $time);
    repeat(239999-1000-1740) @(negedge clk); snapshot(239999);
    @(negedge clk); snapshot(240000);
    repeat(25) @(negedge clk); snapshot(240025);
    `include "status.svh"
    @(negedge clk);
    $display("TAIL ns=%0d edge=%0d commits=%0d value=%b",$time,edge_number,commits,dut.uio_in[0]);
    $finish;
  end
endmodule
