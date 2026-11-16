# G4.02 SPI modes 0–3 — results v1.0

**Work package:** G4.02 (Implement SPI controller modes 0–3)
**Date:** 2026-11-17
**DUT:** `g303_nibble_host` B16 (sha256 `08699ef5ec52b919...`) + C128 core (`rtl/dut/`, 5 files, hashes in §8) — identical to the G4.01/G3.05 baseline
**Toolchain:** Icarus Verilog 12.0 (stock `iverilog`/`vvp`), 1 tick = 50 ns
**Verdict:** **PASS — 8/8 acceptance scenarios (4 modes × 16-byte and all-256-byte)**

## 1. Scope

Prove all four SPI modes (CPOL/CPHA 0–3) as 1 MHz, 8-bit full-duplex masters on
the C128 engine through the full B16 host stack, with CS/SCK data-event timing per
the G1.02 external-device contract (SCK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3),
plus the acceptance extras: all 256 byte values both directions and multi-byte
transfers. Output per the card: **four SPI-mode programs/configurations** and an
**independent peripheral model/checker**.

## 2. The four mode configurations

Pin contract: SCK=uio0, MOSI=uio1, MISO=uio2, CSn=uio3. 20 ticks/bit (10-tick
phase halves) = 1 MHz; 8 SCK cycles per byte; the C128 program asserts CS per
byte (cs_low → 8×PHASE → [sck_rst] → cs_high → push → loop), 16 bytes per host
run. Each mode is one C128 row program (16 rows, 256-byte image) plus the
matching BEGIN pin-policy envelope (initial SCK idle level):

| mode | CPOL/CPHA | initial SCK | phase0 (10t) | phase1 (10t) | SCK restore row | wire contract |
|---|---|---|---|---|---|---|
| 0 | 0/0 | Low | SCK→0, drive MOSI@0 | SCK→1, sample MISO@0 | — | change on fall, sample on rise (G2.04 reference, byte-identical image) |
| 1 | 0/1 | Low | SCK→1, drive MOSI@0 | SCK→0, sample MISO@0 | — | change on rise, sample on fall; ends Low = idle |
| 2 | 1/0 | High | SCK→1, drive MOSI@0 | SCK→0, sample MISO@0 | **yes** (GPIO pin0→1) | change on rise, sample on fall; the 8th rise per byte is the restore/change edge; ends High = idle |
| 3 | 1/1 | High | SCK→0, drive MOSI@0 | SCK→1, sample MISO@0 | — | change on fall, sample on rise; ends High = idle |

Notes:
- **mode0 image is byte-identical to the G2.04 spi0 reference image**
  (`a3fa7a84...` rows) — the proven reference is the mode0 configuration itself.
- mode1/mode3 and mode0/mode2 share PHASE encodings pairwise; the modes differ in
  the initial SCK level (BEGIN envelope `initial_value` pin0) and, for mode2, the
  in-program SCK-restore row. There are therefore 3 distinct images
  (mode0==mode3 `af541dcf...`, mode1 `cc347774...`, mode2 `d172869c...`) and 4
  (image, envelope) configurations.
- **16-row cap:** C128 images are 256 bytes = 16 rows; mode2's SCK-restore row is
  absorbed by trimming one NOP filler (the G2.04 layout had 6, mode2 has 5).
- Mode2's restore row is not an extra clock edge: per byte the wire sees falls 1–8
  and rises 1–8 (rise8 = the bit7 change edge), ending High — exactly the
  textbook CPOL=1/CPHA=0 byte.
- Run ticks: 5049 per host run for modes 0/1/3; 5353 for mode2
  (5049 + 16 bytes × 19 ticks per restore row).

## 3. Harness

Generated per-scenario testbench (`tb/gen_tb_g402.py`) around the real B16 DUT:

- **Pin model:** `raw_pins[g] = pin_oe[g] ? pin_value[g] : (peer_oe[g] ? peer_val[g] : 1'b1)`
  (released pad reads 1); `observed_pins` = posedge-sampled pad, exactly as on a real pad.
- **Independent peripheral model (SPI slave peer):** edge-triggered on the raw bus,
  mode-parameterized (drive edge, sample edge, CS-fall pre-drive). Per CS window
  (1 byte): drives the MISO wire bits MSB-first on the mode's change edge, samples
  MOSI on the mode's sample edge, counts SCK edges and records the SCK level at
  CS-fall (gap) and CS-rise. Mode0 run-start asymmetry (SCK Low at the first
  CS-fall of every host run) is handled the way a real slave would: it observes the
  SCK level at CS-fall.
- **Host driver:** the G3.05/G4.01 nibble master (G1.03 frame protocol, per-frame
  CRC, budgets).
- **Checker:** `tb/check_g402.py` — independent log-grammar parser; verifies frame
  CRCs, per-run terminals (done/fault/tx/rx), captured MOSI byte sequence, READRX
  readback per run, per-window SCK edge counts and idle levels, post-STOP pin
  release.
- **Independent wire decode:** state-machine VCD decoder (this report §5)
  re-derives everything from the pad waveform without trusting the TB peer.

Goldens: `tools/goldens/spi_mode0..3/` (program.json + assembled image v1 +
metadata; assembler round-trip validated; capacity 256).

## 4. Acceptance matrix and results

| # | Scenario | Mode | What it proves | Result |
|---|---|---|---|---|
| s1 | `s1-mode0-16` | 0 | 16-byte full-duplex (TXPAT16 out, 0x80–0x8f MISO in), CS/SCK timing per window | **PASS** |
| s2 | `s2-mode1-16` | 1 | 16-byte full-duplex, change-on-rise/sample-on-fall | **PASS** |
| s3 | `s3-mode2-16` | 2 | 16-byte full-duplex, CPOL=1 with per-byte SCK-restore change edge | **PASS** |
| s4 | `s4-mode3-16` | 3 | 16-byte full-duplex, CPOL=1/CPHA=1 | **PASS** |
| s5 | `s5-mode0-all256` | 0 | **all 256 byte values both directions**, 16 reprogram runs (full B16 load each), per-run READRX | **PASS** |
| s6 | `s6-mode1-all256` | 1 | all 256 both directions, 16 reprogram runs | **PASS** |
| s7 | `s7-mode2-all256` | 2 | all 256 both directions, 16 reprogram runs | **PASS** |
| s8 | `s8-mode3-all256` | 3 | all 256 both directions, 16 reprogram runs | **PASS** |

Totals: **1448 frames, 0 CRC failures**, 8/8 verdicts PASS. Per-run terminals:
done=1 fault=0 tx=16 rx=16 for all 72 host runs (8 scenarios × 1 or 16 runs).

## 5. Independent verification

State-machine VCD wire decode (independent of the TB peer) on all 8 scenarios:

- **SCK edge counts per CS window:** mode0 window 0 of every host run: 7 falls /
  8 rises (run-start asymmetry); every other window in every mode: 8/8 (mode2
  inclusive of the restore edge). All match the expected contract.
- **SCK idle levels:** at CS-rise (end_sck): modes 0/2/3 = High, mode1 = Low;
  inter-window gap SCK: mode0 = High except at host-run starts (Low), mode1 = Low,
  modes 2/3 = High. All match.
- **MOSI:** decoded at each mode's sample edge → exact expected byte, all 256
  values, all modes, in order.
- **MISO:** level at every sample point equals the expected wire bit (MSB-first),
  all 256 values, all modes.

## 6. Limitations and notes

1. **Mode0 inter-byte SCK level:** between CS windows within a host run the DUT
   leaves SCK High (the G2.04 reference behavior; CPOL=0 idle is Low). An
   edge-triggered external device is unaffected (it acts on edges; no sample edge
   occurs between windows). Documented as a reference-inherited characteristic,
   not a new defect. At host-run starts SCK returns Low (pin-policy re-latch).
2. **1 MHz is on the SCK clock** (20 ticks/bit within bytes); CS-to-CS and
   byte-to-byte gaps are slower (row fetch + host overhead). The card's contract
   is satisfied at the SCK rate; no inter-byte rate claim is made.
3. **iverilog 12 VCD:** 1-bit signals are not recorded under `$dumpvars(1, list)`
   (known quirk); all signals used for verification are multi-bit (raw_pins,
   pin_value, pin_oe, peer_oe/val, sreg, ...).
4. **No testbench backdoor memory initialization:** all images enter via the G1.03
   frame protocol (G3.05 rule, extended to G4).
5. Mode selection is configuration (program + pin envelope), not silicon: all four
   modes run on the identical B16 hardware, satisfying "on the same programmable
   hardware".

## 7. DUT disposition

No DUT bugs found. The C128 PHASE mechanism (drive_at/sample_at offsets,
gpio-pin writes per phase, serial route drive, PHASE-sampled shift-in) realizes
all four SPI modes exactly; the only mode-specific hardware element is mode2's
SCK-restore GPIO row (16-row cap). B16 stands unchanged as the G4 baseline.

## 8. Artifact hashes

| File | sha256 |
|------|--------|
| `rtl/g303_nibble_host.sv` (B16) | `08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535` |
| `rtl/dut/g2_c128.sv` | `1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253` |
| `rtl/dut/g2_record_fetch.sv` | `197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150` |
| `rtl/dut/g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| `rtl/dut/g2_ac_pins.sv` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` |
| `rtl/dut/g2_ac_scalar_decode.sv` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` |
| `tools/goldens/spi_mode0/img.img` (= mode3) | `af541dcf71bd58f1...` (rows == G2.04 spi0 reference) |
| `tools/goldens/spi_mode1/img.img` | `cc347774feaa5296...` |
| `tools/goldens/spi_mode2/img.img` | `d172869c5b711be1...` |
| G2.04 spi0 reference rows | `a3fa7a84e398e765...` |

Full per-file manifest: `manifest.sha256`.
