# Physical D07-v2 record-fetch test — PASS

The sole board operator ran the unmodified D07-v2 record-fetch block (`ffe5f64`) on the USB-only Glasgow C3. All 20 observations across two distinct 16-byte records matched both the [predeclared expected rows](../fetch-block/expected.txt) and the [native simulation](../fetch-block/sim.log). No mismatch or retry.

Ordinary cancel allowed both records to be fetched again. When the fixture asserted cancel with revoke, execute permission cleared, loaded count stayed at 16, and the next request was rejected without increasing the accepted-fetch count. The test fixture supplies cancel and revoke directly. This result does not establish that the complete chip generates them correctly on a fault and is not an external SPI measurement.

The parent independently checked the capture manifest, the loaded image identity, all raw `OBS` rows, and the pre/post rail readings. Both A and B supply and sense read 0.0 V before and after. One volatile configuration; no EEPROM write or header drive. Neither candidate RTL nor constants changed.

[Raw hardware log](capture/hardware.log) · [result, serial and image identity](capture/result.json) · [exact commands](capture/commands.json) · [capture hashes](capture/manifest.sha256). No gate, release or full-chip hardware qualification follows from this result.
