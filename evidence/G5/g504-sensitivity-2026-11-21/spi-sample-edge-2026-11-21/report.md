# G5.04 — Wrong SPI receive edge: selected B17 check

**G504-20261121-spi-sample-edge · 2026-11-21T04:57:04Z · G5.04 OPEN.** A mode-0 receive-edge mutation now fails the named rising-edge readback oracle. This is separate from the [interior edge timing mutation](../spi-timing-2026-11-21/report.md), which moved SCK without changing readback.

## Controls and observed result

- The test uses the **TT user-module wrapper**, with B17's actual direct `uio_in` connection rather than the previous bench-only `observed_pins_g` register. It sends the retained mode-0 256-byte image/BEGIN envelope and original TX bytes using normal CRC-checked host frames. Raw READ_RX and STATUS are independently decoded and their CRCs recomputed. This does not qualify the timing of the real pad path.
- Fixed peer sends `80..8f` MSB first. It presents the first MISO bit during CS setup, then presents each next bit on a system falling edge 4.5 system clock periods after the preceding physical SCK fall (and 5.5 before the next rise in this fixture). Those are digital test offsets, not changes to design constants or qualification of a target peer's datasheet timing. The applied MISO value is stable at both candidate capture edges. Pin monitor decodes byte streams from physical SPI rises without using the internal sample decision; a separate pre-update trace instruments accepted serial shift for localization.
- A single scratch change in `g2_c128.sv:311` moves row `0x50`'s receive shift from high-phase entry to low-phase entry. It does not change SCK, CS, TX, peers, or expected mode. The first low-phase entry has no SCK transition because the pin is already low; after that the shifted samples align with actual falling edges. We do not claim every mutant sample is an actual falling transition.

| Simulation | First receive shift / first SCK rise | Host READ_RX | Rising-edge oracle |
|---|---:|---|---|
| Clean frozen source | 124 / 124 | `808182838485868788898a8b8c8d8e8f` | Match |
| Low-phase receive mutation | 114 / 124 | `c0c0c1c1c2c2c3c3c4c4c5c5c6c6c7c7` | **Mismatch (16/16 bytes)** |
| Hash-verified restoration | 124 / 124 | `808182838485868788898a8b8c8d8e8f` | Match |

The mutation samples 10 system ticks early on all 128 shifts, observes the previous bit after the first bit of each byte, and returns `b[7]` repeated at the top and the other bits displaced right (equivalently `(b >> 1) | (b & 0x80)`). Independently decoded MOSI, on-pin rising-edge MISO, CS/SCK calendar and 128 launches are identical across variants. All three finish at 5,049 ticks with DONE `0x01`, counts 16/16; all 66 response frames pass CRC. Mismatch is therefore data and edge-specific, not a timeout, CRC error or changed output timing. All seven source hashes are checked before and after; exactly one copied source differs for the mutant. Restoration is from the checked originals.

## Reproduction and limits

`python3 -B evidence/G5/g504-sensitivity-2026-11-21/spi-sample-edge-2026-11-21/run_spi_sample_edge.py /tmp/<new-empty-dir>`; [bench](tb_spi_sample_edge.sv), [raw logs and exact patch](results/), [machine verdict](results/observations.json). Icarus 12.0 / Python 3.12.3, sequential children capped at 8 s / 512 MiB each; final triplet 1.37 s and 19,244 KiB peak RSS. Retained attempts: runner initially compared the little-endian image CRC in reverse byte order; then the exact mutation anchor had one space too many; then the first mutation targeted the same high phase as clean and appropriately failed to discriminate. None is credited as a detected fault.

This is one selected digital D05/V10 wrong-edge negative, not closure of G5.04, all modes, one continuous CS multi-byte transfer, idle polarity between bytes, board timing, or formal safety. Existing native core bounds rejections are narrower than a bypass negative; true-limit disabled watchdog, UART sample-shift isolation, and broader V21 scenario/exclusion reconciliation remain open. No baseline, contract, or other gate change.
