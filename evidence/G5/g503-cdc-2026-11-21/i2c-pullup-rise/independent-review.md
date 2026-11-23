# I²C pulled-up line: independent arithmetic review

**Finding.** The 35.417–195.726 ns estimate includes R and C tolerances but sets released-line current to zero. It does not establish that the selected 20–200 ns requirement follows from those component ranges plus the stated high-state leakage budget. A compliant fixture must *also* pass the edge requirement; the witness below passes the component and leakage assumptions but not that independent edge limit. This is not a measured fixture failure.

## Sources and strongest contrary evidence

- `docs/workloads.md` §§6.2–6.4, especially lines 164, 177, 189–195 and 213–215. The thresholds are 0.3 and 0.7 of **supply**, not of the final line voltage. Fast-mode allows 20–300 ns; the project selects 20–200 ns. The 20 µA limit is total **high-state** leakage **per line**. The cited 46.2 mV is a DC drop, not a timing bound. The low-driver current at VOL refers to the actively asserted line, not the released-line leakage. §6.4 uses 200 ns as a conditional timing allocation.
- `evidence/G1/specification-2026-10-16/timing-values.json:256–281` separates predicted rise, selected rise and total high-state leakage. Its `validate_specification.py:47–52` computes `.8473*R*C` and explicitly labels its scope “ideal RC estimate, qualification still required” (read, not run); `integration-review-findings.md:33` also calls this ideal. The archived `source-excerpts/nxp-um10204-table11.txt:4,23` confirms thresholds and Fast-mode rise. No cited G1 fixture data supplies an aggregate dynamic I–V curve or a smaller guaranteed sinking current in the threshold interval.
- Contrary to an *unconditional failure* reading: `docs/workloads.md:3–8,193–195` and `docs/interfaces.md:162–164` explicitly retain qualification of leakage, VOL, edge times, load, pads and translators. Those caveats and the separate pin-level pass/fail limit prevent describing the example as a counterexample to a claim of already qualified hardware.

## Derivation and control

Use an ideal supply, lumped R and C, released open-drain drivers, and positive aggregate current I sinking from the line. A roughly constant small sink over the interval models e.g. combined leakage of two released devices (~10 µA each); no such current is assumed measured. Constant current outside the interval is unnecessary for the result. From `C dv/dt=(VDD-v)/R-I`, set `E=VDD-I R`. For `E>0.7 VDD`,

`t30→70 = RC ln[(E-0.3 VDD)/(E-0.7 VDD)] = RC ln[(0.7 VDD-IR)/(0.3 VDD-IR)]`.

With `I=0`, this is exactly `RC ln(7/3)` (rounded coefficient 0.8473). For positive I it increases with R, C and `IR/VDD`; the slow corner uses 2310 Ω, 100 pF and **3.135 V**. Then `RC=231 ns`, `V30=0.9405 V`, `V70=2.1945 V`. To give example crossing times relative to release only, choose `v(0)=0.4000 V` and continue each sink model from release onward, so `t(v)=RC ln[(E-v(0))/(E-v)]`. The threshold difference is independent of that starting level.

| Sink | E (V) | t30 (ns) | t70 (ns) | Difference (ns) | Against 200 ns |
|---:|---:|---:|---:|---:|---|
| 0 µA | 3.1350 | 50.861 | 246.587 | 195.726 | pass |
| 10 µA | 3.1119 | 51.346 | 250.372 | 199.026 | pass |
| 20 µA | 3.0888 | 51.841 | 254.287 | 202.446 | miss by 2.446 ns |

The 20 µA witness reaches valid high, stays within the stated 46.2 mV DC drop, and its rise is below the 300 ns standard maximum. It exhausts the project's 4.274 ns ideal margin. Nothing here implies all timing obligations pass or fail.

At this corner let `q=exp(200/231)` (times in ns). Solving the threshold-time equation gives `Imax=(VDD/R)[(0.3q-0.7)/(q-1)]=12.8850095 µA`. This is the maximum **constant** sink for 200 ns. A pointwise upper limit of that value across the thresholds is also sufficient under the same RC assumptions, by comparison of instantaneous charging currents. It is not a necessary limit on peak current for a nonconstant sink, and it is not a new requirement.

## Why unknown I–V matters

If 20 µA bounded the sink at *every* voltage during the rise, the 20 µA constant sink gives the slowest rise in that class. If it applies only at high state, neither a worst-case dynamic bound nor a unique waveform follows. The same constant sink still satisfies that DC limit, so absence of an I–V curve does not refute the witness to **insufficient arithmetic**. Conversely a fixture may pass even with appreciable high-level leakage: for example, a 173.25 kΩ shunt to ground sinks at most 20 µA up to the maximum 3.465 V supply. With the same pull-up and 100 pF it gives `E=3.09375 V`, `Req=R||Rsh=2279.605 Ω`, and `t30→70=199.049 ns` at minimum VDD. A passing profile is not proof of universal success either. Actual leakage polarity, voltage dependence, loading, conditioning and PVT behavior must be characterized or bounded to support a fixture claim. The 200 ns path budget need not change if the qualified fixture meets it.

Local source inspection and closed-form arithmetic only. No project files, constants, tests, simulations, board work, builds, or Notion actions were changed or run.
