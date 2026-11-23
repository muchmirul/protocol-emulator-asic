# Independent review: rising `clk` to the eight `uo_out` pins

**All 336 tabulated macro delays are below 15 ns.** At 1 fF the worst is **8.33920 ns**, slow `uo_out[5]` (`R_VALID`) rising. At 300 fF it is **12.12635 ns**, slow `uo_out[0]` (response bit 0) rising. The corresponding differences from 15 ns are **6.66080 ns** and **2.87365 ns**. These differences are not measured package or board margins.

`/home/dev/protocol-emulator-asic-qwen/docs/interfaces.md:63` defines a *conditional package-level* target of outputs valid within 15 ns of their generating rising edge. The Liberty arcs end at the hard macro, at its modeled threshold (50% rise/fall), not at an external receiver. The model does not qualify pad/package delays, board loading/skew, or board threshold crossings. The comparison is limited to the three retained corners and seven characterized loads; no interpolation, extrapolation, simulation, STA rerun or hardware check was used.

## Sources and selection

Step: `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/runs/phys-01/55-openroad-stapostpnr`. For each `<corner>`, the model is `<corner>/tt_um_g3_c128_256__<corner>.lib`. SHA-256 of the physical-run copies:
- `nom_fast_1p32V_m40C`: `8b0f2cebc3179b0333129a92965272190d876ef39ac86c904fb01d2cc33b17b7`
- `nom_typ_1p20V_25C`: `64e550d21429f7d49c1d9bc19d362ab20d546808771b60be688dada08c68a1f7`
- `nom_slow_1p08V_125C`: `7b6e140a25e8de2a1bf633983e07c4023e6a04ad5a2694e795bfb4c6ac894b2d`

In each model I selected exactly one timing group per `pin("uo_out[n]")` with `related_pin : "clk"` and `timing_type : rising_edge`. I read the `cell_rise` and `cell_fall` values, not `rise_transition` / `fall_transition` (slew), and excluded `ena` and `rst_n` combinational arcs. This gives 24 pin/clock arcs, 48 polarity rows and 336 entries. In every selected group `time_unit` is inherited from the library (`"1ns"`); `template_1.variable_1` is `total_output_net_capacitance`, with `capacitive_load_unit (1,pF)`. All 48 tables use the same grid, **1, 23.4, 39, 64.8, 108, 180, 300 fF** in order. Each row increases with load. Here rise/fall always denotes the **output** edge; the launching clock edge is always rising.

## Worst of the eight bits at the first and last loads

| Corner | Output edge | 0.00100 pF: bit, delay (ns) | 0.30000 pF: bit, delay (ns) |
|---|---|---:|---:|
| nom_fast_1p32V_m40C | rise | [5], 3.43278 | [1], 5.00048 |
| nom_fast_1p32V_m40C | fall | [5], 2.72313 | [1], 3.36727 |
| nom_typ_1p20V_25C | rise | [5], 5.18224 | [1], 7.61391 |
| nom_typ_1p20V_25C | fall | [5], 4.10121 | [1], 5.01629 |
| nom_slow_1p08V_125C | rise | [5], 8.33920 | [0], 12.12635 |
| nom_slow_1p08V_125C | fall | [5], 6.46721 | [1], 7.94554 |

## Raw detailed-report check

The slow `max.rpt` (setup) and `min.rpt` (hold) each contain 1,000 reported paths. All 1,000 endpoints in each file are flip-flops; neither report mentions `uo_out`. Nor do the slow step’s `checks.rpt` or other `.rpt` files name those ports. Thus the archived detailed reports in this step do **not** provide an independent numerical path-to-port cross-check. Internal path arrival times and aggregate setup/hold slack are not substitutes. Also, the run's screening SDC (`c128/constraints/screening.sdc` with `OUTPUT_CAP_LOAD=6` from step `config.json`) specifies 6 fF for reported paths; that is not a Liberty load knot.

## Full extraction

Column headers after `Lib line` are **loads in pF**; all table values are **delays in ns**. `Lib line` is the start of the rising-clock timing group in that corner's original file. Bits [3:0] are response data, [4] `H_READY`, [5] `R_VALID`, [6] `RUNNING`, [7] `ALERT` (`docs/interfaces.md:37–44`).

### `nom_fast_1p32V_m40C`

| `uo_out` bit | Edge | Lib line | 0.00100 | 0.02340 | 0.03900 | 0.06480 | 0.10800 | 0.18000 | 0.30000 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | rise | 1549 | 3.15991 | 3.36864 | 3.47779 | 3.64083 | 3.89593 | 4.30216 | 4.96280 |
| 0 | fall | 1549 | 2.52681 | 2.62228 | 2.66690 | 2.72790 | 2.81244 | 2.93346 | 3.11509 |
| 1 | rise | 1462 | 3.34014 | 3.47046 | 3.55745 | 3.70050 | 3.93967 | 4.33678 | 5.00048 |
| 1 | fall | 1462 | 2.50765 | 2.58394 | 2.62973 | 2.70358 | 2.82612 | 3.02957 | 3.36727 |
| 2 | rise | 1375 | 3.15837 | 3.36710 | 3.47626 | 3.63930 | 3.89440 | 4.30063 | 4.96127 |
| 2 | fall | 1375 | 2.52535 | 2.62083 | 2.66546 | 2.72647 | 2.81102 | 2.93206 | 3.11369 |
| 3 | rise | 1288 | 3.34181 | 3.46932 | 3.55590 | 3.69866 | 3.93735 | 4.33456 | 4.99722 |
| 3 | fall | 1288 | 2.51008 | 2.58036 | 2.62563 | 2.69939 | 2.82196 | 3.02541 | 3.36326 |
| 4 | rise | 1201 | 2.16591 | 2.21011 | 2.23786 | 2.28389 | 2.36040 | 2.48802 | 2.70060 |
| 4 | fall | 1201 | 2.12882 | 2.16730 | 2.19095 | 2.22953 | 2.29379 | 2.40091 | 2.57954 |
| 5 | rise | 1114 | 3.43278 | 3.48003 | 3.50750 | 3.55259 | 3.62932 | 3.75693 | 3.96945 |
| 5 | fall | 1114 | 2.72313 | 2.76353 | 2.78713 | 2.82572 | 2.89023 | 2.99736 | 3.17586 |
| 6 | rise | 1027 | 1.90043 | 2.00286 | 2.06183 | 2.15617 | 2.31260 | 2.57308 | 3.00634 |
| 6 | fall | 1027 | 1.92951 | 2.00200 | 2.03575 | 2.08295 | 2.15289 | 2.26155 | 2.43893 |
| 7 | rise | 961 | 1.91721 | 2.03462 | 2.09773 | 2.19519 | 2.35324 | 2.61396 | 3.04760 |
| 7 | fall | 961 | 1.89824 | 1.98814 | 2.02895 | 2.08509 | 2.16433 | 2.28132 | 2.46302 |

### `nom_typ_1p20V_25C`

| `uo_out` bit | Edge | Lib line | 0.00100 | 0.02340 | 0.03900 | 0.06480 | 0.10800 | 0.18000 | 0.30000 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | rise | 1549 | 4.72448 | 5.07059 | 5.24405 | 5.50312 | 5.90491 | 6.54578 | 7.59588 |
| 0 | fall | 1549 | 3.78134 | 3.92917 | 3.99552 | 4.08562 | 4.21028 | 4.38847 | 4.65677 |
| 1 | rise | 1462 | 4.97561 | 5.18073 | 5.31887 | 5.54662 | 5.92698 | 6.55987 | 7.61391 |
| 1 | fall | 1462 | 3.76652 | 3.87593 | 3.94228 | 4.04959 | 4.22783 | 4.52389 | 5.01629 |
| 2 | rise | 1375 | 4.72314 | 5.06926 | 5.24272 | 5.50179 | 5.90358 | 6.54445 | 7.59455 |
| 2 | fall | 1375 | 3.77979 | 3.92764 | 3.99399 | 4.08410 | 4.20877 | 4.38697 | 4.65527 |
| 3 | rise | 1288 | 4.97525 | 5.17696 | 5.31471 | 5.54210 | 5.92167 | 6.55486 | 7.60844 |
| 3 | fall | 1288 | 3.76888 | 3.87076 | 3.93636 | 4.04352 | 4.22189 | 4.51787 | 5.01017 |
| 4 | rise | 1201 | 3.22420 | 3.29230 | 3.33583 | 3.40764 | 3.52775 | 3.72813 | 4.06161 |
| 4 | fall | 1201 | 3.18683 | 3.24400 | 3.27899 | 3.33649 | 3.43247 | 3.59309 | 3.85841 |
| 5 | rise | 1114 | 5.18224 | 5.25499 | 5.29832 | 5.36989 | 5.48974 | 5.68995 | 6.02345 |
| 5 | fall | 1114 | 4.10121 | 4.16134 | 4.19635 | 4.25397 | 4.34994 | 4.50988 | 4.77587 |
| 6 | rise | 1027 | 2.81677 | 2.97492 | 3.06723 | 3.21668 | 3.46556 | 3.87965 | 4.56886 |
| 6 | fall | 1027 | 2.88799 | 2.99860 | 3.04861 | 3.11910 | 3.22346 | 3.38599 | 3.65097 |
| 7 | rise | 961 | 2.86677 | 3.05079 | 3.14828 | 3.30046 | 3.54996 | 3.96406 | 4.65370 |
| 7 | fall | 961 | 2.83595 | 2.97676 | 3.03803 | 3.12165 | 3.23928 | 3.41251 | 3.68318 |

### `nom_slow_1p08V_125C`

| `uo_out` bit | Edge | Lib line | 0.00100 | 0.02340 | 0.03900 | 0.06480 | 0.10800 | 0.18000 | 0.30000 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | rise | 1549 | 7.56739 | 8.12662 | 8.40649 | 8.81858 | 9.45629 | 10.46874 | 12.12635 |
| 0 | fall | 1549 | 5.93011 | 6.16473 | 6.27045 | 6.41266 | 6.61288 | 6.89979 | 7.33836 |
| 1 | rise | 1462 | 7.96369 | 8.28613 | 8.50325 | 8.86115 | 9.45869 | 10.45393 | 12.11173 |
| 1 | fall | 1462 | 5.88147 | 6.05823 | 6.16710 | 6.34437 | 6.63911 | 7.12993 | 7.94554 |
| 2 | rise | 1375 | 7.56649 | 8.12572 | 8.40559 | 8.81768 | 9.45539 | 10.46785 | 12.12545 |
| 2 | fall | 1375 | 5.92870 | 6.16333 | 6.26905 | 6.41127 | 6.61149 | 6.89840 | 7.33698 |
| 3 | rise | 1288 | 7.96227 | 8.27871 | 8.49602 | 8.85273 | 9.45000 | 10.44419 | 12.10138 |
| 3 | fall | 1288 | 5.88134 | 6.04682 | 6.15526 | 6.33275 | 6.62798 | 7.11840 | 7.93428 |
| 4 | rise | 1201 | 5.11411 | 5.22063 | 5.28870 | 5.40092 | 5.58906 | 5.90176 | 6.42280 |
| 4 | fall | 1201 | 4.99293 | 5.08599 | 5.14415 | 5.23992 | 5.39954 | 5.66567 | 6.10896 |
| 5 | rise | 1114 | 8.33920 | 8.45338 | 8.52096 | 8.63244 | 8.82021 | 9.13296 | 9.65387 |
| 5 | fall | 1114 | 6.46721 | 6.56361 | 6.62187 | 6.71753 | 6.87718 | 7.14324 | 7.58660 |
| 6 | rise | 1027 | 4.45075 | 4.69965 | 4.84447 | 5.07860 | 5.46998 | 6.12082 | 7.20604 |
| 6 | fall | 1027 | 4.55521 | 4.73075 | 4.81002 | 4.92264 | 5.09240 | 5.36068 | 5.80237 |
| 7 | rise | 961 | 4.47701 | 4.76771 | 4.92161 | 5.16165 | 5.55428 | 6.20552 | 7.29069 |
| 7 | fall | 961 | 4.46653 | 4.69418 | 4.79236 | 4.92558 | 5.11660 | 5.39582 | 5.83891 |
