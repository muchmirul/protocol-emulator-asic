# Independent A/C execution coverage plan

2026-11-04. Authoritative basis: supplied current Notion task/theses/A/C snapshots,
G1 provisional approval, exact A/C format SHA016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e,
owner decision038b936c2f38a3c10cfd65a15d70e492e777716d28b6c8ace07c0890b9e3e24e,
and integration review f5aa643095c3756d3d05a5b3b31e0a25a355e6158f24c45724742679c0245e06.
No architecture/member adoption or G2.01 completion. This is a test plan, not executed coverage.

## Initial immutable smoke

`programs/{a,c}-scalar-smoke.json`, `smoke-config.json` and
`smoke-expectations.json` are independently authored before native observations.
Record words are manually re-encoded here, not obtained by importing either
production assembler. A32 fields OP27/NEXT21/ARG0; C128 NEXT120/ALT116/OP111/ARG90.
Rows TX_REQ, TX_LOAD collect0, DRIVE MSB, ROUTE PP/P0, SHIFT_ONE, END01.
TXA6 -> old endpoint1 -> Shift4D with Driven holding1. GPIO P0 starts low/OE1,
route attaches at fourth action and really raises P0; END masks outputs0.
A request tick1, first action7, then14/21/28/35/42. C request1, action19,
then38/57/76/95/114. These derive from R4/16 registered fetch, not measured DUT.
Response to TX request at q+1 must advance during fetch without action_accept;
TX_LOAD consumes old response once. Native four-state paired pre/post evidence
covers every clock from clear through byte load, seal, arm, RUN, END,4tail edges
and an offRUN empty RX read. Ideal PP fixture only; no protocol pass follows.

## Later cases required; NONE claimed by scalar smoke

| Obligation | Independent expected distinction |
|---|---|
| Input-dependent paths | Same frozen hardware, two controls/peer outcomes: old registered raw wire observation, WAIT and both BRANCH paths; explicit RX publication/readback. |
| TX/RX lifetimes | Eight shifts then PUSH snapshots old Shift atS, RX memory/count commits S+1 with no action acceptance; cancel next pending byte on STOP/fault, retain earlier prefix until accepted begin_load. Missing/duplicate TX, ninth shift, load over unpublished collect reject. |
| Static versus dynamic | Old complete held static selector/padding=>13, target/bounds=>14 even Now<D. Both raw facts must remain true and13wins. Unavailable valid source/serial lifetime/policy/loop evaluated only eligible edge. Future partial/stale rows never fault. |
| Exact due and WAIT | Early hold until D; no row/action atD=>13atD+1 (not retime). WCFG17 non-timer; only0F..13bypassD. WAIT fresh count0atfirst true, successNlater; false clears only local interval/seen not L. STAMP first match/retry not completion. Actual stable-success/expiry tie: expiry wins. |
| C PHASE | First activation18after request,19after previous retire. Offset0 ungated entry allowed; gated tests beginB+1. ORIGIN0 enabled offset0 is missed=>13atB+1 even if gate true there. Gate equality never rescues earlier missed event; gate false beyond earliest event/end faults next edge. Disabled offsets create no deadline; end remains required. ORIGIN1 starts at recognizedG and offset0can execute onG. Gate waits expire independently. |
| C atomic old sources | Simultaneous DRIVE+SHIFT reads oldA6 so Driven1/Shift4D; tail reads oldF/loop not same-edge sample. Resident repeated pairs, bounded count, input gate latch, route/constant takeover. |
| C BYTE | TX Sreq/S+1response/S+2load/S+3drive/S+4retire; PUSH+TX snapshotS/commitS+1/reqS+2/responseS+3/loadS+4/driveS+5/retireS+6; cancellation each pending stage. No protocol-ROM/microcode. |
| Global veto and priority | STOP overrides newfault, min numeric10..18; veto every ordinary+automatic stage including q+1RXcommit/TXresponse. Fault/STOP/END elapsed is declared per actual consumer (current workers retain decisionE on all terminal edges); safety bookkeeping is not an ordinary datapath write. Never copy B elapsed behavior. Keep previously complete RXprefix; terminal pins0. |
| Watchdog | Native actual2,000,000edges, no shortened limit or injection; long landmarks explicitly not independently checked full-edge trace. |
| Pin fidelity | PP plus ODlow/release, peerheldlow after own release, policy-forbiddenOE/ODhigh, route detach/reattach; unusedX/Z and subclock pulse; immediate callbacks not clock-only. |
| Legality/advertisement | Complete ledger all24OP and C SCALAR/PHASE/BYTE using component class tests plus loaded compositions; no unsupported op treated NOP. Real initialized/bounded extents. |
| Cost and provenance | Exact frozen sources/program/config/tool/cmd/exits; bin/hex/rows/meta byte join; actual state/ports all8common categories, missing physical/support=nullnot0. Failed attempts retained separately; no summed attempt coverage. |

## Checker sensitivity, not HDL coverage

Finite corruptions: new-Shift endpoint, missing pin callback, truncated terminal tail,
wrong byte/row/metadata, native nonzero exit, source/hash mismatch, missing cost null.
These are mutations of checker input artifacts, never additional hardware runs.
VCD public-signal end-of-timestamp tuples independently join JSONL callbacks and
settled paired edges. Simulator same-time delta/source ordering is not inferred.

## Fixture lifecycle qualification

Accepted offRUN begin_load invalidates payload controls/previous RXprefix and TXextent
without resetting RAM; prefix remains readable until that accepted command. Illegal
host edge must not clear it. Fetch clear is only clear_execution, never RUNstart.
ARM stores RXcapacity only and checks exact initializedTXextent. Recovery/rearm is an
experimental fixture restriction, not framed host/CRC/COMMIT/G1reset implementation.

Only the initial scalar smoke is implemented in the first checker revision. All later
rows remain planned until branch-attributed frozen native evidence and explicit
independent expected cases exist. B64 results are not borrowed. Physical/pad/CDC/
conditioning, asyncreset, clockloss and full host/recovery remain unqualified.
