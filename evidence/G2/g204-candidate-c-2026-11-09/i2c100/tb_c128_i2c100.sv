`timescale 1ns/1ps
// G2.04 C128 I2C master mapping testbench (standard mode, 100 kHz).
// Baseline pin contract (G1.02): SCL=uio0, SDA=uio1, open-drain, pull-ups.
// DUT is I2C master: SCL via GPIO rows/PHASE pin_cmd (Low drive / release),
// SDA on the serial route in open-drain mode (mode 2: driven=0 -> Low,
// driven=1 -> released), MSB-first, 8 data SCL cycles (200 ticks each) +
// 1 ACK cycle per byte, START/STOP per transfer of 16 bytes.
// Host: begin_load -> image_we[N] -> tx_we[16] -> seal -> arm -> start;
// rx_mem read back after done (DUT RX pushes 0x00 per byte; the peer CAP
// verifies the wire).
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
 // initial_value: 0 (SDA driven Low via GPIO OE before route activation, no edges)
 // initial_oe: SDA OE (gates the open-drain route), SCL released (High via pull-up)
 // open_drain: SCL+SDA open-drain (SCL/SDA never drive High)
 reg [7:0] initial_value=8'h00, initial_oe=8'h02, drive_allow=8'h03, open_drain=8'h03;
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
  integer i,k,n,fd; integer capidx; string image_file; reg [7:0] byte_value;
 initial begin
  txpat[0]=8'h00;txpat[1]=8'hff;txpat[2]=8'ha5;txpat[3]=8'h5a;
  txpat[4]=8'h0f;txpat[5]=8'hf0;txpat[6]=8'h81;txpat[7]=8'h7e;
  txpat[8]=8'h3c;txpat[9]=8'hc3;txpat[10]=8'h55;txpat[11]=8'haa;
  txpat[12]=8'h01;txpat[13]=8'hfe;txpat[14]=8'h2d;txpat[15]=8'hd2;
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
   if(!rx_read_valid || rx_read_data!==8'h00) $display("RXMISMATCH %0d got=%02x want=00",k,rx_read_data);
   rx_re=0;
   @(negedge clk);
  end
  if(capidx==16 && stopped) $display("PEER OK bytes=%0d starts=%0d stops=%0d",capidx,nstart,nstop);
  else $display("PEER BAD bytes=%0d starts=%0d stops=%0d stopped=%b",capidx,nstart,nstop,stopped);
  $finish;
 end
 // Behavioral I2C slave peer, edge-driven on the raw bus (race-free).
// START: SDA 1->0 while SCL High. STOP: SDA 0->1 while SCL High.
// Per byte: sample SDA on SCL rises 1..8 (MSB-first); on the SCL fall after
// the 8th rise drive SDA Low (ACK); on the next SCL fall release SDA and emit
// the CAP byte.
reg [7:0] peer_value=8'h00, peer_oe=8'h00; reg peer_done=0;
reg [7:0] sreg=0; reg [3:0] nd=0; reg state=0, started=0, stopped=0, sda_p=0;
initial begin peer_done=0; started=0; stopped=0; sda_p=1'b0; capidx=0; nd=0; state=0; end
always @(raw_pins[0]) begin
  if(started && !stopped && raw_pins[0]!==1'bx) begin
    if(raw_pins[0]) begin
      if(state==0) begin
        nd = nd + 1;
        if(nd<=8) sreg = {sreg[6:0], raw_pins[1]};
      end
    end else begin
      if(state==0 && nd==8) begin peer_oe[1]=1'b1; peer_value[1]=1'b0; state=1; end
      else if(state==1) begin
        $display("CAP %0d=%02x",capidx,sreg);
        peer_oe[1]=1'b0; state=0; nd=0; sreg=0; capidx=capidx+1; end
    end
  end
end
// Compliant I2C slave: START = SDA 1->0 while SCL High (re-START allowed:
// resets the byte counter). STOP = SDA 0->1 while SCL High while started.
// Note: the DUT pin init drives SDA Low at run_start, so a compliant slave
// sees an empty START/STOP pair before the real START; re-START handling
// absorbs it.
reg [4:0] nstart=0, nstop=0;
initial nstart=0;
always @(raw_pins[1]) begin
  if(raw_pins[0]===1'b1) begin
    if(raw_pins[1]===1'b0 && sda_p===1'b1) begin
      started=1; stopped=0; nd=0; state=0; sreg=0;
      nstart=nstart+1; $display("PEER START #%0d",nstart);
    end
    else if(raw_pins[1]===1'b1 && sda_p===1'b0 && started) begin
      stopped=1; nstop=nstop+1; $display("PEER STOP #%0d",nstop);
    end
  end
  if(sda_p !== raw_pins[1]) sda_p = raw_pins[1];
end
endmodule
