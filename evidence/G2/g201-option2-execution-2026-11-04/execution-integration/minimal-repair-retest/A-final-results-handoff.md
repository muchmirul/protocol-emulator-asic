# A fresh limited retest: all six bounded checkers pass

All **6 outer invocations and 24 planned internal commands ended, exit0**. No failure, retry, source/hardware/constants change or extra case. Root was exact697cfb; fresh attempts and single-use claims retained.

| Case | Checks | Paired edges | Pin callbacks | Terminal reason/tick |
|---|---:|---:|---:|---|
| scalar-smoke | 21746 | 93 | 17 | 01 @ 42 |
| a32-fault00 | 12045 | 41 | 12 | 13 @ 7 |
| a32-fault01 | 12045 | 41 | 12 | 13 @ 7 |
| a32-fault-unused11 | 12045 | 41 | 12 | 13 @ 7 |
| a32-runread-gpio | 12045 | 41 | 12 | 13 @ 7 |
| a32-runread-tx-response | 12599 | 43 | 13 | 13 @ 8 |
| Total | **82,525** | **300** | **78** | 0 checker errors |

Every completed producer manifest joins its exclusive external **path+SHA+byte-length prechecker receipt**, checker-command/result and exact-byte unchanged postcheck. Final live/frozen source/tool/producer-output readback: **0 issues**. Checker records are outside the producer manifests.

## Completed manifest SHA256 / length

- `scalar-smoke`: `b460db257c0103d81d3d1a3ab813e5cafc99a860bb89b4f8f9bb1b112ca1cca9` / 196389 bytes
- `a32-fault00`: `908d183e154f55d28d725a989d97b79b28879b6273eed789e22ac2af6900a9a8` / 353217 bytes
- `a32-fault01`: `9875b9bf0ab95ac14b4174c78a49b2392f755e168c65d4e780137f2b3cd12858` / 353217 bytes
- `a32-fault-unused11`: `547330e92b853958b5ab3e6d349e150ca4ad6569a310e9d3d49528de788215ed` / 355982 bytes
- `a32-runread-gpio`: `32decb5a5806116a59b5893c5a62102e0ce2c93918eb6a650ac114f1a544c884` / 355192 bytes
- `a32-runread-tx-response`: `e0907cbbf37dc78a1309bdeab3edd7e1d36550cf131eab2507578a7a3f12a3bb` / 358842 bytes

Exact full manifest paths, outer argv/cwd/start/observed-finish/PID/exits/logs, all 24 internal argv/cwd/times/exits/logs/output bindings, checker statistics, actual image forms/public stimulus/TX/trace/VCD and source/tool receipts are in:

`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/A/fresh-sixcase-results-20261104T093018737712Z/final-results-handoff.json`
SHA256 `8082dd0f758ea4cd08e9653051b789d17cc6de0d3b62b3e20596c7bf8b593129`

Case results contain complete source/frozen bindings. Outer finish times are notification-observed, not invented process-exit timestamps.

Hardware remains `0e5a6544…`; final A harness freeze `1e4d4b5b…`; initial oracle `590ef267…` unchanged, narrow oracle `84bcbdf9…` under b2c47 readiness. Constants changed: `[]`. Historical A guard failure `30e7f7fd…` remains unchanged and is not converted to PASS.

These are six finite corrected-source correctness witnesses only. No broader/common/residual/2M/timing/protocol/physical/reset/host/full-cost qualification, G2.01 completion or all-three acceptance follows. **All commands ended. WAIT for parent read-only review; no more execution.**
