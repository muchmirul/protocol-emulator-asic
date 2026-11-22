# One-byte READ_RX on the retained B17 short read

**The host retrieved `C3` twice without consuming it. Both out-of-range requests were rejected without a payload RAM read.** This was a directed digital simulation, not a fix for the original missing second I²C byte.

| Fresh process | READ_RX request(s) as bytes on host link | Reply per request (tag, LEN, status, result, CRC LE) | Payload RAM read enable at rising clock |
|---|---|---|---|
| repeat-0-1 | `22 02 00 01 a7 20` twice, consecutively after one START/run | `a2 01 00 c3 c1 5d` twice | frame 21: 478075000 ps, frame 22: 479275000 ps. One strobe per frame, addr=0, valid=1, data=C3. |
| range-0-2 | `22 02 00 02 c4 10` | `a2 00 05 c5 4f` | 0 strobes |
| range-255-1 | `22 02 ff 01 58 23` | `a2 00 05 c5 4f` | 0 strobes |

RAM port observations are at `tb.dut.core.data_unit.{rx_re,rx_addr,rx_read_valid,rx_read_data}`. “No RAM read” means `rx_re` was not asserted, not a claim about physical memory power or bus side channels. `rx_re` is driven by a registered enable. The monitor samples every active clock from reset release through final STATUS and also checks validity. The raw VCD includes this interface. With no strobe, the held address alone does not indicate a read. `capture/results.json` lists before/after TX, RX, ticks, cumulative strobes and sampled addresses for each request.

STATUS before and after: **DONE=6, reason=02, armed TX/RX=2/2, consumed TX/RX stored=2/1, 8,367 RUN ticks**. These fields did not change during any read. A rejection did change the host error latch: sticky=1/reason=05 afterward, versus 0/00 initially. Each RANGE test therefore starts from its own reset/load/arm/start with no previous failed read. The two OK reads use the same state, with no intervening reset, STATUS, START, or write. The final STATUS follows both. All **70 requests and 70 responses** across the three cases passed independent CRC validation: `check_host.py` groups the low-first nibbles accepted at `posedge clk` (`VALID && READY`) and checks `binascii.crc_hqx(body, 0xffff)` with the CRC low byte first. It checks the entire command order and contents, the packed STATUS fields, and the actual returned data, independently of the SV exchange task. Each `host-frames.json` contains the raw request/reply bytes including CRC.

## Unchanged fixture and limits

Input checkout `078dd61c3f369691680e5627ab927666e831f4e0`; paths below are relative to `evidence/G5/g504-sensitivity-2026-11-21`. `replay.py` runs the unmodified `i2c-read-position/simulate.py` with the `i2c-standard-retiming/program.json` old image, `--case nominal --ppm 0 --extra-ps 999999`. The ideal peer's own 1 ps makes the effective A5 ACK latency 1,000,000 ps. Core clock 50,000 ps; ARM `02 02 A4 3C`, literal read address `A5`, peer offers `C3 69`. Six unmodified B17 RTL sources are checked against G4.07 freeze hashes. Sixteen WRITEs use the original 256 raw image bytes, SHA-256 `b30ab33367211938c588d436cdf2769d63050d0ddbbacbe2e5deaf6fbfbf688c`. The regenerated nominal peer is byte-identical across all processes. Per-case TB diffs show the additions: handshake/RAM observations, expanded VCD, per-command expected status and length, directed READ_RX requests and trailing STATUS. No clock, peer, load image, protocol timing, DUT, bounds guard, or simulator-force changes.

The **original** subprocess intentionally exits 1: its two-byte success assertion sees RANGE. The driver requires an exact byte match of that original run log with `i2c-read-position/old-boundary/0_0/run.log`; that run is not counted as a new passing check. For every VCD, `check_wire.py` compares all timestamped changes of the five pad/driver vectors with `old-boundary/0_0/trace.vcd`, not the VCD date or extended host activity. The original pin sequence `S A4 ACK 3C ACK Sr A5 ACK C3 NACK P` is unchanged up to and beyond STOP; no additional I²C activity. This checks one ideal target, one image, one terminal state, one clock/delay point. No hardware, analog margin, other addresses/count pairs, general guard proof, DUT change, or qualification is claimed.

## Replay

Linux, Python 3 (stdlib; captured 3.12.3), Icarus Verilog/vvp 12.0. From this directory, use a matching checkout and a **new** output path outside it:

```sh
python3 -B replay.py /tmp/new-one-rx-capture --repo /home/dev/protocol-emulator-asic-qwen
diff capture/results.json /tmp/new-one-rx-capture/results.json
(cd capture && sha256sum -c manifest.sha256)
```

Actual run: `python3 -B replay.py capture` from scratch (default checkout). All native simulations were serial, separate `vvp` processes with 20 s wall timeout and 512 MiB address-space limit each. `original.driver.log` contains the expected nonzero baseline exit traceback; inspect `original/run.log` for why. `inputs.sha256` pins input files relative to the checkout (including the decoder). `capture/provenance.json` records interpreter/simulator versions, baseline invocation and hashes of the image, generated peer, base bench and six RTLs. `capture/original/` retains the assembly outputs, bench, peer, logs, and waveform. `capture/<case>/` contains exact benches/diffs, peer, compile/run commands and logs, VCD, all host frames and wire comparison. Text VCD date headers and absolute paths can vary on replay; compare decoded results. No outputs are written into the input checkout or Notion.
