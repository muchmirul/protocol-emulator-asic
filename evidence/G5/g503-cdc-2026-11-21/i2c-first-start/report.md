# The addressed I²C image starts on the RUN edge

**In all 45 saved traces, the controller took the bus on the same edge that the core entered RUN.** It did not wait after RUN. Both lines were already high while the host loaded the image. That pre-existing idle time made the first START legal on this fixture; it does not show that the controller checks whether the bus is free.

## What the pins show

The [offline decoder](audit.py) reads the 1 ps VCDs in the [archived direct-input Tiny Tapeout suite](../../g504-sensitivity-2026-11-21/i2c-phase-fit/captures/tt-stable.zip). RUN is the rising edge of `uo[6]` (core running), not acceptance of the START command or its reply. START is the first resolved SDA high-to-low transition with SCL remaining high. P0 is SCL; P1 is SDA. The decoder settles all changes at one timestamp before comparing values. It checks that both parties had their drivers disabled throughout the known idle interval. At START, controller OE was `02`, pin value `00`, peer OE `00`, and resolved pins `FD`: only the controller pulled SDA low. The peer's START log is 1 ps later than the pin event in every case.

| Clock label (ppm) | Captures | First known high/high (ps) | RUN = first START (ps) | Known idle **before** RUN (µs) | Wait after RUN (clocks) |
|---|---:|---:|---:|---:|---:|
| -100 | 15 | 75,007 | 56,530,652 | 56.455645 | 0 |
| 0 | 15 | 75,000 | 56,525,000 | 56.450000 | 0 |
| 100 | 15 | 74,992 | 56,519,347 | 56.444355 | 0 |

The archive varies later peer responses (36 reads, nine address/data refusals); it does not vary initial ownership. Unknown power-up levels do not count as idle. There was no preceding observed STOP to time against the first START. A repeated START inside this exchange does not test fresh acquisition.

## Why there is no wait

The [source review](source-review.md) traces BEGIN → ARM → keyed host START → core RUN. BEGIN supplies `03 03 02 00` for allow, open-drain, initial OE and initial value. When the core accepts START, the pin block applies that policy **before fetching row 0**: SCL released, SDA low. Neither the host's START guard nor the core's start condition depends on SCL/SDA. Changing the delay in a subsequent row could not postpone this first pull. The ideal target can pull only SDA and starts released.

[Workload §§6.1–6.4](../../../../docs/workloads.md) requires both lines free and the Standard-mode project guard of **4.9 µs** (standard minimum 4.7 µs). [Reset/recovery §§4–5](../../../../docs/reset-recovery.md) specifies acquisition or `BUS_BUSY` (`12`) by the 22,000-edge boundary, distinct from the SCL-stretch wait. The pre-RUN idle exceeds 4.9 µs, so **no too-short idle interval was observed**. But the program has no acquisition guard before drive. From the RTL, an external low would not inhibit its SDA output enable: if SDA were already low, there might be no falling edge; if SCL were low, a fall on SDA would not be a START. Neither low-line case nor its timeout was simulated here. Do not credit the successful reads as evidence of busy-bus deferral, stretch handling, or pad timing.

## Reproduce

From the repository root run `python3 -B evidence/G5/g503-cdc-2026-11-21/i2c-first-start/audit.py evidence/G5/g504-sensitivity-2026-11-21/i2c-phase-fit/captures/tt-stable.zip`. Exit 0 means that the archived observations match this report, **not** that acquisition passed. [Results](result.json) include all VCD hashes, RUN/START times, ownership and image hashes. All cases used the separate 256-byte `stable-sample.json` image (SHA-256 `dd9112c3fe5c25ed3e8c92a5b70cdfdc9962553d8a0b958bb9ebf74e13b058dc`) on the frozen B17 RTL. No image, RTL, simulator, or board changes. G5.03 remains open.
