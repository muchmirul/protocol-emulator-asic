# C128 limited corrected execution results — series stopped

**STOP: first narrow `c128-fault00` checker rejected. Remaining four cases were not executed.**

JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/C/limited-corrected-results-handoff-20261104T082632577606Z.json`  
SHA256: `1d48301f6005d3c4827c92384fc686b6b25a54a73800524a9416fa7cb592da7a`

| Attempt | Producer/native exits | Independent checker | Completed manifest bytes / SHA256 |
|---|---|---|---|
| Corrected `scalar-smoke` | all0 / native0 | exit0, accepted=true,54,767checks | 238719 / `1bbd5c6c428a387c641c16143040966cb655005e07ce46ad6b3ff2db9bcfa9a4` |
| `c128-fault00` | all0 / native0 | exit1, accepted=false,21,902checks | 320311 / `67d2d7957eeb616535473c5edd1a604cb940931f5297a1586a143dfd9564f6be` |

Frozen fault00 checker errors:
- `RUN cannot extend beyond fixed window running`
- `immediate callback actual resolved wire` (three errors)

These are exact recorded checker findings, not a root-cause diagnosis. No RTL/TB/fixture/checker repair, retry, refreeze, reprepare or extra checker invocation occurred. Failed attempt/claim and all logs/receipts are preserved.

Outer argv/cwd/start/end/exits/logSHA bindings, exact completed manifest SHA/byte counts, separate checker receipts/result bindings and full producer exits are in the JSON. Both checker receipts bind the exact consumed completed manifest. Passive post-readback finds all consumed live/frozen and produced artifacts/logs match. Root execution SHA `9663fc3a67f326a4bf20401818d255191006ade051de8ba30a6b36130e55c794` remained unchanged through terminal readback.

`c128-fault01`, `c128-fault-unused11`, `c128-runread-gpio`, `c128-runread-tx-response` remain prepared-only, empty command histories/native null and no execution claim/checker-start. Only two exact outer execute CLIs ran once, in handoff order. No broader work or source/constant/Q changes.

Corrected candidate1ff81/profilea142 and final runner703b6a/readiness997b100 remain the exact image boundary. Initial scalar checker acceptance is narrow and still needs root independent read/hash-only audit. Fault00 is rejected; no suite/G2/protocol/physical acceptance is claimed.

**WAIT.** No further C command or edit without a new explicit root disposition. No extra checker/DUT reruns for independent review.
