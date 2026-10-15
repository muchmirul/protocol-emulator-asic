`default_nettype none
`timescale 1ns / 1ps

module counter_debug_tb;
  reg clk = 0;
  reg rst_n = 0;
  wire [7:0] uo_out, uio_out, uio_oe;

  tt_um_muchmirul_js_challenge user_project (
    .ui_in(8'd0), .uo_out(uo_out), .uio_in(8'd0),
    .uio_out(uio_out), .uio_oe(uio_oe),
    .ena(1'b1), .clk(clk), .rst_n(rst_n)
  );

  task cycle(input [7:0] expected);
    begin
      clk = 0;
      #5000;
      clk = 1;
      #5000;
      if (uo_out !== expected || uio_out !== 0 || uio_oe !== 0)
        $fatal(1, "Expected count %0d, got %0d", expected, uo_out);
    end
  endtask

  integer edge_index;
  initial begin
    $dumpfile("trace.vcd");
    $dumpvars(0, counter_debug_tb);
    cycle(0);
    cycle(0);
    rst_n = 1;
    for (edge_index = 1; edge_index <= 257; edge_index = edge_index + 1)
      cycle(edge_index % 256);
    clk = 0;
    rst_n = 0;
    #5000;
    if (uo_out !== 1)
      $fatal(1, "Synchronous reset changed output without rising edge");
    cycle(0);
    cycle(0);
    rst_n = 1;
    cycle(1);
    cycle(2);
    $display("G0.03 debug harness: reset, counting and wraparound PASS");
    $finish;
  end
endmodule
