# G2.01 — Chip-state representation draft for owner review

Progress note — November9,2026: G2.01 is complete within its agreed finite scope;
see [current project progress](project-progress.md) and the
[completion report](../evidence/G2/g201-completion-2026-11-09/completion-report.md).
This earlier proposal retains its own draft/unapproved status. G2.01 In progress
statements below are historical; no architecture or physical qualification follows.

Status: DRAFT. This is a representation proposal and hand-worked example, not
an executable schema, compiler, candidate architecture or suitability proof.
Notion G2.01 remains authoritative for decisions and acceptance. The earlier
Qwen CPU and withdrawn Candidate A breakdown are not inputs to this proposal.

The owner adopted the representation-first principle and the separation of
hardware/program/check contracts as development rules, consolidated in
[All Theses — Core Convictions and Development Rules](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6).
This does not approve the examples' resources/reset, a concrete executable
schema or an architecture. Input-observation and memory-latency examples are
now included below for semantics review; their parameters remain illustrative.

## Purpose and boundary

Describe fixed generic hardware precisely enough to inspect and check loaded
programs offline. A state array alone is insufficient: include finite-width
storage, implemented connections and controls, reset, and next-state rules.
The model is a design proposal until correspondence with actual RTL is checked;
it is not yet a representation of a built or physically qualified chip.

## Current method — model connected chip logic before implementation

Owner direction and complete workflow authority:
[All Theses](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6) and
[Development Framework](https://www.notion.so/3f8c71b601838010ae3ef3553fc58c54).
Model finite connected state/next-state logic first, map loaded controls and
check requirements independently, then derive implementation and check
correspondence. SystemVerilog remains the executable modeling method, not a
requirement to build a circuit first. Keep early model-derived timing/area/
memory feasibility checks and return failures to model review. A model can be
refined into implementation; two independently maintained designs are not
required. Fixed structure permits changing electrical/logic state.

The protocol-similarity study is complete:
[report](../evidence/G2/g201-protocol-similarity-2026-10-27/report.md).
Next propose the common connected logic model, not another reference-only
protocol study. No shared network, resources, reset-bit implementation or
architecture is approved. G2.01 remains In progress; G1, acceptance/Output,
REQ-023 and unresolved candidate scope stay unchanged. Notion governs current
method and decisions; earlier examples below remain their original bounded scope.

## Current search order — similarities, connections, logic, timing — 2026-10-27

The owner corrected the search process: first compare the protocols' similarities
and differences; prioritize the signal connections each needs; derive the logic
from those connections; then analyze timing along each signal path. Notion Theses
and G2.01 hold the original instruction and authoritative current sequence.

Completed input: the bounded UART TX/RX, SPI and I2C similarity/connection study.
Its report names sources, destinations, drive/release, observations and required
data/control paths. Next propose and review the connected chip logic model.
Similar behavior alone does not prove shared hardware or select a routing
fabric, physical port count or resource allocation.

Then propose the connected state and data/control logic, keeping actual hardware
truth/next-state tables and one-element-at-a-time review, not operations lists.
Analyze each path's observation/capture, fetch/control/memory delivery, output
effects, min/max timing, setup/hold, coordination and safety. Existing G1 timing
and electrical constraints inform the search from the outset; detailed timing
checks may require revising proposed connections/logic, not relaxing requirements.

This replaces the assistant's proposed SPI-first starting point and the earlier
reset-lesson-first ordering. The reset-bit proposal remains unapproved safety
groundwork; owner review is still required before its implementation. Safety
remains mandatory, not postponed out of the design. No common network, capacity,
latency, architecture or candidate-comparison scope is selected. Review before
HDL/ChipSim realization remains. G1 values, acceptance/Output/REQ-023 and active
ASIC/configuration stay unchanged. G2.01 is In progress; G2 is not accepted.

## Earlier next step — logic table first — 2026-10-27

The owner clarified "i mean the logic table" and confirmed a hardware
truth/next-state table: **current stored state + connected controls/data -> next
stored state**, not the earlier operations list. Keep
[g2-logic-table-draft.md](g2-logic-table-draft.md) as behavioral reference only.
The first actual state-element proposal is
[g2-hardware-state-01.md](g2-hardware-state-01.md): one reset-release bit, existing
clock/reset/selection ports, constant D and a restricted next-stage destination.
It is not the complete reset design or selected hardware.

Review this element and its truth table before isolated HDL/ChipSim realization.
Expand reviewed state/connection/control rules before block diagrams, resource
sizing or full RTL extension. No G1 constants, active ASIC/configuration or toy
RTL change. No simulation, formal, synthesis or physical evidence follows from
the document. G2.01 remains In progress; G2 acceptance, full memory/resource
review and the unresolved three-candidate scope are unchanged.

## Three distinct inputs to the checker

1. Hardware model: designer-owned, versioned state, structure, legal controls,
   clock semantics, memory/resources and limits. A program names its model
   revision; compiling a program cannot add state, paths, ports or operations.
2. Program: uses only implemented controls and declares its intended schedule.
   No automatic reordering, rounding, splitting or inserted waits. An eventual
   encoding must fit real storage; a host-side schedule is not free hardware.
3. Check contract: environment assumptions and independent required properties,
   including workload-specific timing tolerances. A program cannot relax G1
   constraints to approve itself. Runtime safety is still required.

## Minimal common representation sections

| Section | Required information |
| --- | --- |
| Identity | Model revision; proposed/model-checked/RTL-correspondence/physical evidence references, without conflating these scopes |
| Clock | Hz, tolerance, edge convention, reset behavior; declared Hz must match the supplied physical clock |
| State | Finite bit widths, array depths, reset or initialization validity, legal ranges, ownership and whether program-visible |
| Structure and controls | Existing combinational paths, mux choices, register enables, pin value/OE controls; no implicit arbitrary routing |
| Next-state rules | Exact old-state reads and atomic commits, hold behavior, simultaneous destination conflicts, reset/STOP/fault priorities |
| Resources and latency | Operations, ports, issue/retire behavior, fetch/decode, request/response edges, stalls and bounded waits; no free image delivery |
| Observations | Clock edge, old/new state, requested/committed controls, wire versus observed input, output/OE, memory traffic, stalls and faults |
| Checks and cost | Legal combinations and finite resources; references to independent properties; itemized image/config/state/support cost, physical values unmeasured until evidence |

The timing and safety sections must be filled from G1 plus explicit reviewed
candidate semantics. This table does not choose a memory architecture, ISA,
number of registers, syntax/backend or A/B/C winner.

## One-bit representation unit example — not a chip design

Pseudocode only. Proposed illustrative constants: one 1-bit storage element,
reset value 0 and one write destination per rising edge. These are example
parameters, not changes to G1 or resources promised to a candidate. The G1
20,000,000 Hz +/-100 ppm assumption is shown only for nominal-time context.

```text
model: one_bit_demo
clock: rising edge; nominal_hz = 20_000_000; tolerance_ppm = 100
state: q : bit; initial = 0
controls: write_enable : bit; write_data : bit
structure: D = mux(write_enable, write_data, old(q))
transition: on rising edge, q_next = reset ? 0 : D
observation: q_after_edge; not a physical output pin
rule: at most one write request for q on an edge; conflicting requests reject
```

Here reset is a synchronous demonstration input, not the G1 chip reset design.
An external test fixture supplies the controls stably before each edge. This
example deliberately omits program fetch/control hardware, pins/OE, memory,
STOP/watchdog and external delays. It cannot qualify any full candidate or
protocol. Those omissions must not be treated as zero-cost/zero-latency features.

Hand-derived trace, reset inactive, initial q=0:

| Edge | Control requests before edge | q before | q after | Scoped judgment |
| --- | --- | --- | --- | --- |
| 1 | write(q,1) | 0 | 1 | Legal demo request |
| 2 | hold | 1 | 1 | Legal demo request |
| 3 | write(q,0) | 1 | 0 | Legal demo request |

The high interval between commits at edges 1 and 3 is two nominal ticks, 100 ns
at nominal 20 MHz, not a qualified pad waveform. This example does not establish
how a real program supplies those controls at those edges.

Rejected alternative at edge 1:

```text
write(q,1) AND write(q,0)
REJECT: two conflicting requests for the same one-bit write destination
```

Do not pick an assignment-order winner or move one write to another edge.
Rejection is an offline example; chip behavior on invalid loaded data still
needs the G1 validation/fault rules. No compiler was run for this trace.

## Shared edge convention for the new examples

These are separate representation unit examples, not one proposed chip. The
numbers of bits/stages, memory depth, phase encoding and delays below are
**illustrative choices**, not candidate resources or revisions to G1. The text
remains pseudocode; no executable model or checker is introduced here.

- `old(x)` is stored state immediately before rising edge k; `next(x)` is
  stored state immediately after that edge. All right-hand sides read the same
  old state. All next-state assignments commit together; textual order creates
  no path from a new register value to another register at the same edge.
- Derived wires are not storage. Connection equations use current stored
  values; transition rules and legality guards sample them before the edge.
  A wire recomputed from new state after edge k can feed a later edge, not
  retroactively change what edge k captured. Analog propagation and setup/hold
  are not simulated by this convention.
- Controls come from an external fixture and are stable before the edge.
  Unassigned registers hold. For these toys only, synchronous active-high
  reset clears non-array stored registers to 0; memory phase resets to IDLE.
  The fixture-initialized array is unchanged by reset. Reset wins over controls
  and cancels any toy read. The tables start after reset with
  reset inactive. This is not the G1 chip's reset/STOP/fault design.
- A rejected schedule has no specified committed trace here. Required on-chip
  invalid-image handling, independent safety and recovery remain separate G1
  obligations; the examples do not supply them.
- Nominal clock remains the G1 assumption, 20,000,000 Hz +/-100 ppm: one nominal
  tick is 50 ns. N ticks nominally take N / 20,000,000 seconds. Under that clock
  assumption alone, the interval is bounded by
  `N / (20_000_000 * (1 + 100e-6))` and
  `N / (20_000_000 * (1 - 100e-6))` seconds. Other delays need their own bounds.

## Input-observation example — raw wire is not observed state

### State, connections, controls and update

Three 1-bit stored values illustrate two sampling stages and a registered
consumer. `s2` is the program-observable sample; the first stage is not exposed
as a program input. Only the shown connections exist. This is a digital example
of a pipeline, **not a qualified asynchronous-input synchronizer**.

```text
state: s1 : bit = 0; s2 : bit = 0; captured : bit = 0
external input: raw_pin                  # wire, not stored state
control: capture_enable : bit
connections:
    s1_D = raw_pin
    s2_D = s1
    observed = s2                       # current stored value, no extra bit
    captured_D = capture_enable ? observed : captured
clock update, reset inactive:
    next(s1) = sample_at_edge(raw_pin)
    next(s2) = old(s1)
    next(captured) = capture_enable ? old(s2) : old(captured)
```

For this trace only, the fixture holds raw_pin=0 through the preceding edge,
changes it to 1 early enough before edge 1 for an unambiguous sample, and holds
it at 1 through edge 3. The fixture grants that clean sample; it does not prove
anything about real asynchronous edges near a sampling aperture. If clean
sampling is not established, this deterministic trace is not applicable;
physical timing/metastability behavior is **not established**, not assumed safe.

### Hand-derived legal trace

Controls deliberately request capture at each edge. The operation is legal
each time; whether its value meets a program requirement is a separate check.

| Edge | raw_pin sampled | Old s1,s2,captured | capture_enable | New s1,s2,captured | observed after edge |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 0,0,0 | 1 | 1,0,0 | 0 |
| 2 | 1 | 1,0,0 | 1 | 1,1,0 | 1 |
| 3 | 1 | 1,1,0 | 1 | 1,1,1 | 1 |

The observable register becomes 1 **after edge 2**. A registered consumer
reading old(s2) can first capture that 1 **at edge 3**, two cycles after the
first clean sample at edge 1 (100 ns nominal). This is not a bound from an
arbitrarily timed physical pin transition: clock phase, pad/board delay,
conditioning, metastability and any later control/branch delay are separate.
No input-to-output pin response time is established by this table.

### Rejected bypass and failed value requirement

```text
request at edge 2: captured = new(s2) from that same edge
REJECT: only old(s2) is connected to the consumer at the sampling edge;
        no same-edge forwarding/bypass path exists in this example.
```

By contrast, ordinary `capture_enable=1` at edge 2 is a legal control. If the
independent requirement is `captured_after_edge_2 == 1` for this fixture, the
check rejects that program/requirement pair with the row-2 counterexample:
actual captured=0. Do not confuse an unavailable path with an available action
that produces the wrong required value. Do not silently move capture to edge 3.
The programmer may explicitly request a later capture if its real deadline
allows it; this does not prove any UART/SPI/I2C timing contract.

## Memory-latency example — request, response and use are different edges

### Fixed resources and data paths

This separate toy has one non-pipelined read port and at most one outstanding
read, including an unconsumed response. It has no write port or response-to-
consumer bypass. It does not choose SRAM versus flip-flops, or define actual
program fetch, decoding, instruction timing, arbitration or host loading.

Illustrative storage is a read-only-for-this-trace array `M[4]` of 8-bit words,
a 2-bit address latch, 8-bit response and destination registers, and a 2-bit
phase register with four codes. That is **52 specified stored bits** if every
array bit is retained as writable/initialized storage; it is not a standard-cell
count or area estimate. Fixed constants could synthesize differently. The array
is fixture-initialized before the trace to `[0x00, 0x3C, 0xA5, 0xFF]` and does
not change. Valid initialization is an explicit precondition, not supplied by
reset or by a free loader. Reset clears the other registers only.

```text
state:
    M[4] : byte                         # fixture-initialized, then unchanged
    pending_addr : bits[2] = 0
    response_data : bits[8] = 0
    dst : bits[8] = 0
    phase : bits[2] = IDLE               # IDLE, WAIT1, WAIT2, RESPONSE
controls:
    req : bit; req_addr : bits[2]; take : bit
connections:
    req_ready = (phase == IDLE)
    response_valid = (phase == RESPONSE)
    read_mux = M[pending_addr]          # only internal memory response path
    dst_D = take ? response_data : dst
legality, reset inactive:
    req implies req_ready
    take implies response_valid
    no same-edge replacement request while consuming a response
clock update, reset inactive:
    if old(phase) == IDLE and req:
        next(pending_addr) = req_addr
        next(phase) = WAIT1
    if old(phase) == WAIT1:
        next(phase) = WAIT2
    if old(phase) == WAIT2:
        next(response_data) = M[old(pending_addr)]
        next(phase) = RESPONSE
    if old(phase) == RESPONSE and take:
        next(dst) = old(response_data)
        next(phase) = IDLE
    otherwise: hold registers not assigned above
```

The phase cases are mutually exclusive **old-state** cases, not instructions
executed sequentially within an edge. The delay is implemented by these explicit
phase transitions. It is an intentionally imposed toy contract, not an
inherent latency of a four-word array or a measured memory. It is not a hidden
wait inserted by compilation. A real memory with different latency, ready
signals, shared ports or stalls requires
its own reviewed rules; this fixed toy does not establish those capabilities.
The read mux, response storage and phase/control logic have hardware costs.
No request for a fifth address is allowed; an eventual encoder must reject an
out-of-range source value, not truncate it into the 2-bit address field.

### Hand-derived earliest-consume trace

Read address 2, whose fixture value is 0xA5. The fixture deliberately schedules
idle controls during the known latency; it does not pretend a full program has
been fetched or scheduled for free. Response data is invalid whenever
response_valid=0, regardless of its retained bits.

| Edge | Old phase | Controls | Old response_valid | New phase | New response_data | New dst | Observable event |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | IDLE | req=1, addr=2, take=0 | 0 | WAIT1 | 0x00 (invalid) | 0x00 | Request accepted; address latched |
| 2 | WAIT1 | req=0, take=0 | 0 | WAIT2 | 0x00 (invalid) | 0x00 | Response unavailable; data-dependent use blocked |
| 3 | WAIT2 | req=0, take=0 | 0 | RESPONSE | 0xA5 (valid after edge) | 0x00 | Registered response produced |
| 4 | RESPONSE | req=0, take=1 | 1 | IDLE | 0xA5 (invalid after edge) | 0xA5 | Response consumed into dst |

Request acceptance at edge 1 to response availability after edge 3 is **two
cycles** (100 ns nominal). Acceptance to earliest registered use at edge 4 is
**three cycles** (150 ns nominal). Those are distinct model facts. The response
register retaining 0xA5 after consumption does not keep response_valid asserted.
Earliest next request is edge 5: consuming at edge 4 does not make old IDLE
available to a second request at edge 4. This port is not pipelined.

### Explicit waiting and backpressure, not silent repair

The schedule above explicitly leaves edges 2 and 3 without a consume. A control
representation may instead expose an **explicit** wait-until-response action,
with its retained control/PC state, issue/retire rules and costs specified in the
real hardware model. For this toy, only the fixture schedule exists. No PC or
wait instruction is assumed to exist. A later evaluator must log each waiting
edge and its reason; it must not fabricate such an action to fix a bad schedule.

A second legal fixture schedule uses the same edges 1-3, then deliberately holds
`take=0` at edge 4 and sets `take=1` at edge 5. At edge 4 phase stays RESPONSE,
response_valid stays 1 and response_data stays 0xA5; dst stays 0. At edge 5 dst
becomes 0xA5 and phase returns to IDLE. This is response backpressure: the
consumer delays consumption while the producer holds a valid stable response.
All new requests remain prohibited until a later edge whose old phase is IDLE.
No automatic consumer progress is promised if take never arrives; any real
watchdog/timeout and priority over waits must come from the independent G1
safety model, which is omitted from this toy.

### Rejected schedules and evidence scope

- Request at edge 1 and consume its data at edge 1 or edge 2: reject;
  response_valid is 0 and no bypass exists.
- Consume at edge 3: reject; the response becomes valid only after that edge,
  so old response_valid is still 0. Moving take to edge 4 requires an explicit
  program change, subject to the independent deadline check.
- Issue a second read at edge 2, or issue while consuming at edge 4: reject;
  old phase is not IDLE and there is no second port/queue or replacement path.
- Use an uninitialized array word: not established; the fixture initialization
  precondition is missing, so a known response value cannot be claimed.
- Claim a required destination update at edge 3: reject this schedule/property
  pair with the table's dst=0 counterexample. The array value 0xA5 is a fixture
  value, not evidence that any real memory meets this access timing.

## What these examples establish and what remains

These are hand-derived traces of the stated toy rules, with read-only AI
semantics review. They distinguish control legality from independent behavior
requirements and make missing paths/latency visible. They are not executable
checker results, independent human certification, protocol passes, formal
proofs, RTL correspondence or physical qualification.

Next owner review concerns whether this **notation and level of timing detail**
are clear enough to carry into a minimal common executable representation.
The illustrative stage count, memory size and delays are not approval questions
for the actual chip. A later proposed implementation method must still be
chosen explicitly; actual concurrency/resources/input timing/memory behavior
need candidate-specific evidence and owner review before selection. An
executable parser/evaluator, full safety/reset semantics, independent protocol
checkers, trace export and fresh bounded A/B/C definitions remain unfinished.

## Control table and timing controller — owner-directed approach

The owner directed this approach on 2026-10-19. The functional separation is now
adopted; exact table encoding, controller resources, implementation method and
A/B/C choice remain open. This is not a general Boolean truth table, FPGA LUT
fabric or a new circuit synthesized for each protocol. Compile/load control
data for the available, unchanged hardware.

```text
fixed hardware model + qualified timing profile
                 |                    |
program: actions + target events       |
                 v                    v
compiler/checker -> explicit compensated control table
                              |
                              v
                     timing controller -> fixed block actions -> observations
```

The control table names implemented actions/data, legal conditions and timing
references. A clock counter/deadline/trigger role in the timing controller
releases actions on specified edges. This is a functional role, not a decision
to add a physically independent clock, a particular timer width or a CPU.
Input-dependent timing uses a defined observable trigger; it does not predict
unseen inputs. Time X must identify its origin and endpoint: for example a
register commit, output pin transition, or sample consumed by a register.

### One explicit compensation, not two hidden adjustments

A versioned hardware timing profile describes the relevant action-to-effect
latency and uncertainty, with its source and evidence scope: proposed model,
RTL-checked or physically qualified under stated conditions. Separate cycle
latency, clock tolerance, input sampling phase, jitter and pad/board delays;
not every uncertainty is a constant or an independently adjustable offset.
No calibration measurement or qualified chip profile exists yet.

For the representation, the compiler derives and reports the effective issue
schedule from the declared target and profile. The timing controller executes
that schedule; it does not subtract the offset a second time. A later controller
implementation that stores targets/offsets instead must define equivalent
semantics and account for its calculation/lookup cost explicitly.

For a known, supported fixed L-cycle action-to-effect path and target edge X:
`issue_edge = X - L`. This is an explicit calibrated timing translation, not
permission to repair conflicts, reorder dependent actions, insert hidden waits
or silently round. Report target, endpoint, timing profile revision, applied
offset, issue/commit edges, predicted effect window, and remaining error. Reject
if controls/data are unavailable before issue, the deadline precedes the trigger,
a resource/fetch conflict exists, or the allowed timing window cannot be met.
No arbitrary sub-cycle placement follows from this equation.

Hand-worked scheduling illustration only, not a selected hardware latency:

```text
target: effect after edge 10; declared fixed path delay: 2 cycles
issue-sampling convention: action sampled at rising edge 8
edge 8                 edge 9                 after edge 10
issue action   ------> pipeline stage ------> intended effect
```

The exact issue-sampling and effect convention must come from the hardware
model. Here the effect is defined as two cycles after the issue edge. If the
path delay instead ranges from 2 to 3 cycles, issue at 8 yields an effect window
from after edge 10 to after edge 11. It does not guarantee exactly edge 10.
Unknown essential delay evidence means physical suitability is not established,
not a pass. No executable check was run for this illustration.

The full possible effect-time set must lie inside the required window, not
merely overlap it. Check relative timing jointly, retaining shared-clock/path
correlations. A protocol deadline measured from a physical input stays anchored
to that physical event; choosing a later observable trigger cannot move it.
Explicit compensation may give independent actions a different issue order
than their target-effect order. Report that order and preserve all declared
dependencies, effect order and binding program order; reject any conflict.

Bounded waits/branches must specify release edges, fetch/decision delay, pending
actions, absolute versus relative deadlines, missed-deadline behavior and safe
timeout. Do not invent catch-up bursts or shift absolute targets. Check resource
occupancy throughout outstanding actions, not only on issue edges: buffers,
ports, fetch/dispatch bandwidth and effect-edge conflicts all count. Bind a
profile to the actual hardware/configuration, clock/operating envelope, action
path and endpoint; a stale or incompatible profile cannot qualify a program.

Known output-pipeline latency may be scheduled ahead when controls/data are
already available. Input observation latency is different: one can account for
how old a sample is, but cannot observe it early or infer an arbitrary transition
time from a delayed sample. Backpressure, conditional waits and asynchronous
input sampling need bounded/conditional semantics, not one magic subtraction.
Check minimum as well as maximum pulse/setup/hold/reaction constraints across
the full supported timing and clock corners. The sensor-calibration analogy
applies to known systematic offsets, not cancellation of all real uncertainty.

Count table/config storage, fetch/decode, timing counter/compare/dispatch logic,
profile storage/loading, buffers and safety in total area. No free controller,
calibration circuit or dedicated measurement source is assumed. Calibration
profiles must be validated and cannot weaken independent G1 limits; runtime
STOP/watchdog/reset/safe output behavior retains priority over scheduled actions.

## Offline result contract

- Pass only the named checks, with exact model/program/contract revisions,
  assumptions, time horizon or proof scope, and evidence.
- Reject a known encoding/resource/schedule/tolerance violation with a specific
  conflict or counterexample. Do not quietly change the program.
- Not established for missing model facts, unsupported checks, unproved cases
  or inconclusive analysis. Never promote this to a pass.

Static legality is not protocol behavior proof. Simulation covers exercised
cases; bounded model checking covers its bound unless completeness is proved.
Physical clock/pad/electrical claims need separate implementation evidence.
No programmer control can bypass the required independent safety protections.

## Isolated HDL-first interface proposal for review — 2026-10-20

The owner asked to implement it and let them review. A small proposal is now
in [examples/g2-control-model/](../examples/g2-control-model/README.md).
It is separate from the active ASIC and from any full common evaluator.
SystemVerilog models fixed table storage/load/fetch, a timed holding row,
two-cycle output path, explicit memory request/response/consume and a bounded
controller. The loaded rows change controls, not paths or capacities.

The interface and edge contract are in `CONTRACT.md`. The exact toy resources,
encoding, synchronous reset/STOP and latencies are proposals for inspection,
not approved G1 hardware. No compiler/source parser, qualified latency profile,
full protocol checkers or full G1 safety implementation exists in this model.
Independent tests are authored from the contract without reading model RTL;
recorded results and owner review disposition must remain separate. It does not
resolve the three-candidate scope, select a candidate or meet G2.01 acceptance.

## Control framework agreement; hardware capabilities next — 2026-10-21

After the timing demo the owner said "the control framework atleast we are
agree" and asked what hardware should be exposed to those controls. This agrees
on fixed hardware / loaded controls and explicit issue-to-effect timing, not
the toy's capacities, pipeline latency, memory semantics, exact interface or
complete architecture. Full memory/prototype and G2 acceptance remain open;
the three-candidate scope is not resolved by this agreement.

Next proposed artifact: a hardware-capability specification plus block/connection
diagram, derived from the approved G1 workloads and critical paths. Define pin
value/OE/input observation, data/shift/condition paths, timing/events, table and
data-memory ports/latency, allowed simultaneous actions, and mandatory host and
safety support. Map SPI return/CPHA0 and Fast-I2C minimum/maximum observation and
reaction budgets; count whole-system costs. Bring proposed counts/widths and
concurrency choices for owner review before model extension/hardware freeze.
No new RTL or numeric change and no verification run is made by this record.
Notion Theses and G2.01 contain the authoritative scoped decision.

## Owner review and next step

On 2026-10-19 the owner answered "ok, i approve that" after the ChipSim input
lesson and three-clock visualization. This approves the intuitive clock-by-clock
presentation just shown: registers copy pre-edge values, not new values from
another register on the same edge. It does not approve actual stage counts,
delays, memory behavior, schema/backend or an A/B/C architecture.

Isolated teaching HDL and portable input replay are in examples/g2-state-demo/.
Actual instrumented Icarus runs through ChipSim now exist in runs/input-01 and
runs/memory-01 under that directory. Their fixture assertions passed for reset
and the stated legal traces. The image input-three-clocks.png is a teaching
diagram derived from recorded values, not a ChipSim-rendered hardware layout.
These scoped demonstrations do not establish general model/RTL equivalence,
protocol correctness, CDC safety, physical timing or full G2.01 acceptance.
The earlier hand-derived examples and their historical evidence remain as such.

The owner subsequently directed control-table compilation for fixed available
hardware plus a separate timing-controller role with explicit offset accounting.
The section above records that adopted decomposition and its timing limits.
The owner selected HDL-first executable models on 2026-10-20: "we go use hdl
first model". Use SystemVerilog for the primary hardware model, with separate
stimulus/requirements/checkers and linked source/RTL/waveform review. Python may
support tests and analysis. This is a method decision, not acceptance evidence.
Next finish target/issue/observed-effect and memory semantics review, then agree
the minimal executable model/control-table interface before full implementation.
The illustrative teaching HDL does not select actual resources or latencies.
The old three-candidate requirement remains under owner discussion; this choice
does not reaffirm or remove it, and is not approval to build all three.
Active ASIC RTL/configuration and G1 numerical limits remain unchanged. No new
simulation, formal, synthesis or physical run was performed for this decision.
G2.01 remains In progress; architecture, encoding and exact model interface stay
open. Notion remains authoritative for the decision and acceptance scope.
