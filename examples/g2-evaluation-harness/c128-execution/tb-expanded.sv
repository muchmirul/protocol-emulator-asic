`timescale 1ns/1ps
module top;
 parameter integer IMAGE_BYTES=128;
 reg clk=0;
 always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=8'ha6;
 reg [3:0] tx_address=0,entry_row=0,rx_read_address=0;
 reg [4:0] arm_tx_count=1,arm_rx_capacity=1;
 reg [7:0] initial_value=0,initial_oe=1,drive_allow=1,open_drain=0;
 reg [7:0] peer_value=0,peer_oe=0;
 tri [7:0] raw;
 wire [7:0] pin_value,pin_oe,rx_read_data;
 reg [7:0] observed=0;
 wire running,done,fault,rx_read_valid,reject_now,fire;
 wire [7:0] reason;
 wire [4:0] consumed_tx,rx_count;
 wire [20:0] run_ticks;
 genvar p;
 generate for(p=0;p<8;p=p+1) begin: pads
  assign raw[p]=pin_oe[p]?pin_value[p]:1'bz;
  assign raw[p]=peer_oe[p]?peer_value[p]:1'bz;
  pullup(raw[p]);
 end endgenerate
 always @(posedge clk) observed<=raw;
 g2_c128 #(.IMAGE_BYTES(IMAGE_BYTES)) dut(
  .clk(clk),.clear_execution(clear_execution),.stop(stop),.begin_load(begin_load),
  .image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
  .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),
  .arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),.start(start),.entry_row(entry_row),
  .initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
  .observed_pins(observed),.rx_re(rx_re),.rx_read_address(rx_read_address),
  .rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),.pin_value(pin_value),.pin_oe(pin_oe),
  .running(running),.done(done),.fault(fault),.reason(reason),.consumed_tx(consumed_tx),
  .rx_count(rx_count),.run_ticks(run_ticks),.reject_now(reject_now),.fire(fire));
 integer trace_fd,seq=0,edge_id=0,stim_index=0,stim_rows=0;
 integer long_mode=0,start_edge=0,asserted_edges=0,sampled_edges=0;
 reg capture_edge,pre_running;reg [21:0] pre_now;
 reg [287:0] stimulus[0:8191];
 reg [7:0] public_image_bytes[0:255];integer image_bytes=0;
 reg [63:0] event_ps;reg [111:0] event_mask,event_values;
 string stimulus_path,image_path,trace_path,vcd_path,pre_json,post_json;
 reg [63:0] finish_ps=0;
 function automatic string sample_state;
 begin
  sample_state=$sformatf("{\"running\":\"%01b\",\"done\":\"%01b\",\"fault\":\"%01b\",\"reason\":\"%08b\",\"run_ticks\":\"%021b\",\"pc\":\"%08b\",\"held_valid\":\"%01b\",\"row\":\"%0128b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"shift\":\"%08b\",\"driven\":\"%01b\",\"shift_valid\":\"%01b\",\"nbit\":\"%04b\",\"collect\":\"%01b\",\"consumed_tx\":\"%05b\",\"rx_count\":\"%05b\",\"tx_pending\":\"%01b\",\"tx_response_valid\":\"%01b\",\"tx_data\":\"%08b\",\"rx_pending\":\"%01b\",\"rx_snapshot\":\"%08b\",\"fetch_busy\":\"%01b\",\"fetch_response_valid\":\"%01b\",\"fetch_response_lane\":\"%04b\",\"fetch_response_data\":\"%08b\",\"fetch_issued\":\"%05b\",\"fetch_assembled\":\"%05b\",\"E\":\"%021b\",\"D\":\"%021b\",\"L\":\"%021b\",\"due_valid\":\"%01b\",\"limit_valid\":\"%01b\",\"loop0\":\"%05b\",\"loop1\":\"%05b\",\"flag\":\"%01b\",\"cmask\":\"%08b\",\"cvalue\":\"%08b\",\"wait_count\":\"%014b\",\"wait_seen\":\"%01b\",\"stop\":\"%01b\",\"clear\":\"%01b\",\"start\":\"%01b\",\"peer_value\":\"%08b\",\"peer_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\",\"fire\":\"%01b\",\"reject_now\":\"%01b\",\"reject_reason\":\"%08b\",\"global_veto\":\"%01b\",\"tx_request\":\"%01b\",\"fetch_request\":\"%01b\",\"fetch_address\":\"%08b\",\"fetch_read\":\"%01b\",\"fetch_read_address\":\"%08b\",\"now22\":\"%022b\",\"begin_load\":\"%01b\",\"image_we\":\"%01b\",\"image_address\":\"%08b\",\"image_data\":\"%08b\",\"seal\":\"%01b\",\"tx_we\":\"%01b\",\"tx_address\":\"%04b\",\"tx_input\":\"%08b\",\"arm\":\"%01b\",\"arm_tx_count\":\"%05b\",\"arm_rx_capacity\":\"%05b\",\"entry_row\":\"%08b\",\"initial_value\":\"%08b\",\"initial_oe\":\"%08b\",\"drive_allow\":\"%08b\",\"open_drain\":\"%08b\",\"rx_re\":\"%01b\",\"rx_read_address\":\"%04b\",\"rx_read_data\":\"%08b\",\"rx_read_valid\":\"%01b\",\"static_illegal\":\"%01b\",\"static_bounds\":\"%01b\",\"B\":\"%021b\",\"O\":\"%021b\",\"phase\":\"%01b\",\"remaining\":\"%05b\",\"started\":\"%01b\",\"gate_seen\":\"%01b\",\"gate_predicate\":\"%01b\",\"gate_recognize\":\"%01b\",\"gate_expired\":\"%01b\",\"phase_missed\":\"%01b\",\"entering\":\"%01b\",\"transition\":\"%01b\",\"byte_step\":\"%03b\",\"retire_intent\":\"%01b\",\"serial_drive\":\"%01b\",\"serial_shift\":\"%01b\",\"rx_push\":\"%01b\",\"tx_load\":\"%01b\",\"tx_response_fire\":\"%01b\",\"rx_commit_fire\":\"%01b\",\"host_illegal\":\"%01b\",\"gate_wait_limit\":\"%019b\",\"wait_reason\":\"%01b\"}",
   running,
   done,
   fault,
   reason,
   run_ticks,
   dut.pc,
   dut.held_valid,
   dut.held_record,
   pin_value,
   pin_oe,
   dut.shift_data,
   dut.driven,
   dut.shift_valid,
   dut.nbit,
   dut.collect,
   consumed_tx,
   rx_count,
   dut.tx_pending,
   dut.tx_response_valid,
   dut.tx_response_data,
   dut.rx_pending_valid,
   dut.rx_pending_data,
   dut.busy,
   dut.response_valid,
   dut.response_lane,
   dut.fetch_unit.response_data,
   dut.issued_count,
   dut.assembled_count,
   dut.E,
   dut.D,
   dut.L,
   dut.due_valid,
   dut.limit_valid,
   dut.L0,
   dut.L1,
   dut.F,
   dut.CMask,
   dut.CValue,
   dut.wait_count,
   dut.wait_seen,
   stop,
   clear_execution,
   start,
   peer_value,
   peer_oe,
   raw,
   observed,
   fire,
   reject_now,
   dut.reject_reason,
   dut.global_veto,
   dut.tx_request,
   dut.fetch_request,
   dut.pc,
   dut.read_issued,
   dut.read_address,
   dut.Now,
   begin_load,
   image_we,
   image_address,
   image_data,
   seal,
   tx_we,
   tx_address,
   tx_data,
   arm,
   arm_tx_count,
   arm_rx_capacity,
   {4'b0,entry_row},
   initial_value,
   initial_oe,
   drive_allow,
   open_drain,
   rx_re,
   rx_read_address,
   rx_read_data,
   rx_read_valid,
   dut.static_illegal,
   dut.static_bounds,
   dut.B,
   dut.O,
   dut.phase,
   dut.remaining,
   dut.started,
   dut.gate_seen,
   dut.gate_predicate,
   dut.gate_recognize,
   dut.gate_expired,
   dut.phase_missed,
   dut.entering,
   dut.transition,
   dut.byte_step,
   dut.retire_intent,
   dut.serial_drive,
   dut.serial_shift,
   dut.rx_push,
   dut.tx_load,
   dut.tx_response_fire,
   dut.rx_commit_fire,
   dut.host_illegal,
   dut.gate_wait_limit,
   dut.wait_busy_reason);
 end
 endfunction
 function automatic capture_at;
 input integer n;
 begin
  capture_at=!long_mode||(n<=start_edge+200)||(n>=start_edge+2000000-64)
    ||((n>start_edge)&&((n-start_edge)%100000==0));
 end
 endfunction
 always @(posedge clk) begin
  edge_id=edge_id+1;
  capture_edge=capture_at(edge_id);
  pre_running=running;pre_now=dut.Now;
  if(capture_edge) pre_json=sample_state();
  if(long_mode&&edge_id>start_edge&&edge_id<=start_edge+2000000) begin
   asserted_edges=asserted_edges+1;
   if(pre_running!==1'b1||pre_now!==(edge_id-start_edge))
    $fatal(1,"watchdog every-edge elapsed/RUN check edge=%0d",edge_id);
   if(pre_now==2000000&&(reject_now!==1'b1||dut.reject_reason!==8'h10||dut.global_veto!==1'b1||fire!==1'b0))
    $fatal(1,"watchdog pre-edge priority/veto");
  end
  #0.001;
  if(long_mode&&edge_id>start_edge&&edge_id<start_edge+2000000) begin
   if(running!==1'b1||fault!==1'b0||done!==1'b0||run_ticks!==(edge_id-start_edge))
    $fatal(1,"watchdog every-edge post-state edge=%0d",edge_id);
  end
  if(long_mode&&edge_id>=start_edge+2000000) begin
   if(running!==1'b0||fault!==1'b1||done!==1'b0||reason!==8'h10||run_ticks!==21'd2000000||pin_oe!==8'd0)
    $fatal(1,"watchdog terminal/frozen/release state");
  end
  if(capture_edge&&trace_fd) begin
   post_json=sample_state();
   $fdisplay(trace_fd,"{\"kind\":\"edge\",\"seq\":%0d,\"time_ps\":%0.0f,\"edge_id\":%0d,\"pre\":%s,\"post\":%s}",seq,$realtime*1000,edge_id,pre_json,post_json);
   seq=seq+1;sampled_edges=sampled_edges+1;
  end
 end
 task emit_pin;
 begin
  if(trace_fd) begin
   $fdisplay(trace_fd,"{\"kind\":\"pin\",\"seq\":%0d,\"time_ps\":%0.0f,\"running\":\"%01b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"peer_value\":\"%08b\",\"peer_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\"}",seq,$realtime*1000,running,pin_value,pin_oe,peer_value,peer_oe,raw,observed);
   seq=seq+1;
  end
 end
 endtask
 always @(running or pin_value or pin_oe or peer_value or peer_oe or raw or observed) emit_pin();
 initial begin
  if(!$value$plusargs("image=%s",image_path)) $fatal(1,"actual public producer image required");
  if(!$value$plusargs("image_bytes=%d",image_bytes)||image_bytes<16||image_bytes>IMAGE_BYTES||image_bytes%16!=0) $fatal(1,"image extent");
  $readmemh(image_path,public_image_bytes,0,image_bytes-1);
  if(!$value$plusargs("stimulus=%s",stimulus_path)) $fatal(1,"stimulus required");
  if(!$value$plusargs("stimulus_rows=%d",stim_rows)||stim_rows<1||stim_rows>8192) $fatal(1,"stimulus rows");
  if(!$value$plusargs("finish_ps=%d",finish_ps)||finish_ps==0) $fatal(1,"finish_ps required");
  if(!$value$plusargs("trace=%s",trace_path)) $fatal(1,"trace required");
  if(!$value$plusargs("vcd=%s",vcd_path)) $fatal(1,"vcd required");
  if($value$plusargs("long_mode=%d",long_mode)) begin end
  if($value$plusargs("start_edge=%d",start_edge)) begin end
  $readmemb(stimulus_path,stimulus,0,stim_rows-1);
  trace_fd=$fopen(trace_path,"w");
  if(!trace_fd) $fatal(1,"trace open");
  emit_pin();
  $dumpfile(vcd_path);$dumpvars(0,top);
  for(stim_index=0;stim_index<stim_rows;stim_index=stim_index+1) begin
   event_ps=stimulus[stim_index][287:224];
   event_mask=stimulus[stim_index][223:112];event_values=stimulus[stim_index][111:0];
   if(event_ps<$realtime*1000) $fatal(1,"unsorted stimulus");
   if(event_ps>$realtime*1000) #((event_ps-$realtime*1000)/1000.0);
   if(event_mask[0 +: 1]==1'b1) clear_execution=event_values[0 +: 1];
   if(event_mask[1 +: 1]==1'b1) stop=event_values[1 +: 1];
   if(event_mask[2 +: 1]==1'b1) begin_load=event_values[2 +: 1];
   if(event_mask[3 +: 1]==1'b1) image_we=event_values[3 +: 1];
   if(event_mask[4 +: 8]==8'b11111111) image_address=event_values[4 +: 8];
   if(event_mask[12 +: 8]==8'b11111111) image_data=event_values[12 +: 8];
   if(event_mask[20 +: 1]==1'b1) seal=event_values[20 +: 1];
   if(event_mask[21 +: 1]==1'b1) tx_we=event_values[21 +: 1];
   if(event_mask[22 +: 4]==4'b1111) tx_address=event_values[22 +: 4];
   if(event_mask[26 +: 8]==8'b11111111) tx_data=event_values[26 +: 8];
   if(event_mask[34 +: 1]==1'b1) arm=event_values[34 +: 1];
   if(event_mask[35 +: 5]==5'b11111) arm_tx_count=event_values[35 +: 5];
   if(event_mask[40 +: 5]==5'b11111) arm_rx_capacity=event_values[40 +: 5];
   if(event_mask[45 +: 1]==1'b1) start=event_values[45 +: 1];
   if(event_mask[46 +: 4]==4'b1111) entry_row=event_values[46 +: 4];
   if(event_mask[50 +: 8]==8'b11111111) initial_value=event_values[50 +: 8];
   if(event_mask[58 +: 8]==8'b11111111) initial_oe=event_values[58 +: 8];
   if(event_mask[66 +: 8]==8'b11111111) drive_allow=event_values[66 +: 8];
   if(event_mask[74 +: 8]==8'b11111111) open_drain=event_values[74 +: 8];
   if(event_mask[82 +: 1]==1'b1) rx_re=event_values[82 +: 1];
   if(event_mask[83 +: 4]==4'b1111) rx_read_address=event_values[83 +: 4];
   if(event_mask[87 +: 8]==8'b11111111) peer_value=event_values[87 +: 8];
   if(event_mask[95 +: 8]==8'b11111111) peer_oe=event_values[95 +: 8];
   if(event_mask[3]&&event_values[3]) begin
    if(image_address>=image_bytes) $fatal(1,"public loader address extent");
    image_data=public_image_bytes[image_address];
   end
  end
  if(finish_ps<$realtime*1000) $fatal(1,"finish before final stimulus");
  #((finish_ps-$realtime*1000)/1000.0);
  if(long_mode&&asserted_edges!=2000000) $fatal(1,"watchdog assertion extent");
  $display("CAPTURE physical_edges=%0d sampled_edges=%0d watchdog_asserted_edges=%0d ticks=%0d done=%b fault=%b reason=%02x",edge_id,sampled_edges,asserted_edges,run_ticks,done,fault,reason);
  $fclose(trace_fd);trace_fd=0;
  $finish;
 end
endmodule
