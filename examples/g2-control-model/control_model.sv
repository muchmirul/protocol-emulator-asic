`timescale 1ns/1ps
// Review proposal only: fixed toy resources, no ASIC/protocol/physical claim.
module control_model (
    input wire clk, reset, stop, start,
    input wire [3:0] row_count,
    input wire cfg_we,
    input wire [2:0] cfg_addr,
    input wire [7:0] cfg_due,
    input wire [2:0] cfg_action,
    input wire [7:0] cfg_operand,
    output wire running, done, fault,
    output reg [3:0] fault_code,
    output reg [7:0] tick,
    output reg [2:0] pc, state,
    output reg [7:0] row_due,
    output reg [2:0] row_action,
    output reg [7:0] row_operand,
    output reg issue_valid,
    output reg [2:0] issue_action,
    output reg [7:0] pin_value,
    output reg pin_oe, effect_valid,
    output reg p0_valid, p1_valid,
    output reg [1:0] mem_phase, pending_addr,
    output reg [7:0] response_data, dst,
    output wire response_valid,
    output reg [7:0] loaded
);
    localparam [2:0] IDLE=0, FETCH=1, HOLD=2, DRAIN=3, DONE=4, FAULT=5;
    localparam [2:0] NOP=0, OUT_IMM=1, READ=2, TAKE=3, OUT_DST=4;
    localparam [1:0] M_IDLE=0, WAIT1=1, WAIT2=2, RESPONSE=3;

    // Written only through the idle load port. Validity, not bits, resets.
    reg [7:0] table_due [0:7];
    reg [2:0] table_action [0:7];
    reg [7:0] table_operand [0:7];
    reg [3:0] active_count;
    reg [7:0] p0_data, p1_data;

    assign running = state==FETCH || state==HOLD || state==DRAIN;
    assign done = state==DONE;
    assign fault = state==FAULT;
    assign response_valid = mem_phase==RESPONSE;
    wire [8:0] entering_edge = {1'b0,tick} + 9'd1;
    wire dispatch = state==HOLD && {1'b0,row_due}==entering_edge;

    // Fixed four-byte data ROM; this is not writable SRAM or the control table.
    reg [7:0] read_mux;
    always @* begin
        case (pending_addr)
            0: read_mux=8'h00;
            1: read_mux=8'h3C;
            2: read_mux=8'hA5;
            3: read_mux=8'hFF;
        endcase
    end

    // Faults are determined from pre-edge state before ANY normal commit.
    reg [3:0] reject_code;
    always @* begin
        reject_code=0;
        if ((cfg_we && (state!=IDLE || start)) || (start && state!=IDLE))
            reject_code=1;
        else if (start && (row_count==0 || row_count>8))
            reject_code=2;
        else if (running && tick==255)
            reject_code=7;
        else if (state==FETCH) begin
            if (!loaded[pc]) reject_code=3;
            else if (table_action[pc]>OUT_DST ||
                    ((table_action[pc]==NOP || table_action[pc]==TAKE ||
                      table_action[pc]==OUT_DST) && table_operand[pc]!=0) ||
                    (table_action[pc]==READ && table_operand[pc]>3))
                reject_code=4;
            else if ({1'b0,table_due[pc]}<=entering_edge)
                reject_code=5;
        end else if (state==HOLD) begin
            if ({1'b0,row_due}<entering_edge) reject_code=5;
            else if (dispatch && ((row_action==READ && mem_phase!=M_IDLE) ||
                                 (row_action==TAKE && mem_phase!=RESPONSE)))
                reject_code=6;
        end
    end

    always @(posedge clk) begin
        issue_valid<=0;
        effect_valid<=0;
        if (reset) begin
            state<=IDLE; fault_code<=0; tick<=0; pc<=0; active_count<=0;
            loaded<=0; row_due<=0; row_action<=0; row_operand<=0;
            issue_action<=0; pin_value<=0; pin_oe<=0;
            p0_valid<=0; p1_valid<=0; p0_data<=0; p1_data<=0;
            mem_phase<=M_IDLE; pending_addr<=0; response_data<=0; dst<=0;
        end else if (stop) begin
            // Only reset clears a sticky fault. Rows remain loaded across STOP.
            if (!fault) state<=IDLE;
            tick<=0; pc<=0; active_count<=0;
            row_due<=0; row_action<=0; row_operand<=0; issue_action<=0;
            pin_value<=0; pin_oe<=0;
            p0_valid<=0; p1_valid<=0; p0_data<=0; p1_data<=0;
            mem_phase<=M_IDLE; pending_addr<=0; response_data<=0; dst<=0;
        end else if (fault) begin
            // Sticky until reset; no config/start/scheduled effect can execute.
        end else if (reject_code!=0) begin
            state<=FAULT; fault_code<=reject_code;
            pin_value<=0; pin_oe<=0;
            p0_valid<=0; p1_valid<=0; p0_data<=0; p1_data<=0;
            mem_phase<=M_IDLE; pending_addr<=0; response_data<=0; dst<=0;
        end else begin
            if (cfg_we) begin
                table_due[cfg_addr]<=cfg_due;
                table_action[cfg_addr]<=cfg_action;
                table_operand[cfg_addr]<=cfg_operand;
                loaded[cfg_addr]<=1;
            end
            if (start) begin
                active_count<=row_count;
                pc<=0; tick<=0; state<=FETCH;
            end
            if (running) begin
                tick<=entering_edge[7:0];
                // OUT sampled at k -> stage1 at k+1 -> output register at k+2.
                p0_valid<=0;
                p1_valid<=p0_valid;
                p1_data<=p0_data;
                if (p1_valid) begin
                    pin_value<=p1_data; pin_oe<=1; effect_valid<=1;
                end
                // Only one OLD memory phase case executes on this edge.
                case (mem_phase)
                    WAIT1: mem_phase<=WAIT2;
                    WAIT2: begin response_data<=read_mux; mem_phase<=RESPONSE; end
                endcase
                case (state)
                    FETCH: begin
                        row_due<=table_due[pc];
                        row_action<=table_action[pc];
                        row_operand<=table_operand[pc];
                        state<=HOLD;
                    end
                    HOLD: if (dispatch) begin
                        issue_valid<=1; issue_action<=row_action;
                        case (row_action)
                            OUT_IMM: begin p0_valid<=1; p0_data<=row_operand; end
                            READ: begin pending_addr<=row_operand[1:0]; mem_phase<=WAIT1; end
                            TAKE: begin dst<=response_data; mem_phase<=M_IDLE; end
                            OUT_DST: begin p0_valid<=1; p0_data<=dst; end
                        endcase
                        if ({1'b0,pc}+4'd1==active_count) state<=DRAIN;
                        else begin pc<=pc+3'd1; state<=FETCH; end
                    end
                    DRAIN: if (!p0_valid && !p1_valid && mem_phase==M_IDLE)
                        state<=DONE;
                endcase
            end
        end
    end
endmodule
