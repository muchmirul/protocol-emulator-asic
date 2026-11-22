# G5.04 owner-approved evidence reconciliation

Recorded 2026-11-22T07:19:38Z. Baseline: `baseline-hw-v0.1` at `57c21a7`; checkpoint `785248f` is recorded after this report's final local commit. This is a reconciliation, not a gate pass or sign-off. The advisor checklist was owner-approved exactly as recorded in [approval report](../../../../tracking/g5-advisor-approval-2026-11-22/report.md). Frozen files did not change. No test, mutant, solver, or physical command was launched.

## Verification

- `python3 -B evidence/G5/g504-sensitivity-2026-11-21/traceability-2026-11-21/audit_retained.py` exited 0. Retained digital observations remain real reported-evidence limits: UART `0x0f` decodes as `0xf0` under LSB-first; SPI mode-0 retained trace changes CS/data and terminal results rather than one isolated sample-edge control (retained trace row changed under the wrong-edge mutant). This does not establish LSB-first UART, multi-byte single CS, legal NACK termination, or generic RTL mismatch.
- Four selected clean/restored mutation/report checks are inspected: open-drain, SPI sample-edge, UART sample-shift, fetch-span. They are evidence-only kills, not exhaustive sweeps. Their oracle failures and restored controls do not change the 26-Must map.
- `traceability-2026-11-21/must-matrix.md` was re-read and confirms every REQ-001 through REQ-027 row and the original gap fields. G5.04 is OPEN, not passed and not signed off.

## Carry-forward classification

- Selected discrete kills: unit-level bounds comparison (`fetch-span`), named shift/edge comparison (`SPI` and `UART`), and open-drain policy path; do not generalize to all guards or system states.
- Still unavailable/open: disabled-watchdog / error-priority kill; integrated bounds, entry/validity/invalidation and buffer limits; exceptional-control ordering/side effects; UART/SPI/I²C full-family exclusions and edge/phase/mode coverage. Each exclusion must be classified as provably unreachable or untested before G5.04 can be considered passed.
- Owner-gated: G5.04 acceptance/exit and G5.05 selection. G6/G7 remain later; no task status was changed.

## Owner action needed

Either approve the evidence as the owner-accepted scope for G5.04, assign remaining checks to a named later gate, or keep G5.04 open. Until then, hold release, preserve B17 and defer G5.05.
