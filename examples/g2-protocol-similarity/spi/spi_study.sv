`timescale 1ns/1ps
// Reference fixture only: delays and event processes are NOT synthesizable hardware.
module spi_study;
  parameter integer MODE=0;
  parameter integer EXPECT_PEER=8'h3d;
  localparam integer CPOL=(MODE>>1)&1, CPHA=MODE&1;
  reg [7:0] controller_tx_source=8'ha6, peer_tx_source=8'h3d;
  reg controller_csn_drive=1, controller_sclk_drive=CPOL;
  reg controller_mosi_drive=0, controller_oe=0;
  reg peer_miso_drive=0, peer_miso_oe=0;
  wire csn_pin=controller_oe ? controller_csn_drive : 1'b1;
  wire sclk_pin=controller_oe ? controller_sclk_drive : CPOL;
  wire mosi_pin=controller_oe ? controller_mosi_drive : 1'b0;
  wire miso_pin=peer_miso_oe ? peer_miso_drive : 1'b0;
  wire controller_miso_observed=miso_pin;
  wire peer_mosi_observed=mosi_pin;
  wire controller_sclk_observed=sclk_pin, peer_sclk_observed=sclk_pin;
  wire controller_csn_observed=csn_pin, peer_csn_observed=csn_pin;
  reg [7:0] controller_rx_partial=0, controller_rx_complete=0;
  reg [7:0] peer_rx_partial=0, peer_rx_complete=0;
  integer controller_samples=0, peer_samples=0;
  reg controller_sample_strobe=0, peer_sample_strobe=0;
  reg controller_change_strobe=0, peer_change_strobe=0;
  reg controller_byte_done=0, peer_byte_done=0;
  reg physical_sample_strobe=0;
  integer bit_index;

  // Producer: finite timing scheduler, no receive-byte injection.
  initial begin
    $dumpfile("trace.vcd"); $dumpvars(0,spi_study);
    #200;
    controller_oe=1;
    if (CPHA==0) controller_mosi_drive=controller_tx_source[7];
    controller_csn_drive=0;
    #550;
    for (bit_index=7;bit_index>=0;bit_index=bit_index-1) begin
      controller_sclk_drive=!CPOL;
      if (CPHA==1) begin
        controller_change_strobe=1;
        controller_mosi_drive=controller_tx_source[bit_index];
      end
      #1; controller_change_strobe=0;
      #499;
      controller_sclk_drive=CPOL;
      if (CPHA==0 && bit_index>0) begin
        controller_change_strobe=1;
        controller_mosi_drive=controller_tx_source[bit_index-1];
      end
      #1; controller_change_strobe=0;
      if (bit_index>0) #499;
    end
    #549; controller_csn_drive=1;
    #100; controller_oe=0;
    #100; $display("FIXTURE_DONE mode=%0d controller_rx=%02h peer_rx=%02h",MODE,controller_rx_complete,peer_rx_complete);
    $finish;
  end

  // Causal peer preloads first bit only after seeing active CS (CPHA=0).
  always @(negedge peer_csn_observed) begin
    if (CPHA==0) begin
      #65; peer_miso_drive=peer_tx_source[7]; peer_miso_oe=1;
      peer_change_strobe=1; #1; peer_change_strobe=0;
    end
  end
  always @(posedge peer_csn_observed) begin
    #40; peer_miso_oe=0;
  end
  // Peer actions derive exclusively from observed pins and preloaded source.
  always @(peer_sclk_observed) begin
    if (!peer_csn_observed) begin
      if ((peer_sclk_observed!=CPOL && CPHA==0) || (peer_sclk_observed==CPOL && CPHA==1)) begin
        peer_sample_strobe=1;
        peer_rx_partial={peer_rx_partial[6:0],peer_mosi_observed};
        peer_samples=peer_samples+1;
        if (peer_samples==8) begin peer_rx_complete=peer_rx_partial; peer_byte_done=1; end
        #1; peer_sample_strobe=0;
      end else if (peer_samples<8) begin
        #65; peer_miso_drive=peer_tx_source[7-peer_samples]; peer_miso_oe=1;
        peer_change_strobe=1; #1; peer_change_strobe=0;
      end
    end
  end

  // Receive path is separate from scheduler. Capture is 75ns after physical
  // sample edge, strictly before next change edge. Checker proves valid window.
  always @(controller_sclk_observed) begin
    if (!controller_csn_observed && ((controller_sclk_observed!=CPOL && CPHA==0) || (controller_sclk_observed==CPOL && CPHA==1))) begin
      physical_sample_strobe=1;
      #1; physical_sample_strobe=0;
      #74; controller_sample_strobe=1;
      controller_rx_partial={controller_rx_partial[6:0],controller_miso_observed};
      controller_samples=controller_samples+1;
      if (controller_samples==8) begin controller_rx_complete=controller_rx_partial; controller_byte_done=1; end
      #1; controller_sample_strobe=0;
    end
  end

  spi_pin_checker #(.MODE(MODE),.EXPECT_PEER(EXPECT_PEER)) check(
    .csn(csn_pin),.sclk(sclk_pin),.mosi(mosi_pin),.miso(miso_pin),
    .controller_capture(controller_sample_strobe),.peer_capture(peer_sample_strobe),
    .controller_result(controller_rx_complete),.peer_result(peer_rx_complete),
    .peer_valid(peer_change_strobe),.peer_oe(peer_miso_oe));
endmodule

// Independent checker: expected bytes are not derived from producer source
// indexing/scheduled waveform. Clock, setup/hold and CS are measured from pins.
module spi_pin_checker #(parameter integer MODE=0, EXPECT_PEER=8'h3d)(
  input wire csn,sclk,mosi,miso,controller_capture,peer_capture,peer_valid,peer_oe,
  input wire [7:0] controller_result,peer_result);
  localparam integer CPOL=(MODE>>1)&1, CPHA=MODE&1;
  integer edges=0, samples=0, controller_count=0, peer_count=0;
  reg [7:0] observed_mosi=0, observed_miso=0;
  time cs_start=0, last_edge=0, last_sample=0, last_change=0;
  time lead_measured=0, last_valid=0, valid_origin=0;
  integer valid_events=0;
  time last_mosi=0,last_miso=0;
  time min_half=999999,max_half=0,min_setup=999999,min_hold=999999;
  time min_miso_age=999999,min_capture_to_change=999999;
  reg active=0, have_sample=0, capture_pending_window=0;
  time last_capture=0;
  time dt;

  always @(mosi) begin
    if (active && have_sample) begin
      dt=$time-last_sample;
      if (dt<100) $fatal(1,"MOSI hold <100ns: %0t",dt);
      if (dt<min_hold) min_hold=dt;
    end
    last_mosi=$time;
  end
  always @(miso) last_miso=$time;
  always @(negedge csn) begin
    active=1; cs_start=$time;
    if (sclk!==CPOL) $fatal(1,"clock not idle at CS assertion");
  end
  always @(sclk) begin
    if (active) begin
      edges=edges+1;
      if (edges==1) begin
        dt=$time-cs_start; lead_measured=dt;
        if (dt<500 || dt>600) $fatal(1,"CS lead out of bounds");
      end else begin
        dt=$time-last_edge;
        if (dt<450 || dt>550) $fatal(1,"half cycle out of bounds");
        if (dt<min_half) min_half=dt;
        if (dt>max_half) max_half=dt;
      end
      last_edge=$time;
      if ((sclk!=CPOL && CPHA==0)||(sclk==CPOL && CPHA==1)) begin
        samples=samples+1;
        if (samples>8) $fatal(1,"ninth sample");
        dt=$time-last_mosi;
        if (dt<100) $fatal(1,"MOSI setup <100ns");
        if (dt<min_setup) min_setup=dt;
        if (!peer_oe || valid_events!=samples) $fatal(1,"peer output not valid for this bit");
        if ($time-last_valid!= (samples==1 && CPHA==0 ? 485 : 435)) $fatal(1,"peer valid/sample window wrong");
        if (CPHA==0 && samples==1 && (last_valid!=cs_start+65 || $time-last_valid<100)) $fatal(1,"CPHA0 first MISO not preloaded");
        if (miso!==((EXPECT_PEER>>(8-samples))&1)) $fatal(1,"EXPECTED FAILURE or wrong peer data mode=%0d sample=%0d observed=%b",MODE,samples,miso);
        observed_mosi={observed_mosi[6:0],mosi};
        observed_miso={observed_miso[6:0],miso};
        last_sample=$time; have_sample=1;
      end else begin
        last_change=$time;
        if (capture_pending_window) begin
          dt=$time-last_capture;
          if (dt<=0) $fatal(1,"capture outside valid window");
          if (dt<min_capture_to_change) min_capture_to_change=dt;
          capture_pending_window=0;
        end
      end
    end
  end
  always @(posedge peer_valid) begin
    valid_origin=(CPHA==0 && valid_events==0) ? cs_start : last_change;
    if (!active || $time-valid_origin!=65) $fatal(1,"peer tVALID not65ns from causal event");
    valid_events=valid_events+1; last_valid=$time;
    $display("PEER_VALID mode=%0d origin_ns=%0d valid_ns=%0d MISO=%b",MODE,valid_origin,last_valid,miso);
  end
  always @(posedge peer_capture) begin
    peer_count=peer_count+1;
    if ($time!=last_sample) $fatal(1,"peer capture not on physical sample edge");
  end
  always @(posedge controller_capture) begin
    controller_count=controller_count+1;
    if ($time-last_sample!=75) $fatal(1,"controller capture offset !=75ns");
    if (last_change!=0 && $time-last_change<65) $fatal(1,"capture before peer valid allowance");
    if (!peer_oe || $time-last_valid<100) $fatal(1,"MISO capture before peer output-valid");
    if ($time-last_miso<100) $fatal(1,"MISO capture insufficient settled interval");
    if ($time-last_miso<min_miso_age) min_miso_age=$time-last_miso;
    if (miso!==observed_miso[0]) $fatal(1,"MISO changed between sample and capture");
    last_capture=$time; capture_pending_window=1;
    $display("CAPTURE mode=%0d physical_sample_ns=%0d capture_ns=%0d MOSI=%b MISO=%b",MODE,last_sample,$time,mosi,miso);
  end
  always @(posedge csn) begin
    if (active) begin
      dt=$time-last_edge;
      if (dt<500 || dt>600) $fatal(1,"CS lag out of bounds");
      if ($time-last_sample<100) $fatal(1,"MOSI final hold window too short");
      if (valid_events!=8) $fatal(1,"peer output-valid event count wrong");
      if (edges!=16 || samples!=8 || controller_count!=8 || peer_count!=8) $fatal(1,"edge/sample count mismatch");
      if (sclk!==CPOL) $fatal(1,"eighth trailing edge did not return CPOL");
      if (CPHA==1 && last_sample!=last_edge) $fatal(1,"CPHA1 final trailing sample missing");
      if (CPHA==0 && last_edge-last_sample!=500) $fatal(1,"CPHA0 eighth trailing return missing");
      if (observed_mosi!==8'ha6 || observed_miso!==EXPECT_PEER[7:0]) $fatal(1,"independent decoded bytes wrong");
      if (controller_result!==observed_miso || peer_result!==observed_mosi) $fatal(1,"receive data path mismatch");
      if (CPHA==1 && capture_pending_window && $time-last_capture<=0) $fatal(1,"final capture after CS");
      $display("PASS mode=%0d edges=%0d samples=%0d captures=%0d/%0d MOSI=%02h MISO=%02h lead_ns=%0d lag_ns=%0d half_min_ns=%0d half_max_ns=%0d MOSI_setup_min_ns=%0d MOSI_hold_min_ns=%0d MISO_age_at_capture_min_ns=%0d capture_to_next_change_min_ns=%0d",MODE,edges,samples,controller_count,peer_count,observed_mosi,observed_miso,lead_measured,dt,min_half,max_half,min_setup,min_hold,min_miso_age,min_capture_to_change);
      active=0;
    end
  end
endmodule
