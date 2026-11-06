`timescale 1ns/1ps
// Only public loader/start/STOP/drain ports drive the DUT. Hierarchy is read-only.
module tb;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0] image_address=0,image_data=0,tx_data=8'ha6;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=1,arm_rx_capacity=2,entry_row=0;
 reg [7:0] initial_value=0,initial_oe=0,drive_allow=1,open_drain=0;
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
 integer n,status,image_fd,image_length,window,tx_loaded,long_capture,tmp,peer_arg;
 string image_file,trace_file,vcd_file,scenario,pre;
 reg capture_edge;
 function automatic longint ps;ps=longint'($realtime*1000.0);endfunction
 task automatic emit_pin;
  if(fd!=0&&!long_capture)begin
   $fdisplay(fd,"{\"kind\":\"pin\",\"seq\":%0d,\"time_ps\":%0d,\"value\":\"%b\",\"oe\":\"%b\",\"peer_oe\":\"%b\",\"peer_value\":\"%b\",\"raw\":\"%b\",\"observed\":\"%b\"}",seq,ps(),pin_value,pin_oe,peer_oe,peer_value,raw_pins,observed_pins);seq=seq+1;
  end
 endtask
 always @(pin_value or pin_oe or peer_oe or peer_value or raw_pins or observed_pins)emit_pin();
 always @(posedge clk)begin
  edge_id=edge_id+1;
  if(start)host_tick=0;else if(host_tick>=0)host_tick=host_tick+1;
  capture_edge=!long_capture||host_tick<=12||host_tick>=1999996||(host_tick%500000==0)||fire||reject_now||stop;
  if(capture_edge)begin
   pre=$sformatf("{\"running\":\"%b\",\"ticks\":\"%0d\",\"active\":\"%b\",\"pc\":\"%0d\",\"row\":\"%h\",\"look_valid\":\"%b\",\"look_pc\":\"%0d\",\"look_row\":\"%h\",\"fire\":\"%b\",\"reject\":\"%b\",\"reject_reason\":\"%0d\",\"stop\":\"%b\",\"clear\":\"%b\",\"start\":\"%b\",\"shift\":\"%h\",\"driven\":\"%b\",\"value\":\"%b\",\"oe\":\"%b\",\"raw\":\"%b\",\"observed\":\"%b\",\"peer_oe\":\"%b\",\"peer_value\":\"%b\",\"image_request\":\"%b\",\"image_address\":\"%0d\",\"response_valid\":\"%b\",\"response_lane\":\"%0d\",\"response_pc\":\"%0d\",\"response_data\":\"%h\",\"fill_busy\":\"%b\",\"fill_pc\":\"%0d\",\"fill_issued\":\"%0d\",\"tx_requested\":\"%b\",\"tx_pending\":\"%b\",\"tx_valid\":\"%b\",\"tx_data\":\"%h\",\"tx_count\":\"%0d\",\"rx_count\":\"%0d\",\"l0\":\"%0d\",\"l1\":\"%0d\",\"return_valid\":\"%b\",\"return_pc\":\"%0d\",\"phase_age\":\"%0d\",\"wait_age\":\"%0d\",\"wait_predicate\":\"%b\",\"wait_success\":\"%b\",\"wait_expired\":\"%b\",\"span_next\":\"%0d\",\"next_pc\":\"%0d\",\"route\":\"%b\",\"route_od\":\"%b\",\"route_pin\":\"%0d\"}",
   running,run_ticks,dut.active_valid,dut.active_pc,dut.active_row,dut.look_valid,dut.look_pc,dut.look_row,fire,reject_now,dut.reject_reason,stop,clear_execution,start,shift_q,driven_q,pin_value,pin_oe,raw_pins,observed_pins,peer_oe,peer_value,dut.image_request,dut.image_read_address,dut.image_response_valid,dut.image_response_lane,dut.image_response_pc,dut.image_response_data,dut.fill_busy,dut.fill_pc,dut.fill_issued,dut.tx_requested,dut.tx_pending,dut.tx_response_valid,dut.tx_response_data,consumed_tx,rx_count,dut.l0,dut.l1,dut.return_valid,dut.return_pc,dut.phase_age,dut.wait_age,dut.wait_predicate,dut.wait_success,dut.wait_expired,dut.span_next,dut.next_pc,dut.route_enable,dut.route_od,dut.route_pin);
  end
  if(long_capture&&host_tick>0&&host_tick<2000000)begin
   if(!running||reject_now)$fatal(1,"long case stopped early at host tick %0d",host_tick);
  end
  if(long_capture&&host_tick==2000000)begin
   if(!running||!reject_now||dut.reject_reason!==8'h10||fire)$fatal(1,"watchdog veto missing at real tick 2000000");
   if(scenario=="watchdog_term"&&(!dut.active_valid||dut.kind!=5))$fatal(1,"completion tie premise absent");
   if(scenario=="watchdog_wait"&&(!dut.active_valid||dut.kind!=2))$fatal(1,"waiting watchdog premise absent");
  end
  #0.001;
  if(capture_edge)begin
   $fdisplay(fd,"{\"kind\":\"edge\",\"seq\":%0d,\"time_ps\":%0d,\"edge\":%0d,\"host_tick\":%0d,\"pre\":%s,\"post\":{\"running\":\"%b\",\"ticks\":\"%0d\",\"active\":\"%b\",\"pc\":\"%0d\",\"row\":\"%h\",\"look_valid\":\"%b\",\"look_pc\":\"%0d\",\"look_row\":\"%h\",\"shift\":\"%h\",\"driven\":\"%b\",\"value\":\"%b\",\"oe\":\"%b\",\"raw\":\"%b\",\"observed\":\"%b\",\"response_valid\":\"%b\",\"response_lane\":\"%0d\",\"response_pc\":\"%0d\",\"response_data\":\"%h\",\"tx_pending\":\"%b\",\"tx_valid\":\"%b\",\"tx_count\":\"%0d\",\"rx_count\":\"%0d\",\"rx_address\":\"%0d\",\"rx_valid\":\"%b\",\"rx_data\":\"%h\",\"l0\":\"%0d\",\"l1\":\"%0d\",\"return_valid\":\"%b\",\"return_pc\":\"%0d\",\"done\":\"%b\",\"fault\":\"%b\",\"reason\":\"%0d\"}}",seq,ps(),edge_id,host_tick,pre,running,run_ticks,dut.active_valid,dut.active_pc,dut.active_row,dut.look_valid,dut.look_pc,dut.look_row,shift_q,driven_q,pin_value,pin_oe,raw_pins,observed_pins,dut.image_response_valid,dut.image_response_lane,dut.image_response_pc,dut.image_response_data,dut.tx_pending,dut.tx_response_valid,consumed_tx,rx_count,rx_read_address,rx_read_valid,rx_read_data,dut.l0,dut.l1,dut.return_valid,dut.return_pc,done,fault,reason);seq=seq+1;
  end
 end
 task automatic loader_edge;begin @(negedge clk);if(fault!==1'b0)$fatal(1,"loader fault");end endtask
 initial begin
  if(!$value$plusargs("image=%s",image_file)||!$value$plusargs("trace=%s",trace_file)||!$value$plusargs("scenario=%s",scenario)||!$value$plusargs("length=%d",image_length)||!$value$plusargs("window=%d",window))$fatal(1,"missing args");
  tmp=$value$plusargs("tx_loaded=%d",tx_loaded);tmp=$value$plusargs("tx_count=%d",arm_tx_count);tmp=$value$plusargs("rx_capacity=%d",arm_rx_capacity);tmp=$value$plusargs("allow=%d",drive_allow);tmp=$value$plusargs("od=%d",open_drain);tmp=$value$plusargs("initial_value=%d",initial_value);tmp=$value$plusargs("initial_oe=%d",initial_oe);tmp=$value$plusargs("peer_value=%d",peer_arg);peer_value[2:0]=peer_arg[2:0];tmp=$value$plusargs("long=%d",long_capture);
  fd=$fopen(trace_file,"w");if(!fd)$fatal(1,"trace open");emit_pin();
  if(!long_capture)begin if(!$value$plusargs("vcd=%s",vcd_file))$fatal(1,"VCD path");$dumpfile(vcd_file);$dumpvars(0,tb);end
  @(negedge clk);clear_execution=1;loader_edge();clear_execution=0;begin_load=1;loader_edge();begin_load=0;
  image_fd=$fopen(image_file,"r");if(!image_fd)$fatal(1,"image open");
  for(n=0;n<image_length;n=n+1)begin status=$fscanf(image_fd,"%h",image_data);if(status!=1)$fatal(1,"image short");image_we=1;image_address=n;loader_edge();end
  status=$fscanf(image_fd,"%h",image_data);if(status==1)$fatal(1,"image long");$fclose(image_fd);image_we=0;seal=1;loader_edge();seal=0;
  for(n=0;n<tx_loaded;n=n+1)begin tx_we=1;tx_address=n;tx_data=8'ha6;loader_edge();end
  tx_we=0;arm=1;loader_edge();arm=0;start=1;
  @(posedge clk);$display("ENTRY scenario=%s ns=%0.3f",scenario,$realtime);
  fork
   begin @(negedge clk);start=0;end
   begin
    if(scenario=="route_pp"||scenario=="route_od")begin
     #2407;peer_oe[0]=1;peer_value[0]=0;#1850;peer_oe[0]=0;
    end else if(scenario=="rx_stop"||scenario=="rx_full")begin
     #4507;peer_value[2]=1;#4000;peer_value[2]=0;#1000;peer_value[2]=1;#3000;peer_value[2]=0;
     if(scenario=="rx_stop")begin #1492;stop=1;#2;stop=0;end
    end else if(scenario=="wait_pulse")begin
     #557;peer_value[2]=1;#10;peer_value[2]=0;#80;peer_value[2]=1;
    end else if(scenario=="watchdog_term")begin #99999949;peer_value[2]=1;end
   end
   begin
    // Fixed terminal-tail drain sweep; no DUT completion-driven schedule.
    #(window*50-1000);
    for(n=0;n<16;n=n+1)begin rx_read_address=n;#50;end
    #200;
    $display("FINISH scenario=%s host=%0d done=%b fault=%b reason=%02h ticks=%0d tx=%0d rx=%0d",scenario,host_tick,done,fault,reason,run_ticks,consumed_tx,rx_count);
    #2;$finish;
   end
  join
 end
 final begin if(fd!=0)$fclose(fd);end
endmodule
