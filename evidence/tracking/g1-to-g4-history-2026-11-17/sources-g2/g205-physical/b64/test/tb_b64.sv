`timescale 1ns/1ps
// G2.05 adapter smoke test - g2_b64 core through tt_um_g2_b64_256.
// The host is a behavioral model of the byte-serial loader protocol;
// the peer (where present) is edge-driven on the wire levels.
// Wire model: dut_lvl = oe ? value : 1 (pull-up); peer_lvl likewise;
// wire_lvl = dut_lvl & peer_lvl (open-drain AND; on push-pull DUT pins
// the peer never drives, so wire_lvl = dut_lvl).
// observed sampling: wire_lvl registered one tick before the DUT input
// (same as the G2.02-G2.04 mapping TBs).
module top;
  reg clk=0; always #25 clk=~clk;
  reg rst_n=0;
  reg [7:0] ui=0;
  reg hwr=0, hrd=0;
  wire [7:0] uo;
  wire [7:0] uio_out, uio_oe;
  wire [3:0] dut_lvl, peer_lvl, wire_lvl;
  reg [3:0] peer_oe=0, peer_val=0;
  reg [3:0] obs;
  genvar g;
  generate for(g=0; g<4; g=g+1) begin : LVL
    assign dut_lvl[g]  = uio_oe[g] ? uio_out[g] : 1'b1;
    assign peer_lvl[g] = peer_oe[g] ? peer_val[g] : 1'b1;
  end endgenerate
  assign wire_lvl = dut_lvl & peer_lvl;
  always @(posedge clk) obs <= wire_lvl;
  wire [7:0] uio_vec = {2'b11, hrd, hwr, obs};
  tt_um_g2_b64_256 dut (
    .ui_in(ui), .uo_out(uo),
    .uio_in(uio_vec),
    .uio_out(uio_out), .uio_oe(uio_oe),
    .ena(1'b1), .clk(clk), .rst_n(rst_n)
  );
  task cmd(input [7:0] c); begin ui=c; hwr=1; @(negedge clk); hwr=0; @(negedge clk); end endtask
  task beat(input [7:0] op, input [7:0] d); begin cmd(op); ui=d; hwr=1; @(negedge clk); hwr=0; @(negedge clk); end endtask
  task rd(output [7:0] d); begin hrd=1; @(negedge clk); hrd=0; d=uo; @(negedge clk); end endtask
  reg [7:0] b0, b1, b2, b3, b4, b5, b6, b7, d;
  integer n, rds;
  initial rds = 0;


  reg [7:0] txpat[0:15];
  initial begin
    txpat[0]=8'h00; txpat[1]=8'hff; txpat[2]=8'ha5; txpat[3]=8'h5a;
    txpat[4]=8'h0f; txpat[5]=8'hf0; txpat[6]=8'h81; txpat[7]=8'h7e;
    txpat[8]=8'h3c; txpat[9]=8'hc3; txpat[10]=8'h55; txpat[11]=8'haa;
    txpat[12]=8'h01; txpat[13]=8'hfe; txpat[14]=8'h2d; txpat[15]=8'hd2;
  end
  integer fd, k; reg [7:0] bv; string image_file;
  initial begin
    if(!$value$plusargs("IMAGE=%s",image_file)) $fatal(1,"IMAGE required");
    $dumpfile("trace.vcd"); $dumpvars(0,top);
    repeat(4) @(negedge clk);
    rst_n=1; repeat(2) @(negedge clk);
    cmd(8'h0c);            // CLEAR
    cmd(8'h09);            // CFG0
    cmd(8'h01);            // initial_value (pin0 Low)
    cmd(8'h01);            // initial_oe (pin0 OE)
    cmd(8'h01);            // drive_allow (pin0)
    cmd(8'h00);            // open_drain
    cmd(8'h01);            // BEGIN
    fd=$fopen(image_file,"r"); if(!fd) $fatal(1,"cannot open image");
    while(!$feof(fd)) if($fscanf(fd,"%h",bv)==1) beat(8'h02, bv);
    $fclose(fd);
    for(k=0;k<16;k=k+1) beat(8'h03, txpat[k]);
    cmd(8'h04);            // SEAL
    beat(8'h06, 8'd16);    // CNT_TX
    beat(8'h07, 8'd0);     // CNT_RX
    beat(8'h08, 8'd0);     // ENTRY
    cmd(8'h05);            // ARM
    cmd(8'h0a);            // START
    for(n=0; n<60000; n=n+1) begin
      rd(d); rds = rds + 1;
      if(rds%8==1 && (d[7] || d[6])) n = 60000;
    end
    while(rds%8 != 0) begin rd(d); rds = rds + 1; end
    rd(b0); rds=rds+1; rd(b1); rds=rds+1; rd(b2); rds=rds+1; rd(b3); rds=rds+1;
    rd(b4); rds=rds+1; rd(b5); rds=rds+1; rd(b6); rds=rds+1; rd(b7); rds=rds+1;
    $display("TERMINAL done=%b fault=%b reason=%02x ticks=%0d tx=%0d rx=%0d",
     b0[6], b0[7], b1, {b5[4:0],b4,b3}, b2[7:3], b7[4:0]);
    if(b0[6] && !b0[7] && b1==8'h01 && b2[7:3]==5'd16)
      $display("ADAPTER OK bytes=16");
    else
      $fatal(2,"ADAPTER FAIL done=%b fault=%b reason=%02x tx=%0d", b0[6], b0[7], b1, b2[7:3]);
    $finish;
  end

endmodule
