`timescale 1ns/1ps
// CRC-checked pad-only requests; all hierarchical references are observations.
module strict_image_tb;
`include "wire_helpers.svh"
`define F dut.dut.core.fetch_unit
  integer length,entry,i,j,reads=0,fetches=0,runs=0,samples=0;
  reg [7:0] want;
  reg guard=0, track=0;
  reg [7:0] image[0:255]; reg [127:0] row, status_bits;
  reg [15:0] icrc=16'hffff;
  task snapshot; integer b; begin
    saved(1); for(b=0;b<16;b=b+1) status_bits[b*8+:8]=result[b];
  end endtask
  // No loader action may be scheduled, even if the stale/unknown memory
  // contents would hide a write. These are the controls for both write paths.
  wire shadow_we=(`H.a_op==4'h2) && !`H.action_done && (`H.a_i<`H.a_len);
  always @(posedge clk) begin
    if(guard) begin
      samples=samples+1;
      if({shadow_we,`H.a_op,`H.core_begin,`H.core_iwe,`H.core_seal,`H.core_txwe,
          `H.core_arm,`H.core_start,`H.core_rxre,`H.core_clear,`F.loading,`F.executable_valid,
          `H.image_valid,`H.armed,`C.armed,`C.running,uo[6],`C.read_issued,`C.fetch_accepted,
          `C.fire,`C.pin_fire,`C.rx_commit_fire,oe} !== '0) $fatal(1,"BEGIN rejection had effects");
      if(`H.state!==4'h1 || `H.img_crc!==16'hffff ||
         {`H.declared_len,`H.entry_offset,`H.crc_stored,`H.accepted,`F.loaded_count,
          `H.m_allow,`H.m_od,`H.m_oe,`H.m_val,`H.armed_tx,`H.armed_rx,`H.core_tx_count,
          `H.load_invalid,`H.reason} !== '0) $fatal(1,"BEGIN rejection changed metadata");
    end
    if(track) begin
      if(oe!==0 || `C.pin_fire!==0) $fatal(1,"unexpected GPIO activity");
      if(uo[6]===1) runs=runs+1;
      if(`C.read_issued===1) begin
        if(reads>=16 || `C.read_address!==(entry+reads)) $fatal(1,"unexpected RAM byte read");
        reads=reads+1;
      end
      if(`C.fetch_accepted===1) begin
        if(`C.pc!==entry) $fatal(1,"wrong fetch pc");
        fetches=fetches+1;
      end
    end
  end
  initial begin
    if(!$value$plusargs("CASE=%d",scenario)) $fatal(1,"need CASE");
    case(scenario)
      0:begin length=0;entry=0;want=5;end
      1:begin length=17;entry=0;want=5;end
      2:begin length=17;entry=16;want=5;end
      3:begin length=257;entry=0;want=5;end
      4:begin length=32;entry=32;want=9;end
      5:begin length=32;entry=15;want=9;end
      6:begin length=16;entry=0;want=0;end
      7:begin length=32;entry=16;want=0;end
      8:begin length=256;entry=240;want=0;end
      default:$fatal(1,"unknown CASE");
    endcase
    repeat(8) @(negedge clk); rst_n=1; repeat(5) @(negedge clk);
    snapshot(); if(status_bits!==128'h1 || oe!==0) $fatal(1,"not clean EMPTY");
    if(want==0) begin
      // Same final-row END(1) and decoy END(2) encoding as v2/address-bounds.
      for(i=0;i<length;i=i+16) begin
        row=128'd0;row[123:120]=i/16;row[119:116]=i/16;
        row[115:111]=5'h15;row[109:90]=i==entry?20'd1:20'd2;
        for(j=0;j<16;j=j+1) begin image[i+j]=row[j*8+:8]; icrc=crcbyte(icrc,image[i+j]); end
      end
    end
    payload[0]=8'h28;payload[1]=8'hc1;payload[2]=1;payload[3]=length[7:0];payload[4]=length[15:8];
    payload[5]=entry[7:0];payload[6]=entry[15:8];payload[7]=icrc[7:0];payload[8]=icrc[15:8];
    payload[9]=1;payload[10]=0;payload[11]=0;payload[12]=0;
    guard=(want!=0);send_req(8'h10,13);response(8'h10,0,want);
    if(want!=0) begin
      snapshot(); if(status_bits!=={100'b0,want,8'b0,8'h04,4'h1} || samples<1)
        $fatal(1,"wrong wire rejection STATUS %h",status_bits);
      $display("PASS BEGIN len=%0d entry=%0d immediate=%02h state=EMPTY reason=00 sticky=%02h guarded_edges=%0d no load/write/seal/fetch/OE",length,entry,want,status_bits[27:20],samples);
    end else begin
      for(i=0;i<length;i=i+16) begin
        payload[0]=i[7:0];payload[1]=i[15:8];for(j=0;j<16;j=j+1) payload[j+2]=image[i+j];
        send_req(8'h11,18);response(8'h11,0,0);
      end
      saved(19);payload[0]=0;payload[1]=0;send_req(8'h20,2);response(8'h20,0,0);
      if({`H.armed,`C.armed,`H.image_valid,`F.executable_valid}!==4'b1111) $fatal(1,"no arm/grant");
      track=1;saved(21);repeat(64) @(negedge clk);snapshot();
      if(status_bits[27:0]!==28'h1016 || status_bits[43:28]!==length || status_bits[59:44]!==length ||
         runs<1 || fetches!=1 || reads!=16 || oe!==0 || `C.done!==1 || `C.reason!==1)
        $fatal(1,"bad terminal/row len=%0d entry=%0d reads=%0d fetch=%0d runs=%0d",length,entry,reads,fetches,runs);
      $display("PASS len=%0d entry=%0d reads=%0d..%0d (%0d ordered) accepted_fetches=%0d RUN_cycles=%0d DONE/END=01",length,entry,entry,entry+15,reads,fetches,runs);
    end
    $finish;
  end
  initial begin #500000;$fatal(1,"deadline");end
endmodule
