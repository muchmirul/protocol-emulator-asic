`timescale 1ns/1ps
// The external peer emits one finite frame. It does not read receiver internals.
module uart_rx_tb;
    parameter integer CASE=0; // 0 clean; 1 short false start then clean; 2 bad stop
    localparam realtime LOCAL_BIT_NS=8680.556;
    localparam realtime PEER_BIT_NS=8594.609; // +1% baud, rounded to 1ps
    reg [7:0] peer_source_byte=8'h5b;
    reg peer_drive_level=1;
    reg peer_drive_oe=1;
    wire rx_pin=peer_drive_oe ? peer_drive_level : 1'b1;
    wire rx_observed_input=rx_pin;
    wire sample_strobe, byte_valid, framing_fault, start_seen;
    wire [3:0] sample_index, false_start_count;
    wire [7:0] partial_byte, received_byte;
    reg peer_frame_done=0;
    reg peer_real_start=0;
    integer k;
    uart_reference_rx receiver(rx_observed_input,sample_strobe,sample_index,partial_byte,received_byte,byte_valid,framing_fault,false_start_count,start_seen);
    initial begin
        $dumpfile("trace.vcd"); $dumpvars(0,uart_rx_tb);
        #(LOCAL_BIT_NS+1373.0);
        if(CASE==1) begin
            peer_drive_level=0; #1736.111; peer_drive_level=1;
            #(2.0*LOCAL_BIT_NS+1373.0);
        end
        peer_real_start=1; peer_drive_level=0;
        $display("RX_PEER_START case=%0d data=%02x t_ns=%0.3f bit_ns=%0.3f",CASE,peer_source_byte,$realtime,PEER_BIT_NS);
        #(PEER_BIT_NS);
        for(k=0;k<8;k=k+1) begin
            peer_drive_level=peer_source_byte[k]; #(PEER_BIT_NS);
        end
        peer_drive_level=(CASE==2)?0:1;
        #(PEER_BIT_NS); peer_drive_level=1; peer_frame_done=1;
    end
    // Independent checks wait actual wire events; no expected schedule from producer.
    reg [63:0] real_start_ps=0;
    reg [63:0] publish_ps=0;
    reg [63:0] check_sample_ps=0;
    reg [63:0] edge_offset_ps=0;
    reg [63:0] nearest_edge_ps=0;
    reg check_frame_active=0;
    localparam integer LOCAL_BIT_PS=8680556;
    localparam integer CHECK_PEER_BIT_PS=8594609;
    integer sample_count=0;
    always @(posedge sample_strobe) begin
        sample_count=sample_count+1;
        if(peer_real_start) begin
            check_sample_ps=$rtoi($realtime*1000.0)-real_start_ps;
            if(check_sample_ps != LOCAL_BIT_PS/2+sample_index*LOCAL_BIT_PS)
                $fatal(1,"RX sample off center index=%0d",sample_index);
            if(sample_index>=1 && sample_index<=8 && rx_observed_input !== ((8'h5b >> (sample_index-1)) & 1'b1))
                $fatal(1,"RX actual pin data mismatch");
            if(sample_index==9 && rx_observed_input !== ((CASE==2)?1'b0:1'b1))
                $fatal(1,"RX actual stop mismatch");
        end
        $display("RX_CHECK_SAMPLE index=%0d observed=%0d t_ns=%0.3f",sample_index,rx_observed_input,$realtime);
    end
    always @(posedge byte_valid) begin
        publish_ps=$rtoi($realtime*1000.0);
        if(CASE==2) $fatal(1,"invalid stop published a byte");
        if(received_byte !== 8'h5b) $fatal(1,"RX byte mismatch");
        if(!peer_real_start) $fatal(1,"false start published byte");
        if((publish_ps-real_start_ps < 9.49*LOCAL_BIT_PS) || (publish_ps-real_start_ps > 9.51*LOCAL_BIT_PS))
            $fatal(1,"RX stop sample timing");
    end
    // Separate line-timing requirements: actual wire edges must fit +1% peer grid.
    always @(rx_pin) if(check_frame_active) begin
        edge_offset_ps=$rtoi($realtime*1000.0)-real_start_ps;
        nearest_edge_ps=((edge_offset_ps+CHECK_PEER_BIT_PS/2)/CHECK_PEER_BIT_PS)*CHECK_PEER_BIT_PS;
        if(edge_offset_ps>nearest_edge_ps+2 || nearest_edge_ps>edge_offset_ps+2)
            $fatal(1,"RX peer off-grid actual edge");
        $display("RX_PIN_EDGE level=%0d offset_ns=%0.3f",rx_pin,edge_offset_ps/1000.0);
    end
    initial begin
        // Observe start(s) only, not transmitter delay control.
        @(negedge rx_pin);
        if(CASE==1) begin
            @(posedge rx_pin);
            #(LOCAL_BIT_NS); // after half-bit validation, before next genuine start
            if(byte_valid || false_start_count!=1 || framing_fault) $fatal(1,"short start handling");
            @(negedge rx_pin);
        end
        real_start_ps=$rtoi($realtime*1000.0); check_frame_active=1;
        #(10.0*CHECK_PEER_BIT_PS/1000.0+10.0);
        check_frame_active=0;
        if(!peer_frame_done || rx_pin!==1) $fatal(1,"RX finite peer full frame");
        if(sample_count != ((CASE==1)?11:10)) $fatal(1,"RX sample count");
        if(CASE==2) begin
            if(byte_valid || !framing_fault || received_byte!==0) $fatal(1,"bad stop must discard");
        end else begin
            if(!byte_valid || framing_fault || received_byte!==8'h5b) $fatal(1,"clean RX result");
        end
        if(false_start_count != ((CASE==1)?1:0)) $fatal(1,"false start count");
        $display("PASS UART_RX case=%0d valid=%0d byte=%02x fault=%0d false_starts=%0d samples=%0d",CASE,byte_valid,received_byte,framing_fault,false_start_count,sample_count);
        #100; $finish;
    end
    initial begin #150000; $fatal(1,"RX bounded timeout"); end
endmodule
