`timescale 1ns/1ps
// G2.04 C128 I2C conditional NACK/ACK test - NACK run (DUT aborts, END reason=2, no STOP)
`define STRETCH_TICKS 0
`define STRETCH_BYTE -1
`define NACK_BYTE 0
// verifies the wire).
// Host: begin_load -> image_we[N] -> tx_we[16] -> seal -> arm -> start;
// rx_mem read back after done.
module tb;
 parameter integer RXCOUNT=0;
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
  txpat[0]=8'h05;txpat[1]=8'ha4;txpat[2]=8'ha5;txpat[3]=8'h5a;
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
  if(state==1 && nd==8 && capidx<1) begin $display("CAP %0d=%02x (final)",capidx,sreg); capidx=capidx+1; end
  if(capidx==1 && !stopped) $display("PEER OK-NACK bytes=%0d starts=%0d stops=%0d",capidx,nstart,nstop);
  else $display("PEER BAD bytes=%0d starts=%0d stops=%0d stopped=%b",capidx,nstart,nstop,stopped);
  $finish;
 end
 
// Behavioral I2C slave peer (edge-driven on raw_pins, === x-guards).
// START = SDA 1->0 while SCL High & SCL stable (re-START re-arms the byte).
// STOP  = SDA 0->1 while SCL High & SCL stable; if nd==8 the last byte is CAPed.
// Data: SCL rises 1..8 sample SDA (MSB-first). SCL fall after 8th rise: drive
// ACK Low (unless this byte NACKs: release SDA). Next SCL fall: release + CAP.
// Stretch: on the stretch byte's ACK fall, hold SCL Low for STRETCH_TICKS.
`ifndef STRETCH_TICKS
`define STRETCH_TICKS 0
`endif
`ifndef STRETCH_BYTE
`define STRETCH_BYTE -1
`endif
`ifndef NACK_BYTE
`define NACK_BYTE -1
`endif
reg [7:0] peer_value=8'h00, peer_oe=8'h00; reg peer_done=0;
reg [7:0] sreg=0; reg [3:0] nd=0; reg state=0, started=0, stopped=0, sda_p=0;
reg [4:0] nstart=0, nstop=0;
initial begin peer_done=0; started=0; stopped=0; sda_p=1'b0; capidx=0; nd=0; state=0; nstart=0; nstop=0; end
always @(raw_pins[0]) begin
  if(started && !stopped && raw_pins[0]!==1'bx) begin
    if(raw_pins[0]) begin
      if(state==0) begin
        nd = nd + 1;
        if(nd<=8) sreg = {sreg[6:0], raw_pins[1]};
      end
    end else begin
      if(state==0 && nd==8) begin
        if(state==1 && nd==8 && capidx<1) begin $display("CAP %0d=%02x (final)",capidx,sreg); capidx=capidx+1; end
  if(capidx==`STRETCH_BYTE && `STRETCH_TICKS>0) begin
          peer_oe[1]=1'b1; peer_value[1]=1'b0;   // ACK first (same delta as SCL hold)
          peer_oe[0]=1'b1; peer_value[0]=1'b0;   // stretch: hold SCL Low
          $display("PEER STRETCH byte=%0d ticks=%0d",capidx,`STRETCH_TICKS);
          #(`STRETCH_TICKS*50);
          peer_oe[0]=1'b0;                        // release SCL -> High
          state=1;                                // ack cycle in progress
        end else if(capidx==`NACK_BYTE) begin
          // NACK: do not drive SDA; SDA stays as the DUT left it (released -> High)
          state=1;
        end else begin
          peer_oe[1]=1'b1; peer_value[1]=1'b0;   // ACK
          state=1;
        end
      end else if(state==1) begin
        $display("CAP %0d=%02x",capidx,sreg);
        peer_oe[1]=1'b0; state=0; nd=0; sreg=0; capidx=capidx+1;
      end
    end
  end
end
always @(raw_pins[1]) begin
  if(raw_pins[0]===1'b1) begin
    if(raw_pins[1]===1'b0 && sda_p===1'b1) begin
      started=1; stopped=0; nd=0; state=0; sreg=0;
      nstart=nstart+1; $display("PEER START #%0d",nstart);
    end
    else if(raw_pins[1]===1'b1 && sda_p===1'b0 && started) begin
      if(nd==8 && state!=1) begin $display("CAP %0d=%02x",capidx,sreg); capidx=capidx+1; sreg=0; end
      if(nd==8 && state==1) begin $display("CAP %0d=%02x",capidx,sreg); capidx=capidx+1; sreg=0; nd=0; state=0; end
      stopped=1; nstop=nstop+1; $display("PEER STOP #%0d",nstop);
    end
  end
  if(sda_p !== raw_pins[1]) sda_p = raw_pins[1];
end
endmodule
