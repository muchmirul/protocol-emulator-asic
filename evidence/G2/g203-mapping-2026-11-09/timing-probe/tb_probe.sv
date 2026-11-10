`timescale 1ns/1ps
// G2.03 B64 timing probe testbench: logs ACT/REJECT with edge times.
module tb;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]tx_address=0,rx_read_address=0;
 reg [4:0]arm_tx_count=0,arm_rx_capacity=0,entry_row=0;
 reg [7:0]initial_value=0,initial_oe=0,drive_allow=8'h01,open_drain=0;
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;
 wire [20:0]run_ticks;
 wire fire,reject_now;wire [4:0]active_pc;wire [63:0]active_row;
 wire [7:0]shift_q;wire driven_q;
 g2_b64 dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(8'h00),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now),.active_pc(active_pc),.active_row(active_row),
 .shift_q(shift_q),.driven_q(driven_q));
 always @(posedge clk)if(running)begin
  if(fire)$display("ACT %0d pc=%0d kind=%0d due=%0d phase_reset=%b flow=%0d target=%0d",run_ticks+1,active_pc,active_row[63:61],active_row[60:45],active_row[44],active_row[43:41],active_row[40:36]);
  if(reject_now)$display("REJECT %0d pc=%0d",run_ticks+1,active_pc);
 end
 integer fd,n;reg[7:0]byte_value;string image_file;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE plusarg required");
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n;image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);seal=1;@(negedge clk);seal=0;
  arm=1;@(negedge clk);arm=0;
  start=1;@(negedge clk);start=0;
  n=0;while(running&&n<4000)begin @(negedge clk);n=n+1;end
  $display("RESULT done=%b fault=%b reason=%02x ticks=%0d",done,fault,reason,run_ticks);
  if(running)$fatal(1,"probe limit");
  #50;$finish;
 end
endmodule
