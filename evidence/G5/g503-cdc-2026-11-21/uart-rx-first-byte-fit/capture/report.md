# Integrated TT-top directed UART simulation — pinned first-start image

Image SHA-256 `e6c9004bc8e2e46df659433df4e24b91c8cc32ef91702ce15497e2138ba5f111`, CRC `1f6d`. Raw capture: `/tmp/g503-uart-first-fit-3919czce/capture`. One command: `cd /tmp/g503-uart-first-fit-3919czce && python3 -B suite/run.py capture >suite/attempt1.log 2>&1`. See `../suite/attempt1.log`, `inputs.json` and per-step `*.cmd`, `*.time`, `*.exit`, `*.log`; scorer JSON is each `*-score.log`. Shared exclusive flock, 20 s/512 MiB per tool invocation. Frozen seven-file B17 RTL, real TT nibble load/ARM/START, full post-terminal STATUS, then READ_RX(0,count) if count > 0.

| Case | First P0 fall from START-OK / RUN | First terminal | RX count | Clocks from START-OK / RUN | ms from START-OK at exact fmin | Verified host CRCs |
|---|---:|---|---:|---:|---:|---:|
| after_run | 1.5 / 0.5 | DONE/01 | 16 | 27784 / 27783 | 1.389339 | 44 |
| after_start_ok | 0.5 / -0.5 | DONE/01 | 16 | 27783 / 27782 | 1.389289 | 44 |
| delayed | 1001.5 / 1000.5 | DONE/01 | 16 | 28784 / 28783 | 1.439344 | 44 |
| late | 199977.5 / 199976.5 | DONE/01 | 16 | 227760 / 227759 | 11.389139 | 44 |
| idle | idle | FAULT/11 | 0 | 201961 / 201960 | 10.099060 | 42 |
| one | 1001.5 / 1000.5 | FAULT/11 | 1 | 239951 / 239950 | 11.998750 | 44 |

**Six of six strict passes.** 65 transmitted bytes matched across P0, sampled bits, write, RAM and READ_RX; 262 captured request and response CRCs verified. Late start at 9.999875 ms from START-OK; idle and one valid A5 then silence had 39 and 25 clocks to spare relative to their respective START-OK observation deadlines.

For the former failing case the first row-10 WAIT observation was RUN+38, acceptance +155; the first eight shifts sampled at +299,473,647,821,995,1169,1343,1517. First byte 01 committed at +1645 during its own stop cell (absolute edge 2772). First and last data cells and all intermediate cells were sampled; the offset-0 write, settled RAM and terminal READ_RX all matched the P0 decoder. The remaining 15 offsets also agreed. The accepted START-OK and settled RUN edges were 1126 and 1127. No prior image was rerun.

The receiver used P0 and a continuous rounded 19,998,000 Hz clock (50,005,000 fs simulated period), 174 clocks per cell, no inter-frame gap or jitter. This sampled six inputs on the new program only. It does not qualify other phases, baud/jitter corners, malformed stops, P1 routing, pads or silicon. The Glasgow hold was respected; only local host processes ran. No RTL, repository, Notion or guard changes, no retry.
