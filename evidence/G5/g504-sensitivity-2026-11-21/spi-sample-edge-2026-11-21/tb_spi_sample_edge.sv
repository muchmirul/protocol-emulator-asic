`timescale 1ns/1ps
module tb_spi_sample_edge;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  reg miso=1;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in({5'b0,miso,2'b0}),.uio_out(out),.uio_oe(oe));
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
  integer t=0, run_entries=0;
  reg run_before;
  reg cs_q=1, sck_q=0;
  integer byte_index=-1, rises=0, launch_at=-1;
  reg [7:0] pattern;
  always @(negedge clk) if (uo[6]) begin
    if (!oe[3] || !oe[0] || !oe[1] || oe[2] !== 0) $fatal(1,"unexpected SPI OE");
    if (cs_q && !out[3]) begin
      byte_index=byte_index+1;
      if (byte_index>=16) $fatal(1,"too many CS windows");
      pattern=8'h80+8'(byte_index);
      rises=0;
      miso=pattern[7];
      $display("LAUNCH %0d %0d %0d %b",t,byte_index,0,miso);
    end else if (!cs_q && out[3]) begin
      if (rises!=8 || launch_at!=-1) $fatal(1,"incomplete byte");
      miso=1;
    end else if (!out[3]) begin
      if (!sck_q && out[0]) rises=rises+1;
      if (sck_q && !out[0] && rises>0 && rises<8) begin
        if (launch_at!=-1) $fatal(1,"overwritten launch");
        launch_at=t+4;
      end
      if (launch_at==t) begin
        miso=pattern[7-rises];
        $display("LAUNCH %0d %0d %0d %b",t,byte_index,rises,miso);
        launch_at=-1;
      end
    end
    cs_q=out[3]; sck_q=out[0];
  end
  wire [7:0] core_pc=dut.dut.core.pc;
  wire selected_shift=dut.dut.core.fire && core_pc==8'h50 && dut.dut.core.serial_shift;
  reg before_cs, before_sck;
  always @(posedge clk) begin
    run_before=uo[6]; before_cs=out[3]; before_sck=out[0];
    if (run_before && selected_shift) begin
      if (out[3]!==0 || (^{miso,dut.dut.core.serial_bit})===1'bx)
        $fatal(1,"invalid RX shift");
      $display("SHIFT %0d %b %b",t+1,miso,dut.dut.core.serial_bit);
    end
    #1;
    if (uo[6] && !run_before) begin run_entries=run_entries+1; t=0; end
    if (run_before) begin
      t=t+1;
      if ((^{uo[6],out[3:0],oe[3:0],miso})===1'bx) $fatal(1,"unknown SPI state");
      if (out[3] !== before_cs && oe[3])
        $display("CS %0d %b %b",t,out[3],out[0]);
      if (!out[3] && out[0] !== before_sck && oe[0])
        $display("SCK %0d %b %b %b",t,out[0],out[1],miso);
    end
  end
  initial begin
    reset_host();
    `include "frames.svh"
    if (run_entries!=1 || byte_index!=15 || oe!==0) $fatal(1,"terminal path incomplete");
    $finish;
  end
endmodule
