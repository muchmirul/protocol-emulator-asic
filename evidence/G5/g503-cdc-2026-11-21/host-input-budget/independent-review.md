# B17 host input: 10 ns setup is not met in the archived macro timing evidence

**Result.** 28 of 42 characterized setup checks exceed 10 ns. All 42 characterized hold checks fit 5 ns. The slow saved path report also contains actual **`ui_in[0]`-started** paths, not merely peripheral `uio_in` paths or register-to-register checks. Neither source is package/board/silicon qualification. No timing or design change, STA/build job or board access was used for this review.

## Saved host-started path, with the edge epochs kept separate

Source root: `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/runs/phys-01/55-openroad-stapostpnr`. Report: `nom_slow_1p08V_125C/max.rpt:110263–110642` (first host path, 257th of 1,000). 16 start at `ui_in[0]`, all rising at the port and ending at the 16 `dut.img_crc` register bits. The reported slacks for these 16 range from +6.369401 to +7.640182 ns. None start at `ui_in[1:6]`. `uio_in[5]` is a different port. Slow `min.rpt` contains **no** `ui_in` start among 1,000 paths. These are truncated lists; do not infer that omitted paths have no timing requirement.

First host path: `ui_in[0]` rise → `_62661_/D` fall (`Q` is `dut.img_crc[3]`; `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/runs/phys-01/final/nl/tt_um_g3_c128_256.nl.v:227047`). For this check:

- SDC launch edge = 0; maximum input external delay = +5.000000 ns **after** launch; port row = 5.004807 ns including driver increment; data arrival at flop D = 44.146526 ns. This arrival is not the macro setup requirement.
- Nominal next rising capture edge = 49.994999 ns; at flop CLK = 51.189804 ns. With −0.500000 uncertainty, 0 CRPR and −0.173877 cell setup, required D arrival = 50.515926 ns. Reported slack = **+6.369401 ns (MET)** under this SDC (rounding at six decimals).
- Holding the modeled slew, delays and capture side fixed, the latest passing *external delay* on this path is 5 + 6.369401 = 11.369401 ns after launch. Relative to next nominal edge this is a required lead of 49.994999 − 11.369401 = **38.625598 ns**, not 6.369401 ns. With input allowed to arrive just 10 ns before capture (external-delay reference 39.994999 ns), the same path has approximately **−28.625598 ns** slack. This is arithmetic on the archived check, not a new STA result. The small input/clock driver increments in the report are modeled; the comparison is in the report's nominal-clock/external-delay frame, **not** measured threshold times at pads.
- Separate macro Liberty `setup_rising` constraint on `ui_in[0]` rise is **36.19862 ns**, a 26.19862 ns shortfall. It is an extracted scalar pin constraint, not raw propagated-path slack, the `library setup time` of the endpoint flop, or the path-derived 38.625598 ns. Do not average or substitute the two. They answer different checks, and both reject the proposed margin. The path report includes explicit uncertainty, derating, driver and propagated tree; `nom_slow_1p08V_125C/sta.log:456338` notes removal of clock latencies before writing timing models. The saved artifacts do not apportion the entire numeric difference to one component.

Controls: `nom_typ_1p20V_25C/max.rpt` and `nom_fast_1p32V_m40C/max.rpt` also have 16 of 1,000 `ui_in` starts (all bit 0), first `_62661_` slack +20.300064 and +28.795820 ns, respectively. Typical `min.rpt`: zero of 1,000. Fast `min.rpt:34495…`: one of 1,000 (`ui_in[1]` rise → `_62647_/D`, +0 external delay, same-edge capture, D arrival 1.245342, required 1.087976, hold slack +0.157366 ns). This is corroboration for one fastest-corner path, not 42 direct hold-path reports. Constraints: `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/constraints/screening.sdc:23,47–48,71,77–78`; period/uncertainty/derate in `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/runs/phys-01/55-openroad-stapostpnr/config.json`; `nom_slow_1p08V_125C/clock.rpt` confirms printed period. The +5 max / 0 min external arrival constraints give nearly 45 ns of setup lead / 0 ns of externally guaranteed hold at this period, **not** a 10/5 adapter check.

## Independently read scalar Liberty checks (ns)

`/home/dev/protocol-emulator-asic-qwen/docs/interfaces.md:29–36,63` sets the mapping and the conditional 10/5 ns target. For `ui_in[0:6]` there are rise and fall data constraints against rising `clk` in each of three macro models (`time_unit: 1ns`). Reserved `ui_in[7]` has no setup or hold timing arc and is not counted. Worst setup (larger of the two data-edge requirements):

| `ui_in` bit | fast | typical | slow |
|---|---:|---:|---:|
| 0 | 14.90135 | 22.96945 | 36.19862 |
| 1 | 14.26307 | 22.01932 | 34.70521 |
| 2 | 14.62429 | 22.56485 | 35.58048 |
| 3 | 14.26886 | 22.02958 | 34.72508 |
| 4 | 4.18236 | 6.35284 | 10.26995 |
| 5 | 2.58498 | 3.89790 | 6.26900 |
| 6 | 4.76148 | 7.22379 | 11.72214 |

Both edges fail setup on bits 0–3 at all three corners. Both edges on bits 4 (`H_VALID`) and 6 (`STOP`) also fail at slow; bit 5 (`R_READY`) fits all three setup models. Setup shortfall counts: fast 8/14, typical 8/14, slow 12/14. Most demanding hold check (least negative) is −0.75185 ns fast (bit 1, rise), −1.15845 ns typical (bit 1, fall), −1.91892 ns slow (bit 1, rise). Worst modeled hold margin against +5 is **+5.75185 ns**. Negative hold is a signed requirement relative to related clock edge; it is not a negative margin. No hold shortfall cancels a setup shortfall.

Primary models (relative to the report root above; SHA-256):
- `nom_fast_1p32V_m40C/tt_um_g3_c128_256__nom_fast_1p32V_m40C.lib` `8b0f2cebc3179b0333129a92965272190d876ef39ac86c904fb01d2cc33b17b7`
- `nom_slow_1p08V_125C/tt_um_g3_c128_256__nom_slow_1p08V_125C.lib` `7b6e140a25e8de2a1bf633983e07c4023e6a04ad5a2694e795bfb4c6ac894b2d`
- `nom_typ_1p20V_25C/tt_um_g3_c128_256__nom_typ_1p20V_25C.lib` `64e550d21429f7d49c1d9bc19d362ab20d546808771b60be688dada08c68a1f7`

Their bytes match `/home/dev/protocol-emulator-asic-qwen/evidence/G5/g503-cdc-2026-11-21/host-output-budget/models/`; independent extraction agrees with every entry in `/home/dev/protocol-emulator-asic-qwen/evidence/G5/g503-cdc-2026-11-21/host-input-budget/result.json`. Slow `max.rpt` SHA-256 `e16ef90566b3b2bfe12fc5d39e1faefd2fa1bf833dfa8f3ace4715982e32d8a4`; slow `min.rpt` SHA-256 `a492d0133fada1bd56eb94b1c37b54eddd7995d569e21f206be436503b230030`. No inference about path sensitization in every transaction, missing PVT models, pad delay, board skew, operating frequency qualification, or gate approval.
