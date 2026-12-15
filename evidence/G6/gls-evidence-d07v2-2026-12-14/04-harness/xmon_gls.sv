`timescale 1ns/1ps
// G6.05 pin-level X-escape monitor (harness addition, disclosed in report).
// Scope: DUT-visible pins uo_out/uio_out/uio_oe and the pad net. Any X/Z
// sampled at negedge clk after reset release (+2-cycle settle) prints
// XMON-FAIL (auto-FAIL per the plan's evidence contract). Internal-node
// X escape is NOT covered: netlist internal names are unmapped, so this
// monitor catches only X that reaches a pin. Abort after 20 events.
module xmon_gls(input clk, input rst_n,
                input [7:0] uo_out, input [7:0] uio_out, input [7:0] uio_oe,
                input [7:0] pad);
  reg released = 0;
  integer settle = 0;
  integer xerrs = 0;
  always @(posedge clk) begin
    if (rst_n === 1'b1) begin
      if (!released) begin settle = settle + 1; if (settle > 2) released <= 1; end
    end else begin released <= 0; settle <= 0; end
  end
  always @(negedge clk) begin
    if (released === 1'b1) begin
      if (^uo_out === 1'bx || ^uio_out === 1'bx || ^uio_oe === 1'bx || ^pad === 1'bx) begin
        xerrs = xerrs + 1;
        $display("XMON-FAIL t=%0t uo=%b uio_out=%b uio_oe=%b pad=%b", $time, uo_out, uio_out, uio_oe, pad);
        if (xerrs > 20) begin $display("XMON-FAIL: aborting after >20 X events"); $fatal(1, "xmon"); end
      end
    end
  end
endmodule
