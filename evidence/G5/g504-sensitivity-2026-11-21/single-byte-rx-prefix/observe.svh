// Passive monitors. Probe the serial payload RAM read interface, not an inferred response.
  wire ram_re    = dut.core.data_unit.rx_re;
  wire [3:0] addr = dut.core.data_unit.rx_addr;
  wire rd_valid  = dut.core.data_unit.rx_read_valid;
  wire [7:0] rd_data = dut.core.data_unit.rx_read_data;
  integer strobes = 0, old_strobes;
  reg checking = 0;
  reg [7:0] expected_status = 0;
  always @(posedge clk) if (rst_n) begin
    if (hvalid && hready) $display("ACCEPT frame=%0d side=H nib=%x",frame_idx,hnib);
    if (rvalid && rready) $display("ACCEPT frame=%0d side=R nib=%x",frame_idx,rnib);
    if (((ram_re !== 0) && (ram_re !== 1)) || ram_re !== rd_valid)
      $fatal(1,"unknown or invalid RAM read enable");
    if (ram_re) begin
      $display("RAM_READ frame=%0d time_ps=%0t addr=%0d valid=%b data=%02x",frame_idx,$time,addr,rd_valid,rd_data);
      if (!checking || expected_status != 0 || addr !== 4'd0 || rd_data !== 8'hc3)
        $fatal(1,"unexpected RAM read");
      strobes = strobes + 1;
    end
    if (checking && {done,fault,running,reason,consumed_tx,rx_count,run_ticks}
                !== {1'b1,1'b0,1'b0,8'h02,5'd2,5'd1,21'd8367})
      $fatal(1,"terminal counts/state changed in READ_RX");
  end
  task automatic read_begin(input [7:0] status);
    begin
      old_strobes=strobes; expected_status=status; checking=1;
      $display("BEFORE frame=%0d tx=%0d rx=%0d ticks=%0d strobes=%0d",frame_idx,consumed_tx,rx_count,run_ticks,strobes);
    end
  endtask
  task automatic read_end;
    begin
      $display("AFTER frame=%0d tx=%0d rx=%0d ticks=%0d strobes=%0d",frame_idx-1,consumed_tx,rx_count,run_ticks,strobes);
      if (strobes - old_strobes != (expected_status == 0 ? 1 : 0))
        $fatal(1,"wrong number of RAM read strobes");
      if (expected_status == 0 && result_le !== 8'hc3) $fatal(1,"wrong READ_RX data");
      expected_status=0; checking=0;
    end
  endtask
