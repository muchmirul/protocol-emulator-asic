
module top(input clk, input [7:0] b, output wire [7:0] o, output wire bad);
  inner u1 (.clk(clk), .b(b), .out(o));
  wire [7:0] w = u1.out;
  assign bad = (w != b);
endmodule
