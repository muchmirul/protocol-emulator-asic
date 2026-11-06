# Experimental A/C SCALAR combinational decode

This isolated finite SystemVerilog block implements the shared raw SCALAR decode
from `candidate-ac-control-formats.md` v0 (2026-10-30). It is not a candidate
controller, loaded program, ISA adoption, or G2 acceptance result.

## Inputs → connected combinational wires → outputs

`g2_ac_scalar_decode` has **no stored state, clock, reset, validity, fetch,
loader, scheduler, fault latch, or acceptance output**. The caller supplies raw
`op[4:0]`, `arg[19:0]`, `stamp`, `next_row[5:0]`, `alt_row[3:0]`, and
`committed_bytes[8:0]`. `C_SCALAR=0/1` and `STORE_BYTES=128/256` are fixed
elaboration parameters, not runtime controls. The caller separately validates
the surrounding C KIND, scalar padding, held-valid and lifecycle. A ignores ALT.
C requires NEXT[5:4]=0; ALT is its actual LOOP/BRANCH target.

Old-value inputs are `observed[7:0]`, `flag`, `loop0/loop1[4:0]`,
`cmask/cvalue[7:0]`, `tx_consumed/tx_initialized[4:0]`,
`rx_count/rx_capacity[4:0]`, `nbit[3:0]`, and `collect`. These are ordinary
combinational inputs, not initialization/injection ports into a candidate.

Connections:

- OP selects an allowed ARG bit mask and extra encoding comparisons. OR of
  nonzero unused bits, reserved OP, and violated comparisons is `static_illegal`.
- A row times 4 or C row times 16, plus a whole record, is compared with committed
  extent using **11-bit** arithmetic. Nonzero/aligned length at most STORE_BYTES,
  NEXT, A LOOP/BRANCH target, and C ALT on **every record** form `static_bounds`.
  Even unused/untaken/terminal successors are checked. C's raw six NEXT bits are
  not truncated before the bound comparison; its upper-bit violation also feeds
  `static_illegal`. These independent flags may both assert. The consumer chooses
  any reason/priority, and when to inspect them.
- ARG[4:0] selects the old condition. `condition_value` applies ARG[5] inversion
  **only for CMP, BRANCH, WAIT**. Its value on other OPs is not an action request.
  ARG[3:0] independently selects `shift_bit`; meaningful only when needed.
  Reserved/nonbinary essential selectors give native `x`, not fabricated data.
- `next_row_wire` directly carries NEXT. `branch_row` is ALT for C; A uses
  ARG[6:1] for LOOP and ARG[11:6] otherwise (only LOOP/BRANCH use this wire).
  `successor_row` selects branch on old condition, LOOP target on old count>1,
  otherwise NEXT. Old LOOP=0 is a **dynamic consumer fault**, not static decode.
- `is_timer_bypass` is exactly OP0F..13. `is_wait`, `is_end`, and
  `is_programmed_fault` identify OP14/15/16 even for an illegal encoding.
  No classification grants permission to execute.

No duplicated operand bundle is added: consumers use their original `arg` slices
and `op/stamp`, plus the selected values/successor wires above.

## Raw encoding legality table

Allowed ARG mask is hexadecimal, 20 bits. Every bit outside it must be zero.

|OP|Allowed ARG mask|Additional encoding rule|
|--|--|--|
|00 NOP|00000|none|
|01 GPIO|0001f|none|
|02 ROUTE|0003f|mode ARG[4:3] !=3; active ARG[5] requires mode !=0|
|03 LIT_LOAD|001ff|none|
|04 TX_REQ|00000|none|
|05 TX_LOAD|00001|none|
|06 DRIVE|00001|none|
|07 SHIFT|0001f|source ARG[3:0] <=10|
|08 RX_PUSH|00000|none|
|09 DROP|00000|none|
|0A CMP|0003f|condition ARG[4:0] <=18|
|0B CMASK|0ffff|ARG[15:8] & ~ARG[7:0] ==0|
|0C LSET|0003f|ARG[5:1] in 1..16|
|0D LOOP|0007f A / 00001 C|C embedded target ARG[6:1]=0|
|0E BRANCH|00fff A / 0003f C|condition <=18; C ARG[11:6]=0|
|0F TABS|fffff|STAMP=0; zero encodes statically|
|10 TEVT|fffff|STAMP=0; zero encodes statically|
|11 LIMITABS|fffff|STAMP=0; zero encodes statically|
|12 LIMITEVT|fffff|STAMP=0; zero encodes statically|
|13 TCLEAR|00003|nonzero; STAMP=0|
|14 WAIT|fffff|condition <=18|
|15 END|000ff|reason exactly 01 or 02|
|16 FAULT|000ff|reason exactly 11,12,13 or18 (hex)|
|17 WCFG|fffff|ARG[19:1] in 1..524287; STAMP=0; **not** timer bypass|
|18..1F|none|always illegal|

Condition codes: 0 false; 1 true; 2..9 Observed[0..7]; 10 flag;
11/12 loop0/loop1==0; 13 tx_consumed<tx_initialized;
14 rx_count<rx_capacity; 15 `(observed & cmask)==cvalue` (empty valid mask true);
16/17 loop0/loop1==1; 18 nbit==8 && collect; 19..31 reserved.
Shift sources: 0 constant0, 1 constant1, 2..9 Observed[0..7], 10 flag;
11..15 reserved. No source-valid or missing-response decision is made here.

## Boundaries and pending owner choices

This decoder does **not** decide when a resident illegal row is checked, including
while Now<D. It does not implement C PHASE ORIGIN0 timing or choose the pending
missing-gate fault edge. No arming legality (Now/old E/D/L, rearm, overflow), WAIT
D/L guard, pin policy, byte source validity, nbit guards, loop exhaustion, count
extent guard, global veto/reason, or fault acceptance is implemented. Timer zero
is encoding-legal even when a later arming action would reject it.

Native four-state values are retained with ordinary SV operators and selector
`case` defaults of x. Correctness claims are for binary inputs only; a few x/z
retention probes are diagnostics, not a four-state or physical proof.

## Unit test and evidence

`tb_ac_scalar_decode.sv` instantiates A/C at both store sizes. Hand-authored masks
and expected values are independent of assemblers; no production Python behavior
model, private force, hierarchical DUT write, loaded candidate, or acceptance test
is used. It observes outputs only. Coverage, source identity, frozen commands,
exits, logs, native VCD, tool versions and retained failures are recorded in the
private `ac-scalar-decode-*` evidence directories and result report. Before every
compile, SV/TB/this README/tool wrapper and authority identity are frozen anew.
No reset/ChipSim/formal/synthesis/physical work is part of this unit experiment.
No approved constant is changed. Choosing the prescribed finite parameter values
is an experimental implementation assumption, not a resource-budget approval.
