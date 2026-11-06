# Qualified read-only review — ten actual A/C narrow results

Date: 2026-11-04T09:58:12.184395+00:00. Scalar cases are excluded; another reviewer owns them.

## Disposition

All **10 recorded native runs and checkers exited0**. All10 checker result files say `accepted:true`, with no errors. This preserves **170,928 mechanically reported checks** (bookkeeping, not coverage).

Independent read/hash/data inspection confirms actual public loading, OLD fault13/global veto, cancellation of accepted work, stable ordinary state, terminal pin release, four tail edges and 16-address empty RX drain in these finite traces. **This is not unqualified ten-case metadata acceptance. Parent/owner disposition is required for the five concrete mismatches below.** It grants no new execution or broad acceptance.

## Substantive metadata/checker qualification

All10 frozen cases declare `expected.fault_landmark.fetch_consume:false` without a raw/accepted qualifier. Inert source inspection of checker `84bcbdf904d9543942a1697036f790797363992815b3abf02ee88cd15c040696` finds **no direct references** to `fault_landmark`, `fetch_consume`, `ordinary_writes`, or `pending_tx_cancel_tick`.

Actual native VCD OLD terminal PRE raw intent is1 for:
- `a32-runread-gpio`: `top.dut.fetch_consume=1`.
- `c128-fault00`, `c128-fault01`, `c128-fault-unused11`, `c128-runread-gpio`: `top.dut.consume_record=1`.

These five contradict a literal raw-wire reading of the unqualified declaration. They are not hidden by generic coverage language. The other five have raw consume PRE0, but the checker still does not directly enforce that declaration. Mechanical checker PASS is not proof of unused declared metadata.

Source meaning is distinct: A raw `fetch_consume=retire_candidate&&!is_end`; C raw `consume_record=running&&retire_intent`. The fetch helper gives cancel priority. At each fault edge, cancel PRE1, action `fire` PRE0, and registered `consume_accepted`/`fetch_accepted` POST0. PC, payload/count/timer state and public effects confirm no accepted/committed ordinary action at that edge. **Do not silently rename frozen `fetch_consume` metadata to `consume_accepted`.** No case/checker edit, refreeze, rerun or additional test occurred.

`consume_accepted` is a registered pulse. In both TX-response cases its fault PRE value is1 from the **preceding q TX_REQ edge**; fault POST0 records no acceptance at q+1. The automatic response is canceled (`tx_pending`1→0), `consumed_tx=0`, `shift_valid=0`; no committed TX prefix. Raw `fetch_request` remains1 at fault PRE in these two cases and is canceled. Raw intents are not all low.

| Case | Checker checks | Edge pairs | Fault RUN tick | Raw consume PRE | Registered consume pulse PRE→POST | Declared raw-consume qualification |
|---|---:|---:|---:|---:|---|---|
| a32-fault00 | 12045 | 41 | 7 | 0 | 0→0 | raw0 observed; metadata not directly checked |
| a32-fault01 | 12045 | 41 | 7 | 0 | 0→0 | raw0 observed; metadata not directly checked |
| a32-fault-unused11 | 12045 | 41 | 7 | 0 | 0→0 | raw0 observed; metadata not directly checked |
| a32-runread-gpio | 12045 | 41 | 7 | 1 | 0→0 | **mismatch / disposition required** |
| a32-runread-tx-response | 12599 | 43 | 8 | 0 | 1→0 | raw0 observed; metadata not directly checked |
| c128-fault00 | 21919 | 77 | 19 | 1 | 0→0 | **mismatch / disposition required** |
| c128-fault01 | 21919 | 77 | 19 | 1 | 0→0 | **mismatch / disposition required** |
| c128-fault-unused11 | 21919 | 77 | 19 | 1 | 0→0 | **mismatch / disposition required** |
| c128-runread-gpio | 21919 | 77 | 19 | 1 | 0→0 | **mismatch / disposition required** |
| c128-runread-tx-response | 22473 | 79 | 20 | 0 | 1→0 | raw0 observed; metadata not directly checked |

## Actual provenance and receipt closure

- Executed archive `697cfb975bb4111fba582696eb4b6933a81b0ecfc9014ca40af13c4c22c777c4` exactly matches reviewed A/C grants, paths and plans. A has3 producer commands plus checker per case; C has7 producer/tool commands plus checker. Exact outer argv/cwd, labels, exclusive claims and ordered receipt intervals match; all exits0. No affected branch failure is present in this completed set.
- All10 are explicit raw producers selected before execution, **not official-assembler acceptance or fallback**. Reconstructed little-endian bytes, hex, row files, source/image hashes and metadata match. A loaded8 emitted bytes per case; C loaded32 emitted bytes per case through actual public `image_we`. TX cases loaded byte `a6` through public `tx_we`. Native commands consume emitted image files, not reference `inputs/image.hex`.
- A public stimulus/TX bytes were independently reconstructed from fixture fields. C binary288-bit timestamp64/mask112/value112 rows match the public ledger; the frozen TB replaces each `image_data` from actual producer hex. All public PRE fields and loaded byte/address sequences match raw traces. No DUT-internal polling drives these fixtures.
- A manifests bind230 source rows/53 tools each; C390 source/generated rows and57 tools each, with451-row prepared inventories. Live/frozen hashes, hierarchy, grants, tool resolution, permissions and recorded PATH match. C double venv prefix is intentional. No OS/shared-library hermeticity claim.
- Exclusive external completed-manifest receipts were created before checker consumption; exact path/SHA/byte length joins hold and manifest bytes remain unchanged afterward. A finished receipt omits length, supplied by separate `checker-input-manifest.json`; C pre/finished receipts both include length. Frozen source text confirms exclusive-create contract; C fsync is explicit. This is file/source/record agreement, not an adversarial process attestation.
- Fifteen A narrow preproducer growing-manifest observations are deliberately intermediate, not completed prechecker identities. Parent's18 count includes scalar, outside this report. None is relabeled completed-manifest drift.

| Case | Completed manifest SHA256 | Bytes | External lifecycle |
|---|---|---:|---|
| a32-fault00 | `908d183e154f55d28d725a989d97b79b28879b6273eed789e22ac2af6900a9a8` | 353217 | exact pre/post |
| a32-fault01 | `9875b9bf0ab95ac14b4174c78a49b2392f755e168c65d4e780137f2b3cd12858` | 353217 | exact pre/post |
| a32-fault-unused11 | `547330e92b853958b5ab3e6d349e150ca4ad6569a310e9d3d49528de788215ed` | 355982 | exact pre/post |
| a32-runread-gpio | `32decb5a5806116a59b5893c5a62102e0ce2c93918eb6a650ac114f1a544c884` | 355192 | exact pre/post |
| a32-runread-tx-response | `e0907cbbf37dc78a1309bdeab3edd7e1d36550cf131eab2507578a7a3f12a3bb` | 358842 | exact pre/post |
| c128-fault00 | `00a61af91056f473cdb8fcda8b0b5f574ef61eb3241398870d6f33c6c94f6146` | 333295 | exact pre/post |
| c128-fault01 | `e05e3a0219234442eaaf559751f4f01f73e9f8383a74577c990d21c300c06b52` | 333295 | exact pre/post |
| c128-fault-unused11 | `a3069703c40c3cc5404b93278f2365e7fc010d7b00ea6d99ad319c80ad15919e` | 336942 | exact pre/post |
| c128-runread-gpio | `8173507886b0125166885714f173e6610afe0b51f7bfa360d05fcffad1bacf79` | 335900 | exact pre/post |
| c128-runread-tx-response | `aaff83bbee01f6a6fe0c993d36e4b967f955b63ec70c737c841423855818f1e4` | 339547 | exact pre/post |

Runtime created3 A and2 C `__pycache__/*.pyc` files per attempt. They are listed separately in JSON, not mislabeled declared frozen sources. Declared source and completed-manifest bytes are stable; the runtime directory is **not** claimed creation-free. Compiler array-sensitivity warnings remain recorded; no warning-free claim.

## Independent finite behavior and raw-data review

- Static-illegal cases reject the OLD resident word at A tick7/C tick19: held-valid1, exact emitted first word, static-illegal1/bounds0, selected reason `0x13`, fire0 and global-veto1. Source confirms illegal FAULT operands never enter programmed-reason arbitration and static rejection is not eligibility/deadline-gated. Actual due/limit flags remain0: these runs **do not** exercise a future deadline.
- GPIO RUN-read vetoes an otherwise eligible OLD GPIO row. TX q+1 RUN-read cancels pending automatic response. Ordinary PC/payload/count/timer fields stay stable across the fault; validity clears and terminal count commits. All prefixes stay empty.
- All10 settle running0/done0/fault1/reason13, output value0/OE0. Four no-read terminal tail edges and16 RX addresses0…15 retain empty-prefix state and no RX publication. This does not prove a previously committed RX prefix survives a q+1 RUN-read.
- Independent workers parsed594 actual native clock rises and compared **112,482 exact-width four-state PRE/POST field values** to VCD before each rise / rise+1ps: zero mismatches. Another490 settled callback field joins match. All716 raw records and122 complete pin callbacks retain file/seq order, including52 intermediate same-time tuples. Time0 RUN/pin/OE/raw X values and first preclear RUN=x are retained; first POST clear RUN0 is mandatory and observed. No Z values were exercised.
- Settled VCD does **not** retain full scheduler/delta history. It verifies edge snapshots and callback endpoints; it cannot independently prove intermediate callback occurrence/count/order or cross-signal delta/source-statement causality. Workers retain all emitted callbacks and check endpoint trajectories without claiming stronger causality.

Worker JSONs with full callback sequences and field mappings:
- A `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/review/A-five-native-trace-VCD-readonly-worker.json` — `e67b20358592d524fb95878272ed7b2603f42ebb6e45717355ed939e9bd4d37e`.
- C `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/review/C-five-native-trace-VCD-readonly-worker.json` — `c00afd7fcee85c6f9ae9e595218d42a4314c9372b33c0d26a49e305e15a37b97`.

## Authority boundary and history

Parent deliberately retired current root after every command ended. Current root is `ea08140ef7d6581d08f69075ad325eeb3ce526d9653233469f81bd3dd3337475`, `HOLD_AFTER_FRESH_LIMITED_TESTS_COMPLETE`, with empty A/C grants. Historical697 archive, per-run snapshots/claims remain the completed execution authority. One read during notified retirement saw the new HOLD bytes; this is explicitly classified, not hidden as manifest drift.

Historical A prefreeze failure (unfiltered ivl/include directory), prior reviewer miss and historical C native0/checker1 rejection remain failed at their original revisions. Current repairs/passes do not erase them. Prior source/authoring/exact-grant reviews are linked, not reauthored.

## Terminal identity and limits

Terminal reread: **4598 unique files, zero drift/conflicts**. All10 finalized manifest/receipt identities match. Review used Python read/hash/JSON/text/stat and independently written data analysis only. No shell/tool/project/helper/checker/test import or execution; no DUT runs, input/freeze/authority edits, retries or claims. **Constants changed: none.**

Scope excludes scalar, B/timing/protocol/physical, hardware acceptance, G2 or “all three”, broader/common/resident/residual/2M acceptance. Counts do not aggregate coverage. The five declared raw-consume mismatches and unused metadata require explicit parent/owner disposition; no unconditional case-metadata pass is issued.

Evidence JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/review/combined-ten-narrow-actual-results-qualified-readonly-review-20261104T095812184105Z.json`.

JSON SHA256: `8f2d011751c2de55f89dc6c063e1b9fc4ffce6c7d6c0fdf58b6b4931254be8cf`.
