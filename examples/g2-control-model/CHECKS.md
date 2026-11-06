# Independent bounded checks for control model v0

`control_tb.sv` is authored from `CONTRACT.md`, without reading model source.
It is test stimulus and requirements, not a second hardware model or a parser.
Only declared DUT ports are observed; there are no hierarchical state writes.
All comparisons sample 1 ns after a rising edge, after register updates settle.
The nominal test clock is 50 ns. All driven controls change away from rising
edges. `edge_no=0` means the accepted start edge; edge1 is its next rising edge.
`review_step` is -1 during setup, 0 after settled START, and1..19 after CASE0
edge checks; it remains19 through the final DONE-hold checks. Standard capture
writes `trace.vcd` using `$dumpvars(0,tb)`; instrumentation may capture it too.
This clock and all row/table/ROM values are fixture constants, not G1 changes.

## Cases

Each `CASE=0..14` must print `PASS` and finish normally. Fault cases pass only
when the exact contracted rejection occurs, with safe outputs and retained
pre-fault tick/PC. Every unexpected status/value calls `$fatal`.

| CASE | Independent requirement |
| --- | --- |
| 0 | Full hand-derived19-edge legal trace: loaded bitmap, latched count, holding row, PC, explicit FETCH/HOLD/DRAIN, exact issues2/5/9/12/16, exact effects4/14/18, output stages, READ wait states/held response at7–8, TAKE at9, dst and DONE at19. Checks repeated A5 effect at14 using effect_valid, not only pin change. DONE holds without extra pulses. |
| 1 | READ at2 then TAKE at4 faults6: old WAIT2 is not a consumable newly produced response; no same-edge response bypass. Fault remains sticky. |
| 2 | Five bounded malformed rows fault4 at first FETCH: unsupported action7 and invalid operands for NOP, READ, TAKE, OUT_DST. |
| 3 | Only row7 loaded: row0 FETCH faults3; no free initialization from another loaded row. |
| 4 | NOP due2 followed by OUT due3 faults5 on FETCH3, before a too-late issue. No hidden reschedule, catch-up or holding-row replacement. |
| 5 | READ response A5 is held while OUT_DST uses dst=0; TAKE at9 changes dst, then later OUT_DST produces A5. Response readiness is not a dst bypass. |
| 6 | STOP at pending effect4 cancels it, wins over simultaneous config/start, retains loaded table; restart without reloading reproduces A5 at its relative edge4. |
| 7 | Reset at pending effect4 cancels it, wins over STOP/config/start and clears bitmap; starting without reload faults3. |
| 8 | Raw four-bit counts0 and9 fault2. |
| 9 | Unconsumed response blocks DRAIN through tick255; next edge faults7 without wrap, implicit TAKE or premature done. |
| 10 | Load+start, config while active, and start after DONE each fault1; rejected writes cannot change bitmap. |
| 11 | Second READ at4 while first slot is WAIT2 faults6. |
| 12 | STOP cannot clear fault4; sticky fault beats illegal external controls; reset alone clears it, with reset priority over STOP. |
| 13 | Final OUT due252 effects254/completes255; due253 effects255 but faults7 next edge before completion. Already-DONE tick255 remains done. |
| 14 | Minimum legal issue gap: OUT due2 and4, FETCH3 is explicit; effects4 and6 remain separate. Old effect and new issue coexist at4. |

## Deliberately failed independent requirement

Run `CASE=0, EXPECT_EARLY=1` separately and preserve its nonzero exit/log.
This adds the independent requirement that pin A5/OE already be present at
post-start edge3. The schedule still issues at2, so its two-cycle output path
can only effect at4. The run **must fail atedge3**, not alter/recompile the model,
advance the issue, remove the assertion or silently relax the deadline.
Normal `EXPECT_EARLY=0` requires exact effects4/14/18.

## Scope and integration

No simulator/compiler/ChipSim command was run by the checker author before
handoff. The integrating agent runs native project/tool commands and records
both expected passes and the intentional failure. Use top `tb` and override
integer parameters `CASE` and `EXPECT_EARLY` with the runner's normal mechanism.
The largest trace is bounded to255 active edges; a100 us testbench watchdog
fails stalled stimulus. This watchdog is test infrastructure, not DUT safety.

Covered observations are contract-defined digital edge behavior only. There
is no exhaustive matrix, random/formal proof, compiler/static feasibility check,
parser-range test, physical delay/clock-tolerance test, analog/CDC test, G1
protocol pass or hardware suitability claim. Raw cfg_addr is3 bits: all values
are legal row indices, and no source parser exists to test truncation. Invalid
row_count remains testable because that port is4 bits. Human review and full
G2.01 acceptance remain pending.
