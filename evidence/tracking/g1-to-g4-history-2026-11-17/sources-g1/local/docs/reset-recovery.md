# G1.06 — Reset, invalid-request and recovery contract

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Revision 0.1, 2026-10-16. Companion to G1.03 wire revision 1. Specification only: no protocol RTL, reset implementation, test pass, formal proof, pad characterization or silicon result is claimed. Principal requirements: REQ-008/012/013/014/015/019/021/022. G1.03 defines frames/opcodes, masks and buffers; G1.02 defines protocol workload/timing limits. This document defines their lifecycle and priorities, not an ISA.

## 1. Decisions and reasons

- **Reset validity/control, not every RAM word.** Clearing image-valid, lengths, indices, arm state and OEs is sufficient to prevent stale memory execution/readout. Forcing all image/TX/RX words to reset would unnecessarily constrain SRAM and total area.
- **Fail closed before an illegal side effect.** Out-of-range accesses, invalid execution operations, forbidden OE updates and full/empty violations stop execution before a bad memory or pin write. Generic guards protect any loaded protocol; they are not UART/SPI/I2C-only dispatch logic.
- **Keep STOP and watchdog independent of the instruction engine.** A branch loop, blocked memory or peripheral wait cannot stop the safety path. STOP is next-edge synchronous; reset assertion/selection masking is asynchronous in the required digital contract. Neither is a measured pad reaction time.
- **Freeze complete receive bytes and explain partial results.** Diagnostic partial data can be useful, but uninitialized tails and failed frame bytes must never be presented as valid complete results.
- **Separate transport error from execution error.** A malformed host command during RUN must not unexpectedly rewrite program data or claim a protocol failure. It sets a sticky host error; independent STOP/reset and the run watchdog remain available.
- **Bound environmental stalls, not just program length.** The selected 100 ms nominal run watchdog is a project limit, not an I2C rule. Baseline I2C permits each target stretch ≤1 ms and cumulative target stretch ≤50 ms per transaction. This explicitly excludes some otherwise legal I2C environments; individually bounded stretches alone do not imply a bounded total.
- **Do not automatically repair an external bus.** Emergency release is safer than inventing drive-high recovery. Supervised board-level recovery owns reset/power cycle and optional bus-clear clocks; the ASIC does not infer that releasing its pins fixed the peripheral state.

Authority: D02 rev0.1 “I/O budget and safety”/“Timing formulation”; G1.06 task acceptance and its instruction not to reset all SRAM; D05 rev0.1 “Directed coverage,” “Formal obligations,” “Closure rule”; D07 rev0.1 review/change policy. External I2C source is NXP **UM10204, Rev.7.0, 1 October 2021**, https://www.nxp.com/docs/en/user-guide/UM10204.pdf, §3.1.1 (SDA/SCL low/release wiring), §3.1.9 (stretching), §3.1.16 p19 (bus clear), §6.1 and §7.1 (electrical limits/pull-up sizing). PDF was freshly fetched and text extracted for this work. The 1 ms, 50 ms, 1.1 ms and 100 ms limits are **project restrictions**, not mandatory maxima in that I2C standard. Organizer reset/deselection expectations are retained from D09's FAQ register (2026-10-10); original private correspondence was not reread.

## 2. Exact state and output contract

`uio_oe=0` means all eight protocol pins released; `uio_out=0` is the internal value while released. Dedicated host outputs follow G1.03 independently. External pulls establish actual safe pad levels; output-disable alone is not a driven logic high.

| State code/name | Validity/data | Protocol output behavior | Allowed lifecycle operations |
|---|---|---|---|
| `0x00 RESET/UNSELECTED` | image-valid=0; armed=0; all counts/indices/reasons=0; parser empty | OE=0 asynchronously; value=0; host ready/valid/run/alert=0 | Hold reset; reselect then perform full reset |
| `0x01 EMPTY` | No executable image, no initialized TX/RX | OE=0/value=0 | Discover/status, RECOVER, BEGIN, STOP |
| `0x02 LOAD` | image-valid=0; accepted length only; no execute | OE=0/value=0 | Ordered writes, COMMIT; BEGIN restarts; status/discover; RECOVER/STOP |
| `0x03 READY` | image-valid=1; armed may be 0 or1 | OE=0/value=0 | ARM_DATA; guarded START; replace image; status/discover; RECOVER/STOP |
| `0x04 START_PENDING` | Valid committed image; arm not yet consumed; response pending | OE=0/value=0 | Complete START response; physical STOP/reset only until link frees |
| `0x05 RUN` | image and TX immutable; execution updates consumed/RX counts | Programmable within committed generic masks; OD only low/release | DISCOVER/STATUS/framed STOP; physical STOP/reset always; other commands BUSY_RUN |
| `0x06 DONE` | image-valid retained; armed=0; RX prefix frozen and complete for declared result | OE=0/value=0 after correct terminal waveform | READ_RX; ARM_DATA for another finite run; BEGIN; RECOVER; status/discover/STOP |
| `0x07 STOPPED` | image-valid=0; armed=0; RX complete prefix retained with partial flag if run interrupted | OE=0/value=0 | Inspect STATUS/READ_RX; BEGIN or RECOVER/reload; never START |
| `0x08 FAULT` | image-valid=0; armed=0; RX complete prefix retained, marked partial for a failed run | OE=0/value=0 | Inspect STATUS/READ_RX; RECOVER/reset before a new BEGIN; never START |

Legal transitions: reset/ena-loss takes every state to RESET/UNSELECTED; reset release enters EMPTY. Valid BEGIN from allowed off-run states enters LOAD and invalidates any older image. Valid ordered writes remain LOAD. Successful COMMIT enters READY. Only a CRC-valid, correctly framed and state-permitted COMMIT with a semantic validation failure enters FAULT. A malformed COMMIT follows ordinary transport rejection without image/data mutation. Successful ARM_DATA enters READY armed. Valid START dispatch enters START_PENDING; accepting the final success-response nibble enters RUN, sets elapsed count to zero and consumes arm. Response timeout in START_PENDING cancels start, clears image-valid/arm, enters STOPPED and blocks the link until physical STOP/reset; no output enable is asserted. Program normal completion enters DONE; execution faults enter FAULT. STOP from any selected state enters STOPPED. RECOVER from any permitted off-run state enters EMPTY. Any otherwise illegal transition is rejected without mutation (or traps to FAULT if internal control corruption requests it).

The existing frozen G0 counter has no such protocol controller. This table specifies future required behavior rather than asserting it already exists.

### Reset and selection sequence

1. Hold `rst_n=0` for **at least 200 ns and at least four rising clock edges**, whichever is longer, with host `H_VALID=R_READY=0`. Digital reset assertion must disable all protocol OEs without waiting for a clock. Host ready/valid also clear. This is a selected reset pulse target pending pad/reset-cell qualification.
2. Deassert reset with clock running. Synchronize internal reset release through at least two rising-edge stages. Keep all outputs released and ready/valid low through the first two rising edges after external deassertion; the interface becomes EMPTY and request-ready after the **third** rising edge. External asynchronous reset deassertion must not start execution.
3. Clear validity, accepted/initialized lengths, counters, policy masks, arm flag, state, parser half-byte state, CRC accumulator state, response-valid and sticky reasons. Do **not** require image/TX/RX RAM contents to be zero. RAM reads require initialized-range checks; unread contents never escape as status/read data or execute.
4. If `ena=0`, mask all protocol OEs and host handshake outputs immediately and invalidate/lock out the session. Do not resume from retained registers merely when `ena` rises. On reselection the host must assert reset and perform discovery/load/commit/arm/start again. No state retention across deselection, reset, brownout or power loss is promised. `ena` is platform control, not a new host pin.
5. If clock is lost during RUN, synchronous STOP, timers and the engine **cannot** advance. The adapter must assert asynchronous reset or deassert platform selection, and isolate/power down the external fixture if pad behavior itself is uncertain. Restarting the clock without reset is not an authorized resume procedure. No wall-clock watchdog is claimed without a running clock; reset output-disable propagation still depends on qualified physical reset/pad paths.

### STOP definition

Physical STOP is an active-high **level**, not a pulse-edge detector. The host holds it high across at least one rising edge satisfying 10 ns setup/5 ns hold (recommend two full cycles). On every rising edge that samples STOP high, all protocol OEs clear, execution/loader/start pending abort, image-valid and arm clear, parser/partial nibble/response cancel, and state is STOPPED. No nibble transfer or START transition is accepted on that edge even if handshakes were high before it. `H_READY=R_VALID=0` while STOP is high. After STOP goes low and is sampled low, the parser is byte-aligned and request-ready after that edge. Host drops old H_VALID before releasing STOP and begins a fresh frame; it never resumes an interrupted frame.

Framed STOP (`0x7F`) has the same execution effect at CRC-validated dispatch but supplies its normal response and preserves frame alignment. It cannot be sent through a stalled/outstanding-response link; the physical pin is the recovery path. STOP clears sticky host errors and sets terminal reason HOST_STOP for an interrupted run; off-run STOP records HOST_STOP without marking nonexistent RX data partial. STOP is idempotent while held high. Preserve any already-latched partial-RX indication on subsequent STOP edges; becoming STOPPED must not erase the fact that RUN was interrupted. It does not generate a graceful UART stop bit, SPI CS hold interval or I2C STOP waveform: safety wins over protocol completion. On active I2C both lines release, never drive high. A remote device may require reset or recovery.

## 3. Priority at a rising edge

Highest priority first; no lower-priority action may leave a forbidden write, accepted byte or output enable on an overridden edge:

1. Asynchronous reset assertion or `ena=0` safety masking/invalidation.
2. Physical STOP sampled high (cancels all parser/response activity).
3. A newly detected execution-control fault, including independent watchdog expiration or illegal operation detected before side effects. A previously latched FAULT reason is not a new event and does not prevent STATUS/READ_RX/RECOVER service.
4. CRC-validated framed STOP dispatch.
5. Successful program completion; freeze final complete RX prefix and terminal result.
6. Other command dispatch and host-transfer bookkeeping; a START final-response transfer only starts if all guards still hold and none of 1–5 cancelled it.
7. Ordinary legal execution state/output/data updates.

If several new execution faults occur on one edge, latch the lowest numeric
execution-reason code in §5; suppress all offending side effects regardless of
which reason is selected. For the host no-progress timer only, an otherwise
permitted nibble transfer on the expiration edge counts as progress and resets
the timer; expiration occurs only on an edge with no transfer. Thus a final
START response nibble cannot both transfer and suffer a host no-progress timeout.
Reset/physical STOP and new execution faults still preempt that transfer.

If watchdog expiry and normal completion coincide, **timeout wins**, so acceptance tests use strict completion before the expiration edge. If an invalid memory/output operation and a received-byte completion coincide, the illegal operation wins and that edge's byte is not added. A STATUS captured on an edge observes the post-priority lifecycle transition and a consistent set of lengths/reasons. The implementation must define one coherent update point; tests must not assume asynchronously sampled mixtures.

Except reset/physical STOP, which cancel host work entirely, a higher-priority
lifecycle transition determines the state seen by a harmless STATUS/rejection
response; it need not suppress that response. Framed STOP coincident with a new
execution fault returns OK for released outputs but retains FAULT and its reason.

For a bounded full request, validation priority is: frame CRC → recognized opcode → exact payload length → RUN/state permission → sticky-host-error/start guards → architecture/version → pin-mask consistency → declared length/capacity/offset → completeness → image CRC → entry validity → START key/arm. Unsupported opcodes are BAD_OPCODE. `LEN>24` is detected before buffering and blocks the link immediately; the receiver cannot defer that safety check until a nonexistent valid frame. A legal off-run mutating command with a sticky host error is BAD_STATE until RECOVER/STOP/reset. DISCOVER, STATUS and STOP remain serviceable despite sticky errors. Every rejected request leaves image/data/pins unchanged except the sticky host-error diagnostic, except a CRC-valid, correctly framed and state-permitted COMMIT semantic failure deliberately enters FAULT with invalid image.

## 4. Timers and environment bounds

All counts below refer to rising system-clock edges. Exact cycle counts are normative; approximate milliseconds assume the selected 20 MHz ±100 ppm source. No timer relies on program progress or host traffic to keep ticking once armed.

| Timer/limit | Start / progress / expiration | Selected count and interval |
|---|---|---|
| Host partial-frame/response no-progress | First accepted request nibble or first response-valid; reset on each relevant accepted nibble; block on the 65,536th subsequent no-progress edge | 65,536 cycles; nominal3.2768 ms, about3.276472–3.277128 ms |
| General command service | Last request nibble accepted; first response-valid must meet opcode class bound | 16, 256 or512 cycles per G1.03; exceeding it is SERVICE_TIMEOUT |
| RUN independent watchdog | Set elapsed=0 at RUN entry; increment on every subsequent clock regardless of waits/host; expiration at elapsed=2,000,000 before a completion on the same edge | **2,000,000 cycles**, nominal100 ms, about99.990001–100.010001 ms; **21 bits minimum** |
| I2C SCL-low wait | Begin when controller has released SCL and awaits synchronized high; end on recognized high; fault on the22,000th waiting edge, with timeout winning a simultaneous high | **22,000 cycles**, nominal1.1 ms, about1.099890–1.100110 ms |
| I2C bus acquisition | Begin when armed I2C workload checks bus idle; end only after synchronized SCL/SDA high and required bus-free interval; fault if still not acquired at22,000 edges | Same22,000 cycles |
| Short interval representation | G2 short-time operations must represent selected protocol delays/waits without wrapping or hidden stalls | At least16 bits; maximum raw value65,535 cycles; cannot represent the RUN limit |

G1.02's external assumptions are distinct from internal timeouts: per continuous **target** stretch ≤1 ms; cumulative target stretching ≤50 ms per transaction; acquisition interference ≤1 ms; relevant input synchronization/rise/decision latency must fit the remaining roughly100 µs timeout margin. A 22,000-cycle counter is not evidence that asynchronous input latency was budgeted correctly. The protocol timing worker owns exact input/filter/pad terms and wire waveform minima. UART RX source sends first valid start within10 ms of RUN/arm as defined in G1.02; host START reception alone is not source arm. G1.02's finite byte counts/gaps and the aggregate I2C bound must fit strictly below the shortest run-watchdog interval. Cases that exceed environmental bounds may time out rather than complete; they are outside the successful workload claim.

The 50 ms aggregate stretching limit is an environment/checker constraint; no separate50 ms hardware counter is required. The independent100 ms watchdog still contains malicious or stuck firmware/peers. G2 may implement wait timeout through generic bounded wait operations, independent counters, or another proved implementation; it may not stall all control in a way that hides STOP/watchdog. No candidate may silently truncate2,000,000 into a16-bit timer.

## 5. Fault/result behavior and recovery

Execution reasons are distinct from host response codes. Values below are fixed lifecycle result codes, not executable ISA opcodes:

| Reason | Trigger | Observable action and recovery |
|---|---|---|
| `0x00 NONE` | Reset/RECOVER/no terminal result | No active result |
| `0x01 COMPLETE` | Program legally ends after required protocol completion | DONE, valid image retained; RX prefix readable; ARM_DATA can rerun |
| `0x02 PEER_NACK` | I2C target address/data NACK handled by image | Image issues bounded legal STOP; DONE with NACK result, no automatic retry; preserve complete preceding RX bytes only; image retained |
| `0x03 HOST_STOP` | Physical/framed stop | STOPPED, all OEs released, image/arm invalid, RX prefix partial if RUN interrupted; RECOVER/reload |
| `0x10 RUN_TIMEOUT` |2,000,000-cycle watchdog | FAULT/release/invalidate; inspect partial data then RECOVER/reload; inspect peer before rerun |
| `0x11 WAIT_TIMEOUT` | Bound on SCL-high wait or other required bounded wait exceeded | FAULT/release/invalidate; bus recovery may be required |
| `0x12 BUS_BUSY` | No valid I2C idle/bus-free acquisition within22,000 cycles | FAULT/release/invalidate; do not issue START into busy/stuck bus |
| `0x13 ILLEGAL_EXECUTION` | Invalid operation encoding or invalid execution-state transition | Suppress offending side effects, FAULT/release/invalidate; fix/rebuild image or RTL before retry |
| `0x14 ADDRESS_BOUNDS` | Invalid PC/entry/fetch/operand access at execution | No access outside valid extent or candidate legal boundary; FAULT/release/invalidate |
| `0x15 PIN_POLICY` | Attempt to drive forbidden pin or drive high on OD bit | Suppress offending update, FAULT/release/invalidate |
| `0x16 TX_UNDERFLOW` | Program requests byte after initialized TX length consumed | No stale byte or fabricated zero transmitted; FAULT/release/invalidate |
| `0x17 RX_OVERFLOW` | Program attempts received-byte store beyond armed capacity or16 bytes | Do not overwrite valid prefix or wrap index; FAULT/release/invalidate |
| `0x18 UART_FRAMING` | Required stop-bit check fails | Discard that erroneous byte, retain only complete preceding bytes; FAULT/release/invalidate; no automatic resynchronization claim |
| `0x19 LOAD_INVALID` | CRC-valid, well-framed, state-permitted COMMIT: incomplete image/image-CRC/version/entry/policy failure | FAULT, no execute, buffers invalid; response gives specific host error; RECOVER/reload |
| `0x1A SERVICE_TIMEOUT` | Internal host command cannot meet bound | FAULT/release/invalidate; host alert; usable parser reports error, otherwise STOP/reset needed |

A detected execution fault clears image-valid and one-shot arm on the fault edge, freezes initialized RX prefix and consumed TX count, latches the first execution reason, and cancels any future pin actions. Further faults do not overwrite that first reason. Physical STOP/reset has higher priority and may replace/clear diagnostics as explicitly specified; a host wishing to preserve them first reads STATUS, if safe. Host may read complete prefix in FAULT/STOPPED; the `partial-RX` flag means the original workload did not complete, even if zero bytes were received. Reset/RECOVER/BEGIN/ARM_DATA discards prefix according to their command semantics; stale memory never grants validity.

Unexpected peer behavior in an unsupported environment is not a guarantee of immediate fault detection. Some violations manifest only as framing/data mismatch or watchdog expiry. Illegal opcodes/addresses/pin writes and bounded-buffer safety, however, are required before-side-effect checks. CRC integrity does not eliminate these runtime requirements. Correct arbitrary program semantics cannot be inferred just from a successful COMMIT.

Protocol normal completion must be explicit and safe: UART TX emits full final stop interval before release; UART RX validates and stores the final complete byte; SPI completes final clock and CS timing, deasserts CS before release; I2C emits valid STOP and satisfies the selected terminal/bus-free timing before release. NACK handling has to follow the G1.02 waveform; a NACK is not permission to skip STOP. If the image fails to finish safely before a fault/watchdog, emergency release takes precedence and no complete waveform is claimed.

## 6. Supervised I2C recovery, no unsafe high

This is a **board/host recovery procedure**, not a new automatic ASIC protocol capability or universal rescue guarantee:

1. Abort the ASIC and confirm STOPPED/FAULT with its SCL/SDA OEs released. Isolate any other controller; verify a single recovery owner. If the ASIC clock is absent, assert reset/selection isolation instead of assuming STOP was sampled.
2. Inspect actual bus levels with a compatible external supervisor. If **SCL stays low**, do not try to force it high or compete with the device. NXP UM10204 §3.1.16 prefers hardware reset of the affected devices or power cycle if reset is unavailable. This board action requires appropriate system permission because it may affect other devices.
3. If SCL can rise but **SDA is stuck low**, the supervisor may supply up to **nine** clock pulses, driving SCL low and then releasing it. Each observed high must satisfy the selected bus timing; while waiting for release use the same bounded1.1 ms recovery wait, and abort to device reset/power-cycle if SCL cannot rise. Never use a push-pull high on SCL or SDA. Stop early only when the bus is demonstrably free; otherwise complete nine clocks as the source recommends.
4. If SDA still fails to release, reset or power-cycle the affected devices. Do not loop clock pulses forever. Where needed and possible, supervisor generates a valid STOP using low/release transitions, then verifies both lines high for the selected bus-free interval. Receiving a high sample alone is not proof the prior transaction had no side effects.
5. Reinitialize peripheral state, reset/RECOVER and reload/arm the ASIC before another transaction. External data writes already accepted by a device are not rolled back by resetting this emulator.

These actions need external controllable reset/power or a separate compatible open-drain recovery supervisor. Those components are disclosed if a demonstration relies on recovery. If unavailable, report a stuck-bus fault and require manual service; do not claim self-recovery. The normal baseline fixture need not silently include extra ASIC pins for remote device reset.

## 7. Required future evidence and limits

State/transition tests must cover reset and STOP during every nibble, BEGIN/write/COMMIT, pending START response, every protocol phase, normal completion and coincident fault/stop. Exercise zero/max lengths, invalid order/duplicate/range/entry/version/CRC; RUN payload-write rejection; command service timeout; response/partial-frame timeout; stalled clock; reset release phasing; ena loss/reselection; first/last initialized RX bytes; empty/full bounds; UART framing; I2C NACK/stretch/busy/recovery. Boundary tests must check exact22,000/65,536/2,000,000 expiration edges and timeout priority, not nominal milliseconds only.

Formal obligations, with assumptions and proof bounds recorded: no RUN without committed image and consumed explicit arm; no executable/readable memory beyond initialized extents; OEs masked in every non-RUN state; open-drain never-high; invalid access/policy suppressed before side effects; stable response under backpressure; RUN data immutability; STOP and watchdog not blocked by core waits; no wraparound bypass; reset clears all validity; image validity cannot survive required reselection reset. Bounded checks are not unbounded proof. D05 requires independent waveform monitors and fault injection, not only implementation-matching models.

Unknowns retained honestly: final candidate memory/control implementation, architecture encoding/entry checker, actual pad/reset propagation/electrical levels, physical timing closure, metastability parameters and board characterization. None permits unspecified host states or changed watchdog arithmetic. These values must be qualified later or the published operating claim narrowed under D07 change control. No RTL/config/tests/Notion/git were changed by this report; all fixed new constants are specification choices for review. ChipSim source+waveform review later aids debugging but supplies neither authority nor hardware verification by itself.
