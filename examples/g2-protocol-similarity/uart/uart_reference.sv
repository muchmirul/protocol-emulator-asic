`timescale 1ns/1ps
// Event-driven study only: all # delays are non-synthesizable fixture scheduling.
module uart_reference_tx #(parameter realtime BIT_NS=8680.556)(
    input wire request, input wire [7:0] source_byte,
    output reg drive_level=1, output reg drive_oe=1,
    output reg busy=0, output reg complete=0, output reg [3:0] bit_index=0);
    integer k;
    always @(posedge request) begin
        busy=1; complete=0; drive_level=0; bit_index=0;
        #(BIT_NS);
        for(k=0;k<8;k=k+1) begin
            bit_index=k+1; drive_level=source_byte[k]; #(BIT_NS);
        end
        bit_index=9; drive_level=1; #(BIT_NS);
        busy=0; complete=1;
    end
endmodule

module uart_reference_rx #(parameter realtime SAMPLE_BIT_NS=8680.556)(
    input wire observed_input,
    output reg sample_strobe=0, output reg [3:0] sample_index=0,
    output reg [7:0] partial_byte=0, output reg [7:0] received_byte=0,
    output reg byte_valid=0, output reg framing_fault=0,
    output reg [3:0] false_start_count=0, output reg start_seen=0);
    integer k;
    initial begin
        forever begin
            @(negedge observed_input);
            if (!framing_fault) begin
                start_seen=1; sample_index=0; partial_byte=0;
                #(SAMPLE_BIT_NS/2.0);
                sample_strobe=1;
                if (observed_input != 0) begin
                    false_start_count=false_start_count+1;
                    $display("RX_FALSE_START t_ns=%0.3f", $realtime);
                    #0.001; sample_strobe=0;
                end else begin
                    #0.001; sample_strobe=0;
                    for(k=0;k<8;k=k+1) begin
                        #(SAMPLE_BIT_NS-0.001);
                        sample_index=k+1; sample_strobe=1;
                        partial_byte[k]=observed_input;
                        $display("RX_SAMPLE index=%0d pin=%0d partial=%02x t_ns=%0.3f", k, observed_input,partial_byte,$realtime);
                        #0.001; sample_strobe=0;
                    end
                    #(SAMPLE_BIT_NS-0.001);
                    sample_index=9; sample_strobe=1;
                    if (observed_input == 1) begin
                        received_byte=partial_byte; byte_valid=1;
                        $display("RX_VALID data=%02x t_ns=%0.3f", received_byte,$realtime);
                    end else begin
                        framing_fault=1;
                        $display("RX_FRAMING_FAULT discarded=%02x t_ns=%0.3f",partial_byte,$realtime);
                    end
                    #0.001; sample_strobe=0;
                end
            end
        end
    end
endmodule

// Independent finite peer decodes actual observed TX wire; never reads producer state.
module uart_tx_peer_checker #(parameter realtime BIT_NS=8680.556,
    parameter [7:0] EXPECTED=8'ha6)(input wire pin,
    output reg checked=0, output reg [7:0] peer_received=0,
    output reg peer_sample=0, output reg [3:0] peer_index=0);
    // Digital timestamp state keeps default ChipSim capture binary.
    localparam integer BIT_PS=8680556;
    reg [63:0] start_ps=0;
    reg [63:0] edge_delta_ps=0;
    reg [63:0] nearest_grid_ps=0;
    reg in_frame=0;
    integer k;
    initial begin
        @(negedge pin); start_ps=$rtoi($realtime*1000.0); in_frame=1;
        $display("TX_PEER_START t_ns=%0.3f",start_ps/1000.0);
        #(BIT_NS/2.0); if(pin !== 0) $fatal(1,"TX start center");
        for(k=0;k<8;k=k+1) begin
            if(k==0) #(BIT_NS); else #(BIT_NS-0.001);
            peer_index=k; peer_sample=1;
            peer_received[k]=pin;
            if(pin !== EXPECTED[k]) $fatal(1,"TX data center index=%0d",k);
            $display("TX_PEER_SAMPLE index=%0d pin=%0d t_ns=%0.3f",k,pin,$realtime);
            #0.001; peer_sample=0;
        end
        #(BIT_NS-0.001);
        if(pin !== 1) $fatal(1,"TX stop center");
        #(BIT_NS/2.0);
        if(pin !== 1) $fatal(1,"TX full stop end");
        in_frame=0; checked=1;
        $display("TX_PEER_CHECKED data=%02x frame_ns=%0.3f bit_ns=%0.3f",peer_received,($realtime*1000.0-start_ps)/1000.0,BIT_NS);
    end
    always @(pin) if(in_frame) begin
        edge_delta_ps=$rtoi($realtime*1000.0)-start_ps;
        nearest_grid_ps=((edge_delta_ps+BIT_PS/2)/BIT_PS)*BIT_PS;
        if ((edge_delta_ps>nearest_grid_ps+2) || (nearest_grid_ps>edge_delta_ps+2))
            $fatal(1,"TX off-grid pin edge t=%0.3f",$realtime);
        $display("TX_PEER_EDGE level=%0d offset_ns=%0.3f",pin,edge_delta_ps/1000.0);
    end
endmodule
