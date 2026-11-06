# G2.01 semantics proposal — DRAFT, not approval

Date: 2026-10-18. Read-only review; no project changes, builds or tests. Scope is
three bounded evaluation candidates and evaluation method only. No protocol
mapping, architecture/ISA selection, fit result or hardware capability is claimed.
The task acceptance supplied by the parent is: common approved assumptions;
observable pin events, stalls, memory latency and total costs; a trace-capable
harness plus explicit parameter/operation definitions. I have not read Notion
directly. This note alone does not satisfy that deliverable: no harness exists.

## 1. Small owner decision before executable comparison

**Recommended question:** approve a Python external cycle evaluator for A/B/C,
with independent data/timing/fault checkers, and short, separately recorded HDL
examples in ChipSim's combined source/RTL/waveform view; or require HDL-only
candidate evaluation now? This selects an evidence method, not an architecture.

| Method | Benefit | Material limit / cost |
|---|---|---|
| External cycle evaluator + separate checks + short HDL review (recommended) | Cheap explicit state/latency exploration and long bounded traces before RTL; no need to abuse ChipSim JSON | ChipSim cannot source-step Python as HDL. Python trace/VCD is a cycle projection, not a combined HDL source recording. Every later HDL candidate needs equivalence/correspondence evidence; evaluator state bits do not establish synthesis area or Fmax. |
| HDL-only candidate models + independent checks | Real HDL old/new scheduling and combined ChipSim review for each model | More prototype RTL and tool/runtime work before selection; behavioral HDL still does not prove realizable area/timing. A shared RTL template is not an independent oracle. Long debug recordings may hit limits; keep full ordinary logs and short diagnostic captures. |

Do not quietly call an external Python run a ChipSim combined-source review.
Conversely, the user's review preference does not itself require implementing all
candidates in HDL before comparing semantics. Owner approval of the recommended
method should explicitly accept this distinction. If HDL-only is chosen, do not
maintain a second full Python candidate executor merely for convenience; keep
independent contract checkers. Neither choice warrants a ChipSim engine change.

Why not stock ChipSim models/JSON: built-in timing is normalized, not cycle
accurate [C3]; JSON actions execute sequentially and transitions observe earlier
actions, not HDL nonblocking old state. JSON has no implicit instruction/memory
or concurrent-machine model; 64 states, 128 registers and 10,000 ticks per case
are unsuitable as the primary full comparison mechanism [C1]. The approved RUN
limit alone is 2,000,000 cycles. JSON can illustrate a bounded scenario only if
explicitly labeled. A reviewed custom JS model would be another implementation,
not an automatic cycle-accurate backend.

Safe now: draft this common contract, instance-manifest schema, operation names,
trace columns and hand-derived edge examples. Do not implement executable models,
assembler/image format, RTL or synthesis projects until the method decision.
Only owner-visible architectural assumptions that affect cost or feasibility
should be fixed next; do not make a large questionnaire of encoding details.

## 2. Common bounded comparison contract

Preserve [R1-R4]: one active instance; all eight generic uio; synchronous dedicated
host; preload/run/drain, no host streaming; TX16 and RX16; nominal 20 MHz ±100 ppm;
128- and 256-byte image points; 256-bit initial execution-state allowance; total
mapped standard-cell objective 40% of usable area. These are provisional targets,
not capacity/Fmax/area achievements or reasons to hide a useful budget mismatch.
No UART/SPI/I2C dispatcher, automatic protocol decoder, bus-clear engine, special
ACK detector or new held-out protocol is added.

A comparison instance must bind the following **before** a scored trace: image
capacity P (128 or 256 bytes); fetch width F bits; instruction/descriptor lengths;
number N of 8-bit private data registers; 8-bit TX/RX shift-state count; 16-bit
programmable short interval/count representation; PC and address width;
branch/entry rules; read latency and ports; simultaneous action capabilities;
frontend synchronization/filter rule. Unbound parameters mean DRAFT, not a tested
candidate. A and B use identical values except B's explicitly charged effect
fields/logic. C's different registers and descriptors must be fully listed,
not forced into a fictitiously identical CPU organization. No extra scratch RAM
is assumed. All unused/reserved encoding values are invalid, not free operations.

**Suggested fair first memory scenario (not selected technology):** separate
immutable image and TX stores and append-only RX store; one image read port,
one TX read port, one RX write port; registered reads of latency one edge;
8-bit TX/RX access. Fetch width F must be explicit, since a wide descriptor bus is
not free. A second, separately labeled combinational-read scenario is legitimate
if applied to all candidates and costed separately. Never combine its cycle count
with a synchronous macro's area estimate. A real shared/serialized memory may be
compared, but its arbitration, port conflicts and delay must replace this scenario.

## 3. Exact edge and memory rules to adopt in every model

Let edge k transform pre-edge state S[k] into S[k+1]. Trace edge k contains both.
Inputs used for synchronous decisions meet the declared sample rule before k.
All architectural operands, predicates, old pin bits, shift bits and timer flags
read **S[k]**. Compute tentative updates, validate every requested side effect,
apply lifecycle priority [R5 §3], then commit once. No effect reads another
effect's newly written value on that edge. A declared bypass is an additional
capability and cost, never implicit. The only intentional post-priority view is
the coherent host STATUS snapshot required by G1.

A legal simultaneous pin/shift example is: drive the old shift-register outgoing
bit, shift in the old observed input, decrement the old interval, and update
control; all changes carry the same edge number. The new shifted bit cannot be
driven until a later action. Pin-drive/OE updates are registered at the edge and
visible digitally after that edge, not mysteriously one extra clock later. Pad
propagation and thresholds are separate bounded physical terms.

For a registered memory read launched at edge k, data may be consumed no earlier
than edge k+1; the memory output is stable in the interval before that consuming
edge. Show request and response edges separately. No latency-zero response and
no extra undocumented register stage. Instruction execution may consume a
previously returned fetch and launch the resolved next fetch at one edge only
if the declared datapath supports that path. Otherwise record the extra edge.
Initial fetch, taken branch, multiword decode, operand access and entry into a
new descriptor all pay the declared ports/latencies. No free predecoded image,
unlimited prefetch, implicit cache or untimed C descriptor selection.

Bounds/opcode/entry checks precede access or visible execution effects. Image
fetches must remain wholly inside the committed extent and legal executable
ranges; branch targets must be valid boundaries. No PC/address wrap grants
access. TX reads require initialized unconsumed data; consumption increments
only when the byte is accepted into architectural operand/shift state, not on a
speculative read. RX writes append exactly one explicitly committed complete
byte, never a partial shift word, and check capacity before writing. A framing
check may precede the explicit RX commit; the hardware does not know UART.
Host access cannot stall the core or steal critical ports during RUN [R3].

A stall holds PC/control and pending transactional effects. No replayed pin write,
TX consume or RX append. Frontend sampling, independent watchdog and STOP remain
live; explicitly enabled autonomous interval state also advances on every RUN
edge. A generic wait checks its condition every edge without refetching or
repeating entry effects. Pending effects requiring a memory operand commit only
when all operands are valid; no partial B packet or C action is exposed.

## 4. Inputs, pins, conditional response and timers

All candidates use the same declared input frontend, regardless of whether a
pin is driven. A minimal **unqualified digital scenario** is two flip-flops:
`s1'=wire_before_edge`, `s2'=old_s1`; candidate decisions use `old_s2`. This has
phase-dependent latency, not zero-cycle wire access; a wire change just before
edge k is usable at k+2. Reset stages to zero; no claim of metastability MTBF or
I2C spike rejection follows. If a filter or timestamp path is used, give its
exact equations, initial state, min/max delay and all storage/cost. A later
mapping must meet [R2]'s SPI/I2C path budgets with pad/board terms and clock
corners. Two-flop-only traces cannot certify Fast-I2C's ≤50 ns spike suppression;
this remains an explicit qualification gap, not a free ideal conditioned input.

Conditional operations use old observed levels/flags or an old latched sample.
No analog edge, freshly returned unscheduled input or future state is consulted.
If an edge condition is offered, define it as old observed level versus a stored
previous observed level, and count that register. If an event latch is offered,
define set/clear conflict priority and cost; do not add an implicit interrupt
queue. In A a decision/control action and later output action are distinct. In
B/C one declared event may select a whole effect packet; the old predicate picks
one packet, with no second transition or unbounded combinational chain. Record
wire-change, observed-change, decision and pad-command edges separately.

Pin state is `(value[7:0], oe[7:0])`, with committed allow/OD masks [R3]. For a
masked write: `new=(old & ~mask)|(requested & mask)`, independently for value/OE.
Check the whole proposed result before committing. Forbidden enabled pins or
OD enabled-high cause PIN_POLICY before any update. Initial masks/values apply
atomically on RUN entry, with no first program operation on that same entry edge.
Externally resolved input is distinct from own drive: OE=0 means release, not
logic high; pulls/contention/thresholds are environment/physical models. Never
infer received input solely from own output.

Use a common short-interval mathematical contract, not a chosen counter circuit:
arm with N in 1..65535 at edge a, clear its event, and declare it due at a+N.
It cannot fire at a. A due event stays latched until consumed/rearmed; exact
width/encoding of remaining count, armed/due bits is charged. Arm-zero is illegal
in this proposed operation, avoiding a zero-delay combinational chain. Rearm
suppresses the old pending due event for the next state but cannot erase an
already-detected timeout. A normal due event is visible to same-edge action
selection as `armed && old_remaining==1`; that rule is explicit, not a read of
new state. If both consume/rearm occur, rearm determines next timer state.
No periodic reload or arbitrary number of timers is free.

Bounded wait started at edge a counts subsequent waiting edges; timeout on a+N
wins over a condition first observed on a+N. Use N=22000 for required short wait
bounds. RUN entry sets elapsed=0; edges a+1 through a+2000000 advance it even
under stalls, with timeout winning same-edge completion. Preserve host timeout
and service rules exactly as [R3/R5], including host progress winning its own
no-progress expiration. Short interval is not the independent 21-bit watchdog.

## 5. Minimal candidate distinctions — operation algebra, not an ISA

| Candidate | Minimum bounded semantics | What is not implied |
|---|---|---|
| **A: sequential instruction engine** | One control stream. At most one primary primitive retires per edge: private-register move/bitwise/test, pin write, synchronized input capture/shift, generic branch/count, TX fetch/RX append, interval arm/wait, or explicit normal termination/program-requested fault. A shift and a pin update require separate primary operations. Timers/frontend/watchdog advance as defined above. | No instruction format, specific register count, one-cycle instruction promise, hardware protocol state, or free conditional output. |
| **B: same engine with concurrent pin/shift/timer effects** | Same PC, registers, memory, tests and primary control as A. One retired instruction may additionally request **at most one** masked pin update, **one** shift/capture update and **one** short-timer arm/consume update on that same edge, with one old-state predicate gating the packet. Field legality/destination conflicts are checked before all effects. At most one write to each destination; conflicts are ILLEGAL_EXECUTION, not assignment-order winners. | No independent second thread, background byte engine, extra ports or same-edge new-bit forwarding. More effect encoding/decode/state is charged. Instruction-stall edges do not emit its packet. |
| **C: configurable timer/shifter sequencer** | One active descriptor/state; same generic pin bank, observed input, bounded TX/RX and short timer primitives. A descriptor defines a bounded wait/predicate, one B-sized atomic effect packet, and bounded next-state selection. At most one state transition/action packet per edge; self-transition is allowed and pays its explicit rearm/fetch rules. Generic count/shift/bit tests and TX/RX access only; no general-purpose CPU ALU is presumed. | No unlimited table entries, parallel sequencers, protocol-specific ACK/START/STOP logic, free predecoded table, free memory transfer, free timer reload or instantaneous next-descriptor execution. A conditional response is a generic event/next-state/action rule. |

These descriptions distinguish candidates without declaring a winner or a binary
instruction set. Bind actual widths/counts/fetch rules before implementation; do
not claim measured image size from these symbolic operations. For C, descriptor
arrival after a due event holds that event pending; it does not retroactively emit
an on-time output. That delay must remain in the trace and critical path.

## 6. Reset, faults, encoding and required observability

Apply all [R5] lifecycle/priority rules unchanged: asynchronous reset/selection
mask OEs; synchronized reset release; START final-response-nibble epoch; STOP
next-edge precedence; independent timeout; invalidation/recovery. No RAM-wide
reset. Each RUN zeroes documented private control/register/flag state and cancels
pending reads/actions/events; only initialized TX and committed image are inputs.
Illegal execution/access/policy or buffer overrun suppresses **all** ordinary
side effects on that edge, including a coincident RX byte. Release outputs,
retain only the prior complete RX prefix, mark partial and invalidate as G1
requires. Normal termination is explicit; generic hardware cannot prove a loaded
program already emitted a legal protocol terminal waveform. Independent checks
must do that; no automatic protocol finish is added.

Each instance needs an explicit byte serialization and legality table before
image-size comparison: executable/data regions, opcode/tag widths, parameter and
address fields, immediate expansion, descriptor lengths, endian/alignment,
branch representation, padding and entry validator. Serialized operands/tables
resident during RUN count toward P; never place C configuration in a free host
side file. BEGIN metadata/pin-policy storage is separately costed common hardware,
not free image bytes. A Python integer/list, IR object or HDL constant array is
not a physical memory implementation or byte encoding. Do not charge a packed
software encoding while assuming all fields are parallel predecoded hardware
without including expansion state/logic and load latency.

Report logical image/TX/RX/staging bits; all private state and controllers;
frontend/pin/masks; loader/CRC/status; timer/watchdog/reset/clock; memory width,
ports/technology and expansion storage; mapped cells/macro footprints when later
measured. Timers/shifters belonging to B/C execution are not exempted from the
256-bit allowance by renaming them GPIO support. Common support and candidate
execution state remain separate but both enter whole-system cost. Report budget
mismatches rather than silently change constants. Python traces supply no area,
critical-path or physical evidence by themselves.

Minimum cycle record: candidate/parameter/image/stimulus hashes, edge/time basis,
old/new lifecycle and PC/control; fetch/decode/retire; memory request/address/data/
response; stall and cause; old/new relevant registers/shifts/timers; wire and
observed inputs; predicate; requested and committed pin value/OE; TX consume/RX
commit with counts; fault reason/priority; elapsed watchdog. Multiple committed
pin bits/effects share one edge identity. Include no-change actions and rejected
effects, not only pin transitions. Produce sparse logs plus independently
checkable summaries; do not require a full 2,000,000-edge HDL debug recording.

ChipSim combined review must retain an instrumented HDL `debug.json` with source
snapshots and event identity [C2]. A process activation may precede its deferred
signal update: inspect settled after-edge state, not the first event at the same
time. VCD export discards intermediate same-time event/source/delta information;
it is not event-equivalent proof. Debug limits/partial recordings must stay visible.

## References and limitations

- [R1] `/home/dev/protocol-emulator-asic/docs/g1-approval.md`, decisions 1–6 and G2 handoff: authoritative provisional approval, no chosen architecture/ISA/memory/physical result.
- [R2] `docs/workloads.md` §§3, 5.3, 6.2, 6.4 and retained G2 timing risk: clock/watchdog, hard SPI return path, Fast-I2C filtering and observation compensation.
- [R3] `docs/interfaces.md` §§3, 5–6: host handshakes/START, opaque image and entry legality, pin policy, deterministic RUN initialization, capacities and no host/core timing interference.
- [R4] `docs/resource-budgets.md`, binding constraints, total-state arithmetic and timing inequality: provisional targets, total-system accounting and no zero-latency assumptions.
- [R5] `docs/reset-recovery.md` §§2–5: lifecycle, reset release, priority, exact timeout edges and complete-prefix recovery.
- [R6] `docs/g1-correction.md`: post-freeze distinct held-out protocol; none selected here.
- [C1] `/home/dev/chipsim/docs/MODEL_FORMAT.md`, Expressions/actions, State execution, Limits/extensions: sequential JSON actions, behavioral scope and bounds.
- [C2] `/home/dev/chipsim/docs/HDL_DEBUG.md`, panes, portable data/limits: actual HDL instrumentation, after-event semantics, partial captures and lossy VCD projection.
- [C3] `/home/dev/chipsim/docs/DEVELOPMENT.md`, Review limits (line 207), and `docs/EXISTING_SIMULATORS.md`: normalized built-in timing and no universal native instruction backend.

Historical `docs/architecture.md` was inspected only to detect conflicts. Its old
P1 ISA/50 MHz/free pin/loader defaults are **not** the G1-approved starting point.
No repository/ChipSim/Notion state changed; no test/build/tool capability check,
protocol schedule, simulation, synthesis, formal, physical or analog evidence was
produced. The new edge/memory/operation conventions above are proposed constants
and assumptions, not already approved G1 text. There is intentionally no concrete
ISA, register-count choice, binary encoding or architecture winner in this note.
