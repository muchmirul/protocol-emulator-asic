`timescale 1ns/1ps
// G2.02 A32 I2C master mapping testbench (standard mode, 100 kHz).
// Baseline pin contract (G1.02): SCL=uio0, SDA=uio1, open-drain, pull-ups.
// DUT: SCL GPIO-driven (low/release), SDA on the serial route in open-drain
// mode (driven=shift_data[7]; low when 0, released when 1), MSB-first,
// 8 data SCL cycles + 1 ACK cycle per byte, 200 ticks/bit.
// Behavioral I2C slave peer: START/STOP edge detection, samples SDA on SCL
// rises (MSB-first), ACKs every byte (SDA low during the ACK SCL cycle).
module top;
 parameter integer IMAGE_BYTES=256;
 parameter integer IMAGE_LEN=240;
 parameter integer TXCOUNT=16;
 reg clk=0;
 always #25 clk=~clk;
 reg clear_execution=1,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0,rx_re=0;
 reg [7:0] image_address=0,image_data=0,tx_data=0;
 reg [3:0] tx_address=0,rx_read_address=0;
 reg [4:0] arm_tx_count=16,arm_rx_capacity=0;
 reg [5:0] entry_row=0;
 reg [7:0] initial_value=8'h00,initial_oe=8'h00,drive_allow=8'h03,open_drain=8'h03;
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
 integer i,k;
 string image_path,vcd_path;
 reg [7:0] expected_tx[0:15];
 initial begin
  if(!$value$plusargs("IMAGE=%s",image_path)) $fatal(1,"IMAGE required");
  if(!$value$plusargs("VCD=%s",vcd_path)) $fatal(1,"VCD required");
  $readmemh(image_path,image,0,IMAGE_LEN-1);
  $dumpfile(vcd_path);$dumpvars(0,top);
  expected_tx[0]=8'h00;expected_tx[1]=8'hff;expected_tx[2]=8'ha5;expected_tx[3]=8'h5a;
  expected_tx[4]=8'h0f;expected_tx[5]=8'hf0;expected_tx[6]=8'h81;expected_tx[7]=8'h7e;
  expected_tx[8]=8'h3c;expected_tx[9]=8'hc3;expected_tx[10]=8'h55;expected_tx[11]=8'haa;
  expected_tx[12]=8'h01;expected_tx[13]=8'hfe;expected_tx[14]=8'h2d;expected_tx[15]=8'hd2;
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
  $finish;
 end
 // Behavioral I2C slave peer (open-drain SDA; SCL/uio0, SDA/uio1 pulled up).
 // START: SDA 1->0 while SCL high. STOP: SDA 0->1 while SCL high.
 // Per byte: 8 data SCL cycles (sample SDA on rise, MSB-first) + 1 ACK cycle
 // (drive SDA low from the ACK rise, release on the next fall, emit byte).
 initial begin
  peer_oe=8'h00;peer_value=8'h00;
  wait(running);
  @(negedge clk);
  sda_p=raw_pins[1];scl_p=raw_pins[0];
  started=0;stopped=0;bits=0;byteidx=0;sreg=0;state=0;
  for(i=0;i<40000 && !stopped;i=i+1) begin
   @(posedge clk);
   sda=raw_pins[1];scl=raw_pins[0];
   if(!sda && sda_p && scl && !started) begin $display("PEER START"); started=1; end
   if(sda && !sda_p && scl && started) begin $display("PEER STOP"); stopped=1; end
   if(started && !stopped) begin
    if(scl && !scl_p) begin                    // SCL rising edge
     if(state==0 && bits<8) begin sreg={sreg[6:0],sda};bits=bits+1; if(bits==8) state=2; end
     else if(state==2) begin peer_oe[1]=1'b1;peer_value[1]=1'b0; state=3; end  // ACK rise: SDA low
    end
    if(!scl && scl_p) begin                    // SCL falling edge
     if(state==3) begin
      peer_oe[1]=1'b0;
      $display("CAP %0d=%02x",byteidx,sreg);
      byteidx=byteidx+1;sreg=0;bits=0;state=0;
     end
    end
   end
   sda_p=sda;scl_p=scl;
  end
  $display("PEER DONE");
  peer_oe[1]=1'b0;
 end
 reg sda,scl,sda_p,scl_p,started,stopped; reg [7:0] sreg; integer bits,byteidx,state;
 always @(negedge clk) begin
  if(fire)
   $display("FIRE now=%0d row=%0d op=%x",run_ticks+1,pc_row(),dut.held_record[31:27]);
 end
 function automatic integer pc_row();
  pc_row=dut.pc[7:2];
 endfunction
endmodule
