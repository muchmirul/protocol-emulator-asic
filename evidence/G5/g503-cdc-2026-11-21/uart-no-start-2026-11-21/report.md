# G5.03 — UART RX no-start boundary replay

**G503-20261121-uart-no-start-deadline · 2026-11-21T05:11:30Z · OPEN.** This digital replay confirms the no-start timing gap predicted by the [peer deadline audit](../timeout-bounds-2026-11-21/peer-limit-audit-2026-11-21.md). Frozen B17 (`57c21a7`), no product or requirement change.

The TT user-module wrapper loaded the unchanged normal 256-byte UART RX image from G5.01 `h3-peer-pause` through BEGIN, 16 WRITE frames, COMMIT, ARM and START. The payload is byte-identical to the retained G4.01 normal RX golden (`b7f6bbb9…0396`, image CRC `d57a`). The RX input was continuously high with a running ideal 20 MHz clock and no further host traffic before the measured boundaries. Raw replies were decoded and all 21 CRCs recomputed independently. All seven frozen source hashes match the manifest before and after; the runner uses hash-verified scratch copies. No internal signal was forced.

| Observation | Result |
|---|---|
| Final START-OK response nibble accepted | Clock edge 1,126: core START asserted, RUN still low |
| Actual core RUN entry | Edge 1,127: RUN high, elapsed count zero |
| +202,000 clocks from either epoch | Still RUN; idle wait at PC `0x30`; no DONE, FAULT, received bytes or OE |
| +240,000 clocks from either epoch (12 ms nominal) | Same: still RUN, reason `0x00`, RX count and OE zero |
| +240,025 from core RUN | Same, beyond the +240,024 cycles corresponding to 12 ms at the stated maximum 20 MHz +100 ppm |
| Tail wire STATUS | RUN (`5`), flags `0x01`, reason `0x00`, RX count 0, elapsed 240,033 |

The one-edge START/RUN difference is real in this digital path and cannot account for either miss. `docs/workloads.md:61–64,85–87` defines first-start observation at 202,000 ticks and completion or fault within 12 ms of arming. An indefinitely silent peer is outside the successful-transfer envelope; this is a test of bounded failure, not an expectation that B17 receive traffic that never arrived. The unchanged load neither terminated nor faulted by the nominated boundaries. The programmed limit was observed armed at 1,048,574 ticks, consistent with the static image audit. **Its eventual expiry was not simulated**; do not confuse this with the independent 2,000,000-tick watchdog or host no-progress timer.

Reproduce from the work repo with `python3 -B evidence/G5/g503-cdc-2026-11-21/uart-no-start-2026-11-21/run_uart_no_start.py /tmp/<new-empty-dir>` and the frozen files at their manifest paths. [Bench](tb_uart_no_start.sv), [raw log](results/native.log), [decoded observations/source receipt](results/observations.json), [run summary](results/run-summary.log). The single capped replay took 14.67 s and 17,860 KiB peak RSS; Icarus 12.0, Python 3.12.3. No waveform dump, full expiry run, formal job or physical build.

This is a mismatch for the **retained load on frozen B17**, not proof that no conforming load can be made on the generic hardware. Return the result for owner review as a loaded-control/workload issue, distinct from D07 reset/deselect, first-edge STOP, and FAULT image invalidation. A proposed replacement must reconcile no-start, missing-later-frame, break/invalid-stop, bit order and permitted late valid starts before it can claim this workload. No replacement is authorized by this report. G5.03 stays open; no held-out selection, approval, physical qualification or release follows.
