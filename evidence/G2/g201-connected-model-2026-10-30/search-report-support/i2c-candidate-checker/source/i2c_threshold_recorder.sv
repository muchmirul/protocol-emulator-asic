`timescale 1ps/1ps
// Observation only. Connect threshold flags from a declared wire/threshold model.
// No DUT state/control or expected edge schedule is an input.
module i2c_threshold_recorder #(
    parameter integer SCL_PIN = 0,
    parameter integer SDA_PIN = 1,
    parameter OUTPUT_FILE = "i2c-threshold-crossings.jsonl"
) (
    input wire capture_enable,
    input wire [7:0] below30,
    input wire [7:0] above70
);
    integer fd;
    initial begin
        if (SCL_PIN < 0 || SCL_PIN > 7 || SDA_PIN < 0 || SDA_PIN > 7 || SCL_PIN == SDA_PIN)
            $fatal(1, "invalid selected threshold pins");
        fd = $fopen(OUTPUT_FILE, "w");
        if (!fd) $fatal(1, "cannot open threshold event file");
    end
    task automatic record_crossing(input string line_name, input string direction, input integer threshold);
        if (capture_enable === 1'b1) begin
            $fdisplay(fd, "{\"time_ps\":%0t,\"line\":\"%s\",\"direction\":\"%s\",\"threshold\":%0d}",
                      $time, line_name, direction, threshold);
            $fflush(fd);
        end
    endtask
    always @(negedge below30[SCL_PIN]) record_crossing("scl", "rise", 30);
    always @(posedge above70[SCL_PIN]) record_crossing("scl", "rise", 70);
    always @(negedge above70[SCL_PIN]) record_crossing("scl", "fall", 70);
    always @(posedge below30[SCL_PIN]) record_crossing("scl", "fall", 30);
    always @(negedge below30[SDA_PIN]) record_crossing("sda", "rise", 30);
    always @(posedge above70[SDA_PIN]) record_crossing("sda", "rise", 70);
    always @(negedge above70[SDA_PIN]) record_crossing("sda", "fall", 70);
    always @(posedge below30[SDA_PIN]) record_crossing("sda", "fall", 30);
    final if (fd) $fclose(fd);
endmodule
