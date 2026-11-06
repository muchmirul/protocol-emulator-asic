# A/C shared serial payload — bounded component result

2026-11-04. Experimental component only, for parent review before integration.
No candidate ISA/member selection, G2.01 acceptance, loaded-candidate execution,
independent human certification, protocol timing or physical qualification.

## Delivered and exact identity

Only new repository directory edited: `/home/dev/protocol-emulator-asic/examples/g2-connected-model/ac-shared`.
README was written before RTL/test implementation, then refined before later
frozen attempts. Its table defines state -> connected sources -> old guards ->
next/hold/conflicts; native assertions use literal hand-derived expectations,
not a shared behavior function or DUT private-state force/initialization.

| File | SHA-256 | Bytes |
|---|---|---:|
| `g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` | 7231 |
| `tb.sv` | `1f2691a00315efedbf2ce0bc349a770121e010438be45665c91739346bba75c2` | 16706 |
| `README.md` | `be99345493668975a53353aca499f109a99c60d00c98a11bb77861f5579f60d0` | 10127 |

Final before-build source inventory: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-data-20261104T024314019334Z/source-identity.json`.
Final output manifest: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-data-20261104T024314019334Z/manifest.json`.
Final source snapshots: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-data-20261104T024314019334Z/source-identity/`.
All final snapshots match current source and frozen/read authority documents.
All recorded tool files also match their before-build hashes after the run.
Parent's protected13 readback matches13/13; see `post-identity-check.json`.
No existing shared primitive/B/A/C assembler, protected file, active ASIC,
Notion or archive was edited. No ChipSim/Evolve/physical/reset-release work.

## Interface and exact semantics

- Synchronous `clear/run_start/cancel`, controller old `running`, ordinary
  `action_accept` and pre-edge `global_veto`. No asynchronous behavior or
  reject-to-cancel combinational loop: raw local guards do not read accept,
  veto or cancel. Global composition must choose the lowest numeric G1 reason.
- Raw proposed `load_literal/tx_req/tx_load/drive/shift/rx_push/drop`, direction,
  selected bit, literal and collect. Only DRIVE+SHIFT is a legal raw multi-action
  combination. All others reject0x13 as direct-interface misuse, not a new ISA.
  Future A must issue only one primary; C may issue the documented pair.
- Raw local cause wires expose illegal0x13, TXempty0x16 and RXfull0x17 before
  accept, using **hexadecimal** G1 codes. `proposed_driven` is a raw old endpoint
  wire for parent pin-policy checks, independent of accept/veto. Stored Driven
  changes only on accepted DRIVE or synchronous clear/start.
- TX16 public ordered off-RUN writes maintain a single initialized extent.
  `start_tx_count5` validates **equality** with that extent, not an armed subset
  mode or extra stored counter. RX capacity5 is latched at legal start.
  Invalid start bounds reject before replacing capacity/counts.
- Request q latches consumed index, registered TX16 response q+1, earliest
  old-valid TX_LOAD q+2. Response holds; consumption increments only accepted
  TX_LOAD. Missing response is0x13, not implicit wait. Pending/valid overissue
  rejects. Automatic TX response observes global veto independently of ordinary
  action_accept (so a fetch stall cannot change the specified latency).
- LOAD requires no unpublished collect and no pending RX. Eight shifts maximum.
  DRIVE+SHIFT both read old Shift: A6, left insert1 -> Shift4D and Driven1.
  Neither a load nor new shifted endpoint bypasses old-state selection.
- RX_PUSH snapshots old complete Shift/index with collect/nbit8/free capacity.
  Slot commits on next edge, once, then increments RXcount and clears collect.
  Automatic commit observes same global veto, not action_accept. STOP/global
  fault/cancel on commit suppresses byte/count and retains earlier prefix.
  DROP never deletes published bytes and is illegal with pending RX.
- Cancel/raw fault/running global-veto kills pending/valid/serial lifecycle
  without byte/count/Shift/Driven writes. Previous prefix and consumed count
  hold; wrapper owns release, termination status and recovery. Caller cancels
  before dropping RUN. Off-RUN RX reads are gated by RXcount and return X when
  invalid. No TX/RX array reset, initialized-word coercion or stale-byte validity.
- Legal action_accept=0 holds that named action; malformed proposals still
  assert raw faults. Whether a controller proposes before an exact due edge is
  outside this component. No scalar-due or C ORIGIN0 decision was made.

## Actual finite storage / constants

TX16x8 + RX16x8 =256 bits; serial Shift8/Driven1/ShiftValid1/nbit4/collect1=15;
TX response8/valid1/pending1/address4=14; RX slot8/valid1/address4=13;
initializedTX/consumed/RXcapacity/RXcount each5=20.
**Total318 stored bits,62 nonarray.** Combinational population counts3/2 bits
are not state. No additional diagnostic/event registers. Store ports and stage
ownership are in README. This is an itemized declared inventory, not synthesis
area or whole-system cost. Host/loader, controller/fetch/condition, pins/policy,
conditioning, safety/reset/watchdog and clock/physical support remain absent
and unknown, not free or zero. No approved G1 numerical constant changed.

Existing experiment limits retained: TX16, RX16,8 shifts, address4/count5;
one TX response slot, one RX pending-write slot. A fixture clock was changed
from10ns to100ns only to prevent assertion-task delays from crossing unintended
edges; neither clock is a20MHz protocol result or a qualified timing profile.
Synchronous fixture lifecycle is not the physical G1 reset/selection circuit.
Real2,000,000-tick watchdog belongs in the future controller, not this slice.

## Actual native attempts, all retained

Every attempt froze all DUT/TB/README inputs and authority/tool-wrapper inputs
before compilation, compiled the frozen absolute SV paths through the project's
`scripts/run-tool.sh iverilog`, then ran `scripts/run-tool.sh vvp`. Exact argv,
cwd, UTC times, actual exit/log/duration and native executable hashes are in
each directory. Tool wrappers and actual binaries/ivl support files were hashed;
Icarus/vvp12.0 stable version logs and resolution identify the tools used.
The live project wrapper is invoked (frozen copy and before/after identity
retained); this is reproducible local evidence, not authenticated attestation.

| Attempt | Compile/native exit | Assertions / tick records | Disposition |
|---|---|---|---|
| `ac-data-20261104T024028278271Z` |0 /0|256 /251|Initial bounded pass; earlier bench revision retained. |
| `ac-data-20261104T024143934519Z` |0 /0|366 /443|Expanded TX/RX checks;10ns clock allowed two unlogged physical edges, so not final edge-accounting evidence. |
| `ac-data-20261104T024314019334Z` |0 /0|367 /443|Final100ns fixture; physical_edges==logged_edges assertion passes; independently parsed VCD has443 rising transitions. |

Final log: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-data-20261104T024314019334Z/native.log`.
Final VCD: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-data-20261104T024314019334Z/unit.vcd` (timescale1ps, end44,300,000ps).
Final compile warning: Icarus reports `@*` sensitivity to all16 RX array words;
this is expected for the off-RUN combinational read, not a failed compile.
No native/compile nonzero attempt occurred. Earlier evidence limitations and
pre-run code corrections are retained rather than relabeled as failures/passes.

### Exercised assertions (not exhaustive/formal coverage)

- Ordered preload, out-of-order and17th write rejection; invalid start TX/RX
  bounds and equality/subset misuse; RUN host mutation rejection; start-zero
  private state and immutable array/preload lifetime.
- TX request/index/no same-edge response, q+1 register, held valid over idle and
  unaccepted load, exact once consumption, q+1 TX_LOAD missing-source rejection,
  pending/valid duplicate request, cancel pending and valid stages, global veto
  on response edge; empty extent and every address0..15/count16.
- Left/right old endpoint, legal DRIVE+SHIFT oldA6->4D/Driven1, unselected hold,
  unaccepted proposed output no write, global veto suppressing Shift/Driven.
  Missing source, LOAD+DRIVE/SHIFT conflicts, partial and complete unpublished
  overwrite, early PUSH, ninth shift and DROP unpublished bytes.
- RX old snapshot/index vs next-edge commit, action_accept-independent commit,
  no duplicate count, DROP/LOAD pending fault suppressing potential commit,
  explicit cancel/global veto on commit, first3D prefix surviving canceled second
  byte, later C3 publication, full and zero capacity, raw simultaneous13/16/17
  causes with lowest0x13, all16 RX indices/count16 and off-RUN readbacks.
- Runtime/off-prefix read invalid/X, restart hides stale array words; final
  terminal idle tail and443/443 physical-to-recorded edge accounting.

### Review changes before/between attempts

Parent initially requested a distinct armedTX subset bound, then retracted it
on exact proposal/G1 review **before first native attempt**. The323-bit proposal
is superseded; final uses single initializedTX extent/318bits. Parent caught an
incorrect decimal reason literal proposal before the first run; code and
independent literal bench expectations use0x13/16/17 in every executed build.
Between attempts1/2, combinational command-count widths were tightened from
integer to3/2 bits; full16RX and more lifecycle assertions were added. Between
attempts2/3, only bench clock/edge accounting and corresponding README changed.
The final DUT identity is unchanged between attempts2 and3.

## Limits and handoff

Selftests are hand-derived isolated component assertions by this implementation
agent, not independent certification. No testbench control stream is represented
as loaded A/C execution. Parent must review exact interface/semantics, integrate
actual controllers, and add independent candidate checks. No controller,
assembler, host framing/CRC/COMMIT, watchdog, asynchronous reset/selection,
actual pins, conditioning/CDC, ChipSim capture, synthesis or physical evidence.
No architecture winner, full protocol pass, G2.01 closure or Notion update.
