# Decision context — G6.05 closure + G6.07 review posture

## G6.05 closure decisions (2026-12-14)

Decision record: `evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`
(sha256 `71a69ffd3002f09f0bd3b65f0148835efdac72e465c59558f610ddfb8ac51676`).
Owner approved the coordinator recommendations in-channel 2026-12-14 ("go with
recommendations"); the coordinator executed under delegated authority.

- **D-20261214-g605-gls-evidence-class — ACCEPT (disclosed).** G6.05 evidence
  class = functional zero-delay GLS (iverilog v12.0 + IHP sg13cmos5l PDK cell
  models) with 3-corner STA as the timing-closure basis (G6.03 PASS, worst slow
  4.331 ns). No SDF-annotated verdict is claimed. Disclosed harness deviations:
  functional cell-model variant + one tb xmon edit (stock untouched).
- **D-20261214-g605-x-finding-disposition — ACCEPT + DISCLOSE (no RTL change).**
  The T1 FAIL / X-abort root cause (129 un-reset-by-design datapath FF bits;
  RTL/gate X-semantics divergence) is recorded as a disclosed observation, not a
  gate failure of the official flow; silicon-facing board bring-up disclosure
  carried into G7 docs.
- **G6.05 disposition — CLOSED as completed with disclosed limitations.** The
  attempt1 FAIL is preserved as evidence (not overwritten). Limitations: (a) no
  SDF back-annotation; (b) functional cell-model variant; (c) the X finding.

## G6.07 review posture (2026-12-14) — why this directory exists

Decision record: `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`
(sha256 `8fb3187b34793a42733a66377fde84cf582c3be88f8dab14789d80dedcfaaf9c`).
The delegated AI technical reviewer issued REQUEST CHANGES on release commit
`f70f42e`; item 2 (U11) approved exactly this: "a curated, tracked Set E (GLS)
evidence subset in a new evidence directory (NOT a blanket force-add of runs/)",
including actual verdicts/log excerpt, NOT-RUN cases, RTL control, harness
identity, model limitations, netlist/SDF identities, local-only pointers, and
third-party terms. This directory is that subset.

## Explicit non-claim (plain statement)

**This subset does NOT claim a gate-level CASE-3 pass, and it does NOT claim any
gate-level pass.** The only gate-level verdicts that exist are: T1
`reset_idle_contract` FAIL and the X-monitor auto-abort at t=1.55 µs; every other
gate-level case is NOT RUN. The release-protocol conditional-approval criterion
(b) "GLS passes incl. gate-level CASE-3" (D-20261213-g607-review-protocol) is
NOT satisfied by this evidence, and per D-20261214-g607-request-changes item 3
that criterion awaits EXPLICIT HUMAN DISPOSITION. The D07-v2 CASE-3 PASS of
2026-12-05 was RTL-level and cannot stand in for a gate-level verdict. The
guardrail of D-20261213-gap2-disposition-A (any gate-level CASE-3/T-matrix
failure returns to the owner) is intact.

## Related record observed while curating (out of scope, noted for honesty)

- `docs/work-log.md` (2026-12-14, final entry) records a later CASE-3
  diagnostic-GLS disposition (D-20261214-case3-disposition-b) and the launch of
  execution worker `g607-case3-gls` with output dir `runs/gls-d07v2-case3-20261214/`.
  As of 2026-12-15 that output directory does NOT exist in this checkout and the
  work-log contains no result entry for it. Observed and recorded here as a
  limitation; it is outside the G6.05 Set E scope of this directory.
- Plan of record: `evidence/tracking/g605-d07v2-gls-plan-2026-12-12/plan.md`
  (sha256 `393c3f7d7f077295b18432d45e4185073eaccffae8191f05c2ba0834c6b5acd0`),
  DRAFT addendum + 2026-12-14 revision addendum.
- Run installation/artifact pin: `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json`
  (+ `install-receipt-20261213.json`, `manifest.sha256` in the same directory).
