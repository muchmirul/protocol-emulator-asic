# Pin-free Glasgow C3 fixture: D07-v2 record fetch only

**Result:** the stock C3 framework plus the unchanged leaf fits HX8K/BG121 and meets the framework's 48 MHz IF clock. Final routed estimate **101.06 MHz**; **689/7680 LC**, **1/32 EBR**, 63/93 SB_IO (platform infrastructure including tie-offs), 1/8 global buffers, no PLL. This directory contains offline compile/simulation evidence, not a board capture. No full-chip build or repo edits.

## Exact scope

`g2_record_fetch.sv` matches git blob `76e78ce28dfe70c0bb3714db06070b00207c90ba`, commit `ffe5f64e50abe89df5508f5fe8ece600c89cee1c`, `candidates/d07-v2/src/g2_record_fetch.sv` byte-for-byte; SHA-256 `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7`. `fetch_usb.sv` instantiates it with `STORE_BYTES=256`, `RECORD_BYTES=16`; the RTL was not rewritten to force RAM inference. All control/record values flow through USB management registers (`fixture.py`), not bulk FIFO echo or connector pins. Data inputs and payload checker are on the host, not compiled into the image. `audit_pins.py` checks the mapped top: all 16 applet data drivers are disabled, and all 16 level-shifter OE pins drive zero. No A/B voltage, pull, indicator or pin requested; stock FPGA pad attributes and on-board infrastructure remain. This does **not** test an external protocol or wire loopback, chip-level control, or the fault producer; the host drives the leaf's cancel/revoke inputs.

## Build/simulation

From this directory, with the installed Glasgow Python (`GP=/home/dev/.local/share/uv/tools/glasgow/bin/python`):

```sh
GP=/home/dev/.local/share/uv/tools/glasgow/bin/python
PYTHONDONTWRITEBYTECODE=1 timeout -k 5s 200s taskset -c 0,1 "$GP" build_offline.py
python3 audit_pins.py
iverilog -g2012 -s tb -o fetch_usb.vvp g2_record_fetch.sv fetch_usb.sv tb.sv
vvp fetch_usb.vvp > sim.log
grep '^OBS ' sim.log | diff -u expected.txt -
```

`build_offline.py` never acquires a device; it extracts the framework's normal plan, runs the unmodified build shell with its builtin tools and prefixes the raw FPGA image with the plan's 8-byte ID. `build-info.json` records version/hash/ID. `plan.zip`, `build/top.ys`, `build/top.rpt`, `build/top.tim`, `build/top.pcf`, `build/top.json`, raw `build/top.bin`, and `c3-fetch.bin` retained. `fetch_usb.vcd` is a native RTL trace, not a physical waveform. `expected.txt` and native `sim.log` match all 20 checkpoint rows. Icarus also checks each of 32 writes; an active unaligned address is not ready. Native TB clock is a functional stimulus, not the timing estimate.

## Control and readback

| Stock register | Direction | Field |
|---|---|---|
| 3 | RW | control: bit 7 toggled once per command; bit 3 is `execution_active`; bits 2:0 = 0 nop, 1 synchronous clear, 2 begin_load, 3 write_enable, 4 seal, 5 fetch_request, 6 cancel w/ revoke=0, 7 cancel w/ revoke=1 |
| 4 | RW | payload: bits 15:8 write/fetch address; 7:0 write byte. Changing this register alone is not a command. |
| 5 | RO | status: bits 8:0 count, 9 executable_valid, 10 record_valid, 11 loading, 12 busy, 13 request_ready, 14 sticky leaf error since clear, 15 response_valid |
| 6 | RO | number of observed leaf fetch_accepted pulses since clear, modulo 256 |
| 7..10 | RO | four little-endian 32-bit record words, low lanes first. Ignore record data when record_valid=0. |

The test loads 16 bytes at addresses 0..15 and seals. It fetches twice at address 0: grant=1 and count=16 after seal; valid data equals the host's bytes; cancel-low clears record_valid but preserves grant and readiness; second fetch is accepted without reload. Cancel-high drops grant, retains count=16, and clears record_valid; another fetch produces an error without a third accept. A second distinctive vector checks the data path after clear. Each expected row contains vector number, stage, raw status, accept count and actual packed record hex (byte 0 at the right) or `-` for an invalid record. No claim of complete 256-address memory coverage.

## Operator only (Linux)

Obtain authorization; isolate one C3 with matching active FX2 firmware, unplug all connector leads, verify outputs and sensed rails off, and confirm exact serial. With the same tool version, `run_on_c3.py` checks hash and elaborated plan ID, checks the C3/firmware version, serial and zero configured port supplies, and loads only `c3-fetch.bin` into volatile FPGA configuration (or reuses an identical ID). It does not load FX2 firmware, flash EEPROM, change rail settings/pulls or restore any preceding image. A/B were not measured by the offline tests. Use operator's own pre/post checks and cleanup. Example (substitute actual serial; retain stdout/stderr and exit status):

```sh
set -o pipefail
timeout -k 2s 45s env PYTHONDONTWRITEBYTECODE=1 "$GP" run_on_c3.py --serial "$SERIAL" 2>&1 | tee /path/to/operator-log.txt
```

A passing run must return zero with all `OBS` rows equal to `expected.txt` and print the final PASS. Register reads obtain leaf status and four actual output words. Rows are stable state samples; no cycle timing is measured via USB. Host control register transfer latency far exceeds the 18 leaf clock edges needed per fetch. The two vectors are the historic SPI fixture's payload bytes and a distinct 60..6f ramp; this is not the SPI engine or a physical loopback test.
