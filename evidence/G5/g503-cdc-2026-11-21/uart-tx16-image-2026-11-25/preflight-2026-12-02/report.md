# UART TX16: timing preflight rejected; no simulation

**Verdict:** The saved, separate 16-row image does not meet the nominal U-TX 8N1 timing contract on frozen B17 at 20 MHz. The first nominal byte, `0x00`, is the counterexample. Its active stop rise is predicted at **81.150 µs** after its start; **78.866555 µs** is the latest permitted even at the slowest allowed local baud and with both edges displaced in the favorable directions. Nominal and complement vectors were **not run**. This is an image-specific static rejection, not an impossibility proof for all images. G5.03 stays open.

## Inputs and assumptions

The six draft files are unchanged from `d53a4d4`. `image.bin` is 256 bytes, SHA-256 `86a4b0b2ad91e58de6791469fc8385489f8ac83676ab689f8b5438241aa8c532`, CRC16/CCITT-FALSE `0xA153` (init `0xFFFF`, poly `0x1021`, no reflection/XOR; `123456789` → `0x29B1`). All seven B17 RTL inputs match the freeze manifest; see the [receipt](tracking-receipt.json). Decode 16-byte records little-endian. Use the original historical payload `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2` (see `uart-tx-wire/report.md` and its pinned archived evidence). Timing assumes a legal uninterrupted RUN, P0 push-pull with `drive_allow=1`, `initial_oe=1`, `initial_value=1`, `open_drain=0` for P0, and no peer drive. These are modeled conditions, not observations. No constants or requirements changed.

## Derivation from the image and RTL

- After retirement/access starts, the fetcher accepts a request on the next edge, issues 16 bytes on successive edges and assembles the final registered byte one edge after the final issue. The consumer first uses the held record on edge +19. See `g2_record_fetch.sv:145–176` and `g2_c128.sv:99–103`. The literal-and-drive BYTE row 1 adds two extra edges (literal, drive, retire; `g2_c128.sv:320–339`). Thus the first start-drive edge is RUN accept + `19 + 21 + 3×19 = 97`.
- WAIT condition 1 is always true (`g2_ac_scalar_decode.sv:127`). The first eligible edge sets `wait_seen`; the decoded stable count adds 98, 41, or 100 ticks (rows 6, 12, 14; `g2_c128.sv:254–257,405–409`). Row 5 arms an event-relative limit; the following WAITs have a valid limit and no DUE set. The TX request becomes a response before the next ordinary row (load), so no TX refill delay is inserted.
- Row 9 has `repeat_minus_one=3`, two 174-tick phases, and zero offsets for simultaneous drive and shift. The existing right-shift path drives the old bit 0 before shifting, so drive slots are LSB first (`g2_c128.sv:278–317,414–428`, `g2_ac_serial_payload.sv:167–170`). The last phase retires after the last 174-tick data cell. Rows 10/11 then fetch, load the high literal, and drive the stop. Row 13 branches while the old loop count exceeds 1; the last iteration takes row 14 instead.

| Event | Ticks from that byte’s start | Derivation |
|---|---:|---|
| Start low (row 4) | 0 | Drive old bit 7 of start literal 0 |
| Data slot k, k=0…7 | 193 + 174k | `5×19 + 98`, then PHASE durations |
| PHASE retirement | 1585 | `193 + 8×174` |
| Stop high (row 11) | 1623 | `1585 + 2×19` |
| LOOP (row 13) | 1702 | `1623 + 2×19 + 41` |
| Next start (nonterminal) | 1740 | `1702 + 2×19` |
| END/01 and OE release (terminal, predicted) | 1840 | `1702 + 2×19 + 100`; requested OE goes to zero when `running` drops (`g2_ac_pins.sv:91–98`) |

## Independent contract comparison

With a 50 ns tick and `Tmax = 1/(115200×0.995)`, allowing ±0.02T on both the start and the stop boundary gives `stop−start ≤ (9+0.04)×Tmax = 1577.331100 ticks`. The predicted `1623` ticks are **45.668900 ticks (2.283445 µs) late**. Byte 0 has all eight data bits low, so the stop rise cannot be hidden by an equal-valued preceding bit. The next start is at 1740 ticks (87.000 µs), leaving only **117 ticks (5.850 µs)** of active high stop. Correct-looking start spacing does not imply a legal ten-cell waveform. The nominal receiver's 9.5T sample falls within that shortened stop, so a center-sample decode alone would not detect this failure.

The last stop drive is predicted at `15×1740+1623 = 27723` ticks from the first start. The last END/OE release is predicted at `15×1740+1840 = 27940` ticks (**1.397 ms**), with 217 ticks between the final stop drive and release. These are schedule estimates, not observed P0, DONE, or OE evidence. They address neither acceptance of the host transfers nor physical baud, pad timing, phase or other lengths.

## Disposition

Stop at preflight under the one-image scope `c09a6a0` (resumption `a6313c5`). No HDL build, nominal test, complement, retry, image edit, hardware access or publication. A revised image or broader effort needs a separate owner decision; preserve this draft and counterexample.
