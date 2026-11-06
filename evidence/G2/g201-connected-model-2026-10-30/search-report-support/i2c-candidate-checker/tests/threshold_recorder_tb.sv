`timescale 1ps/1ps
module threshold_recorder_tb;
    reg enabled = 0;
    reg [7:0] below30 = 0;
    reg [7:0] above70 = 8'hff;
    i2c_threshold_recorder #(.SCL_PIN(6), .SDA_PIN(2), .OUTPUT_FILE("/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/i2c-candidate-checker/recorder-selftest.jsonl")) dut(enabled, below30, above70);
    initial begin
        #1000 enabled = 1;
        #1000 above70[6] = 0;
        #25000 below30[6] = 1;
        #1500000 above70[2] = 0;
        #25000 below30[2] = 1;
        #100000 below30[6] = 0;
        #100000 above70[6] = 1;
        #1000 enabled = 0;
        #1000 $display("threshold recorder self-test stimulus complete");
        $finish;
    end
endmodule
