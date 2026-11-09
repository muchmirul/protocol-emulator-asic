`timescale 1ns/1ps
// Isolated experimental A32 consumer; public fixture controls are not a G1 host.
module g2_a32 #(parameter integer IMAGE_BYTES=128)(
 input wire clk, clear_execution, stop,
 input wire begin_load, image_we, input wire [7:0] image_address,image_data,
 input wire seal, tx_we, input wire [3:0] tx_address, input wire [7:0] tx_data,
 input wire arm, input wire [4:0] arm_tx_count,arm_rx_capacity,
 input wire start, input wire [5:0] entry_row,
 input wire [7:0] initial_value,initial_oe,drive_allow,open_drain,
 input wire [7:0] observed_pins,
 input wire rx_re, input wire [3:0] rx_read_address,
 output wire [7:0] rx_read_data, output wire rx_read_valid,
 output wire [7:0] pin_value,pin_oe,
 output reg running,done,fault, output reg [7:0] reason,
 output wire [4:0] consumed_tx,rx_count,
 output reg [20:0] run_ticks,
 output wire reject_now, output wire fire
);
 localparam [21:0] WATCHDOG=22'd2000000;
 reg armed;
 reg [4:0] armed_rx_capacity;
 reg [7:0] pc;
 reg [20:0] E,D,L;
 reg due_valid,limit_valid;
 reg flag;
 reg [7:0] cmask,cvalue;
 reg [4:0] loop0,loop1;
 reg [18:0] gate_wait_limit;
 reg wait_reason;
 reg [13:0] wait_count;
 reg wait_seen;
 wire [21:0] now22={1'b0,run_ticks}+22'd1;
 wire [31:0] held_record;
 wire held_valid,fetch_busy,fetch_response_valid,fetch_ready,fetch_reject;
 wire image_executable,loading;
 wire [8:0] loaded_count;
 wire [2:0] fetch_issued_count,fetch_assembled_count;
 wire [1:0] fetch_response_lane,fetch_assemble_lane;
 wire fetch_accepted,consume_accepted,fetch_error,fetch_read,fetch_assemble;
 wire [7:0] fetch_read_address;
 wire [4:0] op=held_record[31:27];
 wire [5:0] next_row=held_record[26:21];
 wire stamp=held_record[20];
 wire [19:0] arg=held_record[19:0];
 wire active=running&&held_valid;
 wire static_illegal,static_bounds,timer_bypass,is_wait,is_end,is_programmed_fault;
 wire condition_value,shift_bit;
 wire [5:0] decoded_next,branch_row,successor_row;
 wire [7:0] shift_q;
 wire driven_q,shift_valid,collect;
 wire [3:0] nbit;
 wire [4:0] initialized_tx_count,rx_capacity;
 wire [7:0] tx_response_data,rx_pending_data;
 wire tx_response_valid,tx_pending,rx_pending_valid;
 wire [3:0] tx_pending_addr,rx_pending_addr;
 wire proposed_driven,data_illegal,data_empty,data_full,data_fault;
 wire [7:0] data_reason;
 wire data_fire,tx_response_fire,rx_commit_fire;
 wire [7:0] gvalue,goe,allow_q,od_q,proposed_value,proposed_oe;
 wire [2:0] route_pin;
 wire [1:0] route_mode;
 wire route_active,pin_illegal,pin_policy,pin_fault,pin_fire;
 wire [7:0] pin_reason;
 wire [3:0] host_count={3'b0,begin_load}+{3'b0,image_we}+{3'b0,seal}
  +{3'b0,tx_we}+{3'b0,arm}+{3'b0,start};
 wire [8:0] entry_end={1'b0,entry_row,2'b00}+9'd4;
 wire host_illegal=(host_count>1)||(running&&host_count!=0)||(running&&rx_re)
  ||(tx_we&&(!loading||initialized_tx_count>=16||{1'b0,tx_address}!=initialized_tx_count))
  ||(arm&&(!image_executable||loading||fault||reason==8'h03
    ||arm_tx_count!=initialized_tx_count||arm_tx_count>16||arm_rx_capacity>16))
  ||(start&&(!image_executable||!armed||loading||fault||reason==8'h03));
 wire start_bounds=start&&!running&&(entry_end>loaded_count||entry_end>IMAGE_BYTES);
 wire start_policy=start&&!running&&((((initial_value|initial_oe|open_drain)&~drive_allow)!=0)
  ||((initial_value&open_drain)!=0));
 wire start_candidate=start&&!running&&!host_illegal&&!start_bounds&&!start_policy;
 wire begin_accepted=begin_load&&!running&&(host_count==1)&&!stop&&!clear_execution;
 wire eligible=active&&(timer_bypass||!due_valid||now22=={1'b0,D});
 wire wait_predicate=condition_value;
 wire wait_success=wait_predicate&&(!wait_seen ? arg[19:6]==0 : wait_count>=arg[19:6]-1'b1);
 wire retire_candidate=eligible&&(!is_wait||wait_success)&&!is_programmed_fault;
 wire end_candidate=retire_candidate&&is_end;
 wire [21:0] timer_value=(op==5'h10||op==5'h12)
  ? {1'b0,E}+{2'b0,arg} : {2'b0,arg};
 wire dynamic_illegal=eligible&&(
  ((op==5'h0d)&&((arg[0]?loop1:loop0)==0))
  ||((op==5'h0f||op==5'h10)&&(due_valid||timer_value<=now22||timer_value>=WATCHDOG))
  ||((op==5'h11||op==5'h12)&&(timer_value<=now22||timer_value>=WATCHDOG))
  ||(is_wait&&!limit_valid)
  ||((op==5'h17)&&limit_valid&&(arg[0]!=wait_reason)));
 wire wait_due_illegal=active&&is_wait&&due_valid;
 wire [7:0] expire_reason=wait_reason?8'h12:8'h11;
 reg [7:0] independent_reason;
 reg [7:0] reject_reason;
 wire global_veto=stop||reject_now||end_candidate;
 wire independent_cancel=stop||(independent_reason!=0)||end_candidate;
 wire fetch_request=running&&!held_valid&&!fetch_busy&&!fetch_response_valid;
 wire fetch_consume=retire_candidate&&!is_end;
 assign reject_now=(reject_reason!=0)&&!clear_execution;
 assign fire=retire_candidate&&!stop&&!reject_now&&!clear_execution;

 function automatic [7:0] earlier(input [7:0] a,input [7:0] b);
  earlier=(a==0)?b:((b==0||a<b)?a:b);
 endfunction
 always @* begin
  independent_reason=0;
  if(host_illegal) independent_reason=8'h13;
  if(start_bounds) independent_reason=earlier(independent_reason,8'h14);
  if(start_policy) independent_reason=earlier(independent_reason,8'h15);
  if(running) begin
   if(now22>=WATCHDOG) independent_reason=earlier(independent_reason,8'h10);
   if(limit_valid&&now22>={1'b0,L}) independent_reason=earlier(independent_reason,expire_reason);
   if(due_valid&&now22>{1'b0,D}) independent_reason=earlier(independent_reason,8'h13);
   if(active&&static_illegal) independent_reason=earlier(independent_reason,8'h13);
   if(active&&static_bounds) independent_reason=earlier(independent_reason,8'h14);
   if(wait_due_illegal||dynamic_illegal) independent_reason=earlier(independent_reason,8'h13);
   if(eligible&&is_programmed_fault&&!static_illegal) independent_reason=earlier(independent_reason,arg[7:0]);
  end
  if(data_fault) independent_reason=earlier(independent_reason,data_reason);
  if(pin_fault) independent_reason=earlier(independent_reason,pin_reason);
  reject_reason=independent_reason;
  if(fetch_reject) reject_reason=earlier(reject_reason,8'h14);
 end

 g2_record_fetch #(.STORE_BYTES(IMAGE_BYTES),.RECORD_BYTES(4)) fetch(
  .clk(clk),.clear_control(clear_execution),.execution_active(running),
  .begin_load(begin_load),.write_enable(image_we),.write_address(image_address),.write_data(image_data),
  .seal(seal),.fetch_request(fetch_request),.fetch_address(pc),.consume_record(fetch_consume),
  .cancel(independent_cancel),.request_ready(fetch_ready),.reject_now(fetch_reject),
  .fetch_accepted(fetch_accepted),.consume_accepted(consume_accepted),.error(fetch_error),
  .record_valid(held_valid),.record_data(held_record),.executable_valid(image_executable),
  .loading(loading),.loaded_count(loaded_count),.busy(fetch_busy),.issued_count(fetch_issued_count),
  .assembled_count(fetch_assembled_count),.response_valid(fetch_response_valid),
  .response_lane(fetch_response_lane),.read_issued(fetch_read),.read_address(fetch_read_address),
  .assemble_event(fetch_assemble),.assemble_lane(fetch_assemble_lane));
 g2_ac_scalar_decode #(.C_SCALAR(0),.STORE_BYTES(IMAGE_BYTES)) decode(
  .op(op),.arg(arg),.stamp(stamp),.next_row(next_row),.alt_row(4'd0),
  .committed_bytes(loaded_count),.observed(observed_pins),.flag(flag),.loop0(loop0),.loop1(loop1),
  .cmask(cmask),.cvalue(cvalue),.tx_consumed(consumed_tx),.tx_initialized(initialized_tx_count),
  .rx_count(rx_count),.rx_capacity(rx_capacity),.nbit(nbit),.collect(collect),
  .static_illegal(static_illegal),.static_bounds(static_bounds),.is_timer_bypass(timer_bypass),
  .is_wait(is_wait),.is_end(is_end),.is_programmed_fault(is_programmed_fault),
  .condition_value(condition_value),.shift_bit(shift_bit),.next_row_wire(decoded_next),
  .branch_row(branch_row),.successor_row(successor_row));
 g2_ac_serial_payload data(
  .clk(clk),.clear(clear_execution||begin_accepted),.run_start(start_candidate),
  .cancel(stop||reject_now||end_candidate),.running(running),.action_accept(fire),.global_veto(global_veto),
  .tx_begin(1'b0),.tx_we(tx_we),.tx_addr(tx_address),.tx_data(tx_data),
  .start_tx_count(initialized_tx_count),.start_rx_capacity(armed_rx_capacity),
  .rx_re(rx_re),.rx_addr(rx_read_address),.rx_read_valid(rx_read_valid),.rx_read_data(rx_read_data),
  .load_literal(eligible&&op==5'h03),.tx_req(eligible&&op==5'h04),
  .tx_load(eligible&&op==5'h05),.drive(eligible&&op==5'h06),.shift(eligible&&op==5'h07),
  .rx_push(eligible&&op==5'h08),.drop(eligible&&op==5'h09),
  .dir(op==5'h07 ? arg[4] : arg[0]),.bit_in(shift_bit),
  .load_collect(op==5'h03 ? arg[8] : arg[0]),.literal_data(arg[7:0]),
  .shift_data(shift_q),.driven(driven_q),.shift_valid(shift_valid),.nbit(nbit),.collect(collect),
  .initialized_tx_count(initialized_tx_count),.consumed(consumed_tx),.rx_capacity(rx_capacity),.rx_count(rx_count),
  .tx_response_data(tx_response_data),.tx_response_valid(tx_response_valid),.tx_pending(tx_pending),
  .tx_pending_addr(tx_pending_addr),.rx_pending_data(rx_pending_data),.rx_pending_valid(rx_pending_valid),
  .rx_pending_addr(rx_pending_addr),.proposed_driven(proposed_driven),
  .raw_illegal(data_illegal),.raw_tx_empty(data_empty),.raw_rx_full(data_full),.raw_fault(data_fault),
  .raw_reason(data_reason),.action_fire(data_fire),.tx_response_fire(tx_response_fire),.rx_commit_fire(rx_commit_fire));
 g2_ac_pins pins(
  .clk(clk),.clear(clear_execution),.run_start(start_candidate),.cancel(stop||reject_now||end_candidate),
  .running(running),.action_accept(fire),.global_veto(global_veto),
  .start_allow(drive_allow),.start_od(open_drain),.start_value(initial_value),.start_oe(initial_oe),
  .gpio_write(eligible&&op==5'h01),.gpio_pin(arg[2:0]),.gpio_value(arg[3]),.gpio_oe(arg[4]),
  .profile_write(eligible&&op==5'h02),.profile_pin(arg[2:0]),.profile_mode(arg[4:3]),
  .profile_active(arg[5]),.route_cmd(2'd0),.serial_drive(eligible&&op==5'h06),
  .proposed_driven(proposed_driven),.driven(driven_q),.gvalue(gvalue),.goe(goe),
  .drive_allow(allow_q),.open_drain(od_q),.route_pin(route_pin),.route_mode(route_mode),
  .route_active(route_active),.requested_value(pin_value),.requested_oe(pin_oe),
  .proposed_value(proposed_value),.proposed_oe(proposed_oe),.raw_illegal(pin_illegal),
  .raw_policy(pin_policy),.raw_fault(pin_fault),.raw_reason(pin_reason),.action_fire(pin_fire));

 always @(posedge clk) begin
  if(clear_execution) begin
   running<=0;done<=0;fault<=0;reason<=0;armed<=0;armed_rx_capacity<=0;
   run_ticks<=0;pc<=0;E<=0;D<=0;L<=0;due_valid<=0;limit_valid<=0;
   flag<=0;cmask<=0;cvalue<=0;loop0<=0;loop1<=0;gate_wait_limit<=0;wait_reason<=0;
   wait_count<=0;wait_seen<=0;
  end else if(stop) begin
   running<=0;armed<=0;
   if(running||(!done&&!fault&&reason!=8'h03)) begin
    done<=0;fault<=0;reason<=8'h03;
   end
   due_valid<=0;limit_valid<=0;wait_count<=0;wait_seen<=0;
   if(running) run_ticks<=now22[20:0];
  end else if(reject_now) begin
   running<=0;armed<=0;
   if(!done&&!fault&&reason!=8'h03) begin done<=0;fault<=1;reason<=reject_reason;end
   due_valid<=0;limit_valid<=0;wait_count<=0;wait_seen<=0;
   if(running) run_ticks<=now22[20:0];
  end else if(begin_accepted) begin
   running<=0;done<=0;fault<=0;reason<=0;armed<=0;armed_rx_capacity<=0;
  end else if(arm) begin
   armed<=1;armed_rx_capacity<=arm_rx_capacity;
  end else if(start_candidate) begin
   running<=1;done<=0;fault<=0;reason<=0;armed<=0;run_ticks<=0;pc<={entry_row,2'b00};
   E<=0;D<=0;L<=0;due_valid<=0;limit_valid<=0;flag<=0;cmask<=0;cvalue<=0;
   loop0<=0;loop1<=0;gate_wait_limit<=0;wait_reason<=0;wait_count<=0;wait_seen<=0;
  end else if(running) begin
   run_ticks<=now22[20:0];
   if(fire&&is_end) begin
    running<=0;done<=1;reason<=arg[7:0];due_valid<=0;limit_valid<=0;wait_count<=0;wait_seen<=0;
    if(stamp) E<=now22[20:0];
   end else begin
    if(eligible&&is_wait) begin
     if(!wait_predicate) begin wait_count<=0;wait_seen<=0;end
     else if(!wait_seen) begin
      wait_count<=0;wait_seen<=1;
      if(stamp) E<=now22[20:0];
     end else wait_count<=wait_count+1'b1;
    end
    if(fire) begin
     pc<={successor_row,2'b00};wait_count<=0;wait_seen<=0;
     if(stamp&&!is_wait) E<=now22[20:0];
     if(due_valid&&!timer_bypass) due_valid<=0;
     case(op)
      5'h0a: flag<=condition_value;
      5'h0b: begin cmask<=arg[7:0];cvalue<=arg[15:8];end
      5'h0c: if(arg[0]) loop1<=arg[5:1];else loop0<=arg[5:1];
      5'h0d: if(arg[0]) loop1<=loop1-1'b1;else loop0<=loop0-1'b1;
      5'h0f,5'h10: begin D<=timer_value[20:0];due_valid<=1;end
      5'h11,5'h12: begin L<=timer_value[20:0];limit_valid<=1;end
      5'h13: begin if(arg[0]) due_valid<=0;if(arg[1]) limit_valid<=0;end
      5'h17: begin wait_reason<=arg[0];gate_wait_limit<=arg[19:1];end
      default: begin end
     endcase
    end
   end
  end
 end
endmodule
