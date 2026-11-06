# C128 v0 executable-readiness audit

Date: 2026-11-04. **Read-only audit and test design; no implementation or design execution.**

## 1. Answer and authority

**One material C-specific semantic question remains:** for a gated `ORIGIN=0`
phase, does a missed event/end deadline fault on the first later edge while the
gate is still false, or only if/when the gate is subsequently recognized? Both
readings remain bounded by the gate timeout, but they produce different fault
edges and potentially different reasons. Section 2 pins the question precisely.
Do not choose one in RTL or in an independent checker without disposition.

The exact two-phase member scope, phase-transition edge, tail/exit order, named
old-condition offset-0 path, and finite BYTE timing do **not** require additional
owner choices. They are specified or directly implied by the existing proposal.
They must be documented and tested, not redesigned. Resource sharing, SV process
layout, state enum labels and diagnostic wiring are implementation choices only
when they preserve those semantics, latency, ownership and counted costs.

The current owner selected **option 2**: G2.01 stays open until A/B/C are all
executable and tested. That supersedes obsolete completion/family questions in
older local documents and older sections of the snapshots. A sequential, B
concurrent-I/O, and C generic configurable timers/shifters plus sequencer remain
separate branches. This audit concerns **only experimental C128 v0** in `[AC]`,
not the whole C family and not an approved final architecture. It neither asks the
obsolete B64-only completion question nor assumes G2.04 full mappings are done.

Read before this audit: `AGENTS.md`, G1 approval, workflow separation, current
supplied theses/task snapshots, original A/B/C cards, bounded definitions,
common assumptions, trace contract, COST, exact A/C formats and earlier network
proposal. Additional read-only inspection covered the fetch contract/SV, serial
SV, and G1 workload/interface/reset/resource/verification contracts. Notion
remains authority; this report is not a competing requirement list.

### Identity and precedence

- `[AC]` `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`
  SHA-256 `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`.
  Sections 1–3 are the exact v0 network/packing/update definition.
- `[NET]` `evidence/G2/g201-connected-model-2026-10-30/candidate-network-proposals.md`
  SHA-256 `70431cfe7ed267d7c9ed973041ae5c1c314e2664713a3b96e1439abb4041d9e9`.
  `[AC]`'s persistent route and revised **19-tick retirement-to-next-action**
  boundary refine its older latch path and 18-tick estimate. Request-to-first-
  activation remains 18 ticks; these are different intervals.
- `[DEF]` `examples/g2-evaluation-harness/bounded-definitions-review.md`, especially
  §§1–3,5–7, is a synthesis, not an alternate decoder or later owner decision.
- `[FETCH]` `evidence/G2/g201-connected-model-2026-10-30/record-fetch-contract.md`
  and `examples/g2-connected-model/g2_record_fetch.sv`, SV SHA-256
  `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150`.
- `[SERIAL]` `examples/g2-connected-model/g2_serial_slice.sv`, SHA-256
  `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4`.
- `[SAFE]` `docs/reset-recovery.md` §§3–5 supplies priority and reason codes.
- Current authority snapshots in this report's directory are
  `notion-theses-after.json`, `notion-task-after.json`; original cards are
  `notion-{A,B,C}-before.json`. Their original status/dependency/acceptance fields
  were read, not changed. Current option-2 addenda override their historical
  pending-completion prose.

## 2. The one material ambiguity: ORIGIN0 missed-deadline fault edge

`[AC]` §3, line 132 of this identity, states:

> A gated phase performs its PIN/ROUTE command at B, then tests the old
> observation beginning B+1. [...] With ORIGIN0, O remains B; if gate arrives
> after an enabled event's deadline or phase end, fault instead of catch-up.

Line 134 separately states:

> Gated phase expiry is `Now >= B + gate_wait_limit` with a widened sum;
> zero/overflow configuration is illegal. Expiry wins simultaneous high.
> It runs during the gate wait [...] The independent global L limit and RUN
> watchdog also continue.

Line 136 states:

> At O+DRIVE_AT / O+SAMPLE_AT fire the named event exactly once. At O+DURATION
> (all own events strictly earlier), enter the other phase immediately [...].

`[DEF]` §3 repeats faulting **if** a deadline has passed **before gate arrival**;
it does not settle what happens while arrival is still absent. `[NET]` §3 says
absolute missed deadlines fail rather than catch up, but also does not name this
fault edge. `[AC]` §2 explicitly names `D+1` for a missed scalar exact due even
during fetch; there is no equivalent explicit edge for this resident ORIGIN0 case.

Two executable interpretations remain:

| Interpretation | Gate false after an ORIGIN0 deadline | Gate eventually true late | Gate never true |
|---|---|---|---|
| A: immediate missed-deadline fault | At first `Now >` a required enabled event/end deadline, fault `0x13` before any new ordinary effects | Already faulted, or faults on that late edge if it is the first missed edge | Faults at earliest missed deadline+1, rather than waiting for the gate timer |
| B: detect on gate recognition | Keep waiting; never perform overdue events or transition early | On recognition, fault `0x13` rather than catching up | Gate expiry faults with configured `0x11/0x12`, unless global L/watchdog wins earlier |

Both keep entry pin/route effects already accepted at B; a later fault cannot
retroactively erase them. Both forbid catch-up events. Both require global L,
RUN watchdog and the **always-bounded gate wait**. This is not permission for an
unbounded wait. Earliest detection changes the externally visible release edge,
trace, and possibly the terminal reason; it is a real model semantic choice.

Concrete differentiator, only illustrative audit inputs: `B=100`, enabled sample
at 3, duration 10, gate limit 20, ORIGIN0, old gate false through 105 then true at
106. A faults at104; B waits and faults at106. If gate never becomes true, B
faults at120 with the configured timeout reason instead of fault13 at104. These
numbers are not changed G1 constants, installed configuration, or executed tests.

### Equality is not another owner question

The wording is **after**, not **at**, and timed events are equality events:

- Gate tests start B+1; even a high observation at entry B does not open it at B.
- First true exactly at an enabled event deadline may enable that event on that
  edge, using the already-declared old-condition-to-enable connection; it cannot
  make any *earlier* missed enabled event valid. For example, DRIVE_AT2 plus
  SAMPLE_AT3 cannot be rescued by first gate true at B+3.
- First true exactly at phase end can transition that edge **only if no enabled
  earlier event was missed**. Since every enabled offset is strictly `<duration`,
  this typically means both events disabled. It cannot sample or drive at end:
  encoding an event offset equal to duration is illegal.
- Gated ORIGIN0 offset0 is an inevitably missed event: gate testing begins later.
  It must not fire at B or be replayed on recognition. The chosen fault-edge rule
  decides detection timing; static diagnostics may flag the impossible schedule
  without silently moving it.
- At `B+gate_wait_limit`, timeout wins even if the first true is also exactly an
  otherwise eligible event/end edge. Other simultaneous execution faults use
  `[SAFE]`'s lowest numeric reason; STOP/reset have higher priority.

**Minimal owner question (already relayed to the parent):**

> For C128 v0 gated ORIGIN0 only, should execution fault on the first edge
> strictly after an enabled event/end deadline while the gate is still false,
> or keep waiting and fault only if a later gate arrives, with gate_wait_limit
> still timing out if none arrives? No catch-up in either case.

No answer was available at this audit's drafting. No runtime choice is made here.

## 3. Finite executable boundary, without a new architecture

This is the minimum **logical module boundary to realize the existing proposal**;
port spellings/process partition are not selected physical interfaces. An isolated
SV wrapper may use explicit internal loading/lifecycle events while disclosing
that it is not the framed G1 host. Do not implement reset-release hardware under
this wrapper's synchronous fixture-clear name.

### External / internal subsystem interface

- `clk`; synchronous fixture clear before use; sampled physical-STOP input to the
  pre-edge veto. Asynchronous reset/selection implementation remains a separately
  gated, missing safety boundary, not a synchronous alias or a claimed pass.
- Actual-line `Observed[7:0]` from the separately costed front end. In a simplified
  witness it may be ideal already-observed resolved pins only when that fixture
  limitation is explicit. Do not feed candidate phase/fire or peer intent into it.
- Finite off-RUN image interface: begin, ordered byte write `(address8,data8)`,
  seal; image length9. Instantiate fixed STORE_BYTES128 or256, RECORD_BYTES16.
  Seal is not CRC/COMMIT validation. No runtime image write, resize or bypass.
- Finite off-RUN TX preload `(index4,data8)` plus initialized count5, and checked
  arm/start metadata: entry descriptor4, RX capacity5, initial GPIO values/OEs8,
  permitted/OD masks8 and required committed extents. Counts support 0..16;
  truncate to a 4-bit array index only after a checked `<16` access guard.
  RUN/start must be tied to a checked SV lifecycle event, never Python time/state
  injection. Full G1 final START-response-nibble epoch remains separately required.
- Outputs: requested pin value8/OE8 (released off RUN), running/done/fault,
  reason8, consumed-TX/RX counts5, and guarded off-RUN RX read `(address4,data8,
  valid)`. A full implementation still owes G1 coherent status and partial flag.
- Read-only debug/trace may expose current held descriptor, fetch tags/counts,
  old controls/guards, phase state, time/conditions, pending transactions and
  accepted writes. It is not a control-injection, force-state or extra data port.
- One independently progressing SV RUN elapsed counter yields the shared wire
  `Now=old_elapsed+1`, RUN entry0, watchdog2,000,000. If factored into a supervisor,
  that counter/module is part of the finite SV design and cost. It must not be a
  Python scheduler or an arbitrary fixture-supplied clock tick.

### Stored state and real connections

| Finite stored group | Existing allocation / source and destination |
|---|---|
| Image and held descriptor | Image128/256 bytes, one byte read port; held128 + valid1; PC/base8 each; issued/assembled5 each; response8/lane4/valid1; busy1. No lookahead or second resident config copy. |
| Serial lifetime | Shift8, Driven1, ShiftValid1, nbit4, collect1. Only literal/old TX response load Shift; only old Shift endpoint loads Driven; old Shift plus selected constant/Observed/F shifts. |
| TX transaction | TX16 bytes plus response8/valid1/pending1/address4; initialized/consumed counts separately finite. One explicit checked read path, not an extra image port. |
| RX transaction | RX16 bytes plus pending byte8/valid1/address4; RX count/capacity separately finite. Snapshot old Shift, then old pending slot commits next edge; never reread Shift at commit. |
| Timing | E21, D21/valid1, L21/valid1. Widen additions/comparisons; no legal wrap. Gate-wait-limit19 and wait-reason1 are loaded generic configuration. |
| Conditions / loops | F1, CMask8, CValue8; L0/L1 each5; WAIT count14 and seen1. No hidden edge-history or protocol state. |
| Resident C engine | B21, O21, remaining5, phase1, gate_seen1, started1; BYTE finite substate3. Current descriptor remains held through all resident work. Controls are derived wires from its two encoded48-bit phases. |
| Pin composition | GValue8, GOE8, RoutePin3, RouteMode2, RouteActive1. Driven continuously selects only that lane; other pins use literal state. Actual observed input is a different path. |
| Required support | Image validity/length/loading, TX/RX extent/counts, RUN lifecycle/time/watchdog, host/parser/CRC/metadata/status, policy, conditioning/CDC, reset/selection/isolation, clocks/physical support. Missing portions stay **not implemented; cost unknown/null**, never zero. |

`[AC]` §6's **391 private bits** are an analytical unoptimized allocation, not an
actual C SV inventory. It is135 above the provisional256 before extra state;
GPIO/route22 and mandatory support are additional. The actual fetch primitive
also stores diagnostic/event/lifecycle state that must be reconciled, not silently
removed. Raw image+TX+RX is1280/2304 bits before support. Up to24B request plus24B
reply staging is a separate possible384-bit requirement, not implemented free
storage and not automatically shareable. No physical area/timing/power sum follows.

## 4. Guards, edge semantics and the non-ambiguous composition

All decoded controls, guards and RHS read **old** state. Determine all candidate
writes, all conflicts/faults, next effective pin intent and safety priority before
committing. Any global veto suppresses every ordinary write on that edge, including
pending RX commit/count, pin, serial, timestamp, repeat and retirement effects.
Then cancel runtime validity; do not rely on next-edge registered error reporting.
Previously committed RX bytes remain the prefix; aborted pending bytes do not.

`[SAFE]` priority is asynchronous reset/selection, physical STOP, new execution
fault/watchdog, framed STOP, completion, host bookkeeping, ordinary execution.
Choose the lowest numeric simultaneous new execution reason, while vetoing every
offending effect. Relevant reasons are10 watchdog,11 wait timeout,12 bus busy,
13 illegal execution,14 bounds,15 pin policy,16 TX underflow,17 RX overflow,
18 UART framing. Fault reason must not be renamed to make a case pass.

### Fetch / decoder

- A request at k reads bytes k+1..k+16, assembles k+2..k+17; old complete valid
  first permits activation k+18. Retirement p consumes held-valid; request p+1;
  next activation earliest p+19. Active descriptor stays immutable while resident.
- Decode only old valid. Check KIND, reserved/padding fields, all NEXT/ALT indices
  even when unused, conditions/source codes and full committed record extent.
  Header targets are descriptors, not byte offsets or implicit fallthrough.
- Fetch rejection is global cancellation, not retry/stall. Request while busy,
  consume at final assembly, and consume+new request do not get a winner or bypass.
- SCALAR is A semantics in a128-bit descriptor; LOOP/BRANCH target bits in ARG
  must be0, ALT supplies the target. No parallel scalar runs during PHASE/BYTE.

### Timing and WAIT

- E/D/L use21-bit state and22-bit arithmetic. TABS/TEVT arming must result in
  `Now<target<2,000,000`; timer/WCFG STAMP=0. Exact due is not silently overwritten.
  `Now>D` faults even during fetch; missing action at D does nothing and faultsD+1.
- Due gates only initial PHASE activation or initial BYTE S; disarm when accepted.
  It does not pace subsequent resident phase/BYTE steps. Global L/watchdog continue.
- WAIT requires L and forbids active D; first true starts count0, N subsequent
  consecutive true edges satisfy stable_ticksN. False clears stability/seen, not
  expiry. With STAMP first true/retry writes E; completion does not replace it.
  No fixture action completes WAIT and no own release substitutes for Observed.

### Phase entry, gates, transitions and tail/exit

- Validate duration1..65535, enabled offsets0..254 strictly below duration;
  255 disables. Disabled sample requires SAMPLE_MODE0. GATE5..7, route cmd3,
  phase reserved bits, and GATE0+ORIGIN1 are illegal. INPUT_SRC/TAIL_COND use
  their finite existing code sets, not arbitrary Boolean expressions.
- Entry at B performs PIN_CMD and ROUTE_CMD. Ungated O=B allows drive/sample0
  **at entry**, including at a resident phase transition. The named entry-event
  decode uses old descriptor and entry wire B=Now; it need not read a newly
  stored phase/origin register. Adding an entry bubble would change the model.
- Gated entry still performs PIN/route at B, but no gate test until B+1. First
  true G is latched; later false does not close that already-recognized gate.
  ORIGIN1 sets O=G and can execute offset0 on G using old predicate directly.
  No timed data event precedes G. STAMP_GATE writes E on ungated entry or G,
  not every high edge. ORIGIN0 ambiguity is isolated to §2, not all gate behavior.
- Gate expiry uses a widened B+limit, checks zero/overflow rather than truncating,
  and is active while awaiting gate. Once recognized, ordinary phase timing
  continues; global L/watchdog remain. Do not time out a completed gate wait.
- At O+duration enter the other phase **on that edge** from resident controls.
  Old phase1 remaining>1 decrements and enters0; old1 applies EXIT_CMD, evaluates
  **old tail** and retires ALT/NEXT. Repetition is finite1..16 pairs, not nbit8
  automatically: a ninth destructive shift faults, even in a longer repeat count.
- **No tail/exit conflict is unspecified.** Final phase1 does not also enter0.
  EXIT_CMD is unconditional on the selected tail and uses normal pin/route-detach
  semantics; tail uses old F/Observed/counts, not exit-produced pin state. All own
  samples are earlier than phase end. A final exit pin-policy fault vetoes exit,
  retirement and any coincident pending commit. Branch selection does not rescue
  an illegal exit, and no same-edge sample-to-tail forwarding is added.
- Entry PIN_CMD to old RoutePin plus route attach is an explicit conflict,
  even if an assignment-order implementation could otherwise select one. Duplicate
  detach is harmless. Other simultaneous entry effects may commit only if every
  source/counter/policy guard passes.

### Serial / route / BYTE

- SHIFT needs valid and nbit<8; DRIVE needs valid, including when nbit=8.
  SHIFT+DRIVE reads the same old Shift endpoint; neither uses the new endpoint.
  LOAD needs no unpublished collect and no pending RX; DROP is illegal pending RX.
- RX_PUSH needs collect,nbit8, no pending write and armed free RX extent; commit
  clears collect only if accepted. TX request checks initialized extent and no
  pending/held response; TX consumed increments only on accepted old-response load.
- PP route uses Driven and literal OE on a non-OD pin; OD route uses value0 and
  `GOE&&!Driven` on an OD pin. Driven1 means release, not wire-high. Non-hold
  PIN_CMD/EXIT to the routed pin detaches it; attach uses saved profile and old
  Driven. On drive edge legality checks the proposed next effective output.
  This is a policy predicate, not a serial data bypass or silent clamp.
- BYTE ALT=NEXT; low102 bits zero; unused literal/collect/dir fields zero;
  LOAD_KIND3 invalid; DRIVE_AFTER requires load; no-push/no-load reserved.
  It does not auto-attach the route or execute a protocol subroutine.

BYTE paths below follow the general rules as well as the examples (S is accepted
initial substep). All retirement edges are **one after** the final load/drive/commit:

| Combination | Required substeps |
|---|---|
| PUSH only | snapshotS, commitS+1, retireS+2 |
| Literal only | loadS, retireS+1 |
| Literal + drive | loadS, driveS+1, retireS+2 |
| TX only, no drive | requestS, responseS+1, loadS+2, retireS+3 |
| TX + drive | requestS, responseS+1, loadS+2, driveS+3, retireS+4 |
| PUSH + literal | snapshotS, commitS+1, loadS+2, retireS+3 |
| PUSH + literal + drive | snapshotS, commitS+1, loadS+2, driveS+3, retireS+4 |
| PUSH + TX, no drive | snapshotS, commitS+1, requestS+2, responseS+3, loadS+4, retireS+5 |
| PUSH + TX + drive | snapshotS, commitS+1, requestS+2, responseS+3, loadS+4, driveS+5, retireS+6 |

No-source is a fault, not an open-ended stall. A prior scalar TX response does not
grant BYTE a free consume shortcut: its declared TX path issues a checked request,
and requesting over an existing pending/valid response conflicts. No new load to
Driven endpoint bypass or delayed reread of overwritten Shift exists.

## 5. High-value native cases and independent observability

These are **planned cases, not run results**. Use loaded public bytes and finite
public lifecycle events; no hierarchical state/array injection for lifetime or
candidate evidence. Isolated primitive arbitrary-state tests remain separate.
Python may assemble/check observed evidence, never execute the hardware behavior.

| Case group | Required distinguishing checks |
|---|---|
| Cold and successor delivery | Both fixed image sizes; all aligned first/last entries and lane values; request→response→assembly→valid→k+18 activation. Retire→p+19 successor. Consume-on-final-fill and busy/repeated request reject/cancel; no leaked response after STOP/restart. Held128 stable throughout resident phases/BYTE. |
| Ungated phases | Duration1 and representative long values; both event0, either disabled, equal drive/sample offset, largest enabled254 with duration255, duration65535; zero/equal-to-duration rejection. Transition-edge next entry0 occurs without bubble; no re-fire after event edge. |
| Gated origins | Old high already at B still first recognized B+1. ORIGIN1 delay and offset0 on G; no events before G; STAMP exactly once. ORIGIN0 early/on-time gate, equal event/end edges, one earlier missed event, never-high, and gated offset0. The pending §2 rule must decide only the differing fault edge cases. |
| Gate and global expiry | First true one edge before/at/after B+limit; timeout wins at expiry. Load small limits for compact semantics and separately baseline22000. Test L and watchdog while fetching/gated/BYTE, successful WAIT versus actual expiry tie, completion at watchdog, and multiple faults with numeric reason priority. Widened sum must not wrap. |
| Pair transitions / tail | One pair, multiple pairs, 16 pairs with non-destructive/no sample path; phase1 oldcount>1 repeat versus old1 exit. Tail true/false, inverted, old F changed on an earlier sample, observed input independent of exit, valid/invalid exit policy. Verify no exit on repeat and no phase0 entry on final retirement. |
| Old-state serial | Loaded A6 with same-edge DRIVE+SHIFT_ONE gives Driven1, Shift4D, nbit+1; a deliberately new-endpoint expectation must fail. Both directions and selected sources. Capture-to-F leaves Shift/nbit unchanged. Ninth shift faults; ACK/stop use F rather than destructive ninth capture. |
| BYTE variants | Every legal row in §4 plus reserved combinations; check fixed request/response/load/drive/retire edges and consumed count once. Old pending RX snapshot survives source change only through legal subsequent loads. PUSH-only complete byte then pending commit guards; missing/full/empty sources reject, never wait or fabricate0. |
| RX prefix and cancellation | First publish at old nbit8; partial/invalid push faults. STOP/global fault on snapshot, commit, TX request, response, load, drive and retirement. Commit-edge veto preserves preceding prefix/count and discards pending byte. Explicit DROP cannot destroy committed prefix. |
| Pins / conflicts | Off-route GPIO hold, selected-pin detach, reattach to old Driven, OD release while peer holds wire low, PP/OD/profile/allow violations. Non-hold entry to RoutePin+attach rejects atomically, duplicate detach accepted, distinct-pin commands remain legal. Invalid policy coincident with legal entry serial effects vetoes both. Separately inject STOP/global fault at a pending RX commit; do not invent an unreachable loaded policy+phase+RX schedule just to test arbitration. |
| Encoding / SCALAR | Reserved KIND, padding, source/condition/gate/route codes, both targets including unused/terminal/ALT out of range, LOOP target ARG nonzero, zero/exhausted loop, mask value outside mask, timer STAMP and bounds, WAIT due conflict. Valid SCALAR old-F branch/WAIT/time path executes on the same finite fetch model, not a fixture call. |
| Safety / checker sensitivity | Physical STOP held level at each resident/substep edge and expiry/exit/commit ties; off-RUN requested value/OE0. Negative checker mutations for one-edge timing, source identity, missing/truncated edge window, canceled response, changed data and pin intent. Keep intentional failures and original tool failures distinguishable from successful checks. |

Independent peers and normal pin stimuli must depend on public wires/drivers and
public RUN epoch, not internal phase/PC/fire. A directed coincidence test may be
scheduled from known loaded timing, but must disclose that it is fault injection,
not a compliant peer proving a protocol rate. Keep actual resolved wire, requested
value/OE, peer drive and old Observed separate; preserve x/z and do not turn unknown
inputs into successful gates. Unknown essential capability remains unestablished.

### Trace adaptation

The existing `g201-trace-v1` is explicitly a **B64 observer demonstration**. It
cannot silently become the C interface. Reuse shared pin/time/source-identity and
pre/post conventions; add a versioned candidate-C schema/adapter without changing
B64's protected identity. Do not fabricate B lookahead/promote/phase_age fields0.

Expose at least:

- Pre: running/Now, held descriptor/valid and PC, fetch request/address and old
  response/lane/data/valid, decoded kind, activation/retirement, global veto and
  candidate fault reasons, old Shift/Driven/valid/nbit/collect, F/condition source,
  TX request/pending/response and RX snapshot/old pending commit intent.
- C phase: old phase/remaining/started/B/O/gate_seen, entering/transition wires,
  gate predicate/recognition/expiry, due/late, drive/sample intents, route/entry/
  exit intents, selected old tail, BYTE substate and accepted substep.
- Post: state/timestamps/valids/counts, accepted source byte, Shift/Driven, pin
  intents, running/terminal/reason; independent native pin callbacks carry peer
  drive/resolved wire/Observed. Distinguish a pre-edge intent from accepted write
  and from settled post-edge state; response post S+1 is not old-valid consumeS+1.

Observe the full fixed declared window including post-terminal edges, bind actual
compiled source/image/adapter/checker/assumptions identities before build, and
retain native VCD plus JSONL. Pin callback sequence is emission order, not proven
delta-complete causal ordering. Native simulation is not formal/physical proof.
The previously invalid ChipSim combined capture remains invalid; do not repair
its history or label source-only browsing as a new combined review. Preferred
combined source/RTL/waveform review needs fresh valid evidence when available.

## 6. Reuse allowed; failures and unknowns retained

Permissible without inventing a shared architecture, subject to composition checks:

1. `[FETCH-SV]` at RECORD_BYTES16 and each fixed STORE_BYTES, retaining loader,
   latency, single-held occupancy, rejection/cancel and diagnostic state costs.
2. `[SERIAL]` Shift8+Driven1 primitive, wrapped by C validity/nbit/collect/global
   veto. Its local load+shift conflict suppresses both local registers; that does
   not replace the enclosing whole-transaction fault. C PHASE shift+drive is
   legal; scalar actions are separate; BYTE load and drive are separate edges.
3. Requirement/checker utilities, source-identity machinery, trace encoding,
   read-only waveform/VCD handling and exact scalar semantics helpers only if
   branch-specific route, ports, latency and ownership remain explicit.

Do **not** reuse B's two-slot fetch/lookahead, old final-fill behavior, multi-pin
ACT, atomic RX/no nbit guards, or route-not-detaching semantics as C defaults.
No archived CPU, protocol ROM, ninth-bit special engine, hidden table, extra
memory port or free scalar scheduler is allowed.

Retain these current conclusions with their actual evidence status:

- **C128 Fast-I2C boundary conflict is analytical, not a new native result.** Data
  and ninth-bit ownership/ACK use different descriptors; earliest next action
  p+19 is950ns nominal, exceeding the four-compute-cycle response allocation
  before conditioning/output/transition. No last-iteration override/lookahead or
  ninth destructive shift is present. Do not rescue this member by adding one.
- **C state mismatch:**391 proposed private bits versus provisional256, before
  extra diagnostics/support. This is a reportable review mismatch, not approval
  to raise G1 or hide bits and not a rejection of the entire C family.
- Image fit remains unknown:128/256B means8/16 full descriptors. The existing
  tentative counts (e.g. C I2C384..864B partitions) are not assembled sizes or
  impossibility proofs. Reject an actual overflowing image; report its bytes.
- Gate/E timestamps are consuming-observation edges, not physical crossings.
  Maximum observation latency alone proves neither Fast-I2C high-time minimum
  nor380..400kHz. SPI first/final edges, UART adjacent frames/framing/12ms bound,
  multibyte work and full G1 maps remain unestablished. The derived239976-tick
  UART budget at fmin is analysis, not a changed12ms requirement.
- Keep A32's separate analytical SPI≥28ticks/bit versus nominal20 negative
  conclusion, B64's existing scoped results and failed/invalid captures intact;
  none can be relabeled as C execution or used to choose a winner.
- Full G1 host/parser/CRC/COMMIT/START final-response epoch, coherent partial-prefix
  recovery, input conditioning/CDC, asynchronous reset/selection safety and
  physical memory/clock/pad/electrical/area/timing/power remain missing or
  unqualified. Their costs/capabilities are **unknown/null**, not0. Synchronous
  fixture clear/start/STOP and ideal digital pads do not close them.

## 7. Static audit outcome and limits

Only Python text reading, JSON decoding, hashing, this new report write and agent
communication were used. No project imports, shell commands, native design tests,
compiler/simulator/formal/synthesis/physical/Evolve/ChipSim run, dependency install,
Notion edit or archive access occurred. No repo or existing evidence file was
edited. The13 supplied protected paths match `protected-before.json`; read source
identities are rechecked on report completion. This is preservation evidence,
not hardware verification. Existing B64 is immutable and was not implemented over.

Assumptions: this report treats exact `[AC]` C128 v0 as the bounded experimental
member to audit under option2, not as owner-approved final C semantics; ideal
fixtures would be declared separately from G1. Suggested port names/module
partition in §3 do not select silicon host/reset implementation. No numerical
constant, requirement, architecture width, storage capacity, port count or
latency was changed. All test cases above are plans, not observed pass/fail.

**Disposition:** ready for finite SV implementation planning after the one §2
fault-edge question is resolved and reviewed interfaces are recorded. This audit
itself authorizes no implementation. G2.01 stays In progress; no G1 waiver,
reset implementation approval, G2.04 completion, architecture winner or physical
qualification is claimed. AI review is not independent human certification.
