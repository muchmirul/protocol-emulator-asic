# Independent read-only review: A/C shared serial payload

2026-11-04. AI source/evidence review only. No implementation authority, task acceptance, human certification or native rerun.

## Verdict

**No blocking discrepancy found in the current isolated data-component contract.** The RTL implements the reviewed AC §1 serial/payload lifetime rules with old-state RHS, bounded stores, fixed TX response and RX commit stages, and global cancellation before effects. Declared storage is **318 bits total / 62 nonarray bits**, with one initialized TX extent, not a separate armed-TX subset counter.

This is **not executable A/C candidate evidence**: no resident record decode, sequencer, image/fetch, pins, condition/F selector, protocol mapping or C BYTE controller is present. The unit bench drives public component proposals directly; this is appropriate here but cannot replace future loaded controls. No A/C early-proposal/timing or C ORIGIN decision was made by this component or this review. No G1, G2.01, G2.02–.07 or linked Requirement closure follows.

The final native evidence is **367 checks, 443 tick records and 443 actual rising edges**, compile/native exit0. The parent's preliminary366 count refers to the previous attempt. That attempt has445 physical rising edges for443 tick records and is correctly retained as a nonfinal bench limitation, not sold as equivalent complete-edge evidence.

## Reviewed authority and exact source

Read current `examples/g2-connected-model/ac-shared/{README.md,g2_ac_serial_payload.sv,tb.sv}`, the exact `candidate-ac-control-formats.md` §1/A/C BYTE contract and bounded review §3; read all three frozen unit attempts, their source inventories, manifests, command/native/compile/version logs, latest post-identity check, and the worker's `ac-shared-data-result.md`. Existing G1 approval/workflow and the earlier all-three acceptance audit remain the boundaries.

| Current file | SHA-256 |
|---|---|
| `g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| `tb.sv` | `1f2691a00315efedbf2ce0bc349a770121e010438be45665c91739346bba75c2` |
| `README.md` | `be99345493668975a53353aca499f109a99c60d00c98a11bb77861f5579f60d0` |

All three current files match the last frozen attempt `ac-data-20261104T024314019334Z`. AC format source SHA-256 is `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`; bounded review is recorded in that attempt's source inventory.

## Contract, guard and connection review

Line references below are to the current RTL; the final frozen RTL is identical.

| Concern | Independent source/evidence finding |
|---|---|
| Fixed state and ports | Lines34–35 declare exactly TX16×8 and RX16×8. TX writes are off RUN, sequential initialized-prefix only (53–54,132–138). Runtime TX response uses one old pending address (140–144). RX has one pending snapshot→array write (145–149), plus bounded off-RUN combinational read (87–88). The read/write phases/ports are explicit; no runtime host payload access or uncharged second store exists. These are logical SV ports, not qualified SRAM collision/electrical behavior. |
| Single TX bound | `initialized_tx_count5` is retained at start and cannot be changed in RUN. `start_tx_count` is a validation wire only: equality to initialized extent and≤16 (55–57). `consumed5` increments only accepted TX_LOAD (157–159). This follows AC §1's initialized extent. The retracted323-bit armed-subset proposal is not in any frozen executed RTL. |
| Complete load/shift lifecycle | LOAD requires neither unpublished collect nor old RX pending (58–59); TX_LOAD additionally requires old response-valid (60–61). DRIVE requires ShiftValid; SHIFT additionally nbit<8 (62–65). DROP rejects pending RX (66–67). RX_PUSH requires valid/collect/nbit8/no pending/free capacity (74–78). Thus no new load overwrites a partial or complete unpublished byte; no ninth shift or same-edge post-shift publication. |
| Conflict rejection | Action population count3 fits all seven controls; host count2 fits three controls. Only DRIVE+SHIFT is allowed as a raw two-command pair (41–52). All other combinations reject0x13. A's controller must enforce its **stricter one-primary-effect** rule; accepting a shared C-capable pair in the component does not give A a second effect. Off-RUN command combinations and RUN host mutation reject before writes. No fault-only registered report is mistaken for the pre-edge veto. |
| Old-state serial source | DRIVE at166–167 and SHIFT at168–170 use nonblocking assignments from old Shift. `proposed_driven`82 selects that same old endpoint, without storing a bypass. Legal same-edge left A6/insert1 produces Shift4D/Driven1; right4D/insert0 produces26/Driven1. LOAD+DRIVE and LOAD+SHIFT reject rather than forward new data. This wire is for parent policy checks, **not a pin output**. |
| TX automatic stage | TX_REQ only stores pending/index162–165. Old pending causes registered response at the next edge140–144, independent of ordinary `action_accept`. Response does not overwrite Shift. Guard evaluation is old-state, so TX_LOAD at q+1 faults and suppresses even the automatic response; earliest use is q+2. Response can hold indefinitely until accepted consume/cancel; second pending/valid request faults. No implicit source wait or response bypass. |
| RX automatic stage | RX_PUSH stores old Shift/index172–175; it does not grow count or clear collect. Old pending commits old slot145–149 on the next edge, once, independent of `action_accept`; only successful commit clears collect. LOAD/DROP with pending RX reject even on the potential commit edge, so they cannot overwrite/rescue a pending byte. Later shifts/bytes do not rewrite the earlier complete prefix. |
| Global atomic veto | `stage_enable`83 includes running/no clear/cancel/global_veto/raw_fault; both automatic and ordinary enables depend on it84–86. Sequential priority clear→cancel/raw fault/running veto→start→off-RUN→runtime92–151 blocks every automatic/action write on a veto edge. Cancellation invalidates TX/RX/serial lifecycle but retains Shift, Driven, addresses/data, consumed and complete RX prefix. Parent owns output release/status/recovery. Caller must cancel on departure from RUN; merely dropping running can freeze pending state, as README explicitly warns. |
| Reason composition / loops | Raw guard causes depend on proposals and old state, not accept/veto/cancel (40–81), so wiring raw reasons into a parent global veto does not itself create a reject-to-cancel loop. Local order is **hex0x13 then0x16 then0x17**, numerically correct. Every frozen executed RTL and its literal test expectations use these values. The reported earlier decimal-literal error was corrected before native evidence; do not count it as an executed failure. Parent still combines **all** global reasons/priorities; this component is not the whole reason arbiter. |
| Invalid memory / start | No array initialization/reset. Invalid read returns native X; TX use is bounded by successfully initialized prefix; RX use by committed count. Start clears private data/valid/counts and latches RX capacity without clearing arrays/TX extent116–131. Synchronous `clear` zeros all finite metadata but is not silicon reset or selection isolation. No arbitrary-X-control fault qualification is claimed. |

### Relation to A and C BYTE sequencing

The component supplies exactly the **data stages**, not their controller schedule. A must still pay actual record delivery between TX_REQ/TX_LOAD or RX_PUSH/next action. C BYTE must explicitly sequence: TX requestS→responseS+1→loadS+2→optional driveS+3→retireS+4; PUSH+TX snapshotS→commitS+1→requestS+2→responseS+3→loadS+4→driveS+5→retireS+6; PUSH-only retireS+2. An ordinary action stall must not defer automatic q+1 response/commit. Abort on any substep must prevent later use. No substate/retire logic here proves those end-to-end schedules. No pin routing is attached automatically.

## Independent inspection of existing native traces

I parsed the existing VCD text without invoking any compiler/simulator or importing the project. Native outputs, frozen bench assertions and source review are separate evidence layers. These read-only observer checks do not generate controls or emulate candidate execution.

| Frozen attempt | Recorded compile/native exit | Native selftest | Independently counted VCD rising edges | Disposition |
|---|---|---|---:|---|
| `ac-data-20261104T024028278271Z` |0/0|256 checks /251 ticks|251|Initial narrower suite; integer combinational population counts. Retained, not final source. |
| `ac-data-20261104T024143934519Z` |0/0|366 checks /443 ticks|445|Expanded source/current DUT; older10ns bench has two physical edges not represented by tick records. Not full-edge evidence. |
| `ac-data-20261104T024314019334Z` |0/0|367 checks /443 ticks /443 physical_edges|443|Final100ns bench, physical/logged edge equality assertion. VCD1ps, first rise50,000ps, last44,250,000ps, terminal44,300,000ps. |

The final parsed pre-edge/public-control and settled post-edge samples produced **2,877 targeted predicate checks with no discrepancies**: inputs stable at sample timestamp; start/clear/veto finite metadata; public preload-backed TX data; old-valid request/response/consume; RX old snapshot/count/commit; old Shift endpoints/shifts; unselected holds. Counts describe these bounded observer predicates, not formal proof or coverage percentage. Observed323 accepted raw-action edges,24 automatic TX responses,18 successful RX commits,40 cancellation/veto edges including29 raw-fault edges. Sample18 has oldA6→new4D/Driven1; sample97 snapshots old3D with RXcount0, with no same-edge publication. Independent observer predicates do not replace the bench's later RX public readback assertions.

The frozen bench expectations are literal hand-derived values rather than a shared DUT model function. It calls no force/release and does not initialize DUT private state. Public preload establishes every used TX byte. Assertions fail on unknown predicates using `!==1'b1`; invalid read X is explicitly tested. It checks initialized limits0/3/16, address0..15, rejected17th preload/consume, legal/illegal lifecycle, both shift directions, pending and valid TX cancel, q+1 fault/veto, full/zero RX, successful/canceled bytes and retained prefix, LOAD/DROP pending global rejection, lowest simultaneous local cause and terminal idle. Most ordinary commands change after a falling edge; final clock enlargement prevents assertion-task delays crossing an unnoticed rising edge. No protocol clock result follows from either fixture frequency.

### Coverage limits worth retaining before integration

No source defect is inferred merely from absent combinations. The final suite does **not** exercise: three-or-more simultaneous action bits; simultaneous off-RUN commands or host+raw-action combination; accepted nonconflicting raw action on the same edge as automatic response/commit; TX_LOAD with collect1; malformed raw proposal while action_accept0; clear coincident with pending work. Source inspection covers their explicit logic, but the tests do not independently establish those combinations. A compact future integration/unit addition should cover the relevant coexistence and conflict boundaries, especially accepted auto+ordinary overlap and TX collect1; do not claim exhaustive direct-interface combinations now.

No negative/corruption sensitivity suite or mutation/formal proof was run. Whole-controller watchdog/STOP priority, pin policy/release, conditioned old Observed/F source selection, clock/stall due semantics, C BYTE steps, A serialization, host complete/partial lifecycle and loaded-program execution remain outside this unit evidence. The isolated suite's public controls are not “free ports” when used as this interface; they would become an invalid bypass if a candidate fixture drove them instead of the frozen SV decoder/sequencer.

## Storage/cost reconciliation

| Stored group | Bits |
|---|---:|
| TX16×8 + RX16×8 raw arrays |256|
| Shift8 + Driven1 + ShiftValid1 + nbit4 + collect1 |15|
| TX response8 + valid1 + pending1 + address4 |14|
| RX pending data8 + valid1 + address4 |13|
| initialized_TX/consumed/RXcapacity/RXcount, each5 |20|
| **Total / nonarray** |**318 /62**|

The3/2-bit population counts and action/stage/fault wires are fully combinational, not extra Q bits. State outputs expose actual registers rather than duplicate observers. No separate armedTX5 or hidden validity mask. Generic arithmetic, guard comparators, selectors/fanout and read mux have real implementation cost beyond this inventory. Their technology area is **unknown**, not0. Host/parser/CRC/staging/lifecycle, controller/fetch/conditions, GPIO/route/policy, observation/CDC, watchdog/reset/selection/isolation and clock/physical support are absent/not-qualified, not included or free. This62bit component inventory cannot be substituted for either whole A236/C391 proposed execution tally; ownership/classification must be reconciled when integrated. No synthesis, physical, Evolve or reset implementation was performed.

## Provenance findings

- All13 frozen input records match their byte counts/SHA-256 in **each** attempt. Every listed manifest output also matches:11/7/14 outputs respectively. Final current README/DUT/TB match snapshots. Final41 recorded tool/wrapper/ivl-support file identities match their current bytes too. This is reproducibility inspection, not authenticated attestation.
- Final inventory records freeze at `2026-11-04T02:43:14.040944+00:00`, before compile start `.041480`. Compile argv names the **frozen absolute DUT and TB**, not live source. All attempts preserve command argv/cwd/start/finish/exit/log, native executable, VCD, input inventory and output manifest. Version logs identify Icarus/vvp12.0; final resolution/version calls occur after native execution, while tool-file hashes are present in the before-build inventory and verified after.
- The live project `scripts/run-tool.sh` is invoked, with wrapper and activate source snapshots plus hashes. It sources the project environment and resolves tool wrappers to the recorded binaries. This is stronger than version text alone, but does not freeze every dynamic system dependency or cryptographically attest command execution/chronology. Do not overstate it.
- Sole compile warning is expected `@*` sensitivity to all16 RX array words for off-RUN read. All retained compile/native commands exit0; earlier source proposals corrected before first execution are not nonexistent failed native attempts. All three actual attempts are retained, including the middle edge-accounting limitation.
- Worker result accurately distinguishes the final367/443 from earlier366/443-with445 edges and records clock10ns→100ns as a **fixture change**, not a G1 change. DUT has the same SHA-256 in attempts2/3. Reasons are hexadecimal in all three executed builds. No separate armed subset is present in any executed snapshot.

Final evidence directory: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-data-20261104T024314019334Z`.

Final manifest SHA-256: `aa64e6d78049624eda86eef20df6c4318f2ca09e0830f1cb24c2141a26b88752`.
Final native-log SHA-256: `5b81c201155948c98753da9bab2ef8c9a23c274e60421d682549523d4ac34ae9`.
Final VCD SHA-256: `6e30ac8662a2d3d08fdbe9bedb7d6be3c7ee9244bad7f8021273242dc4337c77`.
Worker-result SHA-256: `e17cdc166cbebdd117a57e047d8c14d222721d9eb3cd9cccf2f1d899c257d2ec`.

## Review scope and handoff

Only existing text/JSON/VCD reading, Python observation/hashing and this **new external report** were performed. No repository/Notion edits, source changes, native/project/tool invocations, private-state injection, dependency installation, memory/status update, G1 changes or new constants. Assumptions: ordinary controller inputs are known at sampled edges; caller enforces documented off-RUN permission and cancellation-on-exit; actual future candidate owns source selection and all global faults. These are explicit interface responsibilities, not silently implemented support.

**Handoff:** retain this as favorable bounded component review with the test limits above. Integrate only under separately reviewed A/C controls and branch-specific acceptance checks. Do not rename isolated direct-control assertions as loaded-candidate, native-protocol, physical-safety or G2.01 completion evidence.
