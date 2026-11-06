# G2.01 independent requirements-to-connected-model audit

Date: 2026-10-30. **Read-only specification audit and unimplemented proposals.** No hardware choice, G2 pass, independent human certification, simulation, implementation, or physical claim is made. No archived CPU code, ISA, register count, timing or loader assumption was read or imported. The completed protocol-similarity study is an input, not work reopened here. Repository sources and Notion were not modified; this report is a new session artifact.

## 1. Authority and immediate result

Read `AGENTS.md`, `docs/workflow-separation.md`, the six approved technical documents below, and `notion-start.json`. Document citations below refer to `/home/dev/protocol-emulator-asic/docs/`. The authority snapshot was fetched on 2026-10-30; it is not a claim of another live fetch by this reviewer.

- `g1-approval.md`, **Decisions confirmed** and **G2 handoff**, supersedes historical pending-approval text in the underlying G1 documents. G1 is an approved *provisional* comparison baseline; timings, physical conditions and resource objectives are not measured capabilities.
- Snapshot `theses`, **Owner direction — modeled chip logic before circuit implementation**, **Current search process**, and development rules 2–7: requirements/connections → finite connected logic and actual next-state rules → loaded controls and independent checks → corresponding implementation experiments. SystemVerilog is the primary executable model. A protocol-specific ideal scheduler is not the shared chip model.
- Snapshot `G2.01`, **Current execution order**, requires host/loading, actual-line feedback, simultaneous SPI TX/RX, UART start-relative timing, finite fetch/storage, and reset/STOP/watchdog. Its Acceptance/Output remain incomplete. The reset-bit review gate remains pending. REQ-023/three-candidate scope is unresolved, not deleted or automatically reaffirmed by the method decision.
- `requirements.md`, **Current correction — revision 1.1**, preserves a genuinely new protocol selected only after freeze on unchanged hardware/loader. Do not choose it now or have the host produce claimed timed protocol behavior.

**Result:** the common object to propose is a finite network connecting image/control delivery, payload state, generic pin value/OE, actual input observation, received-byte commit, conditions/time, and independent host/safety. Sharing must be justified by storage lifetimes and ports. SPI return capture and Fast-I2C observation/reaction constrain the network more tightly than average instruction/bit counts. No baseline mapping can be called complete without its host lifecycle, input-dependent paths, final-byte publication and abort behavior.

## 2. Requirements-to-path matrix

Abbreviations: **W**=`workloads.md`; **I**=`interfaces.md`; **R**=`reset-recovery.md`; **B**=`resource-budgets.md`. A path is a required source/destination relation, not an approved block or register allocation.

| Baseline obligation / requirement links | Required connected path and finite update | Independent observation / failure condition | Source |
|---|---|---|---|
| Generic programmability; REQ-002/003/012/024 | Loaded controls select existing storage→bit→pin, pin→capture, condition→next-control and time→action paths. All eight uio are usable under masks; UART/SPI/I2C aliases are not permanently wired peripheral roles. | Same hardware/image-format identity for each mapping; no protocol-ID hardware dispatcher; no added connections through compilation. One active protocol; UART TX/RX separate, SPI internally full duplex. | I §§1–2, §5 BEGIN envelope; W §3; requirements **Current correction** |
| Host transport; REQ-003/014/019 | `ui[3:0],H_VALID,R_READY` → nibble/byte assembly, bounded frame staging/CRC, dispatch; response snapshot → stable nibbles. Dedicated ui/uo only; no uio theft. | Transfers use pre-edge ready/valid; low nibble first; coherent 10ns setup/5ns hold; output valid ≤15ns; no per-bit CDC synchronizers on synchronous nibble. Hold under backpressure; one outstanding command. | I §§2–4 |
| Load/commit; REQ-008/013/014 | CRC-valid full frame → metadata/range/state guard → ordered image writes → incremental image CRC/accepted count → commit-valid. | Payload≤24 bytes; ordered WRITE blocks 1–16 bytes; length1..reported128/256 capacity, transport≤256. Reject duplicate/skipped/wrapped/over-capacity blocks, malformed frames and invalid entry before permission to execute. COMMIT is not static proof of all branches. | I §§4–5; R §§2–3,5 |
| Start epoch and deterministic state; REQ-008/013/015 | COMMIT-valid + explicit ARM + `C3 3C` START → START_PENDING; final accepted success-response nibble → RUN, deterministic private state, initial pin policy, elapsed=0. | No OE earlier; pending timeout cancels image/arm and blocks link. Reset/STOP/fault override final nibble. ARM_DATA is not protocol arming; no retained private operands between runs. | I §5; W §4.2; R §§2–4 |
| Runtime host service; REQ-014/015 | Coherent post-priority status registers → response staging; immutable RX prefix → off-RUN read. Execution storage is not secretly arbitrated away for STATUS. | RUN allows DISCOVER/STATUS/framed STOP only; payload commands BUSY_RUN. First-response bounds16/256/512 cycles by command class; overrun SERVICE_TIMEOUT. READ_RX only complete initialized bytes in DONE/STOPPED/FAULT. | I §§3,5–6; R §§3,5 |
| Control delivery and checked addressing; REQ-013/016/023 | Image address → finite fetch port → valid held control → condition/selector/enables; declared operand paths and pending slots. | Entry/opcode/fetch/operand bounds before side effects; observable stalls, fetch and response acceptance; no zero-latency array fiction or hidden instruction/control queue. | I §5 BEGIN; B **Total-state and clock arithmetic**; snapshot theses rules2–6 |
| TX payload ownership; REQ-009/010/011/014 | TX16 initialized range → byte read/latch → selected bit → generic output source; consumed count updates only according to defined accepted use. | Never read beyond initialized length or synthesize zero on underflow. Host cannot rewrite TX during RUN. Consumed count is not an I2C NACK location diagnostic. | I §§5–6; R §5; W §3 |
| Generic pin policy; REQ-003/008/015 | Loaded value/OE requests + committed masks → before-side-effect policy check → output registers → reset/selection/RUN safety mask → pads. | OE outside allow or enabled high on OD faults before the update. All non-RUN OE=0 **and internal value=0**. Inputs remain observable even while outputs drive. No unqualified voltage/drive assumption. | I §§2,5 BEGIN,7; R §§2–3,5 |
| Actual-line observation; REQ-011/016/019/020 | Resolved external pin → qualified conditioning/synchronization/filter → observed state/history/age → capture and branch/wait. | Observe actual SCL/SDA, not output intent or OE. Declare min/max delay and capture epoch; no compensating unknown input before it arrives. Fast-mode ≤50ns spike rejection is independent of CDC. | W §§6.1–6.4, **Architecture timing risk**; snapshot theses timing clarification |
| UART TX; REQ-009/016 | TX byte → LSB selector → pin, timed start/data/stop transitions; finite count→next byte/final completion. | 115200±0.5%, 8N1,1..16 adjacent frames; final complete stop before release;1.5ms from first start. Include byte-fetch boundary without extra inter-frame gap. | W §§4.1–4.3; R §5 |
| UART RX; REQ-009/015/016 | Input history→start detection/qualification→saved phase reference→timed data samples→partial byte→stop check→RX commit. | First external start≤10ms from RUN; observation deadline202000 ticks; complete-or-fault≤12ms from RUN even when later frames disappear. False starts create no bytes. Bad stop discards that byte, faults, retains only prior prefix; no resync after framing fault. | W §§4.2–4.3,7; R §5 |
| SPI simultaneous directions; REQ-010/016 | TX storage/bit state→MOSI in parallel with MISO observation→RX state; timing→SCLK/CS and capture events; finite byte/gap sequencing. | Each1..16-byte transaction exchanges both directions; four CPOL/CPHA mappings; CPHA0 bit0 ready before first sample. Final CPHA0 trailing edge restores CPOL without ninth capture or new TX-bit consumption. No single register overwrite can destroy still-needed TX/RX state. | W §§5.1–5.3; snapshot G2.01 **Protocol similarity study**, **Earlier operations draft** |
| SPI return/fixture; REQ-010/016/020 | Real peer SCLK-change→MISO-valid→external return→conditioning→capture before next data-change window. | 450ns shortest half; ≤2 whole critical scheduled cycles under stated budget. Peer ready out of band before RUN;16-byte preloaded pattern;10µs service bound; abort requires fixture reinitialization. All-ones from absent peer is data, not automatic NACK. | W §§5.1–5.3 |
| I2C ownership/wait; REQ-011/015/016 | SDA/SCL low/release requests→resolved bus; actual SCL-high→bounded timing reference; actual SCL-low→permission to change SDA. | OD never high. SDA ordering after SCL below threshold; release≠high.22000-edge SCL wait expiry beats simultaneous high. Acquisition requires both lines continuously free and tBUF; no START into busy bus. | W §§6.1–6.4; R §§3–4 |
| I2C data/control; REQ-011/014/016 | TX bits→SDA; observed SDA→data/ACK condition; condition→next table row/loop/STOP; final-read phase→ACK-low or release-NACK. | Standard/Fast × W/R/combined;7-bit0x08..0x77;1..16 data, combined both phases≥1 and total≤16. Max162 clocks. Repeated START has no intervening STOP; last read byte NACK. | W §6.1 |
| I2C NACK/termination; REQ-011/015 | Observed NACK→bounded legal STOP path; SCL actual high plus SDA release/actual rise→terminal/bus-free check→DONE/PEER_NACK. | NACK alone retains image and is DONE, not automatic FAULT/retry. Stuck bus preventing STOP faults. Emergency STOP is distinct and may violate protocol waveform. No automatic ASIC bus clear. | W §§6.1,6.5; I §5 DISCOVER note; R §§5–6 |
| Complete result ownership; REQ-014/015 | Partial receive state→protocol-valid byte event→bounded RX write port/ack→initialized count; final stored byte and terminal waveform→DONE. | Never expose partially shifted/framing-invalid byte or tail. Overflow faults before write; fault coincident with byte completion suppresses new byte. Final-byte/DONE ordering explicit. READ_RX nondestructive; ARM/BEGIN/RECOVER/reset discard by documented semantics. | I §§5–6; R §§2–3,5 |
| Independent clocks/deadlines; REQ-008/015/016 | Clock→RUN watchdog and host/wait/service timers independently of program progress; condition/due/expiry→explicit accepted action or fault. |2000000-tick RUN expiry beats completion; wait22000; host gap65536 with progress-edge exception.16-bit short timer cannot represent RUN. No host traffic/feed resets watchdog. Missing causal event cannot shift an absolute deadline. | W §3; I §3; R §§3–4 |
| Reset/selection/STOP; REQ-008/012/015/019 | `rst_n,ena`→asynchronous safety/invalidity; qualified release stages→EMPTY; physical STOP→next-edge cancellation and release independently of parser/fetch. | Reset≥200ns and≥4 rising edges; hold ready/valid/OE off through first2 release edges, ready after3rd. ena loss locks out until reset, never auto-resumes. Clock loss needs asynchronous reset/isolation; no clockless watchdog claim. | I §§2–3; R §2 reset and STOP |
| Total finite cost/qualification; REQ-017/018/020/023 | Enumerated storage, ports, selectors, control delivery, GPIO/CDC/filter, loader/CRC/status, safety and clock/reset cost→candidate ledger/implementation experiment. | Image128/256 variants; TX16+RX16; host staging≤24+24.≤256-bit private execution exploration allowance is **not** whole-chip state.6x4 required;40% usable-area objective provisional; no SRAM shortcut without views/power/legal placement. | B **Binding constraints**, **Total-state**, **Resolved design questions**; g1-approval decisions3,6 |

## 3. Concrete finite shared-network proposals for review

These are **fresh experimental proposals, not selected hardware or permission to extend RTL**. They derive from the paths above. Their purpose is to make next-state and bandwidth questions testable before a complete architecture is chosen. Do not call them approved A/B/C or use them to settle the outstanding candidate-count decision.

### 3.1 One bounded reference network to put on the review table

Propose this connected network with no protocol-ID input:

1. **Image/control:** one image bank of128 or256 bytes per hardware variant; one byte-wide read request port, one outstanding request, next-edge registered response, one held decoded-control slot. Host writes exclusively off-RUN. The slot holds an action bundle and condition/next-address/timing fields; its exact encoded width is **not yet defined**, so neither image fit nor one-action-per-cycle delivery is claimed. A multi-byte row costs all fetch cycles and slot bits. Branch targets must be executable boundaries within loaded extent. No speculative/unbounded queue.
2. **Payload:** separate TX16 and RX16 banks. TX has one byte-read port with explicit registered response; RX one byte-write port with explicit acceptance. Host/core ownership is mutually exclusive by lifecycle. Keep one8-bit TX byte latch and one8-bit RX accumulator so SPI does not overwrite one direction with the other. These two bytes are storage choices motivated by full duplex, not a general register file. TX advance, RX capture and GPIO update may occur on one edge only through separate declared write destinations.
3. **Bit paths:** finite source choices `{literal0,literal1,TX_bit}` to any allowed GPIO selected by an8-bit write mask; RX capture selects one of eight **observed** pins. A3-bit index selects TX bit order; a4-bit captured-bit count represents0..8; byte counts must represent0..16 (5 bits). Baseline LSB/MSB ordering is loaded control, not fixed protocol dispatch. If other source choices or multiple concurrent pin captures are needed, list and cost them instead of implying arbitrary routing.
4. **Pins:** one8-bit output-value state and one8-bit OE state, with separate data-source selection and write enables, committed together after policy validation. Committed allow/OD/initial masks remain safety metadata, not writable bypasses. Last-stage pad enable and output values are masked by reset/selection/lifecycle safety independently of the table engine.
5. **Conditions/time:** one condition selector over observed pin/edge, RX/TX/count terminal, and memory-response-valid; one held branch/wait decision at a time. A21-bit RUN elapsed state also provides a bounded timestamp domain; keep an explicit21-bit phase origin and a16-bit short interval target for input-relative scheduling. A separate short-wait bound can use stored start/deadline in the RUN domain; no separate50ms I2C accumulator is required. Timer compares, condition evaluation and control-fetch latency are real connected paths. Finite widths and overrun behavior must be explicit before execution.
6. **RX publication:** one byte-complete/pending flag and one defined RX write acceptance. A proposed conservative rule is: protocol validation creates a pending complete byte; successful checked store publishes it; only a later completion event may enter DONE. This avoids dropping the last byte under completion priority. It adds real cycles to account for. A same-edge atomic store+DONE alternative is possible but must explicitly include the store in the accepted completion transaction; it is not an implicit lower-priority write.
7. **Host/safety:** implement the full G1 state machine, frame/response staging, CRCs, metadata/validity, service timer, host gap timer, RUN watchdog, reset/selection lockout and STOP paths alongside this network. Their counts/storage are not included for free in item5 or the private-state allowance. Read-only RUN status uses control registers/snapshot state and cannot consume the byte-fetch timing-critical port.

This is finite but not yet a complete model: row encoding, exact input conditioner, all fault encoding paths and selector truth tables must be reviewed. It intentionally exposes where bandwidth may fail. A byte-wide fetch plus a wide action bundle may be too slow or too large; that is a retained failure, not permission to insert invisible waits. SRAM and one-cycle feasibility are **not** assumed by the logical port proposal.

### 3.2 Bounded alternatives worth comparing on the same paths

| Experimental alternative | Exact distinction from §3.1 | What could justify it / what must be charged |
|---|---|---|
| Direct held-action capture | Held control enables input capture at a scheduled edge into the8-bit accumulator; capture must be ready without fetching a new row in the return window. | Simplest return path; require full byte schedules/loops to show held controls can generate all needed sample/change actions without a protocol-specific engine. Include bit/time counters and decode. |
| One generic capture latch | Add one8-bit observed-vector capture latch, one valid bit and one21-bit capture timestamp; at most one outstanding event. A loaded capture mask selects which bits matter. Consumer clears valid; overissue is rejected/faulted, never silently overwrites. | May separate the hard sampling edge from later RX accumulation/control decisions. Count30 state bits plus selectors/control; define timestamp endpoint and frontend age. It cannot recover a bit never sampled or make a late causal observation early. |
| Wider control-store access | Keep the same bounded payload/pin network but compare byte-wide row fetch with a declared wider read/held-row format, or one extra prefetched row slot. | May meet half-cycle issue bandwidth at increased storage/decoder cost. Count padding, row buffers, ports and occupancy. Exact implementation and host byte-to-row packing must be explicit; no free multiport image store or invented macro. |

These are measurement axes, not three completed candidates. A genuinely sequential alternative may deliberately serialize actions and fail SPI; a timer/sequencer alternative must expose the same generic conditional and actual-input paths, not replace them with hardwired UART/SPI/I2C blocks. The owner must resolve comparison scope before anyone treats these axes as satisfying REQ-023.

### 3.3 Example hardware next-state equations to review, not merely operations prose

Let `S` denote pre-edge state. `K` is a fetched, valid held control; `obs[p]` is the old observed input from a declared frontend. Derived values are not extra writable registers. Let `accept` mean RUN, control due, all sources available, one-writer/port constraints satisfied, legal opcode/address/pin policy, and no higher-priority event. Guard failures that are runtime safety violations generate the specified fault before writes. A declared wait is not a successful action. Offline unsupported simultaneous controls are rejected rather than arbitrated into a different schedule.

| Stored destination | Connected proposed next-state source on accepted action | Hold and conflict rule |
|---|---|---|
| TX byte latch `tx_q[7:0]` | `tx_q' = tx_response_data` only when `load_tx && response_valid` | Otherwise hold. No second writer or hidden same-edge read-through. Define whether consuming TX count advances at read acceptance or byte-latch acceptance; never infer NACK position from it. |
| TX bit index `tx_bit[2:0]` | Selected literal initialization or old index±1 for accepted bit advance | Initialization and advance together illegal unless one explicitly defined combined transition; no ninth-bit wrap accepted as a new byte. |
| RX accumulator `rx_q[7:0]` | With shift direction MSB-first: `{rx_q[6:0],obs[p]}`; LSB-first: `{obs[p],rx_q[7:1]}` | Clear/load/capture conflict rejected unless an explicit source mux chooses exactly one; every RHS uses old state. |
| GPIO output `out_q[7:0]` | `(out_q & ~K.value_mask) | (selected_source_vector & K.value_mask)` | Policy checks candidate value and candidate OE **together** before either commits. Masked bits hold within RUN; leaving RUN forces internal value0. |
| GPIO enables `oe_q[7:0]` | `(oe_q & ~K.oe_mask) | (K.oe_value & K.oe_mask)` | Separate write destination permits legal value+OE commit; asynchronous safety and non-RUN mask remain dominant. OD bits can select low or release only. |
| RX initialized count | `rx_count+1` on accepted validated complete-byte store, if count<armed capacity≤16 | Partial/capture alone never increments. New execution fault suppresses this edge's store/count. No overflow wrap. |
| Phase reference | Declared accepted observed-event timestamp or current RUN time at explicit phase-start | Epoch source and age interval are part of the model; never subtract a maximum input delay as exact or restart an absolute RUN deadline after a branch. |
| Held control/next address | Declared fallthrough/target after accepted completion/condition; fetch-valid rules govern replacement | Missing fetch data means an explicit modeled stall or failure of a requested schedule, not a free action. Pending work canceled on STOP/fault/reset. |

Old-state capture means the8th captured bit does not appear in `rx_q` until after its edge. To store it on that same edge requires an explicitly wired candidate-byte expression connected to the store port. Otherwise store on a later edge and budget it. Likewise outputting `tx_q[tx_bit]` while changing `tx_bit` emits the *old* selected bit unless a distinct combinational source is declared. These are especially important at SPI first/final bits and adjacent UART frames.

## 4. Shortest critical paths and exact numeric obligations

### SPI: return path is the shortest scheduled-action budget

W §5.3 requires `65ns peer-valid +100ns external round trip +150ns conditioning +C/fmin +25ns guard ≤450ns`. With `fmin=19,998,000Hz`, `C≤2` whole cycles:100.010001ns, residual9.989999ns. This is not “two cycles after the nominal sample edge” without a valid-window proof. A3-cycle conditioner is150.015002ns at slow clock, not≤150ns; use explicit residual accounting if proposed. Delayed MISO must be associated with the correct sample/change edges in all modes, including CPHA0 access after CS.

Other path constraints remain: SCLK halves450..550ns; byte mean1MHz±0.5%; MOSI setup/hold≥100ns; CS lead/lag500..600ns; CS-high gap2..3µs; within-CS byte gap10..11µs; peer transitions≤50ns; transfer≤0.35ms from CS assertion to deassertion (16-byte selected worst307µs). No bit-loop average can hide a fetch stall inside a byte. Sources: W §§5.1–5.3.

### Fast I2C: input-dependent response plus rate floor

W §6.4 gives `250ns observation +4/fmin +100ns output +200ns SDA transition =750.020002ns`, inside project800ns and normative900ns data/ACK-valid maxima. The four-cycle term includes all branch/fetch/memory/scheduling work; it is an allocation, not a proved machine latency. Need actual SCL-low before SDA transition (W §6.2 footnote2), actual high for high accounting, and SDA setup200ns Fast/300ns Standard.

Fast actual low≥1.4µs, high≥0.75µs, period2.5..2.631579µs; Standard low≥4.9µs, high≥4.2µs, period10..10.526316µs. START hold/STOP setup/repeated-START setup and bus-free guards are additional specific paths, not ordinary data bits. A full-period guard needs at least51/201ticks at20MHz±100ppm, but does not alone satisfy pulse minima/edges. Waiting750ns *after* an observation up to250ns late can violate the380kHz floor. Compensation needs a proved latency interval/timestamp, not `actual_high = observation_time−250ns`.

**Concrete conditioner risk to test:** a naïve two-register synchronizer followed by a registered three-consecutive-sample acceptance rule can cost five ticks from an adversarial-phase transition to accepted observation (depending on exact old-state connections). Five slow ticks are250.025003ns before any input pad delay, already beyond the250ns budget. Three samples may be needed to reject every≤50ns pulse because a50ns pulse can cover two ticks at the fast clock49.9950005ns. This is a warning about one proposed topology, not a universal impossibility proof. Define the exact pipeline/filter and phases; alternatives include a qualified pad/adapter filter or a different proved bounded circuit. Never simply declare “two flops filter spikes.” Sources: W §§6.2,6.4 and **Architecture timing risk**.

### UART: start-relative phase, not fixed wall-clock playback

W §4.2:115200, local±0.5%, peer±1.5%; larger relative mismatch2.0304569%; bounded edge displacement±0.02T, start quantization≤T/16, residual sample placement≤0.04T, frontend asymmetry≤0.02T. Conservative stop-center sum `1/16 +9.5×0.020304569 +0.04+0.04+0.02 =0.355393T <0.5T`. The≈0.144607T remaining margin is not free additional drift for an unspecified receiver.

Detect/qualify start, save its phase reference, schedule samples and stop check, preserve uncertainty across adjacent frames. False-start recovery must not reset the absolute12ms completion bound. Exact tick schedules/fractional approximation, edge phase and input-age attribution need independent checks.202000ticks is the first-start *observation* bound; it is not an authorization for the peer to start later than10ms. Sources: W §§4.1–4.3.

### Safety, deadlines and priority: no blanket “expiry always wins”

R §3 exact order: asynchronous reset/ena isolation → physical STOP → new execution fault (including watchdog) → framed STOP → successful completion → host dispatch/bookkeeping → ordinary execution. A new fault suppresses same-edge byte publication/output writes. Multiple new execution faults choose lowest numeric reason; later faults do not replace an already latched reason. Physical STOP/reset may replace/clear diagnostics by contract.

- RUN watchdog2000000ticks, minimum21bits,99.990001..100.010001ms; expiry beats same-edge DONE.
- SCL wait22000ticks; expiry beats simultaneous recognized high. Acquisition also22000ticks with required idle/tBUF included.
- Host gap65536ticks: a permitted nibble transfer on the nominal expiration edge **is progress and resets the timer**. Thus final START nibble cannot both transfer and host-timeout. Physical STOP/new fault still preempts it.
- General host service first response16/256/512cycles; image CRC incremental while ordered blocks accepted.
- The1ms per-stretch/50ms aggregate limits are peer/environment constraints, not a required50ms hardware timer. Max successful Standard combined bound52.805264ms includes acquisition, stretching,162periods and100µs special-phase/control allowance.
- UART12ms and SPI0.35ms are stricter workload completion bounds; the100ms safety watchdog is not their substitute. Any cycle conversion must use clock extrema and retain the physical-time meaning; no new thresholds are selected here.

Sources: W §§3,4.3,5.2,6.5; I §3; R §§2–5.

## 5. Assumptions needing owner review versus experimental choices

### Owner review or explicit specification disposition required

1. **Review/implementation authorization:** first reset-release-bit proposal remains pending; latest model-first direction does not silently approve that circuit. Propose connected tables now, but do not claim a reviewed full safety implementation. Confirm next bounded element/path and concrete capability trade-offs before model extension (snapshot G2.01 current order and reset-bit gate).
2. **Comparison scope:** whether/how three candidates remain required. Stored G2/REQ-023 outputs are unchanged; neither one network plus three knobs nor three full implementations should be claimed authorized by inference.
3. **Changes to G1 scope/resources/envelope:** rates, clock, input budgets, latency, program/TX/RX scope, completion/host bounds, concurrency, pin map, masks and safety behavior cannot silently change to rescue a failed mapping. Program/clock/area exploration limits are provisional; record mismatch and propose a reviewed change rather than reject a useful option solely to preserve an unsupported target (`g1-approval.md` decision3).
4. **Open semantic ties already identified in the authority:** exact UART first-start/overall-deadline terminal reason and edge priority; I2C SDA-high wait and terminal/bus-free placement; final store/DONE ordering; command permission when RUN completion and a mutating host command dispatch coincide. G1 fixes broad outcomes but does not justify silently picking conflicting readings. Proposed resolutions must be reviewed and encoded once in common check requirements.
5. **Physical claim boundary:** reset-cell/selection-isolation capability, input metastability model, pad/translator/frontend min/max latencies, spike rejection, supplies/thresholds/rise/fall and host timing are unqualified. A chosen model assumption is not owner certification of those capabilities. Missing evidence stays “not established”; violated envelopes require revised claim/contract review.
6. **Any archive reuse, new protocol selection before freeze, host offload, extra simultaneous protocol, hardware protocol dispatcher or general routing fabric** is not authorized by this audit or the adopted framework.

### Permitted as clearly labeled experimental proposals, not approved capability facts

- Paired byte latches versus shared state with a proven lifetime schedule; direct capture versus one finite capture slot; control width, row packing, fetch port count, explicit prefetch depth; fixed-memory technology alternatives. Count them and do not import old demo defaults.
- Exact selectors, data muxes, branch/loop state, cycle schedules, sample method and filter topology. They must meet unchanged G1 constraints and have explicit old-state/latency/conflict semantics. A modeled unsupported schedule is rejected, not repaired.
-16-bit overflow versus17-bit literal host timeout count; timer sharing with explicit simultaneous-lifetime proof; sharing request/response storage only after nonoverlap proof. Independent RUN safety may not be lost through sharing.
- RX-store-before-DONE versus an explicitly atomic completion/store path, if reviewed common semantics preserve the required final byte and suppress it under higher-priority faults.
-128 and256-byte image variants and physical storage feasibility experiments **after** the relevant semantics are reviewed. Candidate identity/capacity immutable per hardware build; no later capacity growth by program load.

Experimental choice does not mean approval to implement it immediately. Current owner direction asks for review of the connected model first. These alternatives are the decisions to place in that review, not constants changed by this report.

## 6. Bounded review checklist and completion bar

Review one item/path at a time, then its composition. Each review output should be an actual finite state inventory, source/destination graph, next-state table/equations, relevant timing inequality, and **pass/reject/not established** disposition. The checklist is bounded to12 work items; it is not a replacement Notion rule list.

1. **Authority/identity:** label hardware-model/profile/program/checker revisions; retain current scope, unresolved candidate/reset approvals, no archive defaults and no held-out selection.
2. **Safety boundary:** enumerate all lifecycle and reset-release/selection-lockout states, asynchronous masks, exact priorities, cancellation of pending actions, non-RUN OE/value0. Trace reset/STOP during fetch, partial host nibble, START response and byte publication.
3. **Image/control delivery:** exact encoding/entry validity, byte/row bounds, port width/latency, held-slot states, stalls and pending occupancy. Trace missing control at a required edge; reject without hidden schedule repair.
4. **TX-to-pin plus pin-to-RX composition:** verify simultaneous SPI directions, old-state bit sources, all four modes, CPHA0 first bit/final trailing edge and complete-byte commit. Identify one-writer/port conflicts explicitly.
5. **Input observation:** actual resolved line independent of own drive; conditioning pipeline state and min/max observation age; phase/clock/corner checks for SPI valid window and Fast spikes. No instantaneous input or simulated analog-certification claim.
6. **UART input-relative path:** start qualification/phase, no-byte false starts, all relevant drift/jitter/start phases, adjacent1/16frames, missing later frame, bad stop/break, final-byte publication and12ms bound.
7. **I2C low/release path:** Standard/Fast × W/R/C; actual low/high, ACK/NACK/final-read NACK, repeated START, legal STOP, continuous bus free, min/max periods and edge/setup constraints; per-event and aggregate stretching plus stuck SDA/SCL.
8. **Host full lifecycle:** all opcodes/length/CRC/range/state cases;16/256/512service bounds; ordered atomic writes/commit; START last nibble; coherent RUN STATUS; no payload arbitration theft; partial/response timeout and physical recovery.
9. **Exact boundary conflicts:**22000high-at-expiry,65536progress-at-expiry,2000000DONE-at-expiry; STOP with final START nibble; fault with RX byte commit; framed STOP with new fault; post-priority STATUS. Resolve UART and completion-edge mutator questions before checker coding.
10. **Storage/cost ledger:**128/256 image +TX16+RX16 =1280/2304bits; +48bytes staging =1664/2688bits before other state. Itemize private execution, held controls, capture/timestamps, all counters/CRC/metadata/policy/CDC/reset/control and memory ports. Compare to provisional private256-bit allowance and40% total usable-area objective without claiming physical fit.
11. **Independent checks/limits:** requirements-based data, pin-timing and fault monitors not derived from model phase or loaded schedule. Include negative checks that fail, all baseline mappings, exact lengths and clock/environment corners. ChipSim combined source/connection/waveform aids review; short recordings do not establish full stretch/timeout coverage or formal proof.
12. **Model-to-implementation experiment:** after local review, test risky capture/filter/control-storage paths through the project environment and official CMOS5L flow; preserve rejected cases and bind evidence to model/implementation revision. Simulation, correspondence, synthesis, route and external qualification remain separate claims. No G2 selection before required comparisons/evidence/review.

The baseline mapping set is **U-TX, U-RX, S0/S1/S2/S3, I-SW/I-SR/I-SC and I-FW/I-FR/I-FC** (12 workload families), with length/corner/fault coverage. The earlier13-case similarity study is not this complete mapping set or a shared-model pass.

## 7. Review of parent's connected-path draft

Reviewed `connected-path-review-draft.md` as an unapproved proposal. Its required paths and atomic old-state composition are sound framing. Concrete changes needed:

- Replace blanket “Expiry wins a same-edge deadline tie” with the separate RUN/I2C timeout wins and host-progress exception from R §3; leave undefined UART tie/reason visible for review.
- Add final-byte-store/DONE acceptance explicitly; generic priority prose can otherwise drop the8th bit or final byte.
- Name Fast-I2C800ns response and actual-SCL-low/SDA ordering, not only high-time/rate compensation.
- Keep all eight pin paths generic, and explicitly require `uio_out=0` outside RUN as well as OE=0.
- Include full host service16/256/512 and no-progress65536 semantics; a loader placeholder is not complete baseline evidence.
- Preserve CPHA0 last trailing edge without extra capture, real peer readiness/recovery and finite TX/RX ownership.

No current implementation failure is claimed: the audited draft is a proposed semantic boundary, not executable hardware.

## 8. Source identities and change disclosure

No G1 constant changed. All new quantities in §3 (ports, byte latches, capture-slot state, pipeline/row proposals) are unimplemented experimental assumptions, not modifications to the baseline. The5-tick filter figure is a topology-specific risk example, not a selected input latency. No executable project command, Notion write or repository edit was performed for this audit.

Read-source SHA-256 identities:

- `/home/dev/protocol-emulator-asic/AGENTS.md`: `1865fa53680697f15c0679f973d7c8ff8f738dcb74aa41e84f37cd27f3759bdc`
- `/home/dev/protocol-emulator-asic/docs/workflow-separation.md`: `1812b4d29f2c9da37d5898284d1408c72c460b31034afe122fa66b5d922467bc`
- `/home/dev/protocol-emulator-asic/docs/g1-approval.md`: `8054f70f7799a8867d8dd47b8aecf2e6d77e4dfc2f104a07335d0c91b572076e`
- `/home/dev/protocol-emulator-asic/docs/requirements.md`: `07c81510f200bd382abd0d9a5aa5d9f764241cc673b10885060f2884538b7613`
- `/home/dev/protocol-emulator-asic/docs/workloads.md`: `45220bddf2d949ed1eaac000e1bfce1bf7d0593091138d0b400ae893fc6660fa`
- `/home/dev/protocol-emulator-asic/docs/interfaces.md`: `fce995ade0b95fd6f4be451c90ac5a6d2fa5d7d698165d4e3f5af46393976ad3`
- `/home/dev/protocol-emulator-asic/docs/reset-recovery.md`: `c7787d4eefb8b62fc6786a72f6babcd9143ccf8d18dd7c2d9f4ab41380f571ad`
- `/home/dev/protocol-emulator-asic/docs/resource-budgets.md`: `75a15cc8e125bddabddee423d338abd8f71210ce67dd0d5d6eddac192621a0bc`
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/notion-start.json`: `4dcb0dde6645b73bd10ad31f98608c1058678dcb53c0eacb5ece42a8d3a20d95`


## 9. Parent clarification after audit — 2026-10-30

The two8-bit TX/RX latches proposed in §§3.1 and3.3 are **one comparison option, not a requirement**. G1 requires separate TX16 and RX16 payload stores and preservation of both live data directions; it does not mandate separate byte shifters/latches. A shared `Shift8` plus `Driven1` path is admissible when its actual bit lifetimes, old-state updates, simultaneous actions, bandwidth and timing are proved for the mapped workload. Parent reports that its shared `Shift8+Driven1` experiment now passes2432 HDL-correspondence cases. This auditor has not inspected that evidence; the report is not independent verification, complete-baseline qualification or architecture selection.

Parent also clarifies that the current goal authorizes remaining G2 work under the stored acceptance. **Preserve the three candidates** while carrying out preparatory and candidate experiments; do not treat the historical count discussion as a blocker to that authorized work. This clarifies the audit's scope warning rather than changing REQ-023, G2 acceptance or candidate count. Final selection and any actual scope change still need the prescribed evidence and review.
