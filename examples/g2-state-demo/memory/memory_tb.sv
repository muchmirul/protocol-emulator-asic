`timescale 1ns/1ps
// Bounded legal trace only; no synthesis, protocol, safety or physical proof.
module tb;
    reg clk = 0, reset = 1;
    reg req = 0, take = 0;
    reg [1:0] req_addr = 0;
    wire req_ready, response_valid;
    wire [1:0] pending_addr, phase;
    wire [7:0] response_data, dst;
    localparam [1:0] IDLE = 2'd0, WAIT1 = 2'd1,
                     WAIT2 = 2'd2, RESPONSE = 2'd3;

    // Viewer marker, NOT chip state. Step 0 is reset; steps 1..9 are trace edges.
    // Each check increments this at edge + 1 ns, after register updates settle.
    integer review_step = -1;
    memory_demo demo (
        .clk(clk), .reset(reset), .req(req), .req_addr(req_addr), .take(take),
        .req_ready(req_ready), .response_valid(response_valid),
        .pending_addr(pending_addr), .response_data(response_data),
        .dst(dst), .phase(phase)
    );
    always #25 clk = ~clk;                 // Nominal 20 MHz: 50 ns per cycle.

    // Guards sample OLD phase, before the nonblocking register commits.
    // In particular, take at edge 3 and replacement at edge 4 would fail here.
    always @(posedge clk) begin
        if (!reset) begin
            if (req && !req_ready)
                $fatal(1, "illegal request: old phase is not IDLE");
            if (take && !response_valid)
                $fatal(1, "illegal take: old response is not valid");
        end
    end

    // Expectations below are hand-coded from the draft, not another FSM model.
    task check_edge(
        input [1:0] expected_phase, expected_addr,
        input [7:0] expected_response, expected_dst,
        input expected_ready, expected_valid
    );
        begin
            @(posedge clk); #1;
            if ({phase, pending_addr, response_data, dst,
                 req_ready, response_valid} !==
                {expected_phase, expected_addr, expected_response, expected_dst,
                 expected_ready, expected_valid})
                $fatal(1, "step %0d mismatch: phase=%0d addr=%0d response=%02h dst=%02h ready=%b valid=%b",
                       review_step + 1, phase, pending_addr, response_data, dst,
                       req_ready, response_valid);
            review_step = review_step + 1;
            $display("step %0d: phase=%0d addr=%0d response=%02h dst=%02h ready=%b valid=%b",
                     review_step, phase, pending_addr, response_data, dst,
                     req_ready, response_valid);
        end
    endtask

    initial begin
        $dumpfile("trace.vcd");
        $dumpvars(0, tb);
        check_edge(IDLE, 2'd0, 8'h00, 8'h00, 1'b1, 1'b0); // Step 0: reset.

        // First read: request at edge 1, response after 3, earliest take at 4.
        @(negedge clk); reset = 0; req = 1; req_addr = 2; take = 0;
        check_edge(WAIT1, 2'd2, 8'h00, 8'h00, 1'b0, 1'b0); // 1: latch addr 2.
        @(negedge clk); req = 0; take = 0;
        check_edge(WAIT2, 2'd2, 8'h00, 8'h00, 1'b0, 1'b0); // 2: no response.
        @(negedge clk); req = 0; take = 0;
        check_edge(RESPONSE, 2'd2, 8'hA5, 8'h00, 1'b0, 1'b1); // 3: now valid.
        @(negedge clk); req = 0; take = 1;
        check_edge(IDLE, 2'd2, 8'hA5, 8'hA5, 1'b1, 1'b0); // 4: consume OLD A5.

        // Second read starts only at edge 5, never on the consumption edge 4.
        @(negedge clk); req = 1; req_addr = 1; take = 0;
        check_edge(WAIT1, 2'd1, 8'hA5, 8'hA5, 1'b0, 1'b0); // 5: retained A5 INVALID.
        @(negedge clk); req = 0; take = 0;
        check_edge(WAIT2, 2'd1, 8'hA5, 8'hA5, 1'b0, 1'b0); // 6: still waiting.
        @(negedge clk); req = 0; take = 0;
        check_edge(RESPONSE, 2'd1, 8'h3C, 8'hA5, 1'b0, 1'b1); // 7: new response.
        @(negedge clk); req = 0; take = 0;
        check_edge(RESPONSE, 2'd1, 8'h3C, 8'hA5, 1'b0, 1'b1); // 8: backpressure HOLD.
        @(negedge clk); req = 0; take = 1;
        check_edge(IDLE, 2'd1, 8'h3C, 8'h3C, 1'b1, 1'b0); // 9: consume one edge later.

        $display("PASS: reset and nine hand-derived legal memory trace edges");
        #10; $finish;
    end
endmodule
