# Residual watchdog independent authoring — A32/C128

Status: **authoring only / adapter BLOCKED / no native permission / no acceptance**.
Own files only under `ac-execution-independent/residual/watchdog/` and the matching
root evidence directory. No DUT source, assembler, compiler, runner, imported
project Python, native outcomes, worker expected values or old checker logic was
read or executed. The public old trace schemas were read for field names/widths.

## Authority read in full

- Entire residual-class-authoring brief and root raw-source disposition.
- Exact candidate A/C control formats, integration preimplementation profile.
- Public fixture interface, fixture lifecycle qualification, superseding fixture
  clarifications, elapsed terminal-edge clarification, TX count clarification and
  PC byte-address correction. The original/common public trace schemas and public
  independent README establish observable names, widths, timing and passive case
  envelope. The cold-last case and scalar programs were inspected only for that
  existing envelope/official assembler-schema style, not to copy outcomes.
- The profile and format remain experimental, not architecture/ISA approval.

## Two minimal legal programs; no raw source

A32 has exactly one `NOP NEXT=0 STAMP=0 ARG=0` word: `00000000`, four
little-endian zero bytes. C128 has one `SCALAR KIND=0 OP=NOP NEXT=0 ALT=0
STAMP=0 ARG=0` descriptor with all low90 bits zero: 32 hex zero digits,
16 little-endian zero bytes. The program JSON uses the ordinary official
assembler input schema. No assembler is called or claimed accepted here. The
manual bytes are independent literal encoding from the format, not assembler
output. Raw-source permission is unnecessary and is not reused.

Both are elaboration capacity128/entry0, initial value00/OE01/driveallow01,
open-drain00, TXextent0/RXcapacity0; no TX writes, RX publication, host commands,
STOP or peer events during RUN. PullupFF is explicit, unchanged from the original
public smoke fixture; peer value/OE00. Thus actual RUN pins00/OE01 resolveFE,
then terminal masked pins00/OE00 resolveFF. Observation is the registered actual
wire, not peer intent or a release-equals-high shortcut.

## Finite arithmetic from the public fetch contract

Let R=4(A) or16(C), g=R+3=7/19, W=2,000,000. START makes PC0 and elapsed0,
without fetch clear. First RUN request is t=1. Request q=1+kg reads lanes0..R-1
at q+1..q+R, assemblies at q+2..q+R+1; finalfill's settled held-valid cannot act
on that edge. NOP acts q+R+2=g,2g,... strictly less than W. Its only accepted
ordinary instruction effect is control retirement; no STAMP or datapath action.

`2,000,000 = 285,714*7 + 2 = 105,263*19 + 3`.

|branch|NOP count|last NOP|request count|last request|terminal old fetch|
|---|---:|---:|---:|---:|---|
|A32|285714|1999998|285715|1999999|busy1,issued0,assembled0,response_valid0|
|C128|105263|1999997|105264|1999998|busy1,issued1,assembled0,response_valid1,lane0,data00|

At terminal W, elapsed safety bookkeeping becomes W, RUN0/fault1/done0/reason10hex
and pins actual value/OE00. New fault veto suppresses all ordinary and automatic
effects. Image/serial pending valid bits cancel. In C, lane0 is a real old valid
image response at W and must not promote under veto. In A, the next fetch exists
but no old response is valid. Later run_ticks/status/reason freeze; the next20
edges contain four terminal-tail clocks and sixteen empty invalid RX reads.

The exact pre/post fetch formula and validity masks are in `adapter-contract.json`.
Inactive lane/data/counters/held word have no invented clearing rule. Expected
pre/post maps omit unpromised inactive values, not wildcard x/z. Full actual
4-state traces must retain them. Combinational settled post values refer to the
next decisionNow: post W-1 can already show watchdog reject/veto1 while status
is still RUN1; this is not an earlier terminal. No terminal post Now value is
assumed offRUN. Terminal post run_ticks=W is mandatory.

## Prescheduled calendar; no DUT-selected capture

Edge IDs are **1 based**. Posedge1 is25,000ps and settled sample25,001ps;
`time_ps = 25001 + (edge_id-1)*50000`. clear1,2; begin_load3; byte i at4+i;
sealR+4; armR+5; STARTR+6. There is no extra idle. A START10, C START22;
RUN tick t has global edge START+t. Every loading/START edge is paired.

Choose before native: first200 RUN edges, last64 RUN edges W-63..W, every
100,000th RUN edge, last NOP, W-1 and W, all4 tail and all16 drain edges. Union
and sort, never inspect PC/fire/fault/response to select a sample. A has313 paired
edges, C325; total native clocks are2,000,030 /2,000,042. All time0/immediate pin
callbacks remain unfiltered (including all same-time intermediate4-state tuples).
Full VCD includes the clock and all public/debug signals continuously from time0
through last settled drain edge; no dump windows/dumpoff/clock decimation.

## What is and is not proved

These are frozen static expectations, **not executed evidence**. The independent
checker must remain a bounded-landmark/artifact-join proof, **not** claim a full
independent2M-edge proof. Native every-old-RUN assertions provide a separate full
2M-edge check. Exact standard group names are elapsed_run_epoch,
no_earlier_terminal,pin_serial_timer_hold,fetch_pattern_bounds,pending_cancel_tail.
Every group counter evaluates2,000,000 oldRUN edges, including terminal; the last
also checks20 tail edges. Failure/unknown is fatal and counted, never silently
skipped. See the contract's per-group predicates and check-count matrix.

The native receipt must bind full assertion/testbench source SHA, raw group/count/
failure logs and the actual simulation command stdout/exit. Allsource/includes,
adapter and inputs must be frozen before any project command, then exact-attempt
root GO is still required. All raw callback records are retained. VCD may join
only the last tuple at a timestamp; it cannot prove same-time delta causality.

## Open blockers and unchanged constants

No long-run adapter, full continuous VCD, native assertions or source/log/exit
bound receipt was created here. The currently unsafe long-dump-window route is
not accepted. No native command/test/compile/assembly/import was run by this
worker. No prior outcomes are credited. Root GO and adapter compliance remain
blocked. No false GO or acceptance is declared.

Constants changed: **none**. W2M, period50ns, settled1ps, record widths32/128,
capacity128 and gaps7/19 are taken unchanged from authority. Assumptions made
explicit: public synchronous/ideal conditioned fixture, fixed pullupFF, no peer
or host activity in RUN; no physical/CDC/reset/host-framing/silicon qualification,
no256-capacity coverage, no other instructions or full protocol mapping claim.
