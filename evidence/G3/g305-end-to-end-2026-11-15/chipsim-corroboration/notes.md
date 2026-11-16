# G3.05 chipsim corroboration — S2 golden flow (B16 RTL)

chipsim workbench: /home/dev/chipsim-projects/mcp-workbench (managed Icarus 12.0)
Candidate: 4a8c10a0-0262-4001-a61b-3b74dcb25fde (label g305-e2e-s02-corroboration)
Job: 1310fdd1-46b8-4320-a9bd-eeb5e88c1b1f (requestId g305-s02-corrob-07) — state **completed**, no diagnostics.
Earlier jobs in the same candidate (documented failure sequence):
  - g305-s02-corrob-01: failed "HDL debug: process event lacks an elaborated process" (debug capture on TB with tasks/initial)
  - g305-s02-corrob-02: failed "VCD exceeds 512 declared signals" (full $dumpvars(0,tb) = 513 signals)
  - g305-s02-corrob-03: failed "VCD exceeds sample/signal inspection limits" (scoped 24-sig full-window dump)
  - g305-s02-corrob-04: same sample/signal limit (debug:false, waveform null still inspected)
  - g305-s02-corrob-05: simulation passed (all FRAME crcok=1) but "ENOENT .../trace.vcd" (no dump at all)
  - g305-s02-corrob-06: windowed dump with run_ticks -> sample/signal limit (run_ticks = 29,115 changes > per-signal sample cap)
  - g305-s02-corrob-07 (final): windowed $dumpon/$dumpoff around the run phase, run_ticks excluded -> **completed**

Final run configuration (tb-chipsim-sim.project.json / tb-chipsim-chipsim.design.json / tb-chipsim-g305_s02_tb.sv):
  hdl adapter, debug:false, waveform trace.vcd, 21-signal scoped dump, $dumpoff at t=0,
  $dumpon at run start (frame 20/START accepted), $dumpoff before $finish.
  RTL: B16 host 08699ef5ec52b919... + 5 core files (hashes in result.json) — identical to the
  frozen G3.03 copy and the worker's rtl/ dir.
  TB: worker's out/s02-golden-flow/tb.sv (sha unchanged) with the VCD window patch above;
  all in-TB checks retained (24 frame CRC checks, budgets, $fatal protocol guards).

Result (job-log.txt):
  24/24 frames crcok=1 (all budgets ok), RUNSTART tick=1238,
  WAITEND wt=29115 ticks=29113 tx=16 done=1 fault=0 (identical to native run),
  PIN post-done / post-stop: oe=00 raw=11111111 (released, pullup High), hrdy=1.
  $finish at 1522250000 ps. result.json: simulation.ok=true, error=null.

Independent pin-level decode of trace.vcd (parent-written decoder, not the worker's checker):
  UART 8N1 MSB-first on raw_pins[0], G2.04-verified grid (bit=174 ticks, period=1816,
  SOFF0/SOFF/TOFF0/TOFF = 212/155/1642/1585, RUNSTART anchor), 50 ns clock:
  decoded 00 FF A5 5A 0F F0 81 7E 3C C3 55 AA 01 FE 2D D2 = expected 16/16 MATCH.
  (Same decode on the committed native VCD: 16/16 MATCH.)

Verdict: S2 golden flow corroborated on the chipsim-managed toolchain; RTL behavior
identical between native iverilog (worker run) and chipsim-managed iverilog.
