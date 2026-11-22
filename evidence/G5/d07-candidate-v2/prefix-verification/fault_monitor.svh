// Include inside a testbench with clk, rst_n, uo, oe, dut and fault_reason.
// Only reads DUT signals. Tasks mark the bench's CRC-checked ARM response and
// the beginning of its RECOVER request; they do not drive pins or DUT state.
reg grant_seen=0, run_seen=0, recovering=0;
integer fault_samples=0, first_fault_cycle=-1, monitor_cycle=0;
wire exec_grant=dut.dut.core.fetch_unit.executable_valid;
wire [5:0] permissions={exec_grant, dut.dut.image_valid, dut.dut.armed,
                        dut.dut.core.armed, dut.dut.core.running, uo[6]};
wire [7:0] exec_effects={dut.dut.core.fetch_unit.read_issued,
                         dut.dut.core.fetch_unit.fetch_accepted,
                         dut.dut.core.fetch_unit.consume_accepted,
                         dut.dut.core.fire, dut.dut.core.pin_fire,
                         dut.dut.core.data_fire, dut.dut.core.tx_response_fire,
                         dut.dut.core.rx_commit_fire};
task witness_arm; begin
  if(permissions !== 6'b111100 || dut.dut.state !== 4'h3)
    $fatal(1,"ARM ACK but missing grant/arm in READY: state=%h permissions=%b",dut.dut.state,permissions);
  grant_seen=1;
  $display("GRANT cycle=%0d host_valid=1 fetch_unit.executable_valid=1 host_arm=1 core_arm=1",monitor_cycle);
end endtask

task check_fault; begin
  if(!grant_seen || !run_seen || permissions!==0 || oe!==8'h00 || exec_effects!==0 ||
     dut.dut.core.fault!==1'b1 || dut.dut.core.reason!==fault_reason || dut.dut.partial_rx!==1'b1)
    $fatal(1,"FAULT cycle=%0d samples=%0d grant_seen=%b run_seen=%b permissions=%b oe=%h effects=%b fault=%b reason=%h partial=%b",monitor_cycle,fault_samples,grant_seen,run_seen,permissions,oe,exec_effects,dut.dut.core.fault,dut.dut.core.reason,dut.dut.partial_rx);
end endtask
always @(posedge clk) begin
  // Pre-edge checks also cover combinational commit enables at the sampling edge.
  if(rst_n && dut.dut.state===4'h8) check_fault();
  #2; monitor_cycle=monitor_cycle+1;
  if(rst_n) begin
    if(grant_seen && !run_seen && dut.dut.core.running===1'b1 && uo[6]===1'b1) begin
      if(exec_grant!==1 || dut.dut.image_valid!==1) $fatal(1,"RUN without actual grant");
      run_seen=1; $display("RUN cycle=%0d host_valid=1 fetch_unit.executable_valid=1",monitor_cycle);
    end
    if(dut.dut.state===4'h8) begin
      check_fault();
      if(fault_samples==0) begin
        first_fault_cycle=monitor_cycle;
        $display("FIRST_FAULT cycle=%0d permissions=%b oe=%h effects=%b reason=%h partial=%b",monitor_cycle,permissions,oe,exec_effects,dut.dut.core.reason,dut.dut.partial_rx);
      end
      fault_samples=fault_samples+1;
    end else if(fault_samples>0 && !recovering) $fatal(1,"left FAULT before RECOVER");
  end
end
