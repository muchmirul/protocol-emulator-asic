`timescale 1ns/1ps
// Simulation-only peer. Bus observations are its only runtime protocol inputs.
module i2c_open_drain_peer #(
    parameter integer MAX_BYTES = 16,
    parameter [6:0] ADDRESS = 7'h52,
    parameter bit ACK_ADDRESS = 1'b1,
    parameter integer NACK_WRITE_INDEX = -1, // Zero based, -1 means ACK all.
    parameter integer READ_LEN = 1,
    parameter [8*MAX_BYTES-1:0] READ_DATA = 8'h3c, // Byte zero in bits 7:0.
    parameter integer STRETCH_FALL = 0, // One based across a combined transaction; 0 disables.
    parameter time STRETCH_NS = 0 // Hold measured from the observed falling edge.
)(
    input wire reset_n,
    input wire scl_wire,
    input wire sda_wire,
    output reg scl_pull_low,
    output reg sda_pull_low,
    output reg active,
    output reg result_valid,
    output reg [8*MAX_BYTES-1:0] captured_writes,
    output integer write_count,
    output integer write_acked_count,
    output integer read_count,
    output integer start_count,
    output integer repeated_start_count,
    output integer stop_count,
    output integer fall_count,
    output integer stretch_count,
    output integer peer_nack_count,
    output reg last_controller_nack,
    output reg [6:0] last_address,
    output reg last_rw,
    output reg address_matched,
    // Sticky through repeated START, cleared at reset or a new transaction.
    // [0] write capacity, [1] read underflow, [2] unknown bus, [3] interrupted byte.
    output reg [3:0] error_flags
);
    typedef enum integer {IDLE, ADDRESS_BITS, ADDRESS_ACK, WRITE_BITS,
        WRITE_ACK, READ_BITS, READ_ACK, WAIT_END} state_t;
    state_t state;
    reg [7:0] shift;
    integer bit_count;
    integer ack_phase;
    integer read_index;
    reg ack_low;
    reg controller_nack;
    event stretch_request;

    task clear_transaction;
        begin
            captured_writes = '0;
            write_count = 0;
            write_acked_count = 0;
            read_count = 0;
            fall_count = 0;
            stretch_count = 0;
            peer_nack_count = 0;
            last_controller_nack = 0;
            last_address = 0;
            last_rw = 0;
            address_matched = 0;
            error_flags = 0;
            result_valid = 0;
        end
    endtask

    task reset_peer;
        begin
            clear_transaction();
            scl_pull_low = 0;
            sda_pull_low = 0;
            active = 0;
            start_count = 0;
            repeated_start_count = 0;
            stop_count = 0;
            state = IDLE;
            shift = 0;
            bit_count = 0;
            ack_phase = 0;
            read_index = 0;
            ack_low = 0;
            controller_nack = 0;
        end
    endtask

    // A STOP/repeated START setup can create one apparent data-clock rise.
    // This flag detects longer truncated bytes, not all illegal waveforms.
    task note_interruption;
        begin
            if (((state == ADDRESS_BITS) || (state == WRITE_BITS) ||
                 (state == READ_BITS)) && bit_count > 1 && bit_count < 8)
                error_flags[3] = 1;
        end
    endtask

    initial begin
        reset_peer();
        if (MAX_BYTES < 1 || ADDRESS < 7'h08 || ADDRESS > 7'h77 ||
            READ_LEN < 0 || READ_LEN > MAX_BYTES ||
            NACK_WRITE_INDEX < -1 || STRETCH_FALL < 0 || STRETCH_NS > 1_000_000)
            $fatal(1, "invalid peer fixture parameters");
    end
    always @(negedge reset_n) reset_peer();

    always @(negedge sda_wire) begin
        if (reset_n && scl_wire === 1'b1 && sda_wire === 1'b0) begin
            if (active) begin
                note_interruption();
                repeated_start_count = repeated_start_count + 1;
            end else clear_transaction();
            active = 1;
            result_valid = 0;
            start_count = start_count + 1;
            state = ADDRESS_BITS;
            shift = 0;
            bit_count = 0;
            ack_phase = 0;
            read_index = 0;
            sda_pull_low = 0;
        end
    end

    always @(posedge sda_wire) begin
        if (reset_n && active && scl_wire === 1'b1 && sda_wire === 1'b1) begin
            note_interruption();
            stop_count = stop_count + 1;
            state = IDLE;
            active = 0;
            result_valid = 1;
            sda_pull_low = 0;
        end
    end

    always @(scl_wire or sda_wire) begin
        if (reset_n && active &&
            ((scl_wire !== 1'b0 && scl_wire !== 1'b1) ||
             (sda_wire !== 1'b0 && sda_wire !== 1'b1)))
            error_flags[2] = 1;
    end

    always @(posedge scl_wire) begin
        if (reset_n && active && scl_wire === 1'b1) begin
            case (state)
                ADDRESS_BITS, WRITE_BITS: begin
                    shift = {shift[6:0], sda_wire};
                    bit_count = bit_count + 1;
                    if (bit_count == 8) begin
                        ack_phase = 0;
                        if (state == ADDRESS_BITS) begin
                            last_address = shift[7:1];
                            last_rw = shift[0];
                            address_matched = (shift[7:1] == ADDRESS);
                            ack_low = address_matched && ACK_ADDRESS;
                            if (ack_low && last_rw && READ_LEN == 0) begin
                                error_flags[1] = 1;
                                ack_low = 0;
                            end
                            state = ADDRESS_ACK;
                        end else begin
                            ack_low = (write_count != NACK_WRITE_INDEX) &&
                                      (write_count < MAX_BYTES);
                            if (write_count < MAX_BYTES) begin
                                captured_writes[write_count*8 +: 8] = shift;
                                write_count = write_count + 1;
                            end else error_flags[0] = 1;
                            state = WRITE_ACK;
                        end
                    end
                end
                ADDRESS_ACK, WRITE_ACK: begin
                    if (ack_phase == 1) begin
                        ack_phase = 2;
                        if (!ack_low) peer_nack_count = peer_nack_count + 1;
                        else if (state == WRITE_ACK)
                            write_acked_count = write_acked_count + 1;
                    end
                end
                READ_BITS: begin
                    bit_count = bit_count + 1;
                    if (bit_count == 8) begin
                        read_count = read_count + 1;
                        state = READ_ACK;
                        ack_phase = 0;
                    end
                end
                READ_ACK: begin
                    if (ack_phase == 1) begin
                        controller_nack = (sda_wire !== 1'b0);
                        last_controller_nack = controller_nack;
                        if (!controller_nack && read_index + 1 >= READ_LEN)
                            error_flags[1] = 1;
                        ack_phase = 2;
                    end
                end
                default: begin end
            endcase
        end
    end

    // SDA changes only after an observed SCL falling edge. No future schedule,
    // controller commands, DUT state, or host service are visible here.
    always @(negedge scl_wire) begin
        if (reset_n && active && scl_wire === 1'b0) begin
            fall_count = fall_count + 1;
            if (STRETCH_FALL > 0 && fall_count == STRETCH_FALL && STRETCH_NS > 0) begin
                stretch_count = stretch_count + 1;
                -> stretch_request;
            end
            case (state)
                ADDRESS_ACK, WRITE_ACK: begin
                    if (ack_phase == 0) begin
                        sda_pull_low = ack_low;
                        ack_phase = 1;
                    end else if (ack_phase == 2) begin
                        sda_pull_low = 0;
                        shift = 0;
                        bit_count = 0;
                        if (!ack_low) state = WAIT_END;
                        else if (state == ADDRESS_ACK && last_rw) begin
                            state = READ_BITS;
                            read_index = 0;
                            sda_pull_low = !READ_DATA[7];
                        end else state = WRITE_BITS;
                    end
                end
                READ_BITS: sda_pull_low = !READ_DATA[read_index*8 + 7-bit_count];
                READ_ACK: begin
                    if (ack_phase == 0) begin
                        sda_pull_low = 0;
                        ack_phase = 1;
                    end else if (ack_phase == 2) begin
                        if (controller_nack || read_index + 1 >= READ_LEN) begin
                            state = WAIT_END;
                            sda_pull_low = 0;
                        end else begin
                            read_index = read_index + 1;
                            state = READ_BITS;
                            bit_count = 0;
                            sda_pull_low = !READ_DATA[read_index*8 + 7];
                        end
                    end
                end
                default: begin end
            endcase
        end
    end

    // Exactly one optional bounded low hold per transaction. Reset cancels it.
    // Hold starts at the observed fall, NOT a predicted controller release.
    always begin
        @stretch_request;
        if (reset_n) begin
            scl_pull_low = 1;
            fork
                begin #(STRETCH_NS); end
                begin @(negedge reset_n); end
            join_any
            disable fork;
            scl_pull_low = 0;
        end
    end
endmodule
