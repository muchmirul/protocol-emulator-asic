# Independent narrow A/C scalar defect regressions

**Author/freeze only. Native A/C HOLD. No GO or task acceptance.**

Ten finite public loaded-image cases: five each for A32 and C128. `programs/`
contains the explicit `raw_record_words_hex` source kind authorized by
`root-raw-source-disposition.md`. Even legal GPIO/TX rows use this raw kind.
It is never an assembler fallback. No assembler or DUT command was run here.

## Finite derivation

A fields: OP[31:27], NEXT1[26:21], STAMP0, ARG[19:0].
C fields: KIND0, NEXT1[123:120], ALT1[119:116], OP[115:111], STAMP0,
ARG[109:90], padding0. END01 is the legal second row, self-successor1.
Little-endian image bytes are literal word bytes; NEXT/ALT remain fully valid.

| Case suffix | A row0 | C row0 | First OLD held | Terminal |
|---|---|---|---|---|
| fault00 | b0200000 | 011b0000000000000000000000000000 | 7 / 19 | 7 / 19 |
| fault01 | b0200001 | 011b0000040000000000000000000000 | 7 / 19 | 7 / 19 |
| fault-unused11 | b0200111 | 011b0004440000000000000000000000 | 7 / 19 | 7 / 19 |
| runread-gpio | 08200018 | 01108000600000000000000000000000 | 7 / 19 | 7 / 19 |
| runread-tx-response | 20200000 | 01120000000000000000000000000000 | 7 / 19 | 8 / 20 |

OP16 FAULT permits only11/12/13/18 with unused ARG bits0. Reserved00/01 and
ARG0x111 (otherwise legal reason11 plus forbidden bit8) produce static13,
not an admitted programmable reason. All three fault at first complete OLD held.
No accepted action, PC retirement, payload effect or ordinary stamp is allowed.
The source format helper does not accept or reject instructions; it emits raw bits.

START is tick0. Fetch request1, byte reads2..R+1, assembly3..R+2,
first OLD held R+3 (7 or19). There is no final-fill/response bypass.
For GPIO, initial P0 low/OE1 is legal. Row0 would set high/OE1. Public
rx_re on first eligible edge instead rejects13 and vetoes that GPIO update.
For TX, initialized TX=[A6], legal TX_REQ acts7/19, sets pending1, and
retires PC to byte4/16. On q+1=8/20 the successor fetch request is visible
but public rx_re rejects13. It cancels the OLD pending response without
publishing A6, consuming TX, changing Shift/Driven or creating RX bytes.

Host pulses are fixed `fixture.host_events` schedules only, with explicit
assert/address0 and next-tick deassert records. `after_run_tick:p` means negedge
after p, consumed on decision p+1. No mixed `before_tick`/`public_command_events`
or PC/fire-triggered stimulus. The checker validates every control/address edge.
All scenarios start by clear2, begin, ordered public image writes, optional
single TX write, seal, ARM exact initialized extent/RXcapacity0, then START.
Every terminal records decisionNow into elapsed, freezes offRUN, releases actual
outputs and clears pending validity. The capture retains four tail edges and
16 public RX drain addresses (empty committed prefix => valid0, data may X).
Clock is nominal50ns; settled sample1ps. Front-end consumes OLD actual resolved
pull-up wires. Immediate callbacks start at time0; native VCD must join all pairs
and callbacks through the complete terminal/drain tail.

## Evidence checker

`check_defects.py MANIFEST --case CASE --output RESULT` consumes a completed
producer manifest; checker receipt/log/result is separate, never self-appended.
It validates exact profile, cases/programs/manual images, source/config/expectation
joins, corrected A0e5a6544/C1ff81bd5 source identities, unchanged shared sources,
actual compile source/testbench joins, all79 exact trace widths/bytePC units,
old held/fetch intervals, public controls, action/veto/cancel, terminal/release,
unfiltered absolute clock extent, RX drain, JSONL/VCD/callback correspondence,
eight cost categories and explicit null unsupported/physical costs.

`vendor/` is a read-only exact snapshot, not a moving broad import. Original
smoke helper SHA590ef267...; generic provenance SHA77a9dac3... / testsb167ecc2....
Helper scope remains artifact checking; own finite case expectations are independent.
`finite-ledger.json` binds all ten cases/manual sources. No RTL clone, general
interpreter or general scheduler is used. Reference SV texts are identity anchors
only and are never imported/executed by checker unit tests.

Unit tests fabricate completed manifests, paired JSONL/VCD and isolated corruptions.
They are synthetic sensitivity, **not HDL cases, native passes, bug reproduction or
corrected-source acceptance**. Frozen full sources/authority, source identities,
exact project `.venv` unit command, exit/log and readiness remain external.

## Limits

A scalar RX_PUSH q+1 RUNread after an earlier committed RX prefix is **not ready**
in this suite. C resident worker owns RXcommit/STOP/RUNread; no result is borrowed.
STOP/newfault races and legal FAULT18 are separate common/resident scope.
No exhaustive Cartesian coverage, protocol completion, physical timing, CDC,
asynchronous reset/selection/clock-loss, framed host or silicon proof.
Binary-initialized logic scope, with X/Z retained observationally, not four-state proof.
No G1 constants, reset architecture, ISA or extra Q changed; constants_changed=[].
G2.01 stays In progress; G2 unpassed. Historic smoke results remain exact-old-source
only and are not aggregated with this corrected source suite.
