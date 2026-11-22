# Owner decision: a separate D07-v2 candidate, not a release

The existing digital candidate is `27a4448`. Preserve it, the failed tests and frozen B17. The following are proposed changes, **not** approvals or completed fixes:

| Failure observed on v1 | Required outcome and finite retest |
|---|---|
| [17-byte C128 image acknowledged](../image-buffer-boundaries/report.md) | Reject non-whole rows before success; check 16/17/32/256-byte lengths, entry 0, last complete row and truncated/one-past row. Proposed early RANGE at BEGIN for non-whole declared length. Preserve valid endpoint 256. |
| [Runtime FAULT retains image-valid](../image-buffer-boundaries/aligned-fault-invalidation-run.log) | Revoke image and execution permission, not initialized diagnostic RX bytes. Rerun aligned successor fault and the cap-15 overflow with partial prefix. |
| [Semantic COMMIT fault lacks reason](../commit-priority/report.md) | Specific host reply/sticky 07 or 08 plus `LOAD_INVALID` execution reason 19; no transport error may create this reason. Check clean RECOVER/reload and valid ARM/START. |
| [RECOVER leaves stale STATUS counts](clean-RECOVER-15.log) | Once RECOVER reports EMPTY, return zero initialized TX count and zero armed RX capacity on wire; block old reads without bulk RAM clearing. Keep the counts and RX prefix available in FAULT until the user actually recovers. Check clean FAULT and DONE, prior sticky, zero/max and fresh load after RECOVER. |

If authorized, implement only in a separate candidate; rerun the independent negative and positive cases plus the saved protocol-switch, stopped-clock, and reset/STOP regressions. No ABI redesign, held-out protocol selection, physical run, re-freeze, push or gate promotion in this request. Existing packed-STATUS-versus-G1 ABI disposition remains separate.
