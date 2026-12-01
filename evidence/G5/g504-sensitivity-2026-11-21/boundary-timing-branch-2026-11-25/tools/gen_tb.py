#!/usr/bin/env python3
"""G5.04 TB builder: reuse the frozen G5.01 generator (read-only import) and append
a TB-side probe block (DUT unchanged). The probe witnesses row transitions (pc),
serial-shift sample events and raw pin-0 falling edges, in edge/negedge tick units.

Probe additions are TB-internal observability only: they add $display always
blocks in the tb module; no DUT source is modified and the $dumpvars list is
unchanged (same VCD variable set as the G5.01 TB).
"""
import sys
from pathlib import Path

G501_TB = Path("/home/dev/protocol-emulator-asic-qwen/evidence/G5/g501-adversarial-seeded-2026-11-19/tb")
sys.path.insert(0, str(G501_TB))
import gen_tb_g501 as base_gen  # noqa: E402  (frozen G5.01 generator, used read-only)

PROBE = """
 // ---- G5.04 boundary-timing probe (tb-side only; DUT unchanged) ----
 // edge = posedge index ($time/50, clock posedges at 50n+25 ns), negedge = 50n
 reg [7:0] g504_lpc = 8'd0;
 always @(posedge clk) begin
  if(running) begin
   if(dut.core.pc !== g504_lpc) begin
    $display("PROBE PC edge=%0d pc=%0d", $time/50, dut.core.pc);
    g504_lpc = dut.core.pc;
   end
  end else g504_lpc = 8'd0;
 end
 always @(posedge clk) begin
  if(running && dut.core.kind==4'd1 && dut.core.serial_shift)
   $display("PROBE SHIFT edge=%0d bit=%b", $time/50, dut.core.phase_capture_bit);
 end
 always @(negedge raw_pins[0]) $display("PROBE STARTEDGE negedge=%0d", $time/50);
 // ---- end G5.04 probe ----
"""

def build(spec, out_tb, probe=True):
    base_gen.build(spec, out_tb)
    if probe:
        text = out_tb.read_text()
        assert text.rstrip().endswith("endmodule"), "unexpected TB tail"
        body = text.rstrip()[: -len("endmodule")].rstrip()
        out_tb.write_text(body + "\n" + PROBE + "endmodule\n")
    return out_tb

if __name__ == "__main__":
    import json
    spec = json.loads(Path(sys.argv[1]).read_text())
    build(spec, Path(sys.argv[2]))
    print("built", sys.argv[2])
