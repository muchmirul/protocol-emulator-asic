// All control and data come from the stock Glasgow USB register interface.
// Commit exactly once per change of ctl[7]. Writes to payload alone do not commit.
module fetch_usb(input wire clk, input wire [7:0] ctl, input wire [15:0] payload,
                 output wire [15:0] status, output wire [127:0] record_o,
                 output reg [7:0] accepts = 0);
    reg seen = 0;
    always @(posedge clk) seen <= ctl[7];
    wire pulse = seen != ctl[7];
    wire [2:0] op = ctl[2:0];
    wire clear = pulse && op == 1;
    wire exec_valid, valid, loading, busy, response, ready, error, accepted;
    wire [8:0] count;
    reg sticky_error = 0;
    always @(posedge clk) begin
        if (clear) begin
            sticky_error <= 0;
            accepts <= 0;
        end else begin
            if (error) sticky_error <= 1;
            if (accepted) accepts <= accepts + 1'b1;
        end
    end
    assign status = {response, sticky_error, ready, busy, loading, valid, exec_valid, count};
    g2_record_fetch #(.STORE_BYTES(256), .RECORD_BYTES(16)) leaf (
        .clk(clk), .clear_control(clear), .invalidate_session(1'b0),
        .execution_active(ctl[3]), .revoke_execution(op == 7),
        .begin_load(pulse && op == 2), .write_enable(pulse && op == 3),
        .write_address(payload[15:8]), .write_data(payload[7:0]),
        .seal(pulse && op == 4), .fetch_request(pulse && op == 5),
        .fetch_address(payload[15:8]), .consume_record(1'b0),
        .cancel(pulse && (op == 6 || op == 7)),
        .request_ready(ready), .fetch_accepted(accepted), .error(error),
        .record_valid(valid), .record_data(record_o), .executable_valid(exec_valid),
        .loading(loading), .loaded_count(count), .busy(busy), .response_valid(response)
    );
endmodule
