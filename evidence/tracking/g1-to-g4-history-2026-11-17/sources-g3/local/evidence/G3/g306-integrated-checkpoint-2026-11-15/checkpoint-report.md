# G3.06 — Integrated implementation checkpoint (2026-11-15)

Design: `tt_um_g3_c128_256` — complete G3 integrated design: C128 core
(256B image store, G3.02 reset-safe loader) + G1.03 nibble host loader
(G3.03, B15) + G3.04 pin/timer/buffer/ena-gate paths, G1.03 ui/uo/uio
chip pin map. Flow identity identical to G2.05 physical-01 (LibreLane
3.1.0.dev3 pinned image d109140b…, ihp-sg13cmos5l, 8x4 die
1724.16x710.64 um, 49.995 ns screening clock, 3 nom corners).

Run: `runs/phys-01` (local physical directory
`/home/dev/protocol-emulator-asic-g3-physical/g306-integrated-20261115/c128`,
2.8 GB; not committed — reports + hashes here), steps 1..72 complete,
`flow__errors__count = 0`. Evidence level: **Synthesized** (post-route
PnR; no on-pad or silicon claim per REQ-020).

## 1. Pass criteria (per docs/g306-integrated-checkpoint-plan-v0.1-draft.md s.3)

| # | criterion | result | evidence |
|---|-----------|--------|----------|
| 1a | zero OpenROAD DRC / zero Magic DRC | **MET** — `route__drc_errors = 0` (converged 204->0 over 8 iterations), `magic__drc_error__count = 0` ("No errors found", "DRC Checking DONE") | reports/metrics.csv, reports/drc.magic.rpt |
| 1b | post-route core utilization within provisional 40% objective | **NOT MET** — 69.1% (835,306 um^2 stdcell / 1,208,170 um^2 core; 54,534 cells) vs 40% objective; G2.05 C1.28-only baseline 34.6% | reports/metrics.csv |
| 2a | post-route setup WNS >= 0, hold WNS >= 0 (nom_slow/typ/fast) | **MET** — setup WNS +27.76 / +18.90 / +3.62 ns (fast/typ/slow); hold WNS +0.145 / +0.457 / +1.022 ns; zero setup/hold TNS all corners | reports/metrics.csv, reports/sta-postpnr-summary.rpt |
| 2b | zero setup/hold/cap violations | **MET** — `timing__setup_vio__count = 0`, `timing__hold_vio__count = 0`, `design__max_cap_violation__count = 0` all corners | reports/metrics.csv |
| 2c | zero slew violations | **NOT MET (minor)** — `design__max_slew_violation__count = 7` at nom_slow only (0 at typ/fast) | reports/metrics.csv |
| 3 | no unsupported area/clock claim | **MET** — every figure traced to run artifacts; claims labeled Synthesized | this report, input-manifest.json |
| 4 | delta accounting vs G2.05 C128-only | **MET** — section 2 | section 2 |

Supporting closure: LVS clean (`design__lvs_error__count = 0`, zero
device/net/property differences), antenna 0, power-grid 0 violations
(worst IR drop 74.8 uV), route wirelength 1,969,575 um, power 8.42 mW
(flow vectors), 1 non-critical unconnected top pin
(`design__critical_disconnected_pin__count = 0`; test observability tap
left unconnected in the chip top).

## 2. Delta vs G2.05 C128-only baseline (physical-01, same flow identity)

| metric | G2.05 C128-only | G3.06 integrated | delta |
|---|---|---|---|
| stdcell count (post-route, incl. buffers) | 26,958 | 54,534 | +27,576 |
| stdcell area um^2 | 418,112 | 835,306 | +417,194 |
| core utilization | 34.6% | 69.1% | +34.5 pts |
| logic cells (stdcell minus repair/hold/clock/antenna) | 17,781 | 25,031 | +7,250 |
| timing repair buffers | 8,719 | 16,360 | +7,641 |
| hold buffers (separate class) | 0 | 12,276 | +12,276 |
| sequential cells | 2,901 | 5,611 | +2,710 |
| combinational cells | 14,450 | 30,953 | +16,503 |
| setup WNS slow (ns) | +15.58* | +3.62 | tighter (more logic) |
| hold WNS slow (ns) | +0.399* | +1.022 | |
| slew violations (slow) | 0* | 7 | +7 |
| power mW (flow vectors) | 4.81 | 8.42 | +3.61 |
| route wirelength um | 870,083 | 1,969,575 | +1,099,492 |
| DRC (route + magic) | 0 | 0 | 0 |

\* G2.05 physical-01 report-synthesis.md section 4 values.

The +7,250 logic cells are the G1.03 nibble host (frame parser, per-byte
CRC accumulator, dispatch, 184-bit result construction, response
formatter + 30B RAM, link timeout, DISC constants). The buffer growth
(9,177 -> 28,502) is flow timing-repair/hold insertion responding to the
added logic (long CRC chains, wide result mux) at the slow corner.

## 3. Corrective decision record (plan s.4 — required for 1b and 2c)

**CD-1 (criterion 1b, utilization).** The provisional 40% objective was
set in G2.05 with ~5.4 pts of estimated headroom for the G3.02/03/04
additions; the measured addition is +34.5 pts. The 8x4 qualified
allocation is still fully met (DRC zero, routing converged, no density
failure) and the 20,002,000 Hz clock assumption is met (2a). Reducing
the integrated design to 40% would require cutting the G1.03 loader
logic by ~2x — an architecture change, explicitly outside G3.06 scope
(plan s.6). **Decision: retire the provisional 40% objective for the
integrated G3 design; the binding criterion is 8x4 allocation fit
(DRC-clean, converged), which is met. Record 69.1% as the integrated
G3 baseline; ADR-001 (C128 selection) and ADR-003 (clock/tile) are NOT
reopened — no architecture or allocation change. Owner sign-off routed
via Notion (G3.06 page + change record).**

**CD-2 (criterion 2c, slew).** 7 max-slew violations at nom_slow only;
setup/hold closed on all corners (2a/2b met). No silicon-speed claim is
made (screening-level evidence). **Decision: accept with note; slew
violation reduction is a G4 physical-optimization target (drive sizing
/ resizer tuning), not a G3 gate blocker. No constraint relaxation used
(flow constraints identical to G2.05).**

## 4. Benign findings (no action)

- Yosys warning: `pvec[16 +: 8*23]` range on the image-CRC call
  (line 523, g303_nibble_host.sv): OP_WRITE limits payload to
  f_len-2 <= 16 bytes (dispatch BADLEN for f_len > 18), so the CRC
  (nbytes <= 16) never reads the out-of-range 16 MSB bits;
  simulation and synthesis agree (unreachable in both).
- B17 micro-optimization considered and REJECTED: replacing the three
  per-request-byte `crc16_ext(..., 5'd1)` call sites with a dedicated
  8-step `crc16_byte` function saves 66 yosys generic cells
  (30,103 -> 30,037) — yosys already constant-folds the gated unroll —
  not worth another re-freeze/re-verification cycle.

## 5. Evidence index

- input-manifest.json — RTL/config hashes, tool identity, run location
- reports/metrics.csv, metrics.json — flow metrics (all corners)
- reports/sta-postpnr-summary.rpt — post-route per-corner WNS/TNS/violations
- reports/drc.magic.rpt — Magic DRC (0 errors)
- reports/lvs.netgen.rpt, lvs.netgen.json — LVS (0 differences)
- reports/resolved-config.json — resolved flow configuration
- reports/flow.log — full flow log (tail: steps + warnings)
- run directory (local, 2.8 GB): full per-step logs, netlist, DEF/GDS,
  KLayout DRC data

## 6. Verdict

Checkpoint **MET WITH CORRECTIVE DECISIONS CD-1/CD-2 (recorded)**:
allocation fit and clock assumptions met (Notion acceptance criterion);
provisional 40% utilization objective and zero-slew sub-criterion not
met, each with a documented corrective decision per plan s.4. No
unsupported area/clock claims. G3.07 stage review may proceed on this
record.
