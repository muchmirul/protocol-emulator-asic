// ChipSim connected circuit v1: unsigned binary vectors, one rising clock.
// State initialization is an authored scenario, not a physical power-up guarantee.
`timescale 1ns/1ps
module chipsim_circuit(
input wire [0:0] i_clk,
input wire [0:0] i_clear_execution,
input wire [0:0] i_load,
input wire [0:0] i_shift,
input wire [0:0] i_drive,
input wire [0:0] i_lsb_first,
input wire [7:0] i_payload_data,
input wire [0:0] i_observed_bit,
output reg [0:0] q_R0,
output reg [0:0] q_R1,
output reg [0:0] q_R2,
output reg [0:0] q_R3,
output reg [0:0] q_R4,
output reg [0:0] q_R5,
output reg [0:0] q_R6,
output reg [0:0] q_R7,
output reg [0:0] q_R8,
output wire [7:0] o_shift_q,
output wire [0:0] o_driven_q,
output wire [0:0] o_conflict
);
wire [0:0] n_G0;
assign n_G0 = 1'((i_load) & (i_shift));
wire [0:0] n_G1;
assign n_G1 = (i_lsb_first ? q_R2 : q_R0);
wire [0:0] n_G2;
assign n_G2 = (i_lsb_first ? q_R3 : q_R1);
wire [0:0] n_G3;
assign n_G3 = (i_lsb_first ? q_R4 : q_R2);
wire [0:0] n_G4;
assign n_G4 = (i_lsb_first ? q_R5 : q_R3);
wire [0:0] n_G5;
assign n_G5 = (i_lsb_first ? q_R6 : q_R4);
wire [0:0] n_G6;
assign n_G6 = (i_lsb_first ? q_R7 : q_R5);
wire [0:0] n_G7;
assign n_G7 = (i_lsb_first ? i_observed_bit : q_R6);
wire [0:0] n_G43;
assign n_G43 = (i_lsb_first ? q_R0 : q_R7);
wire [0:0] n_G8;
assign n_G8 = (i_drive ? n_G43 : q_R8);
wire [0:0] n_G9;
assign n_G9 = (n_G0 ? q_R8 : n_G8);
wire [0:0] n_Constant0;
assign n_Constant0 = 1'h0;
wire [0:0] n_G10;
assign n_G10 = (i_clear_execution ? n_Constant0 : n_G9);
wire [0:0] n_G44;
assign n_G44 = (i_lsb_first ? q_R1 : i_observed_bit);
wire [0:0] n_G11;
assign n_G11 = (i_shift ? n_G44 : q_R0);
wire [0:0] n_G12;
assign n_G12 = (i_shift ? n_G1 : q_R1);
wire [0:0] n_G13;
assign n_G13 = (i_shift ? n_G2 : q_R2);
wire [0:0] n_G14;
assign n_G14 = (i_shift ? n_G3 : q_R3);
wire [0:0] n_G15;
assign n_G15 = (i_shift ? n_G4 : q_R4);
wire [0:0] n_G16;
assign n_G16 = (i_shift ? n_G5 : q_R5);
wire [0:0] n_G17;
assign n_G17 = (i_shift ? n_G6 : q_R6);
wire [0:0] n_G18;
assign n_G18 = (i_shift ? n_G7 : q_R7);
wire [0:0] n_G19;
assign n_G19 = (i_load ? i_payload_data[0:0] : n_G11);
wire [0:0] n_G20;
assign n_G20 = (i_load ? i_payload_data[1:1] : n_G12);
wire [0:0] n_G21;
assign n_G21 = (i_load ? i_payload_data[2:2] : n_G13);
wire [0:0] n_G22;
assign n_G22 = (i_load ? i_payload_data[3:3] : n_G14);
wire [0:0] n_G23;
assign n_G23 = (i_load ? i_payload_data[4:4] : n_G15);
wire [0:0] n_G24;
assign n_G24 = (i_load ? i_payload_data[5:5] : n_G16);
wire [0:0] n_G25;
assign n_G25 = (i_load ? i_payload_data[6:6] : n_G17);
wire [0:0] n_G26;
assign n_G26 = (i_load ? i_payload_data[7:7] : n_G18);
wire [0:0] n_G27;
assign n_G27 = (n_G0 ? q_R0 : n_G19);
wire [0:0] n_G28;
assign n_G28 = (n_G0 ? q_R1 : n_G20);
wire [0:0] n_G29;
assign n_G29 = (n_G0 ? q_R2 : n_G21);
wire [0:0] n_G30;
assign n_G30 = (n_G0 ? q_R3 : n_G22);
wire [0:0] n_G31;
assign n_G31 = (n_G0 ? q_R4 : n_G23);
wire [0:0] n_G32;
assign n_G32 = (n_G0 ? q_R5 : n_G24);
wire [0:0] n_G33;
assign n_G33 = (n_G0 ? q_R6 : n_G25);
wire [0:0] n_G34;
assign n_G34 = (n_G0 ? q_R7 : n_G26);
wire [0:0] n_G35;
assign n_G35 = (i_clear_execution ? n_Constant0 : n_G27);
wire [0:0] n_G36;
assign n_G36 = (i_clear_execution ? n_Constant0 : n_G28);
wire [0:0] n_G37;
assign n_G37 = (i_clear_execution ? n_Constant0 : n_G29);
wire [0:0] n_G38;
assign n_G38 = (i_clear_execution ? n_Constant0 : n_G30);
wire [0:0] n_G39;
assign n_G39 = (i_clear_execution ? n_Constant0 : n_G31);
wire [0:0] n_G40;
assign n_G40 = (i_clear_execution ? n_Constant0 : n_G32);
wire [0:0] n_G41;
assign n_G41 = (i_clear_execution ? n_Constant0 : n_G33);
wire [0:0] n_G42;
assign n_G42 = (i_clear_execution ? n_Constant0 : n_G34);
wire [7:0] n_Bus0;
assign n_Bus0 = {q_R7, q_R6, q_R5, q_R4, q_R3, q_R2, q_R1, q_R0};
assign o_shift_q = n_Bus0;
assign o_driven_q = q_R8;
assign o_conflict = n_G0;
initial q_R0 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R0 <= n_G35; // clocked: load, priority 0
end
initial q_R1 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R1 <= n_G36; // clocked: load, priority 0
end
initial q_R2 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R2 <= n_G37; // clocked: load, priority 0
end
initial q_R3 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R3 <= n_G38; // clocked: load, priority 0
end
initial q_R4 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R4 <= n_G39; // clocked: load, priority 0
end
initial q_R5 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R5 <= n_G40; // clocked: load, priority 0
end
initial q_R6 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R6 <= n_G41; // clocked: load, priority 0
end
initial q_R7 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R7 <= n_G42; // clocked: load, priority 0
end
initial q_R8 = 1'h0;
always @(posedge i_clk) begin
  if (1'h1) q_R8 <= n_G10; // clocked: load, priority 0
end
endmodule
