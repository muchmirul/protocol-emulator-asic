# B17 I²C fit: what the nominal run demonstrates

**One combined transaction fits, but its waveform misses Standard-mode timing.** The 16 WRITE payloads in `runfit1/tb.sv` reproduce all 256 bytes (16/16 rows) of `combined.bin`, SHA-256 `d6f7fdac886775f15492cae850ecb0a4e107bb96d03077b23ad332d3d3cd7cff`, assembled from the repository `i2c-program-fit/program.json`. `decoded.json` names the matching `trace.vcd` SHA-256 `5bba7ee2…`. On ideal pulled-up pins at 20 MHz: START, A4 ACK, 3C ACK, repeated START, A5 ACK, C3 controller ACK, 69 controller NACK, STOP. `READ_RX` returned C3 69; DONE reason 01, TX=2/RX=2, 9,927 ticks. This is address 0x52, one write payload and two read bytes, not the full workload.

| Raw pin measurement (nominal, no stretch) | Comparison with `docs/workloads.md` §6 |
|---|---|
| 14 SCL falls coincide with SDA changes (7 rises, 7 falls); e.g. SCL falls as SDA rises at 59.525 µs. | Zero digital separation; not “SCL confirmed low before SDA transition.” The peer gives the SCL edge precedence on ties. Correct bytes do not establish pad-threshold ordering. |
| START at 56.525 µs; first SCL fall at 59.525 µs: 3.000 µs hold. | Below both the Standard project guard (4.2 µs) and protocol minimum (4.0 µs). |
| Of 43 consecutive SCL rise-to-rise periods **within** the two legs (data and ninth clocks only), 35 are 10.000 µs; 8 are 10.950–13.950 µs. | The latter miss the project’s no-stretch Standard window of 10.000–10.526316 µs. The 10.000 µs periods have no fast-clock margin. No Fast-mode profile (2.500–2.631579 µs) was exercised. |

The fixture starts on a free bus and the target cannot pull SCL low. All PHASE gates are zero. The run does not demonstrate acquisition, observed-high timing under stretch, the 22,000-tick timeout or safe release on stuck bus. It measures no electrical thresholds, rise/fall times or spike rejection.

**Next bounded digital test:** Keep the same combined transfer and target, with no stretch, and add a Standard-mode checker on resolved pins: strict controller SDA-after-SCL-fall ordering for data transitions, START hold and per-period limits. Use this trace as a known failing control. Test whether a revised program can pass those checks at nominal and ±100 ppm in 16 rows **without** losing the byte/ACK/STOP transcript or host readback. Record the first failing edge if it cannot. This isolates scheduling from target behavior and pad qualification; it is not REQ-011 closure.
