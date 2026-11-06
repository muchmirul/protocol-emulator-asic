# G2.01 connected-path proposal — review draft

Status: proposed shared semantic boundary, not an approved architecture or executable model. No new resource count, operation encoding, latency or reset circuit is selected. Read with live `notion-start.json` and approved G1. Source inputs: completed protocol-similarity report and local workload/interface/reset contracts. The three candidate families will differ in how finite control and data resources realize these paths, not in their requirements.

## Required connected paths

| Path | Required connected sources → destination | Update and observation obligation |
| --- | --- | --- |
| Loaded control delivery | validated image storage + execution address → fetched/held control → decoders/enables/selectors | Declare physical read ports, response validity, fetch latency and supported issue concurrency; an unavailable row cannot execute. |
| Payload to pin | initialized TX storage → selected payload state/bit → output-value/OE next-state → policy gate → output pins | Every selection is an implemented path. Track byte consumption and bit source lifetime; no array access is free. |
| Pin to result | actual external pin → input conditioning/observation → selected capture source → receive accumulation → complete-byte RX write | Capture old observed values at the declared edge. Publish only completed valid bytes; reject overflow before mutation. UART bad stop cannot publish its byte. Preserve the final accepted RX byte when normal completion occurs; STOP/fault must suppress forbidden same-edge publication. |
| Pin to control | observed input + prior observation/history + loaded condition → branch/wait decision → execution next-state | Required for UART start phase, I2C actual-line wait and ACK/NACK. Unknown external arrival cannot be scheduled in advance. |
| Timing to action | finite time/deadline state + loaded target/condition → due/expiry logic → accepted action | Explicit issue-to-pin effect and observation age. RUN watchdog and I2C wait expiry win their documented same-edge ties; permitted host nibble progress wins host no-progress expiry. Define other deadline priorities explicitly. No hidden rounding, waits, bypass or duplicated compensation. |
| Host to image/data | accepted synchronous nibbles → complete CRC-valid frame → validated metadata/staged payload → ordered writes → image validity/arm | No speculative command mutation. START enters RUN on accepted final OK-response nibble. First response service bounds are 16/256/512 cycles for the documented command classes; permitted host progress wins the 65,536-edge no-progress expiry tie. Model the real host-control costs even before full G3 realization. |
| Lifecycle to safety | reset/selection, STOP, watchdog, guards → validity/lifecycle next-state and output masking | Asynchronous assertion/isolation is distinct from synchronous priority. Outside RUN both protocol OE and internal output value are zero. No run, stalled fetch or blocked host may disable safety. Reset-release circuit remains subject to owner review. |
| State to host response | post-priority coherent status snapshot or initialized immutable RX prefix → response staging → held nibble output | RUN status cannot steal timing-critical storage service. Backpressure holds response data; host timeout and service deadlines remain separate from RUN watchdog. |

## One composed clock-step contract

For an explicitly supported clock edge, let S be all stored state (including validity, counters, histories, held control, pending memory transactions and relevant memory), and I be sampled interface inputs. Derived connected wires are W=G(S,I), not additional writable state. All synchronous guards and candidate next values are functions of that same S and I. Explicit priority selects accepted writes; those writes commit atomically to S'. Rejected/suppressed writes do not partially publish data or pin effects. Other state holds by an explicit rule.

There is no bypass from one newly written register into another register's same-edge RHS unless a distinct combinational source path is explicitly modeled. Two writes to a single finite port need a declared arbitration/priority or rejection; notation cannot invent a second port. A memory's acceptance edge, read response edge, collision behavior and consuming edge must be specified separately.

Reset and selection isolation have explicit asynchronous events and output rules. A binary single-clock tool cannot qualify metastability, analog thresholds, resolved open-drain voltage or reset release by silently folding them into clock ticks. The external bus model resolves drive-low/release into actual SCL/SDA independently of controller intent.

## First bounded review target: payload / pin / capture composition

Review the TX source-to-output path and observed-pin-to-RX path together, with explicit control delivery. SPI requires concurrent transfer over each byte; it does not prove that every action must occur on the same edge or require separate shifters. Any resource-sharing proposal must show when each old TX/RX bit is still needed, which state overwrites are legal, and whether physical memory/selector bandwidth meets that schedule. This target is a proposal to review, not authorization to implement a particular storage topology.

CPHA0 must include the final trailing clock return without a ninth capture or new TX consumption. Generic output selection and input observation must cover all eight pins; baseline aliases do not become fixed peripheral routing. UART then exercises input-relative phase and complete-frame publication; I2C exercises actual-line feedback, low/release ownership, conditional ACK and repeated START. These are mappings of one candidate network, not separate hardwired protocol dispatch modes. The same safety/host model applies to all.

## Immediate timing obligations (not measured capability)

- SPI: the existing 450ns shortest half-cycle budget leaves 110ns after 65ns peer valid, 100ns external allowance, 150ns conditioning and 25ns guard. Two slow-clock cycles consume about100.010ns. Observation and capture must belong to the correct data-valid window; average byte throughput is irrelevant to this check.
- Fast I2C: prove both 750ns minimum actual high and 2.5–2.631579us no-stretch period. Never subtract a maximum observation delay as if it were a guaranteed minimum. Include edge rates, observation min/max, output latency and clock phase exactly once.
- Fast I2C data/ACK response: the illustrative full path is 250ns observation + 4/fmin + 100ns output + 200ns SDA transition = 750.020ns, below the 800ns project limit. No free memory/branch cycle is implied.
- Input spike filtering: do not assume two synchronizer stages prove rejection of every pulse up to50ns. A proposed consecutive-sample filter needs phase and clock-corner analysis plus total observation latency; the algorithm, resource count and supported uncertainty are not selected here.
- UART: anchor receive sampling to the observed start and carry observation uncertainty, mismatch and jitter through the stop decision. Use the G1 bound, not the reference fixture's single selected phase.

## Questions that the next model must answer

1. Which finite controls can select each named source, and when does a loaded control become available?
2. Which state/ports are actually shared, and what lifetime/bandwidth evidence makes the sharing legal?
3. What is each source observation age and each output effect latency across supported corners?
4. What is the exact encoded-image size for all baseline mappings, including loops and conditional paths?
5. Which cost/latency facts are model assumptions, native-simulation observations, synthesis results or physical qualifications?

No test pass, complete G2.01 harness, architecture selection, gate acceptance or changed G1 constant is claimed by this draft.
