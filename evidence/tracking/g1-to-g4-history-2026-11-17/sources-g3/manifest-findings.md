# G3 historical manifest audit — 2026-11-17

Read-only present-file/hash check. No historical manifest was changed; no simulation or physical run was rerun.

| Historical manifest | Entries | Match | Missing | Changed |
|---|---:|---:|---:|---:|
| `g301-2026-11-10/manifest.sha256` | 894 | 721 | 172 | 1 |
| `g302-2026-11-12/manifest.sha256` | 195 | 195 | 0 | 0 |
| `g303-2026-11-12/manifest.sha256` | 196 | 194 | 0 | 2 |
| `g304-2026-11-12/manifest.sha256` | 330 | 330 | 0 | 0 |
| `g305-end-to-end-2026-11-15/manifest.sha256` | 100 | 100 | 0 | 0 |
| `g306-integrated-checkpoint-2026-11-15/manifest.sha256` | 11 | 11 | 0 | 0 |

## Findings

- **G3.01:** all 172 missing entries are archived/absent `trace.vcd` files in this active checkout. Saved summaries/verdicts remain accessible. The changed matrix hash matches the pre-close version; existing commit `d3787418a2e3733310b62b0f1ce73c8384589d9f` appended the close-out note. Do not restate the 894-entry manifest as fully matching today.
- **G3.03:** the two changed entries are `PROGRESS.md` (appended history) and `rtl/g303_nibble_host.sv` (B14 close → B15 → B16). Original B14 host matches existing close commit `c7d2609`; current B16 is `08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535`. Latest 20/20 results are in `out-b16`, not the original 19-case close manifest.
- **G3.02/G3.04/G3.05/G3.06:** every listed historical entry matches in the current inspected checkout. This establishes listed byte identity, not test correctness or completeness of unlisted artifacts.
- **Physical revision boundary:** accessible physical-project `src/g303_nibble_host.sv` and frozen input manifest are B15 (`e54ec5370eb3bbd0a41658266a5a4b3be4809922df8de0f848666033907a8c46`). Clean report-manifest hashes do not establish a B16 physical rerun.

Exact original paths, expected/current SHA-256 values and entry states: [`current-manifest-audit.json`](current-manifest-audit.json). Source snapshots and original paths: [`source-snapshots-index.json`](source-snapshots-index.json). Full narrative: [`../g3-history.md`](../g3-history.md).

Constants changed: none.
