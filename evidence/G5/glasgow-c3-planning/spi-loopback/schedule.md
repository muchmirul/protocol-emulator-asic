# Glasgow C3: B17 SPI mode-0 loopback run schedule

Scheduled 2026-11-22T12:41:45.265Z (UTC). This is the first vector in the [Glasgow plan](../report.md). Timing below is a dependency order, not a board reservation.

| When | Owner / work | Exit evidence |
|---|---|---|
| Dispatched now | RTL simulation worker: frozen B17 with MOSI wired to MISO, original [mode-0 vector](../vector.json) and host requests. | Raw four-pin trace, 16 CS windows × 8 rising edges, MODE0 bytes and valid replies. READ_RX must echo the 16 TX bytes; STATUS must report END `01`, TX/RX `16/16`, `5049` ticks. The scripted MISO `80..8f` is **not** a loopback reference. |
| In parallel | FPGA operator: identify the existing wrapper/build owner, check for an active build, then plan or run one bounded offline iCE40HX8K fit. No ASIC flow or baseline edits. | Source/tag, separate wrapper and pin constraints, tool versions, fit resources, clock report and usable bitstream or a recorded blocker. |
| First available verified bench window | FPGA operator: compare a volatile C3 run with the simulation. **Do not program, connect, or drive** until sim passes, fit/clock is checked, bench access and revision, voltage, ground, pins, MOSI→MISO jumper and no conflicting drivers are confirmed. | Record wiring, core clock, capture/sample rate, raw CS/SCK/MOSI/MISO, STATUS and READ_RX. Compare edges and bytes (not an ASIC pad timing test). |
| If no fit, timing failure or unsafe/unavailable bench | Stop. Record blocker; no silent switch of design, clock or fixture. Offer the proposed external analyzer/peer role only with a named separate DUT and its own checked wiring. | No board result or signoff inferred. |

Progress check: every 20 minutes (`*/20 * * * *`); first due **2026-11-22T13:00:00.000Z**. This is a scheduler check, not a promised start time for hardware. Stop checks after a verified result or pause on a documented operator blocker. Archive follow-ups here and on Notion G5/history. No held-out selection, re-freeze, acceptance, remote push, or silicon claims.

**Update: direct board run blocked.** See [resource check](fit-result.md). The software simulation continues separately. Do not repeat this fit or schedule a pin-driving attempt on this mapping. No larger DUT board is confirmed.
