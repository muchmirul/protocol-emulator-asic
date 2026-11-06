# G2.01 isolated HDL-first review model v0

**Proposal for owner review.** Not selected ASIC resources/ISA, full G2 evaluator,
protocol pass, formal proof or physical qualification. No archived CPU input.

## Interface and fixed resources
`control_model` in `control_model.sv`; testbench top `tb`. Clock 50 ns nominal.
Inputs: clk, reset, stop, start; row_count[3:0]; cfg_we, cfg_addr[2:0],
cfg_due[7:0], cfg_action[2:0], cfg_operand[7:0]. All synchronous, stable pre-edge.
Outputs: running, done, fault; fault_code[3:0]; tick[7:0], pc[2:0],
state[2:0], row_due[7:0], row_action[2:0], row_operand[7:0];
issue_valid, issue_action[2:0]; pin_value[7:0], pin_oe, effect_valid;
p0_valid, p1_valid; mem_phase[1:0], pending_addr[1:0],
response_data[7:0], dst[7:0], response_valid; loaded[7:0].
One eight-row table (19 bits/row), loaded bitmap; one holding row (19 bits),
8-bit running tick, 3-bit PC, latched 4-bit row count. No circular tick schedule.
Two valid+byte output pipeline stages; registered output byte and OE.
Data memory is 4 constant bytes [00,3C,A5,FF], separate from the table, one
nonpipelined read/response slot. It is a fixed ROM for this proposal, not SRAM.

## Loading and origin
Reset clears execution, bitmap, fault, outputs and pipeline, NOT table contents.
After reset deasserted and while idle (state=0, !done,!fault), cfg_we loads
one row per edge and sets its loaded bit. Loading simultaneous with start is a
fault (code 1). Config write anywhere else is a fault (code 1), not a live patch.
Start latches row_count, requires count 1..8 (code 2), tick=0, pc=0, state=FETCH.
Start when nonidle is a fault (code 1). No row is fetched or dispatched on start.
Next edge tick=1 FETCH samples row0 into holding row; next edge tick=2 HOLD
can dispatch it. tick after the nth post-start edge is n. Guards use tick+1
(the edge being entered), because tick itself is old state. FETCH=1 HOLD=2
DRAIN=3 DONE=4; IDLE=0, FAULT=5. All are explicitly costed controller states.
FETCH occupies one whole edge. After dispatch, next row uses FETCH then HOLD;
minimum two edge gap between issues. Unloaded fetch faults code 3. No prefetch,
free table delivery or implicit wait. HOLD until due is an explicit timed hold.

## Actions and memory
0 NOP (operand must be zero), 1 OUT_IMM (any byte), 2 READ (operand 0..3),
3 TAKE (operand zero), 4 OUT_DST (operand zero); codes 5..7 illegal. Malformed
row faults code 4 at its FETCH. If row due <= current fetch edge, fault code 5
(no catch-up). At HOLD, due < current edge faults code 5; due==edge dispatches.
No sorting, shifting, hidden rounding, bypass or repair. READ only if old
mem_phase==IDLE (0), TAKE only if old RESPONSE (3), otherwise code 6 at issue.
READ at edge k latches address, enters WAIT1(1); k+1 WAIT2(2); after k+2 response
is valid with ROM value; earliest TAKE k+3. TAKE sets dst=old response_data,
returns IDLE; retained data invalid. Response holds indefinitely until TAKE,
but global finite tick bound prevents an unbounded active program.
No same-edge new-response bypass. OUT_DST at edge k uses old dst.

## Effects, end and safety scope
OUT_* at edge k enters stage0; k+1 stage1; k+2 updates pin_value and pin_oe=1,
effect_valid=1 for that edge. This is register-to-register digital latency,
not pin/pad latency. Compiler/preparation must explicitly choose issue=X-2;
controller executes due exactly and does not compensate again. Other actions
have no output effect. Pipeline advances on active edges including DRAIN.
After final dispatch DRAIN, retaining pc at the final row; issue_valid and
effect_valid default to zero every edge (including DONE/FAULT). issue_action is
only meaningful when issue_valid=1. On a fault edge tick/pc/holding row retain
their pre-edge values. Done asserted when old pipeline valids are zero
and mem_phase IDLE. Thus completion is at least one edge after final dispatch
and one edge after last effect. An unconsumed response keeps DRAIN active.
Tick=255 while active => fault code 7 on the next edge, no wrap or catch-up.
The schedule must leave room for drain: final OUT at252 effects254 and finishes
255; final OUT at253 effects255 but faults before completion on the next edge.
No offline whole-table feasibility checker exists yet; runtime catches this.
Fault sets state=5,running=0,done=0,pin_value=0,pin_oe=0,clears pipeline and
memory transaction. fault/code sticky until reset. STOP has priority over all
config/start/scheduled/effect activity, returns IDLE with outputs disabled,
pipeline/memory/execution cleared (including pending_addr,response_data,dst),
retains loaded rows. STOP does not clear a
sticky fault/code: when already faulted it stays FAULT. Reset > STOP > sticky
fault > illegal external controls > tick overflow > fetch/issue faults > normal.
Reset and STOP must cancel a pending effect on that same edge. STOP is a toy
synchronous input; this is NOT full G1 STOP/reset/loader/watchdog/safety design.
Done holds output until STOP/reset/fault; start after done requires STOP/reset.
Checks must be independently hand-derived from this contract, not model code.

## Planned review trace (post-start edge indices)
row0 due2 OUT_IMM A5 -> effect4
row1 due5 READ 2 -> WAIT1@5, WAIT2@6, RESPONSE A5@7
row2 due9 TAKE -> dst A5@9 (response deliberately held at8)
row3 due12 OUT_DST -> effect14 (uses dst from edge9)
row4 due16 OUT_IMM 3C -> effect18; drain completes at19
Fetch edges 1,3,6,10,13. HOLD edges between fetch and due are explicit.
The independent required output endpoints are exactly edges4,14,18.
The table bytes and ROM are fixture choices, not G1 numerical changes.
