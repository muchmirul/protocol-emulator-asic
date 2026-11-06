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

module chipsim_import_wrapper(input wire [0:0] i_clk,
input wire [0:0] i_clear_execution,
input wire [0:0] i_load,
input wire [0:0] i_shift,
input wire [0:0] i_drive,
input wire [0:0] i_lsb_first,
input wire [7:0] i_payload_data,
input wire [0:0] i_observed_bit,
output wire [0:0] q_R0,
output wire [0:0] q_R1,
output wire [0:0] q_R2,
output wire [0:0] q_R3,
output wire [0:0] q_R4,
output wire [0:0] q_R5,
output wire [0:0] q_R6,
output wire [0:0] q_R7,
output wire [0:0] q_R8,
output wire [7:0] o_shift_q,
output wire [0:0] o_driven_q,
output wire [0:0] o_conflict);
g2_serial_slice u_chipsim_design(.clk(i_clk), .clear_execution(i_clear_execution), .load(i_load), .shift(i_shift), .drive(i_drive), .lsb_first(i_lsb_first), .payload_data(i_payload_data), .observed_bit(i_observed_bit), .shift_q(o_shift_q), .driven_q(o_driven_q), .conflict(o_conflict));
assign q_R0 = u_chipsim_design.shift_state[0];
assign q_R1 = u_chipsim_design.shift_state[1];
assign q_R2 = u_chipsim_design.shift_state[2];
assign q_R3 = u_chipsim_design.shift_state[3];
assign q_R4 = u_chipsim_design.shift_state[4];
assign q_R5 = u_chipsim_design.shift_state[5];
assign q_R6 = u_chipsim_design.shift_state[6];
assign q_R7 = u_chipsim_design.shift_state[7];
assign q_R8 = u_chipsim_design.driven_state;
endmodule
