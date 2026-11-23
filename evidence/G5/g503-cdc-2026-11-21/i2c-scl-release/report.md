# Does the addressed I²C program wait for SCL to rise?

**No.** This B17 program times the STOP from the command to release SCL, not from the observed SCL rise. The two events coincide in every saved trace because the fixture cannot hold SCL low. A permitted stretch at this one release is enough to miss the project's STOP setup time.

## Measured on the no-stretch fixture

The [checker](audit.py) examined all 45 [direct-input TT-top captures](../../g504-sensitivity-2026-11-21/i2c-phase-fit/captures/tt-stable.zip). It reconstructed the 256-byte image from the 16 generated WRITE frames in each fixture, checked each CRC and compared the bytes with the archived binary. All used the separate stable-sample program on frozen B17. It then matched every falling edge of controller SCL output enable during RUN to a rising edge of resolved SCL. **1,866 of 1,866** matched at the same 1 ps timestamp. There were 47 releases on each of 36 reads, and 10, 19 or 29 on the three refusal paths at each clock corner. These counts include releases used for repeated START and STOP, not just bit clocks. The peer never enabled an SCL driver.

On the nominal completed read, SCL rose when the controller released it at **558.325 µs**. SDA rose at **563.325 µs** while SCL was high: the STOP setup was **5.000 µs**. Across the three actual periods (49,995, 50,000 and 50,005 ps), STOP setup was always exactly 100 clocks. The nominal wire result and `DONE/01` with TX/RX 2/2 are unchanged.

## Why a legal stretch changes the answer

The raw records have nine PHASE rows; both gate fields are zero in all nine. The only scalar operations are ROUTE and two ENDs. There is no WAIT or configured limit for a delayed SCL rise. In [frozen `g2_c128.sv`](../../glasgow-c3-planning/spi-loopback/sim/rtl/g2_c128.sv), lines 263–300 and 417–423, gate zero starts the phase from entry rather than from an observed pin transition. Specifically, row 14 releases P0 (SCL) at phase-1 entry. It releases P1 (SDA) on exit 100 clocks later. Its branch checks the RX count against capacity, not SCL. On the completed read it selects row 15, END/01. See the [independent source and endpoint check](source-review.md).

| Nominal final STOP, with the target already holding SCL low | SCL rise → SDA rise | Standard minimum 4.000 µs | Project minimum 4.200 µs |
|---|---:|---|---|
| No hold beyond controller release (**measured**) | 5.000 µs | Meets | Meets |
| Target releases 1.000 µs later (**derived**) | 4.000 µs | Meets exactly | Short by 0.200 µs |
| Target releases 1.250 µs later (**derived**) | 3.750 µs | Short by 0.250 µs | Short by 0.450 µs |

Both hypothetical holds are within the [workload](../../../../docs/workloads.md) (§§6.1–6.4), which includes STOP waits. Only the last SCL release changes; SDA remains stable low until the scheduled release, and otherwise we use the ideal wire model. SDA still rises while SCL is high. Thus the edge still has the form of a STOP, but the setup interval is too short. **Neither stretched waveform was simulated or measured.** The 22,000-edge timeout, acquisition, analog/pad behavior, and the complete 52.805264 ms workload budget are separate claims. See also the [first START audit](../i2c-first-start/report.md).

## Acceptance check for a correction

Keep the idle-bus and no-stretch reads as controls. For a candidate claiming stretch support, a target must be able to keep SCL low after the controller releases it. Score the resolved SCL rise to the SDA STOP edge (≥4.200 µs here), and verify that the earlier release command cannot complete STOP while the line is low. Separately check release-to-recognition expiry at 22,000 edges, including equality, terminal reason and released outputs. Passing the final STOP test alone would not show protection on data, ACK or repeated START clocks. No corrective revision, new simulation, or board access was part of this audit.

Reproduce from the repository root: `python3 -B evidence/G5/g503-cdc-2026-11-21/i2c-scl-release/audit.py`. [Result](result.json) separates observed endpoints from derived intervals. [Command and input hashes](command.json). Exit 0 checks consistency of the retained evidence, not stretch compliance. No constant, RTL, golden, or gate status was changed.
