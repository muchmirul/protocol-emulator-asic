`timescale 1ns/1ps
// G2.04 C128 SPI mode 3 (CPOL=1, CPHA=1) full-duplex testbench.
// Baseline pin contract (G1.02): SCLK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3.
// DUT is SPI master: SCK/CSn via GPIO rows + PHASE gpio writes (mode 3: P0 = SCK Low + MISO
// sample at entry, P1 = SCK High + MOSI drive at entry; 20 ticks/bit =
// 1 MHz on the wire), MOSI on the serial route (bit 7 driven by a DRIVE row
// before the PHASE, bits 6..0 on the SCK rising edges, MSB-first), MISO
// sampled by the PHASE at each SCK falling edge (bit-in -> bit 0; MSB-first
// peer, byte stored as sent). 16 bytes both directions.
// Host: begin_load -> image_we[N] -> tx_we[16] -> seal -> arm -> start;
// rx_mem read back after done.
module tb;
 parameter integer RXCOUNT=16;
 reg clk=0; always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=16,arm_rx_capacity=16;
 reg [3:0] entry_row=0;
 // initial_value: pin0 SCK High (CPOL=1 idle), pin1 MOSI High, pin2 MISO High, pin3 CSn High
 // initial_oe: SCK/MOSI/CSn output-enabled, MISO input
 reg [7:0] initial_value=8'h0b, initial_oe=8'h0b, drive_allow=8'h0b, open_drain=8'h00;
 wire [7:0]pin_value,pin_oe,rx_read_data;wire rx_read_valid,running,done,fault;
 wire [7:0]reason;wire [4:0]consumed_tx,rx_count;wire [20:0]run_ticks;
 wire fire,reject_now;
  tri [7:0] raw_pins;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: lines
  pullup(raw_pins[g]);
  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  assign raw_pins[g]=peer_oe[g]?peer_value[g]:1'bz;
 end endgenerate
 reg [7:0] observed_pins;
 always @(posedge clk) observed_pins<=raw_pins;
 g2_c128 #(.IMAGE_BYTES(256)) dut(.clk(clk),.clear_execution(clear_execution),.stop(stop),
 .begin_load(begin_load),.image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
 .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(arm_tx_count),.arm_rx_capacity(arm_rx_capacity),
 .start(start),.entry_row(entry_row),.initial_value(initial_value),.initial_oe(initial_oe),.drive_allow(drive_allow),.open_drain(open_drain),
 .observed_pins(observed_pins),.rx_re(rx_re),.rx_read_address(rx_read_address),.rx_read_data(rx_read_data),.rx_read_valid(rx_read_valid),
 .pin_value(pin_value),.pin_oe(pin_oe),.running(running),.done(done),.fault(fault),.reason(reason),
 .consumed_tx(consumed_tx),.rx_count(rx_count),.run_ticks(run_ticks),.fire(fire),.reject_now(reject_now));
 reg [7:0] txpat[0:15];
 reg [7:0] miso[0:15];
  integer i,k,n,fd; integer capidx; string image_file; reg [7:0] byte_value;
 initial begin
  txpat[0]=8'h00;txpat[1]=8'hff;txpat[2]=8'ha5;txpat[3]=8'h5a;
  txpat[4]=8'h0f;txpat[5]=8'hf0;txpat[6]=8'h81;txpat[7]=8'h7e;
  txpat[8]=8'h3c;txpat[9]=8'hc3;txpat[10]=8'h55;txpat[11]=8'haa;
  txpat[12]=8'h01;txpat[13]=8'hfe;txpat[14]=8'h2d;txpat[15]=8'hd2;
  for(k=0;k<16;k=k+1) miso[k]=8'(8'h80+k);
  if(!$value$plusargs("IMAGE=%s",image_file))$fatal(1,"IMAGE required");
  $dumpfile("trace.vcd");$dumpvars(0,tb.raw_pins);
  clear_execution=1;@(negedge clk);clear_execution=0;
  begin_load=1;@(negedge clk);begin_load=0;
  fd=$fopen(image_file,"r");if(!fd)$fatal(1,"cannot open image");n=0;
  while(!$feof(fd))begin
   if($fscanf(fd,"%h",byte_value)==1)begin image_we=1;image_address=n[7:0];image_data=byte_value;@(negedge clk);n=n+1;end
  end
  image_we=0;$fclose(fd);
  for(i=0;i<16;i=i+1)begin tx_we=1;tx_address=i[3:0];tx_data=txpat[i];@(negedge clk);end
  tx_we=0;
  seal=1;@(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  i=0;while(!done&&!fault&&i<80000)begin @(negedge clk);i=i+1;end
  if(fault)$fatal(1,"fault %02x",reason);
  if(!done)$fatal(1,"timeout");
  $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d peer=%b",done,fault,reason,run_ticks,consumed_tx,rx_count,peer_done);
  for(k=0;k<RXCOUNT;k=k+1)begin
   rx_re=1;rx_read_address=k[3:0];
   @(posedge clk);@(posedge clk);
   $display("RXREAD %0d=%02x valid=%b",k,rx_read_data,rx_read_valid);
   if(!rx_read_valid || rx_read_data!==miso[k]) $display("RXMISMATCH %0d got=%02x want=%02x",k,rx_read_data,miso[k]);
   rx_re=0;
   @(negedge clk);
  end
  $finish;
 end
 // Behavioral SPI slave peer (mode 0), edge-driven on the raw bus (race-free):
// - CSn falling: reset bit counters, drive MISO bit 7 of byte 0.
// - SCK falling: drive next MISO bit (MSB-first within each byte).
// - SCK rising: sample MOSI (MSB-first capture). After 8 rising edges: CAP.
// Edge detection on raw_pins (post-NBA combinational) avoids same-posedge races.
reg [7:0] peer_value=8'h00, peer_oe=8'h00;
reg [7:0] sreg=0; reg [3:0] sbit_r=0; reg [7:0] mbit=0; reg cs_low=0; reg peer_done=0;
initial begin peer_done=0; cs_low=0; capidx=0; end
reg [3:0] byte_k=0; reg cs_prev=1'b1;
// MISO schedule for the DUT's per-byte CS pattern (mode 3, SCK idle High):
// first edge after CS-fall is always a falling edge -> samples =
//   [CS-drive, rise1..rise7]; drive bit 8k at CS-fall, bits 8k+1..8k+7 on the
//   first 7 rising edges; rise8 (last P1 of the byte) holds (CS goes High next).
always @(raw_pins[3]) begin
  if(raw_pins[3]===1'b0) begin
    if(cs_prev) begin
      cs_low=1; sbit_r=0;
      mbit = {byte_k,3'd1};
      peer_oe[2]=1'b1; peer_value[2]=miso[byte_k][7];
    end
    cs_prev=1'b0;
  end else if(raw_pins[3]===1'b1) begin
    if(!cs_prev) begin
      cs_low=0; peer_oe[2]=1'b0; byte_k=byte_k+1;
    end
    cs_prev=1'b1;
  end
end
always @(raw_pins[0]) begin
  if(cs_low) begin
    if(raw_pins[0]) begin
      // SCK rising (mode 3): slave drives next MISO bit
      if(mbit <= {byte_k,3'd7}) begin
        peer_value[2]=miso[mbit[7:3]][7-mbit[2:0]];
        mbit = mbit + 1;
      end
    end else begin
      // SCK falling (mode 3): slave samples MOSI (MSB-first)
      sreg = {sreg[6:0], raw_pins[1]};
      sbit_r = sbit_r + 1;
      if(sbit_r==8) begin $display("CAP %0d=%02x",capidx,sreg); capidx=capidx+1; sbit_r=0; end
    end
  end
end
endmodule
