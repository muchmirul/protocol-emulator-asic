`timescale 1ns/1ps
// Illustrative digital pipeline, not selected ASIC hardware or CDC qualification.
module input_demo (
    input wire clk, reset,
    input wire raw_pin, capture_enable,
    output reg s1, s2, captured
);
    // Fixed path: raw_pin -> s1 -> s2 -> captured.
    // Every <= reads the OLD value. All registers update at the clock edge.
    always @(posedge clk) begin
        if (reset) begin
            s1 <= 0;
            s2 <= 0;
            captured <= 0;
        end else begin
            s1 <= raw_pin;                  // First sample of the external pin.
            s2 <= s1;                       // Previously sampled value.
            if (capture_enable)
                captured <= s2;             // Capture the OLD observed value.
        end
    end
endmodule
