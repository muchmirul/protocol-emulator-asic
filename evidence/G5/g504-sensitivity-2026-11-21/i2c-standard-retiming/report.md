# B17 Standard-mode pin retiming and delayed read-address ACK

**Immediate-ACK control passes. A target ACK within the same timing budget can still truncate the read.** This is a program result on the unchanged six freeze-checked B17 sources, not a general engine limit. Raw WRITE image: 16 records, 256 bytes, SHA-256 `b30ab33367211938c588d436cdf2769d63050d0ddbbacbe2e5deaf6fbfbf688c`. Neither the older `i2crs` image nor the first [functional, timing-failing control](../i2c-program-fit/report.md) was replaced.

With ARM `02 02 a4 3c` and literal read address `a5`, the immediate peer gave `S A4 ACK 3C ACK Sr A5 ACK C3 ACK 69 NACK P`; host READ_RX `c369`, END `01`, TX/RX `2/2`, 10,194 ticks. Peer-only complemented bytes returned `3c96` in the changed-read case. Write-address, payload and read-address refusals each gave STOP/reason `02`, RX0; TX counts 1/2/2, ticks 2465/4307/6540 respectively. `simulate.py` checks wire ownership and host results independently of `timing.py`.

| Core period (ps) | 43 rise-to-rise periods (µs) | Min complete low/high (µs) | Failed pin checks |
|---:|---:|---:|---:|
| 50005 | 10.101010–10.351035 | 5.000500 / 4.250425 | 0 |
| 50000 | 10.100000–10.350000 | 5.000000 / 4.250000 | 0 |
| 49995 | 10.098990–10.348965 | 4.999500 / 4.249575 | 0 |

Timing is measured on the nominal byte stream (`C3 69`) at each actual clock, not rescaled. See `captures/*_nominal/timing.json` for start, repeated-start, stop, SCL widths, driver ordering and data timing. The prior 256-byte control produces 25 failed measurements; intermediate `partial-retime` still produces five. These are counts of measurements, not independent defects.

## Single changed input: A5 ACK latency

At 50,000 ps/core clock only the target's pull-down for the read-address ACK was delayed by 2,000,000 ps after the normal 1 ps fixture settle. Same host testbench, image, other ACKs and target byte stream. On raw pins SCL fell at 355975000 ps, target alone pulled SDA low at 357975001 ps, SCL rose at 360975000 ps: **2.000001 µs valid-after-fall**, **2.999999 µs setup** (project max valid 3.0 µs, min setup 0.3 µs). The ninth clock really was ACKed. The controller entered RX, but released the ninth after `C3` instead of ACKing it. Actual: `S A4 ACK 3C ACK Sr A5 ACK C3 NACK P`. No `69`. STATUS DONE reason `02`, TX/RX `2/1`, 8367 ticks. Original two-byte READ_RX rejected `05`, length 0 with valid CRC; bench exit 1. No successful one-byte host read is claimed. `observation.json` records the resolved bits and owners, including STOP.

Row 8 uses an early low-phase sample to distinguish the target's read-address ACK from the controller's own read-byte ninth. The late target misses this position marker even though the subsequent ACK decision admits the read. Row 9 then takes the last-byte path too soon. Prefer explicit read-position state or dispatch separate from target ACK arrival; retest this exact case and boundary delays before claiming an improvement. No full REQ-011, Fast-mode, stretching, stuck-bus, analog/pad, general payload, or gate qualification.

Reproduce from this directory: `python3 -B replay.py /tmp/b17-i2c-retiming-new` with a fresh output path. It should exit 0 **only when the passes and expected failures reproduce**, including the failing delayed run. `replay.log` records a fresh successful run, not a delayed-ACK conformance pass.
