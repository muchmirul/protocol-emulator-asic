# C128 initial loaded scalar-smoke milestone

2026-11-04. Experimental C128 v0; **G2.01 remains open**, no final architecture,
G1 protocol/physical/reset qualification or complete candidate coverage.

## Implementation and execution

New candidate source: `/home/dev/protocol-emulator-asic/examples/g2-connected-model/candidate-c/runtime/g2_c128.sv`. Whole advertised SCALAR00..17, PHASE,
BYTE spaces are implemented in finite SystemVerilog, but this milestone executes
only six SCALAR controls. Shared reviewed components and assembler are unchanged.
New passive/native harness: `/home/dev/protocol-emulator-asic/examples/g2-evaluation-harness/c128-execution`.

Passing frozen attempt: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/C/smoke-20261104T061101047901Z`.
Exact manifest: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/C/smoke-20261104T061101047901Z/manifest.json`.
Assembly, compile and native simulation exits are **0/0/0**. Frozen independently
authored v2 checker, invoked observationally by this worker, exits **0**, with
**54,205 checks**, **237 paired pre/post clocks** and **15 immediate pin callbacks**.
Independent worker rerun/readback now also exits0/54,205/0errors. Audit:
`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/audit-C128-20261104T061202344358Z`.
Combined initial-only review: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/initial-scalar-smoke-review.md`.

Actions occur at decision ticks **19,38,57,76,95,114**. Image requests are
1,20,39,58,77,96. The 108 nonfiring RUN clocks expose actual image/TX occupancy,
not WAIT/due stalls. Public TXA6 is requested, responds automatically during
fetch, then loaded from old response. DRIVE retains old endpoint1, ROUTE changes
actual P0, SHIFT_ONE produces Shift4D while Driven remains1, and ENDreason01
terminates at114/release. All16 empty offRUN RX reads have valid0. No private
state/array injection or hardware behavior in Python occurred.

Full fixed capture spans clear, begin,96 byte writes, TXwrite, seal, arm, start,
114 RUN clocks,4 terminal tail clocks and16 RXdrain clocks:237 edges, first25001ps,
last11825001ps. Actual resolved pullup/peer/DUT wires register old observation.
Four-state values remain exact binary strings; callback emission order does not
claim delta/source causality. Initial time0 sample is emitted immediately after
opening trace, without delay/debounce; regular callbacks are immediate.

## Failed attempt retained

`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/C/smoke-20261104T060957812441Z` compiled and ran natively with exits0, 237 clocks, correct fixed
six action ticks, but its checker exits1. The harness omitted the actual initial
time0 callback, and runner incorrectly let checker inspect its own incomplete
command record, causing four self-reference manifest errors. Exact originals,
logs and `failure-disposition.json` are retained. No DUT/expectation was changed:
the next attempt changed only initial callback and checker bookkeeping, and
rebuilt from a fresh source freeze. No attempts are summed for coverage.

Compiler warning: reviewed payload `@*` is sensitive to all16 RXarray words;
no compile error. Tool wrappers/backend/interpreter identities were captured
before native commands. Snapshotted wrapper uses mutable OS/PATH/projectvenv;
known backend files are copied/hashed, but the environment is not hermetic.

## Source, semantics and cost limits

The passing source freeze contains current Notion/profile/owner review and
superseding fixture clarifications; exact sources/programs/config/expectations/
checker/wrappers are bound before native commands. PC8 is byte address; no extra
row-index Q. run_ticks stores decisionNow on END/STOP/fault, then freezes offRUN.
ENDSTAMP is implemented but **not tested** here (smokeSTAMP0). ENDreason02 also
remains untested. WCFGreason-change, immediate WAIT+due/static invalid, gate
ORIGIN0 choices and every PHASE/BYTE behavior remain unexecuted at this milestone.

Declaration inventory: C128 **1795 stored bits**, C256 **2819 stored bits**:
controller226, fetchnonimage189, payloadnonarray62, pins38, image1024/2048,
TX/RXarrays256. This includes diagnostics, support and duplicated RXcapacity;
not analytical391 or mapped area. Categories are explicit in frozen cost.json.
Missing full framedhost/CRC/COMMIT/recovery/partialstatus, conditioning/CDC/pads,
asyncreset/selection/clockloss and whole-system physical costs remain null.
Known C FastI2C descriptor>=19tick boundary conflict is retained, not repaired.

## Next gates

No expanded cases have run. Initial independent fan-in/readback is requested.
After approval, focused loaded cases must cover every advertised class, finite
phase/BYTE handoffs, old input/condition/timer/WAIT, static/dynamic faults, STOP,
RXprefix/cancellation, both capacities and actual2,000,000tick watchdog. Current
native evidence establishes only the six-row smoke, not those future checks.
No protected/archive/activeASIC/config/G1 constant/Notion/push/commit change.
