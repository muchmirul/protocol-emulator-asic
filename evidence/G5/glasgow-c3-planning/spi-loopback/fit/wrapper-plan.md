# Frozen B17 on Glasgow C3 — desktop wrapper review

**Disposition: stop at the resource screen.** The operator's `pack.log` reports 12,761 / 7,680 logic cells (166%) for the frozen top alone in this mapping, before the Glasgow bridge. Pack-only exit success is not a fit, a timing result or a usable bitstream. This does not prove every synthesis mapping impossible. The wrapper below is a proposal, not an implementation; no build, simulation or device access was performed for this review.

## Pin contract and proposed wiring

G4.02 defines the B17 roles; Glasgow defines the FPGA balls. **Choosing port A is the proposal.** Names in the last two columns are BG121 balls, not header positions.

| Frozen B17 line | Vector role | Proposed C3 signal | Data ball | Translator OE ball |
|---|---|---|---|---|
| P0 / `uio[0]` | SCK, output when enabled | A0 | A1 | C7 |
| P1 / `uio[1]` | MOSI, output when enabled | A1 | A2 | C8 |
| P2 / `uio[2]` | MISO, input only | A2 | B3 | D7 |
| P3 / `uio[3]` | CSn, active-low output when enabled | A3 | A3 | A7 |

Use one Glasgow `io.Buffer` per bit: `uio_out[i]` to `.o`, `.i` to `uio_in[i]`, effective `uio_oe[i]` to `.oe`. Do not group pins under one replicated enable. Never enable the A2 driver; mask outputs to the vector's `0x0b` drive-allow set. Do not export P4–P7 for this pilot (tie their unused inputs to defined levels); leave other connector drivers off. No internal MOSI→MISO shortcut: the proposed jumper is **A1→A2**. Before any connection the operator must identify the actual labeled header and orientation, confirm common GND, port-A I/O rail and compatible probe levels, and exclude opposing drivers. This table does not identify or authorize a power connection.

## Proposed clock and host route

* `HardwareAssembly(revision="C3")` selects `GlasgowRevC123Platform`, iCE40HX8K-BG121. `clk_if` K6 is the default 48 MHz clock; `clk_fx` L5 is also specified at 48 MHz. Keep FX2 on its native clock. An exact 20 MHz B17 domain (e.g. constrained PLL, lock-qualified reset) gives the vector's 20 ticks/bit = 1 MHz SCK; substituting 48 MHz gives 2.4 MHz. Neither a PLL nor timing closure is demonstrated. Keep `ena=1` during the trial; keep drives inhibited through reset/clock loss, hold selected reset ≥200 ns and ≥4 core edges, and wait for `H_READY` before sending.
* A separate Amaranth applet would add the seven frozen sources via `platform.add_file` and instantiate `tt_um_g3_c128_256`. Route USB host → FX2 bulk OUT → assembly `add_inout_pipe` → dual-clock request FIFO → B17-domain nibble adapter; return responses via a dual-clock FIFO and bulk IN. The assembly already provides the FX2 crossbar and 8-bit streams; its ordinary FIFOs are **not** the 48↔20 MHz crossing. Coordinate resets across both clock domains. Flush short replies; do not depend on receiving a full USB packet.
* Keep `ui_in`/`uo_out` internal: bits 3:0 carry data, bits 4/5 are respectively `H_VALID/R_READY` in and `H_READY/R_VALID` out; `ui[6]` is physical STOP, `ui[7]=0`, `uo[6]` is RUNNING and `uo[7]` is ALERT. Stage one complete CRC-framed request and reserve response space before issuing it. Advance only on each valid/ready handshake. **Low nibble first** both ways: the header comment says otherwise, but the frozen parser/emitter and G4 driver agree. USB scheduling must not stall an outstanding partial frame/response for 65,536 core clocks. START takes effect on acceptance of the final success-response nibble, not on USB submission.

**Comparison target, not a measurement:** replay `spi-scenario.json` with the `vector.json` 256-byte raw image (not its 263-byte container). Expect 16 CS windows × 8 rising samples and READ_RX equal to the 16 ARM TX bytes, not the scripted peer's `80…8f`. Check STATUS DONE, no fault, reason `01`, TX/RX `16/16`, `5049` ticks. If the screen blocks the pilot, Glasgow as an input-only analyzer of a **separate** suitable DUT is a different experiment, not a B17-on-C3 result.

Sources: installed `glasgow` `0.1.dev3141+g4683444`, `hardware/platform/{rev_c,__init__}.py`, `hardware/assembly.py`, `gateware/fx2_crossbar.py`; local `rtl/{tt_um_g3_c128_256.v,g303_nibble_host.sv}` (host lines 126–136, 449–495, 538–541); G4 `g402-spi-2026-11-16/{report.md,tb/gen_tb_g402.py}`; G5 `glasgow-c3-planning/{report.md,spi-loopback/schedule.md}`. Frozen baseline `57c21a7`; no RTL or constants changed.
