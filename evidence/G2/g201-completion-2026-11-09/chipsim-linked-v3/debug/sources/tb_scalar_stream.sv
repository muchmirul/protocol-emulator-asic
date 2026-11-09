`timescale 1ns/1ps
// A separate scalar/oldShift debugger witness. Public fixture matches scalar-smoke.
module top;
 reg clk=0;
 always #25 clk=~clk;
 // Mutable host inputs: clear,stop,begin,image_we,address,data,seal,tx_we,address,data,arm,start,rx_re,address.
 reg [40:0] host=41'd1;
 tri1 [7:0] raw_pins;
 reg [7:0] observed_pins;
 integer image_fd,word,i,trace_fd,edge_id=0;
 g2_a32 #(.IMAGE_BYTES(128)) dut(
  .clk(clk),.clear_execution(host[0]),.stop(host[1]),.begin_load(host[2]),.image_we(host[3]),
  .image_address(host[11:4]),.image_data(host[19:12]),.seal(host[20]),.tx_we(host[21]),
  .tx_address(host[25:22]),.tx_data(host[33:26]),.arm(host[34]),.start(host[35]),
  .rx_re(host[36]),.rx_read_address(host[40:37]),.arm_tx_count(5'd1),.arm_rx_capacity(5'd1),
  .entry_row(6'd0),.initial_value(8'd0),.initial_oe(8'd1),.drive_allow(8'd1),.open_drain(8'd0),
  .observed_pins(observed_pins),.rx_read_data(),.rx_read_valid(),.pin_value(),.pin_oe(),
  .running(),.done(),.fault(),.reason(),.consumed_tx(),.rx_count(),.run_ticks(),.reject_now(),.fire());
 assign raw_pins[0]=dut.pin_oe[0]?dut.pin_value[0]:1'bz;
 assign raw_pins[1]=dut.pin_oe[1]?dut.pin_value[1]:1'bz;
 assign raw_pins[2]=dut.pin_oe[2]?dut.pin_value[2]:1'bz;
 assign raw_pins[3]=dut.pin_oe[3]?dut.pin_value[3]:1'bz;
 assign raw_pins[4]=dut.pin_oe[4]?dut.pin_value[4]:1'bz;
 assign raw_pins[5]=dut.pin_oe[5]?dut.pin_value[5]:1'bz;
 assign raw_pins[6]=dut.pin_oe[6]?dut.pin_value[6]:1'bz;
 assign raw_pins[7]=dut.pin_oe[7]?dut.pin_value[7]:1'bz;
 always @(posedge clk) observed_pins<=raw_pins;
 always @(posedge clk) begin
  edge_id=edge_id+1;
  $fwrite(trace_fd,"{\"phase\":\"pre\",\"edge_id\":%0d,\"time_ps\":%0.0f,\"running\":\"%b\",\"done\":\"%b\",\"fault\":\"%b\",\"reason\":\"%08b\",\"ticks\":\"%021b\",\"pc\":\"%08b\",\"shift\":\"%08b\",\"driven\":\"%b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\"}\n",edge_id,$realtime*1000,dut.running,dut.done,dut.fault,dut.reason,dut.run_ticks,dut.pc,dut.shift_q,dut.driven_q,dut.pin_value,dut.pin_oe,raw_pins,observed_pins);
  #0.001;
  $fwrite(trace_fd,"{\"phase\":\"post\",\"edge_id\":%0d,\"time_ps\":%0.0f,\"running\":\"%b\",\"done\":\"%b\",\"fault\":\"%b\",\"reason\":\"%08b\",\"ticks\":\"%021b\",\"pc\":\"%08b\",\"shift\":\"%08b\",\"driven\":\"%b\",\"pin_value\":\"%08b\",\"pin_oe\":\"%08b\",\"raw\":\"%08b\",\"observed\":\"%08b\"}\n",edge_id,$realtime*1000,dut.running,dut.done,dut.fault,dut.reason,dut.run_ticks,dut.pc,dut.shift_q,dut.driven_q,dut.pin_value,dut.pin_oe,raw_pins,observed_pins);
 end
 initial begin
  image_fd=$fopen("smoke.hex","r");
  if(!image_fd) $fatal(1,"scalar image open failed");
  trace_fd=$fopen("native-edges.jsonl","w");
  if(!trace_fd) $fatal(1,"native edge trace open failed");
  $dumpfile("trace.vcd");$dumpvars(0,top);
  repeat(2) @(negedge clk);
  host[0]=0;host[2]=1;
  @(negedge clk);host[2]=0;
  for(i=0;i<24;i=i+1) begin
   if($fscanf(image_fd,"%h",word)!=1||word<0||word>255) $fatal(1,"scalar image byte input");
   host[3]=1;host[11:4]=i;host[19:12]=word;
   @(negedge clk);
  end
  // Consume only trailing whitespace; Icarus may return0, not-1, for fscanf EOF.
  while(!$feof(image_fd)) begin
   word=$fgetc(image_fd);
   if(word!=-1 && word!=32 && word!=9 && word!=10 && word!=13)
    $fatal(1,"unexpected trailing scalar image byte");
  end
  $fclose(image_fd);
  host[3]=0;host[21]=1;host[25:22]=0;host[33:26]=8'ha6;
  @(negedge clk);host[21]=0;host[20]=1;
  @(negedge clk);host[20]=0;host[34]=1;
  @(negedge clk);host[34]=0;host[35]=1;
  @(negedge clk);host[35]=0;
  repeat(46) @(negedge clk);
  host[36]=1;
  for(i=0;i<16;i=i+1) begin
   host[40:37]=i;
   @(negedge clk);
  end
  if(dut.done!==1'b1||dut.fault!==1'b0||dut.running!==1'b0||dut.reason!==8'h01||dut.run_ticks!==42||dut.consumed_tx!==1||dut.rx_count!==0)
   $fatal(1,"smoke terminal mismatch ticks=%0d reason=%h",dut.run_ticks,dut.reason);
  if(dut.shift_q!==8'h4d||dut.driven_q!==1'b1||dut.pin_value!==0||dut.pin_oe!==0)
   $fatal(1,"smoke old endpoint/release mismatch");
  $display("A32 streaming scalar-smoke selfchecks PASS edges=%0d",edge_id);
  $fclose(trace_fd);$finish;
 end
endmodule
