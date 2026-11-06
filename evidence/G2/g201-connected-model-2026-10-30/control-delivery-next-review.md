# Next G2.01 composition review: control delivery and accepted actions

Proposed next work, not selected encoding or implementation.

The serial slice's controls currently enter as external test inputs. That is useful for unit checks but cannot become an unlimited real-time host scheduler in a candidate. The next model must connect these inputs to finite image/control state, actual input observations, a timing comparison and independently dominant safety.

## Fixed boundary to define

- **Image bytes and entries:** physical capacity128/256 bytes, immutable per candidate hardware variant. Fixed entry packing, host-byte mapping and boundaries; padding counts. No parallel free operation table outside the image budget.
- **Read interface:** one explicitly sized read port, request acceptance and response-valid event; retained pending address. Separate whether latency is one registered edge or more from whether the chosen physical memory can realize it. Host writes occur only off RUN.
- **Held control:** finite valid slot with decoded action/condition/timing fields. A second lookahead slot, if proposed, is separately counted. Required action may not execute from stale/incomplete response.
- **Issue:** evaluate old observed inputs, due predicate and source-valid/legality guards. Accepted action supplies serial slice controls, pin value/OE requests, finite counters and next control address together as explicitly supported. An illegal source/port combination traps before any of those effects. A declared wait leaves the held control and timing epochs intact; scheduler may not silently insert a wait to fix a missed target.
- **Retirement and replacement:** define the earliest consuming edge for a newly returned control, whether the existing action can retire while another response is captured, and whether branch resolution invalidates speculative data. No source-order read-through.
- **Input conditions:** select one of all eight observed pins or named finite status sources. ACK and UART stop test without shifting. Capture uses the old sampled source at the declared edge; an event-conditioned next action cannot execute before that event is observable.
- **Time:** fixed-width current time/phase state with exact start and overflow/expiry. Known issue-to-effect offset is accounted once. Earliest/latest event constraints remain requirements, not loaded fields that can weaken them.
- **Byte handoff:** accepted RX write captures old complete Shift before next payload load, or explicitly holds Shift until write acceptance. A pending write stores its own value if later consumption needs it. A next TX read cannot erase the unpublished byte.

## Candidate distinction to make measurable

A: one serialized action per accepted control; simultaneous requests reject. B: explicitly encoded independent action enables can commit together, with separately charged control width/prefetch. C: finite autonomous phase/repetition state generates generic serial actions from a loaded descriptor while preserving input-dependent phase transitions. These cannot differ only by labels or testbench delays. Record exact structure, row sizes, entry validation, worst fetch/branch cycles and full control-image sizes before claiming runnable mappings.

## Next artifact required

A compact control/state/connection table and exact field packing for each bounded model; an independently checked worked trace of fetch→held control→input condition/time→serial action→byte store. Then executable SystemVerilog plus derived ChipSim views where supported. Do not choose a held-out protocol or treat this submodel as full host/reset/safety implementation.
