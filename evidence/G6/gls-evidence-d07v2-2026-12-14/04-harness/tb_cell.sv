`timescale 1ns/10ps
module tb_cell;
  reg CLK=0, D=0, RESET_B=0;
  wire Q;
  sg13cmos5l_dfrbpq_1 dut (.Q(Q), .CLK(CLK), .D(D), .RESET_B(RESET_B));
  always #25 CLK = ~CLK;
  integer errs=0;
  initial begin
    // reset asserted
    #10;
    if (Q !== 1'b0) begin errs=errs+1; $display("CELL-FAIL: Q=%b during reset, expected 0", Q); end
    // release reset
    @(negedge CLK); RESET_B = 1;
    @(negedge CLK); D = 1;
    @(posedge CLK); #1;
    if (Q !== 1'b1) begin errs=errs+1; $display("CELL-FAIL: Q=%b after clk D=1, expected 1", Q); end
    @(negedge CLK); D = 0;
    @(posedge CLK); #1;
    if (Q !== 1'b0) begin errs=errs+1; $display("CELL-FAIL: Q=%b after clk D=0, expected 0", Q); end
    // async reset mid-operation
    @(negedge CLK); D = 1; @(posedge CLK); #1;
    RESET_B = 0; #1;
    if (Q !== 1'b0) begin errs=errs+1; $display("CELL-FAIL: Q=%b after async reset, expected 0", Q); end
    $display("CELL-DONE errs=%0d", errs);
    $finish;
  end
endmodule
