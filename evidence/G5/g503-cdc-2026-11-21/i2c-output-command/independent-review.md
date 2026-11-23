# Frozen B17: I²C output leg

**The timed command signal is active-high `uio_oe`, not `uio_out`.** For open-drain SCL=P0 and SDA=P1, output data is zero when driving. OE 0→1 enables the low driver; OE 1→0 commands high impedance, not a driven one. The archived first START illustrates this on SDA (`OE=02`, data `00`); the SCL release audit identifies falling P0 OE as release. See `i2c-first-start/report.md` and `i2c-scl-release/report.md` under `evidence/G5/g503-cdc-2026-11-21/`.

Independent extraction from that directory’s `host-output-budget/models/*.lib`: min–max `cell_rise` / `cell_fall` **delay in ns**, for `related_pin: clk`, `timing_type: rising_edge`. There are 84 points (3 corners × 2 bits × 2 polarities × 7 loads).

| Corner | SCL OE ↑ (sink) | SCL OE ↓ (release) | SDA OE ↑ (sink) | SDA OE ↓ (release) |
|---|---:|---:|---:|---:|
| Fast, 1.32 V, −40 °C | 1.94872–2.48654 | 2.05070–2.50141 | 1.88554–2.98703 | 2.00215–2.87052 |
| Typical, 1.20 V, 25 °C | 2.87997–3.72188 | 3.08704–3.75946 | 2.79066–4.53395 | 3.00843–4.27486 |
| Slow, 1.08 V, 125 °C | 4.56252–5.88067 | 4.83133–5.94787 | 4.41508–7.15428 | 4.70226–6.79081 |

Each span runs from 1 to 300 fF (other points: 23.4, 39, 64.8, 108, 180 fF). This is capacitance on the **macro OE output net**, not the 20–100 pF external bus; do not extrapolate to bus load. The endpoints are 50% at the generating macro clock pin and 50% at the digital OE output. The numbers are neither bus slew nor pad enable/disable delays.

**The 100 ns claim remains unproven.** If the command is referenced to that generating clock edge, the largest tabulated macro delay, 7.15428 ns, leaves a numerical 92.84572 ns for the rest at that point; this is not measured slack. Bind the abstract command to its actual launch first: host START acceptance, instruction fetch/dispatch and the edge applying a pin update are not interchangeable. Any delay between the chosen command and launch must be accounted for once.

Then bound the selector, pad driver, package, translator (if present) and loaded bus to the **first** wire threshold: 0.7 VDD on a fall, 0.3 VDD on a rise (`docs/workloads.md` §§6.2–6.4). The following 70→30% or 30→70% transition is separate. Disabling a sink lets the pull-up charge the line only once all other sinks release; a peer stretching SCL or holding SDA low can prevent any crossing. Even with all sinks off, pull-up, line capacitance and leakage affect when the threshold is reached. Neither a Liberty OE fall nor an ideal digital release/rise coincidence qualifies that interval.

Archive reads and arithmetic only; no RTL inspection, new timing run, measurement, repository edit or changed constant.
