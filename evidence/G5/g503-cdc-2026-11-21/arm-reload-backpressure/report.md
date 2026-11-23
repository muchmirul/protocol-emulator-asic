# A stalled host reply did not delay the maximum ARM reload

**Frozen B17 finished the reload at T+276, before transferring any reply nibble.** T is the rising edge accepting the final ARM_DATA request nibble (edge 6433). The 20 MHz clock kept running; there was no reset, deselect or STOP. The receiver kept R_READY low from dispatch through T+276, then continuously high. The [always-ready control](../arm-reload-service/report.md) used the same image size and TX count.

| Event, in clocks from T | Always ready (saved control) | Ready first sampled high at +277 (new run) |
|---|---:|---:|
| First R_VALID, settled after edge | 0 | 0 |
| First response nibble transferred | +1 | +277 |
| Internal action done, settled after edge | +276 | +276 |
| Final response nibble transferred | +278 | +286 |
| Next request eligible | +279 | +287 (first START nibble accepted) |

The first offered nibble stayed at zero without advancing the serializer. The core sampled BEGIN at +2, all 256 ordered image writes at +3…258, all 16 fresh TX writes at +259…274, SEAL at +275, and ARM at +276. The ten reply nibbles transferred on consecutive edges +277…286 (`a0 00 00 00 71` as bytes). Both executions reached DONE/01 at 5049 RUN ticks. The second READ_RX returned `b0` through `bf`, distinct from the setup run. All 27 requests and 27 replies had valid CRCs. This checks the predicted finite stall, not successful drain under arbitrary backpressure or clock loss. G5.03 remains open.

One native run, exit 0, 1.15 s, 20 s / 512 MiB limits and an exclusive nonblocking shared lock. No board access, new timing constant, RTL change, internal force or replay of the archived control. [Pre/post edge trace](capture/edges.csv), [transcript](capture/transcript.json), [result and seven frozen RTL hashes](capture/result.json), [actual commands](capture/commands.log). The parent independently checked the stable offer, completion, drain/next START edges and all 54 CRCs; the saved trace rescored without simulation. To verify from `capture/` on the evidence host: `python3 -B ../bench/check.py /home/dev/protocol-emulator-asic-qwen/evidence/G5/glasgow-c3-planning/spi-loopback/sim`.
