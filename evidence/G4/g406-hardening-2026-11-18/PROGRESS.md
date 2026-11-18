# G4.06 harden complete baseline — progress

## 2026-11-18 — started
- Flow project built at /home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128 (tt_um_g3_c128_256 top; B17 host 5d9b29037c15 + frozen C128 core set; 8x4; DIE_AREA 0 0 1724.16 710.64; 49.995 ns; LibreLane 3.1.0.dev3 pinned image; --manual-pdk ihp-sg13cmos5l; launch via owner run-tool.sh). input-manifest.json written; all input hashes verified (wrapper + 5 core files byte-identical to G3.06 frozen set; host = B17).
- Delta vs G3.06: host revision only (B15 e54ec537 -> B17 5d9b2903). Expect minimal PnR impact (OP_STAT concat is a small response-path change); G3.06 risk note: hold-buffer growth (+12,276 buffers) to watch.
- phys-01 launched 2026-11-18 ~04:34Z (dockerized, run dir runs/phys-01); lint steps 1-5 clean, synthesis in progress at launch+90s. Heartbeat every 20 min monitors steps 1..72 (~3h wall per G3.06).
