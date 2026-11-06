// Independent acceptance expectations from shared-serial-path-proposal.md.
// These functions are checker code, not a hardware implementation.
package serial_slice_expectations;
    function automatic logic serial_bit(
        input logic [7:0] value, input logic lsb_first, input integer ordinal
    );
        serial_bit = lsb_first ? value[ordinal] : value[7 - ordinal];
    endfunction

    // Regard the byte as a list ordered from the outgoing endpoint.
    // Remove the list head, move remaining items forward, append incoming.
    function automatic logic [7:0] shifted_list(
        input logic [7:0] old_value, input logic lsb_first,
        input logic incoming
    );
        integer position;
        integer destination;
        begin
            for (position = 0; position < 8; position = position + 1) begin
                destination = lsb_first ? position : 7 - position;
                if (position == 7)
                    shifted_list[destination] = incoming;
                else
                    shifted_list[destination] =
                        serial_bit(old_value, lsb_first, position + 1);
            end
        end
    endfunction

    // Direct lifetime invariant, not iterative simulation of DUT updates:
    // after k samples the serial-order list is TX[k:8] followed by RX[0:k].
    function automatic logic [7:0] lifetime_byte(
        input logic [7:0] tx, input logic [7:0] rx,
        input logic lsb_first, input integer samples
    );
        integer position;
        integer destination;
        begin
            for (position = 0; position < 8; position = position + 1) begin
                destination = lsb_first ? position : 7 - position;
                if (position < 8 - samples)
                    lifetime_byte[destination] =
                        serial_bit(tx, lsb_first, samples + position);
                else
                    lifetime_byte[destination] =
                        serial_bit(rx, lsb_first, position - (8 - samples));
            end
        end
    endfunction

    function automatic logic [7:0] receive_pattern(input integer index);
        case (index)
            0: receive_pattern = 8'h00;
            1: receive_pattern = 8'hff;
            2: receive_pattern = 8'haa;
            3: receive_pattern = 8'h55;
            4: receive_pattern = 8'h80;
            5: receive_pattern = 8'h01;
            6: receive_pattern = 8'ha6;
            7: receive_pattern = 8'h3d;
            default: receive_pattern = 8'hxx;
        endcase
    endfunction
endpackage
