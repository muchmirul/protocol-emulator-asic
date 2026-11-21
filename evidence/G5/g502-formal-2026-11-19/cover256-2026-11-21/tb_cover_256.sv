`timescale 1ns/1ps
// Shared stimulus and independent known-state checks for the 256-byte core.
module tb;
  reg clk = 0, clear_execution=0, stop=0, begin_load=0, image_we=0, seal=0,
      tx_we=0, arm=0, start=0, rx_re=0;
  reg [7:0] image_address=0, image_data=0, tx_data=0, initial_value=0, initial_oe=0,
            drive_allow=0, open_drain=0, observed_pins=0;
  reg [3:0] tx_address=0, rx_read_address=0;
  reg [4:0] arm_tx_count=0, arm_rx_capacity=0;
  reg [3:0] entry_row=7;
  wire [7:0] pin_value, pin_oe, reason, rx_read_data;
  wire [4:0] rx_count;
  wire running, done, fault, rx_read_valid, reject_now, fire;
  wire [4:0] consumed_tx;
  wire [20:0] run_ticks;
  wire [7:0] covers;
  wire [7:0] ref_rx_read_data;
  wire  ref_rx_read_valid;
  wire [7:0] ref_pin_value;
  wire [7:0] ref_pin_oe;
  wire  ref_running;
  wire  ref_done;
  wire  ref_fault;
  wire [7:0] ref_reason;
  wire [4:0] ref_rx_count;
  wire  ref_reject_now;
  wire  ref_fire;
  wire [4:0] ref_consumed_tx;
  wire [20:0] ref_run_ticks;
  g2_c128_ref #(.IMAGE_BYTES(256)) ref_core (
    .clk(clk), .clear_execution(clear_execution), .stop(stop),
    .begin_load(begin_load), .image_we(image_we),
    .image_address(image_address), .image_data(image_data),
    .seal(seal), .tx_we(tx_we), .tx_address(tx_address), .tx_data(tx_data),
    .arm(arm), .arm_tx_count(arm_tx_count), .arm_rx_capacity(arm_rx_capacity),
    .start(start), .entry_row(entry_row),
    .initial_value(initial_value), .initial_oe(initial_oe),
    .drive_allow(drive_allow), .open_drain(open_drain), .observed_pins(observed_pins),
    .rx_re(rx_re), .rx_read_address(rx_read_address),
    .rx_read_data(ref_rx_read_data), .rx_read_valid(ref_rx_read_valid),
    .pin_value(ref_pin_value), .pin_oe(ref_pin_oe),
    .running(ref_running), .done(ref_done), .fault(ref_fault), .reason(ref_reason),
    .consumed_tx(ref_consumed_tx), .rx_count(ref_rx_count), .run_ticks(ref_run_ticks),
    .reject_now(ref_reject_now), .fire(ref_fire)
  );
  g2_c128_fml diag (
    .clk(clk), .clear_execution(clear_execution), .stop(stop),
    .begin_load(begin_load), .image_we(image_we),
    .image_address(image_address), .image_data(image_data),
    .seal(seal), .tx_we(tx_we), .tx_address(tx_address), .tx_data(tx_data),
    .arm(arm), .arm_tx_count(arm_tx_count), .arm_rx_capacity(arm_rx_capacity),
    .start(start), .entry_row(entry_row),
    .initial_value(initial_value), .initial_oe(initial_oe),
    .drive_allow(drive_allow), .open_drain(open_drain), .observed_pins(observed_pins),
    .rx_re(rx_re), .rx_read_address(rx_read_address),
    .rx_read_data(rx_read_data), .rx_read_valid(rx_read_valid),
    .pin_value(pin_value), .pin_oe(pin_oe),
    .running(running), .done(done), .fault(fault), .reason(reason),
    .consumed_tx(consumed_tx), .rx_count(rx_count), .run_ticks(run_ticks),
    .reject_now(reject_now), .fire(fire),
    .cv_valid_o(covers[0]), .cv_bounds_o(covers[1]), .cv_oe_o(covers[2]), .cv_state_o(covers[3]), .cv_state2_o(covers[4]), .cv_state3_o(covers[5]), .cv_stop_o(covers[6]), .cv_watch_o(covers[7])
  );
  reg [7:0] image[0:255];
  reg [7:0] seen=0;
  reg record=0;
  integer edge_count=0;
  integer scenario=0;
  task compare_outputs;
  begin
    if ((^{pin_value,pin_oe,running,done,fault,reason,consumed_tx,rx_count,run_ticks,reject_now,fire,rx_read_valid}) === 1'bx)
      $fatal(1,"unknown defined observation at edge %0d: %h %h %b%b%b %h %h %h %h %b%b%b",
             edge_count,pin_value,pin_oe,running,done,fault,reason,consumed_tx,rx_count,run_ticks,reject_now,fire,rx_read_valid);
    if({pin_value,pin_oe,running,done,fault,reason,consumed_tx,rx_count,run_ticks,reject_now,fire,rx_read_valid} !==
       {ref_pin_value,ref_pin_oe,ref_running,ref_done,ref_fault,ref_reason,ref_consumed_tx,ref_rx_count,ref_run_ticks,ref_reject_now,ref_fire,ref_rx_read_valid})
      $fatal(1,"observable mismatch at edge %0d",edge_count);
    if(rx_read_valid === 1'b1 && ($isunknown(rx_read_data) || rx_read_data !== ref_rx_read_data))
      $fatal(1,"valid RX data mismatch at edge %0d",edge_count);
  end endtask
  task observe(input string phase);
    integer j;
    begin
      if(record) begin
        compare_outputs();
        if($isunknown(covers)) $fatal(1,"undefined cover outputs");
        // Command predicates must be true before an edge that samples the command.
        for(j=0;j<8;j=j+1) if(covers[j] && !seen[j] &&
                              ((j==0 || j==5 || j==6) ? phase=="pre" : phase=="post")) begin
          seen[j]=1;
          $display("COVER id=%0d scenario=%0d edge=%0d phase=%s ticks=%0d run=%b reason=%h",
                   j,scenario,edge_count,phase,run_ticks,running,reason);
        end
      end
    end
  endtask
  task tick;
    begin
      #1; observe("pre");
      @(posedge clk); edge_count=edge_count+1; #1; observe("post");
      @(negedge clk);
    end
  endtask
  task load_and_start;
    integer i;
    begin
      record=0; clear_execution=1; observed_pins=0; tick(); clear_execution=0; record=1;
      begin_load=1; tick(); begin_load=0;
      for(i=0;i<256;i=i+1) begin
        image_we=1; image_address=i; image_data=image[i]; tick();
      end
      image_we=0;
      if(diag.loaded_count !== 9'd256) $fatal(1,"did not load all 256 bytes");
      tx_we=1; tx_data=8'h00; tick(); tx_we=0;
      seal=1; tick(); seal=0;
      arm=1; arm_tx_count=1; arm_rx_capacity=1; tick(); arm=0;
      start=1; tick(); start=0;
      if(running!==1 || done!==0 || fault!==0 || pin_oe!==8'h02 || pin_value[1]!==0)
        $fatal(1,"did not START with active open-drain LOW");
    end
  endtask
  string path;
  integer count;
  initial begin
    if(!$value$plusargs("IMAGE=%s",path)) $fatal(1,"IMAGE required");
    $readmemh(path,image);
    // Pin 1 is open drain; input pin 0 separately gates the WAIT.
    initial_oe=2; drive_allow=2; open_drain=2;
    @(negedge clk);
    load_and_start();
    for(count=0;count<1100 && running;count=count+1) tick();
    if(!running || run_ticks!==21'd1100 || consumed_tx!==5'd1 || rx_count!==5'd1)
      $fatal(1,"did not reach long RUN and byte milestones");
    observed_pins=1;
    for(count=0;count<100 && running;count=count+1) tick();
    if(running || !done || fault || reason!==8'h01 || pin_oe!==0 || diag.pc!==8'hf0)
      $fatal(1,"did not end at row 15");
    rx_re=1; tick();
    if(rx_read_valid!==1 || rx_read_data!==8'hff) $fatal(1,"unexpected RX prefix");
    rx_re=0;
    $display("NORMAL load=256 row=15 reason=%h ticks=%0d rx=%h",reason,run_ticks,rx_read_data);

    scenario=1; load_and_start();
    stop=1; tick(); stop=0;
    if(running || done || fault || reason!==8'h03 || pin_oe!==0) $fatal(1,"STOP did not abort");
    $display("STOP reason=%h oe=%h",reason,pin_oe);

    scenario=2; load_and_start();
    begin_load=1; tick(); begin_load=0;
    if(running || done || !fault || reason!==8'h13 || pin_oe!==0) $fatal(1,"running host conflict did not fault");
    $display("REJECT reason=%h oe=%h",reason,pin_oe);
    if(seen!==8'hff) $fatal(1,"missing covers: %h",seen);
    $display("PASS cover bitmap=%h, sampled reference outputs match",seen);
    $finish;
  end
  always #25 clk=~clk;
endmodule
