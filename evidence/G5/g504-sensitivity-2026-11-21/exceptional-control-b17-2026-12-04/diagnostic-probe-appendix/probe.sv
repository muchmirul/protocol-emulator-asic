
`timescale 1ns/1ps
module probe;
  reg clk=0, rst_n=0, ena=1, stop=0, hv=0, rr=0;
  reg [3:0] nib=0;
  wire [7:0] uo, out, oe;
  always #25 clk=~clk;
  tt_um_g3_c128_256 dut(.clk(clk),.rst_n(rst_n),.ena(ena),
    .ui_in({1'b0,stop,rr,hv,nib}),.uo_out(uo),.uio_in(8'h00),.uio_out(out),.uio_oe(oe));
  initial begin
    // Same sequence as the benches' start_driving prelude (clock running).
    @(negedge clk); ena=1; rst_n=0; stop=0;
    repeat(8) @(negedge clk);
    rst_n=1;
    repeat(8) begin @(posedge clk); #1;
      $display("post-release edge %0d: uo=%h oe=%h state=%h image_valid=%b armed=%b run_ticks=%0d",
        $time/50, uo, oe, dut.dut.state, dut.dut.image_valid, dut.dut.armed, dut.dut.run_ticks);
    end
    $finish;
  end
endmodule
