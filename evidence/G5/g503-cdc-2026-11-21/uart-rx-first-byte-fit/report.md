# First byte received without a peer delay on a separate B17 UART program

**Six directed tests passed.** With the same P0 waveform that made the [preceding program](../uart-first-start-readiness/report.md) store `40` instead of `01`, the new program stored `01` and read back all 16 bytes correctly. It also received the complete message when the peer started half a clock after the final START-OK transfer, before the internal RUN edge. Neither test added a guard interval.

| First start (clocks from internal RUN) | Terminal | Clocks from internal RUN | Terminal RX |
|---|---|---:|---:|
| +0.5, same walking vector as the failed control | DONE/01 | 27783 | 16 |
| −0.5 (final START-OK+0.5), same vector | DONE/01 | 27782 | 16 |
| +1000.5, delayed walking vector | DONE/01 | 28783 | 16 |
| +199976.5, late start including byte `96` | DONE/01 | 227759 | 16 |
| No start | FAULT/11 | 201960 | 0 |
| +1000.5, one `A5` then silence | FAULT/11 | 239950 | 1 |

**What changed.** In the 256-byte [assembled image](image/), six binary bytes in rows 0, 2 and 10 differ from the preceding program. A separate startup WAIT checks for low at RUN+38 rather than +76. It requires 117 elapsed low clocks (118 observations) before setup, rather than 155 after setup. The steady-state WAIT remains 155. The two paths reach the shared data sampler at the same offset from their first observed low: `117 + 3×19 = 155 + 19 = 174`. The deadlines remain absolute at 201960 and 239950. CRC `1f6d`, SHA-256 `e6c9004bc8e2e46df659433df4e24b91c8cc32ef91702ce15497e2138ba5f111`. The parent independently rebuilt the binary, hex, row file and listing and passed the G3 raw-row validator. No changes to B17 or its golden images.

**What was checked.** The accepted final START-OK and internal RUN edges were 1126 and 1127. In the formerly failing test the first WAIT accepted at RUN+155. The eight shifts from +299 to +1517 were in the intended data cells; `01` committed at RUN+1645 during its own stop. The full [raw pin and host trace](capture/after_run.log) has the exact same P0 transition sequence as the saved failure. All 65 transmitted bytes over the six tests matched the decoded P0, RX writes, settled RAM and post-terminal READ_RX; there is no READ_RX for the empty prefix. The parent rescored the saved traces and independently checked all 262 CRCs (131 request/reply pairs). The old control still scores exit 2 offline; it was not resimulated. Silence fault times from final START-OK were 10.099060 ms and 11.998750 ms at the specified minimum clock. [Detailed table and timings](capture/report.md); [commands and exit codes](suite/attempt1.log). One compile and six serial native runs on unchanged seven-file RTL; no retry or hardware access.

**Limits.** These tests use clean adjacent 8N1 frames on P0, 174 clocks per cell, with the input idle high before arming. They do not qualify the workload’s P1 pin assignment or prove all allowed baud, jitter and start phases. In particular, the program cannot tell when the pin first fell during the nearly 39 clocks before its first observation; the workload’s start-phase budget is only about 10.9 clocks. A WAIT for stop-high does not prove that a malformed stop is rejected. See [program timing](image/design.md) and the [independent review](independent-review.md). This directed receive result neither supersedes the frozen golden’s failures nor accepts G5.03, waives a requirement, or qualifies ASIC pads.

**Offline verification:** from this directory run `python3 -B suite/score.py capture after_run` (or another case from [the suite](suite/README.md)); exit 0 is the strict pass. `sha256sum -c manifest.sha256` verifies retained artifacts. No board is needed or authorized.
