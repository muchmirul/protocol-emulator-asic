`timescale 1ns/1ps
module serial_slice_checker;
    import serial_slice_expectations::*;
    logic clk = 0;
    logic clear_execution = 0;
    logic load = 0;
    logic shift = 0;
    logic drive = 0;
    logic lsb_first = 0;
    logic [7:0] payload_data = 0;
    logic observed_bit = 0;
    wire [7:0] shift_q;
    wire driven_q;
    wire conflict;

    g2_serial_slice dut (
        .clk(clk), .clear_execution(clear_execution), .load(load),
        .shift(shift), .drive(drive), .lsb_first(lsb_first),
        .payload_data(payload_data), .observed_bit(observed_bit),
        .shift_q(shift_q), .driven_q(driven_q), .conflict(conflict)
    );

    integer checks = 0;
    integer rising_edges = 0;
    integer case_number = 0;
    integer control_cases = 0;
    integer payload_cases = 0;
    integer duplex_sequences = 0;
    integer receive_sequences = 0;
    string suite = "initial_zero_scenario";
    string negative_mode;
    logic [7:0] reference_q = 0;
    logic reference_d = 0;
    logic [7:0] injected_q;
    logic injected_d;
    integer tx_value, rx_index, direction, old_drive, incoming, controls;
    integer payload, sample_index, pin_index;
    logic [7:0] tx_byte, rx_byte, emitted_byte, next_byte;
    logic tx_bit, rx_bit;

    task automatic expect_state(
        input string phase, input logic [7:0] want_q,
        input logic want_d, input logic want_conflict
    );
        begin
            checks = checks + 1;
            if ((shift_q !== want_q) || (driven_q !== want_d) ||
                (conflict !== want_conflict)) begin
                $display("FAIL suite=%s phase=%s case=%0d edge=%0d time=%0t",
                         suite, phase, case_number, rising_edges, $time);
                $display("  controls clear/load/shift/drive=%b%b%b%b dir=%b input=%b payload=%02h",
                         clear_execution, load, shift, drive, lsb_first,
                         observed_bit, payload_data);
                $display("  expected shift=%02h driven=%b conflict=%b; actual shift=%02h driven=%b conflict=%b",
                         want_q, want_d, want_conflict, shift_q, driven_q, conflict);
                if ((suite == "unit_controls") || (suite == "unit_load_payloads"))
                    $display("  injected old_shift=%02h old_driven=%b", injected_q, injected_d);
                $fatal(1, "serial-slice named acceptance failure");
            end
        end
    endtask

    // This is the only arbitrary-state injection in the checker. It is a
    // one-edge unit-test facility, never a protocol-peer capability.
    task automatic unit_edge(
        input logic [7:0] old_q, input logic old_d,
        input logic [3:0] actions, input logic direction_lsb,
        input logic sample, input logic [7:0] data
    );
        logic [7:0] want_q;
        logic want_d;
        begin
            case_number = case_number + 1;
            clk = 0;
            clear_execution = 0;
            load = 0;
            shift = 0;
            drive = 0;
            dut.shift_state = old_q;
            dut.driven_state = old_d;
            injected_q = old_q;
            injected_d = old_d;
            #1;
            clear_execution = actions[3];
            load = actions[2];
            shift = actions[1];
            drive = actions[0];
            lsb_first = direction_lsb;
            observed_bit = sample;
            payload_data = data;
            want_q = old_q;
            want_d = old_d;
            if (actions[3]) begin
                want_q = 0;
                want_d = 0;
            end else if (!(actions[2] && actions[1])) begin
                if (actions[2])
                    want_q = data;
                else if (actions[1])
                    want_q = shifted_list(old_q, direction_lsb, sample);
                if (actions[0])
                    want_d = serial_bit(old_q, direction_lsb, 0);
            end
            #1;
            expect_state("no_rising_edge", old_q, old_d, actions[2] && actions[1]);
            clk = 1;
            rising_edges = rising_edges + 1;
            #1;
            expect_state("rising_edge", want_q, want_d, actions[2] && actions[1]);
            clk = 0;
            #1;
            expect_state("falling_edge_hold", want_q, want_d, actions[2] && actions[1]);
            reference_q = want_q;
            reference_d = want_d;
        end
    endtask

    // Multi-edge scenarios use only the public control/data/output ports.
    // Desired next values are supplied by the acceptance scenario, not read
    // from DUT internals or from its actual state.
    task automatic sequence_edge(
        input logic [3:0] actions, input logic direction_lsb,
        input logic sample, input logic [7:0] data,
        input logic [7:0] want_q, input logic want_d
    );
        begin
            clear_execution = actions[3];
            load = actions[2];
            shift = actions[1];
            drive = actions[0];
            lsb_first = direction_lsb;
            observed_bit = sample;
            payload_data = data;
            #1;
            expect_state("no_rising_edge", reference_q, reference_d,
                         actions[2] && actions[1]);
            clk = 1;
            rising_edges = rising_edges + 1;
            #1;
            expect_state("rising_edge", want_q, want_d, actions[2] && actions[1]);
            clk = 0;
            #1;
            expect_state("falling_edge_hold", want_q, want_d,
                         actions[2] && actions[1]);
            reference_q = want_q;
            reference_d = want_d;
        end
    endtask

    initial begin
        #1;
        expect_state("declared_initial_values", 8'h00, 1'b0, 1'b0);

        // Intentionally wrong external requirements; these modes must fail
        // against a conforming DUT. They never rewrite or replace the DUT.
        if ($value$plusargs("negative=%s", negative_mode)) begin
            case_number = case_number + 1;
            suite = "negative_setup";
            sequence_edge(4'b1000, 0, 0, 0, 0, 0);
            sequence_edge(4'b0100, 0, 0, 8'h80, 8'h80, 0);
            if (negative_mode == "load_bypass") begin
                suite = "negative_same_edge_load_bypass";
                sequence_edge(4'b0101, 0, 0, 8'h01, 8'h01, 0);
            end else if (negative_mode == "shift_new") begin
                suite = "negative_same_edge_shift_new_endpoint";
                sequence_edge(4'b0011, 0, 0, 0, 8'h00, 0);
            end else begin
                $fatal(1, "unknown negative mode: %s", negative_mode);
            end
            $display("NEGATIVE_EXPECTATION_ACCEPTED mode=%s -- sensitivity not established", negative_mode);
            $finish;
        end

        suite = "unit_controls";
        for (tx_value = 0; tx_value < 256; tx_value = tx_value + 1)
            for (old_drive = 0; old_drive < 2; old_drive = old_drive + 1)
                for (direction = 0; direction < 2; direction = direction + 1)
                    for (incoming = 0; incoming < 2; incoming = incoming + 1)
                        for (controls = 0; controls < 16; controls = controls + 1) begin
                            unit_edge(tx_value[7:0], old_drive[0], controls[3:0],
                                      direction[0], incoming[0], ~tx_value[7:0]);
                            control_cases = control_cases + 1;
                        end
        $display("PASS unit_controls cases=%0d", control_cases);

        // All old and payload bytes, both directions/old Driven/drive values.
        // This also rules out accidental payload/old-state dependencies.
        suite = "unit_load_payloads";
        for (tx_value = 0; tx_value < 256; tx_value = tx_value + 1)
            for (payload = 0; payload < 256; payload = payload + 1)
                for (direction = 0; direction < 2; direction = direction + 1)
                    for (old_drive = 0; old_drive < 2; old_drive = old_drive + 1)
                        for (controls = 0; controls < 2; controls = controls + 1) begin
                            unit_edge(tx_value[7:0], old_drive[0],
                                      controls[0] ? 4'b0101 : 4'b0100,
                                      direction[0], 0, payload[7:0]);
                            payload_cases = payload_cases + 1;
                        end
        $display("PASS unit_load_payloads cases=%0d", payload_cases);

        suite = "full_duplex_bit_lifetime";
        for (tx_value = 0; tx_value < 256; tx_value = tx_value + 1)
            for (rx_index = 0; rx_index < 8; rx_index = rx_index + 1)
                for (direction = 0; direction < 2; direction = direction + 1) begin
                    case_number = case_number + 1;
                    tx_byte = tx_value[7:0];
                    rx_byte = receive_pattern(rx_index);
                    emitted_byte = 0;
                    sequence_edge(4'b1000, direction[0], 0, 0, 0, 0);
                    sequence_edge(4'b0100, direction[0], 0, tx_byte, tx_byte, 0);
                    sequence_edge(4'b0001, direction[0], 0, 0, tx_byte,
                                  serial_bit(tx_byte, direction[0], 0));
                    for (sample_index = 0; sample_index < 8;
                         sample_index = sample_index + 1) begin
                        tx_bit = serial_bit(tx_byte, direction[0], sample_index);
                        rx_bit = serial_bit(rx_byte, direction[0], sample_index);
                        pin_index = direction[0] ? sample_index : 7 - sample_index;
                        emitted_byte[pin_index] = driven_q;
                        next_byte = lifetime_byte(tx_byte, rx_byte,
                                                  direction[0], sample_index + 1);
                        // Capture reuses the consumed TX position; Driven holds.
                        sequence_edge(4'b0010, direction[0], rx_bit, 0,
                                      next_byte, tx_bit);
                        if (sample_index < 7)
                            sequence_edge(4'b0001, direction[0], rx_bit, 0,
                                          next_byte, serial_bit(tx_byte,
                                          direction[0], sample_index + 1));
                    end
                    checks = checks + 1;
                    if (emitted_byte !== tx_byte)
                        $fatal(1, "FAIL full_duplex_emitted_byte case=%0d dir=%0d tx=%02h rx=%02h emitted=%02h",
                               case_number, direction, tx_byte, rx_byte, emitted_byte);
                    // An ACK/stop-like extra sample is not consumed implicitly.
                    sequence_edge(4'b0000, direction[0], ~rx_bit, 8'hff,
                                  rx_byte, tx_bit);
                    duplex_sequences = duplex_sequences + 1;
                end
        $display("PASS full_duplex_bit_lifetime sequences=%0d", duplex_sequences);

        suite = "lsb_first_receive_eight_samples";
        for (payload = 0; payload < 256; payload = payload + 1) begin
            case_number = case_number + 1;
            rx_byte = payload[7:0];
            sequence_edge(4'b1000, 1, 0, 0, 0, 0);
            sequence_edge(4'b0100, 1, 0, 8'ha5, 8'ha5, 0);
            for (sample_index = 0; sample_index < 8; sample_index = sample_index + 1)
                sequence_edge(4'b0010, 1, rx_byte[sample_index], 0,
                              lifetime_byte(8'ha5, rx_byte, 1, sample_index + 1), 0);
            sequence_edge(4'b0000, 1, ~rx_byte[7], 8'hff, rx_byte, 0);
            receive_sequences = receive_sequences + 1;
        end
        $display("PASS lsb_first_receive_eight_samples sequences=%0d", receive_sequences);

        if ((control_cases != 32768) || (payload_cases != 524288) ||
            (duplex_sequences != 4096) || (receive_sequences != 256) ||
            (rising_edges != 637696) || (checks != 1917185) ||
            (case_number != 561408))
            $fatal(1, "FAIL checker_coverage_totals cases=%0d edges=%0d checks=%0d",
                   case_number, rising_edges, checks);
        $display("PASS serial_slice_checker unit_cases=%0d sequences=%0d rising_edges=%0d checks=%0d",
                 control_cases + payload_cases, duplex_sequences + receive_sequences,
                 rising_edges, checks);
        $finish;
    end
endmodule
