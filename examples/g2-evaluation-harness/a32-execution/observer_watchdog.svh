// Passive native observer. Pre is old state; post is settled +1ps.
 integer trace_fd,seq=0,edge_id=0;
 string trace_path,pre_json;
 function automatic string state_json();
  state_json=$sformatf("{\"running\":\"%01b\",\"done\":\"%01b\",\"fault\":\"%01b\",\"reason\":\"%08b\",\"run_ticks\":\"%021b\",\"pc\":\"%08b\",\"held_valid\":\"%01b\",\"row\":\"%0128b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"shift\":\"%08b\",\"driven\":\"%01b\",\"shift_valid\":\"%01b\",\"nbit\":\"%04b\",\"collect\":\"%01b\",\"consumed_tx\":\"%05b\",\"rx_count\":\"%05b\",\"tx_pending\":\"%01b\",\"tx_response_valid\":\"%01b\",\"tx_data\":\"%08b\",\"rx_pending\":\"%01b\",\"rx_snapshot\":\"%08b\",\"fetch_busy\":\"%01b\",\"fetch_response_valid\":\"%01b\",\"fetch_response_lane\":\"%04b\",\"fetch_response_data\":\"%08b\",\"fetch_issued\":\"%05b\",\"fetch_assembled\":\"%05b\",\"E\":\"%021b\",\"D\":\"%021b\",\"L\":\"%021b\",\"due_valid\":\"%01b\",\"limit_valid\":\"%01b\",\"loop0\":\"%05b\",\"loop1\":\"%05b\",\"flag\":\"%01b\",\"cmask\":\"%08b\",\"cvalue\":\"%08b\",\"wait_count\":\"%014b\",\"wait_seen\":\"%01b\",\"stop\":\"%01b\",\"clear\":\"%01b\",\"start\":\"%01b\",\"peer_value\":\"%08b\",\"peer_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\",\"fire\":\"%01b\",\"reject_now\":\"%01b\",\"reject_reason\":\"%08b\",\"global_veto\":\"%01b\",\"tx_request\":\"%01b\",\"fetch_request\":\"%01b\",\"fetch_address\":\"%08b\",\"fetch_read\":\"%01b\",\"fetch_read_address\":\"%08b\",\"now22\":\"%022b\",\"begin_load\":\"%01b\",\"image_we\":\"%01b\",\"image_address\":\"%08b\",\"image_data\":\"%08b\",\"seal\":\"%01b\",\"tx_we\":\"%01b\",\"tx_address\":\"%04b\",\"tx_input\":\"%08b\",\"arm\":\"%01b\",\"arm_tx_count\":\"%05b\",\"arm_rx_capacity\":\"%05b\",\"entry_row\":\"%08b\",\"initial_value\":\"%08b\",\"initial_oe\":\"%08b\",\"drive_allow\":\"%08b\",\"open_drain\":\"%08b\",\"rx_re\":\"%01b\",\"rx_read_address\":\"%04b\",\"rx_read_data\":\"%08b\",\"rx_read_valid\":\"%01b\",\"static_illegal\":\"%01b\",\"static_bounds\":\"%01b\",\"gate_wait_limit\":\"%019b\",\"wait_reason\":\"%01b\"}",
   dut.running,
   dut.done,
   dut.fault,
   dut.reason,
   dut.run_ticks,
   dut.pc,
   dut.held_valid,
   {96'd0,dut.held_record},
   pin_value,
   pin_oe,
   dut.shift_q,
   dut.driven_q,
   dut.shift_valid,
   dut.nbit,
   dut.collect,
   dut.consumed_tx,
   dut.rx_count,
   dut.tx_pending,
   dut.tx_response_valid,
   dut.tx_response_data,
   dut.rx_pending_valid,
   dut.rx_pending_data,
   dut.fetch_busy,
   dut.fetch_response_valid,
   {2'd0,dut.fetch_response_lane},
   dut.fetch.response_data,
   {2'd0,dut.fetch_issued_count},
   {2'd0,dut.fetch_assembled_count},
   dut.E,
   dut.D,
   dut.L,
   dut.due_valid,
   dut.limit_valid,
   dut.loop0,
   dut.loop1,
   dut.flag,
   dut.cmask,
   dut.cvalue,
   dut.wait_count,
   dut.wait_seen,
   stop,
   clear_execution,
   start,
   peer_value,
   peer_oe,
   raw_pins,
   observed_pins,
   dut.fire,
   dut.reject_now,
   dut.reject_reason,
   dut.global_veto,
   (dut.eligible&&dut.op==5'h04),
   dut.fetch_request,
   dut.pc,
   dut.fetch_read,
   dut.fetch_read_address,
   dut.now22,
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
   {2'd0,entry_row},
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
   dut.gate_wait_limit,
   dut.wait_reason);
 endfunction
 initial begin
  if(!$value$plusargs("TRACE=%s",trace_path)) $fatal(1,"TRACE required");
  trace_fd=$fopen(trace_path,"w");
  if(!trace_fd) $fatal(1,"trace open failed");
  emit_pin();
 end
 always @(posedge clk) begin
  edge_id=edge_id+1;
  if(capture_enable) begin
  pre_json=state_json();
  #0.001;
  $fwrite(trace_fd,"{\"kind\":\"edge\",\"seq\":%0d,\"time_ps\":%0.0f,\"edge_id\":%0d,\"pre\":%s,\"post\":%s}\n",seq,$realtime*1000,edge_id,pre_json,state_json());
  seq=seq+1;
  end
 end
 task emit_pin;
 begin
  if(trace_fd&&capture_enable) begin
   $fwrite(trace_fd,"{\"kind\":\"pin\",\"seq\":%0d,\"time_ps\":%0.0f,\"running\":\"%01b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"peer_value\":\"%08b\",\"peer_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\"}\n",seq,$realtime*1000,running,pin_value,pin_oe,peer_value,peer_oe,raw_pins,observed_pins);
   seq=seq+1;
  end
 end
 endtask
 always @(raw_pins or observed_pins or pin_value or pin_oe or peer_value or peer_oe or running) emit_pin();
