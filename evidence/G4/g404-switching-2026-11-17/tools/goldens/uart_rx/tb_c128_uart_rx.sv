`timescale 1ns/1ps
// G2.04 C128 UART RX testbench. DUT receives 16 bytes 115200 8N1 (174 ticks/bit)
// on pin0 from a behavioral TX peer (MSB-first, posedge-aligned edges, byte
// period 1740, first start at tick 300). Peer mirrors the A32 UART RX peer:
// DUT shifts observed bits into bit 0 (dir=0), so rx_mem holds the byte as sent.
module tb;
 parameter integer IMAGE_BYTES=256;
 parameter integer RXCOUNT=16;
 parameter integer PEER_START=300;
 parameter integer BIT=174;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]rx_read_address=0;
 reg [4:0]arm_tx_count=0,arm_rx_capacity=16;
 reg [3:0]entry_row=0;
 reg [7:0]initial_value=8'h00,initial_oe=8'h00,drive_allow=8'h00,open_drain=0;
 reg [7:0]observed_pins=8'h01;   // idle High on pin0 (pull-up)
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;
 wire [20:0]run_ticks;
 wire fire,reject_now;
 g2_c128 #(.IMAGE_BYTES(256)) dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(4'd0),.tx_data(8'd0),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed_pins),.rx_re(rx_re),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now));
 always @(posedge clk)begin
  if(running)begin
   if(fire)$display("FIRE %0d",run_ticks+1);
   if(reject_now)$display("REJECT %0d",run_ticks+1);
  end
 end
 reg [7:0] expected[0:15];
 integer i,k,n; string image_file,vcd_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) vcd_path="trace.vcd";
  $dumpfile(vcd_path);$dumpvars(0,tb.observed_pins);
  expected[0]=8'h00;expected[1]=8'hff;expected[2]=8'ha5;expected[3]=8'h5a;
  expected[4]=8'h0f;expected[5]=8'hf0;expected[6]=8'h81;expected[7]=8'h7e;
  expected[8]=8'h3c;expected[9]=8'hc3;expected[10]=8'h55;expected[11]=8'haa;
  expected[12]=8'h01;expected[13]=8'hfe;expected[14]=8'h2d;expected[15]=8'hd2;
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n[7:0];image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);
  seal=1;@(negedge clk);seal=0;
  arm=1;@(negedge clk);arm=0;
  start=1;@(negedge clk);start=0;
  n=0;while(!done&&!fault&&n<60000)begin @(negedge clk);n=n+1;end
  if(fault)$fatal(1,"fault %02x",reason);
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d rx=%0d peer=%b",done,fault,reason,run_ticks,rx_count,peer_done);
  if(!done)$fatal(1,"no done");
  for(k=0;k<RXCOUNT;k=k+1)begin
   rx_re=1;rx_read_address=k[3:0];
   @(posedge clk);@(posedge clk);
   $display("RXREAD %0d=%02x valid=%b",k,rx_read_data,rx_read_valid);
   rx_re=0;
   @(negedge clk);
  end
  $finish;
 end
 integer fd; reg [7:0] byte_value; reg peer_done=0;
 // Behavioral UART TX peer on pin0: byte k start @300+1740k (posedge grid),
 // data bits MSB-first, stop High.
 initial begin
  observed_pins=8'h01;
  wait(running);
  @(negedge clk);
  repeat(PEER_START) @(posedge clk);
  for(k=0;k<RXCOUNT;k=k+1)begin
   observed_pins[0]=1'b0;                // start falling edge (this posedge)
   repeat(BIT) @(posedge clk);
   for(i=0;i<8;i=i+1)begin
    observed_pins[0]=expected[k][7-i];   // D0..D7 (bit 7 first = MSB-first, C128 TX convention)
    repeat(BIT) @(posedge clk);
   end
   observed_pins[0]=1'b1;                // stop
   repeat(BIT) @(posedge clk);
  end
  peer_done=1;
 end
endmodule
