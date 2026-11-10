`timescale 1ns/1ps
// B64 experiment. Port-level loader is NOT the G1 framed host or reset-release path.
module g2_b64 # (parameter integer IMAGE_BYTES=256)(
 input wire clk, clear_execution, stop,
 input wire begin_load, image_we, input wire [7:0] image_address,image_data,
 input wire seal, tx_we, input wire [3:0] tx_address, input wire [7:0] tx_data,
 input wire arm, input wire [4:0] arm_tx_count,arm_rx_capacity,
 input wire start, input wire [4:0] entry_row,
 input wire [7:0] initial_value,initial_oe,drive_allow,open_drain,
 input wire [7:0] observed_pins,
 input wire [3:0] rx_read_address,
 output wire [7:0] rx_read_data, output wire rx_read_valid,
 output wire [7:0] pin_value,pin_oe,
 output reg running,done,fault, output reg [7:0] reason,
 output reg [4:0] consumed_tx,rx_count,
 output reg [20:0] run_ticks,
 output wire reject_now, output wire fire,
 output reg active_valid,look_valid,
 output reg [4:0] active_pc,look_pc,
 output reg [63:0] active_row,look_row,
 output wire [7:0] shift_q,output wire driven_q,
 output wire image_request, output wire [7:0] image_read_address,
 output reg image_response_valid,output reg [2:0] image_response_lane
);
 localparam [7:0] COMPLETE=8'h01, RUN_TIMEOUT=8'h10, WAIT_TIMEOUT=8'h11,
 BUS_BUSY=8'h12, ILLEGAL=8'h13, BOUNDS=8'h14, POLICY=8'h15,
 TX_EMPTY=8'h16,RX_FULL=8'h17;
 reg [7:0] image[0:IMAGE_BYTES-1],tx[0:15],rx[0:15];
 reg loading,sealed,armed;
 reg [8:0] image_count;
 reg [4:0] tx_loaded,tx_limit,rx_limit;
 reg [7:0] allow_q,od_q,v_q,e_q;
 reg route_enable,route_od; reg [2:0] route_pin;
 reg [4:0] l0,l1,return_pc; reg return_valid;
 reg [20:0] phase_origin,wait_origin;
 reg wait_started,condition_run;
 reg [15:0] stable_span;
 reg tx_requested,tx_pending,tx_response_valid;
 reg [7:0] tx_response_data;
 reg fill_busy; reg [4:0] fill_pc; reg [3:0] fill_issued;
 reg [7:0] image_response_data;
 reg [4:0] image_response_pc;
 reg [4:0] wanted_pc;
 wire [21:0] edge_time={1'b0,run_ticks}+22'd1;
 wire [21:0] phase_age=edge_time-{1'b0,phase_origin};
 wire [2:0] kind=active_row[63:61];
 wire [15:0] due=active_row[60:45];
 wire [2:0] flow=active_row[43:41];
 wire [4:0] target=active_row[40:36];
 wire [2:0] data_op=active_row[35:33];
 wire [7:0] immediate=active_row[32:25];
 wire due_ready=(due==0)||(phase_age=={6'd0,due});
 wire due_late=(due!=0)&&(phase_age>{6'd0,due});
 wire [5:0] row_count=image_count[8:3];
 wire [3:0] command_count={3'd0,begin_load}+{3'd0,image_we}+{3'd0,seal}
 +{3'd0,tx_we}+{3'd0,arm}+{3'd0,start};
 wire host_bad=(command_count>1)||((command_count!=0)&&running)
 ||(image_we&&(!loading||image_count>=IMAGE_BYTES||{1'b0,image_address}!=image_count))
 ||(seal&&(!loading||image_count==0||image_count[2:0]!=0))
 ||(tx_we&&(tx_loaded>=16||{1'b0,tx_address}!=tx_loaded))
 ||(arm&&(!sealed||arm_tx_count>tx_loaded||arm_rx_capacity>16))
 ||(start&&(!sealed||!armed||{1'b0,entry_row}>=row_count
 ||(initial_oe&~drive_allow)!=0||(open_drain&~drive_allow)!=0
 ||(initial_value&~drive_allow)!=0||(initial_value&open_drain)!=0));
 function automatic [5:0] successor;
 input [63:0] row; input [4:0] pc,a,b,ret;
 begin
  successor={1'b0,pc}+6'd1;
  case(row[63:61])
   0,1: case(row[43:41])
    0: successor={1'b0,pc}+1;
    1,4: successor={1'b0,row[40:36]};
    2: successor=(a>1)?{1'b0,row[40:36]}:({1'b0,pc}+1);
    3: successor=(b>1)?{1'b0,row[40:36]}:({1'b0,pc}+1);
    5: successor={1'b0,ret};
    default: successor=6'd63;
   endcase
   2: successor={1'b0,row[5:1]};
   3: successor={1'b0,row[47:43]};
   4: successor={1'b0,row[60:56]};
   default: successor=6'd63;
  endcase
 end
 endfunction
 wire [5:0] predicted=successor(active_row,active_pc,l0,l1,return_pc);
 wire prefetch_possible=active_valid&&(kind!=5)&&(predicted<row_count);
 assign image_request=running&&!stop&&!reject_now&&!look_valid
 &&((fill_busy&&(fill_issued<8))||(!fill_busy&&(!active_valid||prefetch_possible)));
 wire [4:0] request_pc=fill_busy?fill_pc:(active_valid?predicted[4:0]:wanted_pc);
 wire [2:0] request_lane=fill_busy?fill_issued[2:0]:3'd0;
 assign image_read_address={request_pc,request_lane};
 wire [63:0] assembled_row=(look_row & ~(64'hff << (image_response_lane*8)))
 |({56'd0,image_response_data} << (image_response_lane*8));
 reg encoded_bad,action_ready,branch_value;
 reg [5:0] next_pc;
 reg [7:0] reject_reason;
 reg [7:0] v_next,e_next,raw_next_value,raw_next_oe;
 reg route_next_enable,route_next_od; reg [2:0] route_next_pin;
 reg driven_next;
 reg [21:0] wait_base,wait_age;
 reg wait_predicate,wait_expired,wait_success;
 reg [15:0] span_next;
 wire [7:0] wm=(kind==4)?active_row[55:48]:active_row[35:28];
 wire [7:0] wd=(kind==4)?active_row[47:40]:active_row[27:20];
 wire [7:0] we=(kind==4)?active_row[39:32]:active_row[19:12];
 always @* begin
  encoded_bad=0; action_ready=0; branch_value=0; next_pc=predicted;
  v_next=v_q;e_next=e_q;route_next_enable=route_enable;route_next_od=route_od;
  route_next_pin=route_pin;driven_next=driven_q;
  wait_base={1'b0,wait_origin};
  if(active_row[60:59]==0&&!wait_started) wait_base=edge_time;
  if(active_row[60:59]==2) wait_base=0;
  wait_age=edge_time-wait_base;
  wait_predicate=((observed_pins&active_row[21:14])==active_row[13:6]);
  span_next=wait_predicate?(condition_run?((stable_span==16'hffff)?stable_span:stable_span+16'd1):16'd0):16'd0;
  wait_success=wait_predicate&&(span_next>=active_row[37:22]);
  wait_expired=wait_age>={1'b0,active_row[58:38]};
  case(kind)
   0,1: begin
    if(flow>=6||(flow==0&&target!=0)||(flow==5&&target!=0)
     ||(flow==2&&l0==0)||(flow==3&&l1==0)||(flow==4&&return_valid)
     ||(flow==5&&!return_valid)) encoded_bad=1;
    if(kind==0) begin
     if(active_row[4:0]!=0||(wd&~wm)!=0||(we&~wm)!=0) encoded_bad=1;
     action_ready=due_ready;
     v_next=(v_q&~wm)|(wd&wm);e_next=(e_q&~wm)|(we&wm);
     if(active_row[5]) driven_next=active_row[8]?shift_q[0]:shift_q[7];
    end else begin
     if(active_row[24:0]!=0||data_op==7) encoded_bad=1;
     if(data_op!=0&&data_op!=3&&data_op!=4&&immediate!=0) encoded_bad=1;
     if((data_op==3||data_op==4)&&immediate>16) encoded_bad=1;
     if((data_op==3||data_op==5)&&flow==2) encoded_bad=1;
     if((data_op==4||data_op==6)&&flow==3) encoded_bad=1;
     action_ready=due_ready&&((data_op!=1)||tx_response_valid);
    end
   end
   2: begin
    if(active_row[60:59]==3||active_row[58:38]==0||active_row[58:38]>=2000000
     ||active_row[21:14]==0||(active_row[13:6]&~active_row[21:14])!=0) encoded_bad=1;
    action_ready=wait_success&&!wait_expired;
   end
   3: begin
    if(active_row[21:0]!=0||active_row[60:57]>8
     ||(active_row[60:57]!=1&&active_row[56:54]!=0)
     ||(active_row[60:57]<6&&active_row[42:22]!=0)) encoded_bad=1;
    case(active_row[60:57])
     0:branch_value=1;
     1:branch_value=observed_pins[active_row[56:54]];
     2:branch_value=(l0==0);3:branch_value=(l1==0);
     4:branch_value=(consumed_tx<tx_limit);5:branch_value=(rx_count<rx_limit);
     6:branch_value=(edge_time>={1'b0,active_row[42:22]});
     7:branch_value=(phase_age>={1'b0,active_row[42:22]});
     8:branch_value=((edge_time-{1'b0,wait_origin})>={1'b0,active_row[42:22]});
     default:branch_value=0;
    endcase
    branch_value=branch_value^active_row[53];
    next_pc=branch_value?{1'b0,active_row[52:48]}:{1'b0,active_row[47:43]};
    action_ready=1;
   end
   4: begin
    if(active_row[11:0]!=0||(wd&~wm)!=0||(we&~wm)!=0
     ||(!active_row[31]&&active_row[30:26]!=0)
     ||(active_row[31]&&!active_row[30]&&active_row[29:26]!=0)
     ||(!active_row[25]&&active_row[24:20]!=0)
     ||(!active_row[19]&&active_row[18:14]!=0)
     ||(active_row[25]&&active_row[24:20]>16)
     ||(active_row[19]&&active_row[18:14]>16)) encoded_bad=1;
    v_next=(v_q&~wm)|(wd&wm);e_next=(e_q&~wm)|(we&wm);
    if(active_row[31]) begin route_next_enable=active_row[30];route_next_pin=active_row[29:27];route_next_od=active_row[26];end
    action_ready=1;
   end
   5: begin
    if(active_row[51:0]!=0||(!active_row[60]&&active_row[59:52]!=1&&active_row[59:52]!=2)
     ||(active_row[60]&&(active_row[59:52]<16||active_row[59:52]>26||active_row[59:52]==25)))encoded_bad=1;
    action_ready=1;
   end
   default:encoded_bad=1;
  endcase
  raw_next_value=v_next;raw_next_oe=e_next;
  if(route_next_enable)begin
   raw_next_value[route_next_pin]=route_next_od?1'b0:driven_next;
   raw_next_oe[route_next_pin]=e_next[route_next_pin]&&(!route_next_od||!driven_next);
  end
  // Lowest numeric newly detected execution fault wins, before any effects.
  reject_reason=0;
  if(active_valid)begin
   if(kind==1&&data_op==2&&rx_count>=rx_limit)reject_reason=RX_FULL;
   if(kind==1&&data_op==1&&consumed_tx>=tx_limit)reject_reason=TX_EMPTY;
   if((kind==0||kind==4)&&((raw_next_oe&~allow_q)!=0
    ||(raw_next_value&raw_next_oe&od_q)!=0
    ||(route_next_enable&&route_next_od&&!od_q[route_next_pin])))reject_reason=POLICY;
   if((kind!=5&&next_pc>=row_count)
    ||((kind==0||kind==1)&&flow>=1&&flow<=4&&{1'b0,target}>=row_count)
    ||(kind==3&&({1'b0,active_row[52:48]}>=row_count||{1'b0,active_row[47:43]}>=row_count))
    ||((kind==0||kind==1)&&flow==4&&({1'b0,active_pc}+6'd1)>=row_count)) reject_reason=BOUNDS;
   if(encoded_bad||((kind==0||kind==1)&&due_late)
    ||(kind==1&&data_op==1&&due!=0&&due_ready&&!tx_response_valid))reject_reason=ILLEGAL;
   if(kind==2&&wait_expired)reject_reason=active_row[0]?BUS_BUSY:WAIT_TIMEOUT;
  end
  if(host_bad)reject_reason=ILLEGAL;
  if(running&&edge_time>=2000000)reject_reason=RUN_TIMEOUT;
 end
 assign reject_now=!clear_execution&&!stop&&(reject_reason!=0);
 assign fire=running&&active_valid&&action_ready&&!clear_execution&&!stop&&!reject_now;
 wire serial_load=fire&&kind==1&&(data_op==0||data_op==1);
 wire serial_shift=fire&&kind==0&&(active_row[7:6]!=0);
 wire serial_drive=fire&&kind==0&&active_row[5];
 wire serial_input=(active_row[7:6]==2)?1'b0:(active_row[7:6]==3)?1'b1:observed_pins[active_row[11:9]];
 wire serial_conflict;
 g2_serial_slice serial(.clk(clk),.clear_execution(clear_execution||(start&&!host_bad&&!stop&&!reject_now)),
 .load(serial_load),.shift(serial_shift),.drive(serial_drive),.lsb_first(active_row[8]),
 .payload_data(data_op==0?immediate:tx_response_data),.observed_bit(serial_input),
 .shift_q(shift_q),.driven_q(driven_q),.conflict(serial_conflict));
 reg [7:0] raw_value,raw_oe;
 always @*begin
  raw_value=v_q;raw_oe=e_q;
  if(route_enable)begin
   raw_value[route_pin]=route_od?1'b0:driven_q;
   raw_oe[route_pin]=e_q[route_pin]&&(!route_od||!driven_q);
  end
 end
 assign pin_value=running?raw_value:8'd0;
 assign pin_oe=running?raw_oe:8'd0;
 assign rx_read_valid=!running&&({1'b0,rx_read_address}<rx_count);
 assign rx_read_data=rx_read_valid?rx[rx_read_address]:8'd0;
 always @(posedge clk)begin
  if(clear_execution)begin
   loading<=0;sealed<=0;armed<=0;image_count<=0;tx_loaded<=0;tx_limit<=0;rx_limit<=0;
   running<=0;done<=0;fault<=0;reason<=0;consumed_tx<=0;rx_count<=0;run_ticks<=0;
   active_valid<=0;look_valid<=0;fill_busy<=0;fill_issued<=0;image_response_valid<=0;
   active_pc<=0;look_pc<=0;wanted_pc<=0;fill_pc<=0;image_response_lane<=0;image_response_pc<=0;
   allow_q<=0;od_q<=0;v_q<=0;e_q<=0;route_enable<=0;route_od<=0;route_pin<=0;
   l0<=0;l1<=0;return_pc<=0;return_valid<=0;phase_origin<=0;wait_origin<=0;
   wait_started<=0;condition_run<=0;stable_span<=0;
   tx_requested<=0;tx_pending<=0;tx_response_valid<=0;
  end else if(stop||reject_now)begin
   running<=0;done<=0;fault<=!stop;reason<=stop?8'h03:reject_reason;
   sealed<=0;armed<=0;active_valid<=0;look_valid<=0;fill_busy<=0;image_response_valid<=0;
   e_q<=0;v_q<=0;tx_pending<=0;tx_response_valid<=0;
  end else if(!running)begin
   if(begin_load)begin loading<=1;sealed<=0;armed<=0;image_count<=0;tx_loaded<=0;rx_count<=0;fault<=0;done<=0;reason<=0;end
   if(image_we)begin image[image_address]<=image_data;image_count<=image_count+1;end
   if(seal)begin sealed<=1;loading<=0;end
   if(tx_we)begin tx[tx_address]<=tx_data;tx_loaded<=tx_loaded+1;end
   if(arm)begin armed<=1;tx_limit<=arm_tx_count;rx_limit<=arm_rx_capacity;rx_count<=0;consumed_tx<=0;done<=0;fault<=0;reason<=0;end
   if(start)begin
    running<=1;done<=0;fault<=0;reason<=0;armed<=0;run_ticks<=0;consumed_tx<=0;rx_count<=0;
    allow_q<=drive_allow;od_q<=open_drain;v_q<=initial_value;e_q<=initial_oe;
    route_enable<=0;route_od<=0;route_pin<=0;l0<=0;l1<=0;return_valid<=0;return_pc<=0;
    phase_origin<=0;wait_origin<=0;wait_started<=0;condition_run<=0;stable_span<=0;
    active_valid<=0;look_valid<=0;fill_busy<=0;fill_issued<=0;image_response_valid<=0;wanted_pc<=entry_row;
    tx_requested<=0;tx_pending<=0;tx_response_valid<=0;
   end
  end else begin
   run_ticks<=edge_time[20:0];
   // One byte accepted per edge. The assembler consumes the OLD response.
   image_response_valid<=image_request;
   if(image_request)begin
    image_response_data<=image[image_read_address];image_response_lane<=request_lane;image_response_pc<=request_pc;
    fill_busy<=1;fill_pc<=request_pc;fill_issued<=fill_busy?fill_issued+1:4'd1;
   end
   if(!active_valid&&look_valid)begin
    active_row<=look_row;active_pc<=look_pc;active_valid<=1;look_valid<=0;
   end
   if(image_response_valid)begin
    look_row<=assembled_row;look_pc<=image_response_pc;
    if(image_response_lane==7)begin
     fill_busy<=0;fill_issued<=0;
     if(!active_valid)begin active_row<=assembled_row;active_pc<=image_response_pc;active_valid<=1;look_valid<=0;end
     else look_valid<=1;
    end
   end
   if(tx_pending)begin tx_response_valid<=1;tx_pending<=0;end
   if(active_valid&&kind==1&&data_op==1&&!tx_requested)begin
    tx_response_data<=tx[consumed_tx[3:0]];tx_pending<=1;tx_requested<=1;
   end
   if(active_valid&&kind==2)begin
    if(!wait_started)begin
     wait_started<=1;condition_run<=wait_predicate;stable_span<=0;
     if(active_row[60:59]==0)wait_origin<=edge_time[20:0];
    end else begin condition_run<=wait_predicate;stable_span<=span_next;end
   end
   if(fire)begin
    wait_started<=0;condition_run<=0;stable_span<=0;tx_requested<=0;tx_pending<=0;tx_response_valid<=0;
    if(kind==0||kind==4)begin
     v_q<=v_next;e_q<=e_next;route_enable<=route_next_enable;route_od<=route_next_od;route_pin<=route_next_pin;
    end
    if(kind==0||kind==1)begin
     if(active_row[44])phase_origin<=edge_time[20:0];
     if(flow==2)l0<=l0-1;
     if(flow==3)l1<=l1-1;
     if(flow==4)begin return_pc<=active_pc+1;return_valid<=1;end
     if(flow==5)return_valid<=0;
    end
    if(kind==1)case(data_op)
     1:consumed_tx<=consumed_tx+1;
     2:begin rx[rx_count[3:0]]<=shift_q;rx_count<=rx_count+1;end
     3:l0<=immediate[4:0];4:l1<=immediate[4:0];
     5:l0<=tx_limit-consumed_tx;6:l1<=rx_limit-rx_count;
    endcase
    if(kind==2)phase_origin<=edge_time[20:0];
    if(kind==4)begin
     if(active_row[25])l0<=active_row[24:20];if(active_row[19])l1<=active_row[18:14];
     if(active_row[13])phase_origin<=edge_time[20:0];if(active_row[12])wait_origin<=edge_time[20:0];
    end
    if(kind==5)begin
     running<=0;done<=!active_row[60];fault<=active_row[60];reason<=active_row[59:52];
     active_valid<=0;look_valid<=0;fill_busy<=0;image_response_valid<=0;e_q<=0;v_q<=0;
     if(active_row[60])sealed<=0;
    end else if(look_valid&&{1'b0,look_pc}==next_pc)begin
     active_row<=look_row;active_pc<=look_pc;active_valid<=1;look_valid<=0;
    end else begin
     active_valid<=0;wanted_pc<=next_pc[4:0];look_valid<=0;
     // Keep only an already requested matching successor; kill stale byte response.
     if(!((fill_busy&&{1'b0,fill_pc}==next_pc)||(image_request&&{1'b0,request_pc}==next_pc)))begin
      fill_busy<=0;fill_issued<=0;image_response_valid<=0;
     end
     // A last byte arriving on retirement becomes lookahead-valid only.
     // Promotion requires OLD validity on a later edge, never same-edge fill.
     if(image_response_valid&&image_response_lane==7&&{1'b0,image_response_pc}==next_pc)begin
      look_valid<=1;fill_busy<=0;
     end
    end
   end
  end
 end
 initial begin
  if(IMAGE_BYTES!=128&&IMAGE_BYTES!=256)$fatal(1,"Only 128/256-byte image variants are defined");
 end
endmodule
