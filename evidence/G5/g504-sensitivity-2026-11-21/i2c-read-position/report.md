# B17 program-only read-position test

**The constant-flag image fixes the observed short read in all 36 positive transfers, but fails the SCL pulse-width guard in all 36.** It is not a replacement qualified for the project timing profile. No RTL or host ARM input changed.

The [old image](old-boundary/report.md) used an early SDA sample as a position marker: at 20 MHz, a target ACK at 999,999 ps returned both bytes, whereas 1,000,000 ps returned only `C3`. The high-phase A5 ACK was real in both. The three-clock negative control and earlier immediate-ACK timing passes remain unchanged.

## Separate constant flags (16 rows, 256 WRITE bytes)

In [program.json](constant-flag/program.json), row 8 sets the first-byte flag from constant zero. Row 12 sets the last-byte flag from constant one. The A5 ACK decision still reads SDA during the high phase. The controller's ACK and final NACK have distinct paths. Row 9 shifts eight real peer data bits per byte. Neither their values nor the delay on the target's ACK determines read position. A setup path also uses row 12 to prepare repeated START. Raw image SHA-256: `5b9ce8c093217a7c4a310614bba24959a726bdc2e2a744f70ef2bf2cf858533f`.

| Cases | Pin and host result |
|---|---|
| 36 positives | 3 actual clock periods × 2 peer streams × 6 target ACK delays. Target-only ninths after `A4`, `3C` and `A5`; controller-only ACK after byte one, final NACK released by both; true STOP. Host READ_RX `C3 69` or `3C 96`; DONE/01, TX/RX 2/2, 10,018 ticks throughout. |
| 9 refusals | At each of the three clocks: NACK write address, payload, or read address. STOP, no extra data byte; DONE/02, TX 1/2/2, RX 0; 2,302/4,144/6,364 ticks. No READ_RX requested. These are functional checks, not timing passes. |

Core periods were 50,005, 50,000 and 49,995 ps. Measured A5 ACK latency after SCL fell: 1 ps, 20 core ticks minus 1 ps, exactly 20 ticks, 2,000,001 ps, 3,000,000 ps, and 3,450,000 ps. The target fixture's initial 1 ps is included. All met 300 ns setup. The 3.45 µs stimulus tests interoperability beyond the project maximum of 3.0 µs. All 981 response frames passed the bench CRC check. The bus checker independently checks open-drain resolution and both owners, including masked handoffs on changed-read. The bench checks packed STATUS and READ_RX against the waveform. All six frozen source hashes are checked on each assembly/simulation. Host vector: TX `A4 3C`, RX cap 2; address `A5` literal. The raw image, not the 263-byte container, is loaded in sixteen WRITEs.

## Timing failure despite correct data

All 36 two-byte traces had **one short SCL low and two short SCL highs**. At 20 MHz: 4.000 µs high after payload ACK, 4.050 µs low before the repeated-START setup rise, and 3.450 µs high after final NACK. Project minima are 4.200 µs high and 4.900 µs low. All 43 measured intra-leg periods passed (10.100–10.350 µs at 20 MHz). At 3.45 µs latency there was one additional `tVD_ACK` failure from the target stimulus, not from the controller. Passing the frequency check alone would have hidden the three width failures. Retiming must allow for different fetch/retirement paths into repeated START and STOP, rather than slowing every bit indiscriminately.

A different [SCL-marker image](scl-marker-control/program.json) also returned `C3 69` with a 3.000 µs ACK, at 20 MHz only. It sampled previously observed SCL at shared-ninth entry instead of early peer SDA. TX and RX predecessors left SCL in different states at that point. DONE/01, 2/2, 10,257 ticks. Its two failures were **11.300 µs periods** ending at the controller's first read ACK and final NACK (project maximum 10.526315 µs). It has no clock or peer matrix. Keep this distinct from the constant-flag and old-image results.

## Reproduction and limits

From this directory, use a new output path: `python3 -B matrix.py /tmp/new-b17-read-position constant-flag/program.json`. Exit zero means the functional assertions passed and timing was **measured**, not that timing passed. Compare the emitted `summary.json` with [the retained summary](constant-flag/summary.json). The ZIP contains 45 raw VCDs, benches, target variants, native run/compile logs, and 36 complete timing/ACK reports. For the separate SCL-marker, run `python3 -B simulate.py /tmp/new-scl-marker scl-marker-control/program.json --extra-ps 2999999` then `python3 -B timing.py /tmp/new-scl-marker/trace.vcd --out /tmp/new-scl-marker/timing.json` (expected timing exit 1). `manifest.sha256` covers the new scripts, images and captures. No stretching, pads, analog margin, wire faults, other rates/lengths or held-out workload tested. No change to B17, gates, owner decisions, or physical-board disposition.
