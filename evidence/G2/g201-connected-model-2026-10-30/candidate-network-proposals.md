# G2 candidate fixed-network proposals

Date: 2026-10-30. **Design proposals for experiments, not selected hardware, ISA, resources or task acceptance.** The existing G2 families are retained for comparison; their owner-discussed scope is not resolved here. No CPU archive was read or reused. No RTL/reset-bit implementation, Notion change, held-out selection or pass claim is made.

## 1. Basis and bounded question

Read: active `AGENTS.md`; `docs/{g1-approval,workflow-separation,workloads,interfaces,reset-recovery,resource-budgets}.md`; current `notion-start.json` in this directory. The completed `evidence/G2/g201-protocol-similarity-2026-10-27/report.md` is **connection evidence only**, not the candidate implementation or schedule. Its task delays, ideal wires and measured example waveforms are not inherited as hardware latencies.

Question: which finite fixed connections can carry the required information and controls in time, at the smallest measured whole-system cost? Not: which machine best replays ideal edges. A loaded image must respond to actual inputs using implemented paths, with no UART/SPI/I2C dispatch ID.

Common comparison envelope stays unchanged: one protocol instance; separate UART TX/RX; SPI full duplex; finite 1–16 data bytes; combined I2C write+read total ≤16; nominal 20 MHz ±100 ppm; 128/256-byte image exploration; TX16 and RX16; official CMOS5L6x4; total-area screening objective and ≤256-bit execution-state allowance remain provisional. Exceeding an exploration target is a reported mismatch for review, not permission to hide state or weaken a workload.

## 2. Proposed common connection network

These are **proposed** finite routes, not a general crossbar. Pin selection is among P0–P7. Memory indices are checked against initialized/armed extents before requests. Protocol-specific pin assignments, bit order and phase live in loaded controls.

| Fixed source → destination | Stored destination / update event | Source lifetime and independent obligation |
|---|---|---|
| Image store → byte assembler → active control record | Fetch response writes addressed record byte; record-valid only after all bytes and encoding checks | Image immutable in RUN. One proposed 8-bit pipelined read port, one-cycle response; no uncharged parallel record read. An incomplete record cannot fire. |
| TX16 read response or image literal → `Shift[7:0]` | Accepted load, with TX-consumed count updated only by the defined successful TX-read transaction | TX input remains immutable; a response latch holds a returned byte until accepted. Address literals do not consume payload. No overwrite of unfinished RX information. |
| Old `Shift` endpoint → `Driven[0]` | Explicit drive event; endpoint chooses bit0 or bit7 | `Driven` holds output data while `Shift` changes. No new-payload/new-shift endpoint bypass. |
| Old `Shift`, selected observed input or explicit constant → `Shift` | Explicit serial shift/capture; left or right shift | Reuse consumed TX positions for RX only after the outgoing information is no longer needed there. Eight shifts, not an implicit ninth. |
| Constant controls, old `Driven`, current pin-value/OE state → pin-value/OE latches → policy/safety gate → pads | Legal masked GPIO update; hold otherwise | Only one selected serial output lane receives `Driven`; other changed bits use explicit literals. Values and OEs update atomically. OD permits only 0/Z; driven-high attempts trap, not silently clamp. |
| Actual pads → conditioning → `Observed[7:0]` → input selector | Conditioning updates sampled observations independently of image fetch | Observation latency/uncertainty is explicit; input is not a future peer value or own release intent. SPI/I2C may need distinct conditioning settings, fixed before RUN and costed. |
| Old selected observation / edge-history / counter comparison → condition wires → control successor and action enables | Condition evaluated at a declared edge | UART start/stop, I2C SCL-high/ACK/bus-free and bounded waits use this route. A recorded condition is held if consumed later; a live condition is re-read explicitly. |
| Read-only RUN time / interval counter / captured event time → comparators → action enable | Tick, arm, event timestamp, expiry; never an invisible scheduler | Timer widths and wrap rules finite. No timing origin is moved from physical event to late observation without an interval proof. |
| Old complete `Shift` → RX16 write-data latch → RX store and valid count | Valid byte-publication event, checked before side effects | Preserve byte through write acceptance; do not load next TX first. UART stop must validate before publication. ACK/stop samples use condition path, not destructive data shift. |
| STOP / watchdog / bounds / encoding / pin-policy faults → global update veto and output release | Exact G1 priority on the edge; reset/selection masking separately asynchronous | Veto all conflicting same-edge pin/memory/count effects and cancel pending actions. No dependence on fetch or program progress. |
| Host staging/CRC/metadata → off-RUN stores and lifecycle; status snapshot ← control/counts | CRC-valid command dispatch; RUN starts on final START-OK nibble acceptance | Host requests cannot steal RUN timing-critical ports. Snapshot is coherent, not a live multi-cycle memory view. |

### Small shared datapath hypothesis

Use the separately reviewed **8-bit `Shift` plus 1-bit `Driven`** as the first data-lifetime experiment, not a mandated allocation. SPI requires concurrent information flows, not necessarily two shift registers. After each outgoing bit has its own held copy, its consumed position can accept incoming information. A second shifter is an alternative only if measured timing/lifetime conflicts justify its cost. Separate TX16/RX16 host stores remain required by G1.

For `Q=old(Shift)`, `b=old(selected observation)` and loaded direction:

- `endpoint = lsb_first ? Q[0] : Q[7]`.
- `shifted = lsb_first ? {b,Q[7:1]} : {Q[6:0],b}`.
- On legal load: `Shift_next=payload`; on legal shift: `Shift_next=shifted`; otherwise hold.
- On drive: `Driven_next=endpoint`; otherwise hold.
- `load && shift` conflicts. No affected ordinary write is accepted; the complete candidate traps before other side effects. Synchronous deterministic execution clear dominates local controls but is **not** asynchronous reset or reset release.
- `load+drive` and `shift+drive` read the old endpoint. A following drive event is required to see the changed endpoint. A GPIO update reading `Driven` similarly reads its old value; no assignment-order bypass.

This network must also retain non-destructive condition capture, finite bit/byte counts and result-publication state. The serial slice alone supplies none of those.

## 3. Three bounded alternatives

Use the same connections and independent workload requirements. Vary only the fixed control delivery/concurrency being tested. The record widths below are **packing hypotheses for a first comparison**, not an approved instruction format or evidence that a mapping fits. If the required fields cannot encode within them, report rejection/review rather than granting hidden side tables or wider words.

| | A — sequential connection actions | B — concurrent I/O actions | C — timer/shifter sequencer |
|---|---|---|---|
| Fixed execution rule | One primary data-path action per active record. Control successor/timer bookkeeping may accompany it; no second independent data write hidden as bookkeeping. | One record can enable GPIO, serial shift, old-endpoint drive, one memory operation and control/timer update together, but only where the fixed routes/destinations do not conflict. | One active finite descriptor drives a two-phase timed loop with selected output/capture/shift events and bounded repeat count. Sequencer handles entry/exit, conditional phases and descriptor changes. |
| Control storage hypothesis | 4-byte record; one active record; no lookahead | 8-byte record; one active and one linear lookahead record, not an unbounded queue or both branch successors | 16-byte descriptor; one active descriptor; two phase settings inside it, no hidden per-protocol ROM |
| Image slots before any literals/tables | 32/64 at 128/256 B | 16/32 | 8/16 |
| Additional private state to itemize | Record/valid, fetch PC/assembler, loop counts, timer/condition state, serial state | All A roles plus lookahead valid/address and legality/conflict logic; destinations still have one writer | Descriptor/valid, phase/repeat, sequencer address, time/condition state, finite event enables and terminal reasons |
| Input-dependent control | Active bounded wait polls a selected actual condition each tick; observed condition chooses a successor. Taken target normally needs a fresh fetch. | Same live waits; preloaded linear next action may fire after condition resolves. An unbuffered taken target still costs fetch; no free dual-target speculation. | Phase can wait for a selected observed level, capture it, repeat/exit or fault. A finite descriptor transition chooses next address; fetching next descriptor still costs time. |
| Useful sharing | Small decoder and narrow records; serialization exposes every data dependency | Independent GPIO/shift/timing updates avoid serialized record fetch between physically concurrent paths | Repeated bit phases reuse resident controls; less per-bit fetch traffic |
| Main risk | Reaction or adjacent action gap exceeds critical window; loops/literals still consume image | Wide controls/buffers/decoding cost; old-state hazards and branch misses can erase gains | Descriptor fields/conditional transitions dominate configuration; restricted phase structure might not express repeated START, framing or later programs without expansion |

**C is not three peripherals.** A phase record names selected pins, level/release intents, timing reference, capture/shift enables, repeat/condition and successor. It has no protocol identity. UART TX uses local timed phases; UART RX starts a sampling phase from an observed event and validates framing. SPI enables both output progression and capture at independently declared phase positions. I2C uses actual-SCL-high gated phases and separate ninth-bit ownership/ACK transitions. These are mapping obligations, not implemented configurations.

**No autonomy beyond declared state:** in C, a pin-high wait freezes phase progress but does not freeze the wait timer or watchdog. After late input arrival, later relative phases use the explicitly selected reference; absolute missed deadlines fail rather than creating catch-up events. In B, a lookahead record cannot use a result from the same edge unless a named combinational connection exists. In A, sequential wire TX/RX activity can overlap because output latches hold values; the label does not imply transmitting a byte before receiving it.

## 4. Timing and source availability: count paths, not average bits

Proposed digital convention for experiments: at edge k all guards/RHS read old state; accepted writes commit together. A read requested at k produces a registered response at k+1; a consumer of that response acts no earlier than k+2. A direct memory-to-destination response write would be a different explicit connection, not a silent optimization. Input conditioning has separately bounded physical-to-observed latency. Output-latch-to-pad propagation is also separate.

For the proposed pipelined byte-wide image port, fetching W bytes into a record takes W response edges. If a successor address becomes stored at k, requests begin at k+1, the last byte reaches the assembler at k+W+1, and the complete record can cause an effect at k+W+2. Thus the no-lookahead **minimum** action-to-next-action intervals are 6 ticks (A), 10 ticks (B miss), 18 ticks (C descriptor transition). Add any separate validation stage or stall. If an assembler is separate from the active record, count its transfer edge too; the hypothesis above writes record bytes directly while invalid. Unconditional lookahead in B must finish before its release edge; bandwidth is still one byte/tick. C's resident repeated phases incur no new descriptor fetch per bit, but that is paid for by fixed phase logic and active configuration storage.

| Path to measure | Required cycle accounting / failure exposure |
|---|---|
| TX request → `Shift` → `Driven` → pin latch | With resident controls: ≥2 ticks to consume response, then ≥1 to use loaded endpoint, then ≥1 to use new Driven at pin latch; row delivery can add more. First SPI CPHA0 bit must be ready before first sample, not loaded at it. No output bypass assumed. |
| Observed input → `Shift` capture | Earliest next edge if a capture action is already armed: 1 tick after observation becomes registered. If capture depends on a newly fetched branch target, add that entire path. Polling/revalidation latency is not zero. |
| Old condition → new sequencer state → state-enabled action | Two edges when action uses newly stored state; one only where old-condition directly gates an already active action through a declared route. State changes do not retroactively cause that edge's action. |
| Captured `Shift` → next endpoint drive → GPIO | At least two further edges with the held-Driven/pin-latch route. Other fixed output routes could reduce this only as a reviewed model change. Current outgoing data stays held meanwhile. |
| Eighth capture → complete-byte memory write → next load | One or more subsequent edges, including snapshot/acceptance and bounds guard. Same-edge old-byte store plus new load is possible only when explicitly wired; no request may later read an overwritten Shift. |
| Release SCL → actual high → observation → high timing/capture | Include rise, conditioning min/max, event timestamp semantics, branch and output delay. Own release cannot satisfy the condition. Timeout at 22,000 wins over high on the expiration edge. |

At 20 MHz, SPI's stated return inequality allows only **two whole compute cycles** after the allocated peer/external/conditioning delays and guard. A prearmed 1-tick capture is worth testing; a fresh 6/10/18-tick control miss cannot simply be assigned to that 2-tick remainder. This does not establish that A fails all possible mappings: controls may be fetched before the capture window, subject to source/port/occupancy proofs. All modes, first/last bits, 450–550 ns halves, ±0.5% mean rate, CS and inter-byte gaps still need actual mappings/checks.

Fast-I2C has the separate ≤4-cycle response allocation illustrated in G1. A branch-miss route longer than this cannot serve that path. Prearmed direct condition/action routes may help, but cannot manufacture earlier pin observations. For high time, subtracting **maximum** observation delay from a minimum interval is unsafe. Establish min/max latency or an actual timestamp mechanism, then check every possible wire high duration and the 380–400 kHz rate band. A full 750 ns wait after a 250 ns late observation may violate the rate floor. Generic elapsed/time state must also cover UART 202,000-tick first-start and 12 ms completion bounds, not wrap a 16-bit short timer; read-only RUN time plus bounded comparisons or an explicitly counted longer timer is needed.

UART's 20 MHz/115200 ratio is noninteger. Any 173/174-tick or other explicit schedule needs its own phase/error proof; no fractional timing circuit is presumed. Start observation, half-bit validation, adjacent frames and valid-stop publication must use actual input-dependent state, not fixture time.

## 5. Whole-system accounting

The image comprises **every** executable record, phase/condition table, literal, branch target and stored timing parameter. Report encoded bytes per UART TX/RX, four SPI modes, and six I2C cases; shared routines within an image are counted once, duplicated per-mode fields are not free. Host BEGIN metadata is outside image bytes but is still real hardware storage. Active control copies, assembler/valid state and lookahead are counted again as physical execution state, not as additional image capacity.

Common raw stores are 1,280/2,304 bits for image+TX+RX at 128/256 B. Separate maximum host request/response staging adds 384 bits, making 1,664/2,688 bits **before** execution/control/metadata/safety. Sharing staging needs a lifetime proof; do not assume it. Candidate B has at least 128 active/lookahead control bits under the packing hypothesis; C has 128 descriptor bits before serial/timer/phase state. Compare the actual summed execution state with the provisional 256-bit allowance rather than implying these rows fit it automatically.

All candidates also pay for host parser and coherent snapshot, frame/image CRC, load/commit/entry validation, command service bounds, initialized counts and bounds comparators, image-valid/arm/lifecycle, policy masks/GPIO/CDC/filtering, short/long timing and captured event state, independent 21-bit-minimum RUN watchdog, host timeout, reset/selection isolation and clock/reset distribution. Status service cannot stall execution. Pin/timer configuration cannot disable safety. Memory controller/read latency, decode/fanout, synthesized clock period, SRAM views if applicable, macro halo and routing must be measured. Lower action count alone predicts neither smaller total area nor timing closure.

## 6. Smallest shared representation and experiments

Next coupled boundary: [`control-delivery-next-review.md`](control-delivery-next-review.md). It correctly requires finite image → held control → old input/time/legality predicates → accepted actions → byte handoff. External unit-test controls are not loaded programs. The 32/64/128-bit records above remain packing hypotheses, not exact executable formats: field allocation, entry validation and a fetch/branch/retirement bandwidth trace must be settled before any runnable-mapping claim. The experiment must expose both an on-time prefetched action and a late/unbuffered branch without secretly supplying controls from the testbench.

Use one versioned **SystemVerilog connected model** per proposal, with inspectable tables containing: state name/width/depth/reset-validity; named source→selector→destination; control source and lifetime; event/write-enable; old-state D expression; hold/conflict; port occupancy/latency; safety priority; timing reference/endpoints. A trace includes request, response, record-valid, action eligibility/fire, condition, source snapshot, accepted writes, pin values/OEs, observation, stalls and reason. Loaded bytes and independent requirements are separate artifacts. This is sufficient to express the network without inventing a transistor programming interface or a second unrelated Python hardware model.

Next bounded experiments, **not authorization or completed evidence**:

1. Review and test the serial slice's lifetime and old-state rules (separate disposition: `shared-serial-path-review.md`). Include eighth-shift preservation and conflicting requests. Compose capture/condition/publication next; do not infer complete protocol behavior from the slice.
2. Review control delivery and one input-dependent path per alternative. Exercise finite record fills, branch misses, late conditions, unavailable sources and simultaneous conflicts. Reject missing deadlines; no implicit inserted waits or automatic schedule repair.
3. Map baseline lengths/patterns/modes and fault paths on each unchanged model, including NACK→legal STOP, repeated START, finite/aggregate stretches, UART framing and safe partial prefixes. Independent data, wire-timing and fault checkers supply expected behavior. No ideal reference tasks inside a candidate scheduler.
4. From reviewed models, measure record packing, total state and critical mux/compare/fetch paths; test 128/256 B memory implementations and the riskiest physical option under the official flow. Retain mismatches/failed experiments. Trace agreement is scoped correspondence, not formal equivalence.
5. Obtain conditioning min/max, filtering/spike proof, pad/board/clock/peer qualification before external-rate claims. Return material resource/envelope changes to the owner. Compare measured Pareto trade-offs before architecture review; do not select a winner from these hypotheses.

**Status:** proposal only. No baseline mapping size, cycle-path success, total-area fit, physical timing, protocol compliance or G2 acceptance is established. Existing G1 constants were not changed. The only new numbers are explicitly labeled experimental record/storage/latency hypotheses, which need review and evidence before adoption.
