// Simulation fixture for the G5.04 Gap A combined + clock-stretch check.
// Combined I2C target: write-address ACK, repeated START, read-address ACK,
// read data byte drive, controller NACK slot (release), STOP. Adds a ONE-SHOT
// bounded SCL stretch on the write-address ACK slot (peer holds SCL low for
// STRETCH_TICKS DUT ticks after the SCL fall that arms it).
// Connect pull_sda_low/pull_scl_low to 0/Z drivers on a pulled-up (wired-AND) bus.
module combined_stretch_peer(input wire scl, sda, output reg pull_sda_low, output reg pull_scl_low);
    timeunit 1ps;
    timeprecision 1ps;

    localparam [6:0] ADDRESS = 7'h52;
    localparam int STRETCH_TICKS = 2000;  // in-bound: < 22000 per-wait limit; 1 DUT tick = 50 ns
    localparam int TICK_PS = 50000;

    typedef enum logic [2:0] {
        IDLE, ADDRESS_BITS, WRITE_BITS, PEER_ACK, READ_BITS, CONTROLLER_ACK, SILENT
    } phase_t;
    phase_t phase = IDLE;
    reg prev_scl = 1, prev_sda = 1;
    reg [2:0] bit_index = 7;
    reg [7:0] rx_shift = 0, last_address_byte = 0, last_write_byte = 0;
    reg read_direction = 0;
    reg [7:0] tx_byte = 8'hc3;
    reg [1:0] stream_index = 0;  // saturates at 2 (the ff tail)
    reg last_controller_ack = 0;
    reg stretch_armed = 0;
    reg stretch_done = 0;

    initial begin pull_sda_low = 0; pull_scl_low = 0; end

    // Resolve both pins once, after simultaneous zero-delay updates have settled.
    // Distinct wire events (including setup/hold intervals) must be >1 ps apart.
    // An SCL edge takes precedence over a coincident SDA change.
    always @(scl or sda) begin
        #1;
        if (prev_scl === 1'b1 && scl === 1'b0) begin
            case (phase)
                PEER_ACK: begin
                    pull_sda_low = 1;
                    if (!stretch_done && !read_direction) begin
                        stretch_done = 1;
                        stretch_armed = 1;
                        pull_scl_low = 1;
                        $display("%0t %m STRETCH byte=0 ticks=%0d", $time, STRETCH_TICKS);
                        fork
                            #(STRETCH_TICKS * TICK_PS);
                            if (stretch_armed) begin
                                stretch_armed = 0;
                                pull_scl_low = 1'b0;
                                $display("%0t %m STRETCHEND", $time);
                            end
                        join_none
                    end
                end
                READ_BITS: pull_sda_low = !tx_byte[bit_index];
                default:   pull_sda_low = 0;
            endcase
        end else if (prev_scl === 1'b0 && scl === 1'b1) begin
            case (phase)
                ADDRESS_BITS, WRITE_BITS: begin
                    rx_shift = {rx_shift[6:0], sda};
                    if (bit_index != 0) bit_index = bit_index - 1'b1;
                    else begin
                        bit_index = 7;
                        if (phase == ADDRESS_BITS) begin
                            last_address_byte = rx_shift;
                            read_direction = rx_shift[0];
                            if (rx_shift[7:1] == ADDRESS && !$isunknown(read_direction)) begin
                                $display("%0t %m addr=%02h rw=%b ACK", $time, rx_shift[7:1], read_direction);
                                phase = PEER_ACK;
                            end else begin
                                $display("%0t %m addr=%02h rw=%b NACK (ignored)", $time, rx_shift[7:1], read_direction);
                                phase = SILENT;
                            end
                        end else begin
                            last_write_byte = rx_shift;
                            $display("%0t %m W data=%02h ACK", $time, last_write_byte);
                            phase = PEER_ACK;
                        end
                    end
                end
                PEER_ACK: begin
                    // Ninth rising edge. The drive remains low until the fall.
                    if (read_direction) phase = READ_BITS;
                    else phase = WRITE_BITS;
                end
                READ_BITS: begin
                    if (bit_index != 0) bit_index = bit_index - 1'b1;
                    else begin
                        bit_index = 7;
                        phase = CONTROLLER_ACK;
                    end
                end
                CONTROLLER_ACK: begin
                    last_controller_ack = (sda === 1'b0);
                    if (last_controller_ack) begin
                        $display("%0t %m R data=%02h controller ACK", $time, tx_byte);
                        tx_byte = (stream_index == 0) ? 8'h69 : 8'hff;
                        if (stream_index != 2) stream_index = stream_index + 1'b1;
                        phase = READ_BITS;
                    end else begin
                        $display("%0t %m R data=%02h controller NACK (SDA=%b)", $time, tx_byte, sda);
                        phase = SILENT;
                    end
                end
                default: ;  // idle or ignored: clocks alone cannot restart this peer
            endcase
        end else if (prev_scl === 1'b1 && scl === 1'b1) begin
            if (prev_sda === 1'b1 && sda === 1'b0) begin
                if (phase == IDLE) $display("%0t %m START", $time);
                else $display("%0t %m Sr", $time);
                phase = ADDRESS_BITS;
                bit_index = 7;
                rx_shift = 0;
                stream_index = 0;
                tx_byte = 8'hc3;
            end else if (prev_sda === 1'b0 && sda === 1'b1) begin
                $display("%0t %m STOP", $time);
                phase = IDLE;
                stretch_armed = 0;  // cancel any pending stretch release; the run is over
                pull_scl_low = 1'b0;
            end
        end
        prev_scl = scl;
        prev_sda = sda;
    end
endmodule
