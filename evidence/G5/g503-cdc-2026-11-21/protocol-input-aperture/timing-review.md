# Independent review — frozen B17 protocol inputs

**Yes. A 48 ns low pulse on P1/SDA can enclose one clean nominal sampling edge at all three modeled corners.** That is an existence result at the digital macro pins, not a claim that every pulse is seen or that an I²C transaction changed.

I read the three `host-output-budget/models/*.lib` directly, verified their `inputs.json` hashes and compared them byte-for-byte to `phys-01/55-openroad-stapostpnr`. Each `uio_in[7:0]` bit has a `setup_rising` and a `hold_rising` group relative to `clk`, each with scalar rise/fall **data** constraints: 48 setup and 48 hold values, all in ns. Range over all eight bits and both transitions:

| Corner | Setup (min…max) | Signed hold (min…max) | P1 setup rise / fall | P1 hold rise / fall |
|---|---:|---:|---:|---:|
| Fast 1.32 V −40°C | 13.97848…14.81978 | −1.34978…−0.79816 | 13.99371 / 13.99559 | −0.86031 / −0.82203 |
| Typical 1.20 V 25°C | 21.39840…22.65266 | −2.08141…−1.25426 | 21.42262 / 21.42159 | −1.36360 / −1.29307 |
| Slow 1.08 V 125°C | 34.07663…36.10122 | −3.45141…−2.14624 | 34.11119 / 34.11422 | −2.30716 / −2.21035 |

At every corner the largest setup is bit 5 falling; the most demanding hold is the **largest signed** value, bit 3 falling. Negative hold marks a modeled earliest allowed change before the reference edge. It is neither a positive delay of that magnitude nor evidence of spike suppression.

**Witness.** Let nominal edges be −50, 0 and +50 ns. Start high, fall at −40, rise at +8, and remain high. The fall is 10 ns **after** the previous edge (safe for that edge’s fall hold) and 40 ns before the sampled-low edge (≥34.11422 fall setup). The rise is a positive 8 ns **after** that edge (safe for rise hold, whose largest P1 value is −0.86031) and 42 ns before the next edge (≥34.11119 rise setup). Thus high/low/high is permitted without either transition landing inside a sampled edge’s timing limits. No negative hold margin is needed to make the pulse fit.

**What was screened.** The saved step config selects `constraints/screening.sdc` for PNR and signoff, clock `clk`, period 49.9950005 ns. The hash matches `host-output-budget/provenance.json`. The SDC assigns **all nonclock inputs**, including all `uio_in` bits, delays of min 0/max 5 ns relative to that clock; no protocol exception. That gives ~44.995 ns from latest assumed launch-relative arrival to next capture, not 5 ns setup at capture. It uses 0.5 ns uncertainty, 0.15 ns clock transition and 5% timing derate. Each saved 1,000-path `max.rpt` actually lists bit 5 as a startpoint (984 fast, 748 typical, 728 slow); no protocol startpoint appears in the three top-1,000 `min.rpt` lists. Those truncated lists do not enumerate all arcs. Neither the screen nor the separate host contract bounds arbitrary external protocol phase.

**Limits.** B17 wires `uio_in` through `observed_pins` to combinational condition, phase-gate and source selection (`tt_um_g3_c128_256.v:20–26`, `g303_nibble_host.sv:141–148`, `g2_c128.sv:105–125,138–146,162–165`). There is no intervening synchronizer or multi-sample spike filter. Zero added stages is not zero delay. An enabled instruction would have to consume the low for a state effect. This is not evidence of an ACK, START, STOP or any other pin/protocol event. It defeats reliance on raw single-edge sampling for unconditional ≤50 ns **digital** spike rejection; it says nothing quantitative about metastability, installed pad thresholds/hysteresis, analog attenuation or bus pulse shape. Fast-mode rejection and a bounded pad+conditioning path remain separate obligations (`docs/workloads.md:185,215,243–245`). No design, test, hardware, tracker or repository changes.
