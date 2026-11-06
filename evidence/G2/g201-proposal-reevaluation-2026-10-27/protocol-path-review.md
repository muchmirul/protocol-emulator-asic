# Protocol-path review of current G2 proposals

Read-only independent AI review, 2026-10-27. Authority: supplied Notion snapshots (especially the new owner thesis), AGENTS.md, G1 approval, workloads, interfaces and reset/recovery; assessed the operations draft, first reset-release bit and isolated model contract. Also consulted the input-observation example in `g2-state-representation-draft.md`. No repository/Notion edits, runs or tests. No constants changed or capacities selected.

## Finding

The new thesis asks **which fixed connections and next-state logic enable the bounded protocols through loaded controls on unchanged silicon**. Current work supplies useful requirements and a real one-bit next-state proposal, but not yet a protocol-capable connected path. The next useful increment is a small protocol-motivated input-to-capture/output slice, not more unrelated bit lessons, a whole-chip design, or another operations table.

- **Operations draft:** largely sound requirements reference. It now includes SPI CPHA=0's final trailing edge, full-duplex obligations, actual-line I2C waits and UART phase budgets. Its named actions do not establish implemented muxes, predicates, paths, control delivery or bandwidth. Its caveats correctly say so.
- **Reset bit:** clear dominance, constant D, old-state consumption and restricted destination are explicit. This is a valid limited proposal, **not incorrect merely because it is incomplete**. It neither establishes third-edge readiness/reselection lockout nor async output isolation, STOP or watchdog. Those are missing system capabilities, not demonstrated violations of its one-bit truth table. Reset behavior is a prerequisite, not the substantive answer to the new protocol-to-hardware question.
- **Isolated control model:** demonstrates loaded fixed controls, costed fetch, delayed effect, memory holding and cancellation. It has no protocol-input capture/condition path, per-pin low/release policy or full G1 lifecycle/safety. Its contract explicitly holds output at DONE, unlike G1's released DONE. Thus direct unchanged use as the G1 implementation would be incompatible; this is **not a failure of its intentionally limited demonstration**. Its eight rows, timer, ROM and two-cycle delay must not become chip defaults. No protocol schedule or timing pass follows from the reported toy checks.

## Substantive gaps, by protocol

### Input observation is the shared unresolved path

The illustrative sampler specifies `s1_next=raw`, `s2_next=old(s1)`, and capture from **old s2**. In its clean-input trace s2 changes after edge 2 and a registered consumer first gets the new value at edge 3. This is not an external transition-to-consumption bound: asynchronous phase, input aperture/metastability assumptions, pad/filter delay, clock extrema and later dispatch remain separate. Nor is it selected hardware. A fixed offset cannot make unseen data available or turn maximum latency into exact event time. Required next evidence is a connected path and source-time validity interval at its actual consumer, including minimum and maximum latency and reset-validity rules.

### SPI: strongest first discriminator

Required: 1 MHz within bytes, four modes, simultaneous bidirectional exchange, 450–550 ns half-cycles and the declared MOSI setup/hold. Mode 0/2 sample on leading edges; mode 1/3 on trailing edges. CPHA=0 must preload MOSI and obtain first MISO from CS-access validity. After its eighth leading sample it still needs the eighth trailing return to CPOL, with no ninth capture or next-bit consumption. CPHA=1 launches on the first leading edge and captures the final bit on the eighth trailing edge. Preserve that final bit through assembly and later accepted complete-byte storage.

The operations draft describes these effects but lacks fixed data selectors, receive-update connections, control-enable delivery and demonstrated capture windows. Its 65 ns peer + 100 ns external + 150 ns observation + action + 25 ns guard budget leaves only about 110 ns for the allocated critical action at the shortest half-cycle (two whole 20 MHz cycles). This is a constraint, not a selected two-cycle instruction or sampler. The first-bit CS case must be checked separately.

**Do not overconstrain the hardware:** a required SCLK sample edge and capture association do not require the internal capture register and physical SCLK pad transition to occur at the same instant or even the same system edge. A delayed internal sample is acceptable only when its consumed observation belongs wholly to the correct MISO-valid window before the next change. Conversely, naming a later read “sample” cannot rescue stale data. The relevant test is the complete capture window, output timing and dependency preservation, not arbitrary compound same-edge instructions.

### I2C: actual line and latency spread, not command timing

Generic OE/value paths must enforce low/release and reject driven-high OD updates before the pad. Release SCL, observe qualified **actual** high, then account for its high interval with bounded event age. Confirm low by qualified observation or a characterized guard before changing SDA. SDA-valid/ACK reaction must fit the Fast 0.80 µs project maximum, including observation, decision, output and transition.

The 380–400 kHz no-stretch profile and 0.75 µs high minimum must hold together across latency corners. Waiting a full high interval after a late observation can miss the rate floor; subtracting the maximum observation latency as though exact can violate the minimum. No implemented timestamp or sufficiently tight min/max compensation path exists yet. Neither infeasibility nor compliance has been demonstrated.

Per release-to-high wait uses 22,000 ticks, with timeout winning simultaneous high; legal target-added stretch is ≤1 ms/event and ≤50 ms aggregate. The aggregate is an environment/checker bound, not a required dedicated timer. Acquisition, repeated START, ninth-clock completion, final-read NACK, legal STOP and bounded stuck-SDA handling still need connected control/state paths. Emergency release is not successful STOP. Two flops do not establish Fast-mode ≤50 ns spike rejection or analog hysteresis. Those remain conditional qualification obligations, not resolved by the reset lesson.

### UART: phase and validation, not average baud

115200 8N1 TX/RX are separate workloads. RX needs start uncertainty ≤T/16, sample residual ≤0.04T, bounded drift/jitter/front-end contributions, start validation and adjacent-frame handling. A timer near the average bit period proves none of these. Define the actual phase schedule and observation origin; do not silently round 173.611… ticks/bit or invent an oversampler. Commit a byte only after valid stop and accepted storage; a low stop discards that byte and preserves only the earlier complete prefix. TX needs complete stop duration and next-byte availability without an inserted inter-frame gap. The operations draft identifies these requirements but the present hardware proposals do not implement the paths. The 10 ms first-start/12 ms RX deadlines remain tied to RUN entry, not a movable detection epoch.

## First useful review path

**Propose the fixed input-observation → selected receive-bit capture path alongside its scheduled SCLK/MOSI control connections, motivated by one full-duplex SPI byte.** This tests the tightest currently identified return path while exposing capability shared with I2C/UART. Keep it a bounded proposal for review, not an approved architecture.

1. Use an independent wire sketch for CPHA=0 first/last bits and CPHA=1 launch/final capture; invert clock polarity to cover modes 2/3. Identify the allowed MISO source-time windows and required MOSI/SCLK effects from G1, separately from hardware rules.
2. For each proposed stored element in that connected slice, give actual D/control sources and destinations, reset/validity, old-state next-value expression, hold case and safety precedence. Include the actual source of a loaded capture/update enable; do not leave a magical scheduler wire. Mark unresolved control delivery as unresolved. Restrict the proposal to necessary connections rather than a general routing fabric.
3. List which updates may coexist and which consumers read old state. A receive register may append a selected old observed bit; a later byte store must use a defined source/acceptance edge. Same-edge next-value forwarding is optional hardware to propose and cost, not an implicit necessity.
4. Provide one hand-derived issue/observation/capture/effect trace with input phase and latency bounds, including CPHA=0 preload/final return and CPHA=1 final sample. Explicitly classify each bound as met, violated or not established. Account for fetch/dispatch occupancy and pending-action cancellation; do not hide extra stalls inside a byte.
5. Stop for owner review before isolated HDL/ChipSim implementation. Then cross-check the **same proposed observation path** against Fast-I2C high-time/rate and UART start-phase needs. If it cannot support them, report the specific missing connection or counterexample before generalizing it.

This preserves hardware truth/next-state tables as the design deliverable; protocol sequences remain independent motivation/check requirements. Complete reset/safety remains mandatory before a full execution claim, but need not prevent reviewing the critical protocol path now. No dedicated UART/SPI/I2C blocks, resource capacities, held-out protocol or new numerical envelope are assumed. Physical timing/electrical qualification, full mapped programs and total cost remain unestablished.
