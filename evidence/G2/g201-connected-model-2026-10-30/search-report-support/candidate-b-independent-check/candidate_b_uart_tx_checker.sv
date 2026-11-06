`timescale 1ns/1ps
module candidate_b_uart_tx_checker;
    localparam real T0=1000000000.0/115200.0;
    localparam real TMIN=1000000000.0/(115200.0*1.005);
    localparam real TMAX=1000000000.0/(115200.0*0.995);
    localparam real PHASE_BOUND=0.04*T0;
    reg clk=0;always #25 clk=~clk;
    reg clear_execution=0,stop=0,begin_load=0,image_we=0,seal=0,tx_we=0,arm=0,start=0;
    reg [7:0] image_address=0,image_data=0,tx_data=0;
    reg [3:0] tx_address=0;
    wire [7:0] pin_value,pin_oe,reason;
    wire running,done,fault;
    wire [4:0] consumed_tx,rx_count;
    wire tx_pin=pin_oe[0] ? pin_value[0] : 1'b1;
    g2_b64 #(.IMAGE_BYTES(256)) dut(
      .clk(clk),.clear_execution(clear_execution),.stop(stop),.begin_load(begin_load),
      .image_we(image_we),.image_address(image_address),.image_data(image_data),.seal(seal),
      .tx_we(tx_we),.tx_address(tx_address),.tx_data(tx_data),.arm(arm),.arm_tx_count(5'd1),
      .arm_rx_capacity(5'd0),.start(start),.entry_row(5'd0),.initial_value(8'h01),
      .initial_oe(8'h01),.drive_allow(8'h01),.open_drain(8'h00),.observed_pins(8'hff),
      .rx_read_address(4'd0),.pin_value(pin_value),.pin_oe(pin_oe),.running(running),
      .done(done),.fault(fault),.reason(reason),.consumed_tx(consumed_tx),.rx_count(rx_count)
    );
    reg [7:0] image[0:255],transmit=8'ha6,decoded=0;
    reg [9:0] frame;
    reg [9:0] boundaries_seen=0;
    reg monitor_enabled=0,frame_started=0,decode_done=0;
    string image_file,vcd_file,negative,phase="loading";
    integer image_length=0,i,cycles=0,checks=0,ordinal,transition_count=0;
    real start_time,elapsed,last_transition=0,done_time,inferred_period=0;
    integer last_ordinal=0;
    task automatic check(input reg condition,input string property_name);
      begin
        checks=checks+1;
        if(condition!==1'b1)begin
          $display("FAIL UART phase=%s property=%s ns=%0.3f tx=%02h decoded=%02h running=%b done=%b fault=%b reason=%02h",
                   phase,property_name,$realtime,transmit,decoded,running,done,fault,reason);
          $fatal(1,"independent candidate-B UART TX failure");
        end
      end
    endtask
    always @(negedge clk)if(monitor_enabled)begin
      if(!running)begin
        check(pin_oe===0,"outside_RUN_OE_release");
        check(pin_value===0,"outside_RUN_value_zero");
      end
      check((pin_oe&8'hfe)===0,"only_TX_pin_driven");
    end
    always @(tx_pin)begin
      #0.001;
      if(monitor_enabled)begin
        if(!frame_started && tx_pin==0)begin
          frame_started=1;start_time=$realtime;phase="wire_8N1";
          check(running,"start_only_in_RUN");
        end else if(frame_started)begin
          elapsed=$realtime-start_time;
          ordinal=$rtoi(elapsed/T0+0.5);
          check(ordinal>=1 && ordinal<=9,"transition_on_one_of_nine_boundaries");
          check(!boundaries_seen[ordinal],"no_duplicate_boundary_transition");
          check(frame[ordinal]!==frame[ordinal-1],"transition_expected_by_byte_and_8N1");
          check(tx_pin===frame[ordinal],"correct_transition_level");
          check(elapsed>=ordinal*TMIN-PHASE_BOUND && elapsed<=ordinal*TMAX+PHASE_BOUND,
                "TX_baud_and_bounded_phase_envelope");
          boundaries_seen[ordinal]=1;transition_count=transition_count+1;
          last_transition=elapsed;last_ordinal=ordinal;
        end
      end
    end
    initial begin
      wait(frame_started);
      #(T0/2.0);check(tx_pin===0,"start_midpoint_low");
      for(integer bit_number=0;bit_number<8;bit_number=bit_number+1)begin
        #(T0);decoded[bit_number]=tx_pin;
      end
      #(T0);check(tx_pin===1,"stop_midpoint_high");
      check(decoded===transmit,"independent_LSB_first_TX_decode");
      for(integer n=1;n<=9;n=n+1)
        check(boundaries_seen[n]===(frame[n]!==frame[n-1]),"all_expected_transitions_observed");
      decode_done=1;
    end
    task automatic edge_command;
      begin @(posedge clk);#1;check(!fault,"no_loader_or_execution_fault");@(negedge clk);end
    endtask
    initial begin
      if(!$value$plusargs("image=%s",image_file))$fatal(1,"missing image");
      if(!$value$plusargs("length=%d",image_length))$fatal(1,"missing length");
      if($value$plusargs("tx=%h",transmit))begin end
      if($value$plusargs("negative=%s",negative))begin end
      if($value$plusargs("vcd=%s",vcd_file))begin $dumpfile(vcd_file);$dumpvars(0,candidate_b_uart_tx_checker);end
      frame={1'b1,transmit,1'b0};
      check(image_length>0 && image_length<=256 && image_length%8==0,"image_length");
      $readmemh(image_file,image,0,image_length-1);
      @(negedge clk);clear_execution=1;edge_command();clear_execution=0;monitor_enabled=1;
      begin_load=1;edge_command();begin_load=0;
      for(i=0;i<image_length;i=i+1)begin image_we=1;image_address=i;image_data=image[i];edge_command();end
      image_we=0;seal=1;edge_command();seal=0;
      tx_we=1;tx_address=0;tx_data=transmit;edge_command();tx_we=0;
      arm=1;edge_command();arm=0;start=1;edge_command();start=0;
      while(!done && !fault && cycles<40000)begin edge_command();cycles=cycles+1;end
      done_time=$realtime;
      check(!fault && done,"bounded_successful_completion");
      check(frame_started && decode_done,"complete_frame_before_DONE");
      check(done_time-start_time>=10*TMIN-PHASE_BOUND,"not_before_minimum_stop_end");
      check(done_time-start_time<=1500000,"TX_pin_complete_deadline_1p5ms");
      check(consumed_tx==1 && rx_count==0,"one_TX_only");
      check(pin_oe===0,"terminal_output_release");
      if(last_ordinal>0)inferred_period=last_transition/last_ordinal;
      if(negative=="wrong_tx")begin phase="negative_wrong_TX";check(decoded===(transmit^8'h01),"intentionally_wrong_TX_byte");end
      $display("PASS candidate_b_uart_tx tx=%02h decoded=%02h checks=%0d transitions=%0d inferred_period_ns=%0.3f completion_ns=%0.3f",transmit,decoded,checks,transition_count,inferred_period,done_time-start_time);
      $finish;
    end
endmodule
