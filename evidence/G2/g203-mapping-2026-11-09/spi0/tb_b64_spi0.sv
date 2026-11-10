`timescale 1ns/1ps
// G2.03 B64 SPI mode-0 testbench: DUT full-duplex master; behavioral mode-0
// slave peer samples MOSI MSB-first on SCK rises, drives MISO LSB-first on SCK falls.
module tb;
 parameter integer IMAGE_BYTES=256;
 parameter integer TXCOUNT=16;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]tx_address=0,rx_read_address=0;
 reg [4:0]arm_tx_count,arm_rx_capacity=16,entry_row=0;
 reg [7:0]initial_value=8'h08,initial_oe=8'h08,drive_allow=8'h0f,open_drain=0;
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;
 wire [20:0]run_ticks;
 wire fire,reject_now;wire [4:0]active_pc;wire [63:0]active_row;
 wire [7:0]shift_q;wire driven_q;
 reg [7:0] peer_value=8'h00, peer_oe=8'h00;
 tri [7:0] raw_pins;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: p
  pullup(raw_pins[g]);
  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  assign raw_pins[g]=peer_oe[g]?peer_value[g]:1'bz;
 end endgenerate
 wire [7:0] observed = raw_pins;
 wire sck=raw_pins[0], mosi=raw_pins[1], miso=raw_pins[2], csn=raw_pins[3];
 reg [7:0] expected_tx[0:15];
 reg [7:0] peer_miso[0:15];
 g2_b64 dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now),.active_pc(active_pc),.active_row(active_row),
 .shift_q(shift_q),.driven_q(driven_q));
 always @(posedge clk)if(running)begin
  if(fire)$display("ACT %0d pc=%0d kind=%0d sck=%b mosi=%b miso=%b driven=%b shift=%02x",run_ticks+1,active_pc,active_row[63:61],raw_pins[0],raw_pins[1],raw_pins[2],driven_q,shift_q);
  if(reject_now)$display("REJECT %0d pc=%0d",run_ticks+1,active_pc);
 end
 // Behavioral SPI slave peer (mode 0): sample MOSI MSB-first on SCK rises;
 // drive MISO LSB-first on SCK falls.
 integer rbit,fbit,capidx; reg [7:0] sreg; reg sck_p; integer k;
 initial begin
  sck_p=1;rbit=0;fbit=0;capidx=0;sreg=0;
  @(negedge clk);
  while(csn) @(posedge clk);     // wait for CSn low
  sck_p=sck;
  for(k=0;k<40000 && !csn;k=k+1) begin
   @(posedge clk);
   if(sck && !sck_p) begin        // SCK rising: sample MOSI (MSB-first)
    sreg={sreg[6:0],mosi};
    if(rbit%8==7) begin $display("CAP %0d=%02x",capidx,sreg); capidx=capidx+1; sreg=0; end
    rbit=rbit+1;
   end
   if(!sck && sck_p) begin        // SCK falling: drive MISO (MSB-first)
    if(fbit<128) begin peer_value[2]=peer_miso[fbit/8][7-fbit%8]; peer_oe[2]=1'b1; end
    fbit=fbit+1;
   end
   sck_p=sck;
  end
  $display("PEER CS_RELEASED");
  peer_oe[2]=1'b0;
  peer_done=1;
 end
 reg peer_done=0;
 integer fd,n;reg[7:0]byte_value;string image_file,vcd_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) vcd_path="trace.vcd";
  $dumpfile(vcd_path);$dumpvars(0,tb.raw_pins);
  expected_tx[0]=8'h00;expected_tx[1]=8'hff;expected_tx[2]=8'ha5;expected_tx[3]=8'h5a;
  expected_tx[4]=8'h0f;expected_tx[5]=8'hf0;expected_tx[6]=8'h81;expected_tx[7]=8'h7e;
  expected_tx[8]=8'h3c;expected_tx[9]=8'hc3;expected_tx[10]=8'h55;expected_tx[11]=8'haa;
  expected_tx[12]=8'h01;expected_tx[13]=8'hfe;expected_tx[14]=8'h2d;expected_tx[15]=8'hd2;
  for(k=0;k<16;k=k+1) peer_miso[k]=8'h80|k[7:0];
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n;image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);seal=1;@(negedge clk);seal=0;
  for(k=0;k<TXCOUNT;k=k+1)begin tx_we=1;tx_address=k[3:0];tx_data=expected_tx[k];@(negedge clk);end
  tx_we=0;
  arm_tx_count=16;
  arm=1;@(negedge clk);arm=0;
  start=1;@(negedge clk);start=0;
  n=0;while(!done&&!fault&&n<60000)begin @(negedge clk);n=n+1;end
  if(fault)$fatal(1,"fault %02x",reason);
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);
  for(k=0;k<TXCOUNT;k=k+1) begin
   rx_read_address=k[3:0];
   #1;
   $display("RXREAD %0d=%02x valid=%b",k,rx_read_data,rx_read_valid);
  end
  #100;$finish;
 end
endmodule
