# Independent G2 proposal re-evaluation — architecture review

Date: 2026-10-27. Read-only document review; no repository/Notion edits, tests, simulations, tool probes or implementation runs. This report is the only new artifact. AI review, not human certification.

## Judgment

**The fixed-hardware/loaded-controls thesis remains sound as a design direction, but the proposals do not yet answer the owner’s clarified design question.** They establish useful notation and timing semantics. They do not yet establish which fixed connections and next-state logic can implement the approved protocol set within its constraints, or their total cost.

**Recommendation: keep the reset-release-bit ChipSim lesson as supporting teaching/safety evidence, not the immediate primary architecture gate.** The next substantive design review should connect approved workload obligations to proposed hardware state, real data/control sources and destinations, next-state rules and critical timing paths. Keep the owner-confirmed hardware-table form and review state elements incrementally before diagrams, numerical sizing or RTL extension. This is a recommended sequencing change, **not an already authorized change**: current Notion instructions explicitly put owner review of the reset bit before its isolated lesson. Ask the owner to approve reprioritization; do not silently bypass that instruction or implement the lesson during this review.

No architecture/ISA, register count, timer width, image format, memory technology, latency, candidate winner or new numerical limit should be selected from the teaching examples. Do not implement three candidates or change acceptance/Output/REQ-023 from this review.

## Authority and scope used

Read `AGENTS.md`, `docs/g1-approval.md`, `docs/workflow-separation.md`, the requested G2 proposal/model documents, `docs/interfaces.md`, `docs/resource-budgets.md`, `docs/reset-recovery.md`, and workload timing sections in `docs/workloads.md`. Also read the three supplied Notion snapshots and the historical tiny-model state inventory/static semantics review.

The supplied thesis snapshot includes the owner’s 2026-10-27 clarification: given N protocols and constraints, propose fixed connections and state-update logic for loaded controls on unchanged hardware. N does not select a new count or concurrency requirement. G1 still bounds UART TX/RX separately, SPI modes 0–3 full duplex, and I2C controller transactions; one active protocol, finite payloads and no host streaming. Later held-out protocol selection stays after freeze.

The latest clarification supplies the design purpose; it does not approve the reset bit or erase the current one-element/table-first review instruction. The task/gate snapshots retain three-candidate comparison obligations while recording unresolved scope. The archived Qwen CPU remains excluded. Provisional resource targets are comparison assumptions, not measured capability or grounds to reject a useful design without review.

## Proposal disposition

| Proposal | Keep as evidence | Needed change in design priority or justification |
|---|---|---|
| First reset-release bit | Concrete current-state/input/event/next-state table; constant D, existing wrapper sources, asynchronous clear dominance, hold rule and restricted Q use. Useful example of a non-program-controlled safety element. | Link it to the **whole** reset/session/output-safety obligation rather than treat it as the universal prerequisite for learning the protocol datapath. Its proposed Q destination is a not-yet-defined stage. Complete reset safety remains necessary, but this single-bit lesson cannot choose capture, dispatch, memory or pin paths. |
| Input-observation example | Old-state reads, no same-edge forwarding, distinction between observable sample and registered consumption; owner-approved clock-by-clock teaching style. | Treat two stages plus consumer as illustration only. Derive observation age, capture endpoint, filter/CDC boundary and legal consumers from protocol deadlines. No physical input latency bound or spike/CDC qualification follows from the trace. |
| Memory-latency example | Request/response/use on separate edges; response validity/backpressure; explicit absent bypass/ports and costs. | Do not promote its four-word array or imposed phase delay to real fetch/data memory. Required program/TX/RX/host access lifetimes, arbitration and timing remain to be proposed. Storage validity is not reset-to-zero RAM. |
| Fixed-hardware control/timing framework | Preserve as the adopted common framework: loaded rows control existing paths, independent checker contracts, one explicit issue-to-effect compensation and reject unsupported schedules. | Re-focus from repeating framework explanations to specifying the hardware the controls can actually operate. Framework agreement is not approval of capacity, interfaces, simultaneous actions or the toy controller. |
| Tiny HDL control model | Preserve recorded bounded checks, explicit load/FETCH/HOLD/DRAIN, output pipeline, held response, exact rejection and retained intentional early-output failure. Strong teaching evidence for non-free delivery and old-state timing. | Keep isolated. Do not expand it by default into the candidate architecture. Its action set has no external pin-input path, branch/condition/shift controls, generic pin mask/OE operations or writable payload-store contract. Those are absent capabilities to design, not unexpected test failures. |

### Reset proposal: specific assessment

`docs/g2-hardware-state-01.md` is internally explicit about binary behavior. No concrete table defect is identified here. Its clear from `!rst_n || !ena`, D=1 and Q-to-later-stage proposal does **not** by itself meet third-edge interface readiness, at-least-two-stage release, reselection lockout requiring external reset, validity clearing, independent output masking, STOP or watchdog behavior. The document acknowledges these omissions.

Reset/selection safety is a mandatory concurrent design concern. It is not evidence that the entire input architecture must wait for a separately simulated first-stage bit: a proposed input path can be reviewed with an explicit reset contract while the complete reset network is designed. Conversely, input or protocol simulations cannot waive reset safety. Metastability, recovery/removal, reset-tree glitches and pad propagation are unqualified physical issues, not failures found in this proposal.

## Concrete missing evidence that matters next

1. **Requirement-to-connection coverage.** No complete mapping links each supported workload’s required actions/conditions to fixed source paths, destination registers, enables, conflicts and next-state rules. Existing behavioral sequences are useful requirements material, not that hardware table. Include CPHA0 first-bit preparation and final trailing edge, SPI concurrent TX/RX, I2C actual-line observation and ACK/NACK/STOP, and UART start/sample/stop/complete-byte handling. Do not hardwire protocol-ID dispatch to make these mappings work.
2. **Worst-case critical paths.** No proposed full path shows raw input → observation/filter → condition/capture/data movement → output or byte-store, with fetch/decision/memory/dispatch occupancy. G1’s SPI shortest-half-cycle arithmetic leaves only two whole comparison-clock compute cycles after its stated external/observation/guard allowances; this is a design constraint, not a measured candidate failure. Fast-I2C requires both minimum high time and period/rate bounds plus bounded observation/reaction. Subtracting a maximum observation delay as an exact offset would not establish either bound. No reviewed candidate path closes these obligations yet.
3. **Explicit concurrency and pending work.** Which pin value/OE changes, input capture, shifting, counters, byte storage and safety actions can share an edge? What is read from old state? Which muxes, ports and control bits implement this? The toy can overlap an earlier effect with a later issue, but has one row action per issue and a two-edge minimum issue gap. That illustrates its contract; it is not evidence of sufficient baseline concurrency.
4. **Fetch and data-memory feasibility.** No actual encoded baseline images, resident capacity evidence, branch/wait/fetch timing or real store-port topology exists for a candidate. The fixed ROM cannot stand in for preloaded TX or writable RX. RUN STATUS must not steal critical execution cycles. Preload/run/drain removes host streaming, not loader and status hardware cost.
5. **Full safety/lifecycle correspondence.** No candidate binds validity, pin policy, initialization/range checks, complete RX-prefix commit, terminal waveform/release, reset/reselection, independent STOP/watchdog and pending-action cancellation to proposed hardware. The tiny model deliberately differs from G1: synchronous reset/STOP, loaded-table retention on STOP, sticky fault treatment and output hold on DONE are toy rules. This is not a defect against its contract and not acceptable evidence of full G1 behavior.
6. **Offline suitability and implementation evidence.** Raw fixed-width load ports are not a source-range parser, encoder or whole-program checker. The timing compensation is prepared outside the toy, not a tested compiler/profile checker. No complete independent protocol pass, model/RTL correspondence proof, mapped total area, routed critical path or qualified electrical profile is supplied by these examples.

These are observed absences or explicitly declared scope limits. This review reports no newly executed failure and does not infer that every candidate will fail.

## Total cost: account before making an area claim

Use one whole-system ledger with logical state, combinational structure/ports, and later mapped/physical evidence kept separate:

- Execution/control, condition/shift/data paths, pending actions and pin value/OE/policy.
- Table/image/configuration storage, validity/entry/bounds metadata, fetch/decode/holding buffers and dispatch.
- TX/RX stores, partial-byte and complete-prefix state, memory muxes/controllers, and any arbitration.
- Timing/event counters, comparisons and independent watchdog; profile storage/loading or runtime offset logic **if actually proposed**, not an assumed calibration circuit.
- Host framing/CRC/staging/status snapshots, service/gap timers, loader and recovery.
- Input conditioning/synchronization, reset/selection/STOP/output masking, clock/reset trees, buffering and physical support.

Historical tiny-model inventory is **253 declared stored bits**, including its 152-bit table and other toy state; this is not 253 gates or a physical area result. Do not compare that number directly to G1’s 256-bit execution-only allowance, which excludes image/payload and separately itemized support categories. The separate memory teaching example’s 52 logical bits describes a different toy, not extra selected hardware.

Under G1’s provisional alternatives, image+TX+RX raw storage is 1280–2304 bits; adding up to 48 bytes of host staging/snapshot gives 1664–2688 bits **before** other state. Sharing requires explicit nonoverlapping lifetimes and coherence; neither an imaginary free port nor duplicate charging is valid. Macro footprints/reservations are excluded once from usable area; cell memory is charged in mapped cells. No memory macro is qualified by assuming its existence. The 40% usable standard-cell objective remains provisional, not a result or organizer ceiling.

## Recommended next review artifact — no implementation now

Ask the owner whether the reset lesson may become supporting work while primary progress resumes on **requirement-linked hardware truth/next-state tables**. Start with the shortest input-dependent baseline paths, not a chosen ISA. For each proposed stored element, show:

- workload obligation and independent deadline/window;
- current stored state, actual connected controls/data, destination and hold/next-state equation;
- edge convention, old-state use, pending-resource occupancy and permitted simultaneous actions;
- reset/selection/STOP/fault priority and output-policy enforcement;
- issue/observation/effect timing terms and their evidence status;
- all added storage, mux/control/port costs and unresolved trade-offs.

Resolve only the concrete connections/semantics needed for review, one element at a time. Then assemble connection diagrams and bring capacity/concurrency alternatives back before sizing or model extension. Later loaded-control workload mappings and independent HDL checks must test the proposed fixed network, rather than obtain missing paths through testbench driving or per-protocol synthesis.

**Disposition:** teaching evidence retained; framework retained; architecture answer not established; reset-first priority change recommended for owner decision only. No requirements or constants changed, and no acceptance pass claimed.
