# Frozen B17 UART RX: one valid frame followed by silence

**The receiver stored `0xA5` once, but the normal 16-byte receive program neither completed nor faulted by the 12 ms deadline.** This is a failure of the missing-later-frame requirement in [workloads §4.3](../../../../docs/workloads.md), not a failure to receive the first byte. The [earlier no-start test](../uart-no-start-2026-11-21/report.md) received zero bytes.

The test used the frozen `tt_um_g3_c128_256` top (`baseline-hw-v0.1`, `57c21a7`) and the normal 256-byte G4.01 image, SHA-256 `b7f6bbb9b2cb6b65c45a64b2109956cbea5771d64e7ad205fa6aa2fa5c017396`, CRC `d57a`. All 7 RTL hashes matched the freeze manifest before and after the run. BEGIN, 16 WRITEs, COMMIT, ARM (TX 0, RX capacity 16) and keyed START were issued through the host interface. No DUT signal was forced. The ideal 20 MHz clock ran continuously; the top stayed selected, with no reset, STOP or host request during the timed interval.

The final START-OK nibble transferred at edge 1126. RUN began at edge 1127 with zero elapsed ticks. After 50.025 µs the peer sent one legal 8N1 frame at 174 clocks/bit on `uio_in[0]`, the input this load actually samples, not the documented RX alias P1. The raw P0 cell centers decoded to `0 | 1 0 1 0 0 1 0 1 | 1` (start, least significant bit first, stop). At RUN+2608 the only RX write committed `A5` to address 0; RAM[0] then held `A5` and the count rose from 0 to 1. The line stayed high after the stop bit. No further starts or commits occurred through edge 241203. `A5` reads the same in either bit order, so this test isolates timing; it does not verify general bit order or the documented pin assignment.

| Edge | From final START-OK | From RUN entry | Observed state |
|---:|---:|---:|---|
| 241126 | +240000 | +239999 | RUN, no DONE/FAULT, reason 00, RX count 1, OE 00 |
| 241127 | +240001 | +240000 | Same: nominal 12 ms from RUN entry |
| 241152 | +240026 | +240025 | Same: one clock beyond 12 ms even at 20 MHz +100 ppm |

At each boundary the core was waiting for the next start at PC `0x30`, with its programmed limit 1,048,574 still armed. **Eventual expiry was not measured.** Settled RUN edges were monitored for an earlier terminal, reason, read or asserted output enable. Tail wire STATUS independently reported state 5 (RUN), flags `01`, reason `00`, capacity 16, count 1 and elapsed 240033; its CRC was `4a55`. The parent independently decoded the P0 waveform, all 21 reply CRCs and the STATUS fields. Byte storage is an internal observation, not a host READ_RX while running.

[Raw trace](capture/native.log) · [Decoded observations and hashes](capture/observations.json) · [Independent source review](source-review.md) · [Fixture](tb_uart_missing_frame.sv) · [Manifest](manifest.sha256). One compile and one native simulation, no retries. VVP exit 0, 14.45 s, peak RSS 8408 KiB under 20 s / 512 MiB caps. Exit 0 means the checker reproduced the miss. Replay from this checkout using `python3 -B evidence/G5/g503-cdc-2026-11-21/uart-missing-later-frame/run_uart_missing_frame.py /tmp/<new-empty-directory>` with the pinned freeze-manifest source paths present. No RTL, image or timing constants changed. No board, ASIC pad, other load or general UART qualification is implied.
