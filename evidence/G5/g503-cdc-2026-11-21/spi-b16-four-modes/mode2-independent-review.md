# Independent read-only review — B16 G4.02 `s3-mode2-16`

**The eighth rise exists and restores high idle, but is late in 16/16 bytes.** In the saved 1 ps VCD I decoded resolved `tb.raw_pins` (id `!`, CSn=bit 3, SCK=bit 0), delimiting each byte by CSn falling/rising. Each window contains 16 alternating edges from fall1 through rise8. Its 15 measured inter-edge widths are 14 × 500 ns followed by **1,450 ns low** (29 × 50 ns, not 10 ticks). In byte 0, CSn falls at 64,725 ns; fall1 68,075; fall8 75,075; rise8 76,525; CSn rises 77,475. No extra/ninth clock. The final low exceeds the project’s 450–550 ns range by 900 ns. CS lead/lag were separately 3,350/950 ns in every byte; the 15 CS-high gaps were 3,800 ns each. No analog or hardware claim.

**Mean intra-byte clock, with endpoints explicit.** The first physical edge to the last spans 15 half-periods, not eight whole periods: `(15/2) / 8.450 µs = 0.887574 MHz` (−11.24%; spec 0.995–1.005 MHz). Seven complete trailing-edge periods, rise1→rise8, independently give `7 / 7.950 µs = 0.880503 MHz`; seven sample-to-sample periods fall1→fall8 give 1.000000 MHz but omit the late return. Do not divide 8 by the first-to-last edge time, count CS lead/lag, or infer a sixteenth measured half-period from idle. If explicitly using the program’s **scheduled** initial high half (500 ns from phase0 entry, no physical edge) as the eighth-cycle accounting boundary, the inferred eight-bit span is `0.500 + 8.450 = 8.950 µs`, or `8 / 8.950 = 0.893855 MHz`; this is not a separate pad-edge measurement.

**Why the historical PASS is consistent.** Row 5 `bits` repeats 8 high/low 10-tick phase pairs, starts already high and specifies `exit_cmd=0` (no exit write); after the final low, row 6 `sck_rst` sets pin 0 high; row 7 raises CSn. Core `rtl/dut/g2_c128.sv` handles that GPIO as a separately eligible scalar record (rather than writing GPIO on PHASE retirement). Fall8→rise8 contains the last 10 phase ticks plus 19 ticks before the scalar write. Generated `tb.sv:704–733` counts transitions and emits levels, not timestamps; `tb/check_g402.py:69–101,139–149` reads only native.log and compares counts, levels and terminal fields, not single-edge timing. All 16 SBYTEs are `falls=8 rises=8 end_sck=1 gap_sck=1`; data matched, `ticks=5353`, `done=1 fault=0 tx=16 rx=16 reason=01`. The terminal tick check is cross-run stability, not a check for this edge. Thus a legal restore versus a delayed restore preserving these observables is indistinguishable to the historical checker.

**Provenance.** Full computed SHA-256s below (relative to `evidence/G4/g402-spi-2026-11-16` except `docs/...` and `evidence/G1/...` relative to repo root). Current retained VCD matches `vcd-regeneration-2026-11-18.sha256`, not the superseded original manifest’s `30fe4a12221ce7c5507aa4bb37e2a668ee90de89ea11ac96a1cb500558a4bdda`. Only read and decoded archived evidence; no simulation, hardware, git or repository writes.

```text
1e0907eeec7fbf397034b3dcf2fc8e218b38a5a71230deaafe1c07086b1b093f  out/s3-mode2-16/native.log
8e99df05141b0d5a9ae73b4526f08ca76045827f17586133282ac84c28011a89  out/s3-mode2-16/trace.vcd
c79f971af89e91cc4cf3f7cd53f37b680e89958168ea8109cc1baa9702ed1ce2  out/s3-mode2-16/verdict.json
05bdb5caf1d4e6fb56a63466fbf18b7e4341b193de3dca9f0eefceddba484569  out/s3-mode2-16/tb.sv
9d625c4429f801a6e24e7375fcc4917d7b8dbad76f40474911c1a44bfd3d92da  tb/check_g402.py
216ea5ca430b35433a62ef50db7328f59a72f84850295f21a2c6ba925a1d7303  tb/gen_tb_g402.py
ddf10f7d00527573f444915ae129a77384be375f1ec86caff3a88aab19ca0bc4  tb/build_g402.py
e748c6adfcfdb9eddd627b4d7ce8590fb81f2e3fe3899138e07ac2f6da7c6a2e  scenarios/s3-mode2-16.json
c2b6476af5f4c6b7342efa230af0fb3db18229b79c869c309a83ffa7f4289fa7  out/s3-mode2-16/scenario.json
4a8f9042a9fb603ae4c9cebb59477b08d2b135ea671ccaae0cf2c1287ab37f11  tools/goldens/spi_mode2/program.json
a4a1eb472396233b1125a6d4a09ca57677caa31ba79682bb806299a02f787513  tools/goldens/spi_mode2/img.bin
d172869c5b711be11b10394fcfb6444d34475f6a242981b008fb8fdd572f55aa  tools/goldens/spi_mode2/img.img
792060a35bc928c5373339ba808a87fe364e5bab7859b6df60ac55059a3179a1  tools/goldens/spi_mode2/img.rows.hex
bfe2dac97da2013ad82bd62520a8b921b88aa87a3a672cbe1aebc0ecdb81abc2  tools/goldens/spi_mode2/img.lst
08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535  rtl/g303_nibble_host.sv
00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4  rtl/dut/g2_ac_pins.sv
a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4  rtl/dut/g2_ac_scalar_decode.sv
647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84  rtl/dut/g2_ac_serial_payload.sv
1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253  rtl/dut/g2_c128.sv
197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150  rtl/dut/g2_record_fetch.sv
7a5683dc5dd028681e5606f9c9df795da23ff59b323f7dfd40e294ccc0b79409  evidence/G1/specification-2026-10-16/timing-values.json
45220bddf2d949ed1eaac000e1bfce1bf7d0593091138d0b400ae893fc6660fa  docs/workloads.md
248a21d5b5f5a7fc4ec18b4f8987ac8fa0ca2d5e9743b6488586035da95b4667  docs/g2-logic-table-draft.md
```
