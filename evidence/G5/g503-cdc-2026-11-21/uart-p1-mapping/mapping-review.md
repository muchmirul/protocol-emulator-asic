# B17 UART RX pin mapping — independent static review

**Confirmed for the frozen digital top.** P1 is `uio_in[1]`, documented as baseline UART RX (`docs/interfaces.md:45–46`). The first-byte-fit program currently senses P0. Four selector changes in its separate P1 copy are necessary and sufficient to change which input is read; no pin assignment in B17 or change in output policy is called for. This is not a pass result for an assembled image or a running receiver.

| Zero-based row / label | Only JSON field to change | Keep | Predicted image offset, old → new (hex) |
|---|---|---|---|
| 10 `wait_first_start` | `cond: 2 → 3` | `invert=1, stable_ticks=117` | `AB: 88 → 8C` |
| 3 `wait_start` | `cond: 2 → 3` | `invert=1, stable_ticks=155` | `3B: 88 → 8C` |
| 4 `bits` | `input_src: 2 → 3` | `dir=1, repeat_minus_one=3` | `4D: 90 → 98` |
| 5 `wait_stop` | `cond: 2 → 3` | `invert=0, stable_ticks=2` | `5B: 08 → 0C` |

**Why these are the selectors.** `tt_um_g3_c128_256.v` passes the whole `uio_in` to `.observed_pins`, with no bit swap, loopback or synchronizer in this path; `g303_nibble_host.sv:141–149` forwards that bus directly. For WAIT, `g2_c128.sv:41–45,162–170,254–258` and `g2_ac_scalar_decode.sv:56,125–129` use `held_record[94:90] = arg[4:0]` for the condition, and XOR with `arg[5]`. Codes 2 and 3 mean observed bits 0 and 1 (not a mask). For PHASE, `g2_c128.sv:119–126,308–318` takes the sampled bit from `source_value(held_record[110:107])` in sample mode 0; both halves share this one selector. `dir=1` shifts `{bit_in,shift_data[7:1]}` (`g2_ac_serial_payload.sv:169`): eight LSB-first samples reconstruct one byte. The row size is 16 bytes and increasing byte addresses populate increasing 8-bit lanes (`g2_c128.sv:151`, `g2_record_fetch.sv:61–62,155–168`). Thus exactly bit 90 changes in each WAIT and bit 107 in PHASE. All other image bits, including padding, must compare equal.

**Leave timing and drive alone.** Both phase halves stay `duration=174, sample_at=87, drive_at=255` (no serial drive), four repetitions of the pair. Keep both phase `pin`, `pin_cmd`, `gate`, `origin`, `sample_mode`, `stamp_gate`, `route_cmd` fields zero; `tail_cond`, `tail_invert`, `exit_pin`, `exit_cmd` also zero. `phase*.pin` is the GPIO/gate pin, not the serial input. Gate zero always passes; exit command zero does not write. Keep all flow targets, stamps, literal collect, loop count 16, `LIMITEVT` offsets 201960/239950 and END reason 01. No GPIO or profile write in these rows. The BEGIN policy is host metadata, not the serial selector: require unchanged RX `drive_allow/open_drain/initial_oe/initial_value = 00/00/00/00` on the wire; zero allow forces zero OD (`docs/interfaces.md:123–129`). Do not enable P1 to read it. The pin unit starts with route disabled and OE from `start_oe` (`g2_ac_pins.sv:91–99,113–120`).

**Proposed single-run acceptance check (not run here):**

1. Assemble/validate the separate image with the existing tools. Reject any JSON difference beyond the four fields, or any difference from the 256-byte P0 binary beyond the four bytes above. Require the same architecture, revision, entry, masks and bounds; update image/frame CRCs for changed bytes. Match all seven compile inputs to frozen hashes. Do not modify the control or golden.
2. Use the saved P0 control's exact byte order and schedule, not P0 as a second stimulus: 16 adjacent walking-one/complement 8N1 frames, one low start, eight data cells LSB first, one high stop, 174 clocks per cell. Start at internal RUN rise + 0.5 clock. Keep P0 independently high before, during and after; fix other unused inputs. From the actual **top pins**, compare P1 against the independently computed schedule (all 160 cells, durations and boundaries, no unexpected changes), and verify P0 never follows P1. Check `uio_oe[7:0] === 8'h00` continuously from reset establishment through host readback; fail on unknowns as well as ones. Do not infer high impedance from `uio_out` or infer stimulus from the sender variable.
3. Check accepted WAIT retirements and 128 accepted serial shifts, at the same relative times as the saved control where available. Each shift must fall in the correct P1 data cell, use its value, and not sample the start/stop cells. A P0 start WAIT cannot see a low; a P0 PHASE would shift only ones. **A stop WAIT accidentally left on idle-high P0 can pass valid-stop traffic.** Hence byte correctness alone is not proof of that selector: enforce the exact row-5 binary/decode check. This test does not show framing-error rejection.
4. Count **committed writes**, not push requests: on each pre-edge `rx_commit_fire` capture pending address/data, then check the post-edge count and memory write (`g2_ac_serial_payload.sv:85–88,145–148,173–175`). Exactly one commit per frame, addresses 0..15, expected ordered bytes, count 0→16, no extras; all 16 RAM locations still match at terminal. Require a single bounded completion: DONE, reason `01`, no FAULT/STOP/ALERT or pending write, `running=0`. Compare relative commit times, terminal run ticks and byte results to the saved same-schedule P0 control to the extent recorded; don't rerun or tune to it.
5. After DONE, send `READ_RX(0,16)` via the real nibble host and independently parse the transferred response (no internal RAM shortcut). Require exact opcode `A2`, application status OK, 16 correct result bytes and both correct CRC bytes, no extra/missing nibbles. CRC over *actual* opcode, length, status and data: init FFFF, poly 1021, MSB-first, final XOR 0, low CRC byte first. Use the frozen implementation's result-length convention: `LEN=10 hex` for 16 results (`g303_nibble_host.sv:372,386–388,610–625`), low nibble first per logic at lines 133–134. `docs/interfaces.md:75` counts status in response LEN instead; success here is **not** evidence of full interface-document conformance. Retain the first failure without retry, under the plan's existing process and lock limits.

**Scope.** At most this demonstrates program-selected P1 RX at one digital timing, phase, length and pattern on this unmodified top. It does not establish malformed/short/absent stop behavior, other baud rates, jitter, arbitrary start phase or gap tolerance, metastability/CDC MTBF, TX/full duplex, connector/pad identity, installed electrical levels or delays, silicon/board behavior, gate-level/timing acceptance or signoff. No simulation, assembly, hardware access, repository edits, or Notion work performed in this review.

SHA-256 of the seven supplied source files as read (for comparison; not a separately authenticated manifest):

```
00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4  g2_ac_pins.sv
a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4  g2_ac_scalar_decode.sv
647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84  g2_ac_serial_payload.sv
1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253  g2_c128.sv
197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150  g2_record_fetch.sv
5d9b29037c153e718d553506e7579ceac16d752f86402f229dcf5d8472181e10  g303_nibble_host.sv
d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751  tt_um_g3_c128_256.v
```
