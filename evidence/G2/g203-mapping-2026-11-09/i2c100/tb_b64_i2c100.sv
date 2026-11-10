`timescale 1ns/1ps
// G2.03 B64 I2C 100 kHz master testbench. DUT = I2C master (SCL=pin0 GPIO,
// SDA=pin1 open-drain route). Behavioral open-drain slave peer: detects
// START/STOP, samples SDA MSB-first on SCL rises, drives SDA low on ACK.
module tb;
 parameter integer IMAGE_BYTES=256;
 parameter integer TXCOUNT=16;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
 reg [7:0]image_address=0,image_data=0,tx_data=0;
 reg [3:0]tx_address=0,rx_read_address=0;
 reg [4:0]arm_tx_count,arm_rx_capacity=0,entry_row=0;
 reg [7:0]initial_value=8'h00,initial_oe=8'h00,drive_allow=8'h03,open_drain=8'h02;
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;
 wire [20:0]run_ticks;
 wire fire,reject_now;wire [4:0]active_pc;wire [63:0]active_row;
 wire [7:0]shift_q;wire driven_q;
 // Open-drain bus wiring with pull-ups (SPI-TB proven raw_pins structure).
 wire [7:0] raw_pins;
 reg [7:0] peer_oe=0; reg [7:0] peer_value=0;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: p
  pullup(raw_pins[g]);
  if(g==1) begin
   assign raw_pins[1]=pin_oe[1]?1'b0:1'bz;   // DUT drives SDA low (OD)
   assign raw_pins[1]=peer_oe[1]?1'b0:1'bz;  // peer drives SDA low (OD)
  end else begin
   assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  end
 end endgenerate
 wire scl=raw_pins[0], sda=raw_pins[1];
 wire [7:0] observed = raw_pins;
 reg [7:0] expected_tx[0:15];
 g2_b64 dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now),.active_pc(active_pc),.active_row(active_row),
 .shift_q(shift_q),.driven_q(driven_q));
 always @(posedge clk)if(running)begin
  if(fire)$display("ACT %0d pc=%0d kind=%0d scl=%b sda=%b driven=%b",run_ticks+1,active_pc,active_row[63:61],scl,sda,driven_q);
  if(reject_now)$display("REJECT %0d pc=%0d",run_ticks+1,active_pc);
 end
 integer dbg=0;
 always @(negedge clk)begin
  $display("CMD neg%0d bl=%b iwe=%b seal=%b twe=%b arm=%b start=%b fault=%b reason=%02x",dbg,begin_load,image_we,seal,tx_we,arm,start,fault,reason);
  dbg=dbg+1;
 end
 // Behavioral I2C slave peer (open-drain).
 integer nrise,bytec,k;reg[7:0]sreg;reg scl_p,sda_p;reg active;
 initial begin
  nrise=0;bytec=0;sreg=0;active=0;peer_oe=0;
  @(negedge clk);scl_p=scl;sda_p=sda;
  for(k=0;k<80000;k=k+1)begin
   @(posedge clk);
   if(scl && !scl_p)begin            // SCL rising
    if(active)begin
     if(nrise%9<8)sreg={sreg[6:0],sda};
     else begin $display("CAP %0d=%02x ack=%b",bytec,sreg,sda); bytec=bytec+1; sreg=0; end
     nrise=nrise+1;
    end
   end
   if(!scl && scl_p)begin            // SCL falling
    if(active)begin
     if((nrise-1)%9==7) peer_oe=1'b1;   // after 8th data bit: drive ACK low
     else if((nrise-1)%9==8) peer_oe=1'b0; // after ACK: release
    end
   end
   if(sda && !sda_p && scl)begin $display("PEER STOP"); active=0; peer_oe=0; end
   if(!sda && sda_p && scl)begin $display("PEER START"); active=1; nrise=0; bytec=0; sreg=0; peer_oe=0; end
   scl_p=scl;sda_p=sda;
   if(!active&&done)begin #1; $finish; end
  end
 end
 integer fd,n,hk;reg[7:0]byte_value;string image_file,vcd_path;
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) vcd_path="trace.vcd";
  $dumpfile(vcd_path);$dumpvars(0,tb.scl,tb.sda);
  expected_tx[0]=8'h00;expected_tx[1]=8'hff;expected_tx[2]=8'ha5;expected_tx[3]=8'h5a;
  expected_tx[4]=8'h0f;expected_tx[5]=8'hf0;expected_tx[6]=8'h81;expected_tx[7]=8'h7e;
  expected_tx[8]=8'h3c;expected_tx[9]=8'hc3;expected_tx[10]=8'h55;expected_tx[11]=8'haa;
  expected_tx[12]=8'h01;expected_tx[13]=8'hfe;expected_tx[14]=8'h2d;expected_tx[15]=8'hd2;
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n;image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);$display("HOST loaded %0d bytes, sealing",n);seal=1;@(negedge clk);seal=0;$display("HOST sealed");
  for(hk=0;hk<TXCOUNT;hk=hk+1)begin tx_we=1;tx_address=hk[3:0];tx_data=expected_tx[hk];@(negedge clk);end
  tx_we=0;
  arm_tx_count=16;
  arm=1;@(negedge clk);arm=0;
  start=1;@(negedge clk);start=0;
  n=0;while(!done&&!fault&&n<60000)begin @(negedge clk);n=n+1;end
  if(fault)$fatal(1,"fault %02x",reason);
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",done,fault,reason,run_ticks,consumed_tx,rx_count);
  #100;$finish;
 end
endmodule
