`timescale 1ns/1ps
// Independent acceptance testbench for tt_um_g3_c128_256 (D07-v2 protocol
// emulator: G3.03 nibble host + C128 core, IMAGE_BYTES=256).
//
// Cases (must match acceptance.json exactly):
//  reset_idle_contract  - idle pad/handshake contract after reset release
//  framed_crc_reject    - CRC-protected frame reject + sticky ALERT + RECOVER
//  load_arm_run_tx      - load image, arm, run, 8N1 TX bytes captured on P0
//  stop_returns_ready   - framed STOP -> STOPPED, host ready again, pins safe
//  limit_expiry_fault   - run limit expiry -> FAULT, ALERT, reason 0x11
//  reinit_after_reset   - reset after fault, full reload + rerun works
//
// Conventions: 20 MHz clock (50 ns period), stimulus driven on negedge,
// status sampled at negedge, X tolerated during reset, every wait bounded,
// global watchdog 30 ms (design internal run watchdog is ~2M cycles=100 ms).
// Images are stimulus data only (Step 0 G2.04 uart_tx and uart_rx_fastlimit
// goldens); all expectations come from the G1.03/G3.03 wire contract.
module tb;
  reg clk = 0;
  always #25 clk = ~clk;
  reg rst_n = 0;
  reg ena = 1;
  wire [7:0] ui_in, uo_out, uio_out, uio_oe;
  reg  [7:0] uio_in = 8'hFF;   // observed pad value (registered from pad model)

  tt_um_g3_c128_256 dut (.*) ;

  // G6.05 harness addition (disclosed): pin-level X-escape monitor
  xmon_gls xmon_i (.clk(clk), .rst_n(rst_n), .uo_out(uo_out), .uio_out(uio_out), .uio_oe(uio_oe), .pad(pad));

  // ---- pad model: released pads read high (pull-up), as in the Step 0 harness
  wire [7:0] pad;
  genvar g;
  generate for (g = 0; g < 8; g = g + 1) begin : padmux
    assign pad[g] = uio_oe[g] ? uio_out[g] : 1'b1;
  end endgenerate
  always @(posedge clk) uio_in <= pad;

  // ---- host interface control/status (G1.03 pin map)
  reg [3:0] hnib = 0;
  reg hvalid = 0, rready = 0, hstop = 0;
  assign ui_in = {1'b0, hstop, rready, hvalid, hnib};
  wire hready   = uo_out[4];
  wire rvalid   = uo_out[5];
  wire [3:0] rnib   = uo_out[3:0];
  wire running_o = uo_out[6];
  wire alert_o   = uo_out[7];

  integer f;
  integer cur_errs = 0;
  integer gg;
  integer i, j;

  // ---- CRC16 (init 0xFFFF, poly 0x1021, MSB-first, no reflection) per G1.03
  function [15:0] crc16f;
    input [247:0] data; input [4:0] nb;
    integer ci, cb; reg [15:0] cc;
    begin
      cc = 16'hFFFF;
      for (ci = 0; ci < 31; ci = ci + 1)
        if (ci < nb)
          for (cb = 7; cb >= 0; cb = cb - 1)
            cc = (cc[15] ^ data[8*ci + cb]) ? (cc << 1) ^ 16'h1021 : (cc << 1);
      crc16f = cc;
    end
  endfunction

  function [15:0] crc_img;
    input [2047:0] data;
    integer ci, cb; reg [15:0] cc;
    begin
      cc = 16'hFFFF;
      for (ci = 0; ci < 256; ci = ci + 1)
        for (cb = 7; cb >= 0; cb = cb - 1)
          cc = (cc[15] ^ data[8*ci + cb]) ? (cc << 1) ^ 16'h1021 : (cc << 1);
      crc_img = cc;
    end
  endfunction

  // ---- request frame builder/sender (globals fop/flen/fp)
  reg [7:0] fp [0:17];
  reg [7:0] fop;
  reg [4:0] flen;
  reg corrupt_crc = 0;

  task send_nib;
    input [3:0] n;
    begin
      gg = 0;
      while (!hready) begin
        @(negedge clk); gg = gg + 1;
        if (gg > 20000) $fatal(1, "send_nib: H_READY never returned");
      end
      hnib = n; hvalid = 1;
      @(posedge clk); hvalid = 0;
    end
  endtask

  task send_byte;
    input [7:0] b;
    begin
      send_nib(b[3:0]); send_nib(b[7:4]);
    end
  endtask

  task build_send;
    integer bi; reg [247:0] vec; reg [15:0] c;
    begin
      vec = 0;
      for (bi = 0; bi < 31; bi = bi + 1)
        vec[8*bi +: 8] = (bi == 0) ? fop : (bi == 1) ? {3'b0, flen}
                       : (bi >= 2 && bi < 2 + flen) ? fp[bi-2] : 8'h00;
      c = crc16f(vec, 5'd2 + flen);
      if (corrupt_crc) c[7] = ~c[7];
      send_byte(fop); send_byte({3'b0, flen});
      for (bi = 0; bi < flen; bi = bi + 1) send_byte(fp[bi]);
      send_byte(c[7:0]); send_byte(c[15:8]);
    end
  endtask

  // ---- response receiver
  reg [7:0] rbyte_out;
  reg [7:0] rstatus;
  reg [7:0] resb [0:23];

  task recv_byte;
    begin
      gg = 0; @(negedge clk);
      while (!rvalid) begin
        @(negedge clk); gg = gg + 1;
        if (gg > 20000) $fatal(1, "recv: R_VALID timeout (low nibble)");
      end
      rbyte_out = rnib; rready = 1; @(posedge clk); rready = 0;
      gg = 0; @(negedge clk);
      while (!rvalid) begin
        @(negedge clk); gg = gg + 1;
        if (gg > 20000) $fatal(1, "recv: R_VALID timeout (high nibble)");
      end
      rbyte_out = {rnib, rbyte_out[3:0]};
      rready = 1; @(posedge clk); rready = 0;
    end
  endtask

  // receive one full response frame; check opcode echo, LEN, frame CRC.
  // STATUS lands in rstatus, RESULT[0..LEN-2] in resb[].
  task recv_resp;
    input [7:0] expop;
    integer ri; reg [247:0] vec; reg [15:0] c; reg [7:0] clo, chi;
    begin
      recv_byte;
      vec[7:0]   = rbyte_out;             // byte0 = OPCODE|0x80
      recv_byte; vec[15:8] = rbyte_out;   // byte1 = LEN
      recv_byte; vec[23:16] = rbyte_out;  // byte2 = STATUS
      rstatus = vec[23:16];
      for (ri = 0; ri < 24; ri = ri + 1) resb[ri] = 8'h00;
      if (vec[15:8] < 8'd1 || vec[15:8] > 8'd24)
        $fatal(1, "recv_resp: LEN out of range");
      for (ri = 0; ri < vec[15:8] - 8'd1; ri = ri + 1) begin
        recv_byte; resb[ri] = rbyte_out; vec[8*(ri+3) +: 8] = rbyte_out;
      end
      recv_byte; clo = rbyte_out;
      recv_byte; chi = rbyte_out;
      c = crc16f(vec, 5'd3 + (vec[15:8] - 8'd1));
      if (vec[7:0] !== (expop | 8'h80)) begin
        cur_errs = cur_errs + 1;
        $display("TB-FAIL: response opcode %02x, expected %02x", vec[7:0], expop | 8'h80);
      end
      if ({chi, clo} !== c) begin
        cur_errs = cur_errs + 1;
        $display("TB-FAIL: response CRC %04x, expected %04x", {chi, clo}, c);
      end
    end
  endtask

  // ---- helpers
  task chk;
    input ok; input [8*96-1:0] msg;
    begin
      if (ok !== 1'b1) begin
        cur_errs = cur_errs + 1;
        $display("TB-FAIL: %0s", msg);
      end
    end
  endtask

  task case_report;
    input [8*64-1:0] name;
    begin
      if (cur_errs == 0)
        $fwrite(f, "<testcase name='%0s'></testcase>\n", name);
      else
        $fwrite(f, "<testcase name='%0s'><failure message='acceptance check failed; see simulation log'/></testcase>\n", name);
      $display("CASE-END %0s errs=%0d", name, cur_errs);
      cur_errs = 0;
    end
  endtask

  task wait_run_end;
    input integer bound;
    begin
      gg = 0;
      while (running_o !== 1'b1) begin
        @(negedge clk); gg = gg + 1;
        if (gg > bound) $fatal(1, "wait_run_end: RUNNING never asserted");
      end
      gg = 0;
      while (running_o === 1'b1) begin
        @(negedge clk); gg = gg + 1;
        if (gg > bound) $fatal(1, "wait_run_end: RUNNING never cleared");
      end
    end
  endtask

  // ---- image + program data
  reg [7:0] txpat [0:15];
  reg [2047:0] img_tx_v;
  reg [2047:0] img_rx_v;
  reg img_sel;   // 0 = tx image, 1 = rx (fast-limit) image
  reg img_oe;    // pin initial output-enable mask for BEGIN

initial begin
  img_tx_v[0 +: 16] = 16'h0000;
  img_tx_v[16 +: 16] = 16'h0000;
  img_tx_v[32 +: 16] = 16'h0000;
  img_tx_v[48 +: 16] = 16'h0000;
  img_tx_v[64 +: 16] = 16'h0000;
  img_tx_v[80 +: 16] = 16'ha000;
  img_tx_v[96 +: 16] = 16'h0000;
  img_tx_v[112 +: 16] = 16'h0101;
  img_tx_v[128 +: 16] = 16'h0000;
  img_tx_v[144 +: 16] = 16'h0000;
  img_tx_v[160 +: 16] = 16'h0000;
  img_tx_v[176 +: 16] = 16'h0000;
  img_tx_v[192 +: 16] = 16'h0000;
  img_tx_v[208 +: 16] = 16'h8400;
  img_tx_v[224 +: 16] = 16'h0000;
  img_tx_v[240 +: 16] = 16'h0216;
  img_tx_v[256 +: 16] = 16'h0000;
  img_tx_v[272 +: 16] = 16'h0000;
  img_tx_v[288 +: 16] = 16'h0000;
  img_tx_v[304 +: 16] = 16'h0000;
  img_tx_v[320 +: 16] = 16'h0000;
  img_tx_v[336 +: 16] = 16'h0000;
  img_tx_v[352 +: 16] = 16'hc000;
  img_tx_v[368 +: 16] = 16'h0321;
  img_tx_v[384 +: 16] = 16'h0000;
  img_tx_v[400 +: 16] = 16'h0000;
  img_tx_v[416 +: 16] = 16'h0000;
  img_tx_v[432 +: 16] = 16'h0000;
  img_tx_v[448 +: 16] = 16'h0000;
  img_tx_v[464 +: 16] = 16'h0000;
  img_tx_v[480 +: 16] = 16'h0000;
  img_tx_v[496 +: 16] = 16'h0433;
  img_tx_v[512 +: 16] = 16'h0000;
  img_tx_v[528 +: 16] = 16'h0000;
  img_tx_v[544 +: 16] = 16'h0000;
  img_tx_v[560 +: 16] = 16'h0000;
  img_tx_v[576 +: 16] = 16'h0000;
  img_tx_v[592 +: 16] = 16'h6400;
  img_tx_v[608 +: 16] = 16'h0019;
  img_tx_v[624 +: 16] = 16'h0549;
  img_tx_v[640 +: 16] = 16'h0000;
  img_tx_v[656 +: 16] = 16'h0000;
  img_tx_v[672 +: 16] = 16'h0000;
  img_tx_v[688 +: 16] = 16'h0000;
  img_tx_v[704 +: 16] = 16'h0000;
  img_tx_v[720 +: 16] = 16'h0400;
  img_tx_v[736 +: 16] = 16'h003c;
  img_tx_v[752 +: 16] = 16'h065a;
  img_tx_v[768 +: 16] = 16'h0000;
  img_tx_v[784 +: 16] = 16'h0000;
  img_tx_v[800 +: 16] = 16'h0000;
  img_tx_v[816 +: 16] = 16'h0000;
  img_tx_v[832 +: 16] = 16'h0000;
  img_tx_v[848 +: 16] = 16'h0000;
  img_tx_v[864 +: 16] = 16'h0000;
  img_tx_v[880 +: 16] = 16'h0762;
  img_tx_v[896 +: 16] = 16'h0000;
  img_tx_v[912 +: 16] = 16'h0000;
  img_tx_v[928 +: 16] = 16'h0000;
  img_tx_v[944 +: 16] = 16'h0000;
  img_tx_v[960 +: 16] = 16'h0000;
  img_tx_v[976 +: 16] = 16'h0000;
  img_tx_v[992 +: 16] = 16'h8000;
  img_tx_v[1008 +: 16] = 16'h0872;
  img_tx_v[1024 +: 16] = 16'h0030;
  img_tx_v[1040 +: 16] = 16'h0000;
  img_tx_v[1056 +: 16] = 16'h00ae;
  img_tx_v[1072 +: 16] = 16'h0030;
  img_tx_v[1088 +: 16] = 16'h0000;
  img_tx_v[1104 +: 16] = 16'h00ae;
  img_tx_v[1120 +: 16] = 16'h0000;
  img_tx_v[1136 +: 16] = 16'h1983;
  img_tx_v[1152 +: 16] = 16'h0000;
  img_tx_v[1168 +: 16] = 16'h0000;
  img_tx_v[1184 +: 16] = 16'h0000;
  img_tx_v[1200 +: 16] = 16'h0000;
  img_tx_v[1216 +: 16] = 16'h0000;
  img_tx_v[1232 +: 16] = 16'h0000;
  img_tx_v[1248 +: 16] = 16'hc002;
  img_tx_v[1264 +: 16] = 16'h0a91;
  img_tx_v[1280 +: 16] = 16'h0000;
  img_tx_v[1296 +: 16] = 16'h0000;
  img_tx_v[1312 +: 16] = 16'h0000;
  img_tx_v[1328 +: 16] = 16'h0000;
  img_tx_v[1344 +: 16] = 16'h0000;
  img_tx_v[1360 +: 16] = 16'h0000;
  img_tx_v[1376 +: 16] = 16'h0000;
  img_tx_v[1392 +: 16] = 16'h0ba3;
  img_tx_v[1408 +: 16] = 16'h0000;
  img_tx_v[1424 +: 16] = 16'h0000;
  img_tx_v[1440 +: 16] = 16'h0000;
  img_tx_v[1456 +: 16] = 16'h0000;
  img_tx_v[1472 +: 16] = 16'h0000;
  img_tx_v[1488 +: 16] = 16'h3c00;
  img_tx_v[1504 +: 16] = 16'h0004;
  img_tx_v[1520 +: 16] = 16'h0cb9;
  img_tx_v[1536 +: 16] = 16'h0000;
  img_tx_v[1552 +: 16] = 16'h0000;
  img_tx_v[1568 +: 16] = 16'h0000;
  img_tx_v[1584 +: 16] = 16'h0000;
  img_tx_v[1600 +: 16] = 16'h0000;
  img_tx_v[1616 +: 16] = 16'h0400;
  img_tx_v[1632 +: 16] = 16'h0088;
  img_tx_v[1648 +: 16] = 16'h0dca;
  img_tx_v[1664 +: 16] = 16'h0000;
  img_tx_v[1680 +: 16] = 16'h0000;
  img_tx_v[1696 +: 16] = 16'h0000;
  img_tx_v[1712 +: 16] = 16'h0000;
  img_tx_v[1728 +: 16] = 16'h0000;
  img_tx_v[1744 +: 16] = 16'h0400;
  img_tx_v[1760 +: 16] = 16'h8000;
  img_tx_v[1776 +: 16] = 16'h0f26;
  img_tx_v[1792 +: 16] = 16'h0000;
  img_tx_v[1808 +: 16] = 16'h0000;
  img_tx_v[1824 +: 16] = 16'h0000;
  img_tx_v[1840 +: 16] = 16'h0000;
  img_tx_v[1856 +: 16] = 16'h0000;
  img_tx_v[1872 +: 16] = 16'h0000;
  img_tx_v[1888 +: 16] = 16'h0000;
  img_tx_v[1904 +: 16] = 16'h0fd0;
  img_tx_v[1920 +: 16] = 16'h0000;
  img_tx_v[1936 +: 16] = 16'h0000;
  img_tx_v[1952 +: 16] = 16'h0000;
  img_tx_v[1968 +: 16] = 16'h0000;
  img_tx_v[1984 +: 16] = 16'h0000;
  img_tx_v[2000 +: 16] = 16'h0400;
  img_tx_v[2016 +: 16] = 16'h8000;
  img_tx_v[2032 +: 16] = 16'h0fea;
end
initial begin
  img_rx_v[0 +: 16] = 16'h0000;
  img_rx_v[16 +: 16] = 16'h0000;
  img_rx_v[32 +: 16] = 16'h0000;
  img_rx_v[48 +: 16] = 16'h0000;
  img_rx_v[64 +: 16] = 16'h0000;
  img_rx_v[80 +: 16] = 16'h0000;
  img_rx_v[96 +: 16] = 16'h0c35;
  img_rx_v[112 +: 16] = 16'h0109;
  img_rx_v[128 +: 16] = 16'h0000;
  img_rx_v[144 +: 16] = 16'h0000;
  img_rx_v[160 +: 16] = 16'h0000;
  img_rx_v[176 +: 16] = 16'h0000;
  img_rx_v[192 +: 16] = 16'h0000;
  img_rx_v[208 +: 16] = 16'h8400;
  img_rx_v[224 +: 16] = 16'h0000;
  img_rx_v[240 +: 16] = 16'h0216;
  img_rx_v[256 +: 16] = 16'h0000;
  img_rx_v[272 +: 16] = 16'h0000;
  img_rx_v[288 +: 16] = 16'h0000;
  img_rx_v[304 +: 16] = 16'h0000;
  img_rx_v[320 +: 16] = 16'h0000;
  img_rx_v[336 +: 16] = 16'h0000;
  img_rx_v[352 +: 16] = 16'h8004;
  img_rx_v[368 +: 16] = 16'h0321;
  img_rx_v[384 +: 16] = 16'h0000;
  img_rx_v[400 +: 16] = 16'h0000;
  img_rx_v[416 +: 16] = 16'h0000;
  img_rx_v[432 +: 16] = 16'h0000;
  img_rx_v[448 +: 16] = 16'h0000;
  img_rx_v[464 +: 16] = 16'h8800;
  img_rx_v[480 +: 16] = 16'h009b;
  img_rx_v[496 +: 16] = 16'h043a;
  img_rx_v[512 +: 16] = 16'h0000;
  img_rx_v[528 +: 16] = 16'hff57;
  img_rx_v[544 +: 16] = 16'h00ae;
  img_rx_v[560 +: 16] = 16'h0000;
  img_rx_v[576 +: 16] = 16'hff57;
  img_rx_v[592 +: 16] = 16'h00ae;
  img_rx_v[608 +: 16] = 16'h1000;
  img_rx_v[624 +: 16] = 16'h1543;
  img_rx_v[640 +: 16] = 16'h0000;
  img_rx_v[656 +: 16] = 16'h0000;
  img_rx_v[672 +: 16] = 16'h0000;
  img_rx_v[688 +: 16] = 16'h0000;
  img_rx_v[704 +: 16] = 16'h0000;
  img_rx_v[720 +: 16] = 16'h0800;
  img_rx_v[736 +: 16] = 16'h0002;
  img_rx_v[752 +: 16] = 16'h065a;
  img_rx_v[768 +: 16] = 16'h0000;
  img_rx_v[784 +: 16] = 16'h0000;
  img_rx_v[800 +: 16] = 16'h0000;
  img_rx_v[816 +: 16] = 16'h0000;
  img_rx_v[832 +: 16] = 16'h0000;
  img_rx_v[848 +: 16] = 16'h0000;
  img_rx_v[864 +: 16] = 16'h0000;
  img_rx_v[880 +: 16] = 16'h0764;
  img_rx_v[896 +: 16] = 16'h0000;
  img_rx_v[912 +: 16] = 16'h0000;
  img_rx_v[928 +: 16] = 16'h0000;
  img_rx_v[944 +: 16] = 16'h0000;
  img_rx_v[960 +: 16] = 16'h0000;
  img_rx_v[976 +: 16] = 16'h0000;
  img_rx_v[992 +: 16] = 16'h0000;
  img_rx_v[1008 +: 16] = 16'h0870;
  img_rx_v[1024 +: 16] = 16'h0000;
  img_rx_v[1040 +: 16] = 16'h0000;
  img_rx_v[1056 +: 16] = 16'h0000;
  img_rx_v[1072 +: 16] = 16'h0000;
  img_rx_v[1088 +: 16] = 16'h0000;
  img_rx_v[1104 +: 16] = 16'h0000;
  img_rx_v[1120 +: 16] = 16'h8004;
  img_rx_v[1136 +: 16] = 16'h0981;
  img_rx_v[1152 +: 16] = 16'h0000;
  img_rx_v[1168 +: 16] = 16'h0000;
  img_rx_v[1184 +: 16] = 16'h0000;
  img_rx_v[1200 +: 16] = 16'h0000;
  img_rx_v[1216 +: 16] = 16'h0000;
  img_rx_v[1232 +: 16] = 16'h0400;
  img_rx_v[1248 +: 16] = 16'h8000;
  img_rx_v[1264 +: 16] = 16'h0f36;
  img_rx_v[1280 +: 16] = 16'h0000;
  img_rx_v[1296 +: 16] = 16'h0000;
  img_rx_v[1312 +: 16] = 16'h0000;
  img_rx_v[1328 +: 16] = 16'h0000;
  img_rx_v[1344 +: 16] = 16'h0000;
  img_rx_v[1360 +: 16] = 16'h0000;
  img_rx_v[1376 +: 16] = 16'h0000;
  img_rx_v[1392 +: 16] = 16'h0fa0;
  img_rx_v[1408 +: 16] = 16'h0000;
  img_rx_v[1424 +: 16] = 16'h0000;
  img_rx_v[1440 +: 16] = 16'h0000;
  img_rx_v[1456 +: 16] = 16'h0000;
  img_rx_v[1472 +: 16] = 16'h0000;
  img_rx_v[1488 +: 16] = 16'h0000;
  img_rx_v[1504 +: 16] = 16'h0000;
  img_rx_v[1520 +: 16] = 16'h0fb0;
  img_rx_v[1536 +: 16] = 16'h0000;
  img_rx_v[1552 +: 16] = 16'h0000;
  img_rx_v[1568 +: 16] = 16'h0000;
  img_rx_v[1584 +: 16] = 16'h0000;
  img_rx_v[1600 +: 16] = 16'h0000;
  img_rx_v[1616 +: 16] = 16'h0000;
  img_rx_v[1632 +: 16] = 16'h0000;
  img_rx_v[1648 +: 16] = 16'h0fc0;
  img_rx_v[1664 +: 16] = 16'h0000;
  img_rx_v[1680 +: 16] = 16'h0000;
  img_rx_v[1696 +: 16] = 16'h0000;
  img_rx_v[1712 +: 16] = 16'h0000;
  img_rx_v[1728 +: 16] = 16'h0000;
  img_rx_v[1744 +: 16] = 16'h0000;
  img_rx_v[1760 +: 16] = 16'h0000;
  img_rx_v[1776 +: 16] = 16'h0fd0;
  img_rx_v[1792 +: 16] = 16'h0000;
  img_rx_v[1808 +: 16] = 16'h0000;
  img_rx_v[1824 +: 16] = 16'h0000;
  img_rx_v[1840 +: 16] = 16'h0000;
  img_rx_v[1856 +: 16] = 16'h0000;
  img_rx_v[1872 +: 16] = 16'h0000;
  img_rx_v[1888 +: 16] = 16'h0000;
  img_rx_v[1904 +: 16] = 16'h0fe0;
  img_rx_v[1920 +: 16] = 16'h0000;
  img_rx_v[1936 +: 16] = 16'h0000;
  img_rx_v[1952 +: 16] = 16'h0000;
  img_rx_v[1968 +: 16] = 16'h0000;
  img_rx_v[1984 +: 16] = 16'h0000;
  img_rx_v[2000 +: 16] = 16'h0400;
  img_rx_v[2016 +: 16] = 16'h8000;
  img_rx_v[2032 +: 16] = 16'h0ffa;
end

  // ---- BEGIN + 16x WRITE + COMMIT for the selected image (256 bytes)
  task load_image;
    reg [2047:0] v; reg [15:0] c;
    begin
      v = img_sel ? img_rx_v : img_tx_v;
      c = crc_img(v);
      // OP_BEGIN: arch=C128 LE, fmt rev 1, len=256, entry=0, crc LE,
      // allow=1, od=0, oe=img_oe, val=1 (Step 0 BEGIN parameters)
      fop = 8'h10; flen = 5'd13;
      fp[0] = 8'h28; fp[1] = 8'hC1; fp[2] = 8'd1;
      fp[3] = 8'h00; fp[4] = 8'h01;
      fp[5] = 8'h00; fp[6] = 8'h00;
      fp[7] = c[7:0]; fp[8] = c[15:8];
      fp[9] = 8'd1; fp[10] = 8'd0; fp[11] = img_oe; fp[12] = 8'd1;
      build_send; recv_resp(8'h10);
      chk(rstatus == 8'h00, "BEGIN status OK");
      for (i = 0; i < 16; i = i + 1) begin
        fop = 8'h11; flen = 5'd18;
        fp[0] = (i*16) & 8'hFF; fp[1] = 8'h00;   // offset LE
        for (j = 0; j < 16; j = j + 1)
          fp[2+j] = v[8*(i*16+j) +: 8];
        build_send; recv_resp(8'h11);
        chk(rstatus == 8'h00, "WRITE status OK");
      end
      fop = 8'h12; flen = 5'd0;
      build_send; recv_resp(8'h12);
      chk(rstatus == 8'h00, "COMMIT status OK");
    end
  endtask

  // ---- OP_ARM with tx_count=txn (payload: txn, rx_cap, tx bytes...)
  task arm_img;
    input integer txn;
    begin
      fop = 8'h20;
      if (txn == 0) begin
        flen = 5'd2; fp[0] = 8'd0; fp[1] = 8'd16;
      end else begin
        flen = 5'd18; fp[0] = 8'd16; fp[1] = 8'd16;
        for (j = 0; j < 16; j = j + 1) fp[2+j] = txpat[j];
      end
      build_send; recv_resp(8'h20);
      chk(rstatus == 8'h00, "ARM status OK");
    end
  endtask

  task start_img;
    begin
      fop = 8'h21; flen = 5'd2; fp[0] = 8'hC3; fp[1] = 8'h3C;
      build_send; recv_resp(8'h21);
      chk(rstatus == 8'h00, "START status OK");
    end
  endtask

  task stat_check_state;
    input [3:0] exp_state;
    begin
      fop = 8'h01; flen = 5'd0;
      build_send; recv_resp(8'h01);
      chk(rstatus == 8'h00, "STAT status OK");
      chk(resb[0][3:0] === exp_state, "STAT state byte");
    end
  endtask

  // ---- independent 8N1 MSB-first capture peer on pad P0 (Step 0 G4.01 grid:
  // data bit k sampled at start+241.5+174k ticks, stop check +126 after bit7)
  reg cap_go = 0, cap_done = 0, cap_fe = 0;
  reg [7:0] capb [0:15];
  initial begin : peer_capture
    integer kk, bii, fw; reg [7:0] sr; reg stopv;
    fw = 0;
    while (cap_go !== 1'b1) begin @(posedge clk); fw = fw + 1; if (fw > 200000) $fatal(1, "peer: cap_go timeout"); end
    for (kk = 0; kk < 16; kk = kk + 1) begin
      fw = 0; while (pad[0] !== 1'b1) begin @(posedge clk); fw = fw + 1; if (fw > 4000) $fatal(1, "peer: pad never idle-high"); end
      fw = 0; while (pad[0] === 1'b1) begin @(posedge clk); fw = fw + 1; if (fw > 4000) $fatal(1, "peer: no start edge"); end
      @(negedge clk);
      repeat (241) @(negedge clk);
      sr = 8'h00;
      for (bii = 0; bii < 8; bii = bii + 1) begin
        sr[7-bii] = pad[0];
        repeat (174) @(negedge clk);
      end
      repeat (126) @(negedge clk);
      stopv = pad[0];
      capb[kk] = sr;
      if (stopv !== 1'b1) begin
        cap_fe = cap_fe + 1;
        $display("peer: framing error on byte %0d", kk);
      end
    end
    cap_done = 1;
  end

  // ---- main acceptance sequence
  initial begin
    f = $fopen("results.xml", "w");
    $fwrite(f, "<testsuite name='acceptance'>\n");

    txpat[0]=8'h00; txpat[1]=8'hFF; txpat[2]=8'hA5; txpat[3]=8'h5A;
    txpat[4]=8'h0F; txpat[5]=8'hF0; txpat[6]=8'h81; txpat[7]=8'h7E;
    txpat[8]=8'h3C; txpat[9]=8'hC3; txpat[10]=8'h55; txpat[11]=8'hAA;
    txpat[12]=8'h01; txpat[13]=8'hFE; txpat[14]=8'h2D; txpat[15]=8'hD2;

    // ---------------- reset_idle_contract
    rst_n = 0; repeat (8) @(negedge clk); rst_n = 1; repeat (10) @(negedge clk);
    chk(hready === 1'b1, "reset: H_READY high");
    chk(rvalid === 1'b0, "reset: R_VALID low");
    chk(running_o === 1'b0, "reset: RUNNING low");
    chk(alert_o === 1'b0, "reset: ALERT low");
    chk(uio_oe === 8'h00, "reset: uio_oe zero");
    case_report("reset_idle_contract");

    // ---------------- framed_crc_reject
    // (a) valid frame with corrupted CRC -> S_BADCRC (0x03), sticky ALERT
    fop = 8'h00; flen = 5'd0; corrupt_crc = 1;
    build_send; corrupt_crc = 0;
    recv_resp(8'h00);
    chk(rstatus == 8'h03, "bad CRC -> S_BADCRC");
    chk(alert_o === 1'b1, "bad CRC sets sticky ALERT");
    chk(running_o === 1'b0, "reject: RUNNING stays low");
    // (b) RECOVER clears the sticky error
    fop = 8'h02; flen = 5'd0;
    build_send; recv_resp(8'h02);
    chk(rstatus == 8'h00, "RECOVER status OK");
    chk(alert_o === 1'b0, "RECOVER clears ALERT");
    // (c) illegal opcode with valid CRC -> S_BADOPEC (0x01)
    fop = 8'h3F; flen = 5'd0;
    build_send; recv_resp(8'h3F);
    chk(rstatus == 8'h01, "illegal op -> S_BADOPEC");
    chk(alert_o === 1'b1, "illegal op sets sticky ALERT");
    // (d) recover again so later cases start clean
    fop = 8'h02; flen = 5'd0;
    build_send; recv_resp(8'h02);
    chk(rstatus == 8'h00, "RECOVER status OK 2");
    chk(alert_o === 1'b0, "RECOVER clears ALERT 2");
    chk(uio_oe === 8'h00, "reject: uio_oe stays zero");
    case_report("framed_crc_reject");

    // ---------------- load_arm_run_tx
    img_sel = 0; img_oe = 8'h01;
    load_image;
    cap_go = 1;
    arm_img(16);
    start_img;
    wait_run_end(80000);
    gg = 0;
    while (cap_done !== 1'b1) begin @(negedge clk); gg = gg + 1; if (gg > 60000) $fatal(1, "tx capture timeout"); end
    chk(cap_fe == 0, "UART capture: no framing errors");
    for (i = 0; i < 16; i = i + 1)
      chk(capb[i] === txpat[i], "UART capture: byte matches TX pattern");
    stat_check_state(4'h6);   // ST_DONE
    chk(uio_oe === 8'h00, "post-run: pins released");
    case_report("load_arm_run_tx");

    // ---------------- stop_returns_ready
    fop = 8'h7F; flen = 5'd0;
    build_send; recv_resp(8'h7F);
    chk(rstatus == 8'h00, "STOP status OK");
    repeat (2) @(negedge clk);   // let H_READY settle after the last nibble
    chk(hready === 1'b1, "STOP: H_READY returns");
    chk(running_o === 1'b0, "STOP: RUNNING low");
    chk(alert_o === 1'b0, "STOP: ALERT low");
    chk(uio_oe === 8'h00, "STOP: uio_oe zero");
    stat_check_state(4'h7);   // ST_STOPPED
    case_report("stop_returns_ready");

    // ---------------- limit_expiry_fault
    // uart_rx_fastlimit image: global run limit expires with an idle line.
    img_sel = 1; img_oe = 8'h00;
    load_image;
    arm_img(0);
    start_img;
    wait_run_end(400000);
    chk(alert_o === 1'b1, "fault: ALERT high");
    chk(running_o === 1'b0, "fault: RUNNING low");
    chk(uio_oe === 8'h00, "fault: pins released");
    stat_check_state(4'h8);   // ST_FAULT
    fop = 8'h01; flen = 5'd0;
    build_send; recv_resp(8'h01);
    // STAT result layout (G3.03 sec.5): reason[3:0] = resb[1][7:4],
    // reason[7:4] = resb[2][3:0] (field straddles the byte boundary)
    chk({resb[2][3:0], resb[1][7:4]} === 8'h11, "fault reason 0x11 (limit expiry)");
    case_report("limit_expiry_fault");

    // ---------------- reinit_after_reset
    @(negedge clk); rst_n = 0; repeat (4) @(negedge clk); rst_n = 1; repeat (10) @(negedge clk);
    chk(hready === 1'b1, "reinit: H_READY high");
    chk(rvalid === 1'b0, "reinit: R_VALID low");
    chk(running_o === 1'b0, "reinit: RUNNING low");
    chk(alert_o === 1'b0, "reinit: ALERT low");
    chk(uio_oe === 8'h00, "reinit: uio_oe zero");
    img_sel = 0; img_oe = 8'h01;
    load_image;
    arm_img(16);
    start_img;
    wait_run_end(80000);
    stat_check_state(4'h6);   // ST_DONE again
    case_report("reinit_after_reset");

    $fwrite(f, "</testsuite>\n");
    $fclose(f);
    $display("ACCEPTANCE COMPLETE");
    $finish;
  end

  initial begin
    #30000000;
    $fatal(1, "global watchdog: 30 ms exceeded");
  end
endmodule
