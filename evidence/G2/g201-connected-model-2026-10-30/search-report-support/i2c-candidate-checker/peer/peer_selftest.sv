`timescale 1ns/1ps
// Procedural bus stimulus for peer self-test only: not a candidate controller.
module peer_case #(parameter integer CASE_ID = 0)(output reg done);
    localparam bit ADDRESS_ACK_ENABLE = (CASE_ID != 4);
    localparam integer WRITE_NACK_AT = (CASE_ID == 5) ? 1 : -1;
    localparam integer STRETCH_AT = (CASE_ID == 2 || CASE_ID == 6) ? 9 : 0;
    localparam time HOLD_NS = 10000;
    reg reset_n = 0;
    reg stimulus_scl_low = 0;
    reg stimulus_sda_low = 0;
    wire peer_scl_low, peer_sda_low;
    tri1 scl_wire, sda_wire;
    assign scl_wire = (stimulus_scl_low || peer_scl_low) ? 1'b0 : 1'bz;
    assign sda_wire = (stimulus_sda_low || peer_sda_low) ? 1'b0 : 1'bz;
    wire active, result_valid, last_controller_nack;
    wire [127:0] captured_writes;
    wire [3:0] error_flags;
    wire [6:0] last_address;
    wire last_rw, address_matched;
    integer write_count, write_acked_count, read_count, start_count;
    integer repeated_start_count, stop_count, fall_count, stretch_count, peer_nack_count;
    integer observed_stretches = 0;
    integer release_waits = 0;
    time last_fall = 0;
    time stretch_start = 0;
    time longest_wait = 0;
    reg [7:0] got;
    bit ack;

    i2c_open_drain_peer #(
        .ADDRESS(7'h52), .ACK_ADDRESS(ADDRESS_ACK_ENABLE),
        .NACK_WRITE_INDEX(WRITE_NACK_AT), .READ_LEN(2),
        .READ_DATA(128'hc33c), .STRETCH_FALL(STRETCH_AT), .STRETCH_NS(HOLD_NS)
    ) peer (.*,
        .scl_pull_low(peer_scl_low), .sda_pull_low(peer_sda_low));

    task check(input bit condition, input string message);
        if (!condition) $fatal(1, "case %0d: %s at %0t", CASE_ID, message, $time);
    endtask

    // Record actual bus falls, never stimulus future timing.
    always @(negedge scl_wire) last_fall = $time;
    always @(posedge peer_scl_low) begin
        #0;
        check(scl_wire === 1'b0 && $time == last_fall, "stretch lacked observed falling edge");
        observed_stretches = observed_stretches + 1;
        stretch_start = $time;
    end
    always @(negedge peer_scl_low) begin
        if (reset_n && observed_stretches > 0)
            check($time - stretch_start == HOLD_NS, "stretch width differs from preload");
    end

    task raise_clock;
        time released_at;
        begin
            released_at = $time;
            stimulus_scl_low = 0;
            #0;
            if (scl_wire !== 1'b1) begin
                release_waits = release_waits + 1;
                wait(scl_wire === 1'b1);
                if ($time - released_at > longest_wait) longest_wait = $time - released_at;
            end
            #1000;
        end
    endtask
    task start_bus;
        begin
            check(scl_wire === 1'b1 && sda_wire === 1'b1, "bus not idle before START");
            #1000; stimulus_sda_low = 1; #1000;
            stimulus_scl_low = 1; #100;
        end
    endtask
    task repeated_start;
        begin
            stimulus_sda_low = 0;
            #2000; raise_clock();
            stimulus_sda_low = 1; #1000;
            stimulus_scl_low = 1; #100;
        end
    endtask
    task stop_bus;
        begin
            stimulus_sda_low = 1;
            #2000; raise_clock();
            stimulus_sda_low = 0; #1000;
        end
    endtask
    task send_bit(input bit value);
        begin
            stimulus_sda_low = !value;
            #2000; raise_clock();
            stimulus_scl_low = 1; #100;
        end
    endtask
    task send_byte(input reg [7:0] value, output bit acked);
        integer b;
        begin
            for (b = 7; b >= 0; b = b-1) send_bit(value[b]);
            stimulus_sda_low = 0;
            #2000; raise_clock();
            acked = (sda_wire === 1'b0);
            stimulus_scl_low = 1; #100;
        end
    endtask
    task receive_byte(output reg [7:0] value, input bit nack);
        integer b;
        begin
            stimulus_sda_low = 0;
            for (b = 7; b >= 0; b = b-1) begin
                #2000; raise_clock();
                check(sda_wire === 1'b0 || sda_wire === 1'b1, "unknown read data");
                value[b] = sda_wire;
                stimulus_scl_low = 1; #100;
            end
            send_bit(nack);
            stimulus_sda_low = 0;
        end
    endtask

    initial begin
        done = 0;
        #100; reset_n = 1; #1000;
        start_bus();
        case (CASE_ID)
            0: begin
                send_byte(8'ha4, ack); check(ack, "write address not ACKed");
                send_byte(8'ha6, ack); check(ack, "write byte 0 not ACKed");
                send_byte(8'h59, ack); check(ack, "write byte 1 not ACKed");
                stop_bus();
                check(write_count == 2 && write_acked_count == 2 &&
                      captured_writes[15:0] == 16'h59a6, "captured writes mismatch");
                check(read_count == 0 && peer_nack_count == 0, "unexpected byte/NACK counts");
            end
            1: begin
                send_byte(8'ha5, ack); check(ack, "read address not ACKed");
                receive_byte(got, 0); check(got == 8'h3c, "read byte 0 mismatch");
                receive_byte(got, 1); check(got == 8'hc3, "read byte 1 mismatch");
                stop_bus();
                check(read_count == 2 && last_controller_nack && write_count == 0,
                      "read counters/final NACK mismatch");
            end
            2: begin
                send_byte(8'ha4, ack); check(ack, "combined write address not ACKed");
                send_byte(8'h81, ack); check(ack, "combined write not ACKed");
                repeated_start();
                send_byte(8'ha5, ack); check(ack, "repeated read address not ACKed");
                receive_byte(got, 1); check(got == 8'h3c, "combined read mismatch");
                stop_bus();
                check(write_count == 1 && captured_writes[7:0] == 8'h81 &&
                      read_count == 1 && last_controller_nack, "combined result mismatch");
                check(start_count == 2 && repeated_start_count == 1 && stop_count == 1,
                      "combined START/STOP counts mismatch");
                check(stretch_count == 1 && observed_stretches == 1 &&
                      release_waits == 1 && longest_wait == 7900,
                      "stretch did not causally delay actual SCL high");
            end
            3: begin
                send_byte(8'ha2, ack); check(!ack, "nonmatching address was ACKed");
                stop_bus();
                check(!address_matched && last_address == 7'h51 && peer_nack_count == 1,
                      "nonmatching address result mismatch");
            end
            4: begin
                send_byte(8'ha4, ack); check(!ack, "configured address NACK absent");
                stop_bus();
                check(address_matched && peer_nack_count == 1 && write_count == 0,
                      "address NACK result mismatch");
            end
            5: begin
                send_byte(8'ha4, ack); check(ack, "data-NACK address not ACKed");
                send_byte(8'h01, ack); check(ack, "data-NACK byte 0 not ACKed");
                send_byte(8'hfe, ack); check(!ack, "configured byte 1 NACK absent");
                stop_bus();
                check(write_count == 2 && write_acked_count == 1 &&
                      captured_writes[15:0] == 16'hfe01 && peer_nack_count == 1,
                      "data NACK capture/result mismatch");
            end
            6: begin : reset_during_stretch
                integer b;
                // Address eighth falling edge enters the configured stretch.
                for (b = 7; b >= 0; b = b-1) send_bit((8'ha4 >> b) & 1);
                check(peer_scl_low, "stretch not active before fixture reset");
                reset_n = 0; #1;
                check(!peer_scl_low && !peer_sda_low && !active && !result_valid,
                      "fixture reset failed to cancel/release");
                stimulus_scl_low = 0; stimulus_sda_low = 0;
                #11000;
                check(!peer_scl_low && !peer_sda_low && stretch_count == 0,
                      "canceled timer reasserted output");
            end
        endcase
        if (CASE_ID != 6) begin
            check(result_valid && !active && !peer_scl_low && !peer_sda_low,
                  "STOP did not freeze result/release peer");
            check(error_flags == 0, "unexpected fixture error flag");
            check(stop_count == 1, "unexpected STOP count");
        end
        $display("PASS peer case=%0d writes=%0d acked=%0d reads=%0d starts=%0d repeated=%0d stops=%0d stretches=%0d wait_ns=%0d nacks=%0d errors=%0h",
            CASE_ID, write_count, write_acked_count, read_count, start_count,
            repeated_start_count, stop_count, stretch_count, longest_wait, peer_nack_count, error_flags);
        done = 1;
    end
endmodule

module peer_selftest;
    wire [6:0] done;
    genvar c;
    generate for (c = 0; c < 7; c = c+1) begin: cases
        peer_case #(.CASE_ID(c)) testcase(.done(done[c]));
    end endgenerate
    initial begin
        $dumpfile("/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/peer/peer_selftest.vcd");
        $dumpvars(0, peer_selftest);
        wait (&done);
        $display("PASS all 7 independent causal peer self-tests");
        $finish;
    end
    initial begin
        #1_000_000;
        $fatal(1, "peer self-test timeout");
    end
endmodule
