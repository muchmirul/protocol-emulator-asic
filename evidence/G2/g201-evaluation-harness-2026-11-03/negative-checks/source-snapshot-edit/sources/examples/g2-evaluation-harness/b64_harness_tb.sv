`timescale 1ns/1ps
// Public-port finite fixture. No peer stimulus reads candidate state.
module b64_harness_tb;
    reg clk = 0;
    always #25 clk = ~clk;
    reg clear_execution=0, stop=0, begin_load=0, image_we=0;
    reg seal=0, tx_we=0, arm=0, start=0;
    reg [7:0] image_address=0, image_data=0, tx_data=0;
    reg [3:0] tx_address=0, rx_read_address=0;
    reg [4:0] arm_tx_count=1, arm_rx_capacity=1, entry_row=0;
    reg [7:0] initial_value=0, initial_oe=0, drive_allow=8'h01, open_drain=0;
    wire [7:0] pin_value, pin_oe, rx_read_data, reason;
    wire rx_read_valid, running, done, fault, fire, reject_now;
    wire [4:0] consumed_tx, rx_count, active_pc;
    wire [20:0] run_ticks;
    wire [63:0] active_row;
    wire [7:0] shift_q;
    wire driven_q;

    // P2: external open-drain hold plus actual pull-up. P6: deliberately
    // unknown external driver; P7: no driver or pull. Neither is selected.
    tri [7:0] raw_pins;
    reg [7:0] peer_oe = 8'h44;
    reg [7:0] peer_value = 8'b0x000000;
    genvar p;
    generate for (p=0; p<8; p=p+1) begin: wires_to_pins
        assign raw_pins[p] = pin_oe[p] ? pin_value[p] : 1'bz;
        assign raw_pins[p] = peer_oe[p] ? peer_value[p] : 1'bz;
        if (p<6) pullup(raw_pins[p]);
    end endgenerate
    wire [7:0] observed_pins = raw_pins;

    g2_b64 dut(
        .clk(clk), .clear_execution(clear_execution), .stop(stop),
        .begin_load(begin_load), .image_we(image_we),
        .image_address(image_address), .image_data(image_data), .seal(seal),
        .tx_we(tx_we), .tx_address(tx_address), .tx_data(tx_data), .arm(arm),
        .arm_tx_count(arm_tx_count), .arm_rx_capacity(arm_rx_capacity),
        .start(start), .entry_row(entry_row), .initial_value(initial_value),
        .initial_oe(initial_oe), .drive_allow(drive_allow), .open_drain(open_drain),
        .observed_pins(observed_pins), .rx_read_address(rx_read_address),
        .rx_read_data(rx_read_data), .rx_read_valid(rx_read_valid),
        .pin_value(pin_value), .pin_oe(pin_oe), .running(running),
        .done(done), .fault(fault), .reason(reason),
        .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks),
        .fire(fire), .reject_now(reject_now), .active_pc(active_pc),
        .active_row(active_row), .shift_q(shift_q), .driven_q(driven_q));
    b64_observer observer(.clk(clk));

    integer image_fd, status, n, image_length;
    reg [7:0] byte_value;
    string image_file, vcd_file, scenario;

    task automatic loader_edge;
        begin
            @(negedge clk);
            if (fault !== 1'b0) $fatal(1, "loader fault before RUN");
        end
    endtask

    initial begin
        if (!$value$plusargs("image=%s", image_file))
            $fatal(1, "image plusarg required");
        if (!$value$plusargs("length=%d", image_length))
            $fatal(1, "length plusarg required");
        if (image_length<=0 || image_length>256 || image_length%8!=0)
            $fatal(1, "length must be a positive multiple of8 up to256");
        if (!$value$plusargs("vcd=%s", vcd_file))
            $fatal(1, "vcd plusarg required");
        if (!$value$plusargs("scenario=%s", scenario)) scenario="happy";
        if (scenario!="happy" && scenario!="timeout" && scenario!="stop")
            $fatal(1, "scenario must be happy, timeout or stop");
        $dumpfile(vcd_file);
        $dumpvars(0,b64_harness_tb);

        @(negedge clk); clear_execution=1;
        loader_edge(); clear_execution=0; begin_load=1;
        loader_edge(); begin_load=0;
        image_fd=$fopen(image_file,"r");
        if (!image_fd) $fatal(1,"cannot open image");
        for(n=0; n<image_length; n=n+1) begin
            status=$fscanf(image_fd,"%h",byte_value);
            if(status!=1) $fatal(1,"image shorter than length or invalid byte");
            image_we=1; image_address=n; image_data=byte_value;
            loader_edge();
        end
        status=$fscanf(image_fd,"%h",byte_value);
        if(status==1) $fatal(1,"image longer than length");
        image_we=0; $fclose(image_fd); seal=1;
        loader_edge(); seal=0; tx_we=1; tx_address=0; tx_data=8'ha6;
        loader_edge(); tx_we=0; arm=1;
        loader_edge(); arm=0; start=1;
        @(posedge clk);
        $display("FIXTURE_RUN_ENTRY time_ns=%0.3f scenario=%s length=%0d",$realtime,scenario,image_length);
        // All delays below start from this PUBLIC start edge, not PC/fire/tick Q.
        fork
            begin
                @(negedge clk); start=0;
            end
            begin
                if (scenario=="happy") begin
                    #1757; peer_oe[2]=0;
                    #10; peer_oe[2]=1;
                    #490; peer_oe[2]=0;
                end else if (scenario=="timeout") begin
                    #3999.999; peer_oe[2]=0;
                end else begin
                    #1499; stop=1;
                    #2; stop=0;
                end
            end
            begin
                // Fixed100-tick observation window, not DUT completion-driven.
                #5000;
                $display("FIXTURE_FINISH scenario=%s done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d rx_valid=%b rx_data=%02x",scenario,done,fault,reason,run_ticks,consumed_tx,rx_count,rx_read_valid,rx_read_data);
                #2; $finish;
            end
        join
    end
endmodule
