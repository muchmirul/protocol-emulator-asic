# Candidate D07: five selected G5.01 regressions and the START/STOP boundary

All five selected **host-level RTL fixtures** passed on candidate `27a4448` (Icarus 12.0; 50 ns clock, one process at a time, 20 s and 512 MiB per invocation). We did not run the full seeded sweep. No changes to RTL, fixture acceptance, timing constants or images. `baseline-hw-v0.1` remains at `57c21a7`.

| Fixture | Frames | What the run showed |
|---|---:|---|
| h1-midload | 30 | After reset during load, STATUS frame 7 reported EMPTY with all remaining result bytes zero. Only a fresh UART program ran. |
| h1-spi-midrun | 45 | Reset interrupted a live SPI run. After reset: no RUN, DONE, FAULT, elapsed ticks, consumed TX, RX or reason. Fresh SPI completed in 5,049 ticks. |
| h1-uart-midrun | 44 | Same interruption-state check; fresh UART completed in 29,113 ticks. |
| h1-i2c-midrun | 45 | Same interruption-state check; fresh I²C completed in 27,971 ticks. |
| h5-afterstop | 26 | Framed STOP **after** a UART terminal, not physical STOP during RUN. Subsequent ARM rejected with BAD_STATE; STATUS still reported STOPPED. No second start. |

**190 frames, 8 starts (three intentionally interrupted), zero response CRC errors.** Budget IDs were present in frame order. The mid-run checks required an actual RUN before reset and a cleared interruption record before the next START. The unchanged G5.01 checker also compared terminal and peer/result expectations. [Manifest](run-artifacts.json) binds the JSON scenarios, benches, source hashes and shell commands to these runs. Generic D05 `run-record.txt` wording comes from the archived checker; its default runner and VCD references do not describe this replay. Only the waveform dump line was removed from scratch bench copies to protect historical files; no VCD was requested or produced.

## Physical STOP immediately after the START reply

Both trials completed the last START response nibble. At that point the host reported RUN and asserted `core_start`, but the core was not yet running, no output was enabled, and the RX count was zero. On the next edge:

- **Without STOP:** the core started, enabled `OE=0b`, and accepted a fetch on the following edge (`ticks=1`).
- **With one sampled high STOP:** the host entered STOPPED with `reason=03` and `partial_rx=1` despite receiving zero bytes. There was no start, pin drive, fetch or elapsed tick; no delayed RUN appeared in the eight checked cycles after release. [Clean candidate log](post-start-run.log).
- **Sensitivity check:** a scratch copy omitted `core_start` from the partial-RX condition. It ran the control normally but failed at this specific collision (`partial=0`). [Expected failure](negative-drop-core-start-run.log). No candidate or frozen source was edited.

This complements, not replaces, the earlier test *on* the final response transfer: that transfer was cancelled there, so `partial_rx=0` was correct. Neither case establishes all exceptional ordering or full RX capacity safety. Next bounded test: host-visible image invalidation across STOP/reset, including refused stale START/ARM, successful fresh reload, and distinct checks for loader/buffer boundaries. No full integrated bounds proof, held-out protocol selection, physical sign-off or release authority.
