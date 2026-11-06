`timescale 1ns/1ps
// Only public loader/start/STOP/drain ports drive the DUT. Hierarchy is read-only.
module tb;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=0,arm_rx_capacity=2,entry_row=0;
 reg [7:0] initial_value=0,initial_oe=1,drive_allow=1,open_drain=0;
 wire [7:0] pin_value,pin_oe,rx_read_data,reason,shift_q;
 wire running,done,fault,fire,reject_now,rx_read_valid,driven_q;
 wire [4:0] consumed_tx,rx_count;
 wire [20:0] run_ticks;
 reg [7:0] peer_oe=8'h44,peer_value=8'b0x000000;
 tri [7:0] raw_pins;
 genvar p;
 generate for(p=0;p<8;p=p+1)begin: pins
  assign raw_pins[p]=pin_oe[p]?pin_value[p]:1'bz;
  assign raw_pins[p]=peer_oe[p]?peer_value[p]:1'bz;
  if(p<6)pullup(raw_pins[p]);
 end endgenerate
 wire [7:0] observed_pins=raw_pins;
 g2_b64 dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),.begin_load(begin_load),
 .image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),
 .arm_rx_capacity(arm_rx_capacity),.start(start),.entry_row(entry_row),.initial_value(initial_value),
 .initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),.observed_pins(observed_pins),
 .rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .shift_q(shift_q),.driven_q(driven_q),.consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),
 .fire(fire),.reject_now(reject_now));

 integer fd=0,seq=0,edge_id=0,host_tick=-1;
 integer n,status,image_fd,tx_fd,image_length,window,tx_length,tmp,drain_tick;
 integer peer_ns=-1,peer_bit=2,peer_level=1,stop_ns=-1;
 string image_file,tx_file,trace_file,vcd_file,scenario,pre;
 function automatic longint ps;ps=longint'($realtime*1000.0);endfunction
 function automatic string state_json;
  state_json=$sformatf("{\"running\":\"%b\",\"done\":\"%b\",\"fault\":\"%b\",\"reason\":\"%b\",\"run_ticks\":\"%b\",\"consumed_tx\":\"%b\",\"rx_count\":\"%b\",\"shift\":\"%b\",\"driven\":\"%b\",\"pin_value\":\"%b\",\"pin_oe\":\"%b\",\"raw\":\"%b\",\"observed\":\"%b\",\"peer_oe\":\"%b\",\"peer_value\":\"%b\",\"rx_read_address\":\"%b\",\"rx_read_data\":\"%b\",\"rx_read_valid\":\"%b\",\"clear\":\"%b\",\"stop\":\"%b\",\"begin_load\":\"%b\",\"image_we\":\"%b\",\"image_address\":\"%b\",\"image_data\":\"%b\",\"seal\":\"%b\",\"tx_we\":\"%b\",\"tx_address\":\"%b\",\"tx_data\":\"%b\",\"arm\":\"%b\",\"arm_tx_count\":\"%b\",\"arm_rx_capacity\":\"%b\",\"start\":\"%b\",\"entry_row\":\"%b\",\"initial_value\":\"%b\",\"initial_oe\":\"%b\",\"drive_allow\":\"%b\",\"open_drain\":\"%b\",\"phase_origin\":\"%b\",\"wait_origin\":\"%b\",\"wait_started\":\"%b\",\"condition_run\":\"%b\",\"stable_span\":\"%b\",\"route_enable\":\"%b\",\"route_od\":\"%b\",\"route_pin\":\"%b\",\"v_q\":\"%b\",\"e_q\":\"%b\",\"active_valid\":\"%b\",\"active_pc\":\"%b\",\"active_row\":\"%b\",\"look_valid\":\"%b\",\"look_pc\":\"%b\",\"look_row\":\"%b\",\"fill_busy\":\"%b\",\"fill_pc\":\"%b\",\"fill_issued\":\"%b\",\"wanted_pc\":\"%b\",\"tx_requested\":\"%b\",\"tx_pending\":\"%b\",\"tx_response_valid\":\"%b\",\"tx_response_data\":\"%b\",\"image_response_valid\":\"%b\",\"image_response_lane\":\"%b\",\"image_response_pc\":\"%b\",\"image_response_data\":\"%b\",\"l0\":\"%b\",\"l1\":\"%b\",\"return_pc\":\"%b\",\"return_valid\":\"%b\",\"loading\":\"%b\",\"sealed\":\"%b\",\"armed\":\"%b\",\"image_count\":\"%b\",\"tx_loaded\":\"%b\",\"tx_limit\":\"%b\",\"rx_limit\":\"%b\",\"edge_time\":\"%b\",\"kind\":\"%b\",\"data_op\":\"%b\",\"flow\":\"%b\",\"target\":\"%b\",\"due\":\"%b\",\"phase_age\":\"%b\",\"wait_age\":\"%b\",\"wait_base\":\"%b\",\"wait_predicate\":\"%b\",\"wait_success\":\"%b\",\"wait_expired\":\"%b\",\"span_next\":\"%b\",\"encoded_bad\":\"%b\",\"action_ready\":\"%b\",\"branch_value\":\"%b\",\"reject_reason\":\"%b\",\"next_pc\":\"%b\",\"predicted\":\"%b\",\"raw_next_value\":\"%b\",\"raw_next_oe\":\"%b\",\"v_next\":\"%b\",\"e_next\":\"%b\",\"driven_next\":\"%b\",\"route_next_enable\":\"%b\",\"route_next_od\":\"%b\",\"route_next_pin\":\"%b\",\"image_request\":\"%b\",\"image_read_address\":\"%b\",\"reject_now\":\"%b\",\"fire\":\"%b\",\"allow_q\":\"%b\",\"od_q\":\"%b\",\"host_bad\":\"%b\",\"due_ready\":\"%b\",\"due_late\":\"%b\",\"wm\":\"%b\",\"wd\":\"%b\",\"we\":\"%b\",\"serial_load\":\"%b\",\"serial_shift\":\"%b\",\"serial_drive\":\"%b\",\"serial_input\":\"%b\",\"request_pc\":\"%b\",\"request_lane\":\"%b\",\"row_count\":\"%b\"}",running,done,fault,reason,run_ticks,consumed_tx,rx_count,shift_q,driven_q,pin_value,pin_oe,raw_pins,observed_pins,peer_oe,peer_value,rx_read_address,rx_read_data,rx_read_valid,clear_execution,stop,begin_load,image_we,image_address,image_data,seal,tx_we,tx_address,tx_data,arm,arm_tx_count,arm_rx_capacity,start,entry_row,initial_value,initial_oe,drive_allow,open_drain,dut.phase_origin,dut.wait_origin,dut.wait_started,dut.condition_run,dut.stable_span,dut.route_enable,dut.route_od,dut.route_pin,dut.v_q,dut.e_q,dut.active_valid,dut.active_pc,dut.active_row,dut.look_valid,dut.look_pc,dut.look_row,dut.fill_busy,dut.fill_pc,dut.fill_issued,dut.wanted_pc,dut.tx_requested,dut.tx_pending,dut.tx_response_valid,dut.tx_response_data,dut.image_response_valid,dut.image_response_lane,dut.image_response_pc,dut.image_response_data,dut.l0,dut.l1,dut.return_pc,dut.return_valid,dut.loading,dut.sealed,dut.armed,dut.image_count,dut.tx_loaded,dut.tx_limit,dut.rx_limit,dut.edge_time,dut.kind,dut.data_op,dut.flow,dut.target,dut.due,dut.phase_age,dut.wait_age,dut.wait_base,dut.wait_predicate,dut.wait_success,dut.wait_expired,dut.span_next,dut.encoded_bad,dut.action_ready,dut.branch_value,dut.reject_reason,dut.next_pc,dut.predicted,dut.raw_next_value,dut.raw_next_oe,dut.v_next,dut.e_next,dut.driven_next,dut.route_next_enable,dut.route_next_od,dut.route_next_pin,dut.image_request,dut.image_read_address,dut.reject_now,dut.fire,dut.allow_q,dut.od_q,dut.host_bad,dut.due_ready,dut.due_late,dut.wm,dut.wd,dut.we,dut.serial_load,dut.serial_shift,dut.serial_drive,dut.serial_input,dut.request_pc,dut.request_lane,dut.row_count);
 endfunction
 task automatic emit_pin;
  if(fd!=0)begin
   $fdisplay(fd,"{\"kind\":\"pin\",\"seq\":%0d,\"time_ps\":%0d,\"pin_value\":\"%b\",\"pin_oe\":\"%b\",\"peer_oe\":\"%b\",\"peer_value\":\"%b\",\"raw\":\"%b\",\"observed\":\"%b\"}",seq,ps(),pin_value,pin_oe,peer_oe,peer_value,raw_pins,observed_pins);seq=seq+1;
  end
 endtask
 always @(pin_value or pin_oe or peer_oe or peer_value or raw_pins or observed_pins)emit_pin();
 always @(posedge clk)begin
  edge_id=edge_id+1;
  if(start)host_tick=0;else if(host_tick>=0)host_tick=host_tick+1;
  pre=state_json();
  #0.001;
  $fdisplay(fd,"{\"kind\":\"edge\",\"seq\":%0d,\"time_ps\":%0d,\"edge\":%0d,\"host_tick\":%0d,\"pre\":%s,\"post\":%s}",seq,ps(),edge_id,host_tick,pre,state_json());seq=seq+1;
 end
 task automatic loader_edge;begin @(negedge clk);if(fault!==1'b0)$fatal(1,"loader fault");end endtask
 initial begin
  if(!$value$plusargs("image=%s",image_file)||!$value$plusargs("txfile=%s",tx_file)||!$value$plusargs("trace=%s",trace_file)||!$value$plusargs("vcd=%s",vcd_file)||!$value$plusargs("scenario=%s",scenario)||!$value$plusargs("length=%d",image_length)||!$value$plusargs("window=%d",window))$fatal(1,"missing args");
  tmp=$value$plusargs("tx_length=%d",tx_length);tmp=$value$plusargs("tx_count=%d",arm_tx_count);tmp=$value$plusargs("rx_capacity=%d",arm_rx_capacity);tmp=$value$plusargs("allow=%d",drive_allow);tmp=$value$plusargs("od=%d",open_drain);tmp=$value$plusargs("initial_value=%d",initial_value);tmp=$value$plusargs("initial_oe=%d",initial_oe);tmp=$value$plusargs("entry=%d",entry_row);tmp=$value$plusargs("peer_oe=%d",peer_oe);tmp=$value$plusargs("peer_event_ns=%d",peer_ns);tmp=$value$plusargs("peer_bit=%d",peer_bit);tmp=$value$plusargs("peer_level=%d",peer_level);tmp=$value$plusargs("stop_ns=%d",stop_ns);tmp=$value$plusargs("drain_tick=%d",drain_tick);
  fd=$fopen(trace_file,"w");if(!fd)$fatal(1,"trace open");emit_pin();
  $dumpfile(vcd_file);$dumpvars(0,tb);
  @(negedge clk);clear_execution=1;loader_edge();clear_execution=0;begin_load=1;loader_edge();begin_load=0;
  image_fd=$fopen(image_file,"r");if(!image_fd)$fatal(1,"image open");
  for(n=0;n<image_length;n=n+1)begin status=$fscanf(image_fd,"%h",image_data);if(status!=1)$fatal(1,"image short");image_we=1;image_address=n;loader_edge();end
  status=$fscanf(image_fd,"%h",image_data);if(status==1)$fatal(1,"image long");$fclose(image_fd);image_we=0;seal=1;loader_edge();seal=0;
  tx_fd=$fopen(tx_file,"r");if(!tx_fd)$fatal(1,"TX file open");
  for(n=0;n<tx_length;n=n+1)begin status=$fscanf(tx_fd,"%h",tx_data);if(status!=1)$fatal(1,"TX short");tx_we=1;tx_address=n;loader_edge();end
  status=$fscanf(tx_fd,"%h",tx_data);if(status==1)$fatal(1,"TX long");$fclose(tx_fd);tx_we=0;arm=1;loader_edge();arm=0;start=1;
  @(posedge clk);$display("ENTRY scenario=%s ns=%0.3f",scenario,$realtime);
  fork
   begin @(negedge clk);start=0;end
   begin if(peer_ns>=0)begin #(peer_ns);peer_value[peer_bit]=peer_level[0];end end
   begin if(stop_ns>=0)begin #(stop_ns);stop=1;#2;stop=0;end end
   begin
    #(drain_tick*50+25);
    for(n=0;n<16;n=n+1)begin rx_read_address=n;#50;end
   end
   begin
    #(window*50+2);
    $display("FINISH scenario=%s host=%0d done=%b fault=%b reason=%02h ticks=%0d tx=%0d rx=%0d",scenario,host_tick,done,fault,reason,run_ticks,consumed_tx,rx_count);
    $finish;
   end
  join
 end
 final begin if(fd!=0)$fclose(fd);end
endmodule
