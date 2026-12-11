`timescale 1ns/1ps
module tb_lenfix_boundary;
  localparam integer FIRST_ACCEPT_MAX = 16;
  localparam integer IDLE_SAMPLES = 3;
  reg clk=0, rst_n=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  integer cycle=0;
  string wave_path;
  always #25 clk=~clk;
  always @(posedge clk) cycle <= cycle + 1;
  tt_um_g3_c128_256 dut(.clk(clk), .rst_n(rst_n), .ena(1'b1),
    .ui_in({2'b00,rr,hv,nib}), .uo_out(uo), .uio_in(8'h00),
    .uio_out(out), .uio_oe(oe));

  task put(input [3:0] n);
    begin
      @(negedge clk); nib=n; hv=1;
      @(posedge clk);
      if (uo[4] !== 1'b1) $fatal(1,"request not ready at cycle %0d",cycle+1);
      #6; hv=0;
    end
  endtask

  task send_byte(input [7:0] value);
    begin put(value[3:0]); put(value[7:4]); end
  endtask

  task capture(input string tag, input integer expected_nibbles);
    reg [3:0] nibbles [0:55];
    integer n, idle, first_wait, i;
    begin
      $display("REQUEST_END %s cycle=%0d",tag,cycle);
      @(negedge clk); rr=1;
      n=0; idle=0; first_wait=0;
      while (idle < IDLE_SAMPLES) begin
        // Sample the DUT and the driven handshake before the NBA update.
        @(posedge clk);
        case ({uo[5],uo[4]})
          2'b10: begin
            $display("TRANSFER %s cycle=%0d index=%0d nibble=%h",tag,cycle+1,n,uo[3:0]);
            if (idle != 0 || n >= expected_nibbles || (^uo[3:0]) === 1'bx)
              $fatal(1,"unexpected transfer for %s at cycle %0d",tag,cycle+1);
            nibbles[n]=uo[3:0]; n=n+1;
          end
          2'b00: begin
            if (n != 0 || idle != 0 || uo[3:0] !== 4'h0)
              $fatal(1,"unexpected response gap for %s at cycle %0d",tag,cycle+1);
            first_wait=first_wait+1;
            if (first_wait >= FIRST_ACCEPT_MAX)
              $fatal(1,"first transfer deadline for %s",tag);
          end
          2'b01: begin
            if (n != expected_nibbles || n%2 != 0 || uo[3:0] !== 4'h0)
              $fatal(1,"unexpected idle for %s at cycle %0d: accepted=%0d",tag,cycle+1,n);
            idle=idle+1;
            $display("IDLE %s cycle=%0d sample=%0d accepted=%0d",tag,cycle+1,idle,n);
          end
          default: $fatal(1,"invalid response handshake for %s at cycle %0d",tag,cycle+1);
        endcase
      end
      #6; rr=0;
      $write("REPLY %s",tag);
      for (i=0; i<n; i=i+2) $write(" %02x",{nibbles[i+1],nibbles[i]});
      $write("\n");
    end
  endtask

  initial begin
    if (!$value$plusargs("wave=%s",wave_path)) $fatal(1,"missing waveform path");
    $dumpfile(wave_path);
    $dumpvars(0,clk,rst_n,hv,rr,nib,uo);
    repeat (6) @(posedge clk);
    @(negedge clk); rst_n=1;
    repeat (5) @(posedge clk);
    #1;
    if (uo !== 8'h10) $fatal(1,"not idle after reset");
    send_byte(8'h00); send_byte(8'h00); send_byte(8'h0f); send_byte(8'h1d);
    capture("DISC",56);
    send_byte(8'h01); send_byte(8'h00); send_byte(8'h3e); send_byte(8'h2e);
    capture("STAT",42);
    send_byte(8'h30); send_byte(8'h00); send_byte(8'h9a); send_byte(8'h18);
    capture("REJ",10);
    $display("PASS lenfix reply capture");
    $finish;
  end
endmodule
