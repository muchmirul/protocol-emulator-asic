# How much of the I²C command delay is inside the B17 macro?

The largest tabulated delay from the rising macro clock to an SCL or SDA output enable is **7.15428 ns** (SDA, request low). For a release it is **6.79081 ns** (SDA). Neither is a delay to a voltage on the bus. The project allows **100 ns from an output command to the start threshold**; no installed measurement or model here establishes that path.

## What was timed

`docs/interfaces.md` maps SCL to P0 and SDA to P1. In `g2_ac_pins.sv`, a routed open-drain output holds its value at zero and qualifies `requested_oe` with `!driven`. A GPIO can also request a low or release; policy rejects a driven high on an open-drain pin. The core, host wrapper and macro top carry the request to the same numbered `uio_oe` terminal. Thus OE **rising** is a request to sink, and OE **falling** is a release, not a driven one. For example, the archived first START had OE `02` and value `00` ([digital trace](../i2c-first-start/report.md)). It is the enable arc, not the data-output arc, that matters in this case.

Maximum clock-to-OE delay in ns at the seven retained loads (maxima at 300 fF):

| B17 `phys-01` model | SCL: sink | SCL: release | SDA: sink | SDA: release |
|---|---:|---:|---:|---:|
| Fast, 1.32 V, −40 °C | 2.48654 | 2.50141 | 2.98703 | 2.87052 |
| Typical, 1.20 V, 25 °C | 3.72188 | 3.75946 | 4.53395 | 4.27486 |
| Slow, 1.08 V, 125 °C | 5.88067 | 5.94787 | 7.15428 | 6.79081 |

The [84 values](arcs.json) run from the **50% macro clock crossing to the 50% macro OE crossing**. The 1–300 fF load grid applies to the enable net; the 20–100 pF fixture load belongs on the external line. No interpolation or extrapolation to a pad load. The [source hashes](inputs.json) tie the seven RTL files to the freeze inventory and the three archived Liberty models to the [physical step](../host-output-budget/provenance.json). The [independent review](independent-review.md) agrees on all twelve min–max ranges. The [terminal map](../slot-identity/oe-terminals/report.md) locates both enables on the macro but does not identify the package pins.

## Why the release still needs an installed timing record

Use the first threshold interpretation in the [G2 scheduling analysis](../../../G2/g201-connected-model-2026-10-30/fast-i2c-observation-feasibility.md): **30% of local bus VDD on a rise, 70% on a fall**. Time to that first crossing and the subsequent 30–70% or 70–30% transition are different intervals. The clock edge that applies the pin update is not necessarily host START acceptance or the beginning of an instruction. Bind the command to the generating edge before composing the path. If another device holds the line low, a controller release does not start a rising transition.

For scale, take the no-stretch/no-other-sink case, starting at 0 V, with a 2,310 Ω pull-up, 100 pF line, no leakage, and an ideal switch that opens at the macro OE 50% crossing. Charge to 30% takes `−R C ln(0.7)` = **82.391912 ns**; this does **not** include the subsequent rise to 70%. Starting the 100 ns clock at the generating macro edge, and taking the largest tabulated release delay on each bit, gives:

| Line | Clock→OE release (ns) | Clock→first bus threshold in this example (ns) | Time left in 100 ns (ns) |
|---|---:|---:|---:|
| SCL | 5.94787 | 88.339782 | 11.660218 |
| SDA | 6.79081 | 89.182722 | 10.817278 |

This [calculation](release-example.json) is an illustration, not installed slack, a worst-case circuit bound or a new pad-delay requirement. Different initial voltage, sink turn-off, load, leakage, output switching threshold or active translator changes the result. There is no corresponding falling-edge calculation without the active sink characteristic. For the [existing integrator request](../fixture-qualification/report.md), the useful record is a common time reference from command/clock through select and pad enable to **each line’s first voltage crossing**, with operating conditions, other drivers, and uncertainty. A 30–70% width alone cannot fill this gap.

**Reproduce:** from this directory `python3 -B read_arcs.py | cmp - arcs.json` and `python3 -B release_example.py | cmp - release-example.json`. [Commands](commands.json) retain the first extractor failure on binary floating-point load conversion and the exact-decimal correction. No device access, simulation, STA, RTL, constraint or project constant change. G5.03 remains open.
