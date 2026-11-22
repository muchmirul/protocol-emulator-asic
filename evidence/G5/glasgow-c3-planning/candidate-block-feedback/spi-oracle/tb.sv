`timescale 1ns/1ps
module tb;
reg clk=0, rst_n=0, ena=1, hvalid=0, rready=0;
reg [3:0] hnib=0;
wire [7:0] ui={2'b00,rready,hvalid,hnib}; wire [7:0] uo, val, oe;
tri1 [7:0] pad; // ideal pull-ups when not driven (original fixture model)
for(genvar p=0; p<8; p=p+1) assign pad[p]=oe[p] ? val[p] : 1'bz;
tran jumper(pad[1], pad[2]); // the only external connection: MOSI <-> MISO
wire cs_n=pad[3], sck=pad[0], mosi=pad[1], miso=pad[2];
tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),.ui_in(ui),.uo_out(uo),.uio_in(pad),.uio_out(val),.uio_oe(oe));
always #25 clk=~clk; // 20 MHz reference core clock
integer pinfile;
initial begin
  pinfile=$fopen("pins.csv","w"); if(!pinfile) $fatal(1,"pins file");
  $fdisplay(pinfile,"time_ns,cs_n,sck,mosi,miso,oe_hex,running");
  $dumpfile("pins.vcd"); $dumpvars(0,cs_n,sck,mosi,miso,clk,rst_n,ui,uo,val,oe,pad);
end
always @(negedge clk) $fdisplay(pinfile,"%0d,%b,%b,%b,%b,%02x,%b",$time,cs_n,sck,mosi,miso,oe,uo[6]);
initial begin repeat(15000) @(negedge clk); $fatal(1,"15000 clock watchdog"); end
// Host data is set on falling clock edges and held across the positive handshake edge.
task sendn(input [3:0] v); begin
  while(uo[4]!==1'b1) @(negedge clk);
  hnib=v; hvalid=1; @(negedge clk); hvalid=0;
end endtask
task getn(output reg [3:0] v); begin
  while(uo[5]!==1'b1) @(negedge clk);
  v=uo[3:0]; rready=1; @(negedge clk); rready=0;
end endtask
task getb(output reg [7:0] v); reg [3:0] lo,hi; begin getn(lo); getn(hi); v={hi,lo}; end endtask
reg [223:0] req [0:25]; integer nreq [0:25];
`include "requests.vh"
localparam [7:0] fault_reason=8'h17;
`include "fault_monitor.svh"
integer commits=0, overflows=0, reads=0;
always @(posedge clk) if (rst_n) begin
    if(dut.dut.core.data_unit.rx_commit_fire) commits=commits+1;
    if(dut.dut.core.data_unit.raw_rx_full && dut.dut.core.running) begin
      overflows=overflows+1;
      if(dut.dut.core.data_unit.rx_commit_fire!==0) $fatal(1,"write on RX overflow");
    end
    if(dut.dut.core.data_unit.rx_re) reads=reads+1;
end
integer i,j,nn,prev_reads; reg [7:0] b; reg [7:0] resp[0:27];
initial begin
 repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);
 for(i=0;i<NREQ;i=i+1) begin
  prev_reads=reads;
  for(j=0;j<nreq[i];j=j+1) begin
   b=req[i][8*(27-j)+:8]; sendn(b[3:0]); sendn(b[7:4]);
  end
  getb(resp[0]); getb(resp[1]);
  if((^resp[1])===1'bx || resp[1]>23) $fatal(1,"invalid TT response length");
  nn=5+resp[1]; for(j=2;j<nn;j=j+1) getb(resp[j]);
  $write("REPLY %0d ",i); for(j=0;j<nn;j=j+1) $write("%02x",resp[j]); $display("");
  if(req[i][223 -: 8]==8'h20) witness_arm();
  if(req[i][223 -: 8]==8'h22) $display("READ_RX %0d RAM_reads=%0d",i,reads-prev_reads);
  if(req[i][223 -: 8]==8'h21) begin
    while(uo[6]!==1'b1) @(negedge clk); while(uo[6]!==1'b0) @(negedge clk);
    repeat(2) @(negedge clk); $display("TERMINAL done=%0d fault=%0d ticks=%0d tx=%0d rx=%0d reason=%02x",dut.dut.done,dut.dut.fault,dut.dut.run_ticks,dut.dut.consumed_tx,dut.dut.rx_count,dut.dut.reason);
  end
 end
 if(!run_seen || commits!=CAP || overflows!=(16-CAP) || (CAP==15 && fault_samples==0)) $fatal(1,"missing terminal evidence");
 $display("COUNTS commits=%0d overflows=%0d RAM_reads=%0d fault_samples=%0d",commits,overflows,reads,fault_samples);
 @(negedge clk); #1; $fclose(pinfile); $display("COMPLETE"); $finish;
end
endmodule
