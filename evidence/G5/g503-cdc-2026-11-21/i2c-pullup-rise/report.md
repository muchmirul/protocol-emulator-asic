# The I²C pull-up estimate does not guarantee a 200 ns rise with leakage

At the selected resistor, capacitance and supply limits, one allowed **magnitude** of leakage can make the 30–70% rise take **202.446 ns**, 2.446 ns over the project limit. The same circuit with no leakage takes **195.726 ns**. These are times calculated for one released bus line, not measurements on B17, D07, Glasgow or a pad. The example passes the separate Fast-mode 300 ns rise maximum; it does not show a standards violation or a failed transfer.

## What changed in the calculation

[Workload §§6.2–6.4](../../../../docs/workloads.md) define thresholds as fractions of **bus VDD**, not fractions of the final line voltage. They select 3.3 V ±5%, a 2.2 kΩ ±5% pull-up, 20–100 pF total per line, a high-state leakage budget of 20 µA/line, and an independent 20–200 ns rise requirement. The [original check](../../../G1/specification-2026-10-16/validate_specification.py) used `0.8473 × R × C` and explicitly described its result as an ideal estimate requiring qualification. Its PASS remains correct for that calculation. These are provisional fixture assumptions, not [owner approval](../../../../docs/g1-approval.md) of pad performance.

Take 3.135 V, 2,310 Ω and 100 pF on a released SCL or SDA. Model the pull-up as a resistor, the supply as stiff and the load as one capacitor. Suppose the combined off-state load sinks a constant current `I` through the 30–70% voltage interval. This is an illustrative current–voltage characteristic not excluded by a DC leakage limit; **the high-state number does not specify current during a transition**. The sink can taper below the lower threshold without affecting the interval. If extended through the high state at 20 µA, it drops the final high voltage by the budgeted 46.2 mV. No one device or pad is assigned this current.

The pull-up charges the line with net current `(VDD − V)/R − I`. Define `V∞ = VDD − I·R`. Then

```
t30→70 = R·C · ln[(V∞ − 0.3·VDD)/(V∞ − 0.7·VDD)].
```

Here `RC = 231 ns`. The thresholds are 0.9405 V and 2.1945 V in **every** row:

| Load in addition to 100 pF | Final high | 30–70% rise | Meets 200 ns? |
|---|---:|---:|---|
| No leakage (original control) | 3.1350 V | 195.725806 ns | Yes |
| Constant 20 µA sink | 3.0888 V | 202.446280 ns | No |
| Resistive leakage to ground, 173.25 kΩ | 3.09375 V | 199.048868 ns | Yes |

The shunt is a comparison model, not a proposed BOM change: it draws no more than 20 µA even at the top supply rail, but less current through the thresholds. Both load laws are consistent with the static budget. With the constant sink, 200 ns after crossing 30%, the model reaches 2.184979 V, **9.521 mV short** of 70%. Using 70% of the reduced final high would hide this miss. At fixed R, C and supply, solving for exactly 200 ns gives a constant sink of **12.8850 µA**. That number diagnoses the limited headroom, not a revised leakage requirement. In this model a larger constant sink slows the rise because it reduces net charging current at every voltage.

## Consequence for G5.03

Do not infer the 200 ns project transition budget from pull-up tolerance, load and static leakage alone. For an installed timing claim, supply revision-bound pad/translator/peer leakage versus voltage and operating conditions with actual total line load, or qualified line-level 30–70% timings over the claimed envelope on SCL and SDA. Include probe load and the reference bus voltage. A fixture that measures within 200 ns may still qualify. The existing independent rise-time requirement already excludes slower fixtures: this result concerns the **sufficiency of component assumptions**, not a compliant fixture somehow violating its own measured limit. No aggregate I²C deadline, pad fault, or byte error follows from this one calculated rise.

[Inputs and hashes](inputs.json) · [Calculated values](result.json) · [Independent review](independent-review.md) · [Command record](commands.json). From this directory, `python3 -B check.py --require-project-rise` returns 2 for the constant-current example; `python3 -B check.py` reports the same numbers and returns 0. No RTL, constraint, contract or component value changed. No simulation, board access or physical run. G5.03 remains open.
