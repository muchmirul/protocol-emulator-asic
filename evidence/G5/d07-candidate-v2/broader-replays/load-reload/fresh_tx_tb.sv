`timescale 1ns/1ps
// One physical reset, two complete wire uploads. Same SPI image, disjoint TX sets.
module fresh_tx_tb;
`include "wire_helpers.svh"
  integer initial_cap,cap,epoch=0,commits=0,read_count=0,starts=0,writes=0,i;
  reg mon=0; reg [127:0] bits;
  function automatic [7:0] expected_byte(input integer j);
    expected_byte=epoch==0 ? frame[20][191-8*j -:8] : (8'h60+j[7:0]);
  endfunction
  task snapshot; integer j; begin
    saved(1);for(j=0;j<16;j=j+1) bits[8*j+:8]=result[j];
  end endtask
  always @(posedge clk) if(mon) begin
    if(`H.core_start===1) starts=starts+1;
    if(`H.core_iwe===1) writes=writes+1;
    if(`D.rx_commit_fire===1) begin
      if(commits>=cap || `D.rx_pending_addr!==commits[3:0] || `D.rx_pending_data!==expected_byte(commits))
        $fatal(1,"wrong RX commit epoch=%0d i=%0d addr=%h data=%h",epoch,commits,`D.rx_pending_addr,`D.rx_pending_data);
      commits=commits+1;
    end
    if(`D.rx_re===1) begin
      if(`D.rx_read_valid!==1 || `D.rx_addr!==read_count[3:0] || read_count>=cap) $fatal(1,"unauthorized read");
      read_count=read_count+1;
    end
  end
  task run_spi(input integer capacity); integer j; begin
    cap=capacity; writes=0;starts=0;commits=0;read_count=0;mon=1;
    for(j=2;j<=19;j=j+1) saved(j);
    payload[0]=16;payload[1]=cap;for(j=0;j<16;j=j+1) payload[2+j]=expected_byte(j);
    send_req(8'h20,18);response(8'h20,0,0);
    if({`H.armed,`C.armed,`H.image_valid,`C.fetch_unit.executable_valid}!==4'b1111) $fatal(1,"no grant");
    saved(21);@(posedge clk);#1;if(uo[6]!==1) $fatal(1,"no RUN");
    while(`H.state!==(cap==16?4'h6:4'h8)) @(negedge clk);
    snapshot();
    if(bits[19:0]!==(cap==16?20'h01016:20'h17088) || bits[27:20]!==0 || bits[59:44]!==256 ||
       bits[64:60]!==16 || bits[69:65]!==16 || bits[74:70]!==cap || bits[79:75]!==cap ||
       `C.fetch_unit.executable_valid!==(cap==16) || oe!==0 || commits!=cap || starts!=1 || writes!=256)
      $fatal(1,"terminal/counts mismatch epoch=%0d bits=%h commits=%0d starts=%0d writes=%0d",epoch,bits,commits,starts,writes);
    payload[0]=0;payload[1]=cap;send_req(8'h22,2);response(8'h22,cap,0);
    $write("epoch=%0d cap=%0d wire_RX=",epoch,cap);
    for(j=0;j<cap;j=j+1) begin
      if(result[j]!==expected_byte(j)) $fatal(1,"wrong wire byte epoch=%0d i=%0d got=%h want=%h",epoch,j,result[j],expected_byte(j));
      $write("%02h",result[j]);
    end
    $display(" reason=%02h writes=%0d starts=%0d RX_commits=%0d RAM_reads=%0d",bits[19:12],writes,starts,commits,read_count);
    if(read_count!=cap) $fatal(1,"wrong read strobes");mon=0;
  end endtask
  initial begin
    if(!$value$plusargs("CAP=%d",initial_cap) || (initial_cap!=15 && initial_cap!=16)) $fatal(1,"CAP=15 or 16");
    scenario=initial_cap;repeat(8) @(negedge clk);rst_n=1;repeat(5) @(negedge clk);
    snapshot();if(bits!==128'h1 || oe!==0) $fatal(1,"reset EMPTY");
    run_spi(initial_cap);
    send_req(2,0);response(2,0,0);snapshot();
    if(bits!==128'h1 || {`C.fetch_unit.executable_valid,`H.image_valid,`C.armed,`H.armed,
       `D.initialized_tx_count,`D.rx_capacity,`D.rx_count,`D.consumed,`C.fetch_unit.loaded_count,oe,uo[6]} !== '0)
      $fatal(1,"RECOVER not clean EMPTY");
    $display("RECOVER status=%032h core_counts_grants_and_OE=0 no further reset",bits);
    epoch=1;run_spi(16);
    $display("PASS fresh TX after RECOVER, prior cap=%0d",initial_cap);$finish;
  end
  initial begin #1500000;$fatal(1,"deadline");end
endmodule
