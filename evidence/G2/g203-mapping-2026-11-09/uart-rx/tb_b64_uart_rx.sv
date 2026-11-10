`timescale 1ns/1ps
// G2.03 B64 UART RX testbench: peer transmits 16 bytes (115200 8N1 LSB-first);
// DUT receives and pushes to RX buffer.
module tb;
 parameter integer IMAGE_BYTES=256;
 parameter integer TXCOUNT=16;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]tx_address=0,rx_read_address=0;
 reg [4:0]arm_tx_count=0,arm_rx_capacity=16,entry_row=0;
 reg [7:0]initial_value=8'h01,initial_oe=8'h01,drive_allow=8'h01,open_drain=0;
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;
 wire [20:0]run_ticks;
 wire fire,reject_now;wire [4:0]active_pc;wire [63:0]active_row;
 wire [7:0]shift_q;wire driven_q;
 wire observed=peer_oe?pin_peer:1'b1;   // peer drives RX (open-drain-like)
 reg [7:0] peer_tx[0:15];
 g2_b64 dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now),.active_pc(active_pc),.active_row(active_row),
 .shift_q(shift_q),.driven_q(driven_q));
 always @(posedge clk)if(running)begin
  if(fire)$display("ACT %0d pc=%0d kind=%0d",run_ticks+1,active_pc,active_row[63:61]);
  if(reject_now)$display("REJECT %0d pc=%0d",run_ticks+1,active_pc);
 end
 // Peer: transmit 16 bytes at 115200 (174 ticks/bit, 8N1 LSB-first).
 localparam int BIT=174;
 integer hk; reg [7:0] ob;
 initial begin
  for(hk=0;hk<TXCOUNT;hk=hk+1)begin
   repeat(BIT/2) @(negedge clk);   // inter-byte idle
   @(negedge clk);                 // start bit (Low)
   repeat(BIT) @(negedge clk);     // to bit0 center
   for(ob=0;ob<8;ob=ob+1)begin
    pin_peer=peer_tx[hk][ob];
    repeat(BIT) @(negedge clk);
   end
   pin_peer=1'b1;                  // stop bit (High)
   $display("TX %0d=%02x",hk,peer_tx[hk]);
  end
  peer_done=1;
 end
 reg peer_oe=1; reg pin_peer=1;
 reg peer_done=0;
 integer fd,n;reg[7:0]byte_value;string image_file,vcd_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) vcd_path="trace.vcd";
  $dumpfile(vcd_path);$dumpvars(0,tb.observed);
  peer_tx[0]=8'h00;peer_tx[1]=8'hff;peer_tx[2]=8'ha5;peer_tx[3]=8'h5a;
  peer_tx[4]=8'h0f;peer_tx[5]=8'hf0;peer_tx[6]=8'h81;peer_tx[7]=8'h7e;
  peer_tx[8]=8'h3c;peer_tx[9]=8'hc3;peer_tx[10]=8'h55;peer_tx[11]=8'haa;
  peer_tx[12]=8'h01;peer_tx[13]=8'hfe;peer_tx[14]=8'h2d;peer_tx[15]=8'hd2;
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n;image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);seal=1;@(negedge clk);seal=0;
  arm_rx_capacity=16;
  arm=1;@(negedge clk);arm=0;
  start=1;@(negedge clk);start=0;
  n=0;while(!done&&!fault&&n<60000)begin @(negedge clk);n=n+1;end
  if(fault)$fatal(1,"fault %02x",reason);
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);
  for(hk=0;hk<TXCOUNT;hk=hk+1)begin
   rx_read_address=hk[3:0];
   #1;
   $display("RXREAD %0d=%02x valid=%b",hk,rx_read_data,rx_read_valid);
  end
  #100;$finish;
 end
endmodule
