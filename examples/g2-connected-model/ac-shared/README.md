# Experimental A/C serial payload component

Model-first component contract, 2026-11-04. This is the identical data-lifetime
slice specified by `candidate-ac-control-formats.md` §1 and
`bounded-definitions-review.md` §3, not the unguarded B serial slice. It does not
select an ISA, implement a controller, or provide loaded-candidate execution
evidence. The isolated bench drives only these public component controls.

## Concrete interface and ownership

All inputs are sampled on the rising `clk` edge. `clear`, `run_start`, `cancel`
are synchronous fixture/lifecycle controls, **not a silicon reset design**.
`running` is the controller's old RUN state. `action_accept` is the final ordinary
action eligibility/acceptance input. `global_veto` is the pre-edge external veto
(STOP, fault, termination, policy, watchdog); it suppresses automatic stages too.
Raw controls are proposed actions, not writes. A legal named action holds when
`action_accept=0`; a bad proposed old guard still appears on raw fault wires.
The candidate controller decides when to present proposals (including before a
due edge); this component does not settle that separate timing policy or turn a
missing source into a wait.

Raw action inputs: `load_literal`, `tx_req`, `tx_load`, `drive`, `shift`,
`rx_push`, `drop`; sources: `literal_data[7:0]`, `load_collect`, `dir`, `bit_in`.
`dir=0` selects bit7 and shifts left; `dir=1` selects bit0 and shifts right.
The future controller selects `bit_in` from its legal old observation/F/constant
sources; this component has no pin/condition selector or testbench bypass.

Off RUN: `tx_begin` starts a fresh initialized prefix (count=0), then ordered
`tx_we, tx_addr[3:0], tx_data[7:0]` writes require addr=old initialized count<16.
The stored `initialized_tx_count[4:0]` is the initialized preload extent and
immutable RUN TX bound. There is no distinct armed subset counter;
`start_tx_count` only validates equality to this extent.
`run_start` requires !running, `start_tx_count[4:0]==initialized_tx_count`,
`start_tx_count<=16`, and `start_rx_capacity[4:0]<=16`; it latches only
`rx_capacity` and zeros execution private
state/count/valid without clearing either array or initialized TX extent.
Capacity0 disables RX; an empty TX prefix is permitted and guarded at TX_REQ.
All host framing, image loading/arming, recovery/partial flags and lifecycle
permissions are outside this interface. Caller owns off-RUN authorization.

Off-RUN `rx_re, rx_addr[3:0]` produces combinational `rx_read_valid` only when
addr<`rx_count`; otherwise `rx_read_data=8'bx`. This is a bounded readout port,
not runtime access. No array is reset or implicitly initialized.

State outputs are the actual storage, not duplicated observation registers:
`shift_data[7:0], driven, shift_valid, nbit[3:0], collect`, four five-bit metadata
counts (`initialized_tx_count, consumed, rx_capacity, rx_count`), TX response
`tx_response_data[7:0], tx_response_valid, tx_pending, tx_pending_addr[3:0]`, RX
slot `rx_pending_data[7:0], rx_pending_valid, rx_pending_addr[3:0]`.
Derived wires: `proposed_driven` selects the old endpoint when `drive` is raw
asserted (otherwise old Driven), allowing pre-accept pin-policy checks;
`raw_illegal`, `raw_tx_empty`, `raw_rx_full`, `raw_fault`, `raw_reason[7:0]`.
These raw fault wires never depend on action_accept, global_veto or cancel, so
there is no reject-to-cancel combinational loop. Reason is lowest numeric local
reason (G1 hexadecimal): 0x13 illegal, then0x16 TX empty, then0x17 RX full, or0. The parent combines
these raw reasons with all G1 reasons before acceptance; they are not sticky
host fault status. `action_fire`, `tx_response_fire`, `rx_commit_fire` expose
actual accepted edge enables without extra state.

## State -> connections -> old guards -> next/hold/conflicts

All guards and RHS use old state; unselected state holds. A guard failure vetoes
**all** same-edge ordinary/automatic effects, not just its requested write.

| Stored state | Connected sources | Old guard / event | Next state / hold / conflict |
|---|---|---|---|
| TX16 x8; initialized count5 | ordered public write data/address | !running, tx_we, addr=count, count<16 | write one byte/count++; tx_begin zeros extent only; run_start retains extent and bytes. RUN host writes reject13. |
| Shift8, valid1, nbit4, collect1 | literal8 or old TX response8 | LOAD requires !collect and !RX pending; TX_LOAD additionally old response valid | Shift=source, valid=1,nbit=0,collect=load_collect; consumed++ and response valid=0 only for TX_LOAD. Missing source rejects13. |
| Driven1 | old Shift[7] if dir0 else old Shift[0] | DRIVE needs ShiftValid | Driven=old endpoint; SHIFT never changes Driven. Proposed wire is not a stored/output bypass. |
| Shift8,nbit4 | old Shift and bit_in | SHIFT needs ShiftValid,nbit<8 | dir0: {old[6:0],b}; dir1: {b,old[7:1]}; nbit++; ninth shift rejects13. |
| valid,nbit,collect | constant0 | DROP requires !RX pending | valid=0,nbit=0,collect=0; Shift/Driven/published RX hold. |
| TX pending1,address4 | old consumed[3:0] | TX_REQ: !pending,!response_valid and consumed<initialized<=16 | latch requested index/pending; consumed and Shift hold. Second outstanding request rejects13; empty rejects16. |
| TX response8,valid1,pending1 | TX16[old pending addr] | old pending, running, no raw fault/global veto/cancel | at q+1 latch byte, valid=1,pending=0. Request at q cannot respond on q. Earliest TX_LOAD q+2; response holds without consumption until accepted load. |
| RX slot8,valid1,address4 | old Shift,old RX count[3:0] | RX_PUSH: ShiftValid,collect,nbit8,!pending,count<capacity<=16 | snapshot byte/index into slot. Does not change count/collect. Missing lifecycle guard rejects13; full extent rejects17. |
| RX16 x8,count5,collect | old RX slot byte/address | old pending, running, no raw fault/global veto/cancel | next edge write old slot, count++,slotvalid=0,collect=0. Delayed commit never rereads Shift. |
| RX capacity5; execution serial/stages/counts | start capacity and constant0 | legal run_start, !running, no simultaneous commands | capacity=latch; consumed/RXcount/Shift/Driven/staging data/address/valid/nbit/collect=0; arrays and initialized TX extent untouched. |
| All execution valids, nbit,collect | constant0 | cancel, running global veto, or raw fault | discard TX pending/valid and RX pending; invalidate serial/nbit/collect. No consumption, commit, byte/count, Shift/Driven write. Earlier RX prefix survives. |
| All nonarray state | constant0 | clear | zero all nonarray state (including TX initialized count); no array writes. Dominates other controls. |

Direct-interface simultaneous raw commands are legal only for zero/one command
or the explicitly specified DRIVE+SHIFT pair. DRIVE+SHIFT both read old Shift;
LOAD+DRIVE, LOAD+SHIFT and every other multi-raw-command combination reject13
before effects. This does not add a candidate ISA rule: A's controller must
never issue two primary effects; C's phase may issue DRIVE+SHIFT. Automatic TX
response and RX commit may coexist with nonconflicting raw actions. LOAD or
DROP with old RX pending rejects13 even on its potential commit edge. RX_PUSH
with SHIFT/DRIVE is rejected rather than publishing a same-edge result.
`tx_begin/tx_we/run_start` are mutually exclusive, cannot accompany raw actions,
and are illegal in RUN; active raw actions are illegal off RUN. cancel/clear
are synchronous safety overrides, not extra ordinary action commands.

Priority: clear; then cancel/raw fault/(running && global_veto) discards
validity; then legal run_start; off-RUN preload; running automatic stages and
accepted raw actions. Ordinary actions need running && action_accept, with no
veto/cancel/raw fault. Automatic stages need running and no veto/cancel/raw
fault, **not action_accept** (fetch/timing stalls must not defer q+1 commit).
A global veto/cancel at a commit or response edge kills pending work; no retry
or hidden wait. On RUN exit the caller must assert cancel/global_veto before
dropping running. Output release is the controller's separate GPIO/route duty;
this module owns no output/OE port.

## Actual stored cost and limits

| Group | Stored bits |
|---|---:|
| TX16 + RX16 raw arrays | 256 |
| Shift8+Driven1+ShiftValid1+nbit4+collect1 | 15 |
| TX response8+valid1+pending1+address4 | 14 |
| RX slot8+valid1+address4 | 13 |
| initialized/consumed/RXcapacity/RXcount, each5 | 20 |
| **Total / nonarray** | **318 / 62** |

No extra stored diagnostics, counters or array-valid masks. Command population
counts are combinational three-bit (seven action controls) and two-bit (three
off-RUN commands) wires, not state. Two off-RUN/runtime-muxed
TX write/read paths (one byte per operation), RX pending-to-array write path and
off-RUN read path; one response slot per TX and RX. This is declared finite
storage, not mapped technology area. Native four-state invalid payload storage
may X; validity/read bounds prevent using stale arrays. Host/parser/CRC,
controller/fetch/condition/pin policy, observation/CDC, global watchdog/reset/
isolation and physical support are absent, not zero-cost. No G1 numerical
constant is changed. Limits16 bytes, eight shifts, four-bit addresses/five-bit
counts are the already specified experimental A/C capacities.

## Unit-check scope

`tb.sv` is a focused hand-derived isolated native bench. It never forces or
initializes DUT private state. Its arbitrary100ns fixture clock tests only edge
semantics, not20MHz protocol behavior or a qualified timing profile. Checks cover public ordered preload/bounds,
request q/response q+1/old-valid consume q+2, held valid/stalls/cancellation,
old A6->4D with Driven1, direction, unpublished-byte protection, ninth shift,
empty/full/conflicts and RX old snapshot/next-edge prefix commit/readout/cancel.
These selftests are not independent certification, loaded-candidate execution,
protocol timing, watchdog, asynchronous safety or physical evidence.
Every native attempt compiles frozen sources and retains commands, identities,
exits, logs and VCD in a new private `ac-data-*` directory. No ChipSim/Evolve run.
