# Frozen B17: first ARM and maximum-size reload timing

On the frozen B17 top (`baseline-hw-v0.1`, `57c21a7`), a 256-byte reload with 16 fresh TX bytes finished internally at T+276. The first response nibble had already transferred at T+1. T is the rising edge accepting the final ARM_DATA request nibble. This directed simulation used a continuously running 20 MHz clock, an always-ready response receiver, and no reset, deselect or STOP during service. No RTL or timing constants changed.

| Event relative to T | First ARM after COMMIT | Reload ARM after DONE |
|---|---:|---:|
| First response-valid, settled after the edge | T | T |
| First response transfer, sampled on the edge | +1 | +1 |
| Core samples ARM; action_done high after edge | +19 | +276 |
| Final response nibble transfers; H_READY high after edge | +21 | +278 |
| Earliest edge eligible to accept a new request | +22 | +279 |

The core sampled BEGIN at +2, all 256 image writes at +3…258, the 16 new TX writes at +259…274, and SEAL at +275. The checker verified addresses, data, acceptance counts and core arm, not just elapsed time. The host transferred the first eight nibbles at +1…8 and held back the final CRC byte until action completion. Each of the two subsequent runs reached DONE/01 in 5,049 RUN ticks, returning its own 16-byte payload. All 27 request and 27 reply CRCs checked. In the same trace, each full WRITE completed internally at +17 and both 16-byte READ_RX actions at +18. The source review's backpressure examples are predictions, not additional measured runs; there is no unconditional host response-drain deadline.

[Source-derived timing](source-review.md) · [Measured result](capture/result.json) · [Pre/post-edge trace](capture/edges.csv) · [Decoded host transcript](capture/transcript.json) · [Independent earlier first-ARM pin decode](archive-first-arm/decode.log). The parent also checked the reload write addresses, bytes and offsets directly against the image and second ARM payload, and recalculated all frame CRCs. This does not address the known reset/STOP, UART, or installed-pad findings or close G5.03.

To reproduce without writing into the repository, copy `bench/` to a scratch directory and run its `replay.sh` with `SRC` set to the absolute path to `evidence/G5/glasgow-c3-planning/spi-loopback/sim` in this checkout. The runner uses a fresh output directory and verifies frozen inputs before compiling. To decode the older first-ARM wire trace only, run `python3 -B archive-first-arm/decode.py "$SRC"`.
