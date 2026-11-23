# A 48 ns low on SDA can enter the B17 receive byte

**Yes, at the digital macro input.** Setup and hold say when a sampled value is allowed to change. They do not say that a pulse will be ignored. At nominal 20 MHz, one 48 ns low can satisfy the P1 constraints at **all three** saved corners, be high at both neighboring edges, and supply a zero to an enabled receive shift which otherwise shifts a one. No metastability is needed. This is an archive- and source-derived counterexample to relying on the *bare macro* for spike rejection, not an observed glitch or a verdict on an installed pad.

## Timing of the pulse

`docs/interfaces.md` assigns P0 (`uio_in[0]`) to SCL and P1 (`uio_in[1]`) to SDA. These are **not** host `ui_in` pins. The three frozen `phys-01/55-openroad-stapostpnr` Liberty models identify `clk` as related pin, `setup_rising` and `hold_rising` as checks against its rising edge, rise/fall constraints as **data** polarities, and `1ns` as time unit. [Inputs](inputs.json), [source/model provenance](../host-output-budget/provenance.json), [independent extraction](timing-review.md). All 8 bits × 3 corners × 2 data polarities × 2 checks are in [result.json](result.json). Here are the four that matter on SDA, in ns:

| Corner | Setup to high | Setup to low | Signed hold for rise | Signed hold for fall |
|---|---:|---:|---:|---:|
| Fast, 1.32 V, −40 °C | 13.99371 | 13.99559 | −0.86031 | −0.82203 |
| Typical, 1.20 V, 25 °C | 21.42262 | 21.42159 | −1.36360 | −1.29307 |
| Slow, 1.08 V, 125 °C | 34.11119 | 34.11422 | −2.30716 | −2.21035 |

Take clock edges at −50, 0 and +50 ns. SDA starts high, falls at −40 ns, rises at +8 ns, then stays high. These are digital threshold times at the macro input, not times at a board connector.

| Transition | Check behind it | Check ahead of it |
|---|---|---|
| Fall at −40 ns | 10 ns **after** previous capture; largest P1 fall hold = −0.82203 ns | 40 ns **before** target capture; largest fall setup = 34.11422 ns; 5.88578 ns to spare |
| Rise at +8 ns | 8 ns **after** target capture; largest P1 rise hold = −0.86031 ns | 42 ns **before** next capture; largest rise setup = 34.11119 ns; 7.88881 ns to spare |

The three edge values are high, low, high. No negative hold allowance is needed. This proves existence at one admissible phase, not a guaranteed capture edge for an arbitrary asynchronous pulse. Positive internal screening slack assumes 0…5 ns **launch-relative** arrivals on all nonclock inputs, period 49.9950005 ns, uncertainty 0.5 ns. It neither imposes that phase on a peer nor proves filtering. The host's separate 10/5 ns contract was not used.

## Which bit would change?

The digital path is `tt_um_g3_c128_256.v` `.observed_pins(uio_in)` → `g303_nibble_host.sv` `.observed_pins(observed_pins)` → `g2_c128.sv:119–125,278–316`. At the programmed offset with an open gate, source 3 selects `observed_pins[1]`; sample mode 0 presents it to `serial_shift`. `g2_ac_serial_payload.sv:145–178` performs `{shift_data[6:0],bit_in}` for direction 0 on an accepted action; RX push stages the complete byte and commits it to RX memory. No synchronizer, duration counter, voting or second observation stands between SDA and these selected shifts. WAIT qualification exists for other instructions, not this operation. `g2_ac_pins.sv` controls output ownership; it is not an input filter. All seven source hashes match the freeze list.

1. **Frozen Fast read image (`i2c400r`).** The freeze-listed `img.img` (`8bb532b6…`) contains a seven-byte header followed by the 256 raw bytes (`3c8e4788…`) in the G4.04 scenario's sixteen writes. Row 6 at byte 96 is `00 18 00 ff 19 00 00 08 ff ff 19 00 00 18 77 17` in load order, word `177718000019ffff08000019ff001800`. It repeats eight times. Phase 0 drives SCL low for 25 clocks, no sample; phase 1 releases SCL and shifts P1 **on phase entry** (`sample_at=0`, gate/origin=0), then lasts 25 clocks. Row 5 enabled collection; row 7 pushes it. The golden `meta.json` prose says mode 3. That would latch F; the loaded bytes and `program.json` both say mode 0. [Independent byte review](byte-review.md). This is a scheduled sample on **core clk**, not a trigger on a resolved SCL rise.

   The saved `s3-full-baseline` final RUN spans 13,323,075,000…13,745,775,000 ps. The second byte's first data slot is the tenth SCL rise, 13,357,075,000 ps, after eight data clocks and a ninth slot. Raw pins change `FE→FF`, controller OE `01→00`, value `00`: SDA is high across the release. Peer OE/value `02/06` means P1 enabled **with value one**; the bench's open-drain resolver only pulls low for `OE && !value`. This is a released line in that resolver, not proof of an external active-high driver. Peer log `DRV i2c_r400=15 b=1`; unmodified frame 329 (`crcok=1`) starts `00 ff a5 5a` and the terminal is DONE/01, RX16, 8,454 ticks. Importantly, **that bench** inserts a posedge register `observed_pins_g` between raw pads and the host. In the **frozen direct top**, at the corresponding row-6 consuming edge, low instead of high for just that shift, followed by seven ones, would give byte index 1 = `7f`, not `ff`. This is not a perturbed replay of that registered bench. Nor do those 16 bytes qualify addressing, ACKs, or 400 kHz wire timing.

2. **Independent direct-top control, different image and speed.** In the addressed Standard-mode `stable-sample.json` workload (`dd9112c3…`, **not** the frozen Fast program), row 9 word `1bb618030066ff0a18000067ff5f0860` shifts seven P1 bits during SCL high, 10 clocks after phase-0 entry. Phase 1 offset 95 latches SDA into F; row 11 shifts saved F for the last bit. FE/FF in this image are ninth-slot masks, not the received bytes. The saved [direct-top probe](../../g504-sensitivity-2026-11-21/i2c-phase-fit/captures/observe-stable/run.log) was enabled by `data_fire && serial_shift && collect` on posedge. At **369,425,000 ps** it logged `nbit=0 src=3 raw=1 scl=1 serial=1`. SCL had risen at 368,925,000 ps. VCD has raw `FF`, controller OE/value `00/00`, peer OE/value `00/00` throughout the neighboring clocks. The peer was sending `C3` MSB first. The source-backed result matches all 14 raw-pin shifts, both flag shifts and CRC-checked `READ_RX C3 69` (22 replies; DONE/01, RX2, 10,155 ticks).

   Now change **only** the observed digital SDA at that macro pin from 369,385,000 through just before 369,433,000 ps; leave the peer and all other path inputs as in the control. The first bit of `11000011` becomes zero, so the receive shift sequence gives **`43 69`**. Move the same pulse one clock later and no enabled data shift or F capture sees it; the calculated read stays `C3 69`. Neither altered case was driven. The archived response was `C3 69`, not `43 69`. A real shared bus disturbance during SCL high might also be seen by the peer as a START/STOP; this local input example does not predict the outcome of such a bus transaction.

## Disposition and reproduction

`docs/workloads.md` §6 requires **Fast-mode** spike suppression through 50 ns, with the pad + synchronizer + filter observation path budgeted at ≤250 ns. An installed, qualified conditioner might suppress the pulse *before* it reaches `uio_in`; there is no such revision-bound transfer, threshold, hysteresis or delay record here. Neither a one-flop fixture nor a two-flop synchronization argument is a pulse-width specification. The Standard-mode control identifies an enabled sample in a simulation of the frozen RTL, not a silicon observation or a new Standard-mode spike obligation. No quantitative metastability, analog pulse propagation, package measurement, target misbehavior or end-to-end Fast-mode compliance conclusion follows.

Run only `python3 -B audit.py` here for the archive extraction (exit 0) or add `--require-rejection` (exit 2: counterexample to unconditional digital rejection). Both produce the saved JSON. No RTL/SDF execution, board access, design change, constant change, contract change or work-package acceptance. **G5.03 remains open.**
