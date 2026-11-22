`timescale 1ns/1ps
module reset_tb;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  reg paused=0;
  always #25 if(!paused) clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in(8'h00),.uio_out(out),.uio_oe(oe));
  task put(input [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[4] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"request not ready");
    nib=n; hv=1;
    @(posedge clk); #1; hv=0;
  end endtask
  task get(output [3:0] n); integer limit; begin
    @(negedge clk); limit=0;
    while (uo[5] !== 1'b1 && limit < 1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"response not valid");
    n=uo[3:0]; rr=1;
    @(posedge clk); #1; rr=0;
  end endtask
  task getbyte(output [7:0] b); reg [3:0] lo,hi; begin get(lo); get(hi); b={hi,lo}; end endtask
  task begin_frame(input [7:0] b); begin put(b[3:0]); put(b[7:4]); end endtask
  task reply; reg [7:0] b,ln; integer i; begin
    getbyte(b); getbyte(ln); getbyte(b);
    // The frozen B17 counts result bytes, followed by two CRC bytes.
    if (ln>24 || b!==0) $fatal(1,"bad setup response len=%h status=%h",ln,b);
    for(i=0; i<ln+2; i=i+1) getbyte(b);
  end endtask
  task start_driving; integer limit; begin
    @(negedge clk); ena=1; rst_n=0; stop=0;
    repeat(8) @(negedge clk);
    rst_n=1;
    check_release();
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
    limit=0;
    while((uo[6]!==1'b1 || oe[0]!==1'b1) && limit<1000) begin @(negedge clk); limit=limit+1; end
    if(limit==1000) $fatal(1,"no driving RUN");
  end endtask
  integer edges=0,saved,mode; reg [20:0] ticks;
  always @(posedge clk) edges=edges+1;
  task check_release; begin
    repeat(2) begin @(posedge clk); #1; if(uo!==0 || oe!==0) $fatal(1,"early release"); end
    @(posedge clk); #1;
    if(uo!==8'h10 || oe!==0 || dut.dut.state!==4'h1 || dut.dut.image_valid!==0 || dut.dut.armed!==0 || dut.dut.run_ticks!==0) $fatal(1,"not EMPTY at edge 3");
  end endtask
  reg monitor_idle=0;
  always @(oe or uo or out) if(monitor_idle && ((oe!==0)||(uo!==0)||(out!==0))) $fatal(1,"stale output transition");
  initial begin
    for(mode=0;mode<4;mode=mode+1) begin
      start_driving(); @(negedge clk); #2; paused=1; saved=edges; ticks=dut.dut.run_ticks;
      if(oe!==8'h01 || uo[6]!==1 || ticks===0 || (^ticks)===1'bx) $fatal(1,"need real running driver");
      if(mode==0) rst_n=0; else ena=0;
      #1; if(oe!==0 || out!==0 || uo!==0) $fatal(1,"not isolated"); monitor_idle=1;
      #999; if(edges!=saved || ticks!==dut.dut.run_ticks) $fatal(1,"clock not stopped");
      if(mode==1 || mode==3) begin
        if(mode==3) begin
          // Reset sampled only while deselected must not authorize restart.
          rst_n=0; paused=0; repeat(5) @(posedge clk); @(negedge clk); #2;
          paused=1; rst_n=1; #1; saved=edges;
        end
        ena=1; #1; if(edges!=saved || oe!==0 || uo!==0) $fatal(1,"stale session"); paused=0;
        repeat(6) begin @(posedge clk); #1; if(dut.dut.running!==0 || dut.dut.run_ticks!==0 || dut.dut.image_valid!==0) $fatal(1,"resumed"); end
        @(negedge clk); rst_n=0;
      end else begin rst_n=0; #1; ena=1; #1; paused=0; end
      repeat(5) @(posedge clk); @(negedge clk); monitor_idle=0; rst_n=1; check_release();
      $display("PASS mode=%0d started OE=01; stopped 1000ns, 0 edges, OE=00; reset recovery EMPTY ready edge 3",mode);
    end
    // Fresh session after recovery still accepts all frames and drives a pin.
    start_driving(); $display("PASS reset_tb fresh reload and START"); $finish;
  end
  initial begin #2000000; $fatal(1,"bench deadline"); end
endmodule
