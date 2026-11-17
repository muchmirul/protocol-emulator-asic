# G2.05 candidate-core synthesis comparison (2026-11-10)

Scope: G2.05 "candidate-core synthesis" — synthesize the critical structure of each
G2.03/G2.04 candidate (A32, B64, C128) at the current 8x4 tile geometry, on the
IHP 130nm (ihp-sg13cmos5l) screening clock, and compare mapped logic cost, memory
behavior, and integration risk. This is a critical-structure synthesis experiment
only; it is NOT a G1 host/safety interface and does not add host functionality.

## 1. Integration adapters and native verification

Each candidate core is wrapped with a byte-serial host-loader integration adapter
(`src/tt_um_g2_<cand>_256.v`) that exposes the DUT host interface (begin_load,
image_we, tx_we, seal, arm, start, rx_re, config ports) over the 24 challenge chip
pins: 8-bit ui write bus + hwr strobe, 8-bit uo read bus + hrd strobe, 4 protocol
pins (uio[0..3]), plus rvalid/fault status pins. All three adapters were verified
natively (iverilog -g2012) before synthesis:

| candidate | test | result | run_ticks |
|---|---|---|---|
| A32 (UART TX 2 bytes @115200) | test/tb_a32.sv | PASS (done=1 fault=0 reason=01) | 3522 (identical to direct G2.02 run) |
| B64 (SPI0 16 bytes) | test/tb_b64.sv | PASS (done=1 fault=0 reason=01) | 28037 |
| C128 (I2C 400 kHz, 16 bytes, edge-driven slave peer) | test/tb_c128.sv | PASS (done=1 fault=0 reason=01, 16/16 CAP==txpat, 2 START/2 STOP) | 8771 (identical to direct G2.04 run) |

Host protocol order enforced by the DUT: `begin_load -> image_we[N] -> tx_we[K] ->
seal -> arm -> start`. TX writes occur while `loading==1`; a `tx_we` after seal is
host_illegal (reason 0x13). All adapters use the 256-byte image store.

## 2. Synthesis runs

- Tool: LibreLane `ghcr.io/librelane/librelane:3.1.0.dev3` (docker), PDK
  ihp-sg13cmos5l (manual pdk-root /home/dev/opt/asic-tools/pdk),
  `--to OpenROAD.STAPrePNR`, run-tag g205-cand-01, runs/synth-01.
- Screening clock: 49.995 ns (20.002 MHz), corners nom_typ_1p20V_25C (primary),
  nom_slow_1p08V_125C, nom_fast_1p32V_m40C.
- Die: 8x4 tiles, DIE_AREA 1724.16 x 710.64 um (1,225,257 um^2),
  FP_DEF_TEMPLATE tt_block_8x4_pgvdd.def, RT_MAX_LAYER Metal4,
  PL_TARGET_DENSITY_PCT 60, clock uncertainty 0.5 ns, SDC
  constraints/screening.sdc (same flow settings as the record-fetch-20261030
  experiment).
- All three flows completed 80/80 stages, exit 0.

### Mapped-logic comparison (STAPrePNR)

| metric | A32 | B64 | C128 |
|---|---|---|---|
| instance count | 14,289 | 13,730 | 17,781 |
| logic area (um^2) | 259,742 | 265,027 | 286,154 |
| logic area (% of 8x4 die) | 21.2% | 21.6% | 23.4% |
| unmapped cells | 0 | 0 | 0 |
| inferred latches | 0 | 0 | 0 |
| setup WNS typ (ns) | 0.000 | 0.000 | 0.000 |
| setup WNS slow (ns) | 0.000 | -3.024 | 0.000 |
| setup WNS fast (ns) | 0.000 | 0.000 | 0.000 |
| setup violations (typ/slow/fast) | 0 / 0 / 0 | 0 / 11 / 0 | 0 / 0 / 0 |
| hold WNS typ (ns) | -0.406 | -0.392 | -0.437 |
| hold violations (typ/slow/fast) | 2745 / 2576 / 2748 | 2790 / 2583 / 2792 | 2914 / 2620 / 2918 |
| worst clock skew setup (ns) | 1.537 | 1.553 | 1.602 |
| power total (mW, flow vectors) | 2.926 | 3.507 | 3.302 |
| max slew violations (slow) | 7366 | 6210 | 6243 |
| max fanout violations (typ) | 227 | 242 | 476 |
| max cap violations (typ) | 18 | 21 | 25 |
| lint errors / warnings | 0 / 171 | 0 / 134 | 0 / 173 |

## 3. Findings

1. All three candidate cores map completely at 8x4: 0 unmapped cells, 0 inferred
   latches, 0 lint errors. No hidden macro, SRAM, or multi-clock assumptions in any
   candidate (the 256-byte image store is a FF array; no SRAM is used, so no SRAM
   checks apply).
2. Mapped logic cost is close across candidates: A32 259.7k um^2, B64 265.0k um^2,
   C128 286.2k um^2 (21.2% / 21.6% / 23.4% of the 8x4 die). The common 256-byte FF
   image store dominates; the candidate control logic adds roughly 0-10% on top
   (consistent with the record-fetch-20261030 256B FF-store synthesis of 192,704
   um^2 at 6x4).
3. At the 49.995 ns screening clock all three candidates meet setup at the
   primary (nom_typ) corner. B64 additionally shows 11 setup violations (WNS
   -3.024 ns) at the nom_slow_1p08V_125C corner; A32 and C128 are setup-clean on
   all three corners. This is a robustness gap for B64, not a screening-clock
   failure.
4. Hold violations are present on all three candidates (WNS -0.32 to -0.46 ns,
   ~2.6-2.9k violations per corner). This matches the record-fetch-20261030
   observation ("hold violations present") for the shared FF store and is expected
   to be resolved by the flow's hold repair during full PnR; it is not a
   differentiator between candidates.
5. C128 shows 2x the max-fanout violations of A32/B64 (476 vs 227/242) and the
   largest logic area: the descriptor engine's wider datapath is the routing
   pressure to watch in full PnR.
6. Static power is negligible (leakage ~3 uW); dynamic power with the flow's
   default activity vectors: A32 2.93 mW, C128 3.30 mW, B64 3.51 mW.

## 4. Physical experiment on the riskiest option (C128)

C128 is the riskiest storage/control option (largest logic, highest fanout, and
the functionally leading candidate from G2.04). Full PnR run (LibreLane to the
terminal step, run-tag g205-c128-phys-01, c128/runs/physical-01,
c128/logs/physical-01.log), 62-step flow. OpenROAD-stage results (steps 44-56):

| metric | value |
|---|---|
| OpenROAD DRC errors (final iter) | 0 (converged 14 -> 2 -> 0) |
| post-route instances | 26,958 std cells (418,112 um^2, 34.6% core utilization) |
| pre-route -> post-route growth | 17,781 -> 26,958 inst (+8,719 timing-repair buffers, 6,682 hold; +406 clock-tree cells) |
| route wirelength | 870,083 um (156,337 vias, longest net 1,257 um) |
| post-route setup WNS (slow/typ/fast) | +15.58 / +26.43 / +32.66 ns, 0 violations |
| post-route hold WNS (slow/typ/fast) | +0.990 / +0.399 / +0.097 ns, 0 violations |
| max cap / max slew violations (all corners) | 0 / 0 |
| power grid violations | 0 (worst IR drop 86 mV on VPWR) |
| antenna violating nets / pins | 0 / 0 (36 diodes + 52 antenna cells inserted) |
| disconnected pins | 3, 0 critical (status pins not used by the TB) |

Post-route hold is clean on all three corners: the flow's hold repair (step 37
post-CTS resize + 6,682 hold buffers) resolved the pre-route hold violations
observed in section 2. The +15.6 ns+ post-route setup slack at the screening
clock is consistent with the record-fetch-20261030 post-route result (+33.24 ns)
for the shared 256B FF store. Note the prior record-fetch-20261030 full-PnR run
stopped at step 62-magic-drc without a Magic DRC report; the OpenROAD-stage
evidence above is the complete PnR evidence for the C128 core at 8x4.

## 5. Artifacts

- Per candidate: info.yaml, src/tt_um_g2_<cand>_256.v (adapter), test/tb_<cand>.sv
  (verification TB), src/config.json, src/user_config.json,
  src/config_merged.json, constraints/screening.sdc, runs/synth-01/ (flow views +
  final/metrics.csv), logs/synth-01.log.
- synthesis-comparison-staprePNR.csv (this directory)
- artifact-hashes-synthesis.json (sha256 of the files above)
- synthesis-launch-02.json / physical-launch-01.json (launcher pids)
- Input manifest: input-manifest.json (RTL commit 6293e0c, tool versions)

## 6. C128 full PnR — Magic DRC cross-check (step 62, appended after close)

Final flow step (62-magic-drc) completed 2026-11-10 (flow exit status 0):

- Magic `drc(full)` on the routed layout: **"No errors found." (COUNT: 0)**
- Report: c128/runs/physical-01/62-magic-drc/reports/drc.magic.rpt
- Log: c128/runs/physical-01/62-magic-drc/magic-drc.log (tail: "DRC Checking DONE")
- Step duration: ~49 min 50 s (single thread, 1 GiB peak RSS)
- final/ generated: def, gds, klayout_gds, lef, lib, nl, odb, spice, sdf, sdc,
  metrics.csv/json, render.

This closes the last open physical item for the selected candidate: C128 full PnR
is complete with zero OpenROAD DRC, clean post-route STA on all corners, 0
PDN/antenna violations, and zero Magic DRC errors.
