`timescale 1ns/1ps
module uart_tx_tb;
    localparam realtime BIT_NS=8680.556;
    reg request=0;
    reg [7:0] tx_source_byte=8'ha6;
    wire tx_drive_level, tx_drive_oe, tx_busy, tx_complete;
    wire [3:0] tx_bit_index;
    wire tx_pin = tx_drive_oe ? tx_drive_level : 1'b1;
    wire peer_observed_input = tx_pin;
    wire peer_checked, peer_sample;
    wire [7:0] peer_received;
    wire [3:0] peer_index;
    uart_reference_tx producer(request,tx_source_byte,tx_drive_level,tx_drive_oe,tx_busy,tx_complete,tx_bit_index);
    uart_tx_peer_checker peer(peer_observed_input,peer_checked,peer_received,peer_sample,peer_index);
    initial begin
        $dumpfile("trace.vcd"); $dumpvars(0,uart_tx_tb);
        #(BIT_NS+1373.0); request=1;
        @(posedge tx_complete); #0.010;
        if(!peer_checked || peer_received !== 8'ha6) $fatal(1,"TX independent check incomplete");
        $display("PASS UART_TX source=%02x received=%02x complete_ns=%0.3f",tx_source_byte,peer_received,$realtime);
        #100; $finish;
    end
    initial begin #120000; $fatal(1,"TX bounded timeout"); end
endmodule
