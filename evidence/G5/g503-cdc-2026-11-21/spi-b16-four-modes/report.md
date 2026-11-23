# Four B16 SPI modes: byte results versus peer timing

All four archived 16-byte fixtures transferred the expected data in both directions. **None produced the selected 16-byte transaction under one CS assertion.** Mode 2 has a further failure hidden by its correct clock-edge count: the final low pulse is **1.450 µs** in every byte. The selected maximum is 0.550 µs.

| Mode (CPOL/CPHA) | SCK at CS assertion / release | CS lead / lag (µs) | Intervals between SCK transitions while selected (µs) |
|---|---|---|---|
| 0 (0/0) | Low on first assertion, high on next 15 / always high | 3.350 first, 2.850 later / 1.450 | 0.500; first window has 8 rises but only 7 falls |
| 1 (0/1) | Low / low | 2.850 / 1.450 | 0.500 |
| 2 (1/0) | High / high | 3.350 / 0.950 | 0.500 except last low half of each byte: 1.450 |
| 3 (1/1) | High / high | 2.850 / 1.450 | 0.500 |

Lead and lag use the first and last **transition of either polarity**, not necessarily a sample edge. All four miss the project's 0.500–0.600 µs lead and lag envelope. Each run has 16 selects of one byte each and 15 CS-high gaps of 3.800 µs, rather than 10–11 µs between bytes with CS **still low**. Even if treated as separate transactions the high gap exceeds the selected 2–3 µs. These are project waveform violations, not violations of the TI 3 V minimum STE lead/lag times. No aggregate first-to-last duration is credited against the 350 µs single-window deadline.

**Why mode 2 passed the historical checker.** It samples on falling edges. The seven sample-to-sample periods per window are exactly 1.000 µs. After the eighth fall, however, row 6 (`sck_rst`) restores SCK high with a separate GPIO instruction. In the first window CS falls at 64.725 µs, the first SCK fall is at 68.075 µs, the eighth fall at 75.075 µs, the restore rise at 76.525 µs and CS rises at 77.475 µs. The low pulse is 29 nominal 50 ns clocks, 19 clocks longer than the regular low half. Every window still has eight rises and eight falls and ends high. The [historical checker](../../../G4/g402-spi-2026-11-16/tb/check_g402.py) checks counts, boundary levels and bytes, not the timestamp of that restore edge. Seven regular sample intervals do not establish eight conforming clock cycles.

**Evidence and scope.** [Workload §§5.1–5.3](../../../../docs/workloads.md); [historical G4.02 report](../../../G4/g402-spi-2026-11-16/report.md); [input hashes](inputs.json); [per-window results](result.json). The [offline scorer](score.py) reads the settled `tb.raw_pins[7:0]` values from four original 1 ps VCDs. It decodes P1=MOSI and P2=MISO at the conventional sample edge for each mode and compares against the fixture vector, not the peer's captured bytes. All 64 bytes per direction match. It distinguishes this from the original four passing verdicts. These are B16 digital host/core fixtures, not the frozen B17 top; for B17 see the separate [mode-0 loopback audit](../spi-mode0-window-audit/report.md). The all-256 scenarios, real TI peripheral, return delay, and installed pads were not scored. No resimulation, hardware access, RTL, golden, constants, or historical verdicts changed.

Reproduce from the repository root: `python3 -B evidence/G5/g503-cdc-2026-11-21/spi-b16-four-modes/score.py --strict`. Expected exit **2** for the selected workload violations. Without `--strict` it emits the same JSON and exits 0. For a future positive result, require a single selected exchange and score every half-cycle including the last, not just adjacent sample edges.
