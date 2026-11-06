`timescale 1ns/1ps
// Checker-only self-test. No g2_serial_slice implementation or instance.
module expectations_selftest;
    import serial_slice_expectations::*;
    integer value, direction, incoming, rx, count, power;
    integer want, got, checks = 0;
    initial begin
        for (value = 0; value < 256; value = value + 1)
            for (direction = 0; direction < 2; direction = direction + 1) begin
                want = direction ? value % 2 : value / 128;
                got = serial_bit(value[7:0], direction[0], 0);
                checks = checks + 1;
                if (got != want)
                    $fatal(1, "FAIL checker_endpoint value=%02h dir=%0d got=%0d want=%0d",
                           value, direction, got, want);
                for (incoming = 0; incoming < 2; incoming = incoming + 1) begin
                    want = direction ? value / 2 + 128 * incoming :
                                       (2 * value + incoming) % 256;
                    got = shifted_list(value[7:0], direction[0], incoming[0]);
                    checks = checks + 1;
                    if (got != want)
                        $fatal(1, "FAIL checker_list_shift value=%02h dir=%0d input=%0d got=%02h want=%02h",
                               value, direction, incoming, got, want);
                end
                for (rx = 0; rx < 256; rx = rx + 1) begin
                    power = 1;
                    for (count = 0; count <= 8; count = count + 1) begin
                        // Independent arithmetic split of remaining TX and
                        // received RX prefix, with no iterative bit movement.
                        if (direction)
                            want = value / power + (rx % power) * (256 / power);
                        else
                            want = (value * power) % 256 + rx / (256 / power);
                        got = lifetime_byte(value[7:0], rx[7:0], direction[0], count);
                        checks = checks + 1;
                        if (got != want)
                            $fatal(1, "FAIL checker_lifetime tx=%02h rx=%02h dir=%0d k=%0d got=%02h want=%02h",
                                   value, rx, direction, count, got, want);
                        power = power * 2;
                    end
                end
            end
        if (checks != 1181184)
            $fatal(1, "FAIL checker_selftest_count got=%0d", checks);
        $display("PASS expectations_selftest checks=%0d; checker arithmetic sanity ONLY, no DUT", checks);
        $finish;
    end
endmodule
