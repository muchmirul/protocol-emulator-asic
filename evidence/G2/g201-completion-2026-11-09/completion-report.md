# G2.01 completion review — November 9, 2026

**Disposition: G2.01 complete within the agreed finite scope. G2 remains Blocked/unpassed.**

The trace-capable harness, explicit bounded A32/B64/C128 definitions and actual
execution evidence are present. The owner required all three candidates executable
and tested (option 2); the finite plan is A10 short cases plus actual2M watchdog,
C29 short cases plus actual2M watchdog, qualified exact-current-source A scalar
reuse and retained B evidence. This review applies that plan to actual results.
It does not accept a final architecture or a complete protocol-emulator chip.

Authority: [G2.01](https://www.notion.so/3f8c71b60183814089b5f88f87d82319),
[owner development rules](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6),
[restart and protected-source baseline](restart-authority-and-source-baseline.json).
The original stopped campaign, failed attempts and consumed grants remain history.
All work here used fresh paths; original results were not relabeled.

## Output and acceptance

| Obligation | Evidence and disposition |
| --- | --- |
| Explicit parameters and operation definitions for three bounded candidates | [Current reusable package](../../../examples/g2-evaluation-harness/validated-g201/README.md), with versioned semantics, shared profile and A/B/C source identities. A sequential32, B concurrent64 active/lookahead, C128 SCALAR/PHASE/BYTE remain experimental members. |
| A, B and C executable and actually tested | A11 and C30 completed native cases including actual2M runs; qualified earlier A scalar witness and retained separately scoped B P20/H32/E25/S13 evidence. SystemVerilog supplies hardware behavior; Python supplies assembly, public fixtures and observation/checking. |
| Shared approved workload/environment assumptions | Unchanged G1 and shared profile; finite128/256-byte images, TX/RX16, nominal50ns ideal clocks and settled+1ps samples. Public time-driven load/peer/host events. Branch-specific guard, cold-fetch, observation and terminal differences remain explicit. These are finite semantic fixtures, not complete comparable protocol benchmarks. |
| Pin events, stalls and memory latency observable | Native four-state VCD, immediate unfiltered pin callbacks and paired PRE/POST state; serialized fetch request/read/assemble/held/action signals and TX/RX stages. Native/VCD joins and deliberate-corruption checks pass for selected captures. |
| Total-cost metrics observable | Eight named cost categories, source-bound declared Q/array counts, image sizes, support costs and unknowns. No hidden zero for missing host/conditioning/reset/clock/pads. Whole-system comparable category totals and physical costs remain null; measuring/ranking them belongs to later feasibility/comparison work. |
| Owner consume/fault/STOP decision | Direct POST registered accepted-consume signal checked against the independent action/cancellation schedule and native internal VCD in all39 complete finite A/C captures. Fault/STOP safety supplements check committed-prefix preservation and cancellation. No universal or formal retirement proof claimed. |
| Corrected checker, actual watchdog, valid linked ChipSim and final review | Reviewed checker32/32; supplementary suites below; both actual2M watchdogs pass the separately bound post-run checks; linked source/signal/RTL evidence passes. [Final evidence audit](completion-evidence-audit-v1.json) has no findings. |

## Actual execution and observation

| Member | Completed evidence | Limits |
| --- | --- | --- |
| A32 | [10 finite native cases](A-finite-results.json): 2032 paired edges,143 accepted pulses. [Actual2M watchdog](watchdog-A-v10-result.json): 2,000,000 oldRUN edges; all5 native assertion groups have0 failures;20 tail edges. Qualified earlier current-source scalar witness supplies the planned standalone TX_REQ/TX_LOAD/DRIVE/ROUTE classes. | New short cases are not a complete protocol map. Earlier scalar reuse retains its original bounded qualification. |
| B64 | [Qualified-reuse audit](qualified-reuse-audit.json): 466 unique bindings matched; E25 has25 passing cases and S13 has13 passing cases. B40 named class rows and P20/H32/E25/S13 retain separate original ledgers and fixtures. No B rerun. | Counts are not added into a universal suite or transferred to A/C. |
| C128 | [29 finite native cases](C-finite-results.json): 7014 paired edges,130 accepted pulses. [Actual2M watchdog](watchdog-C-v10-result.json): 2,000,000 oldRUN edges; all5 native assertion groups have0 failures;20 tail edges. Includes resident PHASE/BYTE, ORIGIN0/1, gates, repeat/tail, bounds and cancellation. | Selected operands/paths only; resident microcommands do not prove standalone scalar classes. |

[Operation audit](operation-coverage-audit-v1.json) joins **259 independently
prepared expected paths** to actual native edges, exact loaded records, PC,
held validity and action/terminal effects. Both A and C have selected evidence
for all24 named scalar classes:23 ordinary/normal-terminal classes plus the
dedicated FAULT veto class. Unreachable fillers, patched-invalid NOPs, vetoed
bounds rows, skipped FAULTs and following ENDs on negative paths receive no
ordinary execution credit. This audit supplements the independently authored
primary behavioral checkers; it is not another independent behavioral oracle.

The complete finite startup audit passes39/39 captures. Only the exact first
synchronous-clear PRE running=X exemption is allowed; clear POST status/elapsed
and the declared RUN window are checked. This does not prove asynchronous reset,
reload/recovery or clock-loss behavior.

### Watchdog provenance and preserved failures

The native runs completed, but their original independent checks rejected the
standard initial parameter-only Icarus VCD block. Those original attempts remain
FAILED at their pipeline checker stage. New v9 checker source permits exactly
that pre-time declared-parameter block and still rejects runtime filtering/dumps.
Its33 synthetic methods pass. NEW post-run validation manifests bind this checker
separately from the original execution freeze; no producer manifest is changed.

The first invocation of the new checker selected an older same-basename case;
strict hash/applicability checks rejected it and those failures remain retained.
The adopted v10 invocations use the exact host-qualified v7 case identities.
A/C v10 checks and separate safety supplements are accepted with no errors.

The independent watchdog checks cover bounded paired internal landmarks and the
entire continuous clock/public calendar. Every-edge internal-state assertions
come from SHA-bound native receipts. This is **not independent full2M internal
state proof**. See [A validation provenance](watchdog-validation-A-v10.json),
[C validation provenance](watchdog-validation-C-v10.json),
[A safety supplement](watchdog-A-safety-result.json) and
[C safety supplement](watchdog-C-safety-result.json).

### ChipSim combined witness

[Linked capture](chipsim-linked-result.json) passes the unchanged independently
prepared linked validator: **511 observed signals within the fixed512 cap,
4124 events and all36 public DUT ports matching native/debug traces**. It checks
raw/portable object and event correspondence, embedded source/process identities,
elaborated RTL, event-index signals, UI snapshots and portable-session roundtrip.

The first native fixture stopped on its EOF parser. A new fixture accepts trailing
whitespace/EOF while rejecting extra content;6 actual native format variants
passed their expected outcomes. Program bytes, candidate/shared RTL, timing and
capture limits are unchanged. The original failure remains retained.
This is a bounded A32 witness, not a repaired historical B capture, statement
stepping/writer causality, VCD delta-order equivalence or physical equivalence.

## Checker and fixture validation

| Suite | Passing methods/variants | Evidence |
| --- | --- | --- |
| Independently reviewed corrected common package | 32 | [Result](checker-baseline32-result.json) |
| Direct consumption and VCD joins | 14 | [Raw log](consumption-synthetic.stderr.log) |
| Timing compatibility with complete POST-PC fixture | 6 | [Raw log](timing-compatibility-v2.stderr.log) |
| Reviewed regression schema-v5 fixture | 18 | [Raw log](regression-schema-v5.stderr.log) |
| Safety initial-parameter VCD parser | 17 | [Raw log](safety-parser-v4.stderr.log) |
| Resident checker compatibility | 9 | [Raw log](resident-compatibility.stderr.log) |
| Final watchdog parser/provenance checker | 33 | [Raw log](watchdog-parser-v9.stderr.log) |
| Synchronous startup audit sensitivity | 4 | [Raw log](startup-synthetic.stderr.log) |
| ChipSim EOF/whitespace native fixture variants | 6 | [Result](chipsim-fixture-eof-tests/result.json) |

These denominators describe distinct test scopes; they are not additional native
candidate cases. Old failed tests and integration attempts remain preserved.
Corrections addressed checker dependencies, synthetic fixture/schema completeness,
strict initial-parameter parsing and public host-pulse/EOF materialization.
No DUT behavior, case expectation or G1 numerical target was changed.

## Storage and physical boundary

| Declared stored bits | A32 | B64 | C128 |
| --- | ---: | ---: | ---: |
| Nonarray Q | 358 | 374 | 515 |
| Total with128-byte image | 1638 | 1654 | 1795 |
| Total with256-byte image | 2662 | 2678 | 2819 |

B's historical optimized nonarray subtotal369 remains separately qualified;
the table uses declared374. These are diagnostic source storage counts, not
mapped area or a winner ranking. Costs name execution, image, payload,
loader_host, pin_policy, conditioning, safety_reset and clock_physical.
Comparable whole-system category totals remain unknown. The execution256-bit
and40% usable-system targets remain provisional G1 constraints, not passed tests.

The active ASIC top is still the G0 counter. All17 protected source/config hashes
match the restart baseline. The existing separate memory/fetch routing/STA
experiment does not qualify a whole candidate. No synthesis, physical, formal,
public release or new push was performed by this completion work.

## Remaining project work

G2.02–G2.04 retain full UART TX/RX, SPI modes0–3 and Standard/Fast I2C mappings,
timing/cycle budgets and branch-specific feasibility failures. Known A SPI and C
Fast-I2C timing conflicts remain negative evidence. G2.05 must establish critical
implementation/whole-system costs; G2.06 compares candidates; G2.07 reviews any
selection. No winner, final ISA/member or G2 gate pass follows here.

The finite ledger explicitly retains these additional gaps: scalar missed-due
D+1 with no ready action; WAIT with active due; actual scalar WAIT success/expiry
tie; broad simultaneous numeric-fault arbitration; complete TX/RX lifetime and
every pending-stage cancellation matrix; full push-pull/open-drain/peer X/Z and
subclock input matrix; reload/ARM extents, asynchronous reset/isolation/recovery;
full framed host/CRC/COMMIT; conditioning, clock loss, pads/board and PPA.
Global REQ-023/016/002 remain unverified. These are named future obligations,
not omissions silently converted into G2.01 proof.

## Review attribution and integrity

This final disposition is a **current-agent review** using separately authored
primary checkers, original independent source reviews and actual retained native
results. It does not claim a new independent human certification.
[Final audit](completion-evidence-audit-v1.json) matches **28,865 unique producer
bindings**, all17 protected sources and276 reusable package files, with no
findings. [Qualified reuse](qualified-reuse-audit.json) separately matches466
bindings. Native producer manifests, stdout/stderr, images, trace/VCD, commands,
tool identities, failed receipts and source snapshots remain available.

The following requirement disposition table carries forward every item in the
frozen preparation ledger. The original ledger remains unchanged; its pending
results describe preparation time.

| Preparation ledger item | Current G2.01 disposition | Evidence |
| --- | --- | --- |
| All24scalar class names | Selected finite scope verified; broader limits retained | [record1](operation-coverage-audit-v1.json), [record2](qualified-reuse-audit.json) |
| Serialized fetch cold/last legal row and registered fill | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json) |
| OLD scalar endpoint/data/condition/branch/loop | Selected finite scope verified; broader limits retained | [record1](operation-coverage-audit-v1.json) |
| WAIT continuous qualification false reset/STAMP | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json) |
| Due/limit/WCFG scalar timing representatives | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json) |
| Scalar missed due atD+1 no ready/action | Deferred; remains unverified | Named gap above; no pass |
| WAIT with active due is illegal | Deferred; remains unverified | Named gap above; no pass |
| Actual WAIT stable-success and expiry sameedge | Deferred; remains unverified | Named gap above; no pass |
| Early static13 and target bounds14 | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json) |
| Multiple simultaneous faults min numeric and STOPpriority | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json) |
| RXsnapshot commit prefix publication and cancellation | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json) |
| TX/RX lifetime negative matrix and pending-stage cancels | Deferred; remains unverified | Named gap above; no pass |
| C PHASE ORIGIN0/1 resident repeat tail | Selected finite scope verified; broader limits retained | [record1](C-finite-results.json) |
| C BYTE fixed pipeline and selected modes | Selected finite scope verified; broader limits retained | [record1](C-finite-results.json) |
| Actual2M watchdog and terminal cancellation | Selected finite scope verified; broader limits retained | [record1](watchdog-A-v10-result.json), [record2](watchdog-C-v10-result.json), [record3](watchdog-A-safety-result.json), [record4](watchdog-C-safety-result.json) |
| tightF1 initialclear and clearPOST | Selected finite scope verified; broader limits retained | [record1](startup-audit-result.json) |
| Lifecycle reload/ARM extents/recovery reset isolation | Deferred; remains unverified | Named gap above; no pass |
| Pin lifetime PP/OD policy route peer low X/Z subclock | Selected finite scope verified; broader limits retained | [record1](C-finite-results.json), [record2](chipsim-linked-result.json) |
| Rawcallbacks/VCD/4state retention | Selected finite scope verified; broader limits retained | [record1](A-finite-results.json), [record2](C-finite-results.json), [record3](completion-evidence-audit-v1.json) |
| Complete UART RX/SPI/I2C and framed host baseline | Deferred; remains unverified | Named gap above; no pass |
| ChipSim combinedsource+waveform capture | Selected finite scope verified; broader limits retained | [record1](chipsim-linked-result.json) |
| Cost/provenance/physical claims | Selected finite scope verified; broader limits retained | [record1](completion-evidence-audit-v1.json), [record2](../../../examples/g2-evaluation-harness/validated-g201/costs/A32.json), [record3](../../../examples/g2-evaluation-harness/validated-g201/costs/B64.json), [record4](../../../examples/g2-evaluation-harness/validated-g201/costs/C128.json) |
| B40class retained exact-source evidence | Qualified exact-source reuse verified | [record1](qualified-reuse-audit.json) |

[Machine-readable scope and remaining limits](requirement-disposition.json) preserves each original selected-scope/unknown statement alongside its current evidence disposition.
