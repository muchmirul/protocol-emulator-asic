# G4.06 harden complete baseline — progress

## 2026-11-18 — started
- Flow project built at /home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128 (tt_um_g3_c128_256 top; B17 host 5d9b29037c15 + frozen C128 core set; 8x4; DIE_AREA 0 0 1724.16 710.64; 49.995 ns; LibreLane 3.1.0.dev3 pinned image; --manual-pdk ihp-sg13cmos5l; launch via owner run-tool.sh). input-manifest.json written; all input hashes verified (wrapper + 5 core files byte-identical to G3.06 frozen set; host = B17).
- Delta vs G3.06: host revision only (B15 e54ec537 -> B17 5d9b2903). Expect minimal PnR impact (OP_STAT concat is a small response-path change); G3.06 risk note: hold-buffer growth (+12,276 buffers) to watch.
- phys-01 launched 2026-11-18 ~04:34Z (dockerized, run dir runs/phys-01); lint steps 1-5 clean, synthesis in progress at launch+90s. Heartbeat every 20 min monitors steps 1..72 (~3h wall per G3.06).

## 2026-11-19 ~05:13Z — G4.06 COMPLETE (attempt 2 / re-run)

- 72/72 steps, 0 flow errors. manufacturability.rpt: Antenna ✅, LVS ✅ (Circuits match uniquely), DRC ✅ (0 errors). error.log empty.
- B17 vs B15 (G3.06): utilization **69.2233% vs 69.1380%** (+0.085 pt); stdcell 54,520 / 836,337 um²; setup WS slow (binding) **+3.112 ns** (vs +3.622; 0 violations all corners); hold WS fast +0.118 ns (0 violations); power **8.480 mW** (vs 8.422); route wirelength 1,963,893 um (−0.29%); DRT converged 133→20→10→0; hold buffers 12,332 (vs 12,276, +0.46%); timing-repair buffers 16,364 (vs 16,360, +0.02%).
- **Correction:** the "+33% hold-repair buffer" note (2026-11-19T03:35Z) was a metric conflation; like-for-like deltas are +0.46% (hold buffers) / +0.02% (timing-repair buffers). Superseded.
- Wall ~11h45m (host powersave ~0.9–1.0 GHz; single-core routing LibreLane bug; step-runtime sum 11h10m vs G3.06 4h45m).
- Verdict: **G4.06 checkpoint MET at evidence level** — B17 physical baseline confirmed; unblocks G4.07 freeze. 40% provisional objective still NOT MET (carried limitation, same as G3.06). Not an owner acceptance.
- Full table + sources + corrections: `checkpoint-report.md`; metrics copies: `reports/metrics.{json,csv}`; artifact hashes: `run-artifacts.json`; dir integrity: `manifest.sha256`.
