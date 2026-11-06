`timescale 1ns/1ps
// Event-driven protocol reference. #delays and tasks are NOT synthesizable scheduling proof.
module i2c_study;
  parameter integer FAST=1, STRETCH=0, STUCK=0;
  localparam integer LOW_NS=FAST ? 1600:5400, HIGH_NS=FAST ? 1000:4900;
  localparam integer START_NS=FAST ? 750:4200, RESTART_NS=FAST ? 750:4900;
  localparam integer STOP_NS=FAST ? 750:4200, BUF_NS=FAST ? 1500:4900;
  localparam integer WAIT_NS=1100000; // ns, reference equivalent of nominal 1.1ms; not hardware ticks
  tri1 scl_pin, sda_pin;
  reg c_scl_low=0, c_sda_low=0, t_scl_low=0, t_sda_low=0;
  wire c_scl_oe=c_scl_low, c_sda_oe=c_sda_low;
  wire t_scl_oe=t_scl_low, t_sda_oe=t_sda_low;
  wire c_scl_data=1'b0, c_sda_data=1'b0, t_scl_data=1'b0, t_sda_data=1'b0;
  assign scl_pin=c_scl_oe ? c_scl_data:1'bz;
  assign scl_pin=t_scl_oe ? t_scl_data:1'bz;
  assign sda_pin=c_sda_oe ? c_sda_data:1'bz;
  assign sda_pin=t_sda_oe ? t_sda_data:1'bz;
  wire c_scl_observed=scl_pin, c_sda_observed=sda_pin;
  wire t_scl_observed=scl_pin, t_sda_observed=sda_pin;
  reg [7:0] controller_tx_byte=0, controller_rx_byte=0, target_rx_byte=0;
  reg [7:0] target_tx_byte=8'h3c;
  reg controller_rx_sample=0, controller_ack_sample=1, target_nack_sample=0;
  reg controller_waiting_high=0, timeout_fault=0, done=0, stretch_active=0;
  integer controller_bit=0, target_bit=0, target_byte_count=0, edge_count=0;
  integer start_count=0, stop_count=0, high_count=0, low_count=0, ordinary_periods=0;
  integer ack_high_count=0, ack_low_count=0, waited_high_count=0;
  time total_wait_ns=0;
  reg started=0, last_scl=1, last_sda=1, clock_train=0;
  time release_time=0, observed_high_time=0, rise_time=0, fall_time=0, last_rise=0;
  time data_change_time=0, last_stop=0, last_start=0;
  time min_low=64'hffffffffffffffff, min_high=64'hffffffffffffffff;
  time min_period=64'hffffffffffffffff, max_ordinary_period=0;
  reg have_fall=0, have_rise=0, have_data=0, awaiting_first_fall=0;
  integer phase=0; // 1=start,2=write address,3=write data,4=restart,5=read address,6=read,7=stop,8=fault

  task high_wait;
    begin
      release_time=$time; controller_waiting_high=1;
      fork : bounded_wait
        begin wait(c_scl_observed===1'b1); end
        begin #(WAIT_NS); if(c_scl_observed!==1'b1) timeout_fault=1; end
      join_any
      disable bounded_wait;
      controller_waiting_high=0; observed_high_time=$time;
      if($time>release_time) waited_high_count=waited_high_count+1;
      total_wait_ns=total_wait_ns+$time-release_time;
      if(timeout_fault) begin
        c_scl_low=0; c_sda_low=0; phase=8;
        $display("EXPECTED_TIMEOUT release_ns=%0t timeout_ns=%0t own_outputs_released=1",release_time,$time);
        if(!STUCK) $fatal(1,"unexpected wait timeout");
      end else $display("SCL_RELEASE_OBSERVE release_ns=%0t high_ns=%0t waited_ns=%0t",release_time,$time,$time-release_time);
    end
  endtask
  task automatic pulse(input bit low_data, output bit sample);
    begin
      wait(c_scl_observed===1'b0); // allow actual resolved fall before data scheduling
      #200; c_sda_low=low_data;
      #(LOW_NS-200); c_scl_low=0; high_wait();
      if(!timeout_fault) begin
        #(HIGH_NS/2); sample=c_sda_observed; controller_rx_sample=sample;
        #(HIGH_NS-HIGH_NS/2); c_scl_low=1;
      end
    end
  endtask
  task automatic send_byte(input [7:0] value);
    reg sample;
    begin
      controller_tx_byte=value;
      for(controller_bit=7;controller_bit>=0;controller_bit=controller_bit-1) pulse(!value[controller_bit],sample);
      pulse(0,sample); controller_ack_sample=sample;
      if(sample!==0) $fatal(1,"expected ACK byte=%h",value);
      $display("CONTROLLER_SENT byte=%h ack=%b",value,sample);
    end
  endtask
  task automatic receive_byte;
    reg sample;
    begin
      controller_rx_byte=0;
      for(controller_bit=7;controller_bit>=0;controller_bit=controller_bit-1) begin
        pulse(0,sample); controller_rx_byte[controller_bit]=sample;
      end
      pulse(0,sample); // final byte: leave SDA released for NACK
      if(sample!==1) $fatal(1,"last read must NACK");
      if(controller_rx_byte!==8'h3c) $fatal(1,"wrong controller byte %h",controller_rx_byte);
      $display("CONTROLLER_RECEIVED byte=%h final_nack=%b",controller_rx_byte,sample);
    end
  endtask

  // Causal target receives only observed START/clock/data. No controller-state reads.
  task automatic target_receive_ack;
    begin
      target_rx_byte=0;
      for(target_bit=7;target_bit>=0;target_bit=target_bit-1) begin
        @(posedge t_scl_observed); target_rx_byte[target_bit]=t_sda_observed;
      end
      target_byte_count=target_byte_count+1;
      case(target_byte_count)
        1: if(target_rx_byte!==8'ha4) $fatal(1,"address W mismatch");
        2: if(target_rx_byte!==8'ha6) $fatal(1,"write data mismatch");
        3: if(target_rx_byte!==8'ha5) $fatal(1,"address R mismatch");
        default: $fatal(1,"extra target byte");
      endcase
      $display("TARGET_RECEIVED index=%0d byte=%h",target_byte_count,target_rx_byte);
      @(negedge t_scl_observed); #200; t_sda_low=1;
      @(posedge t_scl_observed); ack_high_count=ack_high_count+1;
      if(t_sda_observed!==0) $fatal(1,"ACK high not low");
      @(negedge t_scl_observed); ack_low_count=ack_low_count+1;
      #200; t_sda_low=0;
    end
  endtask
  initial begin : target_process
    if(!STUCK) begin
      @(negedge t_sda_observed); if(t_scl_observed!==1) $fatal(1,"target expected START");
      target_receive_ack(); target_receive_ack();
      // Wait for actual repeated START, not an injected target command.
      begin : seek_restart
        forever begin @(negedge t_sda_observed); if(t_scl_observed===1) disable seek_restart; end
      end
      target_receive_ack();
      for(target_bit=7;target_bit>=0;target_bit=target_bit-1) begin
        t_sda_low=!target_tx_byte[target_bit];
        @(posedge t_scl_observed);
        @(negedge t_scl_observed); #200;
      end
      t_sda_low=0;
      @(posedge t_scl_observed); target_nack_sample=t_sda_observed;
      if(target_nack_sample!==1) $fatal(1,"target did not observe final NACK");
      @(negedge t_scl_observed);
    end
  end
  initial begin : target_stretch
    if(STUCK) begin #100; t_scl_low=1; end
    else if(STRETCH) begin
      repeat(3) @(negedge t_scl_observed);
      #100; t_scl_low=1; stretch_active=1;
      #(LOW_NS+900); t_scl_low=0; stretch_active=0;
      $display("TARGET_STRETCH_RELEASE ns=%0t",$time);
    end
  end

  // Independent passive wire checker: timing thresholds are contract constants,
  // not derived from controller delay durations. Delta settle before inspection.
  always @(scl_pin or sda_pin) begin
    #0;
    if(scl_pin!==0 && scl_pin!==1) $fatal(1,"SCL nonbinary");
    if(sda_pin!==0 && sda_pin!==1) $fatal(1,"SDA nonbinary");
    if(started) begin
      if(last_scl===1 && scl_pin===0) begin
        if(have_rise && clock_train) begin
          if($time-rise_time < (FAST ? 750:4200)) $fatal(1,"wire high too short");
          if($time-rise_time<min_high) min_high=$time-rise_time;
          high_count=high_count+1;
        end
        if(awaiting_first_fall) begin
          if($time-last_start < (FAST ? 750:4200)) $fatal(1,"START hold too short");
          awaiting_first_fall=0;
        end
        fall_time=$time; have_fall=1;
      end
      if(last_scl===0 && scl_pin===1) begin
        if(have_fall && clock_train) begin
          if($time-fall_time < (FAST ? 1400:4900)) $fatal(1,"wire low too short");
          if($time-fall_time<min_low) min_low=$time-fall_time;
          low_count=low_count+1;
          if(have_data && $time-data_change_time < (FAST ? 200:300)) $fatal(1,"SDA setup too short");
          if(have_rise && phase!=4 && phase!=7) begin
            if($time-last_rise < (FAST ? 2500:10000)) $fatal(1,"rate exceeds ceiling");
            if($time-last_rise <= (FAST ? 2631:10526)) begin
              ordinary_periods=ordinary_periods+1;
              if($time-last_rise<min_period) min_period=$time-last_rise;
              if($time-last_rise>max_ordinary_period) max_ordinary_period=$time-last_rise;
            end else if(!STRETCH || $time-last_rise != (FAST ? 3600:11300)) $fatal(1,"unexpected slow ordinary period %0t",$time-last_rise);
          end
        end
        rise_time=$time; last_rise=$time; have_rise=1;
      end
      if(last_sda!==sda_pin) begin
        if(scl_pin===1 && last_scl===1) begin
          if(sda_pin===0) begin
            if(start_count>0 && $time-rise_time < (FAST ? 750:4900)) $fatal(1,"restart setup too short");
            if(start_count==0 && $time < (FAST ? 1500:4900)) $fatal(1,"initial bus free too short");
            start_count=start_count+1; last_start=$time; awaiting_first_fall=1;
          end else begin
            if($time-rise_time < (FAST ? 750:4200)) $fatal(1,"STOP setup too short");
            stop_count=stop_count+1; last_stop=$time;
          end
        end else begin
          if(scl_pin!==0) $fatal(1,"SDA changed at SCL edge");
          if($time-fall_time > (FAST ? 800:3000)) $fatal(1,"data valid delay too long");
          data_change_time=$time; have_data=1;
        end
      end
    end
    last_scl=scl_pin; last_sda=sda_pin;
  end

  initial begin : controller_process
    $timeformat(-9,0,"",0); // display times in ns; VCD resolution remains 1ps
    $dumpfile("trace.vcd"); $dumpvars(0,i2c_study);
    #1; started=1;
    #(BUF_NS);
    if(STUCK) begin
      high_wait();
      if(!timeout_fault || c_scl_oe || c_sda_oe) $fatal(1,"stuck fault release failed");
      done=1; $display("PASS expected stuck-low timeout_ns=%0d",WAIT_NS); #1; $finish;
    end
    phase=1; c_sda_low=1; #(START_NS); c_scl_low=1; clock_train=1;
    phase=2; send_byte(8'ha4); phase=3; send_byte(8'ha6);
    phase=4; #200; c_sda_low=0; #(LOW_NS-200); c_scl_low=0; high_wait();
    #(RESTART_NS); c_sda_low=1; #(START_NS); c_scl_low=1;
    // Reset period bookkeeping across repeated START, not ordinary pulse checking.
    have_rise=0;
    phase=5; send_byte(8'ha5); phase=6; receive_byte();
    phase=7; #200; c_sda_low=1; #(LOW_NS-200); c_scl_low=0; high_wait();
    #(STOP_NS); c_sda_low=0; clock_train=0;
    #(BUF_NS);
    if(start_count!=2 || stop_count!=1 || target_byte_count!=3 || ack_high_count!=3 || ack_low_count!=3 || target_nack_sample!=1) $fatal(1,"transaction count mismatch");
    if($time-last_stop < (FAST ? 1500:4900)) $fatal(1,"final bus free short");
    if(scl_pin!==1 || sda_pin!==1) $fatal(1,"not bus free");
    if(ordinary_periods<25) $fatal(1,"insufficient period measurements");
    if(STRETCH && (waited_high_count!=1 || total_wait_ns!=1000)) $fatal(1,"stretch not actually observed");
    if(!STRETCH && total_wait_ns!=0) $fatal(1,"unexpected observed wait");
    $display("WAIT_MEASURE count=%0d total_ns=%0d",waited_high_count,total_wait_ns);
    done=1;
    $display("PASS FAST=%0d STRETCH=%0d starts=%0d stops=%0d ACK_high_low=%0d/%0d RX=%h ordinary_periods=%0d min_low_ns=%0d min_high_ns=%0d period_min_max_ns=%0d/%0d",FAST,STRETCH,start_count,stop_count,ack_high_count,ack_low_count,controller_rx_byte,ordinary_periods,min_low,min_high,min_period,max_ordinary_period);
    #1; $finish;
  end
  initial begin #2000000; $fatal(1,"global fixture deadline 2ms"); end
endmodule
