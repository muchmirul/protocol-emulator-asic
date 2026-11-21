`timescale 1ns/1ps
module tb_fetch_span;
  reg clk=0, clear_control=0, execution_active=0, begin_load=0, write_enable=0;
  reg seal=0, fetch_request=0, consume_record=0, cancel=0;
  reg [7:0] write_address=0, write_data=0, fetch_address=0;
  wire request_ready, reject_now, fetch_accepted, consume_accepted, error;
  wire record_valid, executable_valid, loading, busy, response_valid, read_issued, assemble_event;
  wire [127:0] record_data;
  wire [8:0] loaded_count;
  wire [4:0] issued_count, assembled_count;
  wire [3:0] response_lane, assemble_lane;
  wire [7:0] read_address;
  g2_record_fetch #(.STORE_BYTES(256),.RECORD_BYTES(16)) dut(.*);
  always #25 clk=~clk;
  task step;
    @(posedge clk); #1;
  endtask
  function [7:0] payload(input integer index);
    payload=8'(37*index+11);
  endfunction
  task load(input integer extent);
    @(negedge clk); clear_control=1; execution_active=0;
    step();
    @(negedge clk); clear_control=0; begin_load=1;
    step();
    @(negedge clk); begin_load=0; write_enable=1;
    for(integer j=0;j<extent;j=j+1) begin
      write_address=8'(j); write_data=payload(j);
      step();
      if (error!==0 || loaded_count!==9'(j+1) || loading!==1) $fatal(1,"ordered load failed");
      @(negedge clk);
    end
    write_enable=0; seal=1;
    step();
    if ({loading,executable_valid,error}!==3'b010 || loaded_count!==9'(extent))
      $fatal(1,"seal or extent wrong");
    @(negedge clk); seal=0; execution_active=1;
  endtask
  task exercise(input integer extent, base);
    integer j;
    reg accepted;
    @(negedge clk); fetch_address=8'(base); fetch_request=1;
    #1;
    if ((^{request_ready,reject_now})===1'bx || request_ready===reject_now)
      $fatal(1,"unknown or inconsistent pre-edge decision");
    $display("PRE %0d %0d %b %b",extent,base,request_ready,reject_now);
    accepted=request_ready;
    step();
    if ({fetch_accepted,error,busy,read_issued,assemble_event,record_valid,response_valid}
          !== {accepted,!accepted,accepted,4'b0000} || issued_count!==0 || assembled_count!==0)
      $fatal(1,"capture edge mismatch");
    $display("ACCEPT %0d %0d %b %b",extent,base,fetch_accepted,error);
    @(negedge clk); fetch_request=0;
    for(j=1;j<=17;j=j+1) begin
      step();
      if ({fetch_accepted,consume_accepted,error}!==0) $fatal(1,"unexpected fetch control pulse");
      if (accepted) begin
        if ({busy,read_issued,assemble_event,record_valid,response_valid}
            !== {(j<=16),(j<=16),(j>=2),(j==17),(j<=16)}) $fatal(1,"pipeline calendar");
        if (issued_count!==5'((j<=16)?j:16) || assembled_count!==5'(j-1)) $fatal(1,"pipeline counts");
        if (read_issued && (read_address!==8'(base+j-1) || response_lane!==4'(j-1))) $fatal(1,"read tag");
        if (assemble_event && assemble_lane!==4'(j-2)) $fatal(1,"assemble tag");
      end else if ({busy,read_issued,assemble_event,record_valid,response_valid,issued_count,assembled_count}!==0)
        $fatal(1,"work accepted after veto");
      if (read_issued) $display("READ %0d %0d %0d %0d",extent,base,j,read_address);
      if (assemble_event) $display("ASSEMBLE %0d %0d %0d %0d",extent,base,j,assemble_lane);
    end
    if (accepted) begin
      if (base+16<=extent)
        for(j=0;j<16;j=j+1)
          if (record_data[8*j+:8]!==payload(base+j)) $fatal(1,"valid lane data");
      $display("HELD %0d %0d %032h",extent,base,record_data);
      @(negedge clk); consume_record=1;
      step();
      if ({consume_accepted,record_valid,busy,read_issued,assemble_event,error}!==6'b100000)
        $fatal(1,"consume failed or read wrapped");
      $display("CONSUME %0d %0d 18",extent,base);
      @(negedge clk); consume_record=0;
    end
    step();
    if ({record_valid,busy,read_issued,assemble_event,error,consume_accepted}!==0)
      $fatal(1,"unexpected tail work");
  endtask
  initial begin
    load(240);
    exercise(240,224);
    exercise(240,240);
    load(256);
    exercise(256,240);
    $display("END all three observations complete");
    $finish;
  end
endmodule
