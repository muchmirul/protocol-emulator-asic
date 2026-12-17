# Jane Street ASIC Challenge — Finalization status (2026-12-17)

Capstone record for the owner instruction "using the current chipsim newest
version do a verification and finalizing the janestreet challenge". Target:
`tt_um_g3_c128_256`, D07-v2 revision, ChipSim project `js-challenge-d07v2`.

## Verification (this pass, current ChipSim)

ChipSim version check: the installed release `1.0.1-bridge.43d6af2` is the tip
of branch `codex/chipsim-1.0` (local and origin), packed from commit `43d6af2`;
the worktree has no uncommitted code changes. MCP exposes 60 managed tools
including `input_bind`, `inspect_recorded`, `evidence_bundle`.

The full benchmark harness was re-run against this build. All runnable cases
pass, and a second run produced byte-identical `results.json` and `REPORT.md`
(empty `git diff`), so the verification is reproducible:

| Case | Status | Proves |
|---|---|---|
| S1 | PASS | 7/7 RTL source hash pins match the runcard |
| S2 | PASS | final netlist digest `164f1be2…dd3b` matches the identity record |
| S3 | PASS | every program image fits the 16-row / 256-byte budget |
| S4 | PASS | acceptance.json = the 6 canonical cases |
| E1 | PASS | T1 record closure: status log-only with explicit missing-waveform reason |
| E2 | PASS | verdicts.json bridge bytes == repo copy (`8ba61cb1…`); T1 FAIL + NOT-RUN confirmed; D07-v2 RTL control 6/6 |
| E3 | PASS | GDS `8bcce75f…dbc36` matches the release record; precheck 10/0; 7-binding closure |

Jane Street scoring is qualitative (no fixed weighting is published); see
`evidence/benchmark-2026-12-17/REPORT.md` for the J1–J7 scorecard. No numeric
score is assigned.

## Ready

- GDS + precheck pass (10/10) for shuttle route `ttihp27a`.
- Release documentation set `evidence/G7/g701-release-docs-2026-12-15/`
  (README-release, ARCHITECTURE-OPERATION, VERIFICATION, LIMITATIONS,
  TOOLS-EXAMPLES, MANIFEST.sha256) — drafts for human review.
- Benchmark harness + evaluation (`benchmark/`,
  `evidence/benchmark-2026-12-17/REPORT.md`).
- Complete verification record (G0–G7 evidence, work-log, session-events).

## Pending — owner / process gates (not autonomically closeable)

- Human release review (REQ-026/027): reviewer unassigned, gate open.
- Entrant AI-use statement: owner-only; `[OWNER-FILL]` unfilled.
- Official final submission form: not yet posted (G7.05).
- Optional simulation runs R1/P1/P2/G1/G2/G3: BLOCKED pending explicit
  authorization; exact grant text in `benchmark/cases.json`.
- Disclosed limitations: T1 GLS FAIL stands; CASE-3 inconclusive (grant spent);
  T2–T6 on HOLD; no SDF-annotated GLS locally.

## Notes

- The harness references local absolute paths (project root and the ChipSim
  bridge qualification record); it is designed to run in this workspace.
- Publication target is the owner-authorized PRIVATE repository only; no public
  release. This file is part of the finalized local record.
