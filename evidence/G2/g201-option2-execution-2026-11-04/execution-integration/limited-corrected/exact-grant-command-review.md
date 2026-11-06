# Limited corrected A/C — exact grant and command review

**No material mismatch found in the reviewed inactive proposal and prepared handoff.** This is a passive grant/command review, not execution authorization or functional acceptance. The designated root remains C-only `GO_PREPARE_ONLY`, SHA `924368fb427906f2a6968b7e8d0aa0b77179d3bfe0b26bf4fa55e5be3654c813`. No A or C DUT command is authorized by the draft or this report.

## Exact snapshot

- A proposal `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/A/A-owner-limited-sixcase-proposal-20261104T081210266748Z.json`, SHA `03a7be31dc4c141851ba589b69a0a73b197c6f143823f145a7101df0c5225bcb`.
- C prepared handoff `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/C/limited-corrected-prepared-handoff-20261104T081724837289Z.json`, SHA `e0bd94ef78e266759677fd552b76d61e0557d31f0387d685d88ca6aeb8213564`; prepare proposal SHA `edcaed329ea29e9da43f91fe4f82b6f0567c5e5cfe3d54453113983f2a020701`.
- Inactive root draft `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/limited-corrected-correctness-20261104T081254922507Z/INACTIVE-root-execution-draft.json`, SHA `9663fc3a67f326a4bf20401818d255191006ade051de8ba30a6b36130e55c794`. Its internal proposed GO status is inert outside the designated root authority path.
- Review start `2026-11-04T08:15:03.089782+00:00`; terminal readback `2026-11-04T08:19:42.143639+00:00`: draft/proposals/handoff/root unchanged, all36 handed-off C inventory/stage/plan/manifest/tool/prepare-authority files unchanged, A attempts and claims still absent.

## Scope and grants

Exactly six cases per branch: corrected `scalar-smoke`, `fault00`, `fault01`, `fault-unused11`, `runread-gpio`, `runread-tx-response`, with A `a32-` and C `c128-` prefixes on the five narrow cases. Draft A grants equal the six proposal objects exactly. Draft C grants equal the six objects independently recomputed from actual prepared case/candidate/readiness/profile/inventory bytes and exact attempt paths, and equal the formal handoff objects. No broad/common8/resident/residual/2M/compact3/timing/protocol/physical expansion; no B grant change; consumed C prepare grants are removed from execution draft. Source-closure supersets do not grant extra commands.

A grants bind exact fixed BASE/A absent direct-child attempts, unique absent fixed-parent authorization claims, current approved runner `7988a484`/`d4f16d30`/`e9a6dc02`/`096db2b7`/`907a3893`, candidate `0e5a6544`, unchanged profile `a142d8cf`, initial readiness `2dd00f68` or narrow `33889e5f`. All **1562** canonical per-case source/tool bindings match; **1250** source mappings and **53** tool aliases match SHA/length/resolved paths. Exact canonical source+tool unions have no duplicate canonical paths or current-root self-hash binding. Readiness initial9/narrow80 membership, selected case/program/checker/schema/expectations, and active command paths all join.

C actual preparations have **375** inventory entries for initial and **440** each narrow: **2575** frozen/local file checks plus **2512** original checks = **5087** matching joins; all **342** per-attempt tool alias/frozen joins match. All **66** handoff metadata/claim/outer receipt/log bindings match. Each preparation receipt exit0 and argv/cwd match its proposal exactly. Six claims bind designated root924368 and exact prepare grants. Candidate stays `1ff81bd5`, runner `703b6a3e`, profile `a142d8cf`; source inventory binds stage, command plan, tools and preparation authority. Selected initial9/narrow80 full readiness path+SHA and active frozen roles join their originals. No missing or changed file found.

## Exact command order and outputs

- **A initial:** assembly → compile → simulation → original independent checker `590ef267`.
- **A five narrow:** raw-materialize → compile → simulation → frozen defect checker `cdf45ac1`.
- All six A argv/cwd/order plans equal unchanged full-plan SHA `83acefc4`; only those six are selected. Outputs are exact four declared image files, VVP, trace/VCD, independent result and per-command logs, absolute/distinct within that exact attempt. Public STIM/TX, producer manifest and external checker-input receipt stay in the same attempt and are bound by the reviewed runner.
- **C initial:** iverilog-version → vvp-version → python-version → strict assembly → compile → native → original independent checker `590ef267`.
- **C five narrow:** same three tool-identity commands → explicit manual-raw emitter → public-materialize → compile → native → frozen defect checker `cdf45ac1`. This is the previously approved raw-word route, not an assembler fallback.
- Independently reconstructed all six C argv/cwd/order plans from selected frozen roles and stage values; exact match. Native consumes actual `assembled-image.hex` and, for narrow cases, actual `stimulus.mem`, not `inputs/image.*` or planned-stimulus references. Expected producer outputs are four assembled-image files, optional materialized stimulus/ledger/receipt, VVP, trace/VCD, checker result/receipts and command logs. All are distinct, in-attempt and currently absent. Frozen public fixtures and planned ledgers equal case/stage records. No long mode is selected.
- Current reviewed runners retain exclusive single-use command claims, exact authority rechecks, pre-consumption live/frozen/tool/generated-output checks, and failure STOP. This review does not rerun their completed source review.

Every C manifest equals before-commands, is prepared-only, has empty command history and null native result. No execution claim or checker-start artifact exists. Prepared reference images are provenance inputs only, not producer/native coverage.

## Boundary

Root may consider adopting **these exact reviewed grant objects** after its own decision; a changed grant/plan/inventory is outside this report. Root must publish the designated current authority and communicate exact scope before workers execute. Preserve all attempts/claims/failures and stop on nonzero or drift. Historical old-smoke acceptance does not transfer to corrected bytes; later native/checker receipts must establish outcomes independently.

Assumption: owner scope is the parent's explicit relayed approval of initial corrected scalar plus frozen narrow five per branch; no broader permission is inferred. Reviewer used Python file/text/JSON/SHA comparison only. No project imports, shell/project/helper/version/assembler/compiler/native/checker/test commands, source edits, refreeze, attempts or claims were performed/created by reviewer. No constants changed; no hardware/timing/resource/physical acceptance is claimed.
