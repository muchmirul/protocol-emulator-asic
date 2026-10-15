# G0.03 — Minimal RTL simulation smoke test

## Counter contract (developer-selected teaching fixture)

- Same Tiny Tapeout wrapper, top tt_um_muchmirul_js_challenge, 8-bit count.
- Rising clk edge: rst_n=0 sets count to zero; otherwise increment modulo 256.
- Reset is synchronous and active low; it has priority over increment.
- No initial count is promised before a sampled reset.
- uo_out exposes count; uio_out and uio_oe are always zero (drivers released).
- ui_in, uio_in and ena are ignored. Deselect/reselect is not modeled.
- Simulation clock period is 10 us (100 kHz), retained from the adder test.
  info.yaml clock_hz changes from 0 to 100000 to describe the clocked fixture;
  this is not a measured or timing-closed silicon frequency.

## Run through ChipSim

From the repository root:

```sh
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs design run --project . --target simulation
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs job status JOB_ID --project .
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs job logs JOB_ID --project . --offset 0 --limit 16000
node /home/dev/chipsim/scripts/chipsim.mjs --design .
```

ChipSim uses its cocotb adapter with installed Icarus 12.0 and cocotb 2.0.1.
Tests check only external wrapper pins. Half-cycle Timer waits sample settled
outputs; expected sequence is an integer edge index modulo 256, not RTL state.
Checks cover initial reset/hold, every value through wraparound, falling-edge
hold, mid-count reset without a clock, reset sampling/hold and restart.
Unused inputs/ena vary during counting; bidirectional data/enables stay zero.
VCD is recorded for ChipSim waveform replay, not source-event debugging.

## Deliberate failure

Copy the declared source/test/config files into a new isolated local project.
In that copy only, replace `count <= count + 8'd1;` with
`count <= count + 8'd2;` in src/project.v. Run the SAME ChipSim target and tests.
Require a real expected-output-versus-observed-output assertion failure;
a missing tool, compilation error or missing report is not successful detection.
Keep both traces/logs and the mutated source. Never commit the fault to the
normal RTL. Exact run IDs, source hashes and outcomes belong in saved evidence.

## Limits and review

Counter is not a protocol emulator. This supports reset/test-tool smoke-test
coverage only; it does not complete REQ-008 loading, validity or power-loss
recovery, or REQ-021 project-wide independent verification obligations.
No firmware, loader, program memory, random protocol testing, gate-level sim,
formal proof, physical/electrical checks or silicon signoff is provided here.
Prior adder GDS/precheck results DO NOT cover this changed counter RTL.
Tool/PDK versions and 6x4 allocation stay unchanged. Work is local Git only per
user instruction; do not recreate the deleted GitHub repo or push.
G0.02 acceptance review and G0 gate approval remain open. Task results are
separate from human approval; AI review is assistance, not certification.

## Preferred review: combined RTL/source and waveform debugger

The native cocotb adapter above records waveform evidence, not source events.
For interactive review, the supplementary HDL harness test/counter_debug_tb.v
instantiates the SAME src/project.v and checks reset, counting and wraparound.
It does not replace the positive/negative cocotb acceptance evidence.
The debugging target uses installed instrumented Icarus v12_0, not a dependency
change to the stock Icarus/cocotb regression. No design constants or RTL changed.

```sh
scripts/run-tool.sh node /home/dev/chipsim/scripts/chipsim.mjs design run --project . --target debugging
node /home/dev/chipsim/scripts/chipsim.mjs --hdl-debug evidence/G0/g003-counter-2026-10-15/debug-review/debug.json --view debug --at-event 47
```

Saved capture is complete, 3956 events. Combined view: I; move events: arrows;
F2 switches pane focus; F3 expands the focused pane; 9/2/1 select full source,
hardware or signals. This is recorded event replay, not live statement stepping.
Source highlighting marks process activation, not every executed statement.
This combined terminal view is the user's default review preference going forward.
