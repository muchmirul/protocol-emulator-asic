# The B17 clock model assumes nearly 25 ns high and low; package widths are unverified

**Verdict:** The retained post-route flow does not demonstrate the 20 ns high and 20 ns low requirement at the host clock pin (`docs/interfaces.md:63`). It supplies a source waveform and standard-cell timing limits, but no reported comparison of actual high/low widths with the package requirement. This is a missing qualification, not an observed short pulse.

## Which edges were modeled?

`screening.sdc` creates `clk` with `-period` and no `-waveform`; `config.json` sets 49.9950005 ns. At all three corners `clock.rpt` prints a 49.994999 ns period with rising/falling edges at 0.000000 and 24.997499 ns. Thus the assumed source high/low durations are **24.997499/24.997500 ns**. Their difference from 20 ns is an input assumption, not measured headroom. The clock Liberty pin contains min/max clock-tree path arcs, not an interface pulse-width requirement. Setup/hold, maximum frequency and clock-to-output results answer other questions.

## What width information survived the flow?

In each final SDF, the same 5,611 instances have both a minimum high-time entry (`WIDTH (posedge CLK)`) and a minimum low-time entry (`WIDTH (negedge CLK)`). The 5,611 additional zero-valued `negedge RESET_B` entries are reset checks, not clock checks. The SDF time unit is 1 ns. The largest value across all instances and all three fields of each clock-entry triplet is shown below. These are limits on internal clock pins, **not delivered widths or per-pin slacks**.

| Corner | Largest cell requirement, high / low (ns) | Lower bounds at modeled sinks, high / low (ns), under assumed waveform |
|---|---:|---:|
| Fast | 0.108 / 0.137 | 24.836769 / 24.864846 |
| Typical | 0.160 / 0.210 | 24.771366 / 24.839541 |
| Slow | 0.252 / 0.328 | 24.689206 / 24.780057 |

For example, the slow SDF lists `0.243:0.247:0.252` and `0.320:0.324:0.328` ns at `_59975_/CLK`. `checks.rpt` requests violators for slew, capacitance and fanout; it does **not** request a minimum-pulse-width report. We found no width slack, width-violation count or per-endpoint actual-width result in the retained final corner reports/logs. The empty violator list cannot stand in for that check. No new STA or SDF simulation was run.

The last column is derived, not reported by STA. For sinks covered by the printed clock latency ranges, a lower bound on high time is source high + minimum falling latency − maximum rising latency. The low-time bound uses source low + minimum rising latency − maximum falling latency. The extrema can be at different sinks. If **one** source phase were exactly 20 ns instead, keeping the same latency envelope, the slow-corner lower bound for that phase would be **19.691707 ns high or 19.782557 ns low**. Neither number is an observed violation: 20 ns applies at the package pin, not the internal flop. All bounds exceed the listed cell minima under their assumptions. See the [independent review](independent-review.md) for the latency ranges and report-header caveat.

## Disposition and reproduction

Keep both package-pin widths unqualified. Closing this item needs evidence for the identified installed clock and pad path, for both rising-to-falling and falling-to-next-rising intervals under the allowed duty-cycle, jitter and operating range. A check of internal cell widths is useful but cannot replace this evidence. The separate [host-input setup shortfall](../host-input-budget/report.md) is unchanged. No design, constraint, program, contract or gate status changed.

`python3 -B audit.py` reads the frozen run named in [the prior input receipt](../host-output-budget/inputs.json), verifies the state hash, and reads the three state-selected SDFs and their corner reports. Compare stdout with `score.json` (ns). `inputs.json` identifies the reports and their hashes; the prior [provenance record](../host-output-budget/provenance.json) binds the flow RTL to frozen B17. The numeric extraction and an independent reading of the same archive agree; neither is a second physical observation.
