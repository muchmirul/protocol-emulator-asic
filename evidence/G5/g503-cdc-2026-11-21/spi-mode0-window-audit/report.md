# The frozen mode-0 loopback returns every byte but misses the peer waveform

**Result: the saved B17 trace does not implement the selected 16-byte SPI transaction.** All 128 rising edges yield the expected bits, but CSn goes high after *each* byte and SCK is already high at 15 of the 16 assertions. The 245.800 µs from first select to last deselect is not a passing measurement of the 350 µs single-window deadline.

| Measured on resolved digital pins at nominal 20 MHz | Selected workload ([§5.1–5.3](../../../../docs/workloads.md)) | Result |
|---|---|---|
| 16 CS-low windows, 11.800 µs each, each containing 8 rising edges | All 16 bytes under one assertion | Fails transaction framing |
| CS assertion → first SCK transition: 3.350 µs in window 1 (rising); 2.850 µs in windows 2–16 (falling). Last transition (rising) → CS release: 1.450 µs in all 16. | 0.500–0.600 µs for both lead and lag | Both too long in every window; these durations do **not** violate TI's 3 V STE minima of 45/20 ns |
| SCK low on first assertion, high on the next 15; high at all releases. First window has 8 rises/7 falls; later windows 8 rises/8 falls, falling first. No simultaneous CS/SCK edge. | Mode 0 idles low, samples on the leading rising edge and returns to idle | Last clock fails to return low before deselect. Counting rising edges alone misses this. |
| 15 CS-high gaps of 3.800 µs; no gap between bytes with CS still low | Additional 10–11 µs at idle with CS low between bytes; 2–3 µs high **between transactions** | No required selected gap; high times also too long if interpreted as separate transactions |
| All successive rising edges within each byte 1.000 µs apart; all intervals between successive selected SCK transitions within a byte 500 ns | 1 MHz ±0.5% mean, 450–550 ns half-cycle | Observed interior clock cadence matches. It does not repair the boundary edges. |
| Digital MOSI minimum setup and hold at the 128 rising edges both 500 ns; MOSI and MISO decode to `00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2` | ≥100 ns project MOSI setup/hold at the peer | Digital margins only; measured as nearest MOSI transitions before/after each edge. No external slave or loaded pad. |

**How this was checked.** The [original capture](../../glasgow-c3-planning/spi-loopback/sim/README.md) used frozen B17 `57c21a7`, not D07-v2. The TT top drives P0=SCK, P1=MOSI and P3=CSn; an ideal zero-delay jumper connects P1 to P2=MISO. [Input hashes](inputs.json) bind both traces, the 256-byte SPI image and all seven frozen RTL files. The earlier host result (DONE/01, 5,049 ticks; exact READ_RX, 24 CRC-valid replies) remains valid for that loopback.

The [VCD scorer](audit.py) timestamps either polarity of SCK at 1 ps resolution and checks CS/SCK boundary coincidences. The [CSV cross-check](crosscheck.py) reconstructs windows from all 6,408 falling-clock samples, 25 ns after the corresponding rising-clock pin transitions. After correcting the sample offset, all 16 window records match, including both absolute CS edges, edge counts, relative delays, polarity and bytes. The CSV and VCD represent the **same run**, not independent simulations. From the repository root:

```sh
DIR=evidence/G5/g503-cdc-2026-11-21/spi-mode0-window-audit
SIM=evidence/G5/glasgow-c3-planning/spi-loopback/sim
python3 -B "$DIR/audit.py" "$SIM/pins.vcd" --strict  # expected exit 2: waveform violations
python3 -B "$DIR/crosscheck.py" "$SIM/pins.csv" "$DIR/result.json"  # expected exit 0: agreement
```

**Limits and next criterion.** TI SLASE59F Table 5-18 gives device limits; the tighter lead/lag envelope, byte gap and single-select shape are project requirements. The trace neither tests a real TI slave's return delay and buffer service nor qualifies voltage thresholds, slew, board or installed pads. A future positive claim needs a single selected transaction with low idle SCK, all 128 clock pairs and every gap checked before scoring the 350 µs deadline. The 307 µs in the workload is a calculated bound, not an observation. No new simulation, board access, RTL or constant changes, or gate acceptance.
