`timescale 1ns/1ps
// Independent contract checker. No DUT source-derived expectations or internal access.
module record_fetch_checker;
    parameter integer STORE_BYTES = 128;
    parameter integer RECORD_BYTES = 4;
    localparam integer RW = 8 * RECORD_BYTES;
    localparam integer CW = $clog2(RECORD_BYTES + 1);
    localparam integer LW = $clog2(RECORD_BYTES);
    localparam [4:0] BEGIN_LOAD=5'b10000, WRITE_BYTE=5'b01000,
                     SEAL=5'b00100, FETCH=5'b00010, CONSUME=5'b00001;
    logic clk=0, clear_control=0, begin_load=0, write_enable=0, seal=0;
    logic execution_active=0, fetch_request=0, consume_record=0, cancel=0;
    logic [7:0] write_address=0, write_data=0, fetch_address=0;
    wire request_ready, reject_now, fetch_accepted, consume_accepted;
    wire read_issued, assemble_event, error, record_valid, busy, response_valid;
    wire loading, executable_valid;
    wire [RW-1:0] record_data;
    wire [8:0] loaded_count;
    wire [CW-1:0] issued_count, assembled_count;
    wire [LW-1:0] response_lane, assemble_lane;
    wire [7:0] read_address;

    g2_record_fetch #(.STORE_BYTES(STORE_BYTES), .RECORD_BYTES(RECORD_BYTES)) dut (
        .clk(clk), .clear_control(clear_control), .begin_load(begin_load),
        .write_enable(write_enable), .write_address(write_address), .write_data(write_data),
        .seal(seal), .execution_active(execution_active), .fetch_request(fetch_request),
        .fetch_address(fetch_address), .consume_record(consume_record), .cancel(cancel),
        .request_ready(request_ready), .reject_now(reject_now),
        .fetch_accepted(fetch_accepted), .consume_accepted(consume_accepted),
        .read_issued(read_issued), .assemble_event(assemble_event), .error(error),
        .record_valid(record_valid), .record_data(record_data), .busy(busy),
        .loading(loading), .executable_valid(executable_valid), .loaded_count(loaded_count),
        .issued_count(issued_count), .assembled_count(assembled_count),
        .response_valid(response_valid), .response_lane(response_lane),
        .read_address(read_address), .assemble_lane(assemble_lane)
    );

    integer edges=0, checks=0, read_total=0, assembly_total=0;
    integer accepted_total=0, consumed_total=0, errors_total=0;
    integer completed_records=0, initialized_bytes=0;
    string suite="initial_clear";
    logic initialized=0;
    logic ref_loading=0, ref_executable=0, ref_busy=0, ref_valid=0;
    integer ref_count=0, accepted_edge=-1, accepted_base=0;
    integer ref_issued=0, ref_assembled=0;
    logic ref_response=0;
    integer ref_response_lane=0, ref_read_address=0, ref_assemble_lane=0;
    logic ref_fetch_event=0, ref_consume_event=0, ref_read_event=0;
    logic ref_assemble_event=0, ref_error=0;
    logic [7:0] written_bytes[0:STORE_BYTES-1];
    logic [RW-1:0] want_record;
    logic [RW-1:0] previous_record;
    logic [RW-1:0] held_record;
    integer i,j,mask,cut,action_kind,entry,addr,epoch;
    string negative_mode, trace_file;
    logic compact_mode;

    task automatic require(input logic condition, input string name);
        begin
            checks=checks+1;
            if (condition !== 1'b1) begin
                $display("FAIL suite=%s property=%s STORE=%0d RECORD=%0d edge=%0d time=%0t",
                         suite,name,STORE_BYTES,RECORD_BYTES,edges,$time);
                $display("  clear/cancel/exec=%b%b%b commands(begin/write/seal/fetch/consume)=%b%b%b%b%b wa=%0d fa=%0d wd=%02h",
                         clear_control,cancel,execution_active,begin_load,write_enable,
                         seal,fetch_request,consume_record,write_address,fetch_address,write_data);
                $display("  actual count=%0d busy=%b valid=%b pending=%b issued=%0d assembled=%0d error=%b fetch=%b consume=%b read=%b asm=%b",
                         loaded_count,busy,record_valid,response_valid,issued_count,assembled_count,
                         error,fetch_accepted,consume_accepted,read_issued,assemble_event);
                $display("  expected count=%0d busy=%b valid=%b pending=%b issued=%0d assembled=%0d error=%b fetch=%b consume=%b read=%b asm=%b",
                         ref_count,ref_busy,ref_valid,ref_response,ref_issued,ref_assembled,
                         ref_error,ref_fetch_event,ref_consume_event,ref_read_event,ref_assemble_event);
                $fatal(1,"record-fetch named acceptance failure");
            end
        end
    endtask

    function automatic logic address_ok(input integer address_value);
        address_ok = (address_value % RECORD_BYTES == 0) &&
                     (address_value + RECORD_BYTES <= ref_count);
    endfunction

    function automatic logic eligible_fetch;
        eligible_fetch = ref_executable && execution_active && !ref_loading &&
                         !ref_busy && !ref_response && !ref_valid && address_ok(fetch_address);
    endfunction

    function automatic logic illegal_command;
        integer command_count;
        begin
            command_count = int'(begin_load)+int'(write_enable)+int'(seal)+
                            int'(fetch_request)+int'(consume_record);
            illegal_command = command_count > 1;
            if (begin_load && execution_active) illegal_command=1;
            if (write_enable && (execution_active || !ref_loading ||
                ref_count >= STORE_BYTES || int'(write_address) != ref_count)) illegal_command=1;
            if (seal && (execution_active || !ref_loading || ref_count == 0 ||
                ref_count % RECORD_BYTES != 0)) illegal_command=1;
            if (fetch_request && !eligible_fetch()) illegal_command=1;
            if (consume_record && (!execution_active || !ref_valid)) illegal_command=1;
        end
    endfunction

    task automatic compare_state(input string phase);
        begin
            require(loaded_count === ref_count[8:0],{phase,"_loaded_count"});
            require(loading === ref_loading,{phase,"_loading"});
            require(executable_valid === ref_executable,{phase,"_image_permission"});
            require(busy === ref_busy,{phase,"_busy"});
            require(record_valid === ref_valid,{phase,"_record_valid"});
            require(response_valid === ref_response,{phase,"_response_valid"});
            require(issued_count === ref_issued[CW-1:0],{phase,"_issued_count"});
            require(assembled_count === ref_assembled[CW-1:0],{phase,"_assembled_count"});
            require({fetch_accepted,consume_accepted,read_issued,assemble_event,error} ===
                    {ref_fetch_event,ref_consume_event,ref_read_event,ref_assemble_event,ref_error},
                    {phase,"_event_reports"});
            if (ref_response)
                require(response_lane === ref_response_lane[LW-1:0],{phase,"_response_lane"});
            if (ref_read_event)
                require(read_address === ref_read_address[7:0],{phase,"_read_address"});
            if (ref_assemble_event)
                require(assemble_lane === ref_assemble_lane[LW-1:0],{phase,"_assemble_lane"});
        end
    endtask

    task automatic invalidate_runtime;
        begin
            ref_busy=0; ref_valid=0; ref_response=0;
            ref_issued=0; ref_assembled=0; accepted_edge=-1;
        end
    endtask

    // Event expectations use absolute age from an accepted request; no copied
    // response pipeline or DUT counters supply the expected schedule.
    task automatic tick(
        input logic [4:0] command, input logic active,
        input logic do_clear, input logic do_cancel,
        input integer write_addr, input logic [7:0] data, input integer fetch_addr
    );
        logic bad, ready;
        integer age, lane;
        begin
            previous_record=record_data;
            begin_load=command[4]; write_enable=command[3]; seal=command[2];
            fetch_request=command[1]; consume_record=command[0];
            execution_active=active; clear_control=do_clear; cancel=do_cancel;
            write_address=write_addr[7:0]; write_data=data; fetch_address=fetch_addr[7:0];
            #1;
            if (initialized) begin
                compare_state("before_edge");
                require(record_data === previous_record,"no_asynchronous_record_change");
                bad=illegal_command() && !do_clear && !do_cancel;
                ready=eligible_fetch() && !do_clear && !do_cancel &&
                      !(begin_load || write_enable || seal || consume_record);
                require(reject_now === bad,"preedge_reject_now");
                require(request_ready === ready,"preedge_request_ready");
            end else begin
                bad=0;
                require(do_clear,"first_operation_must_clear");
            end
            want_record=previous_record;
            clk=1;
            edges=edges+1;
            ref_fetch_event=0; ref_consume_event=0; ref_read_event=0;
            ref_assemble_event=0; ref_error=0;
            if (do_clear) begin
                ref_loading=0; ref_count=0; ref_executable=0;
                invalidate_runtime();
                ref_read_address=0; ref_response_lane=0; ref_assemble_lane=0;
            end else if (do_cancel) begin
                invalidate_runtime();
            end else if (bad) begin
                ref_error=1;
                errors_total=errors_total+1;
                invalidate_runtime();
            end else if (!active) begin
                invalidate_runtime();
                if (begin_load) begin
                    ref_loading=1; ref_count=0; ref_executable=0;
                end else if (write_enable) begin
                    written_bytes[ref_count]=data;
                    ref_count=ref_count+1;
                    initialized_bytes=initialized_bytes+1;
                end else if (seal) begin
                    ref_loading=0; ref_executable=1;
                end
            end else if (fetch_request) begin
                accepted_edge=edges;
                accepted_base=fetch_addr;
                ref_busy=1; ref_valid=0; ref_response=0;
                ref_issued=0; ref_assembled=0;
                ref_fetch_event=1; accepted_total=accepted_total+1;
            end else if (consume_record) begin
                ref_valid=0;
                ref_consume_event=1; consumed_total=consumed_total+1;
                // Counter disposition on consume is confirmed by the interface.
            end else if (ref_busy) begin
                age=edges-accepted_edge;
                ref_read_event=(age>=1 && age<=RECORD_BYTES);
                ref_assemble_event=(age>=2 && age<=RECORD_BYTES+1);
                ref_response=ref_read_event;
                if (ref_read_event) begin
                    lane=age-1;
                    ref_response_lane=lane;
                    ref_read_address=accepted_base+lane;
                    ref_issued=age;
                    read_total=read_total+1;
                end
                if (ref_assemble_event) begin
                    lane=age-2;
                    ref_assemble_lane=lane;
                    ref_assembled=age-1;
                    want_record[8*lane +:8]=written_bytes[accepted_base+lane];
                    assembly_total=assembly_total+1;
                    if (age==RECORD_BYTES+1) begin
                        ref_busy=0; ref_valid=1;
                        completed_records=completed_records+1;
                    end
                end
            end else begin
                ref_response=0;
            end
            #1;
            initialized=1;
            compare_state("after_edge");
            require(record_data === want_record,"record_lane_value_and_other_bits_hold");
            clk=0;
            #1;
            compare_state("falling_edge");
            require(record_data === want_record,"falling_record_hold");
        end
    endtask

    function automatic logic [7:0] byte_pattern(input integer address_value, input integer epoch_value);
        // Odd multiplier permutes all byte values over a 256-byte image.
        byte_pattern=(address_value*73 + epoch_value*41 + 19) % 256;
    endfunction

    task automatic load_image(input integer length, input integer epoch_value);
        integer index;
        begin
            tick(BEGIN_LOAD,0,0,0,0,0,0);
            for (index=0;index<length;index=index+1)
                tick(WRITE_BYTE,0,0,0,index,byte_pattern(index,epoch_value),0);
            tick(SEAL,0,0,0,0,0,0);
        end
    endtask

    task automatic fetch_complete(input integer base, input integer holds);
        integer offset,wait_index;
        begin
            tick(FETCH,1,0,0,0,0,base);
            for (offset=1;offset<=RECORD_BYTES+1;offset=offset+1)
                tick(0,1,0,0,0,0,base);
            for (wait_index=0;wait_index<holds;wait_index=wait_index+1)
                tick(0,1,0,0,0,0,base);
        end
    endtask

    task automatic drain_no_stale;
        integer offset;
        begin
            for (offset=0;offset<RECORD_BYTES+2;offset=offset+1)
                tick(0,1,0,0,0,0,0);
        end
    endtask

    initial begin
        compact_mode=$test$plusargs("compact");
        if ($value$plusargs("vcd=%s",trace_file)) begin
            $dumpfile(trace_file);
            $dumpvars(0,record_fetch_checker);
        end
        #1;
        tick(5'b11111,0,1,1,255,8'hff,255);
        if ($value$plusargs("negative=%s",negative_mode)) begin
            suite="negative_latency_setup";
            load_image(RECORD_BYTES,3);
            tick(FETCH,1,0,0,0,0,0);
            for (i=1;i<=RECORD_BYTES;i=i+1) tick(0,1,0,0,0,0,0);
            suite="negative_one_edge_early_valid";
            require(record_valid===1'b1,"deliberately_wrong_valid_at_k_plus_R");
            $display("NEGATIVE_EXPECTATION_ACCEPTED -- sensitivity not established");
            $finish;
        end
        if (compact_mode) begin
            suite="compact_causal_load_and_fetch";
            load_image(2*RECORD_BYTES,4);
            fetch_complete(0,2);
            tick(CONSUME,1,0,0,0,0,0);
            fetch_complete(RECORD_BYTES,0);
            tick(5'b00011,1,0,0,0,0,0);
            drain_no_stale();
            $display("PASS compact_fetch STORE=%0d RECORD=%0d edges=%0d checks=%0d",STORE_BYTES,RECORD_BYTES,edges,checks);
            $finish;
        end

        suite="preload_and_order_errors";
        tick(WRITE_BYTE,0,0,0,0,8'hf0,0);
        tick(SEAL,0,0,0,0,0,0);
        tick(FETCH,1,0,0,0,0,0);
        tick(FETCH,0,0,0,0,0,0);
        tick(CONSUME,0,0,0,0,0,0);
        tick(BEGIN_LOAD,0,0,0,0,0,0);
        tick(SEAL,0,0,0,0,0,0);
        tick(WRITE_BYTE,0,0,0,1,8'hdd,0);
        for(i=0;i<RECORD_BYTES-1;i=i+1)
            tick(WRITE_BYTE,0,0,0,i,byte_pattern(i,1),0);
        tick(SEAL,0,0,0,0,0,0);
        tick(WRITE_BYTE,0,0,0,RECORD_BYTES-1,byte_pattern(RECORD_BYTES-1,1),0);
        tick(SEAL,0,0,0,0,0,0);
        tick(WRITE_BYTE,0,0,0,0,8'hff,0);
        tick(SEAL,0,0,0,0,0,0);
        fetch_complete(0,3);
        tick(CONSUME,1,0,0,0,0,0);

        suite="full_capacity_each_entry_lane";
        load_image(STORE_BYTES,2);
        // Sealed write and out-of-range/write-wrap requests cannot overwrite bytes.
        tick(WRITE_BYTE,0,0,0,0,8'hff,0);
        for(entry=0;entry<STORE_BYTES;entry=entry+RECORD_BYTES) begin
            fetch_complete(entry,entry==0 ? 2 : 0);
            tick(CONSUME,1,0,0,0,0,entry);
        end
        suite="all_address_acceptance_boundaries";
        for(addr=0;addr<256;addr=addr+1) begin
            tick(FETCH,1,0,0,0,0,addr);
            // Accepted aligned requests are explicitly canceled; rejects are faults.
            tick(0,1,0,1,0,0,addr);
        end

        suite="open_load_capacity_and_cancel";
        tick(BEGIN_LOAD,0,0,0,0,0,0);
        for(i=0;i<STORE_BYTES;i=i+1)
            tick(WRITE_BYTE,0,0,0,i,byte_pattern(i,5),0);
        tick(WRITE_BYTE,0,0,0,STORE_BYTES % 256,8'hff,0);
        tick(WRITE_BYTE,0,0,0,255,8'hee,0);
        tick(SEAL,0,0,1,0,0,0); // Cancel masks seal; open load survives.
        tick(SEAL,0,0,0,0,0,0);
        fetch_complete(STORE_BYTES-RECORD_BYTES,0);
        tick(CONSUME,1,0,0,0,0,0);

        suite="every_fetch_cut_cancel_inactive_or_earlyconsume";
        for(action_kind=0;action_kind<3;action_kind=action_kind+1)
            for(cut=0;cut<=RECORD_BYTES;cut=cut+1) begin
                tick(FETCH,1,0,0,0,0,0);
                for(i=0;i<cut;i=i+1) tick(0,1,0,0,0,0,0);
                if(action_kind==0) tick(5'b11111,1,0,1,0,8'hfa,0);
                else if(action_kind==1) tick(0,0,0,0,0,0,0);
                else tick(CONSUME,1,0,0,0,0,0);
                drain_no_stale();
                fetch_complete(RECORD_BYTES,0);
                tick(CONSUME,1,0,0,0,0,0);
            end

        suite="repeated_request_final_request_and_held_conflict";
        tick(FETCH,1,0,0,0,0,0);
        tick(FETCH,1,0,0,0,0,RECORD_BYTES);
        // An asserted level is evaluated each edge: no hidden edge detector.
        tick(FETCH,1,0,0,0,0,RECORD_BYTES);
        tick(FETCH,1,0,0,0,0,RECORD_BYTES);
        tick(FETCH,0,0,0,0,0,0);
        tick(FETCH,0,0,0,0,0,0); // Consecutive independent errors stay high.
        drain_no_stale();
        tick(FETCH,1,0,0,0,0,0);
        for(i=0;i<RECORD_BYTES;i=i+1) tick(0,1,0,0,0,0,0);
        tick(FETCH,1,0,0,0,0,RECORD_BYTES); // Would be last assembly; error vetoes it.
        drain_no_stale();
        fetch_complete(0,0);
        tick(FETCH|CONSUME,1,0,0,0,0,RECORD_BYTES);
        drain_no_stale();
        fetch_complete(RECORD_BYTES,0);
        tick(0,1,0,1,0,0,0); // Cancel held record; image stays executable.
        fetch_complete(0,0);
        tick(0,0,0,0,0,0,0); // Inactive also discards held record.

        suite="all_command_masks_on_final_assembly";
        for(mask=0;mask<32;mask=mask+1) begin
            tick(FETCH,1,0,0,0,0,0);
            for(i=0;i<RECORD_BYTES;i=i+1) tick(0,1,0,0,0,0,0);
            tick(mask[4:0],1,0,0,0,8'hfa,0);
            tick(0,1,0,1,0,0,0);
        end

        suite="all_command_masks_loading_and_held";
        for(mask=0;mask<32;mask=mask+1) begin
            // Clear dominates even every conflicting command simultaneously.
            tick(mask[4:0],1,1,0,255,8'hfb,255);
            tick(BEGIN_LOAD,0,0,0,0,0,0);
            tick(mask[4:0],0,0,0,0,byte_pattern(0,7),0);
            // Explicit cancel masks every command, preserves open-load metadata.
            tick(mask[4:0],0,0,1,255,8'hfc,255);
            load_image(RECORD_BYTES,8);
            fetch_complete(0,0);
            tick(mask[4:0],1,0,0,0,8'hfd,0);
            tick(mask[4:0],1,0,1,255,8'hfe,255);
        end

        suite="clear_pending_and_reloaded_extent";
        load_image(STORE_BYTES,9);
        tick(FETCH,1,0,0,0,0,STORE_BYTES-RECORD_BYTES);
        tick(0,1,0,0,0,0,0);
        tick(5'b11111,1,1,1,255,8'hff,255);
        tick(FETCH,1,0,0,0,0,STORE_BYTES-RECORD_BYTES);
        drain_no_stale();
        load_image(RECORD_BYTES,10);
        tick(FETCH,1,0,0,0,0,RECORD_BYTES); // Old physical bytes are not current extent.
        fetch_complete(0,0);
        tick(CONSUME,1,0,0,0,0,0);
        tick(BEGIN_LOAD,0,0,0,0,0,0);
        tick(0,1,0,0,0,0,0); // Loading flag alone while active is not an error.
        tick(FETCH,1,0,0,0,0,0);
        tick(WRITE_BYTE,0,0,1,0,8'hff,0); // Canceled write does not advance extent.
        for(i=0;i<RECORD_BYTES;i=i+1)
            tick(WRITE_BYTE,0,0,0,i,byte_pattern(i,11),0);
        tick(SEAL,0,0,0,0,0,0);
        fetch_complete(0,1);
        tick(CONSUME,1,0,0,0,0,0);
        $display("PASS record_fetch_checker STORE=%0d RECORD=%0d edges=%0d checks=%0d accepted=%0d consumed=%0d completed=%0d reads=%0d assemblies=%0d errors=%0d writes=%0d",
                 STORE_BYTES,RECORD_BYTES,edges,checks,accepted_total,consumed_total,
                 completed_records,read_total,assembly_total,errors_total,initialized_bytes);
        $finish;
    end
endmodule
