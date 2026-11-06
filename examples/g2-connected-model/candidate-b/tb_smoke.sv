`timescale 1ns/1ps
module tb_smoke;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]tx_address=0,rx_read_address=0;
 reg [4:0]arm_tx_count=1,arm_rx_capacity=1,entry_row=0;
 reg [7:0]initial_value=8'h08,initial_oe=8'h0b,drive_allow=8'h0b,open_drain=0;
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;wire [20:0]run_ticks;
 wire fire,reject_now;wire [4:0]active_pc;wire [63:0]active_row;
 wire [7:0]shift_q;wire driven_q;
 tri1 sclk,mosi,csn,miso;
 assign sclk=pin_oe[0]?pin_value[0]:1'bz;
 assign mosi=pin_oe[1]?pin_value[1]:1'bz;
 assign csn=pin_oe[3]?pin_value[3]:1'bz;
 reg peer_miso=1;reg peer_enable=0;reg [7:0]peer_byte=8'h3d;integer peer_index=7;
 assign miso=peer_enable?peer_miso:1'bz;
 wire [7:0]observed_pins={4'b1111,csn,miso,mosi,sclk};
 g2_b64 dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed_pins),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now),.active_pc(active_pc),.active_row(active_row),
 .shift_q(shift_q),.driven_q(driven_q));
 always @(negedge csn)begin peer_index=7;peer_enable=1;#65 peer_miso=peer_byte[7];end
 always @(negedge sclk)if(csn===0)begin
  if(peer_index>0)begin peer_index=peer_index-1;#65 peer_miso=peer_byte[peer_index];end
 end
 always @(posedge csn)peer_enable=0;
 always @(posedge clk)if(running)begin
  if(fire)$display("ACT %0d pc=%0d row=%016x shift=%02x driven=%b",run_ticks+1,active_pc,active_row,shift_q,driven_q);
  if(reject_now)$display("REJECT %0d pc=%0d",run_ticks+1,active_pc);
 end
 integer fd,status,n;reg[7:0]byte_value;reg[1023:0]image_file;reg[1023:0]vcd_file;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE plusarg required");
  if(!$value$plusargs("VCD=%s",vcd_file))vcd_file="smoke.vcd";
  $dumpfile(vcd_file);$dumpvars(0,tb_smoke);
  @(negedge clk);clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   status=$fscanf(fd,"%h",byte_value);
   if(status==1)begin image_we=1;image_address=n;image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);seal=1;@(negedge clk);seal=0;
  tx_we=1;tx_address=0;tx_data=8'ha6;@(negedge clk);tx_we=0;
  arm=1;@(negedge clk);arm=0;start=1;@(negedge clk);start=0;
  n=0;while(running&&n<2000)begin @(negedge clk);n=n+1;end
  $display("RESULT done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d data=%02x valid=%b",done,fault,reason,run_ticks,consumed_tx,rx_count,rx_read_data,rx_read_valid);
  if(running)$fatal(1,"smoke fixture limit");
  #100;$finish;
 end
endmodule
