# D07: COMMIT validation priority

**Five cases passed; two failed on the same missing fault reason.** Candidate `27a4448` distinguished transport errors from image errors. In both image-error cases, it returned the correct host error, latched that error and entered FAULT, but the subsequent CRC-checked STATUS result carried `00` instead of the required execution reason `19 LOAD_INVALID` (all codes hex). The issue is observable without changing RTL. It is distinct from accepting a non-whole instruction row and retaining image-valid after a runtime address fault ([earlier findings](../image-buffer-boundaries/report.md)).

| Independent setup | COMMIT reply | STATUS after reply | Outcome |
|---|---|---|---|
| [Bad frame CRC + wrong payload length](case0.log) | 03 | LOAD, sticky 03, reason 00 | Pass |
| [Good frame CRC + wrong payload length](case1.log) | 02 | LOAD, sticky 02, reason 00 | Pass |
| [COMMIT in EMPTY](case2.log) | 04 | EMPTY, sticky 04, reason 00 | Pass |
| [16 of 32 bytes + wrong image CRC](case3.log) | 07 | FAULT, sticky 07, reason **00** | Fail: expected **19** |
| [All 32 bytes + wrong image CRC](case4.log) | 08 | FAULT, sticky 08, reason **00** | Fail: expected **19** |
| [Valid 32-byte image](case5.log) | 00 | READY, valid, unarmed | Pass; fresh ARM/START ran the entry to END 01 |
| [Valid image but previous sticky error 02](case6.log) | 04 | LOAD, original sticky 02 retained | Pass |

No run, pin enable, fetch or core command was observed in the guarded COMMIT/STATUS windows. RECOVER cleared state and reasons in each rejected trial. The host COMMIT does not seal the core until later ARM; the positive test includes ARM/START to distinguish READY from execution. `docs/reset-recovery.md:40,85,123` defines the lifecycle and reason. The checker decodes this candidate's packed STATUS result bits [19:12] (execution reason) and [27:20] (sticky host error) as described in section 5 of `docs/g303-results-v1.0-draft.md`. This is not a wire ABI compliance claim. [Independent static review](oracle-review.md); [invocations, source and log hashes](run-artifacts.json); [bench](commit_tb.sv).

**Decision requested:** in a separate candidate, publish `19 LOAD_INVALID` on semantic COMMIT failure while retaining the specific host error, and preserve prior state/reason on transport rejection. Rerun this matrix alongside the pending whole-row and execution-FAULT validity checks. Not authorization, a new revision, or release evidence for B17.
