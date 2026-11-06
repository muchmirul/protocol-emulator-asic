`timescale 1ns/1ps
module candidate_b_spi_checker;
    parameter integer MODE=0;
    localparam integer CPOL=(MODE>=2);
    localparam integer CPHA=(MODE%2);
    reg clk=0; always #25 clk=~clk;
    reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
    reg [7:0] image_address=0,image_data=0,tx_data=0;
    reg [3:0] tx_address=0,rx_read_address=0;
    reg [4:0] arm_tx_count=1,arm_rx_capacity=1,entry_row=0;
    reg [7:0] initial_value,initial_oe=8'h0b,drive_allow=8'h0b,open_drain=0;
    reg [7:0] observed_pins=0;
    wire [7:0] rx_read_data,pin_value,pin_oe,reason;
    wire rx_read_valid,running,done,fault,reject_now;
    wire [4:0] consumed_tx,rx_count;
    wire [20:0] run_ticks;
    wire sclk=pin_oe[0] ? pin_value[0] : CPOL;
    wire mosi=pin_oe[1] ? pin_value[1] : 1'b0;
    wire cs_n=pin_oe[3] ? pin_value[3] : 1'b1;
    g2_b64 #(.IMAGE_BYTES(256)) dut(
        .clk(clk),.clear_execution(clear_execution),.stop(stop),
        .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),
        .seal(seal),.tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),
        .arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
        .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),
        .drive_allow(drive_allow),.open_drain(open_drain),.observed_pins(observed_pins),
        .rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
        .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
        .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.reject_now(reject_now)
    );
    reg [7:0] image[0:255];
    reg [7:0] transmit=8'ha6,peer_transmit=8'h3d,mosi_decoded=0;
    string image_file,vcd_file,negative;
    integer image_length=0,index,wait_cycles=0,checks=0;
    integer edge_count=0,sample_count=0,transaction_count=0,complete_transactions=0;
    integer peer_index=7;
    reg monitor_enabled=0,selected=0;
    reg prev_sclk,prev_mosi,prev_cs;
    real cs_assert_time=0,last_clock_time=0,first_clock_time=0;
    real last_mosi_change=-1000000,last_sample=-1000000,cs_release_time=0;
    real min_half=1000000,max_half=0,min_setup=1000000,min_hold=1000000;
    real half_period,delta,lead_time=0,lag_time=0,mean_hz;
    string phase="initialization";

    task automatic check(input reg condition,input string property_name);
        begin
            checks=checks+1;
            if(condition!==1'b1) begin
                $display("FAIL mode=%0d phase=%s property=%s time_ns=%0.3f checks=%0d",MODE,phase,property_name,$realtime,checks);
                $display("  edges=%0d samples=%0d mosi=%02h expected_tx=%02h peer_tx=%02h run=%b done=%b fault=%b reason=%02h ticks=%0d",
                         edge_count,sample_count,mosi_decoded,transmit,peer_transmit,running,done,fault,reason,run_ticks);
                $fatal(1,"independent candidate-B SPI failure");
            end
        end
    endtask

    // Peer outputs are caused only by physical fixture CS and change edges.
    // It never reads DUT execution/control/fetch state.
    always @(negedge cs_n) begin
        if(monitor_enabled) begin
            peer_index=7;
            if(CPHA==0) begin
                #65;
                if(!cs_n) begin observed_pins[2]=peer_transmit[7]; peer_index=6; end
            end
        end
    end
    always @(sclk) begin
        if(monitor_enabled && !cs_n &&
           ((CPHA==0 && sclk==CPOL) || (CPHA==1 && sclk!=CPOL))) begin
            #65;
            if(!cs_n && peer_index>=0) begin
                observed_pins[2]=peer_transmit[peer_index];
                peer_index=peer_index-1;
            end
        end
    end

    // A 1ps settle avoids delta-order artifacts when OE/value update together.
    // All event times carry the same settle; differences remain physical ns.
    always @(sclk or mosi or cs_n) begin
        #0.001;
        if(monitor_enabled) begin
            if(cs_n!==prev_cs) begin
                if(cs_n===1'b0) begin
                    check(!selected,"no_nested_CS");
                    selected=1;transaction_count=transaction_count+1;
                    cs_assert_time=$realtime;edge_count=0;sample_count=0;mosi_decoded=0;
                    check(sclk==CPOL,"CS_assert_clock_idle");
                end else begin
                    check(selected,"CS_release_after_select");
                    selected=0;complete_transactions=complete_transactions+1;
                    cs_release_time=$realtime;
                    check(edge_count==16 && sample_count==8,"exact_eight_full_duplex_bits");
                    check(sclk==CPOL,"final_return_to_CPOL");
                    lag_time=$realtime-last_clock_time;
                    check(lag_time>=500 && lag_time<=600,"CS_lag_500_to_600ns");
                    check($realtime-cs_assert_time<=350000,"transfer_deadline_350us");
                    check(mosi_decoded==transmit,"decoded_MOSI_original_TX");
                    mean_hz=1.0e9/((last_clock_time-first_clock_time)*2.0/15.0);
                    check(mean_hz>=995000 && mean_hz<=1005000,"byte_mean_clock_1MHz_pm0p5percent");
                end
            end
            if(mosi!==prev_mosi) begin
                if(last_sample>0 && $realtime-last_sample<min_hold) min_hold=$realtime-last_sample;
                if(last_sample>0) check($realtime-last_sample>=100,"MOSI_hold_ge100ns");
                last_mosi_change=$realtime;
            end
            if(sclk!==prev_sclk && selected) begin
                edge_count=edge_count+1;
                check(edge_count<=16,"no_extra_clock_edges");
                if(edge_count==1) begin
                    first_clock_time=$realtime;lead_time=$realtime-cs_assert_time;
                    check(lead_time>=500 && lead_time<=600,"CS_lead_500_to_600ns");
                end else begin
                    half_period=$realtime-last_clock_time;
                    if(half_period<min_half)min_half=half_period;
                    if(half_period>max_half)max_half=half_period;
                    check(half_period>=450 && half_period<=550,"SCLK_half_cycle_450_to_550ns");
                end
                last_clock_time=$realtime;
                if((CPHA==0 && sclk!=CPOL)||(CPHA==1 && sclk==CPOL)) begin
                    check(sample_count<8,"sample_count_bound");
                    delta=$realtime-last_mosi_change;
                    if(delta<min_setup)min_setup=delta;
                    check(delta>=100,"MOSI_setup_ge100ns");
                    check(observed_pins[2]===peer_transmit[7-sample_count],"causal_peer_sample_value");
                    mosi_decoded[7-sample_count]=mosi;
                    sample_count=sample_count+1;
                    last_sample=$realtime;
                end
            end
            prev_sclk=sclk;prev_mosi=mosi;prev_cs=cs_n;
        end
    end

    // OE policy is checked at settled native edges, never from decoder internals.
    always @(negedge clk) begin
        if(monitor_enabled) begin
            if(!running)begin
                check(pin_oe===8'h00,"all_OEs_released_outside_RUN");
                check(pin_value===8'h00,"all_values_zero_outside_RUN");
            end
            check((pin_oe&8'hf4)===0,"MISO_and_reserved_pins_not_driven");
        end
    end

    task automatic command_edge;
        begin
            @(posedge clk);#1;
            check(!fault,"loader_or_execution_not_faulted");
            @(negedge clk);
        end
    endtask

    initial begin
        initial_value=8'h08|CPOL;
        if(!$value$plusargs("image=%s",image_file))$fatal(1,"missing +image");
        if(!$value$plusargs("length=%d",image_length))$fatal(1,"missing +length");
        if($value$plusargs("tx=%h",transmit))begin end
        if($value$plusargs("rx=%h",peer_transmit))begin end
        if($value$plusargs("negative=%s",negative))begin end
        if($value$plusargs("vcd=%s",vcd_file))begin $dumpfile(vcd_file);$dumpvars(0,candidate_b_spi_checker);end
        check(image_length>0 && image_length<=256 && image_length%8==0,"image_length_contract");
        $readmemh(image_file,image,0,image_length-1);
        @(negedge clk);clear_execution=1;command_edge();clear_execution=0;
        prev_sclk=sclk;prev_mosi=mosi;prev_cs=cs_n;monitor_enabled=1;
        phase="causal_byte_load";
        begin_load=1;command_edge();begin_load=0;
        for(index=0;index<image_length;index=index+1)begin
            image_we=1;image_address=index;image_data=image[index];command_edge();
        end
        image_we=0;seal=1;command_edge();seal=0;
        tx_we=1;tx_address=0;tx_data=transmit;command_edge();tx_we=0;
        arm=1;command_edge();arm=0;
        phase="loaded_SPI";start=1;command_edge();start=0;
        while(!done && !fault && wait_cycles<10000)begin
            command_edge();wait_cycles=wait_cycles+1;
        end
        check(!fault,"candidate_did_not_fault");
        check(done,"bounded_completion");
        #1;
        check(transaction_count==1 && complete_transactions==1 && !selected,"one_complete_transaction");
        check(consumed_tx==1 && rx_count==1,"one_TX_consumed_one_RX_published");
        rx_read_address=0;#1;
        check(rx_read_valid,"public_RX_valid_off_run");
        check(rx_read_data===peer_transmit,"public_RX_matches_causal_peer");
        check(pin_oe===0,"terminal_release");
        if(negative=="wrong_rx")begin phase="negative_wrong_RX";check(rx_read_data===(peer_transmit^8'h01),"intentionally_wrong_RX_byte");end
        if(negative=="wrong_timing")begin phase="negative_wrong_timing";check(max_half<400,"intentionally_wrong_halfcycle_under400ns");end
        $display("PASS candidate_b_spi mode=%0d tx=%02h rx=%02h checks=%0d edges=%0d samples=%0d lead_ns=%0.3f lag_ns=%0.3f min_half_ns=%0.3f max_half_ns=%0.3f min_setup_ns=%0.3f min_hold_ns=%0.3f mean_hz=%0.3f",
                 MODE,transmit,peer_transmit,checks,edge_count,sample_count,lead_time,lag_time,min_half,max_half,min_setup,min_hold,mean_hz);
        $finish;
    end
endmodule
