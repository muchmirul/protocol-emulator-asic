`timescale 1ns/1ps
module tb;
reg clk=0, rst_n=0, ena=1, hvalid=0, rready=0;
reg [3:0] hnib=0;
wire [7:0] ui={2'b00,rready,hvalid,hnib}; wire [7:0] uo, val, oe;
tri1 [7:0] pad; // ideal pull-ups when not driven (original fixture model)
for(genvar p=0; p<8; p=p+1) assign pad[p]=oe[p] ? val[p] : 1'bz;
tran jumper(pad[1], pad[2]); // the only external connection: MOSI <-> MISO
wire cs_n=pad[3], sck=pad[0], mosi=pad[1], miso=pad[2];
tt_um_g3_c128_256 top(.clk(clk),.rst_n(rst_n),.ena(ena),.ui_in(ui),.uo_out(uo),.uio_in(pad),.uio_out(val),.uio_oe(oe));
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
reg [223:0] req [0:23]; integer nreq [0:23];
`include "requests.vh"
integer i,j,nn; reg [7:0] b; reg [7:0] resp[0:27];
initial begin
 repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);
 for(i=0;i<24;i=i+1) begin
  for(j=0;j<nreq[i];j=j+1) begin
   b=req[i][8*(27-j)+:8]; sendn(b[3:0]); sendn(b[7:4]);
  end
  getb(resp[0]); getb(resp[1]);
  if((^resp[1])===1'bx || resp[1]>23) $fatal(1,"invalid B17 response length");
  nn=5+resp[1]; for(j=2;j<nn;j=j+1) getb(resp[j]);
  $write("REPLY %0d ",i); for(j=0;j<nn;j=j+1) $write("%02x",resp[j]); $display("");
  if(req[i][223 -: 8]==8'h21) begin
    while(uo[6]!==1'b1) @(negedge clk); while(uo[6]!==1'b0) @(negedge clk);
    repeat(2) @(negedge clk); $display("TERMINAL done=%0d fault=%0d ticks=%0d tx=%0d rx=%0d reason=%02x",top.dut.done,top.dut.fault,top.dut.run_ticks,top.dut.consumed_tx,top.dut.rx_count,top.dut.reason);
  end
 end
 @(negedge clk); #1; $fclose(pinfile); $display("COMPLETE"); $finish;
end
endmodule
