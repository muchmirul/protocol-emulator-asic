# Physical C3 FPGA FIFO loopback — no header pins, not an emulator run

The connected revC3 completed a real USB ↔ FPGA FIFO round trip. The stock `benchmark` applet checked all 65,536 returned bytes against its generated payload. A separate script sent the 16 [SPI fixture bytes](../vector.json) as **data only**, then an unrelated 16-byte sequence. Both came back exactly and the FPGA transfer counter increased by 16 for each. No SPI transaction, instruction fetch, or D07 permission check is implied by this test.

| Transfer | Returned on the USB input pipe | Result |
|---|---|---|
| Stock loopback, 65,536 bytes out and back | Built-in byte comparison; 37.47 MiB/s aggregate for this invocation, counting both directions | PASS |
| SPI fixture payload | `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2` | PASS, FPGA count +16 |
| Distinct payload | `60 61 62 63 64 65 66 67 68 69 6a 6b 6c 6d 6e 6f` | PASS, FPGA count +16 |

The revC3-only stock bitstream was loaded into volatile FPGA configuration. The applet requests FIFO streams and internal registers, no external I/O pins. The A and B port supply and sense measurements both read 0.000 V before and after. These are sampled readings, not a continuous electrical trace. No voltage-setting, pin drive, or flash command was issued. No project RTL or timing constants were changed. Control was relinquished to the designated board operator after the test.

See [results and commands](results.json), [build](build.log), [hardware log](benchmark-loopback.log), [per-vector readback](vector-loopback.log) and [vector script](vector_loopback.py). Glasgow `0.1.dev3141+g4683444`. On the same tool version, a sole authorized operator with confirmed availability can reproduce the test using `glasgow --serial SERIAL run --prebuilt-at benchmark.bin benchmark -c 65536 loopback` and `glasgow --serial SERIAL script --prebuilt-at benchmark.bin vector_loopback.py benchmark`, bracketed with read-only `glasgow --serial SERIAL voltage AB`. Verify the supplied image hash first. Do not run against an in-use device or a different revision.

**Project feedback loop.** The full candidate is `ffe5f64`; frozen B17 is `57c21a7`, whose [direct mapping did not fit](../spi-loopback/fit-result.md). No external FPGA DUT is verified for a passive SPI-pin capture. A separate offline effort is preparing the candidate simulation reference and a pin-free, unchanged D07-v2 record-fetch block test. That test must have its own exact RTL identities, expected/observed state, simulation, fit/timing, bitstream and operator handoff. This transport result is not a pass for the block or full chip.
