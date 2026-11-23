# B17 host-output timing at the macro boundary

All 336 tabulated delays from rising `clk` to the eight frozen B17 host outputs are below 15 ns at the macro boundary. The largest is 12.12635 ns (slow corner, response bit 0 rising, 300 fF). This leaves 2.87365 ns of the numerical budget; it does not establish that the installed pads, package and board fit in that time.

`docs/interfaces.md:63` sets a conditional **package-level** budget from the generating rising edge to a valid output. It also specifies input setup/hold and clock pulse widths; neither is tested here. For host timing the endpoints are `uo_out[3:0]` response data, `[4]` H_READY, `[5]` R_VALID, `[6]` RUNNING and `[7]` ALERT. This audit does not cover the separate protocol `uio` pads.

| Retained corner | Worst at 1 fF (ns) | Worst across seven loads (ns) | Output at maximum |
|---|---:|---:|---|
| Fast, 1.32 V, −40 °C | 3.43278 | 5.00048 | data [1] rising, 300 fF |
| Typical, 1.20 V, 25 °C | 5.18224 | 7.61391 | data [1] rising, 300 fF |
| Slow, 1.08 V, 125 °C | 8.33920 | 12.12635 | data [0] rising, 300 fF |

At 1 fF, R_VALID rising is slowest at all three corners. Each point uses a Liberty `rising_edge` timing group with `related_pin` = `clk`; `cell_rise` and `cell_fall` refer to the output transition. The delays are threshold-to-threshold (50%), not output slew or time to a board receiver's valid level. The seven modeled output loads are 1, 23.4, 39, 64.8, 108, 180 and 300 fF. No interpolation, extrapolation or assumption of actual pad capacitance was needed. Combinational control-input arcs are not generating-clock arcs.

## What ties these numbers to B17?

The `baseline-hw-v0.1` tag resolves to `57c21a7cb1eef068f5973191520fc33b270c0293`. The seven flow RTL hashes match the G4.07 freeze inventory. `inputs.json` identifies the three Liberty outputs named by `55-openroad-stapostpnr/state_out.json` in the G4.06 `phys-01` run. `models/` holds byte-identical copies. `provenance.json` identifies the source, constraints and archived detailed reports. Two extractions agree on every value: see `points.json` and [the independent review](independent-review.md). From this directory, `python3 -B extract.py | cmp - points.json` checks the published extraction.

## Why positive setup slack is not this check

The screening SDC uses a 49.9950005 ns clock, 0.5 ns uncertainty and 0…5 ns external I/O delays. Its 5 ns output delay is an external timing allowance, not a 5 ns clock-to-output limit. The step uses a 6 fF output load, not a table point. Neither aggregate slack nor the slow detailed setup/hold lists supplies a delay to a host port: both slow lists show 1,000 flip-flop endpoints and no `uo_out`. The values above come from the saved macro models, not a path report at 6 fF, a fresh STA run or a physical measurement.

**Decision:** the models support the macro portion of the budget at the reported corners and loads. Qualification still needs the installed clock and output paths, including selector, pad characteristics, package load and board skew, against the same generating-edge reference. G5.03 remains open. No RTL, timing constant, constraint, hardware or gate status changed. The separate TX16 decision is unaffected.
