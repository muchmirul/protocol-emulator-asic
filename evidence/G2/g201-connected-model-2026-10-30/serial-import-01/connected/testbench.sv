`timescale 1ns/1ps
module circuit_tb;
reg [0:0] i_clk;
reg [0:0] i_clear_execution;
reg [0:0] i_load;
reg [0:0] i_shift;
reg [0:0] i_drive;
reg [0:0] i_lsb_first;
reg [7:0] i_payload_data;
reg [0:0] i_observed_bit;
wire [0:0] q_R0;
wire [0:0] q_R1;
wire [0:0] q_R2;
wire [0:0] q_R3;
wire [0:0] q_R4;
wire [0:0] q_R5;
wire [0:0] q_R6;
wire [0:0] q_R7;
wire [0:0] q_R8;
wire [7:0] o_shift_q;
wire [0:0] o_driven_q;
wire [0:0] o_conflict;
chipsim_circuit dut(.i_clk(i_clk), .i_clear_execution(i_clear_execution), .i_load(i_load), .i_shift(i_shift), .i_drive(i_drive), .i_lsb_first(i_lsb_first), .i_payload_data(i_payload_data), .i_observed_bit(i_observed_bit), .q_R0(q_R0), .q_R1(q_R1), .q_R2(q_R2), .q_R3(q_R3), .q_R4(q_R4), .q_R5(q_R5), .q_R6(q_R6), .q_R7(q_R7), .q_R8(q_R8), .o_shift_q(o_shift_q), .o_driven_q(o_driven_q), .o_conflict(o_conflict));
initial begin
  $dumpfile("trace.vcd");
  $dumpvars(0, circuit_tb);
  i_clk = 1'h0;
  i_clear_execution = 1'h0;
  i_load = 1'h0;
  i_shift = 1'h0;
  i_drive = 1'h0;
  i_lsb_first = 1'h0;
  i_payload_data = 8'h0;
  i_observed_bit = 1'h0;
  #10;
  #1; $finish;
end
endmodule
