`timescale 1ns/1ps
// Teaching fixture only: not an ASIC candidate, safety design or physical proof.
module memory_demo (
    input wire clk, reset,
    input wire req,
    input wire [1:0] req_addr,
    input wire take,
    output wire req_ready, response_valid,
    output reg [1:0] pending_addr,
    output reg [7:0] response_data, dst,
    output reg [1:0] phase
);
    localparam [1:0] IDLE = 2'd0, WAIT1 = 2'd1,
                     WAIT2 = 2'd2, RESPONSE = 2'd3;

    // Explicit fixture initialization, not a hardware loader or reset behavior.
    // M is unchanged after this initialization; there is no write port.
    reg [7:0] M [0:3];
    initial begin
        M[0] = 8'h00;
        M[1] = 8'h3C;
        M[2] = 8'hA5;
        M[3] = 8'hFF;
    end

    assign req_ready = (phase == IDLE);
    assign response_valid = (phase == RESPONSE);
    wire [7:0] read_mux = M[pending_addr];

    // Every <= reads OLD state. Only one OLD phase case runs at each edge.
    // The testbench rejects illegal controls; this is not on-chip fault logic.
    always @(posedge clk) begin
        if (reset) begin                   // Synchronous, active-high toy reset.
            pending_addr <= 2'd0;
            response_data <= 8'h00;
            dst <= 8'h00;
            phase <= IDLE;                 // Cancels a read; M is not cleared.
        end else begin
            case (phase)
                IDLE: if (req) begin
                    pending_addr <= req_addr;
                    phase <= WAIT1;        // Request accepted, not yet data.
                end
                WAIT1: phase <= WAIT2;     // Explicit latency state.
                WAIT2: begin
                    response_data <= read_mux; // Uses OLD pending_addr.
                    phase <= RESPONSE;     // Valid only AFTER this edge.
                end
                RESPONSE: if (take) begin
                    dst <= response_data;  // OLD response, no same-edge bypass.
                    phase <= IDLE;         // No replacement request this edge.
                end
            endcase
            // Registers not assigned hold, including an unconsumed response.
        end
    end
endmodule
