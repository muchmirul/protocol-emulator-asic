# ChipSim timing lessons

Isolated teaching fixtures for G2.01. These do not change the active ASIC RTL,
G1 numerical limits, or select a candidate/evaluator backend.

Start with input sampling:

```sh
chipsim --hdl-debug /home/dev/protocol-emulator-asic/examples/g2-state-demo/input/input.session.json --view debug
```

Use a large terminal (140 columns by 56 rows if possible).
Press **C** to advance to the next settled clock step. Ordinary N/right moves
one simulator event, not one full clock. The review_step signal is a testbench
viewer marker sampled 1 ns after the edge, not implemented chip state or an
extra chip cycle. Press 1 for signals only; I returns to source + hardware +
signals. q quits.

Input: watch raw_pin=1 travel s1 -> s2 -> captured over three edges. The
fixture then sends a 0 through the same path. Capture is always enabled.
The six expected states are 100, 110, 111, 011, 001, 000 for s1,s2,captured.

Memory: a separate lesson under memory/ shows request, fixed response delay,
consumption, and a response held stable until the consumer takes it.

Assumptions: 20 MHz nominal digital clock; synchronous active-high toy reset;
clean external samples. This illustrates digital register scheduling, not
metastability, real pad timing, actual SRAM latency, area, formal equivalence,
full G1 safety, or protocol completion. All resource counts/delays are
illustrative. Source HDL and fixture assertions execute in the actual
instrumented Icarus backend through ChipSim. Sessions replay those results;
changing code/inputs requires a new explicit run.
