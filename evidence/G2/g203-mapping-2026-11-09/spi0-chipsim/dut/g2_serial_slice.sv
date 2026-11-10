// Experimental connected model; initialized state is an isolated scenario.
// Control delivery, input conditioning, OE policy and asynchronous safety are external.
module g2_serial_slice (
    input wire clk,
    input wire clear_execution,
    input wire load,
    input wire shift,
    input wire drive,
    input wire lsb_first,
    input wire [7:0] payload_data,
    input wire observed_bit,
    output wire [7:0] shift_q,
    output wire driven_q,
    output wire conflict
);
    reg [7:0] shift_state = 8'h00;
    reg driven_state = 1'b0;
    wire endpoint = lsb_first ? shift_state[0] : shift_state[7];
    wire [7:0] shifted = lsb_first
        ? {observed_bit, shift_state[7:1]}
        : {shift_state[6:0], observed_bit};

    assign shift_q = shift_state;
    assign driven_q = driven_state;
    assign conflict = load && shift;

    always @(posedge clk) begin
        if (clear_execution) begin
            shift_state <= 8'h00;
            driven_state <= 1'b0;
        end else if (!conflict) begin
            if (load)
                shift_state <= payload_data;
            else if (shift)
                shift_state <= shifted;
            if (drive)
                driven_state <= endpoint;
        end
    end
endmodule
