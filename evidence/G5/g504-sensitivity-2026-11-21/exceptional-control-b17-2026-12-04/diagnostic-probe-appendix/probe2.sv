
`timescale 1ns/1ps
module probe2;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  reg paused=0;
  integer limit;
  always #25 if(!paused) clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in(8'h00),.uio_out(out),.uio_oe(oe));
  task put(input [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[4] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    nib=n; hv=1;
    @(posedge clk); #1; hv=0;
  end endtask
  task get(output [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[5] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    n=uo[3:0]; rr=1;
    @(posedge clk); #1; rr=0;
  end endtask
  task getbyte(output [7:0] b); reg [3:0] lo,hi; begin get(lo); get(hi); b={hi,lo}; end endtask
  task begin_frame(input [7:0] b); begin put(b[3:0]); put(b[7:4]); end endtask
  task reply; reg [7:0] b,ln; integer i; begin
    getbyte(b); getbyte(ln); getbyte(b);
    for(i=0; i<ln+2; i=i+1) getbyte(b);
  end endtask
  initial begin
    @(negedge clk); ena=1; rst_n=0; stop=0;
    repeat(8) @(negedge clk);
    rst_n=1;
    while(uo[4]!==1'b1) @(negedge clk);   // tolerant ready wait (B17: edge 4)
    // Frozen G5.01 h1-uart-midrun frame prefix through START.
    begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h0f); begin_frame(8'h1d); reply();
    begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h3e); begin_frame(8'h2e); reply();
    begin_frame(8'h10); begin_frame(8'h0d); begin_frame(8'h28); begin_frame(8'hc1); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hd6); begin_frame(8'h03); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h01); begin_frame(8'h09); begin_frame(8'h9e); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'ha0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h01); begin_frame(8'h6e); begin_frame(8'h3d); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h10); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h84); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h16); begin_frame(8'h02); begin_frame(8'ha4); begin_frame(8'he4); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h20); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hc0); begin_frame(8'h21); begin_frame(8'h03); begin_frame(8'h86); begin_frame(8'he2); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h33); begin_frame(8'h04); begin_frame(8'h78); begin_frame(8'h23); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h40); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h64); begin_frame(8'h19); begin_frame(8'h00); begin_frame(8'h49); begin_frame(8'h05); begin_frame(8'h7e); begin_frame(8'h50); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h50); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h3c); begin_frame(8'h00); begin_frame(8'h5a); begin_frame(8'h06); begin_frame(8'h15); begin_frame(8'h56); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h60); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h62); begin_frame(8'h07); begin_frame(8'hf5); begin_frame(8'h27); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h70); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'h72); begin_frame(8'h08); begin_frame(8'hcc); begin_frame(8'h1c); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h80); begin_frame(8'h00); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hae); begin_frame(8'h00); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hae); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h83); begin_frame(8'h19); begin_frame(8'h4f); begin_frame(8'h63); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h90); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h02); begin_frame(8'hc0); begin_frame(8'h91); begin_frame(8'h0a); begin_frame(8'hf5); begin_frame(8'h60); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'ha0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'ha3); begin_frame(8'h0b); begin_frame(8'h9c); begin_frame(8'hdf); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hb0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h3c); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'hb9); begin_frame(8'h0c); begin_frame(8'h08); begin_frame(8'hfc); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hc0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h88); begin_frame(8'h00); begin_frame(8'hca); begin_frame(8'h0d); begin_frame(8'h55); begin_frame(8'hd1); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hd0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'h26); begin_frame(8'h0f); begin_frame(8'h96); begin_frame(8'h35); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'he0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hd0); begin_frame(8'h0f); begin_frame(8'h8d); begin_frame(8'h39); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hf0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'hea); begin_frame(8'h0f); begin_frame(8'h70); begin_frame(8'h93); reply();
    begin_frame(8'h12); begin_frame(8'h00); begin_frame(8'h1e); begin_frame(8'h78); reply();
    begin_frame(8'h20); begin_frame(8'h12); begin_frame(8'h10); begin_frame(8'h10); begin_frame(8'h00); begin_frame(8'hff); begin_frame(8'ha5); begin_frame(8'h5a); begin_frame(8'h0f); begin_frame(8'hf0); begin_frame(8'h81); begin_frame(8'h7e); begin_frame(8'h3c); begin_frame(8'hc3); begin_frame(8'h55); begin_frame(8'haa); begin_frame(8'h01); begin_frame(8'hfe); begin_frame(8'h2d); begin_frame(8'hd2); begin_frame(8'hbf); begin_frame(8'he2); reply();
    begin_frame(8'h21); begin_frame(8'h02); begin_frame(8'hc3); begin_frame(8'h3c); begin_frame(8'h82); begin_frame(8'h1f); reply();
    begin
      limit=0;
      while((uo[6]!==1'b1 || oe[0]!==1'b1) && limit<1000) begin @(negedge clk); limit=limit+1; end
      if(limit==1000) $display("PROBE: never reached driving RUN");
      else $display("PROBE: reached RUN: uo=%h oe=%h state=%h running=%b", uo, oe, dut.dut.state, dut.dut.running);
    end
    @(negedge clk); #2;
    // (a) stopped-clock reset: mode 0
    paused=1;
    $display("PROBE (a) stopped clock, RUN OE=%h uo=%h", oe, uo);
    rst_n=0;
    #1; $display("PROBE (a) t+1ns after rst_n=0, clock stopped: OE=%h out=%h uo=%h", oe, out, uo);
    #500; $display("PROBE (a) t+500ns: OE=%h out=%h uo=%h", oe, out, uo);
    #500; $display("PROBE (a) t+1000ns: OE=%h out=%h uo=%h", oe, out, uo);
    rst_n=1; paused=0;
    repeat(6) @(posedge clk);
    $display("PROBE (a) after reset release+6 edges: OE=%h uo=%h state=%h", oe, uo, dut.dut.state);
    // re-arm for (b): full reload
    rst_n=0; repeat(8) @(negedge clk); rst_n=1;
    while(uo[4]!==1'b1) @(negedge clk);
    // Frozen G5.01 h1-uart-midrun frame prefix through START.
    begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h0f); begin_frame(8'h1d); reply();
    begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h3e); begin_frame(8'h2e); reply();
    begin_frame(8'h10); begin_frame(8'h0d); begin_frame(8'h28); begin_frame(8'hc1); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hd6); begin_frame(8'h03); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h01); begin_frame(8'h09); begin_frame(8'h9e); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'ha0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h01); begin_frame(8'h6e); begin_frame(8'h3d); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h10); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h84); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h16); begin_frame(8'h02); begin_frame(8'ha4); begin_frame(8'he4); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h20); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hc0); begin_frame(8'h21); begin_frame(8'h03); begin_frame(8'h86); begin_frame(8'he2); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h33); begin_frame(8'h04); begin_frame(8'h78); begin_frame(8'h23); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h40); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h64); begin_frame(8'h19); begin_frame(8'h00); begin_frame(8'h49); begin_frame(8'h05); begin_frame(8'h7e); begin_frame(8'h50); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h50); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h3c); begin_frame(8'h00); begin_frame(8'h5a); begin_frame(8'h06); begin_frame(8'h15); begin_frame(8'h56); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h60); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h62); begin_frame(8'h07); begin_frame(8'hf5); begin_frame(8'h27); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h70); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'h72); begin_frame(8'h08); begin_frame(8'hcc); begin_frame(8'h1c); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h80); begin_frame(8'h00); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hae); begin_frame(8'h00); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hae); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h83); begin_frame(8'h19); begin_frame(8'h4f); begin_frame(8'h63); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h90); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h02); begin_frame(8'hc0); begin_frame(8'h91); begin_frame(8'h0a); begin_frame(8'hf5); begin_frame(8'h60); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'ha0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'ha3); begin_frame(8'h0b); begin_frame(8'h9c); begin_frame(8'hdf); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hb0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h3c); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'hb9); begin_frame(8'h0c); begin_frame(8'h08); begin_frame(8'hfc); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hc0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h88); begin_frame(8'h00); begin_frame(8'hca); begin_frame(8'h0d); begin_frame(8'h55); begin_frame(8'hd1); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hd0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'h26); begin_frame(8'h0f); begin_frame(8'h96); begin_frame(8'h35); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'he0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hd0); begin_frame(8'h0f); begin_frame(8'h8d); begin_frame(8'h39); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hf0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'hea); begin_frame(8'h0f); begin_frame(8'h70); begin_frame(8'h93); reply();
    begin_frame(8'h12); begin_frame(8'h00); begin_frame(8'h1e); begin_frame(8'h78); reply();
    begin_frame(8'h20); begin_frame(8'h12); begin_frame(8'h10); begin_frame(8'h10); begin_frame(8'h00); begin_frame(8'hff); begin_frame(8'ha5); begin_frame(8'h5a); begin_frame(8'h0f); begin_frame(8'hf0); begin_frame(8'h81); begin_frame(8'h7e); begin_frame(8'h3c); begin_frame(8'hc3); begin_frame(8'h55); begin_frame(8'haa); begin_frame(8'h01); begin_frame(8'hfe); begin_frame(8'h2d); begin_frame(8'hd2); begin_frame(8'hbf); begin_frame(8'he2); reply();
    begin_frame(8'h21); begin_frame(8'h02); begin_frame(8'hc3); begin_frame(8'h3c); begin_frame(8'h82); begin_frame(8'h1f); reply();
    begin
      limit=0;
      while((uo[6]!==1'b1 || oe[0]!==1'b1) && limit<1000) begin @(negedge clk); limit=limit+1; end
      if(limit==1000) $display("PROBE (b): never reached driving RUN");
      else $display("PROBE (b) reached RUN: uo=%h oe=%h", uo, oe);
    end
    @(negedge clk); #2;
    // (b) stopped-clock deselect: mode 1
    paused=1;
    ena=0;
    #1; $display("PROBE (b) t+1ns after ena=0, clock stopped: OE=%h out=%h uo=%h", oe, out, uo);
    #1000; $display("PROBE (b) t+1000ns: OE=%h out=%h uo=%h", oe, out, uo);
    ena=1; paused=0;
    repeat(6) @(posedge clk);
    $display("PROBE (b) after reselect+6 edges (no reset): OE=%h uo=%h state=%h running=%b", oe, uo, dut.dut.state, dut.dut.running);
    // (c) running-clock physical STOP on edge 1
    // re-arm
    rst_n=0; repeat(8) @(negedge clk); rst_n=1;
    while(uo[4]!==1'b1) @(negedge clk);
    // Frozen G5.01 h1-uart-midrun frame prefix through START.
    begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h0f); begin_frame(8'h1d); reply();
    begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h3e); begin_frame(8'h2e); reply();
    begin_frame(8'h10); begin_frame(8'h0d); begin_frame(8'h28); begin_frame(8'hc1); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hd6); begin_frame(8'h03); begin_frame(8'h01); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h01); begin_frame(8'h09); begin_frame(8'h9e); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'ha0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h01); begin_frame(8'h01); begin_frame(8'h6e); begin_frame(8'h3d); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h10); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h84); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h16); begin_frame(8'h02); begin_frame(8'ha4); begin_frame(8'he4); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h20); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hc0); begin_frame(8'h21); begin_frame(8'h03); begin_frame(8'h86); begin_frame(8'he2); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h33); begin_frame(8'h04); begin_frame(8'h78); begin_frame(8'h23); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h40); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h64); begin_frame(8'h19); begin_frame(8'h00); begin_frame(8'h49); begin_frame(8'h05); begin_frame(8'h7e); begin_frame(8'h50); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h50); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h3c); begin_frame(8'h00); begin_frame(8'h5a); begin_frame(8'h06); begin_frame(8'h15); begin_frame(8'h56); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h60); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h62); begin_frame(8'h07); begin_frame(8'hf5); begin_frame(8'h27); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h70); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'h72); begin_frame(8'h08); begin_frame(8'hcc); begin_frame(8'h1c); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h80); begin_frame(8'h00); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hae); begin_frame(8'h00); begin_frame(8'h30); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hae); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h83); begin_frame(8'h19); begin_frame(8'h4f); begin_frame(8'h63); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'h90); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h02); begin_frame(8'hc0); begin_frame(8'h91); begin_frame(8'h0a); begin_frame(8'hf5); begin_frame(8'h60); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'ha0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'ha3); begin_frame(8'h0b); begin_frame(8'h9c); begin_frame(8'hdf); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hb0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h3c); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'hb9); begin_frame(8'h0c); begin_frame(8'h08); begin_frame(8'hfc); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hc0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h88); begin_frame(8'h00); begin_frame(8'hca); begin_frame(8'h0d); begin_frame(8'h55); begin_frame(8'hd1); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hd0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'h26); begin_frame(8'h0f); begin_frame(8'h96); begin_frame(8'h35); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'he0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'hd0); begin_frame(8'h0f); begin_frame(8'h8d); begin_frame(8'h39); reply();
    begin_frame(8'h11); begin_frame(8'h12); begin_frame(8'hf0); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h00); begin_frame(8'h04); begin_frame(8'h00); begin_frame(8'h80); begin_frame(8'hea); begin_frame(8'h0f); begin_frame(8'h70); begin_frame(8'h93); reply();
    begin_frame(8'h12); begin_frame(8'h00); begin_frame(8'h1e); begin_frame(8'h78); reply();
    begin_frame(8'h20); begin_frame(8'h12); begin_frame(8'h10); begin_frame(8'h10); begin_frame(8'h00); begin_frame(8'hff); begin_frame(8'ha5); begin_frame(8'h5a); begin_frame(8'h0f); begin_frame(8'hf0); begin_frame(8'h81); begin_frame(8'h7e); begin_frame(8'h3c); begin_frame(8'hc3); begin_frame(8'h55); begin_frame(8'haa); begin_frame(8'h01); begin_frame(8'hfe); begin_frame(8'h2d); begin_frame(8'hd2); begin_frame(8'hbf); begin_frame(8'he2); reply();
    begin_frame(8'h21); begin_frame(8'h02); begin_frame(8'hc3); begin_frame(8'h3c); begin_frame(8'h82); begin_frame(8'h1f); reply();
    begin
      limit=0;
      while((uo[6]!==1'b1 || oe[0]!==1'b1) && limit<1000) begin @(negedge clk); limit=limit+1; end
      if(limit==1000) $display("PROBE (c): never reached driving RUN");
      else $display("PROBE (c) reached RUN: uo=%h oe=%h", uo, oe);
    end
    @(negedge clk); #2;
    stop=1;
    #1; $display("PROBE (c) t+1ns after STOP high, before edge: OE=%h uo=%h", oe, uo);
    @(posedge clk); #1;
    $display("PROBE (c) at edge 1 after STOP: OE=%h uo=%h state=%h reason=%h partial=%b", oe, uo, dut.dut.state, dut.dut.reason, dut.dut.partial_rx);
    @(posedge clk); #1;
    $display("PROBE (c) at edge 2 after STOP: OE=%h uo=%h state=%h reason=%h", oe, uo, dut.dut.state, dut.dut.reason);
    $finish;
  end
endmodule
