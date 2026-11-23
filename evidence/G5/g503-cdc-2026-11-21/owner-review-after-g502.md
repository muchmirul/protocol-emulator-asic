# G5.03 review after the G5.02 owner decision

2026-11-23T02:20:52Z. G5.03 is in review, not accepted. The [owner's G5.02 decision](../g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md) does not change B17 or qualify the platform. The following is a review of committed evidence, not a new simulation or hardware run.

| Evidence | What the result supports | What stays open |
|---|---|---|
| [Crossings](crossing-inventory.md), [B17 edge test](report.md) and [stopped clock](stopped-clock-2026-11-21/report.md) | One internal clock; raw external inputs are not thereby synchronized. While driving, B17 retained digital OE through the first sampled reset/deselect/STOP edge; it released on the second. Selected reset with a stopped clock did not release OE over the measured interval. | Reset deassertion, pad isolation under reset/deselect and the effect of external input timing. A release delay counter is not a synchronizer. |
| [D07-v2 controls](../d07-candidate-v2/reset-stop-switching/controls/report.md) | In four stopped-clock sequences the candidate released OE with zero edges; it did not resume the stale session. Selected reset reached EMPTY/ready on edge 3. Physical STOP suppressed drive on its first sampled edge in the directed test. | Candidate digital evidence only: not asynchronous STOP, CDC sign-off, promotion or correction of frozen B17. |
| [Host timing](timing-claims.md), [exact timeout boundaries](timeout-bounds-2026-11-21/report.md) | Final accepted request nibble to first response-valid, with clock running: 16 cycles ordinary, 256 WRITE, 512 COMMIT as upper bounds, not time to drain. In selected active host transactions, timeout blocked on the 65,536th eligible no-accept edge. The separate core watchdog reached 2,000,000 RUN edges in a hash-matched core test. | Not unconditional host service, integrated watchdog collision proof, or peer/pad timing. |
| [Silent UART](uart-no-start-2026-11-21/report.md), [SPI/I²C limits](timeout-bounds-2026-11-21/peer-limit-audit-2026-11-21.md), [later addressed I²C tests](../g504-sensitivity-2026-11-21/i2c-phase-fit/report.md) | Frozen UART load was still running without a byte or fault after 240,025 clocks. Later I²C simulations cover specific reads and refusals on a modeled peer. | That UART load missed the 12 ms no-start failure bound. Per-byte CS does not show single-window SPI complete-or-fault. Later I²C reads do not prove stretch expiry, acquisition/tBUF or arbitrary peer response. |
| [Public platform records](public-platform-2026-11-22/report.md), [physical C3 test](../glasgow-c3-planning/candidate-block-feedback/hardware-run/report.md) | The platform calls for reload after power-down. The C3 test measured the record-fetch block's response to fixture-supplied revocation. | No binding installed target/board revision, selector-to-pad-enable wiring or reset/clock/reselection sequence. The C3 did not measure ASIC pads or full-emulator SPI. |

**Measured since initial review:** [One valid frame followed by silence](uart-missing-later-frame/report.md): frozen B17 stored A5 once and was still RUN at +240000 and +240025 ticks from RUN entry; final wire STATUS count 1, reason 00. The normal image also misses the 12 ms complete-or-fault deadline when later frames are missing. [Maximum ARM reload](arm-reload-service/report.md) finished internally at T+276, not at the first reply transfer (T+1).

[Separate UART deadline image](uart-rx-deadline-image/report.md): bounded silence faults and late full-run completion verified; both full runs reversed 0x96 to 0x69. Not a fix to the frozen golden or a protocol pass.

[Corrected separate UART RX program](uart-rx-bit-order-image/report.md): a one-bit change restored `96` on both early and late starts. All 49 bytes matched from P0 through RAM to READ_RX. No-start and one-byte-then-silence remained FAULT/11 at RUN+201960 and +239950. The result applies to the tested separate program, not the original golden, the P1 pin assignment, or installed pad isolation.

[Immediate first UART start](uart-first-start-readiness/report.md): with the same corrected program and 16 bytes as the delayed passing control, a legal start half a clock after RUN produced `40` for first wire byte `01`, only 15 retained bytes, and FAULT/11 inside 12 ms. The deadline does not establish readiness or correct reception.

[New first-byte program](uart-rx-first-byte-fit/report.md): at RUN+0.5 on the identical failing P0 waveform, wire `01` now reached RAM and host as `01`; all 16 bytes matched. The start at final START-OK+0.5 also passed. Both silence faults remained within their deadlines; 65 bytes and 262 CRCs checked across six runs. This is not a proof of the ≤T/16 startup phase allocation, malformed-stop handling, P1 or pads.

[Stalled maximum reload](arm-reload-backpressure/report.md): withholding reply acceptance through T+276 did not delay internal ARM completion. The next START began at +287, after all ten reply nibbles transferred. No unconditional drain deadline.

[Decision by linked Must](requirements-review/report.md): REQ-016, REQ-019 and REQ-020, including the difference between post-route macro slack and installed external timing.

**Peer timing evidence for the decision:** The [B17 mode-0](spi-mode0-window-audit/report.md) and [historical B16 four-mode](spi-b16-four-modes/report.md) SPI traces fragmented the required transaction. The separate addressed I²C image [started at RUN on an already idle bus](i2c-first-start/report.md); it also [times STOP from SCL release, not observed high](i2c-scl-release/report.md). A 1 µs final stretch would miss the project setup guard even on ideal wires. These findings concern the selected programs, not pad delays. The separate [P1 UART attempt](uart-p1-mapping/report.md) stopped before stimulus, so it does not establish P1 reception. A corrective revision needs owner authorization and requalification; these findings are not waivers.

The [B17 UART TX16 audit](uart-tx-wire/report.md) distinguishes the 1.454700 ms wire deadline witness from failed payload order and frame adjacency. The historical receiver PASS does not satisfy the specified peer.

The [historical B16 UART bad-stop trace](uart-rx-bad-stop/report.md) counted two good frames, then expired with reason `11`, not required framing reason `18`. A later successful reload is not in-run error detection. No B17 P1 break was simulated.

**Decision requested:** [hold or authorize a separate nominal TX16 correction](uart-tx16-decision.md). The proposal defines the permitted program and two ordered tests; no TX build or run has been approved.

The [host input timing audit](host-input-budget/report.md) found that the frozen macro requires more than 10 ns setup on all four request-data bits at every retained corner (worst 36.19862 ns). The [output timing result](host-output-budget/report.md) and passing screened setup slack do not offset this shortfall. Do not qualify the current host timing contract or change it without owner review.

The [mapped reset audit](mapped-reset/report.md) confirms that all 5,611 local flop reset pins are tied inactive. Neither external reset nor deselection reaches any protocol OE through combinational logic. The recovery/removal entries do not qualify stopped-clock release.

The [slot identity check](slot-identity/report.md) identifies the hardened user macro by its GDS hash. The root manifest at the frozen tag selects the smoke counter instead. No matching public selector assignment was found. See the report for the build, pad-enable and reset-sequence records requested from the integrator. The [eight macro terminal traces](slot-identity/oe-terminals/report.md) now identify the starting nets for that request; the installed portion of each trace remains unknown.

A [fixed capture-clock shift](host-input-clock-shift/report.md) cannot satisfy the existing host setup and hold promises. Only the fast macro model has an input-only overlap. A guarantee of earlier data while preserving hold would need a separate review.

The [WRITE path audit](host-write-crc-path/report.md) separates the image CRC update on the dispatch edge from later RAM writes. The archived legal transaction is not evidence for a timing exception or a measured path delay.

[DISCOVER framing and clock](discover-clock-field/report.md): all 24 payload bytes are present, but LEN omits STATUS. The clock field says 20,041,728 Hz, not 20,000,000 Hz. Neither the valid B17 CRC nor matching timer counts prove adapter compatibility or clock frequency.

[Candidate host compatibility](d07-v2-wire-compatibility/report.md): D07-v2 does not resolve the documented response length mismatch. All 234 archived candidate replies pass their actual CRC, but 211 have invalid LEN=0 and the other 23 fail CRC at the documented boundary. Candidate qualification and host receiver timing remain separate decisions.

[STATUS at normal completion](status-terminal-edge/report.md): dispatch on the core completion edge would return RUN with the prior tick; one edge later it would return RUN with the terminal reason. The two actual later polls were DONE. Snapshot stability does not establish post-priority ordering.

[Decision requested: host receiver study or hold](host-timing-decision/proposal.md). A study would preserve the host contract and end with an edge schedule and feasibility verdict, not an implementation. The separate UART and installed-platform decisions are unchanged.

[Legal adjacent UART stream](uart-rx-adjacent-start/report.md): the second start supplies only 154 of the required 156 consecutive low observations on P0 image `1f6d`. The derived outcome is 15/16 bytes and FAULT/11 before 12 ms; the six earlier tests stand. No new DUT run or P1 claim.

[B17 SDA spike at a data shift](protocol-input-aperture/report.md): a 48 ns low can meet the three modeled SDA timing apertures and enter an RX byte. This is not an observed corrupted read. The Fast-mode ≤50 ns rejection and ≤250 ns input-observation claims still need revision-bound front-end evidence.

[I²C fixture rise time](i2c-pullup-rise/report.md): at the stated R/C/V corner, the calculated 30–70% rise passes with no leakage but misses 200 ns when 20 µA is sunk throughout the transition. Qualification needs the actual load characteristic or threshold timings on the installed lines, not just the static leakage budget.

[I²C fixture records request](fixture-qualification/report.md): the six G2 recorder crossings came from testbench inputs; the two Fast write files are checker fixtures. Neither supplies installed SDA/SCL rise/fall or input-conditioning measurements. The request identifies the assembly, line mapping, raw crossings, load and uncertainty needed to support those claims.

[I²C output command](i2c-output-command/report.md): the largest B17 clock-to-enable delay in the saved tables is 7.15428 ns. The enable net is not the bus. A 100 ns path needs a common command/clock reference and the first voltage crossing on each loaded line.

**Recommended disposition:** retain the timing bounds only under their documented assumptions. Keep the B17 first-edge/reset and UART findings open, not passed or waived. If installed-target records exist, review them before making any pad claim. Otherwise keep that qualification deferred explicitly; neither withholding the claim nor accepting G5.02 accepts G5.03 or promotes D07-v2.
