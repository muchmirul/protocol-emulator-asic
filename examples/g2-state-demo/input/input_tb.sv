`timescale 1ns/1ps
module input_tb;
    reg clk = 0, reset = 1;
    reg raw_pin = 0, capture_enable = 1;
    wire s1, s2, captured;
    // Viewer marker only: changes AFTER each edge has settled. Not chip state.
    reg [3:0] review_step = 0;
    input_demo demo(clk, reset, raw_pin, capture_enable, s1, s2, captured);
    always #25 clk = ~clk;                 // 20 MHz: 50 ns per cycle.

    initial begin
        $dumpfile("trace.vcd");
        $dumpvars(0, input_tb);
        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b000) $fatal(1, "reset failed");
        @(negedge clk); reset = 0; raw_pin = 1;

        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b100) $fatal(1, "edge 1: expected 100");
        review_step = 1;                   // Only first sample has the 1.
        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b110) $fatal(1, "edge 2: expected 110");
        review_step = 2;                   // s2 sees 1; captured still sees OLD 0.
        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b111) $fatal(1, "edge 3: expected 111");
        review_step = 3;                   // Now captured gets the 1.

        @(negedge clk); raw_pin = 0;
        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b011) $fatal(1, "edge 4: expected 011");
        review_step = 4;                   // Watch the 0 travel the same path.
        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b001) $fatal(1, "edge 5: expected 001");
        review_step = 5;
        @(posedge clk); #1;
        if ({s1,s2,captured} !== 3'b000) $fatal(1, "edge 6: expected 000");
        review_step = 6;
        $display("PASS: reset and six hand-derived input pipeline states");
        #10; $finish;
    end
endmodule
