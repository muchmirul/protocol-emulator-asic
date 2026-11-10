`timescale 1ns/1ps
// G2.02 A32 SPI master mapping testbench (mode 0: CPOL=0, CPHA=0).
// Baseline pin contract (G1.02): SCLK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3.
// DUT: SCK/CSn GPIO-driven, MOSI on the serial route (driven = shift_data[7]),
// MISO input. A behavioral 4-mode SPI slave peer samples MOSI on its sample
// edge and drives MISO (LSB-first) on its change edge. 28 ticks/SPI bit
// (candidate A maximum; 1 MHz = 20 ticks/bit is unreachable).
module top;
 parameter integer IMAGE_BYTES=256;
 parameter integer IMAGE_LEN=184;
 parameter integer TXCOUNT=16;
 parameter integer SPI_MODE=0;
 reg clk=0;
 always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=16,arm_rx_capacity=16;
 reg [5:0] entry_row=0;
 reg [7:0] initial_value=8'h01,initial_oe=8'h00,drive_allow=8'h0f,open_drain=8'h00;
 reg [7:0] observed_pins;
 reg [7:0] peer_value=8'h00,peer_oe=8'h00;
 wire [7:0] pin_value,pin_oe,rx_read_data;
 wire running,done,fault,rx_read_valid,reject_now,fire;
 wire [7:0] reason;
 wire [4:0] consumed_tx,rx_count;
 wire [20:0] run_ticks;
 tri [7:0] raw_pins;
 genvar g;
 generate for(g=0;g<8;g=g+1) begin: lines
  pullup(raw_pins[g]);
  assign raw_pins[g]=pin_oe[g]?pin_value[g]:1'bz;
  assign raw_pins[g]=peer_oe[g]?peer_value[g]:1'bz;
 end endgenerate
 always @(posedge clk) observed_pins<=raw_pins;
 g2_a32 #(.IMAGE_BYTES(IMAGE_BYTES)) dut(.*);
 reg [7:0] image[0:255];
 integer i,k,j;
 string image_path,vcd_path;
 reg [7:0] expected_tx[0:15];
 reg [7:0] peer_miso_byte[0:15];
 initial begin
  $readmemh("image.hex",image,0,IMAGE_LEN-1);
  // Minimal dump: chipsim import limits (20k samples). FIRE/CAP/RXREAD logs carry the full evidence.
  $dumpfile("trace.vcd");$dumpvars(0,top.raw_pins);
  expected_tx[0]=8'h00;expected_tx[1]=8'hff;expected_tx[2]=8'ha5;expected_tx[3]=8'h5a;
  expected_tx[4]=8'h0f;expected_tx[5]=8'hf0;expected_tx[6]=8'h81;expected_tx[7]=8'h7e;
  expected_tx[8]=8'h3c;expected_tx[9]=8'hc3;expected_tx[10]=8'h55;expected_tx[11]=8'haa;
  expected_tx[12]=8'h01;expected_tx[13]=8'hfe;expected_tx[14]=8'h2d;expected_tx[15]=8'hd2;
  for(k=0;k<16;k=k+1) peer_miso_byte[k]=8'h80|k[7:0];
  repeat(2) @(negedge clk);
  clear_execution=0;begin_load=1;
  @(negedge clk);begin_load=0;
  for(i=0;i<IMAGE_LEN;i=i+1) begin
   image_we=1;image_address=i;image_data=image[i];
   @(negedge clk);
  end
  image_we=0;
  for(i=0;i<TXCOUNT;i=i+1) begin
   tx_we=1;tx_address=i[3:0];tx_data=expected_tx[i];
   @(negedge clk);
  end
  tx_we=0;
  seal=1;
  @(negedge clk);seal=0;arm=1;
  @(negedge clk);arm=0;start=1;
  @(negedge clk);start=0;
  repeat(40000) @(negedge clk);
  if(!done&&!fault) $fatal(2,"timeout: done=%b fault=%b reason=%h run_ticks=%0d",done,fault,reason,run_ticks);
  @(negedge clk);
  $display("TERMINAL done=%b fault=%b reason=%02x run_ticks=%0d consumed_tx=%0d rx_count=%0d pin_value=%h pin_oe=%h",
   done,fault,reason,run_ticks,consumed_tx,rx_count,pin_value,pin_oe);
  if(fault) $fatal(1,"fault reason=%h",reason);
  for(k=0;k<TXCOUNT;k=k+1) begin
   rx_re=1;rx_read_address=k[3:0];
   @(posedge clk);@(posedge clk);
   $display("RXREAD %0d=%02x valid=%b",k,rx_read_data,rx_read_valid);
   if(!rx_read_valid || rx_read_data!==peer_miso_byte[k]) $display("RXMISMATCH %0d got=%02x want=%02x",k,rx_read_data,peer_miso_byte[k]);
   rx_re=0;
   @(negedge clk);
  end
  $finish;
 end
 // Behavioral SPI slave peer. Mode 0 (CPOL=0, CPHA=0): sample MOSI on SCK
 // rising (MSB-first capture); drive MISO on CS falling (D0) and each SCK
 // falling (next bit), LSB-first.
 initial begin
  peer_oe=8'h00;peer_value=8'h00;
  wait(running);
  @(negedge clk);
  while(raw_pins[3]) @(posedge clk);   // wait for CSn falling
  sck_prev = raw_pins[0];
  peer_oe[2]=1'b1;peer_value[2]=peer_miso_byte[0][7];  // MISO MSB-first: D7 first (DUT dir=0 stores bit-reversed)
  mcnt=1;capidx=0;sreg=0;sbit=0;seen_rise=0;
  for(i=0;i<40000 && !raw_pins[3];i=i+1) begin
   @(posedge clk);
   if(raw_pins[0] && !sck_prev) begin
    sreg = {sreg[6:0], raw_pins[1]};
    sbit = sbit+1;
    if(sbit==8) begin $display("CAP %0d=%02x",capidx,sreg); capidx=capidx+1; sbit=0; sreg=0; end
    seen_rise = 1;
   end
   if(!raw_pins[0] && sck_prev && seen_rise) begin
    if(mcnt<128) begin peer_value[2]=peer_miso_byte[mcnt[7:3]][7-mcnt[2:0]]; mcnt=mcnt+1; end
   end
   sck_prev = raw_pins[0];
  end
  if(raw_pins[3]) $display("PEER CS_RELEASED");
  peer_oe[2]=1'b0;
 end
 reg sck_prev,seen_rise; reg [7:0] sreg; integer mcnt,capidx,sbit;
 always @(negedge clk) begin
  if(fire)
   $display("FIRE now=%0d row=%0d op=%x",run_ticks+1,pc_row(),dut.held_record[31:27]);
 end
 function automatic integer pc_row();
  pc_row=dut.pc[7:2];
 endfunction
endmodule
