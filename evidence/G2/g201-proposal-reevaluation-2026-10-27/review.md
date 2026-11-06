# G2.01 — Current proposals re-evaluated against the protocol-driven hardware thesis

Date: 2026-10-27. **Proposal review, not owner approval or hardware verification.**
Notion Theses is authoritative: given N protocols and their constraints, propose
fixed hardware connections and state-update logic so loaded controls can produce
the required behavior on unchanged hardware. G1's approved bounded scope applies.
No new count, simultaneous-protocol scope or held-out protocol is selected.

## Main result

**Keep the agreed framework; do not promote the teaching models into the chip.**
The proposals establish notation, clock semantics and explicit delivery latency.
They do not yet establish a connected, programmable protocol datapath that meets
the approved workloads or its total cost. This is missing architecture evidence,
not a finding that the reset bit's table is wrong or all candidate designs fail.

The reset-release bit remains useful safety groundwork. I recommend making its
isolated ChipSim lesson supporting work rather than the primary next architecture
gate. **This is a recommendation for owner decision, not a changed instruction.**
The existing reset-bit owner-review gate remains; no lesson or replacement path
has been implemented or approved by this re-evaluation.

## Disposition of current proposals

| Proposal | What remains useful | Judgment under the clarified thesis |
| --- | --- | --- |
| Fixed hardware + loaded controls, explicit timing | Adopted design framework; hardware/program/check separation; one causal latency compensation | Keep. Now specify which actual paths those controls operate and test required workload mappings; no latency, capacity or total-area claim follows from the framework. |
| `reset_release_s1` | Concrete one-bit next-state/hold/clear table and real wrapper sources | Keep pending review as mandatory-safety groundwork, not the primary protocol-capability demonstration. No bounded table defect found. Later stages, third-edge readiness, reselection lockout and independent output isolation are still undefined. |
| Input sampling lesson | Old-state semantics, no implicit forwarding, observable sample versus registered consumption | Keep as teaching evidence, not the chosen input architecture. Protocol capture endpoints, min/max sample age, conditioning/CDC assumptions and physical qualification must motivate its connections and stage count. |
| Memory lesson | Explicit request/response/use, retained valid response, absent bypass and ports | Keep as teaching evidence. Its array and imposed delay do not choose real image/TX/RX memory. Derive ports, ownership, validity, buffering and bandwidth from workload schedules plus host/status needs. |
| Tiny HDL control model | Real load/FETCH/HOLD, timed issue, delayed effects, memory and pending-effect cancellation; previous bounded checks retained | Not a viable unchanged G1 architecture. No external protocol-input path, conditional input-dependent execution, general per-pin value/OE policy or writable RX/preloaded TX contract. Preserve it isolated; do not add features to it by default merely because it already runs. |
| 57-row operations draft | Requirements reference for SPI/I2C/UART and host/safety; first/final edge and completion obligations | Keep as input to hardware design and independent checks. It is neither actual per-element hardware next-state tables nor proof those actions can be delivered. Do not implement it as three dedicated protocol FSMs. |
| A/B/C family descriptions | Historical comparison hypotheses, if comparison scope is retained | Insufficient for selection or ranking. Family names do not specify connections, encodings, stalls or cost. Scope remains unresolved; no acceptance/Output/REQ-023 change or three-implementation launch. |

### A concrete limit of the tiny model

Its contract permits successful completion no later than tick 255 and faults
on the next active edge rather than wrapping. At its nominal 50 ns clock, that
is a 12.75 us completion horizon and 12.80 us overflow edge. One nominal UART
115200 8N1 frame is about 86.806 us. Even apart from missing input/data/control
paths, that unchanged timing horizon cannot cover this baseline frame. This is
hand-derived contract arithmetic, not a new simulation or failure of the toy's
own intended checks. The illustrative 8-bit timer must not become a chip default.

Other intentional toy rules also cannot serve as G1 behavior unchanged: reset
and STOP are synchronous; STOP retains loaded rows; DONE holds driven output;
G1 requires its complete reset/selection, invalidation, recovery and released-DONE
contract. Extending/rewriting those rules would be a proposed hardware revision,
not an ordinary protocol-program load.

## Requirements that should discriminate the hardware proposals

| Baseline need | What a hardware proposal must establish | Current evidence |
| --- | --- | --- |
| SPI four modes, full duplex, first and final bits | Selected input to receive-state connection; scheduled SCLK/MOSI sources and enables; valid capture window, old-state assembly and final byte transfer; finite control delivery | Not established. G1's shortest-half-cycle allocation leaves about 110 ns for the critical scheduled capture/action after its stated peer/external/observation/guard allowances: two whole comparison-clock cycles, not a selected instruction latency. |
| I2C actual-line stretching and Fast-mode timing | Low/release output policy, actual SCL/SDA observation to conditions/bounded waits; high/low and reaction timing across min/max observation age; independent timeout/safety | Not established. Commanded release is not observed high. Maximum observation delay cannot be subtracted as an exact delay. Both the 0.75 us high minimum and 380–400 kHz no-stretch rate window matter; tVD response includes the full causal path. |
| UART separate TX/RX | Explicit start validation, phase/sample schedule, data path, valid stop/complete-byte transfer, adjacent frames and RUN-relative deadlines | Not established. Average baud or rounded 173.611... ticks/bit alone is insufficient; no chosen oversampler or fractional timer follows from this review. |
| Host and safety during every workload | Valid image/bounds/pin policy, complete RX prefix, independent STOP/watchdog, async reset/deselection isolation, loader/status service and pending-action cancellation | Not implemented as a full candidate. Preload/run/drain removes host streaming, not host/status/loader hardware or cost. |
| Flexibility and total area | Different loaded mappings on the same fixed network; itemized storage, mux/port, control, conditioning, safety and host costs; later mapped/physical evidence | Not established. Declared bits are not gates or mapped area. No new held-out protocol may be selected before freeze. |

Required wire-effect coordination does not automatically mandate that internal
capture and a physical SCLK edge happen at the same instant/system edge. An
internal capture is acceptable only if the entire possible source-time window
belongs to the correct valid bit. Propose/cost required simultaneous controls
only where actual paths and timing require them. Do not silently split a program
request or add same-edge forwarding to make a mapping pass.

## Recommended next review — pending owner decision

Start a **small protocol-motivated connected hardware proposal**, with the SPI
return-bit path as the first timing discriminator, and immediately cross-check
its reuse for I2C observation/conditions and UART start/sample timing. This is
not a dedicated SPI peripheral or permission to design the whole chip.

1. Use the existing G1 SPI wire requirements to identify the allowed first-bit,
   ordinary-bit and final-bit source-time windows. Include CPHA=0 preload and
   final trailing return without a ninth capture, CPHA=1 final trailing capture,
   and both clock polarities. Requirements remain separate from hardware rules.
2. Present one proposed stored receive element at a time: actual input/selector,
   actual source of loaded capture control, clock, reset/validity, hold rule,
   D/Q destinations and next-state table. Expose unresolved predecessor/control
   delivery rather than granting a magical scheduler or arbitrary routing.
3. Add only the connected elements needed to explain SCLK/MOSI coordination,
   receive assembly and byte transfer. State old-state dependencies, simultaneous
   updates, conflicts, pending actions and safety cancellation explicitly.
4. Hand-map a bounded full-duplex byte with issue/fetch/observation/capture/effect
   edges, full timing windows and resource occupancy. This does not complete the
   required 1–16-byte/four-mode mappings. Check the same proposed observation
   path against Fast-I2C min/max/rate and UART phase requirements before generalizing.
5. Review those tables before diagrams, resource sizing or HDL extension. If
   approved, model the unchanged network in SystemVerilog and use genuinely
   loaded controls, independent peers/checkers and combined ChipSim review.

Reset and output safety remain required concurrent concerns. Reviewing the
protocol path against an explicit reset contract need not wait for a teaching
simulation of each reset bit, but it cannot waive complete safety at integration.

## Evidence and boundaries

Read-only independent AI reviews: `protocol-path-review.md` and
`architecture-review.md`. Parent checked their findings against current Notion
Theses/G2.01/G2, approved G1 docs, proposals, model contract/ports and existing
check descriptions. No new protocol checker, simulation, formal, synthesis or
physical run was performed. Previous successful/failed toy runs are retained,
not re-run or promoted to protocol evidence. AI review is not human approval.

Sources include `docs/g1-approval.md`, `docs/workloads.md`, `docs/interfaces.md`,
`docs/reset-recovery.md`, `docs/resource-budgets.md`, the G2 draft documents,
`examples/g2-state-demo/` and `examples/g2-control-model/`. Exact source hashes
and preservation checks are in `checks.json`; Notion snapshots and review
working files are in the session artifact directory recorded there.

No hardware, constants, approved requirements or Notion properties/content were
changed by this review. New files record this review only. Architecture and
resource selection, reset-bit approval, candidate scope and reprioritization
remain owner decisions. G2.01 stays In progress; G2 is not accepted.
