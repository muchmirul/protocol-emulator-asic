`timescale 1ns/1ps
module tb_image_validity;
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
  // The stimulus is generated from the retained UART-TX load frames.
  task load_uart(input bit bad_crc); begin
    `include "load_uart.svh"
  end endtask
  task commit_image(input string label); begin
    `include "commit.svh"
    reply(label);
  end endtask
  task status(input string label); begin
    `include "status.svh"
    reply(label);
  end endtask
  task arm(input string label); begin
    `include "arm.svh"
    reply(label);
  end endtask
  task start(input string label); begin
    `include "start.svh"
    reply(label);
  end endtask
  task recover; begin
    `include "recover.svh"
    reply("recover");
  end endtask

  integer phase=0;
  integer run_entries[0:2];
  integer drive_edges[0:2];
  reg old_run=0, observe=0;
  always @(negedge clk) if(observe) begin
    if(uo[6] === 1'b1 && !old_run) run_entries[phase] = run_entries[phase]+1;
    old_run = uo[6] === 1'b1;
    if(oe !== 8'h00) drive_edges[phase] = drive_edges[phase]+1;
  end
  initial begin
    for(integer i=0; i<3; i=i+1) begin run_entries[i]=0; drive_edges[i]=0; end
    reset_host(); observe=1;
    load_uart(0); commit_image("original_commit"); status("original_ready");
    phase=1;
    load_uart(1); status("replacement_load");
    commit_image("bad_commit"); status("bad_status");
    arm("bad_arm"); start("bad_start");
    tick(30000); status("bad_terminal");
    recover(); status("recovered_empty");
    phase=2;
    load_uart(0); commit_image("reload_commit"); arm("good_arm"); start("good_start");
    tick(30000); status("good_terminal");
    $display("PHASE pre run=%0d drive_edges=%0d",run_entries[0],drive_edges[0]);
    $display("PHASE bad run=%0d drive_edges=%0d",run_entries[1],drive_edges[1]);
    $display("PHASE good run=%0d drive_edges=%0d",run_entries[2],drive_edges[2]);
    $finish;
  end
endmodule
