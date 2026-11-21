# G5.04 read-only timing review — SPI mode 0 interior SCK edge

**Recommendation:** Use the accepted G4.02 `s1-mode0-16` fixture (G4.04 B17 segment `run_spi0`) for one native, same-terminal timing negative control. Change only the phase split of the SCK-producing row in a future scratch mutant. This is a proposal, not a retained mutant kill or execution approval.

## Matched clean reference

- The G4.07 owner decision accepts G4 and freezes `baseline-hw-v0.1` at `57c21a7cb1eef068f5973191520fc33b270c0293`. The freeze manifest lists `spi-m0` with the G4.02 image, program and scenario; all three local SHA-256s match. The six G4.04 host/core source copies also match the freeze inventory (the digital bench does not instantiate the TT wrapper).
- The standalone B16 and B17 full-baseline segment have byte-for-byte matching BEGIN, 16 WRITE, COMMIT, ARM and START frame inputs, with the same mode-0 peer bytes `80`–`8f`. A read-only comparison of the retained VCD `raw_pins[3,0]` (CSn/SCK) transition calendars, rebased to each printed RUNSTART, found **287/287 identical transitions** between that marker and the terminal interval. This qualifies a matched **clean** pin reference, not an existing negative control. The B17 `run_spi0` returns exactly 16 bytes `80`–`8f`, DONE=1, fault=0, reason `01`, TX=RX=16, `ticks=5049` (`wt=5051` is bench wait time, not run time).
- G4.05 `fire-timelines.json` and `recon-spi-m0.json` pin the first zero-based image row 5 (`bits`) window to ticks 114–274 inclusive, between `cs_low` retirement at 57 and `cs_high` at 293. Row 15 END is tick 5049. These are the G4.05 *row ticks*: the retained bench prints RUNSTART on a falling edge, so the raw positive-edge VCD timestamp for tick N is RUNSTART time + `(N−0.5) × 50 ns`. For example, B17 `RUNSTART tick=60961` means 3,048,050,000 ps at the falling edge; first in-window SCK rise was at 3,054,225,000 ps, or +123.5 clocks from that marker (row tick 124). A future bench should capture clock and accepted RUN-entry explicitly; do not require absolute timestamps to match if host setup moves.

## Proposed fault and oracle

**Scope:** One intentional DUT timing fault, isolated to the ungated SPI-mode-0 PHASE row at image row 5 (`bits`, byte PC `0x50`) in a disposable copy of the B17 core. For this fixture only, shift the phase-0/phase-1 boundary one 50 ns tick later on each of the eight pairs in each byte: **11 ticks low, 9 ticks high** instead of 10/10. Keep the 20-tick pair and 160-tick row durations, phase actions/order, offsets relative to each phase entry, row dispatch and all other logic unchanged. Keep the frozen image, host frames, pin policy, peer and checker input identical. This is a duty-cycle/interior-edge timing fault, not a CPHA inversion or a loader/control-flow fault. Scope describes behavior, not a patch.

| Raw/digital observable, first CS window | Clean/restored (retained tick reference) | Mutant prediction, not executed |
|---|---:|---:|
| CSn (`uio3`) falls | 57 | 57 |
| First SCK (`uio0`) rise | 124 | **125** |
| Following SCK fall / rise | 134 / 144 | 134 / **145** |
| Next SCK fall; last SCK rise | 154; 264 | 154; **265** |
| Row 5 retirement (optional internal corroboration) | 274 | 274 |
| CSn rises | 293 | 293 |
| DONE / END (run ticks) | 5049 | **5049** |

Use settled resolved `raw_pins`, SCK/CSn value and OE (DUT drives both), and the measured clock/RUN marker in clean, mutant and byte-identical restored controls. Gate each measurement by CSn and explicit edge ordinal, and fail on missing/extra edges. The named timing assertion should require SCK rise #1 at tick 124 (and rise #2 at 144), or require the measured fall→rise→fall intervals around rise #2 to be 10/10 ticks (mutant 11/9). The first window starts at Low, so it has no physical first fall; do not measure a low half-period from CSn assertion or require eight falls there. The next window provides an additional witness: SCK fall/rise/fall at 426/436/446 clean, predicted 426/437/446 mutant. An edge-count-only checker and a 20-tick rise-to-rise checker would both miss this mutation.

Require clean and restored timing PASS and a complete mutant run failing the named raw-pin timing assertion. Require unchanged CSn calendar, terminal tick/reason and TX/RX counts across the three variants. Also require exact MOSI bytes and successful READ_RX length/data to remain unchanged for timing-only credit; they are expected to match because the peer changes MISO on falling edges and the sample remains on the rising phase entry. A framing failure, payload change, timeout, changed terminal, or trace edit is not a substitute. Retain source identities, mutation scope/diff and independent observation evidence in any authorized run. Limit credit to this digital SPI case, not wrong CPHA, physical pads, arbitrary PHASE lengths or G5.04 closure.

## Retained evidence consulted

- `evidence/G4/g407-freeze-20261118/{freeze-decision-20261119.md,freeze-manifest.json}`.
- `evidence/G4/g402-spi-2026-11-16/{tools/goldens/spi_mode0/program.json,out/s1-mode0-16/}` and `evidence/G4/g404-switching-2026-11-17/out/s3-full-baseline/{scenario.json,native.log,trace.vcd}`.
- `evidence/G4/g405-budgets-2026-11-17/{recon-spi-m0.json,fire-timelines.json,b17-reverification.json}`.
- G5.01 `h3-sdel-299-300` confirms a UART peer-grid shift but changes terminal `28083→28084`; `f1-clean`/`f1-shift` also changes terminal (`28084→28865`) and data. Neither is a same-terminal native timing kill. G5.04’s existing synthetic +1 interior contrast has the right shape but is not native fault injection.

Only retained files were read and compared. No simulator, project runner, edits to source/evidence, Git writes or Notion writes.
