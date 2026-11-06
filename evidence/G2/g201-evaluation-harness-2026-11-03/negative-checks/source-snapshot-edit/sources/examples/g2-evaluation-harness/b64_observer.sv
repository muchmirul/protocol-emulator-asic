`timescale 1ns/1ps
// Simulation-only, read-only adapter. See OBSERVER.md for scheduling limits.
`define DUT b64_harness_tb.dut
`define TB b64_harness_tb
module b64_observer(input wire clk);
    integer trace_fd = 0;
    longint seq = 0;
    longint edge_id = 0;
    string trace_path;
    string pre_snapshot;
    wire execution_allowed = `DUT.running && !`TB.clear_execution &&
                             !`TB.stop && !`DUT.reject_now;
    wire tx_request_accepted = execution_allowed && `DUT.active_valid &&
                              (`DUT.kind == 3'd1) && (`DUT.data_op == 3'd1) &&
                              !`DUT.tx_requested;
    wire rx_write_accepted = `DUT.fire && (`DUT.kind == 3'd1) &&
                            (`DUT.data_op == 3'd2);
    wire promote_accepted = execution_allowed && `DUT.look_valid &&
        ((!`DUT.active_valid) || (`DUT.fire && (`DUT.kind != 3'd5) &&
        ({1'b0, `DUT.look_pc} == `DUT.next_pc)));

    function automatic longint time_in_ps;
        time_in_ps = longint'($realtime * 1000.0);
    endfunction

    task automatic emit_pin;
        begin
            if (trace_fd != 0) begin
                $fdisplay(trace_fd, "{\"kind\":\"pin\",\"seq\":%0d,\"time_ps\":%0d,\"pin_value\":\"%b\",\"pin_oe\":\"%b\",\"peer_oe\":\"%b\",\"peer_value\":\"%b\",\"raw\":\"%b\",\"observed\":\"%b\"}",
                    seq, time_in_ps(), `TB.pin_value, `TB.pin_oe,
                    `TB.peer_oe, `TB.peer_value, `TB.raw_pins, `TB.observed_pins);
                seq = seq + 1;
            end
        end
    endtask

    initial begin
        if (!$value$plusargs("trace=%s", trace_path))
            $fatal(1, "trace plusarg required");
        trace_fd = $fopen(trace_path, "w");
        if (!trace_fd) $fatal(1, "cannot open trace");
        emit_pin();
    end

    // No delay or timestamp coalescing: every callback emits current four-state
    // values. Simulator callback order is not circuit causal/delta ordering.
    always @(`TB.pin_value or `TB.pin_oe or `TB.peer_oe or `TB.peer_value or
             `TB.raw_pins or `TB.observed_pins) emit_pin();

    always @(posedge clk) begin
        edge_id = edge_id + 1;
        pre_snapshot = $sformatf("{\"running\":\"%b\",\"run_ticks\":\"%b\",\"active_valid\":\"%b\",\"pc\":\"%b\",\"row\":\"%b\",\"look_valid\":\"%b\",\"look_pc\":\"%b\",\"fire\":\"%b\",\"reject\":\"%b\",\"reject_reason\":\"%b\",\"clear\":\"%b\",\"stop\":\"%b\",\"observed\":\"%b\",\"shift\":\"%b\",\"driven\":\"%b\",\"image_request\":\"%b\",\"image_address\":\"%b\",\"image_response_valid\":\"%b\",\"image_response_lane\":\"%b\",\"image_response_pc\":\"%b\",\"image_response_data\":\"%b\",\"tx_request\":\"%b\",\"tx_pending\":\"%b\",\"tx_response_valid\":\"%b\",\"tx_data\":\"%b\",\"rx_write\":\"%b\",\"rx_address\":\"%b\",\"rx_data\":\"%b\",\"phase_age\":\"%b\",\"due\":\"%b\",\"wait_predicate\":\"%b\",\"wait_expired\":\"%b\",\"wait_success\":\"%b\",\"next_pc\":\"%b\",\"promote\":\"%b\"}",
            `DUT.running,
            `DUT.run_ticks,
            `DUT.active_valid,
            `DUT.active_pc,
            `DUT.active_row,
            `DUT.look_valid,
            `DUT.look_pc,
            `DUT.fire,
            `DUT.reject_now,
            `DUT.reject_reason,
            `TB.clear_execution,
            `TB.stop,
            `TB.observed_pins,
            `DUT.shift_q,
            `DUT.driven_q,
            `DUT.image_request,
            `DUT.image_read_address,
            `DUT.image_response_valid,
            `DUT.image_response_lane,
            `DUT.image_response_pc,
            `DUT.image_response_data,
            tx_request_accepted,
            `DUT.tx_pending,
            `DUT.tx_response_valid,
            `DUT.tx_response_data,
            rx_write_accepted,
            `DUT.rx_count[3:0],
            `DUT.shift_q,
            `DUT.phase_age,
            `DUT.due,
            `DUT.wait_predicate,
            `DUT.wait_expired,
            `DUT.wait_success,
            `DUT.next_pc,
            promote_accepted);
        #0.001;
        $fdisplay(trace_fd, "{\"kind\":\"edge\",\"seq\":%0d,\"time_ps\":%0d,\"edge_id\":%0d,\"pre\":%s,\"post\":%s}",
            seq, time_in_ps(), edge_id, pre_snapshot, $sformatf("{\"running\":\"%b\",\"run_ticks\":\"%b\",\"active_valid\":\"%b\",\"pc\":\"%b\",\"look_valid\":\"%b\",\"look_pc\":\"%b\",\"image_response_valid\":\"%b\",\"image_response_lane\":\"%b\",\"image_response_pc\":\"%b\",\"image_response_data\":\"%b\",\"tx_pending\":\"%b\",\"tx_response_valid\":\"%b\",\"shift\":\"%b\",\"driven\":\"%b\",\"rx_count\":\"%b\",\"consumed_tx\":\"%b\",\"pin_value\":\"%b\",\"pin_oe\":\"%b\",\"done\":\"%b\",\"fault\":\"%b\",\"reason\":\"%b\"}",
            `DUT.running,
            `DUT.run_ticks,
            `DUT.active_valid,
            `DUT.active_pc,
            `DUT.look_valid,
            `DUT.look_pc,
            `DUT.image_response_valid,
            `DUT.image_response_lane,
            `DUT.image_response_pc,
            `DUT.image_response_data,
            `DUT.tx_pending,
            `DUT.tx_response_valid,
            `DUT.shift_q,
            `DUT.driven_q,
            `DUT.rx_count,
            `DUT.consumed_tx,
            `TB.pin_value,
            `TB.pin_oe,
            `DUT.done,
            `DUT.fault,
            `DUT.reason));
        seq = seq + 1;
    end

    final begin
        if (trace_fd != 0) $fclose(trace_fd);
    end
endmodule
`undef DUT
`undef TB

// deliberately changed analysis copy
