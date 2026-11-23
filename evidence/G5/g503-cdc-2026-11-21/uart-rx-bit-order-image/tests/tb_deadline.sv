`timescale 1fs/1fs
module tb_deadline;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  reg rx=1;
  wire [7:0] rx_bus={7'b0,rx};
  localparam integer HALF_FS=25002500; // 19.998 MHz period rounded to nearest fs
  always #HALF_FS clk=~clk;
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
  integer edge_number=0, start_edge=-1, run_edge=-1, terminal_edge=-1;
  integer mode, nframes, delay_cycles, i, bitno, check_bound;
  reg [7:0] bytes_in[0:15]; reg [7:0] v;
  integer nwrite=0; reg fire_seen; reg [3:0] dst;
  reg watch=0;
  task reply(input string label_name); reg [7:0] b, ln; integer i; begin
    getbyte(b); getbyte(ln);
    if (ln>23 || $isunknown(ln)) $fatal(1,"malformed result length %h",ln);
    for(i=0;i<ln+3;i=i+1) getbyte(b);
    $display("RESPONSE_END %s %0d",label_name,accepted_edge);
  end endtask
  // Observe transfers independently of generator labels; these are the actual
  // nibbles accepted across the TT interface, sampled BEFORE the active edge.
  always @(posedge clk) begin
    edge_number=edge_number+1;
    if (dut.ui_in[4] && dut.uo_out[4]) $display("REQUEST %0d %h",edge_number,dut.ui_in[3:0]);
    if (dut.ui_in[5] && dut.uo_out[5]) $display("RESPONSE %0d %h",edge_number,dut.uo_out[3:0]);
    fire_seen=dut.dut.core.rx_commit_fire; dst=dut.dut.core.rx_pending_addr;
    if (watch && fire_seen!==1'b0) begin
      if (fire_seen!==1'b1 || run_edge<0 || terminal_edge>=0) $fatal(1,"unexpected commit");
      $display("WRITE %0d %0d %02h %0d",edge_number,dst,dut.dut.core.rx_pending_data,dut.dut.rx_count);
      nwrite=nwrite+1;
    end
    #2; // settled state, no stimulus here
    if(watch) begin
      if(oe!==0 || stop!==0 || rst_n!==1 || ena!==1 || dut.uio_in[7:1]!==0) $fatal(1,"ownership/other pin violation");
      if (dut.dut.rx_count!==nwrite[4:0]) $fatal(1,"count/write disagreement");
      if(fire_seen) $display("RAM %0d %0d %02h %0d",edge_number,dst,dut.dut.core.data_unit.rx_mem[dst],dut.dut.rx_count);
      if(start_edge>=0 && run_edge<0 && uo[6]===1) begin
        run_edge=edge_number; $display("RUN %0d %0d %0d %0d",run_edge,dut.dut.run_ticks,dut.dut.core.rx_capacity,nwrite);
      end
      if (run_edge>=0 && terminal_edge<0) begin
        if (uo[6]===1) begin
          if ({dut.dut.done,dut.dut.fault,dut.dut.reason,uo[7],dut.dut.core.rx_re}!==12'b0) $fatal(1,"running invariant");
        end else begin
          terminal_edge=edge_number;
          $display("TERMINAL %0d %0d %b %b %02h %0d %0d %b %b",terminal_edge,dut.dut.run_ticks,dut.dut.done,dut.dut.fault,dut.dut.reason,nwrite,dut.dut.state,uo[7],uo[6]);
        end
      end
      if(start_edge>=0 && terminal_edge<0 && edge_number>start_edge && (hv!==0 || rr!==0)) $fatal(1,"host intervention");
      if (start_edge>=0 && (edge_number==start_edge+200000 || edge_number==start_edge+202000 || edge_number==start_edge+239976))
        $display("AT_BOUND %0d %0d %0d %b %b %b %02h %0d %0d",edge_number-start_edge,edge_number-run_edge,edge_number,uo[6],dut.dut.done,dut.dut.fault,dut.dut.reason,nwrite,dut.dut.state);
    end
  end
  // Top-level pin change log; no writes to DUT state, no hierarchy in driver.
  always @(dut.uio_in[0]) if ($time>1) $display("P0 %0d %b",$time,dut.uio_in[0]);
  initial begin #1; $display("P0 %0d %b",$time,dut.uio_in[0]); end
  initial begin
    if(!$value$plusargs("mode=%d",mode) || mode<0 || mode>4) $fatal(1,"bad mode");
    nframes=(mode==0)?0:(mode==1)?1:16;
    delay_cycles=mode==3?199976:1000;
    if (mode==4) $readmemh("asymmetric.hex",bytes_in); else $readmemh("peer.hex",bytes_in);
    reset_host(); watch=1;
    `include "prepare.svh"
    start_edge=accepted_edge;
    $display("START_OK %0d %b %b %0d %0d %0d %0d %04h %0d %0d %0d %0d %0d",start_edge,uo[6],dut.dut.core_start,
      dut.dut.state,dut.dut.entry_offset,dut.dut.accepted,dut.dut.declared_len,dut.dut.img_crc,
      dut.dut.m_allow,dut.dut.m_od,dut.dut.m_oe,dut.dut.m_val,dut.dut.armed_rx);
    @(negedge clk); @(negedge clk);
    if (run_edge!=start_edge+1 || edge_number!=run_edge) $fatal(1,"RUN handoff");
    if(nframes>0) begin
      repeat(delay_cycles) @(negedge clk);
      for(i=0;i<nframes;i=i+1) begin
        v=(mode==1)?8'hA5:bytes_in[i];
        rx=0; repeat(174) @(negedge clk);
        for(bitno=0;bitno<8;bitno=bitno+1) begin rx=v[bitno]; repeat(174) @(negedge clk); end
        rx=1; repeat(174) @(negedge clk);
      end
      $display("PEER_END %0d %0d",edge_number,$time);
    end
    // Score the first unsolicited terminal. Observe exact deadline edge for
    // negative cases. No forced STOP/read during RUN, even on a missed bound.
    check_bound=(mode==0)?202000:239976;
    if (mode<2) repeat(start_edge+check_bound-edge_number) @(negedge clk);
    else while(terminal_edge<0 && edge_number<start_edge+check_bound) @(negedge clk);
    $display("BEFORE_STATUS %0d %0d %b %b %b %02h %0d",edge_number,dut.dut.run_ticks,uo[6],dut.dut.done,dut.dut.fault,dut.dut.reason,nwrite);
    repeat(3) @(negedge clk); // let host core-monitor latch the terminal
    `include "status.svh"
    if (terminal_edge>=0 && nwrite>0 && dut.dut.state!=5) begin
      if(nwrite==1) begin
        `include "read1.svh"
      end else if(nwrite==16) begin
        `include "read16.svh"
      end
    end
    @(negedge clk);
    $display("END %0d %b %0d %0d",edge_number,dut.uio_in[0],nwrite,terminal_edge); $finish;
  end
endmodule
