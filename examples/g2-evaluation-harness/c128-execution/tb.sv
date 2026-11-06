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
 integer trace_fd,seq=0,edge_id=0,i,image_bytes=96,run_edges=114;
 string image_path,trace_path,vcd_path,pre_json,post_json;
 reg [7:0] image_bytes_mem[0:255];
 function automatic string sample_state;
 begin
  sample_state=$sformatf("{\"running\":\"%01b\",\"done\":\"%01b\",\"fault\":\"%01b\",\"reason\":\"%08b\",\"run_ticks\":\"%021b\",\"pc\":\"%08b\",\"held_valid\":\"%01b\",\"row\":\"%0128b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"shift\":\"%08b\",\"driven\":\"%01b\",\"shift_valid\":\"%01b\",\"nbit\":\"%04b\",\"collect\":\"%01b\",\"consumed_tx\":\"%05b\",\"rx_count\":\"%05b\",\"tx_pending\":\"%01b\",\"tx_response_valid\":\"%01b\",\"tx_data\":\"%08b\",\"rx_pending\":\"%01b\",\"rx_snapshot\":\"%08b\",\"fetch_busy\":\"%01b\",\"fetch_response_valid\":\"%01b\",\"fetch_response_lane\":\"%04b\",\"fetch_response_data\":\"%08b\",\"fetch_issued\":\"%05b\",\"fetch_assembled\":\"%05b\",\"E\":\"%021b\",\"D\":\"%021b\",\"L\":\"%021b\",\"due_valid\":\"%01b\",\"limit_valid\":\"%01b\",\"loop0\":\"%05b\",\"loop1\":\"%05b\",\"flag\":\"%01b\",\"cmask\":\"%08b\",\"cvalue\":\"%08b\",\"wait_count\":\"%014b\",\"wait_seen\":\"%01b\",\"stop\":\"%01b\",\"clear\":\"%01b\",\"start\":\"%01b\",\"peer_value\":\"%08b\",\"peer_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\",\"fire\":\"%01b\",\"reject_now\":\"%01b\",\"reject_reason\":\"%08b\",\"global_veto\":\"%01b\",\"tx_request\":\"%01b\",\"fetch_request\":\"%01b\",\"fetch_address\":\"%08b\",\"fetch_read\":\"%01b\",\"fetch_read_address\":\"%08b\",\"now22\":\"%022b\",\"begin_load\":\"%01b\",\"image_we\":\"%01b\",\"image_address\":\"%08b\",\"image_data\":\"%08b\",\"seal\":\"%01b\",\"tx_we\":\"%01b\",\"tx_address\":\"%04b\",\"tx_input\":\"%08b\",\"arm\":\"%01b\",\"arm_tx_count\":\"%05b\",\"arm_rx_capacity\":\"%05b\",\"entry_row\":\"%08b\",\"initial_value\":\"%08b\",\"initial_oe\":\"%08b\",\"drive_allow\":\"%08b\",\"open_drain\":\"%08b\",\"rx_re\":\"%01b\",\"rx_read_address\":\"%04b\",\"rx_read_data\":\"%08b\",\"rx_read_valid\":\"%01b\",\"static_illegal\":\"%01b\",\"static_bounds\":\"%01b\",\"B\":\"%021b\",\"O\":\"%021b\",\"phase\":\"%01b\",\"remaining\":\"%05b\",\"started\":\"%01b\",\"gate_seen\":\"%01b\",\"gate_predicate\":\"%01b\",\"gate_recognize\":\"%01b\",\"gate_expired\":\"%01b\",\"phase_missed\":\"%01b\",\"entering\":\"%01b\",\"transition\":\"%01b\",\"byte_step\":\"%03b\",\"retire_intent\":\"%01b\",\"serial_drive\":\"%01b\",\"serial_shift\":\"%01b\",\"rx_push\":\"%01b\",\"tx_load\":\"%01b\",\"tx_response_fire\":\"%01b\",\"rx_commit_fire\":\"%01b\",\"host_illegal\":\"%01b\"}",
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
   dut.host_illegal);
 end
 endfunction
 always @(posedge clk) begin
  edge_id=edge_id+1;
  pre_json=sample_state();
  #0.001;
  post_json=sample_state();
  if(trace_fd) begin
   $fdisplay(trace_fd,"{\"kind\":\"edge\",\"seq\":%0d,\"time_ps\":%0.0f,\"edge_id\":%0d,\"pre\":%s,\"post\":%s}",seq,$realtime*1000,edge_id,pre_json,post_json);
   seq=seq+1;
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
  if(!$value$plusargs("image=%s",image_path)) $fatal(1,"image required");
  if(!$value$plusargs("trace=%s",trace_path)) $fatal(1,"trace required");
  if(!$value$plusargs("vcd=%s",vcd_path)) $fatal(1,"vcd required");
  if($value$plusargs("image_bytes=%d",image_bytes)) begin end
  if($value$plusargs("run_edges=%d",run_edges)) begin end
  if(image_bytes<16||image_bytes>IMAGE_BYTES||image_bytes%16) $fatal(1,"image extent");
  $readmemh(image_path,image_bytes_mem,0,image_bytes-1);
  trace_fd=$fopen(trace_path,"w");
  if(!trace_fd) $fatal(1,"trace open");
  emit_pin();
  $dumpfile(vcd_path);$dumpvars(0,top);
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;image_we=1;
  for(i=0;i<image_bytes;i=i+1) begin
   image_address=i;image_data=image_bytes_mem[i];@(negedge clk);
  end
  image_we=0;tx_we=1;
  @(negedge clk);tx_we=0;seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  repeat(run_edges) @(negedge clk);
  repeat(4) @(negedge clk);
  rx_re=1;
  for(i=0;i<16;i=i+1) begin rx_read_address=i;@(negedge clk);end
  rx_re=0;
  $display("CAPTURE edges=%0d ticks=%0d done=%b fault=%b reason=%02x",edge_id,run_ticks,done,fault,reason);
  $fclose(trace_fd);trace_fd=0;
  $finish;
 end
endmodule
