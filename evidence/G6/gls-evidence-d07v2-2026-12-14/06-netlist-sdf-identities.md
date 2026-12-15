# Netlist + SDF identities (verified by hashing, 2026-12-15, read-only)

Physical tree (G6.02 flow run, D07-v2, tag `phys-d07v2-01`):
`/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/`

## Netlist of record

- Path: `final/nl/tt_um_g3_c128_256.nl.v` (7,741,254 bytes)
- sha256 (recomputed 2026-12-15): `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b`
- Pin check: MATCHES the run-artifacts pin in
  `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json`
  (`final/nl/tt_um_g3_c128_256.nl.v`, sha256 + size identical) and the run's
  `input-manifest.json` (`"match": true`). VERIFIED, not assumed.

## SDF corners (identity only — NOT used in simulation; iverilog has no SDF support)

| corner | path (under physical tree `final/sdf/`) | sha256 (recomputed 2026-12-15) | pin match |
|---|---|---|---|
| nom_fast_1p32V_m40C | `nom_fast_1p32V_m40C/tt_um_g3_c128_256__nom_fast_1p32V_m40C.sdf` (26,735,866 B) | `805f46190aa68ea5d215b4dfa2517dfbdcc3852687e502f0d8acab0c13e2407b` | MATCH run-artifacts.json |
| nom_typ_1p20V_25C | `nom_typ_1p20V_25C/tt_um_g3_c128_256__nom_typ_1p20V_25C.sdf` (26,735,864 B) | `f9d3d2b3ee0497cbb80bed4b0d758b3ec9111172e97e1f48ce391f50512a028d` | MATCH run-artifacts.json |
| nom_slow_1p08V_125C | `nom_slow_1p08V_125C/tt_um_g3_c128_256__nom_slow_1p08V_125C.sdf` (26,735,866 B) | `afb54b906915d5cdad70693f46bd9c0ba078ed05c8ea7d3c2e6d751f1aeb3606` | MATCH run-artifacts.json |

Raw command output captured in `06-netlist-sdf-hashes-20261215.txt`.

The SDF files stay in the physical tree (not copied here; ~26.7 MB each). The
run verified these same hashes at execution time (`verdicts.json`:
`netlist_sha256_verified: true`, `sdf_sha256_verified` all three true).
