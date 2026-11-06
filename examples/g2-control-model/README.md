# Minimal control-table / timing-controller review

**Isolated proposal for G2.01 review, not the active ASIC or a selected candidate.**
SystemVerilog describes fixed hardware. The loaded rows change its controls,
not its fabricated paths. No A/B/C decision is made by this model.

Read [CONTRACT.md](CONTRACT.md) for exact ports, old-state edge semantics,
loading, finite resources, fault priorities and limits. Independent tests are in
`control_tb.sv`, authored from that contract without reading the model RTL.
`CHECKS.md` lists exercised cases. This separation is not human certification.

## Review one concept at a time

1. **Timing:** an output issued at edge 2 passes through two stored stages and
   reaches the output register at edge 4. Desired edge 4 minus known two-cycle
   model latency gives the explicitly loaded issue edge 2. The controller does
   not subtract that latency again.
2. **Memory:** READ at edge 5; WAIT2 at 6; response A5 becomes valid after 7;
   response holds through edge 8; TAKE consumes it into `dst` at edge 9.
   Visibility after edge 7 does not make it available before that same edge.
3. **Use:** OUT_DST issues at edge 12 and produces a separate effect at 14.
   A final immediate 3C output issues at 16 and appears at 18; done follows at19.

These edge numbers are relative to start, not absolute simulation timestamps.
The testbench's `review_step` changes 1 ns after the edge for settled review;
that marker/delay is viewer/check fixture data, not chip hardware or extra cycles.
The source/RTL pane shows elaborated digital hardware, not synthesized gates.
The RTL names 253 stored bits including table, loaded bitmap, holding row,
controller/timer, pipelines, output, memory control/data and trace pulses; this
is an inventory, not a mapped cell/area result. The data ROM is constants and
read mux logic; loader/testbench machinery is not an implemented chip host.

## Small loaded control table (fixture, not an implemented compiler)

| Row | Issue edge | Action | Operand | Required registered effect |
|---|---:|---|---|---|
| 0 | 2 | OUT_IMM | A5 | output A5 at 4 |
| 1 | 5 | READ | address 2 | response A5 after 7 |
| 2 | 9 | TAKE | 0 | dst A5 after 9 |
| 3 | 12 | OUT_DST | 0 | output effect at 14 |
| 4 | 16 | OUT_IMM | 3C | output 3C at 18 |

Rows have due[7:0], action[2:0], operand[7:0]. A real synchronous fixture writes
one row per edge while idle. Start latches row_count. Table fetch takes an edge,
then a holding row waits for its due edge. No free fetch or automatic repair.
There is no host compiler/source parser, automatic calibration, qualified timing
profile, arbitrary routing, conditional wait instruction or protocol checker.
The independent bad-deadline run requires A5 at edge3 and must fail, rather than
silently moving the action. Other negative tests expect explicit model faults.

## Assumptions and limits

Illustrative choices: eight table rows, 19 bits each; 8-bit due/tick; two output
pipeline stages; 8-bit output/dst; four-byte constant data ROM; one read slot;
synchronous high reset and STOP; nominal 20 MHz. These do not change G1 or select
actual ASIC resources/encoding/latency. Tick overflow faults, never wraps.
Only stable binary controls/configuration are exercised; no analog/X safety,
CDC/metastability, pad/board/PVT, electrical timing or physical fit claim.
A real uncertain delay [2,3] issued at8 gives effects10..11: it does not fit an
exact-edge10 requirement. This fixed-latency model does not simulate that path
or establish a physical delay profile. Full G1 reset/STOP/watchdog/loader safety
and UART/SPI/I2C checks remain work. Formal, synthesis and physical runs are not
performed here. Three-candidate scope and actual architecture remain open.

Use the saved `timing.session.json` first, then `memory.session.json` in ChipSim.
**C** seeks the next settled clock step; **0** rewinds; **I** combined view;
**1** waveforms; **Space** plays/pauses raw recorded events; **q** exits.
Sessions will be created only after successful real HDL capture.
