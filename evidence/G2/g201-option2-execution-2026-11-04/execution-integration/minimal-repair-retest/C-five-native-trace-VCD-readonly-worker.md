# C five native trace/VCD read-only review

**Result:** bounded raw-data consistency; no differences found. This is not a checker rerun or broad acceptance.

| Case | Paired edges | Pin callbacks | Intermediate same-time | Edge-field joins | Final-pin field joins |
|---|---:|---:|---:|---:|---:|
| c128-fault00 | 77 | 12 | 5 | 15708 | 49 |
| c128-fault01 | 77 | 12 | 5 | 15708 | 49 |
| c128-fault-unused11 | 77 | 12 | 5 | 15708 | 49 |
| c128-runread-gpio | 77 | 12 | 5 | 15708 | 49 |
| c128-runread-tx-response | 79 | 13 | 6 | 16116 | 49 |

- Independently parsed actual VCD as data. All 102 native pre/post fields match at actual clock times: **78,948 joins, zero differences** across 387 physical edges. Width-exact four-state validation covers 79,375 edge/pin values; 2,068 retain X and none contain Z.
- All 448 trace records have contiguous emission seq and nondecreasing timestamps. All 61 pin callbacks, including 26 intermediate same-time callbacks, are recorded verbatim in JSON. All 245 final-pin field joins and 245 per-field callback progressions match VCD. No watched timestamp is omitted.
- Time zero retains `running=x`, unknown pin value/OE/raw, zero peer inputs and `observed=00000000`. First clear is pre `RUN=x, clear=1` at 25,000 ps and post `RUN=0` at 25,001 ps in all five files. Uninitialized row/read datapaths remain X after clear.
- First four cases capture 77 edges through 3,825,001 ps; TX-response captures 79 through 3,925,001 ps. All terminal transitions show reason `00010011`, released pin OE, and run_ticks 19 (first four) or 20 (TX-response).
- Manifest trace/VCD identities, capture extents, frozen schemas and testbench mapping match. All 15 primary input hashes/stat values remained unchanged. Read/hash/text/JSON/stat only; no shell, project/helper/checker/test import or execution, DUT run, input edit, authority action, refreeze, or A-attempt read.

**Evidence limit:** VCD has at most one record per watched identifier per timestamp. It confirms final settled tuples and per-field old/new trajectories, but cannot independently prove exact intermediate cross-signal delta interleaving/callback grouping. Trace emission order is not source-statement causality. This is the sole format blocker for that stronger claim.

**Assumptions/constants:** 50,000 ps period and 1 ps settled offset come from frozen schema and match actual clocks. Only mapping transform is frozen TB literal `0000` prefix on 4-bit public entry_row. No constants changed.

JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/review/C-five-native-trace-VCD-readonly-worker.json`
JSON SHA-256: `c00afd7fcee85c6f9ae9e595218d42a4314c9372b33c0d26a49e305e15a37b97`
