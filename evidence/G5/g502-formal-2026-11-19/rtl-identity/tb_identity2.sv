`timescale 1ns/1ps
// G5.02 logic-identity test: original g2_c128 (36 ports, frozen G5.01 copy) vs
// g2_c128_ext (49 ports, formal white-box port extension in dut_fml/).
// Same stimulus on both; every cycle we compare all 13 standard outputs and the
// 13 extended outputs against the original's internal nets (hierarchical reads,
// which iverilog supports). Zero mismatches => the port extension is logic-identical.
module tb;
 parameter integer IMAGE_BYTES=256;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]tx_address=0,rx_read_address=0;
 reg [4:0]arm_tx_count=0,arm_rx_capacity=0,entry_row=0;
 reg [7:0]initial_value=8'h01,initial_oe=8'h01,drive_allow=8'h01,open_drain=0;
 reg [7:0]observed_g=8'h01;
 reg rx_re=0;
 wire [7:0] f_pin_value, f_pin_oe, f_rx_data;
 wire f_rx_valid, f_running, f_done, f_fault, f_reject, f_fire;
 wire [7:0] f_reason; wire [4:0] f_consumed_tx, f_rx_count; wire [20:0] f_run_ticks;
 wire [7:0] o_pin_value, o_pin_oe, o_rx_data;
 wire o_rx_valid, o_running, o_done, o_fault, o_reject, o_fire;
 wire [7:0] o_reason; wire [4:0] o_consumed_tx, o_rx_count; wire [20:0] o_run_ticks;
 g2_c128 #(.IMAGE_BYTES(IMAGE_BYTES)) u_orig(
  .clk(clk),.clear_execution(clear_execution),.stop(stop),.begin_load(begin_load),
  .image_we(image_we),.image_address(image_address),.image_data(image_data),
  .seal(seal),.tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),
  .arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
  .start(start),.entry_row(entry_row[3:0]),
  .initial_value(initial_value),.initial_oe(initial_oe),
  .drive_allow(drive_allow),.open_drain(open_drain),.observed_pins(observed_g),
  .rx_re(rx_re),.rx_read_address(rx_read_address),
  .rx_read_data(o_rx_data),.rx_read_valid(o_rx_valid),
  .pin_value(o_pin_value),.pin_oe(o_pin_oe),
  .running(o_running),.done(o_done),.fault(o_fault),.reason(o_reason),
  .consumed_tx(o_consumed_tx),.rx_count(o_rx_count),.run_ticks(o_run_ticks),
  .reject_now(o_reject),.fire(o_fire));
 g2_c128_ext #(.IMAGE_BYTES(IMAGE_BYTES)) u_fml(
  .clk(clk),.clear_execution(clear_execution),.stop(stop),.begin_load(begin_load),
  .image_we(image_we),.image_address(image_address),.image_data(image_data),
  .seal(seal),.tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),
  .arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
  .start(start),.entry_row(entry_row[3:0]),
  .initial_value(initial_value),.initial_oe(initial_oe),
  .drive_allow(drive_allow),.open_drain(open_drain),.observed_pins(observed_g),
  .rx_re(rx_re),.rx_read_address(rx_read_address),
  .rx_read_data(f_rx_data),.rx_read_valid(f_rx_valid),
  .pin_value(f_pin_value),.pin_oe(f_pin_oe),
  .running(f_running),.done(f_done),.fault(f_fault),.reason(f_reason),
  .consumed_tx(f_consumed_tx),.rx_count(f_rx_count),.run_ticks(f_run_ticks),
  .reject_now(f_reject),.fire(f_fire),
  .executable_valid(),.loaded_count(),.pc(),.armed_rx_capacity(),
  .initialized_tx_count(),.proposed_oe(),.proposed_value(),.od_q(),
  .allow_q(),.goe(),.op(),.start_accept(),.end_intent());
 wire obs = o_pin_oe[0] ? o_pin_value[0] : 1'b1;   // TX pin 0, push-pull, pull-up
 always @(posedge clk) observed_g <= {7'b0, obs};
 reg [7:0] txpat[0:15];
 integer mism, t;
 initial begin
  txpat[0]=8'h00;txpat[1]=8'hff;txpat[2]=8'ha5;txpat[3]=8'h5a;
  txpat[4]=8'h0f;txpat[5]=8'hf0;txpat[6]=8'h81;txpat[7]=8'h7e;
  txpat[8]=8'h3c;txpat[9]=8'hc3;txpat[10]=8'h55;txpat[11]=8'haa;
  txpat[12]=8'h01;txpat[13]=8'hfe;txpat[14]=8'h2d;txpat[15]=8'hd2;
  mism=0;
  @(negedge clk);
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  load_image();
  for(t=0;t<16;t=t+1) begin tx_we=1;tx_address=t[3:0];tx_data=txpat[t];@(negedge clk); end
  tx_we=0;
  seal=1;@(negedge clk);seal=0;
  arm_tx_count=16;
  arm=1;@(negedge clk);arm=0;
  start=1;@(negedge clk);start=0;
  for(t=0;t<12000;t=t+1) begin
   @(negedge clk);
   if (t>100 && t%97==0) begin rx_re=1; rx_read_address=4'(t[11:8]); end else rx_re=0;
   if (t%1500==0) $display("PROB @%0d run=%b ticks=%0d goe=%h odq=%h pcv=%h pco=%h ev=%b lc=%0d pc=%h sa=%b ei=%b", $time, o_running, o_run_ticks, u_orig.goe, u_orig.od_q, u_orig.proposed_value, u_orig.proposed_oe, u_orig.executable_valid, u_orig.loaded_count, u_orig.pc, u_orig.start_accept, u_orig.end_intent);
  end
  stop=1;@(negedge clk);stop=0;
  for(t=0;t<200;t=t+1) @(negedge clk);
  clear_execution=1;@(negedge clk);clear_execution=0;
  for(t=0;t<200;t=t+1) @(negedge clk);
  $display("IDMISMATCH total=%0d", mism);
  if (mism==0) $display("IDENTITY PASS"); else $display("IDENTITY FAIL");
  #100; $finish;
 end
 task load_image; integer fd,n; reg [7:0] byte_value; begin
  fd=$fopen("image.hex","r"); if(!fd) $fatal(1,"cannot open image.hex");
  n=0;
  while(!$feof(fd)) begin
   if($fscanf(fd,"%h",byte_value)==1) begin
    image_we=1; image_address=n[7:0]; image_data=byte_value; @(negedge clk); n=n+1;
   end
  end
  image_we=0; $fclose(fd);
 end endtask
 // per-cycle comparison, after NBA settles
 always @(posedge clk) begin
  #1;
  if (mism<20) begin
   if (o_running!==f_running)     begin mism=mism+1; $display("MISMATCH @%0d running", $time); end
   if (o_done!==f_done)           begin mism=mism+1; $display("MISMATCH @%0d done", $time); end
   if (o_fault!==f_fault)         begin mism=mism+1; $display("MISMATCH @%0d fault", $time); end
   if (o_reason!==f_reason)       begin mism=mism+1; $display("MISMATCH @%0d reason", $time); end
   if (o_consumed_tx!==f_consumed_tx) begin mism=mism+1; $display("MISMATCH @%0d consumed_tx", $time); end
   if (o_rx_count!==f_rx_count)   begin mism=mism+1; $display("MISMATCH @%0d rx_count", $time); end
   if (o_run_ticks!==f_run_ticks) begin mism=mism+1; $display("MISMATCH @%0d run_ticks", $time); end
   if (o_reject!==f_reject)       begin mism=mism+1; $display("MISMATCH @%0d reject_now", $time); end
   if (o_fire!==f_fire)           begin mism=mism+1; $display("MISMATCH @%0d fire", $time); end
   if (o_pin_oe!==f_pin_oe)       begin mism=mism+1; $display("MISMATCH @%0d pin_oe %h vs %h", $time, o_pin_oe, f_pin_oe); end
   if (o_pin_value!==f_pin_value) begin mism=mism+1; $display("MISMATCH @%0d pin_value", $time); end
   if (o_rx_valid!==f_rx_valid)   begin mism=mism+1; $display("MISMATCH @%0d rx_read_valid", $time); end
   if (o_rx_data!==f_rx_data)     begin mism=mism+1; $display("MISMATCH @%0d rx_read_data", $time); end
   if (u_orig.executable_valid!==u_fml.executable_valid) begin mism=mism+1; $display("MISMATCH @%0d ext executable_valid", $time); end
   if (u_orig.loaded_count!==u_fml.loaded_count) begin mism=mism+1; $display("MISMATCH @%0d ext loaded_count %h vs %h", $time, u_orig.loaded_count, u_fml.loaded_count); end
   if (u_orig.pc!==u_fml.pc) begin mism=mism+1; $display("MISMATCH @%0d ext pc %h vs %h", $time, u_orig.pc, u_fml.pc); end
   if (u_orig.armed_rx_capacity!==u_fml.armed_rx_capacity) begin mism=mism+1; $display("MISMATCH @%0d ext armed_rx_capacity", $time); end
   if (u_orig.initialized_tx_count!==u_fml.initialized_tx_count) begin mism=mism+1; $display("MISMATCH @%0d ext initialized_tx_count", $time); end
   if (u_orig.proposed_oe!==u_fml.proposed_oe) begin mism=mism+1; $display("MISMATCH @%0d ext proposed_oe", $time); end
   if (u_orig.proposed_value!==u_fml.proposed_value) begin mism=mism+1; $display("MISMATCH @%0d ext proposed_value", $time); end
   if (u_orig.od_q!==u_fml.od_q) begin mism=mism+1; $display("MISMATCH @%0d ext od_q", $time); end
   if (u_orig.allow_q!==u_fml.allow_q) begin mism=mism+1; $display("MISMATCH @%0d ext allow_q", $time); end
   if (u_orig.goe!==u_fml.goe) begin mism=mism+1; $display("MISMATCH @%0d ext goe %h vs %h", $time, u_orig.goe, u_fml.goe); end
   if (u_orig.op!==u_fml.op) begin mism=mism+1; $display("MISMATCH @%0d ext op", $time); end
   if (u_orig.start_accept!==u_fml.start_accept) begin mism=mism+1; $display("MISMATCH @%0d ext start_accept", $time); end
   if (u_orig.end_intent!==u_fml.end_intent) begin mism=mism+1; $display("MISMATCH @%0d ext end_intent", $time); end
  end
 end
endmodule
