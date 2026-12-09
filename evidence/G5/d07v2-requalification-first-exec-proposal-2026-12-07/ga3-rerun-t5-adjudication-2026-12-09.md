# GA3 D07-v2 requalification — T5 adjudication (owner's call) — 2026-12-09

Attempt bundle: `ga3-rerun-2026-12-09/` (commit `b914ec8`). Single guarded native run,
D07-v2 candidate DUT (SHA `5a3ece45a995...`), instrumented bench (`f358bf7e...`), frozen
originals untouched. This is the OWNER's independent adjudication of the bundle the subagent
`ga3-phaseA-B-rerun` produced; the subagent produced the bundle, it did not adjudicate.

## Independent verification performed (owner, read-only)
- **Attempt-bundle SHAs**: independently recomputed trace.vcd / native.log / ledger.log /
  run.stdout / run.stderr / t5-facts.log + DUT/bench/scenario/r1/r2 tool SHAs — ALL match
  `run-manifest.json` (6/6 raw, 5/5 source-tool). rc=0, writer_complete=true.
- **Continuity**: `reconciliation.json` — 191,733/191,733 ledger↔VCD matches, 0 value
  mismatch, 0 gaps either direction, 46 same-tick conflicts explicitly counted, both streams
  complete through $finish. Verdict RECONCILED.
- **Alignment**: `tick-align.json` all_align=true; math re-verified (posedge=tick*50000+25000,
  negedge=tick*50000): RUNNING_rise 56225000, RUNSTART 56250000, ALERT/TERMINAL 1183075000,
  WAITEND 1183100000, $finish 4186600000.
- **r1** (pinned `ef803601`): rc=0 PREFLIGHT ACCEPT, 0 reasons; RUN window [56225000,1183075000] ps from uo[6].
- **r2** (pinned `79c14f98`, control mode): 27/29. ALL pre-STOP predicates pass, incl. W4
  (ALERT−T* = 22,000×50 ns EXACT, T*=83075000 ps measured) and T5 (WAITEND.ticks==ALERT tick+1).
  The 2 fails are C1 (post-STOP execution_reason observed 0x03 vs B17-observed 0x11) and C5
  (pin-probe alert observed 0 vs B17-observed 1) — both are B17-observed post-STOP value
  assertions that the D07-v2 reset/STOP fix intentionally changes (g2_c128.sv:383-385), i.e.
  mode-specific assertions, not DUT failures.

## Adjudication
- The bundle SATISFIES the advisor's evidence contract: immutable attempt bundle (pins +
  argv/cwd + raw + manifest bound to one acquisition/completion), complete raw dump through
  logged $finish, sequenced ledger reconciled with the VCD (continuity), same-attempt
  tick↔ps alignment, and T5 facts (timescale/origin/period + observed edges; timestamped
  RUNNING rise / RUNSTART / enable / terminal+ALERT source / WAITEND with wt_guard 22539 kept
  separate from run_ticks 22537).
- **T5 (pre-STOP per-wait expiry): ESTABLISHED** on the D07-v2 run. Uninterrupted RUN, stable
  up, unique fresh expiry (single ALERT rise), no competing terminal cause (done never rises
  pre-STOP; only post-STOP fault clear), and exact modulo/quotient timing (ALERT−T* = 22,000
  periods) are independently established from the same-attempt evidence.
- **Not a full control-mode pass**: r2 control = 27/29; the 2 post-STOP B17-observed value
  assertions (C1, C5) fail by design (D07-v2 ≠ B17 post-STOP). Recorded, not asserted.
- **Not a release / not gate closure**: this adjudicates the candidate's T5 on this one
  attempt bundle only. G5.03 closure (D07-v2 install + test) and the G5.04 stage-review gate
  decision remain separate. B17 frozen; C3 reserved; no push.
- One documented nuance (finish-timestep monitor ordering; `clock_last_edge_ps` 32-bit signed
  display overflow = 4186575000 ps actual) touches no T5 fact and does not change the verdict.

## Boundary
No push, no C3 access, no combined-attempt spend. B17 frozen. D07-v2 candidate-scoped.
