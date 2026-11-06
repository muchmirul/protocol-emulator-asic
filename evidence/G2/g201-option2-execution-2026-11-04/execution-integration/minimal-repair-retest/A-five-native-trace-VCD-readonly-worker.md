# Five A native trace/VCD read-only review

Bounded result: no raw-data mismatch found in the five specified actual A attempts. **This is not broad acceptance or a checker rerun.**

| Case | Edges | Pin callbacks | Final callback groups | Pre/post fields joined to VCD |
|---|---:|---:|---:|---:|
| a32-fault00-minimal-retest-01 | 41 | 12 | 7 | 6642 |
| a32-fault01-minimal-retest-01 | 41 | 12 | 7 | 6642 |
| a32-fault-unused11-minimal-retest-01 | 41 | 12 | 7 | 6642 |
| a32-runread-gpio-minimal-retest-01 | 41 | 12 | 7 | 6642 |
| a32-runread-tx-response-minimal-retest-01 | 43 | 13 | 7 | 6966 |

- 207 edges, 61 callbacks, 268 total rows. All seq/edge IDs and actual times are ordered and complete against VCD positive edges. Capture is rise+1ps; period is 50,000ps. Manifest capture facts and trace/VCD/schema hashes match.
- 33,961 width-exact four-state values (237,313 bits) checked. All 81 pre/post fields match independently parsed VCD: 33,534 field joins, zero mismatches. All 8,080 schema continuity comparisons match.
- All 35 final settled callback groups match VCD: 245 field joins, zero mismatches. All 61 callbacks, including 26 intermediate same-time callbacks, are preserved in complete emitted order in JSON. All 427 callback field values follow the corresponding before/final endpoint path; zero contradictions.
- t0 RUN remains `x`; pin value/OE/raw/observed remain `xxxxxxxx` in all five. First clear edge is 25,000ps, post capture 25,001ps, RUN `x`→`0`. 12,683 X bits remain in all checked trace values; no Z occurs in this data set. Nothing was converted from unknown to zero.
- Schema has 79 common fields; passive observer text documents the two allowed extras: `gate_wait_limit`19 and `wait_reason`1. No constants changed.

## Limits / blocker

VCD retains only one value per mapped pin code per timestamp, not scheduler/delta history. It therefore cannot independently prove the occurrence/count/order of the 26 intermediate callbacks. The complete emitted callback order is recorded and endpoint-consistent, but is **not** promoted to a VCD proof of delta causality. The first four cases have identical complete pin callback sequences; TX-response has its actual extra RUN-entry callback.

Only Python read/hash/stat/JSON/text parsing of frozen attempt copies was used. No shell, project/helper/checker/test import or execution, DUT run, scalar source read, input edit, authorization change, or refreeze occurred. No checker result was used as evidence. No broad acceptance is claimed.

Detailed JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/review/A-five-native-trace-VCD-readonly-worker.json`

JSON SHA-256: `e67b20358592d524fb95878272ed7b2603f42ebb6e45717355ed939e9bd4d37e`
