# G2.01 — Logic table v0.1 for owner review

Progress note — November9,2026: G2.01 is complete within its agreed finite scope;
see [current project progress](project-progress.md) and the
[completion report](../evidence/G2/g201-completion-2026-11-09/completion-report.md).
This earlier operations draft remains unapproved as a hardware truth table;
its historical progress wording does not describe the current task status.

> **Owner clarification — 2026-10-27:** this is a behavioral/operations
> reference, not the requested hardware truth/next-state table. The owner
> confirmed current stored state + connected control/data inputs -> next stored
> state. No review of this operations draft approves hardware logic. The first
> one-bit proposal is [g2-hardware-state-01.md](g2-hardware-state-01.md).

Status: DRAFT, 2026-10-27. **Logic table first**, as the owner directed. Review
this before deriving the block/connection diagram, selecting resources or
extending RTL. Notion Theses and G2.01 remain authoritative. G2.01 is In progress;
this document is not an acceptance pass or approved architecture.

## 1. Scope and how to read the table

This first table describes **conditions → actions → next state → timing** for
fixed generic hardware to support the approved workloads. It is not a loaded
binary control table, selected ISA, or claim that the existing toy can execute
these rows. Phase names below are explanatory program states, not separate
hardwired UART/SPI/I2C engines. One row is not necessarily one instruction or
one physical clock: fetch, dispatch, observation, memory and output paths still
need explicit implementation schedules after review.

Two levels keep behavior and proposed hardware separate:

- Section 3: elementary state changes to investigate as generic controls.
- Sections 4–7: required combinations and ordering from the G1 contracts.

**Unchanged baseline:** one active protocol; UART TX and RX are separate cases,
not simultaneous. SPI must exchange both directions concurrently. Transfers
are finite 1–16 data bytes; combined I2C write+read total is at most 16, with
both phases nonempty. Clock context is 20 MHz ±100 ppm (nominal 50 ns/tick), not
a measured capability. Program 128/256-byte exploration and TX16/RX16 remain
provisional comparison targets under G1 approval, not new hardware allocations.
No demo row count, timer width, two-cycle output delay or ROM is inherited.

Sources, read with [G1 approval](g1-approval.md):

| Key | Existing contract |
| --- | --- |
| W3 | [workloads.md §3](workloads.md#3-shared-finite-resources-clocks-and-safety): scope/clock/safety |
| U | workloads.md §4: UART format, sample/error/completion bounds |
| S | workloads.md §5: SPI peer, four modes, first bit, timing/return capture |
| I | workloads.md §6: I2C transactions, electrical/timing/observation limits |
| H | [interfaces.md §§3–6](interfaces.md): host frames, commands, run entry, bounded service |
| R | [reset-recovery.md §§2–5](reset-recovery.md): lifecycle, priorities, timers/results |

These are existing project contracts, not new source research or fresh physical
qualification. Detailed source-backed and fixture conditions remain in them.

## 2. State and timing notation — proposed description, not allocated registers

| Symbol/role | Meaning |
| --- | --- |
| `O`, `E` | Stored protocol output value and output-enable intent; `E=0` releases, not drives high. Actual pads have separate delays/external pulls. |
| `X`, `valid(X)`, `origin(X)` | Observed input snapshot, its validity and possible source-time interval. No raw-input/first-stage bypass or exact event timestamp is assumed. Metadata may be analysis-only, not necessarily stored silicon bits. |
| `T`, `B`, `i`, `n` | Current transmit data, partial receive assembly, bit position and finite remaining count. These are logical data roles, not distinct mandated registers. |
| `phase`, `condition` | Program progress and a predicate derived from available pre-edge values. Encoding and branch path are open. |
| `due`, `deadline`, `elapsed` | Explicit timing reference/target, bounded wait/run progress. Timer sharing, widths and implementation are not selected. |
| `request`, `response`, `valid lengths` | Storage transfer and initialized/complete-byte ownership. Ports, queues and latency are open. |

For a hardware edge `k`, all guards/right-hand sides use **old state**. Accepted
next-state writes commit together; other state holds. `B_next` is an expression,
not a register that another action can read as newly stored on that same edge.
If a store needs a just-computed value, a real combinational source/port must be
proposed and costed, or a later explicit transfer scheduled; no bypass is free.
Input validity means validity under the stated environment/path assumptions,
not that a two-state simulation detects metastability or arbitrary interference.

The table names **required observable effects**. Later map each to issue edge,
implemented path and effect interval. For known latency L, issue at target−L
only when data and causal conditions already exist and fetch/resources fit.
For input-dependent actions, the full observation→decision→dispatch→output
path must fit; an unseen input cannot be compensated in advance. Use full
minimum/maximum windows, shared-path correlations and clock bounds. A maximum
observation delay is not an exact delay to subtract from a minimum pulse.

Conditions that do not release a bounded wait explicitly retain that phase;
time and independent safety still advance. Unknown capture/deadline feasibility
means **not established**, not permission to wait longer, split simultaneous
actions or silently change a clock waveform.

## 3. Elementary logic table — proposed generic transitions

Actions here are required transition descriptions, **not yet supported controls**.
The review must decide their actual sources, destinations, connections and
simultaneity before declaring any row executable.

| ID | Old state / condition | Required action and next-state rule | Timing / combination rule |
| --- | --- | --- | --- |
| G0 | No enabled normal action | Hold data, output and program phase | Observation and required independent safety continue; not a stopped clock. |
| G1 | Explicit legal pin update and policy permits it | Update selected `O`/`E`; unselected pins hold | Value and OE relationship must be unambiguous. For OD pins, only low (`O=0,E=1`) or release (`O=0,E=0`); never drive high. |
| G2 | Scheduled input capture; `X` meets the required source-time window | Latch selected old observed bit(s), or use them in the explicitly defined receive-assembly expression | Sampling a stale `X` is not sampling the current pad. No guaranteed capture until observation path/window is mapped. |
| G3 | Next transmit bit is available | Select bit from old `T`; update output intent and advance data/bit position as specified | LSB-first and MSB-first uses must be supported by explicit paths or explicit data preparation; no invented free bidirectional shifter. |
| G4 | Valid receive bit and room in partial byte | `B_next = append(old(B), old(X.bit), bit_order)`; advance bit count | Define bit placement. A same-edge consumer sees old `B`, unless an actual next-value source is separately provided. |
| G5 | A byte is complete, protocol validation passed, store bounds valid | Transfer complete byte to RX ownership; advance committed RX count only when the bounded store is accepted/completed under its defined contract | Partial bytes never become valid host results. No overwrite, wrap or implicit zero fill; preserve the complete prefix on abort. |
| G6 | TX byte needed; initialized range permits it | Explicit bounded storage request/response/use, then data becomes available as `T` | No zero-latency lookup, extra port or host streaming assumed. Fetch/data bandwidth and response holding/consume semantics remain open. |
| G7 | Old predicate/data/count supports an explicit branch | Select next phase/target and any declared count update | Predicate connections and decision/fetch latency must be specified. `old(count)==1` can select last item while decrementing; never test a newly stored count implicitly. |
| G8 | Explicit timer/event wait entered | Record its reference; hold until its declared condition/time and guards permit release | Entry/release/expiry edges must be defined. Do not shift an absolute deadline, reset a timeout through program progress, or emit catch-up actions. |
| G9 | Multiple declared writes/capture/shift/count actions | Commit only the allowed combination with all old-state dependencies explicit | Required SPI combinations are below. Conflicting same-destination writes are rejected, not resolved by source-code order or split invisibly. Total outstanding occupancy also matters. |
| G10 | Address/opcode/pin/count/deadline violation is detected | Suppress forbidden side effects; request lifecycle fault under R priority | Static checks do not replace runtime safety. Invalid/uninitialized reads must not become data. |

`append` describes bit placement, not an approved circuit. G2–G7 are obligations
for the later capability specification, not a promise of same-edge arbitrary
routing or compound operations. Table read/fetch/decode/loading themselves also
have cost and finite bandwidth; the behavior rows do not provide them for free.

## 4. SPI logic table — four modes, one full-duplex instance

Let leading edge mean SCLK leaves CPOL; trailing returns to CPOL. Data advances
on the **change** edge, never the sample edge. `T.bit` is the old selected TX
bit. Source S §§5.1–5.3; terminal safety also R §5.

| Mode | CPOL | CPHA | Required sample edge | Required change edge |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | Leading rising | Trailing falling |
| 1 | 0 | 1 | Trailing falling | Leading rising |
| 2 | 1 | 0 | Leading falling | Trailing rising |
| 3 | 1 | 1 | Trailing rising | Leading falling |

| ID / phase | Condition | Required actions | Next phase | Timing / simultaneous effects |
| --- | --- | --- | --- | --- |
| S0 / prepare | RUN, configured mode/count, fixture ready before RUN | Establish SCLK=CPOL, CSn inactive; ensure first TX byte is available and RX space exists | select | Pad/OE setup and storage latency must be scheduled; out-of-band fixture readiness is not a new runtime ready pin. |
| S1 / select | Safe idle established | Assert CSn; for CPHA=0 present first MOSI bit before first sample | S3 sample (CPHA=0), or S2 launch (CPHA=1) | CS lead 500–600 ns. CPHA=0 first bit must meet setup, not appear one half-cycle late. |
| S2 / change edge | Ordinary data-launch edge due within current byte; next bit available | Change SCLK in the mode's direction; present next MOSI bit and advance TX position | sample edge | Clock/output-bit control is a required coordinated combination; actual paths/skew must meet setup and hold. CPHA=1 first leading edge launches bit 7. |
| S3 / sample edge | Mode's sample edge due; return bit's source-time validity established | Produce sample SCLK edge; capture corresponding MISO bit into receive assembly and advance receive position | S2 if more bits; S3R after eighth CPHA=0 sample; S4 after eighth CPHA=1 sample | Required logical clock/capture/bit-count coordination. The ASIC's internal capture edge need not equal the pad SCLK edge; map the real path and valid window explicitly. No later stale read may be relabeled as this bit. |
| S3R / final return | CPHA=0; eighth leading sample complete; scheduled trailing edge due | Return SCLK to CPOL; retain MOSI through required hold; do not require/consume/launch a next TX bit or capture a ninth bit | S4 byte finish | Complete the eighth full clock using the existing half-cycle/hold rules; CS lag starts from this actual final clock edge. |
| S4 / byte finish | Eight bits captured and required final trailing edge/hold complete | Complete byte assembly; commit RX through explicit storage transfer; make next TX byte available if more | byte gap or deselect | CPHA=0 still needs its eighth trailing return-to-idle edge after final sample; CPHA=1 final trailing edge samples. Do not lose final RX bit or shift next byte early. |
| S5 / byte gap | More bytes; current SCLK=CPOL, CSn remains low | Hold clock idle during explicit gap; complete bounded storage/data preparation | next byte's first edge | Additional 10–11 µs gap; no arbitrary gap within a byte. For CPHA=0 next first bit must be ready before its leading sample. |
| S6 / deselect | Last byte, full eighth clock complete | Hold CSn low after last clock, then deassert CSn | terminal | CS lag 500–600 ns; transaction complete/fault bound 0.35 ms from CS assertion; release only after correct terminal waveform. CS-high 2–3 µs gap before another transaction. |

All SCLK half-cycles must be 450–550 ns, mean intra-byte clock 1 MHz ±0.5%;
MOSI setup/hold are each at least 100 ns. A return path must fit the shortest
450 ns half-cycle: 65 ns peer + 100 ns external + 150 ns observation allocation
+ scheduled capture/action + 25 ns guard. This leaves at most two whole 20 MHz
cycles for the allocated critical action at the slow clock corner, **not** a
selected two-cycle instruction or observation implementation. CPHA=0 first MISO
uses the CS-access validity case, not a fictitious preceding change edge.

SPI target absence is not inherently detectable: returned ones are data, not a
universal NACK. No automatic retry/recovery; an aborted fixture needs the
source contract's reinitialization before another run.

## 5. I2C logic table — Standard and Fast, write/read/combined

Only `LOW` or `RELEASE` may be requested on SCL/SDA. A released line is not
necessarily high. All bus-state conditions below refer to **valid observed
lines**, subject to source-time and conditioning bounds. Source I §§6.1–6.5.

The common bit-clock subtable avoids hiding a blind fixed-delay clock loop:

| ID / phase | Condition | Required actions | Next phase | Timing / simultaneous effects |
| --- | --- | --- | --- | --- |
| I0 / acquire | RUN entry; SCL/SDA released | Observe both lines; require continuously free bus interval before START | START or continue bounded acquisition | Bus must become free within external 1 ms envelope; acquisition timeout 22,000 ticks. A low/invalid observation does not establish free bus. |
| I1 / START | Bus free acquired (or repeated-START setup complete) | While SCL actually high, pull SDA low; retain through START hold | lower SCL / next bit | No START into busy bus. Repeated START has its own setup; STOP never appears between combined phases. |
| I2 / low establish | Next bit/ACK cycle begins or START hold elapsed | Pull SCL low and establish falling-edge ordering | low data/capture setup | Before SDA changes, prove SCL crossed below its required threshold, via qualified observation or characterized guard; a low command alone is insufficient. |
| I3 / low data/setup | SCL low established | For outgoing bit/ACK: set SDA LOW/RELEASE. For incoming bit/ACK: RELEASE SDA | release SCL when low/setup constraints permit | Controller-generated data/ACK must meet both tVD maximum and setup minimum. The tVD origin is physical SCL fall, not its later observation. No hidden branch/storage delay outside that response budget. |
| I4 / release SCL | Required low interval and data setup established | RELEASE SCL; begin explicit bounded high wait | wait actual high | A release does not start wire-high accounting. Timeout is tied to this release/wait, not reset on each polling iteration. |
| I5 / wait actual high | Observed SCL remains low or observation not valid | Keep SCL released and SDA stable; continue observation | hold, recognized-high, or timeout fault | Support legal added stretch ≤1 ms; timeout at 22,000th waiting edge wins simultaneous high. Input/filter/decision delay is part of the path. |
| I6 / recognized-high / capture | Actual high has become observable with bounded source-time interval | For receiving: capture SDA bit/ACK at a valid point. For sending: retain SDA. Establish bounded high-time reference | high hold | Capture, phase decision and timing-reference handling must have explicit connections/latencies. Delayed observation is not exact knowledge of threshold-crossing time. |
| I7 / high hold | Required full high-time/window and period constraints satisfied | Keep SDA stable; after valid high phase, pull SCL low for next bit | I2 or byte boundary | Both minimum high time and no-stretch maximum period must hold across min/max observation/output/clock corners. Never simply subtract the max observation delay. |

Byte/transaction control uses that bit-clock behavior explicitly. Every ninth
ACK/NACK clock must finish its high phase and return to low before the next
SDA-role change; an early available ACK decision does not permit truncating the
clock or changing SDA while SCL is high.

| ID / phase | Condition | Required actions | Next phase | Timing / result rule |
| --- | --- | --- | --- | --- |
| I8 / address or TX byte | Finite byte available | Send eight bits MSB-first using I2–I7; release SDA for ninth ACK clock | target ACK decision | Form 7-bit address + R/W; selected address range 0x08–0x77. Write data comes from initialized TX storage. |
| I9 / target ACK decision | Ninth-clock SDA observation valid | Low=ACK: continue explicit transaction phase; high=NACK: select bounded legal STOP | next TX/RX byte, repeated START, or STOP | PEER_NACK is normal DONE only after successful legal STOP, with image retained; no automatic retry. A stuck STOP becomes fault. |
| I10 / RX byte | Read phase, target owns SDA | RELEASE SDA; capture eight MSB-first bits using I2–I7; assemble full byte | controller ACK/NACK | Complete-byte storage requires explicit acceptance; no partial-byte exposure. |
| I11 / controller ACK/NACK | Eight bits captured; old remaining read count known | For more bytes pull SDA LOW for ninth clock; for last byte RELEASE SDA (NACK); finish ninth clock | next RX byte or STOP | Decide last from available old count; do not ACK the final byte. Maintain bit setup/hold and low-edge ordering. |
| I12 / repeated START | Combined write phase completed/ACKed; read phase pending | With SCL low RELEASE SDA and establish actual SDA high; release/observe SCL with bounded wait; hold repeated-START setup, then SDA LOW | START hold, then address+R | No intervening STOP. Do not release SDA while SCL high accidentally. Both phase lengths ≥1; total payload ≤16. |
| I13 / STOP | Normal end or peer NACK | While SCL confirmed low set SDA LOW; release/observe SCL through bounded wait; meet STOP setup; RELEASE SDA and verify qualified bus-free timing | terminal or bus fault | STOP is SDA rising while SCL high, not merely both OEs becoming zero. Finish selected terminal/free timing before DONE. |

### I2C timing obligations carried into the logic table

No cycle counts/dividers or physical filtering implementation are selected.
The following are **existing** project pin requirements, in addition to the
normative source limits and stretched-data footnotes in workloads.md. Rise/fall, setup, tVD, thresholds and
all full-period constraints apply together, not independently chosen minima.

| Constraint | Standard | Fast |
| --- | --- | --- |
| No-stretch wire rate | 95–100 kHz | 380–400 kHz |
| Low minimum | 4.9 µs | 1.4 µs |
| High / START hold / STOP setup minimum | 4.2 µs | 0.75 µs |
| Repeated START setup minimum | 4.9 µs | 0.75 µs |
| Bus-free minimum | 4.9 µs | 1.5 µs |
| Data setup minimum | 300 ns | 200 ns |
| Data/ACK valid maximum (applicable non-stretched case) | 3.0 µs | 0.80 µs |

Conditional path allocations remain observation ≤250 ns, output-to-threshold-start
≤100 ns, SDA transition ≤200 ns, with all fixture/pad conditions from G1. Four
critical compute cycles give 750.020 ns in the illustrated Fast response path;
that is a budget, not a supported operation latency. A design that cannot meet
it must report failure/open capability, not defer data until another clock.

Fast-mode ≤50 ns spike suppression and analog threshold/hysteresis obligations
need qualified conditioning and timing evidence; two-flop synchronization alone
is not proof. Per-event stretch ≤1 ms and aggregate ≤50 ms are environment
limits, not a mandate for a separate aggregate-stretch timer. Normal completion
must fit G1's special/control overhead and the independent RUN watchdog.

Existing electrical/source constraints remain applicable, including SPI edge
transition time ≤50 ns and peer deselect-to-high-impedance allowance 40 ns;
I2C selected rise 20–200 ns/fall 15–150 ns, qualified fixture loading and source
thresholds. These are not demonstrated chip characteristics. The tables do not
waive omitted details of the linked contracts or double-count a full measured
period's rise/fall costs.

## 6. UART logic table — TX and RX separately

Source U §§4.1–4.3. Required format: 115200 baud, 8N1, idle high, LSB first;
finite adjacent frames, no extra inter-frame gaps in the selected workload.
No simultaneous UART TX/RX requirement is introduced.

| ID / phase | Condition | Required actions | Next phase | Timing / simultaneous effects |
| --- | --- | --- | --- | --- |
| U0 / TX prepare | RUN, finite initialized TX byte available | Establish safe idle-high TX; ensure first byte available before first start | TX start | Pin value/OE path and storage delivery must be explicit. Source contract does not supply free fetch/prefetch. |
| U1 / TX start | Explicit frame start due | Drive TX low | TX data 0 | Hold full start bit; use declared bit-edge schedule, not rounded nominal period. |
| U2 / TX data | Next bit boundary due | Present old selected data bit LSB-first; advance bit position | next data bit or TX stop | Maintain required bit duration. Next byte must be ready without a hidden inter-frame gap. |
| U3 / TX stop | Eight data-bit intervals complete | Drive TX high for full stop interval | next TX start or terminal | Start next frame immediately after stop if more; last full stop precedes output release/DONE. Complete by 1.5 ms after first start. |
| U4 / RX start search | RUN entry, required prior idle-high premise; valid observed candidate falling/low start | Record bounded candidate start reference | RX start validation | First external start ≤10 ms; first-start observation deadline 202,000 ticks. No future-input prediction. |
| U5 / RX start validation | Candidate start, explicit validation sample(s) due | Confirm start under chosen phase/noise method; on false start create no byte | RX bit 0, or reviewed false-start disposition within original deadlines | Validation/filter method still open; cannot reset the run deadline indefinitely on false pulses. |
| U6 / RX data | Data sample window due and source-time validity established | Capture observed RX bit; update partial byte LSB-first and bit count | next sample or RX stop | Start uncertainty ≤T/16 and sample residual ≤0.04T allocations plus peer drift/jitter/front-end bounds must all hold; no unqualified oversampling/majority circuit is assumed. |
| U7 / RX stop | Stop validation sample(s) due | High: validate complete byte for bounded RX store. Low: discard current byte and fault | next start search, terminal, or FAULT | Do not commit a byte before stop validation. Framing fault keeps only complete preceding prefix, marked partial; no automatic resynchronization. |
| U8 / RX next/terminal | Accepted complete byte; finite count checked | If more, accept next adjacent frame without losing start; else finish | RX start search or terminal | Last stop/store complete before successful finish. Complete-or-fault within 12 ms of RUN entry, including missing later frames/break. |

Local TX/sample nominal rate must stay 115200 ±0.5%, peer ±1.5%, with the source
contract's bounded phase jitter and front-end envelope. At the context clock,
a nominal bit is 173.611… ticks; **no integer rounding or alternating-cycle
schedule is adopted here**. Propose an explicit schedule and check all sample
windows later; average rate alone is insufficient.

## 7. Common lifecycle, loading, results and safety logic

These rows carry existing H/R behavior; they do not select a host RTL, parser,
CRC datapath or storage technology. Host service and memory sharing must be
counted and must not steal critical protocol execution cycles during RUN.

| ID / old state | Condition | Required actions | Next state | Timing / priority |
| --- | --- | --- | --- | --- |
| C0 / any | Reset asserted or platform deselected | Immediately mask protocol OE and host handshakes; invalidate session and pending work; reset validity/lengths, not necessarily RAM bits | RESET/UNSELECTED | Asynchronous safety assertion must not wait for clock. R §2 release/selection sequence applies; no clock-loss watchdog claim. |
| C1 / reset release | Clock running, reset/selection requirements met | Keep released through reset synchronization; establish EMPTY, clean parser and no valid image/data | EMPTY | R §2 requires request-ready after third rising edge; minimum reset assertion 200 ns and four edges. No retained-session resume on reselection. |
| C2 / any selected state | Physical STOP sampled high | Cancel execution/load/pending START/parser/response; release outputs; invalidate image/arm; retain complete RX prefix, partial if interrupted | STOPPED | Highest synchronous priority; no normal transfer/byte commit on same edge. Held STOP stays effective; it is not a legal protocol-ending waveform. |
| C3 / allowed off-run state | CRC-valid, state-permitted BEGIN/ordered WRITE | Invalidate old image; accept declared bounded load, then atomic ordered blocks | LOAD | Check ranges before access. Rejected host traffic cannot mutate data/pins; no wrap or uninitialized execution. |
| C4 / LOAD | State-permitted, correctly framed COMMIT | Validate declared completeness, image CRC, version/entry/policy; publish executable validity only on success | READY, or FAULT on semantic failure | Malformed transport is rejection, not semantic COMMIT. No architecture/encoding or validation implementation is selected here. |
| C5 / READY or DONE | Valid ARM_DATA | Initialize finite TX, clear RX/counts/old results, set one-shot arm | READY armed | Explicitly discards prior RX; counts 0–16 allowed by host, selected protocols still require their own nonzero lengths. |
| C6 / READY armed | Valid START with all guards | Hold all OEs off; prepare START-OK response | START_PENDING | No execution on request acceptance. |
| C7 / START_PENDING | Final success-response nibble accepted, all guards still hold | Consume arm, establish RUN epoch and independent elapsed=0; apply validated initial pin policy/values | RUN | STOP/reset/new fault wins. Host no-progress timeout does not also fire when an otherwise permitted nibble transfers on that edge. |
| C8 / START_PENDING or partial host operation | Host no-progress/service bound expires as specified | Cancel/contain pending host work; pending START cannot run or enable outputs; apply H/R recovery | STOPPED for pending-START response timeout; other exact H/R disposition | No-progress limit 65,536 ticks; service bounds 16/256/512 ticks by command class. Not a generic instruction latency or RUN timer. |
| C9 / selected state | Applicable new execution fault: illegal operation/access/pin action, overflow/underflow, bounded-wait, RUN watchdog or service expiry | Suppress forbidden/current-edge normal effects and byte commit; cancel pending actions, release, invalidate image/arm; freeze prior complete RX prefix and reason | FAULT | Independent watchdog 2,000,000 ticks; timeout beats same-edge completion. Same-edge multiple faults choose lowest numeric R reason; later faults do not replace first. |
| C10 / usable link | CRC-valid framed STOP | Release/invalidate; return normal response | STOPPED unless higher-priority new fault retains FAULT | Physical STOP differs by cancelling parser/response entirely. New fault + framed STOP retains fault reason though STOP response is OK. |
| C11 / RUN | Explicit legal terminal phase finished; final byte/store and protocol waveform complete; no higher-priority event | Freeze complete results and TX count; release all protocol OEs; retain image, consume arm | DONE | UART final full stop, SPI clock/CS timing, I2C legal STOP/terminal timing precede success. PEER_NACK follows legal STOP and returns DONE reason PEER_NACK. |
| C12 / selected state | DISCOVER/STATUS or rejected request | Produce coherent capabilities/status/rejection without changing legal execution | Same or already-decided higher-priority state | Only DISCOVER/STATUS/framed STOP allowed during RUN. Snapshot reflects post-priority lifecycle consistently; bounded service must not stall engine. |
| C13 / DONE, STOPPED, FAULT | Valid READ_RX initialized range | Return complete-byte prefix only; nondestructive | Same | No RUN reads, partial-byte or uninitialized-tail exposure. |
| C14 / permitted off-run state, not START_PENDING | RECOVER | Release; clear validity, arm, lengths, results, reasons and parser state without requiring RAM erase | EMPTY | Deliberately discards unread prefix. FAULT requires recovery/reset before new BEGIN; STOPPED also permits new BEGIN per R. |

Existing edge priority (R §3): async reset/deselect → physical STOP → **new**
execution fault/watchdog → framed STOP → successful completion → other host
bookkeeping/dispatch → ordinary execution. A latched FAULT does not block
STATUS/READ_RX/RECOVER. Illegal same-edge operation + byte completion must not
publish that byte. Pending stored/output effects need explicit cancellation;
a program-controlled wait cannot suspend safety. Detailed host integrity,
sticky-error, timeout/recovery and electrical contracts remain in H/R; this
is not a replacement wire-protocol specification.

## 8. Required combinations and unresolved implementation choices

| Combination / dependency | Why it must be represented | Still to decide after logic review |
| --- | --- | --- |
| Pin value + OE | Drive/release safely; OD never high | Actual per-pin controls/masks, update skew and physical release path |
| SPI clock transition + receive capture + bit-count progress | Full duplex and correct sample-edge association | Internal capture point/path, simultaneous control delivery and independent input validity proof |
| SPI change edge + outgoing-bit update | Correct CPHA/mode operation | Selection/shift connections and skew; CPHA0 preload and final trailing edge |
| Capture + partial-byte assembly + later committed store | Correct final bit and complete results | Byte-expression sources, actual memory transfer/acceptance, no same-edge old/new confusion |
| Input observation → predicate → bounded timing/output action | I2C high/stretch, ACK and UART start | Predicate connectivity, min/max observation and decision/fetch/dispatch delays |
| Data fetch + execution/timing + status service | Keep finite wire schedules without host help | Ports, buffering, contention and finite instruction/control bandwidth; no free overlap |
| Terminal/fault decision + any pending action | No stale action after abort; correct result prefix | Commit point, cancellation paths and storage/output completion semantics |
| Safety + every normal combination | G1 protection cannot be programmed away | Independent clocked watchdog and qualified async reset/selection isolation |

**Specific open points, not hidden assumptions:** actual input-conditioning and
min/max event-age bounds; SPI capture linkage; UART start-validation/sample
method and explicit nonintegral-bit schedule; I2C final SDA-high recognition/
bounded stuck-SDA handling and exact terminal bus-free accounting; control-table
fetch/decode/branch timing; memory request/response/commit rules; legal compound
controls; actual timer/storage widths and sharing; physical pin/path qualification.
UART-specific deadline-edge inclusivity/reason codes, false-start disposition,
TX first-start schedule/consumption point, completion-edge host-command eligibility
and final RX-store versus terminal-priority semantics also need explicit review.
Existing watchdog/I2C timeout and host-progress priority rules are not generalized
to invent these missing decisions.
They prevent declaring an executable whole-program mapping or timing pass now.
No separate physical block is mandated for each role and no arbitrary routing
matrix is assumed. No held-out protocol is selected.

## 9. Review and evidence status

**Owner review requested:** does this state/condition/action table reflect the
intended control behavior? Start with SPI S2/S3 (drive/capture coordination),
then I2C I4–I7 (release/observe/react). Review row meaning and missing operations
before selecting how hardware implements them.

After table review, derive concrete implemented sources/destinations, legal
simultaneous controls and cycle-by-cycle paths; then propose widths/counts,
block/connection diagram and whole-system costs for review. Unsupported
combinations must be reported/rejected; no hidden splitting/reordering/waits,
rounding, bypass or weakened protocol timing. Continue HDL-first SystemVerilog
only after the relevant capability/interface decisions.

Evidence for this version is **document/source review only**. Separate AI workers
extracted bus and UART/lifecycle obligations; the parent checked their reports
against this table and the source contracts. This is not independent human
approval, executable assertions, formal correspondence, synthesis or physical
qualification. No simulation, compiler, protocol checker or RTL edit was made
for this table. Preservation/content checks are recorded separately, not counted
as protocol tests. Exact sources, reports, disposition and document checks:
`evidence/G2/g201-logic-table-2026-10-27/`.
