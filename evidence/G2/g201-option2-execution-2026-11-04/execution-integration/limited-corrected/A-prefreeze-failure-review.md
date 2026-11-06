# A first outer prefreeze failure — bounded read-only disposition

**Confirmed runner tool-discovery defect in unchanged reviewed bytes; no A producer/DUT/checker command started. The five remaining A cases are NOT RUN.** This is not a hardware failure or corrected-native acceptance. No repair or retry was performed.

## Evidence and cause

- Results handoff `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/A/A-limited-sixcase-results-20261104T082255668706Z/results-handoff.json`, SHA `30e7f7fd4abd0461b3fc9132cc255b0206378a782e6a712c28e26762e31287e0`.
- One exact proposed initial outer invocation was started; completed receipt SHA `4de934d0dbf2b299697b7ba2744a913c5685d521256cce91f419a6857ac10fe2`, exit **1**. Stdout empty; stderr SHA `c1b38dbfbc2bec7047ecc88f081a25d33fcfe6356f4b9b0be73989980da65205`.
- Traceback reaches `run_initial_revision.py:32` → `freeze.py:35`: `RuntimeError: required native/project tool is absent`.
- Actual `freeze.py` SHA `907a389312e277a62e0f415f1759c9030b5362b7af65b915f894ef86131245d9` and initial runner SHA `096db2b71d639f30c38eebbb162dae2903c7927df3fdcd5627d84c08b95e06ed` are the same previously reviewed bytes, not a newly changed revision.
- `tool_files():31–35` builds its required paths with the **unfiltered** `ivl/*` glob, then requires **all** paths to be files. Its later file-only filter at37 is unreachable on failure.
- Passive directory read finds **36** immediate ivl entries: **35 files** and one directory, `/home/dev/.local/share/chipsim-hdl-tools/usr/lib/x86_64-linux-gnu/ivl/include`. The required precheck has44 entries:43 files plus that directory. It exists and is a directory, not a file or symlink. It therefore makes `all(path.is_file()...)` false. The generic error does **not** establish a missing compiler, backend, project Python, or shell.
- The published/reviewed tool closure contains53 file aliases and excludes that directory. Its entries equal the earlier reviewed inventory. All53 current file SHA/length/resolved identities still match; all207 current initial grant file bindings still match. Every regular-file precheck entry is in that closure. Thus the published file closure was internally consistent but did not represent the earlier raw-glob precondition.

## Execution boundary and STOP

Initial runner32 fails before `validate`33, exact attempt validation43, `freeze`48, or producer subprocess61. Freeze itself would validate before claim46 and mkdir47; it was not reached. The traceback, retained single outer receipt, empty internal command lists and absence checks agree: no assembly, compilation, simulation or independent checker invocation occurred, and no attempt/authorization claim was created.

| A case | Result |
|---|---|
| scalar-smoke | Outer prefreeze exit1; no producer/native/checker result |
| a32-fault00 | NOT RUN — series stopped |
| a32-fault01 | NOT RUN — series stopped |
| a32-fault-unused11 | NOT RUN — series stopped |
| a32-runread-gpio | NOT RUN — series stopped |
| a32-runread-tx-response | NOT RUN — series stopped |

All six exact attempt directories and fixed-parent claims remain absent. All six manifest/checker-input/checker-command/checker-result paths are absent. Null native/checker exit values mean **not run**, not pass. Existing outer start/completion/log evidence remains preserved.

## Source-review limitation and correction

My prior A stable review (`runner-A-final-stable-readonly-20261104T072521073745Z.md`, SHA `3f2ed45eb1b1ff4c0725aa47cc29ddf5c4eb71342589a07731250e4b00dd2a4e`) and combined passive grant review (`limited-corrected-exact-grant-command-review-20261104T082050106489Z.md`, SHA `0ad094482ac3971db05bb4aa4ce45089deae04e2d2a9149f59dc273fae96ef8b`) verified file identities, bindings and source/plan guards without executing the runner. I missed the inconsistency between the unfiltered ivl glob, its all-files assertion and the later file-only closure. This was a material reachability defect already present in the exact reviewed `907a3893` bytes. The earlier “no material defect/mismatch found” conclusions must **not** be read as establishing that A could reach freeze or execute; their file/hash/grant comparison results remain revision-bound facts. Static review's nonexecution boundary does not excuse this missed source condition. No repaired historical issue is reinstated or aggregated here.

## Current authority and limits

Historical execution root SHA `9663fc3a67f326a4bf20401818d255191006ade051de8ba30a6b36130e55c794` is recorded in the outer receipt; it is no longer authority. Current designated root is **HOLD_AFTER_LIMITED_TEST_FAILURES**, SHA `0787d635411c405107dfabd89fae16106ca1d61f405893ef769ed0cf5ff0ed25`, with A/C allowed_cases empty. No retry, continuation, source repair, refreeze or reprepare is authorized. Any changed bytes and future grant require separate root disposition. C checker failure is outside this bounded A review.

Review used Python file/text/JSON/SHA/stat comparisons only; no project imports or project/helper/version/test/native/checker commands, repairs, attempts or claims. No hardware or constants changed. Assumption: retained outer receipts and handoff describe this exact invocation; source control flow and current absence/file identities were independently checked. Start `2026-11-04T08:28:51.267839+00:00`; terminal `2026-11-04T08:30:39.118514+00:00`; terminal bound-input drift: `[]`. Report and evidence are outside all frozen attempts. **PAUSED.**
