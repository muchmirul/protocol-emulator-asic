`timescale 1ns/1ps
module tb;
  reg clk=0, rst_n=0, hvalid=0; reg [3:0] hdata=0;
  reg rready=1;
  wire [7:0] ui={2'b00,rready,hvalid,hdata};
  wire [7:0] uo, value, oe; tri1 [7:0] pad;
  for(genvar p=0;p<8;p=p+1) assign pad[p]=oe[p]?value[p]:1'bz;
  tran loopback(pad[1],pad[2]);
  tt_um_g3_c128_256 top(.ui_in(ui),.uo_out(uo),.uio_in(pad),.uio_out(value),.uio_oe(oe),.ena(1'b1),.clk(clk),.rst_n(rst_n));
  always #25 clk=~clk;
  `include "sequence.vh"
  integer frame=-1, idx, j; reg [7:0] b;
  task send_nib(input [3:0] v); begin
    while(uo[4]!==1'b1) @(negedge clk);
    hdata=v; hvalid=1; @(negedge clk); hvalid=0;
  end endtask
  initial begin
    repeat(8) @(negedge clk); rst_n=1; repeat(4) @(negedge clk);
    for(idx=0;idx<NF;idx=idx+1) begin
      frame=idx;
      for(j=0;j<nbyte[idx];j=j+1) begin
        b=request[idx][8*(27-j)+:8]; send_nib(b[3:0]);
        // Frame 23 = the second ARM, after setup has reached DONE.
        if(idx==23 && j==nbyte[idx]-1) rready=0;
        send_nib(b[7:4]);
      end
      // Wait for ACK using the pad handshake; never advance on an internal tap.
      if(uo[4]!==1'b0) $fatal(1,"frame %0d: H_READY not low at dispatch",idx);
      if(idx==23) begin
        // Now at the falling edge just after T. Release after T+276 has been sampled.
        repeat(276) @(negedge clk); rready=1;
      end
      while(uo[4]!==1'b1) @(negedge clk);
      if(request[idx][223:216]==8'h21) begin
        while(uo[6]!==1'b1) @(negedge clk);
        while(uo[6]!==1'b0) @(negedge clk);
        repeat(2) @(negedge clk);
      end
    end
    @(negedge clk); $fclose(fd); $display("COMPLETE frames=%0d edges=%0d",NF,edge_id); $finish;
  end
  initial begin repeat(20000) @(negedge clk); $fatal(1,"20000-clock watchdog frame=%0d",frame); end
  integer fd,edge_id=0;
  initial begin
    fd=$fopen("edges.csv","w"); if(!fd) $fatal(1,"open edges.csv");
    $fdisplay(fd,"edge,phase,frame,rst_n,hv,hn,hr,rr,rv,rn,disp,host_state,a_op,a_i,ad,active,begin_load,iwe,ia,idata,txwe,ta,tdata,seal,arm,atx,arx,start,reject,loading,loaded,init_tx,carmed,running,done,fault,reason,ticks,consumed,rx,time_ns,rbyte,rphase");
  end
  `define H top.dut
  `define C top.dut.core
  task snapshot(input integer phase); begin
    $fdisplay(fd,"%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d",edge_id,phase,frame,rst_n,ui[4],ui[3:0],uo[4],ui[5],uo[5],uo[3:0],`H.disp_edge,`H.state,`H.a_op,`H.a_i,`H.action_done,`H.resp_active,`C.begin_load,`C.image_we,`C.image_address,`C.image_data,`C.tx_we,`C.tx_address,`C.tx_data,`C.seal,`C.arm,`C.arm_tx_count,`C.arm_rx_capacity,`C.start,`C.reject_now,`C.loading,`C.loaded_count,`C.initialized_tx_count,`C.armed,uo[6],`C.done,`C.fault,`C.reason,`C.run_ticks,`C.consumed_tx,`C.rx_count,$time,`H.rbyte,`H.resp_nib_phase);
  end endtask
  always @(posedge clk) begin edge_id=edge_id+1; snapshot(0); #1; snapshot(1); end
endmodule
