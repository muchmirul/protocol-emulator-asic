`timescale 1ns/1ps
// Directed row bounds checks on D07-v2 (inherited B17 host stimuli). All commands go through the TT pins.
module bounds_tb;
  reg clk=0, rst_n=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk), .rst_n(rst_n), .ena(1'b1),
    .ui_in({2'b0,rr,hv,nib}), .uo_out(uo), .uio_in(8'b0), .uio_out(out), .uio_oe(oe));
  wire read_issued=dut.dut.core.read_issued;
  wire [7:0] read_address=dut.dut.core.read_address;
  wire exec_valid=dut.dut.core.executable_valid, host_valid=dut.dut.image_valid;
  wire [8:0] loaded=dut.dut.core.loaded_count;
  wire run=uo[6];
  wire held=dut.dut.core.held_valid, bounds=dut.dut.core.static_bounds;
  wire rejected=dut.dut.core.reject_now, intent=dut.dut.core.gpio_write;
  wire fire=dut.dut.core.fire, pin_fire=dut.dut.core.pin_fire;
  wire consumed=dut.dut.core.consume_accepted, fault=dut.dut.core.fault;
  wire [7:0] pc=dut.dut.core.pc, why=dut.dut.core.reject_reason;
  wire [7:0] stored_oe=dut.dut.core.goe, stored_value=dut.dut.core.gvalue;
  always @(posedge clk) if (rst_n && run && held)
    $display("HELD pc=%02h bounds=%b reject=%b reason=%02h gpio=%b fire=%b pin_fire=%b reg_oe=%02h reg_value=%02h",pc,bounds,rejected,why,intent,fire,pin_fire,stored_oe,stored_value);
  wire [7:0] fault_reason=8'h14;
  `include "fault_monitor.svh"
  always @(posedge clk) begin
    #2;
    if (rst_n && dut.dut.core.fault === 1'b1 && dut.dut.core.executable_valid !== 1'b0)
      $fatal(1,"permission retained on core fault edge");
  end
  integer cycle=0, read_count=0, drive_count=0, run_count=0;
  reg old_run=0;
  always @(posedge clk) begin
    #1; cycle=cycle+1;
    if(rst_n) begin
      if(run!==old_run) $display("RUN cycle=%0d level=%b",cycle,run);
      old_run=run;
      if(run===1'b1) run_count=run_count+1;
      if(read_issued===1'b1) begin
        read_count=read_count+1;
        $display("READ cycle=%0d issued=%b addr=%02h",cycle,read_issued,read_address);
      end
      if(oe!==8'd0) begin
        drive_count=drive_count+1;
        $display("DRIVE cycle=%0d oe=%02h out=%02h",cycle,oe,out);
      end
    end
  end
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
  task putbyte(input [7:0] b); begin put(b[3:0]); put(b[7:4]); end endtask

  // Bytewise CCITT-FALSE, init FFFF, wire order CRC low byte then high.
  // Never call the DUT's CRC logic.
  function automatic [15:0] crcbyte(input [15:0] oldcrc, input [7:0] b);
    integer k; reg [15:0] c; begin
      c = oldcrc ^ {b,8'h00};
      for(k=0;k<8;k=k+1) c = c[15] ? ((c<<1)^16'h1021) : (c<<1);
      crcbyte=c;
    end
  endfunction
  reg [7:0] payload[0:22], result[0:22];
  reg [7:0] last_status, last_len;
  task cmd(input string tag, input [7:0] op, input [7:0] len);
    reg [15:0] c; reg [7:0] ro, n, st, lo, hi;
    string raw; integer j;
    begin
      c=crcbyte(crcbyte(16'hffff,op),len);
      raw=$sformatf("%02h %02h",op,len); putbyte(op); putbyte(len);
      for(j=0;j<len;j=j+1) begin
        c=crcbyte(c,payload[j]); putbyte(payload[j]);
        raw={raw,$sformatf(" %02h",payload[j])};
      end
      putbyte(c[7:0]); putbyte(c[15:8]);
      $display("REQUEST %s %s %02h %02h", tag,raw,c[7:0],c[15:8]);
      getbyte(ro); getbyte(n); getbyte(st);
      if((^n)===1'bx || n>23) $fatal(1,"%s invalid response LEN %h",tag,n);
      raw=$sformatf("%02h %02h %02h",ro,n,st);
      c=crcbyte(crcbyte(crcbyte(16'hffff,ro),n),st);
      for(j=0;j<n;j=j+1) begin
        getbyte(result[j]); c=crcbyte(c,result[j]);
        raw={raw,$sformatf(" %02h",result[j])};
      end
      getbyte(lo); getbyte(hi);
      $display("REPLY %s %s %02h %02h",tag,raw,lo,hi);
      if(ro!==(op|8'h80) || (^c)===1'bx || {hi,lo}!==c)
        $fatal(1,"%s response opcode or CRC mismatch",tag);
      last_status=st; last_len=n;
    end
  endtask
  task snapshot(input string tag);
    integer j; reg [127:0] bits;
    begin
      cmd(tag,8'h01,0);
      if(last_status!==8'd0 || last_len!==8'd16) $fatal(1,"%s STATUS unavailable",tag);
      for(j=0;j<16;j=j+1) bits[8*j +:8]=result[j];
      $display("STATUS %s bits=%032h state=%h flags=%h reason=%02h sticky=%02h declared=%0d accepted=%0d ticks=%0d exec_valid=%b loaded=%0d host_valid=%b",tag,bits,bits[3:0],bits[7:4],bits[19:12],bits[27:20],bits[43:28],bits[59:44],bits[100:80],exec_valid,loaded,host_valid);
    end
  endtask
  reg [7:0] image[0:255];
  integer scenario, length, entry, i, j;
  reg [127:0] row;
  reg [15:0] imgcrc;
  string vcd;
  initial begin
    if(!$value$plusargs("CASE=%d",scenario)) $fatal(1,"CASE required");
    case(scenario)
      0: begin length=256; entry=240; end
      1: begin length=240; entry=224; end
      3,4,5: begin length=32; entry=0; end
      default: $fatal(1,"CASE=0,1,3,4,5");
    endcase
    if(!$value$plusargs("VCD=%s",vcd)) vcd=$sformatf("bounds_%0d.vcd",scenario);
    $dumpfile(vcd); $dumplimit(4194304);
    $dumpvars(0,clk,rst_n,uo,nib,hv,rr,oe,out,run,read_issued,read_address,loaded,host_valid,exec_valid,held,bounds,rejected,intent,fire,pin_fire,pc,why,consumed,fault,stored_oe,stored_value);
    // Unused rows are legal END(2), not a copy of the expected END(1).
    // Both declared successor fields are in range even for terminal rows.
    imgcrc=16'hffff;
    for(i=0;i<length;i=i+16) begin
      row=128'd0; row[123:120]=i/16; row[119:116]=i/16;
      row[115:111]=5'h15; row[109:90]=i==length-16 ? 20'd1 : 20'd2;
      if(length==32 && i==0) begin
        row[123:120]=scenario==3 ? 2 : 1; row[119:116]=scenario==5 ? 2 : 0;
        row[115:111]=5'h01; row[109:90]=20'h18; // GPIO write P0 high, enable drive
      end
      for(j=0;j<16;j=j+1) begin
        image[i+j]=row[j*8 +:8]; imgcrc=crcbyte(imgcrc,image[i+j]);
      end
    end
    $display("CASE id=%0d len=%0d entry=%0d image_crc=%04h",scenario,length,entry,imgcrc);
    repeat(8) @(negedge clk); rst_n=1; repeat(5) @(negedge clk);
    snapshot("empty");
    payload[0]=8'h28; payload[1]=8'hc1; payload[2]=1;
    payload[3]=length[7:0]; payload[4]=length[15:8];
    payload[5]=entry[7:0]; payload[6]=entry[15:8];
    payload[7]=imgcrc[7:0]; payload[8]=imgcrc[15:8];
    payload[9]=length==32 ? 1 : 0; payload[10]=0; payload[11]=0; payload[12]=0;
    cmd("begin",8'h10,13);
    for(i=0;i<length;i=i+16) begin
      payload[0]=i[7:0]; payload[1]=i[15:8];
      for(j=0;j<16;j=j+1) payload[j+2]=image[i+j];
      cmd("write",8'h11,18);
    end
    cmd("commit",8'h12,0); snapshot("sealed");
    payload[0]=0; payload[1]=0; cmd("arm",8'h20,2); witness_arm();
    payload[0]=8'hc3; payload[1]=8'h3c; cmd("start",8'h21,2);
    repeat(128) @(negedge clk); snapshot("settled");
    $display("SUMMARY case=%0d reads=%0d drive_cycles=%0d run_cycles=%0d run=%b oe=%02h out=%02h",scenario,read_count,drive_count,run_count,run,oe,out);
    if(scenario==3 || scenario==5) begin
      if(scenario==3) begin payload[0]=0; payload[1]=0; cmd("denied_arm",8'h20,2); end
      else begin payload[0]=8'hc3; payload[1]=8'h3c; cmd("denied_start",8'h21,2); end
      snapshot("after_denial");
    end
    if(scenario==3 || scenario==5) begin
      if(fault_samples<1) $fatal(1,"missing FAULT samples");
      $display("FAULT_OBS samples=%0d first=%0d",fault_samples,first_fault_cycle);
    end
    recovering=1; cmd("recover",8'h02,0); snapshot("recovered");
    $finish;
  end
  initial begin #300000; $fatal(1,"bench deadline"); end
endmodule
