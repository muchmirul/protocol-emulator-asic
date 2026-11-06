`timescale 1ns/1ps
module tb;
    logic clk=0;
    always #50 clk=~clk;
    logic clear=0,run_start=0,cancel=0,running=0,action_accept=1,global_veto=0;
    logic tx_begin=0,tx_we=0,rx_re=0;
    logic [3:0] tx_addr=0,rx_addr=0;
    logic [7:0] tx_data=0;
    logic [4:0] start_tx_count=0,start_rx_capacity=0;
    logic load_literal=0,tx_req=0,tx_load=0,drive=0,shift=0,rx_push=0,drop=0;
    logic dir=0,bit_in=0,load_collect=0;
    logic [7:0] literal_data=0;
    wire rx_read_valid,driven,shift_valid,collect,tx_response_valid,tx_pending,rx_pending_valid;
    wire [7:0] rx_read_data,shift_data,tx_response_data,rx_pending_data,raw_reason;
    wire [3:0] nbit,tx_pending_addr,rx_pending_addr;
    wire [4:0] initialized_tx_count,consumed,rx_capacity,rx_count;
    wire proposed_driven,raw_illegal,raw_tx_empty,raw_rx_full,raw_fault;
    wire action_fire,tx_response_fire,rx_commit_fire;
    g2_ac_serial_payload dut(.*);
    integer checks=0,edge_number=0,physical_edges=0,i;
    always @(posedge clk) physical_edges=physical_edges+1;
    string vcd_path;

    task automatic check(input logic good,input string label_text);
        begin
            checks=checks+1;
            if (good !== 1'b1) begin
                $display("FAIL edge=%0d check=%0d %s",edge_number,checks,label_text);
                $fatal(1,"unit assertion failed");
            end
        end
    endtask
    task automatic tick;
        begin
            @(posedge clk); #1;
            edge_number=edge_number+1;
            $display("EDGE %0d Shift=%h Driven=%b sv=%b nbit=%0d collect=%b TX=%0d/%0d init=%0d pending=%b valid=%b RX=%0d/%0d pending=%b",
                edge_number,shift_data,driven,shift_valid,nbit,collect,consumed,initialized_tx_count,
                initialized_tx_count,tx_pending,tx_response_valid,rx_count,rx_capacity,rx_pending_valid);
            @(negedge clk);
        end
    endtask
    task automatic idle_actions;
        begin load_literal=0;tx_req=0;tx_load=0;drive=0;shift=0;rx_push=0;drop=0; end
    endtask
    task automatic fault_reason(input logic [7:0] reason,input string label_text);
        begin #1;check(raw_fault && raw_reason===reason,label_text);end
    endtask
    task automatic start_run(input logic [4:0] ntx,input logic [4:0] nrx);
        begin
            idle_actions();running=0;start_tx_count=ntx;start_rx_capacity=nrx;run_start=1;
            #1;check(!raw_fault,"legal start bounds");tick();run_start=0;running=1;
            check(initialized_tx_count===ntx && rx_capacity===nrx && consumed===0 && rx_count===0,
                  "RUN sets finite bounds/counts");
            check(shift_data===0 && driven===0 && !shift_valid && nbit===0 && !collect &&
                  !tx_pending && !tx_response_valid && !rx_pending_valid &&
                  tx_response_data===0 && tx_pending_addr===0 && rx_pending_data===0 && rx_pending_addr===0,
                  "RUN zero private stages/data/valid");
        end
    endtask
    task automatic load_lit(input logic [7:0] data,input logic collecting);
        begin
            literal_data=data;load_collect=collecting;load_literal=1;
            #1;check(!raw_fault,"literal guard");tick();load_literal=0;
            check(shift_data===data && shift_valid && nbit===0 && collect===collecting,
                  "literal accepted");
        end
    endtask
    task automatic receive_byte(input logic [7:0] data);
        integer b;
        begin
            load_lit(8'h00,1);
            dir=0;shift=1;
            for(b=7;b>=0;b=b-1) begin bit_in=data[b];tick();end
            shift=0;
            check(shift_data===data && nbit===8 && collect,"eight old-state captures complete");
        end
    endtask
    task automatic request_tx;
        begin
            tx_req=1;#1;check(!raw_fault,"TX_REQ legal");tick();tx_req=0;
            check(tx_pending && !tx_response_valid,"request not same-edge response");
        end
    endtask
    task automatic cancel_edge;
        begin
            idle_actions();cancel=1;tick();cancel=0;
            check(!tx_pending && !tx_response_valid && !rx_pending_valid && !shift_valid &&
                  nbit===0 && !collect,"cancel kills pending/valid/private lifecycle");
        end
    endtask
    task automatic read_prefix(input logic [3:0] addr,input logic [7:0] data);
        begin
            running=0;rx_re=1;rx_addr=addr;#1;
            check(rx_read_valid && rx_read_data===data,"offRUN complete prefix byte");
            rx_re=0;
        end
    endtask

    initial begin
        if (!$value$plusargs("vcd=%s",vcd_path)) vcd_path="unit.vcd";
        $dumpfile(vcd_path);$dumpvars(0,tb);
        clear=1;tick();clear=0;
        check(initialized_tx_count===0 && consumed===0 && rx_count===0,
              "fixture clear finite metadata");
        rx_re=1;#1;check(!rx_read_valid && rx_read_data===8'bx,"invalid array word stays X externally");rx_re=0;
        tx_begin=1;tick();tx_begin=0;
        tx_we=1;tx_addr=0;tx_data=8'ha6;tick();
        tx_addr=1;tx_data=8'h5b;tick();
        tx_addr=2;tx_data=8'hc3;tick();tx_we=0;
        check(initialized_tx_count===3,"ordered initialized prefix");
        tx_we=1;tx_addr=4;fault_reason(8'h13,"out-of-order public write rejects");tick();tx_we=0;
        check(initialized_tx_count===3,"bad write does not extend initialized prefix");
        run_start=1;start_tx_count=4;start_rx_capacity=2;
        fault_reason(8'h13,"armed TX beyond initialized rejects");tick();
        check(rx_capacity===0,"invalid start bounds not installed");
        start_tx_count=2;fault_reason(8'h13,"TX extent equality mismatch rejects subset");tick();
        start_tx_count=17;fault_reason(8'h13,"TX bound above16 rejects");tick();
        start_tx_count=3;start_rx_capacity=17;fault_reason(8'h13,"RX bound above16 rejects");tick();run_start=0;
        start_run(3,2);
        check(initialized_tx_count===3,"RUN retains preload extent");
        request_tx();
        check(tx_pending_addr===0 && consumed===0 && shift_data===0,"TX request index not consumption");
        action_accept=0;#1;check(tx_response_fire,"response independent of action_accept");tick();
        check(!tx_pending && tx_response_valid && tx_response_data===8'ha6 && consumed===0 && shift_data===0,
              "q+1 registered TX response without Shift overwrite");
        tick();tick();
        check(tx_response_valid && tx_response_data===8'ha6 && consumed===0,"held valid response");
        tx_load=1;load_collect=0;#1;
        check(!raw_fault && !action_fire,"accept false holds named TX_LOAD");tick();
        check(tx_response_valid && consumed===0 && !shift_valid,"no consume while unaccepted");
        action_accept=1;tick();tx_load=0;
        check(shift_data===8'ha6 && shift_valid && nbit===0 && !collect && consumed===1 && !tx_response_valid,
              "accepted old valid consume exactly once");
        dir=0;drive=1;shift=1;bit_in=1;#1;
        check(proposed_driven===1 && !raw_fault,"proposed old A6 endpoint before accept");tick();idle_actions();
        check(shift_data===8'h4d && driven===1 && nbit===1,"old A6 to4D and Driven1 atomic");
        tick();check(shift_data===8'h4d && driven===1 && nbit===1,"unselected serial holds");
        dir=1;drive=1;shift=1;bit_in=0;tick();idle_actions();
        check(shift_data===8'h26 && driven===1 && nbit===2,"right shift and old low endpoint");
        drive=1;dir=0;action_accept=0;#1;check(proposed_driven===0 && !action_fire,"proposed endpoint no stored bypass");
        tick();drive=0;action_accept=1;check(driven===1,"unaccepted drive holds endpoint");
        request_tx();tick();
        check(tx_response_valid && tx_response_data===8'h5b,"second byte read initialized index1");
        tx_load=1;tick();tx_load=0;check(consumed===2 && shift_data===8'h5b,"second consumption");
        request_tx();tick();tx_load=1;tick();tx_load=0;
        check(consumed===3 && shift_data===8'hc3,"last initialized TX consumption");
        tx_req=1;fault_reason(8'h16,"initialized TX extent exhausted");tick();tx_req=0;
        check(consumed===3 && initialized_tx_count===3 && !tx_pending,"empty request no consumption");

        start_run(3,2);request_tx();cancel_edge();
        check(consumed===0 && initialized_tx_count===3,"pending cancel no consumption/preload loss");
        request_tx();tick();check(tx_response_valid,"response ready before cancel");cancel_edge();
        check(consumed===0,"valid response cancel no consumption");
        request_tx();global_veto=1;#1;check(!tx_response_fire,"global veto suppresses q+1 response");
        tick();global_veto=0;check(!tx_pending && !tx_response_valid && consumed===0,"veto kills pending response");
        request_tx();tx_load=1;fault_reason(8'h13,"TX_LOAD q+1 cannot consume newly arriving response");
        #1;check(!tx_response_fire,"raw source fault suppresses simultaneous automatic response");
        tick();tx_load=0;check(consumed===0 && !tx_response_valid,"missing source no wait/bypass");
        request_tx();tx_req=1;fault_reason(8'h13,"second request pending rejects");tick();tx_req=0;
        request_tx();tick();tx_req=1;fault_reason(8'h13,"second request valid rejects");tick();tx_req=0;
        tx_begin=1;fault_reason(8'h13,"cannot clear TX extent in RUN");tick();tx_begin=0;
        tx_we=1;tx_addr=3;tx_data=0;fault_reason(8'h13,"cannot write TX in RUN");tick();tx_we=0;
        check(initialized_tx_count===3 && consumed===0,"RUN misuse retains initialized memory metadata");

        start_run(3,2);drive=1;fault_reason(8'h13,"drive without valid source");tick();drive=0;
        shift=1;fault_reason(8'h13,"shift without valid source");tick();shift=0;
        tx_load=1;fault_reason(8'h13,"missing TX response no implicit wait");tick();tx_load=0;
        load_lit(8'ha6,0);load_literal=1;drive=1;literal_data=8'h00;
        fault_reason(8'h13,"LOAD+DRIVE conflict before effects");tick();idle_actions();
        check(shift_data===8'ha6 && driven===0,"conflict no new source/output write");
        load_lit(8'ha6,0);load_literal=1;shift=1;
        fault_reason(8'h13,"LOAD+SHIFT conflict");tick();idle_actions();check(shift_data===8'ha6,"conflict no shift");
        load_lit(8'ha6,1);load_literal=1;literal_data=8'h12;
        fault_reason(8'h13,"LOAD over partial unpublished byte");tick();load_literal=0;
        check(shift_data===8'ha6,"unpublished load does not overwrite");
        load_lit(8'h00,1);dir=0;shift=1;bit_in=1;
        for(i=0;i<8;i=i+1) tick();
        check(nbit===8 && shift_data===8'hff && collect,"eight shifts accepted");
        fault_reason(8'h13,"ninth shift rejects");tick();shift=0;
        check(shift_data===8'hff && !shift_valid,"ninth shift no ordinary data write");
        receive_byte(8'h3d);load_literal=1;literal_data=8'h88;
        fault_reason(8'h13,"LOAD over complete unpublished byte");tick();load_literal=0;
        check(shift_data===8'h3d && rx_count===0,"complete unpublished byte not overwritten");
        load_lit(8'h00,1);rx_push=1;fault_reason(8'h13,"RX_PUSH before eight bits");tick();rx_push=0;
        receive_byte(8'h3d);drop=1;tick();drop=0;
        check(!shift_valid && nbit===0 && !collect && rx_count===0,"DROP unpublished byte no publish");

        receive_byte(8'h3d);rx_push=1;#1;check(!raw_fault,"RX snapshot legal");tick();rx_push=0;
        check(rx_pending_valid && rx_pending_data===8'h3d && rx_pending_addr===0 && rx_count===0 && collect,
              "RX_PUSH captures old byte/index not same-edge publish");
        action_accept=0;drive=1;dir=0;#1;
        check(rx_commit_fire && !action_fire,"RX commit independent of action_accept");tick();drive=0;action_accept=1;
        check(!rx_pending_valid && rx_count===1 && !collect && shift_data===8'h3d && driven===0,
              "next edge commit once/clear collect/hold unaccepted output");
        tick();check(rx_count===1,"no duplicate RX commit");
        rx_re=1;rx_addr=0;#1;check(!rx_read_valid && rx_read_data===8'bx,"RX read blocked in RUN");rx_re=0;
        receive_byte(8'h5a);rx_push=1;tick();rx_push=0;
        check(rx_pending_addr===1,"second RX slot index");
        global_veto=1;drive=1;#1;check(!rx_commit_fire && !action_fire,"STOP/global veto cancels commit and action");
        tick();global_veto=0;drive=0;
        check(rx_count===1 && !rx_pending_valid,"commit veto retains only earlier prefix");
        cancel_edge();read_prefix(0,8'h3d);rx_re=1;rx_addr=1;#1;
        check(!rx_read_valid && rx_read_data===8'bx,"prefix bound excludes canceled slot");rx_re=0;running=1;
        receive_byte(8'hc3);rx_push=1;tick();rx_push=0;cancel_edge();
        check(rx_count===1,"explicit cancel kills pending RX only");
        read_prefix(0,8'h3d);running=1;
        receive_byte(8'h7e);rx_push=1;tick();rx_push=0;drop=1;
        fault_reason(8'h13,"DROP illegal with pending RX");#1;check(!rx_commit_fire,"DROP fault vetoes automatic publish");
        tick();drop=0;check(rx_count===1 && !rx_pending_valid,"pending DROP no prefix growth");
        receive_byte(8'h11);rx_push=1;tick();rx_push=0;load_literal=1;literal_data=8'h99;
        fault_reason(8'h13,"LOAD illegal with pending RX");tick();load_literal=0;
        check(shift_data===8'h11 && rx_count===1 && !rx_pending_valid,"pending LOAD no overwrite/publish");
        receive_byte(8'hc3);rx_push=1;tick();rx_push=0;tick();
        check(rx_count===2 && !collect,"second complete byte successful prefix");
        read_prefix(0,8'h3d);read_prefix(1,8'hc3);running=1;
        receive_byte(8'h99);rx_push=1;fault_reason(8'h17,"full RX rejects without storing");tick();rx_push=0;
        check(rx_count===2,"full bound does not increment");
        load_collect=0;
        for(i=0;i<3;i=i+1) begin request_tx();tick();tx_load=1;tick();tx_load=0;end
        rx_push=1;tx_req=1;fault_reason(8'h13,"lowest reason13 over simultaneous16 and17");
        #1;check(raw_illegal && raw_tx_empty && raw_rx_full,"raw local reason causes exposed together");
        tick();idle_actions();
        cancel_edge();read_prefix(0,8'h3d);read_prefix(1,8'hc3);

        start_run(3,0);check(initialized_tx_count===3,"new RUN retains preload after all cancellation");
        rx_re=1;running=0;rx_addr=0;#1;check(!rx_read_valid && rx_read_data===8'bx,"new RUN hides stale RX array by count");
        rx_re=0;running=1;
        receive_byte(8'h42);rx_push=1;fault_reason(8'h17,"zero RX capacity full");tick();rx_push=0;
        load_lit(8'h80,0);global_veto=1;drive=1;shift=1;bit_in=1;
        #1;check(!raw_fault && !action_fire && proposed_driven===1,"external policy veto independent raw guards");
        tick();global_veto=0;idle_actions();
        check(shift_data===8'h80 && driven===0 && nbit===0,"external veto no Shift/Driven effect");
        cancel_edge();running=0;
        tx_begin=1;tick();tx_begin=0;tx_we=1;
        for(i=0;i<16;i=i+1) begin tx_addr=i;tx_data=i;tick();end
        tx_we=0;check(initialized_tx_count===16,"finite prefix reaches16 without wrap");
        tx_we=1;tx_addr=0;fault_reason(8'h13,"seventeenth preload rejects");tick();tx_we=0;
        check(initialized_tx_count===16,"preload count remains16");
        start_run(16,16);
        for(i=0;i<16;i=i+1) begin
            request_tx();check(tx_pending_addr===i[3:0],"finite TX request index");tick();
            check(tx_response_valid && tx_response_data===i[7:0],"finite TX response byte");
            tx_load=1;load_collect=0;tick();tx_load=0;
            check(consumed===i+1,"finite consumed count no wrap");
        end
        tx_req=1;fault_reason(8'h16,"seventeenth TX request empty");tick();tx_req=0;
        check(consumed===16,"consumed16 survives rejected extra request");
        for(i=0;i<16;i=i+1) begin
            receive_byte(8'h80+i[7:0]);rx_push=1;tick();rx_push=0;
            check(rx_pending_addr===i[3:0] && rx_count===i,"RX slot address/count before commit");
            tick();check(rx_count===i+1 && !collect,"RX count through16 no wrap");
        end
        cancel_edge();running=0;
        for(i=0;i<16;i=i+1) read_prefix(i[3:0],8'h80+i[7:0]);
        tx_begin=1;tick();tx_begin=0;start_run(0,0);
        tx_req=1;fault_reason(8'h16,"empty initialized TX start");tick();tx_req=0;
        check(consumed===0 && initialized_tx_count===0,"empty start does not expose stale TX bytes");
        cancel_edge();running=0;load_literal=1;
        fault_reason(8'h13,"offRUN action misuse");tick();load_literal=0;
        repeat(3) tick();
        check(physical_edges===edge_number,"every physical edge accounted by unit trace");
        $display("PASS ac-shared hand-derived checks=%0d edges=%0d physical_edges=%0d",checks,edge_number,physical_edges);
        $finish;
    end
endmodule
