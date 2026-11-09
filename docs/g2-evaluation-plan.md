# G2.01 — Evaluation approach — HDL-first method

Current progress — November9,2026: G2.01 is **Done within its agreed finite
scope**. See the [completion report](../evidence/G2/g201-completion-2026-11-09/completion-report.md)
and [live-task progress mirror](project-progress.md). G2 remains Blocked/unpassed;
full mappings, feasibility and architecture selection remain unfinished. The
draft plan and dated checkpoints below are historical; their In progress/pending
completion wording is superseded by the current review.

Status: DRAFT; method selected 2026-10-20. G2.01 is In progress; acceptance is not met.
No candidate implementation is accepted; no full protocol mapping or architecture selection is claimed.

## Owner completion boundary — option 2 — 2026-11-03

The owner selected **option 2**: keep G2.01 open until **A, B and C are all
executable and tested**. The previous definitions-plus-B64-only closure proposal
is rejected; pending-question language below is retained history, not an active
blocker. Governing decision and exact question/answer are recorded in
[All Theses](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6).

Continue separate A/B/C models and native test evidence under shared requirements
and evaluation rules. Audit bounded A/C semantics before implementation; ask on
material member/semantic ambiguity rather than silently redesigning a candidate.
An executable experimental member is not adoption of its ISA or a winner. Retain
actual failures and unknown costs; do not force a G1 timing pass with hidden
resources or modified contracts. Existing full-mapping/feasibility/comparison
work packages and reset implementation review remain separately gated.
G2.01 remains In progress; no completion or G2 pass is claimed here.

## Execution progress checkpoint — 2026-11-04

See [`g201-option2-execution-2026-11-04`](../evidence/G2/g201-option2-execution-2026-11-04/README.md)
for the new report index, preserved attempts and exact coverage/limits. Unchanged
B64 passes 25 focused loaded-image native cases, including two actual 2,000,000-
tick watchdog cases. A/C offline encoders and isolated payload, pin and scalar
components have bounded passing evidence; these are not executable-candidate proof.
Finite A/C consumers now each pass an independently checked six-row loaded scalar
smoke: A93 paired edges/21,562 checks, C237 edges/54,205 checks. Only six scalar
OPs and128-byte images passed on those exact older hardware sources only. See the
[initial scalar review](../evidence/G2/g201-option2-execution-2026-11-04/reports/initial-scalar-smoke-review.md).
Broader A/C composition and C PHASE/BYTE are open. A read-only source review found two real
A/C defects outside those old-source smokes: RUN RX-read veto and invalid FAULT
reason arbitration. Narrow supervisor fixes were then tested only under the owner-approved limited
scope. A stopped before assembly on a runner tool-inventory defect (zero native
runs). Corrected C scalar smoke passed its checker (54,767 checks/237 paired
edges); its first narrow fault00 run was rejected by the checker. Both branches
stopped; five remaining A cases and four prepared C cases were not run. That first execution root was
retired to HOLD. The owner subsequently approved minimal runner/checker/receipt
fixes and a fresh same-six-case retest per branch. Focused synthetic tests and
both passive source and actual-inventory/exact-grant reviews completed before
fresh unique-attempt execution. All12 fresh frozen checkers then reported PASS: A6/6 with82,525
checks/300 paired edges, C6/6 with164,916 checks/624 paired edges, zero errors.
Every completed producer manifest matches an exclusive contemporaneous external
path+SHA+byte-length prechecker receipt and unchanged postcheck bytes. Official
scalar assembly and specifically authorized raw narrow producers remain distinct.
The ten narrow cases remain qualified: the frozen checker does not directly
enforce unqualified fetch_consume:false/ordinary_writes metadata, and raw
consume intent can stay high while cancel blocks accepted work. No complete
declared narrow-case acceptance follows. All commands ended; grants are consumed
and the current root is postrun HOLD.
See the [fresh limited retest report](../evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md)
for independent result reviews and exact scope. No hardware or constants changed. Read-only failure reviews and exact receipt
limits remain in the first limited-test report; failed evidence is unchanged. Never aggregate
different hardware revisions as one tested image. A19 expanded diagnostic
attempts ran without required independent freeze/root go; preserve their procedural
disposition and give no acceptance credit. Broader DUT execution remains held; the fresh six-case grants are exhausted.
New execution requires independent readiness, exact go and fresh frozen attempts. The whole-B audit's
named DATA/BRANCH/WAIT_ORIGIN/terminal/raw-legality evidence gaps now have a
preregistered13-case supplement on unchanged B:37producer commands exit0, followed
by frozen independent checker exit0/all13pass (2,294paired edges/97callbacks).
Its40-row ledger retains selected-composition/representative-legality limits;
this is not full protocol, physical, host/reset or all-three acceptance. Both runtime timing questions
are now owner-resolved: C ORIGIN0 faults on the first edge after a missed
scheduled event/end even while gated; known A/C static-invalid resident rows
reject immediately, including before armed D. Dynamic guards remain eligible-edge;
old-state/global-veto rules precede commit and observability records the result
afterward. See the [decision record](../evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md)
and governing Notion source. No winner, G1 change or acceptance is inferred.

## Historical first limited corrected A/C test stop — 2026-11-04

[First limited results](../evidence/G2/g201-option2-execution-2026-11-04/reports/limited-corrected-test-results.md)
retain the failed A prefreeze invocation, the C scalar checker pass and the rejected
C fault00 capture. Independent C checker receipts bind manifest path+SHA but omit
the required prechecker byte length. Those lengths are postrun observations,
not retrospective receipt repairs. That C scalar checker pass remains provenance-qualified.
The later owner-approved minimal repairs, fresh reviews and exact grants led to
the twelve finite checker PASS results reported above, with the narrow-case
metadata/intent qualification. No historical capture/result/
receipt is repaired or relabeled. Current execution is postrun HOLD with all grants
consumed; this document grants no DUT command. Hardware and numerical G1 constants
remain unchanged.

## Historical passive final-source checkpoint — before limited tests

Bounded final A/C runner reviews found no new material defect, not an execution
pass or GO. At that checkpoint the corrected supervisors were untested under root HOLD; the later limited-test outcomes above supersede that status. Independent
initial/common/narrow/resident readiness and residual25/25 synthetic checker tests
are not HDL coverage. Long residual native adapters and two C negative-case
producers remain blocked. Any preparation or execution requires a separate exact
known-attempt/profile/source/tool/ordered-command grant; no grant is issued here.
The cost review and dated include-only A fixture delta retain A358/B374/C515
nonarray declared bits and explicit unknown system/physical costs. See the
[passive checkpoint](../evidence/G2/g201-option2-execution-2026-11-04/reports/passive-final-source-checkpoint.md)
for immutable identities, readcuts and remaining boundaries. G2.01 remains
In progress; no constants, winner, G2 pass or all-three acceptance changed.

## Owner decision — retain A/B/C workstreams — 2026-11-03

Owner: "retain, so the process onwards shoul branched by a/b/c approach".
Current decision source: [All Theses](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6).
This resolves the earlier family-retention question: keep A sequential engine,
B concurrent-I/O engine and C configurable timers/shifters with sequencer as
separate comparison workstreams. Earlier unresolved-family/count wording below
is retained history, not the current retention decision.

```text
Shared G1 contracts, model/update conventions, independent checks and metrics
    |-- A: definitions + G2.02 model/mappings/evidence
    |-- B: definitions + G2.03 model/mappings/evidence
    `-- C: definitions + G2.04 model/configurations/evidence
Candidate-attributed feasibility (G2.05) -> comparison (G2.06) -> review (G2.07)
```

Each branch keeps its own finite state/connections, operations, ports/latencies,
loaded controls, image size, timing, safety boundaries, whole-system costs and
failures. Share a component only under its actual common contract, charging its
full cost in each candidate. No forced identical datapath or unmeasured free
resource. Changes to shared assumptions require an explicit common comparison
baseline; do not silently favor one candidate.

These are logical design/evaluation branches, not a Git operation or commitment
to implement/fabricate three final chips. Later implementation follows the
reviewed architecture decision. No winner, exact A32/B64/C128 member, reset
implementation or G1 numeric change is approved by retaining the approaches.
The archived CPU remains excluded.

G2.01 remains In progress. One separate owner question remains: may explicit
bounded definitions plus the reusable B64-exercised HDL harness close G2.01,
leaving actual A/C consumer execution and full mappings to G2.02/G2.04? Family
retention does not answer that completion boundary. No acceptance/status change
or new design/physical run is made by this process record.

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

## Earlier reset-bit-first proposal — retained history

Current next artifact: [hardware state 01](g2-hardware-state-01.md), a proposed
first reset-release bit with actual port sources, constant data, restricted
Q destination and a hardware current-state/input/event/next-state table. The
owner confirmed that this is the required table form, not an operations list.
The earlier [behavioral/operations draft](g2-logic-table-draft.md) is reference
material, not the completed requested logic table or an approved architecture.
Review this one-bit proposal before its isolated HDL/ChipSim implementation;
then expand the hardware-state tables before architecture diagrams, sizing or
full RTL extension. Earlier representation/HDL lessons remain illustrative.

The owner agrees the fixed-hardware/loaded-controls framework and explicit
once-accounted issue-to-effect timing. HDL-first SystemVerilog remains selected;
this document step does not change the method, G1 requirements, ASIC configuration
or toy RTL. Exact connections/latencies/encoding/resources, full memory/resource
review and whole-program checks remain open. Table rows are required behavior
and proposed generic state transitions, not an executable selected architecture.
The old three-candidate scope remains under owner discussion; do not remove
REQ-023/acceptance or start three implementations from this instruction.
Notion remains authoritative for original owner statements and approval scope.

Canonical scope: new digital protocols must run by program/configuration changes
on unchanged fabricated hardware within finite area, I/O/electrical, storage and
worst-case timing limits. Notion is authoritative for task/review state; executable
artifacts and exact runs provide evidence, not planning prose.

## Entry and current state

- Notion G0 is Passed for the scoped official CMOS5L counter flow.
- G1.07 is Done; docs/g1-approval.md authorizes G2 comparison against the
  provisional revision1.1 baseline. Historical pending-approval wording is not
  the current disposition.
- G2.01 acceptance: same approved workload/environment assumptions for all three
  candidates; observable pin events, stalls, memory latency and total-cost metrics.
  Output: trace-capable harness and explicit parameter/operation definitions.
- The prior P2 CPU experiment is isolated in the separate local repository
  /home/dev/protocol-emulator-asic-experiment-qwen. Main implementation inputs
  are restored to the committed G0 counter fixture; see workflow-separation.md.
  The experiment is not candidate A and supplies no default ISA/register count.
- The historical ChipSim job store, including CPU failures and G0 jobs, is kept
  inert in that repository's archive/runtime/chipsim-workbench/. No active main
  run cache remains after the split; a fresh run is needed for current readiness.
  Saved G0 counter recordings remain replay-only, not G2 evidence.

## Owner-selected evaluation method — 2026-10-20

Owner statement: "we go use hdl first model". Use HDL-first SystemVerilog models
as the primary executable hardware-behavior description, rather than Python
cycle models. This follows the offered HDL-first option; no language choice is
imposed by Jane Street's public announcement.

Describe finite state, implemented connections/controls, pre-edge reads and
atomic updates directly in RTL. Expose memory/fetch latency, stalls, pin/OE
behavior and safety priorities. Loaded control-table data uses unchanged
hardware; each program must not create a different synthesized circuit.
Keep external stimulus and independently authored requirements/checkers separate
from the hardware model. Python may support tests and analysis, but is not the
selected primary hardware model. Exact model/control-table interface and checker
implementation remain open.

Use linked source/RTL/waveform recordings for review. Keep native simulation
logs, independent assertions and failed/partial results. ChipSim provides review
and evidence tools, not an automatic protocol oracle or model/compiler. Digital
simulation covers exercised cases; model/RTL correspondence, formal completeness,
physical timing/area and electrical/CDC qualification need separate evidence.
Later physical work must use the official CMOS5L flow, not generic ORFS as a
substitute.

This selects the modeling method only. No architecture/ISA, resource count,
latency, encoding, G1 numerical limit or G2 acceptance changes. The stored
three-candidate requirement is under owner discussion; it has not been removed,
and this decision is not approval to implement all three. Review the minimal
model/control interface before full implementation. Keep the archived Qwen
experiment excluded.

## Current isolated review implementation — 2026-10-20

Owner request: "ok do it and let me review it". The next small HDL interface
proposal is in `examples/g2-control-model/`, with `CONTRACT.md`, model RTL and
separately authored bounded testbench. This is not permission to start three
full candidates. Its eight-row storage, fetch/hold controller, two-stage output
path and small fixed data ROM are illustrative review resources, not accepted
ASIC allocations. Raw fixed-width load ports do not provide a source-range
parser or compilation suitability checker. No full common evaluator, protocol
checker, formal/physical claim or architecture selection follows. Keep actual
run evidence and pending owner disposition explicit.

## Comparison baseline retained

- UART TX and RX separately:115200,8N1; SPI controller modes0–3,1MHz within bytes
  with the specified byte gaps; I2C controller100/400kHz,7-bit, read/write/combined,
  ACK/NACK, repeated START and bounded stretching. One active instance,
  finite1–16data-byte transfers, combined I2C total at most16, no streaming.
- Common local adapter, dedicated host pins and all8 programmable uio; preload,
  validate/commit, arm, start after final success-response nibble, run, drain.
  No host service or imaginary free memory port may rescue a timing path.
-20MHz±100ppm, image128/256B exploration, TX16/RX16 and the G1 support-state/area
  budgets remain provisional comparison assumptions, not measured limits.
  Record mismatches; do not silently loosen scope or discard a useful candidate
  solely to preserve an unsupported budget estimate.
- STOP/reset/watchdog, valid-image gating, dynamic bounds, safe release and
  open-drain never-drive-high remain common safety obligations.
- No held-out protocol is chosen until hardware/interface freeze.

Exact source contracts: docs/workloads.md, docs/interfaces.md,
docs/resource-budgets.md, docs/reset-recovery.md and docs/verification-plan.md,
read together with docs/g1-approval.md. No new numerical target is introduced.

## Three bounded families, not selected implementations

| Candidate | Proposed distinction | Must not receive for free |
| --- | --- | --- |
| A | Sequential instruction engine; explicit pin/read/shift/control operations | Hidden asynchronous capture, simultaneous compound operations, zero-latency memory |
| B | Instruction engine with explicitly encoded simultaneous pin/shift/timer effects | Extra ports/registers/units without accounting; ambiguous old/new-state order |
| C | Configurable generic timers/shifters with sequencer and runtime conditions | Fixed UART/SPI/I2C dispatch, uncharged configuration/control storage, unbounded responses |

Exact encodings, register counts, operation latencies, memory ports and entry
validation are G2.01 design outputs, not assumptions taken from the archived P2
ISA or the recent conversational A draft. A family label alone is not executable
semantics. The owner requested an independent workflow; no eight-register default
or other experimental design detail is adopted.

## G2.01 implementation checklist after model/interface review

1. Define one edge/time convention: raw wire events, input observation, old-state
   reads, atomic next-state commit, pin drive/OE, simultaneous-effect conflicts,
   reset/STOP/fault priorities and deterministic reset state.
2. Define exact A/B/C operations/configuration, encoded image bytes, entry/bounds
   rules, branch behavior, request/response memory timing, ports and stall behavior.
   Model changed-latency variants as explicit experiments, not per-candidate favors.
3. Use the same workload/environment definitions and independent event-driven
   peers/checkers. The checker derives wire expectations from G1 contracts, not
   the candidate scheduler. Separate model-unit checks from protocol verification.
4. Emit cycle/time, sampled inputs, pin value/OE, executed/retired operation,
   stall reason, memory request/response, timer/shift state, completion/fault and
   complete-byte counts. Report actual encoded image size and itemized state;
   mapped area, routed timing and pad qualification stay NOT RUN until real jobs.
5. Check the harness on small hand-calculated traces, memory stalls, same-edge
   effects, reset/STOP and intentionally wrong traces. Retain failed/partial
   cases. These are harness checks, not UART/SPI/I2C completion claims.
6. Export bounded traces for ChipSim review, preserving original native logs and
   source/input hashes. Do not sample away critical edges or compress cycles to
   fit a viewer limit. Keep long regressions separate from focused HDL recordings.
7. Review G2.01 evidence and ask the owner to approve the comparison baseline
   before G2.02 mappings. Do not mark Done or select a winner from draft prose.

## Timing risks to keep explicit

Fast-I2C observation/filter latency must be bounded both ways; subtracting only
a maximum latency cannot establish minimum high time. SPI return capture must
fit its shortest half-cycle, including peer delay, pad/board, conditioning and
memory/branch stalls. Digital models cannot prove spike suppression at analog
thresholds, metastability, pad voltage/slew or physical fit. Conditional timing
and fixture assumptions remain unqualified until actual evidence exists.

## Change and approval policy

Bring material workload, external-interface, clock/resource, safety or hardware
freeze changes to the owner with the failure evidence and alternatives. Ask
before choosing the provisional architecture, importing material from the
separate experiment, expanding physical allocation, or any public push/release. Keep failed mappings
and unsuccessful experiments. All work stays local/private.

## Actual work in this preparation

Notion entry/task/method and local G1 specifications inspected; existing
implementation hashes/status recorded. Separate read-only AI assistance checks
baseline/semantics; it is not independent human certification. No simulation,
formal, synthesis, route or precheck run; no hardware/config/constant change.
That preparation did not select a method. The subsequent owner decision above
selects HDL-first on 2026-10-20; this record update adds no simulation or hardware
result. G2.01 remains incomplete. The owner's repository-separation request was
performed on 2026-10-18; see workflow-separation.md. Neither separation nor the
method choice approves an architecture or changes G1 limits.
