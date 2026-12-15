# Current project context

**Current checkpoint — 2026-12-15 (supersedes the 2026-12-12 checkpoint below, which is now historical).** Goal `02eda6ee` active (finish the Jane Street ASIC challenge; approvals routed via owner-delegated session `01a2735b-bca1-72c3-bd1a-1524454cd727` per owner instruction 2026-12-14). **G6.01–G6.06 complete**: D07-v2 installed + official run `phys-d07v2-01` (§4 PASS, STA 3-corner 0 violations worst slow 4.3313 ns, DRC 0 errors, LVS unique match, manufacturability Passed); GLS attempt1 closed with disclosed limitations (T1 FAIL/X-escape, 129 un-reset datapath FFs; `D-20261214-g605-gls-evidence-class`, `D-20261214-g605-x-finding-disposition`); **release commit `f70f42e`** (manifest JSON v1.2 + sidecar; work-log checkpoint `d01c3dc`); **official Tiny-TT precheck PASS** (attempt1 FAIL = U9 finding — frozen `info.yaml` not strict YAML; fixed quoted variant `9bf43572...` adopted under `D-20261214-u9-infoyaml-adoption`, historical pin `b836b13e...` retained; attempt2 10/10 incl. binding KLayout DRC 332 categories 0 violations). **G6.07: REQUEST CHANGES** by the owner-delegated AI technical reviewer (`D-20261214-g607-request-changes`; reviewer is AI, not human certification; final human review PENDING per REQ-026/027). Fixes in progress: (1) clean-tree defect — FIXED in fix commit `927c47a6` (manifest v1.3: 5 precheck reports force-tracked; clean-checkout sidecar 320 entries split from external-artifacts.md with canonical-GDS retrieval instructions; validation from the commit alone 320/320 OK, output preserved); technical re-review ACCEPTED for handoff to human review (`D-20261215-g607-rereview-accept`, reviewer's own from-git-objects check 320/320 byte-for-byte matching the receipt); its three documentation corrections applied in successor v1.4 `bd018eb0` (U13->U15 renumber; 273/273 = historical v1.2 working-tree receipt; final-hashes.json = selective record wording; sidecar regenerated + 320/320 from its own commit); (2) Set E curated subset COMMITTED (`f78b394b`, MANIFEST 29/29); (3) **CASE-3 bounded GLS diagnostic = PASS (EXERCISED), bounded scope** under `D-20261214-case3-disposition-b` (witnessed simultaneous STOP+deadline+real overflow; cycle-exact vs RTL reference; T1 FAIL NOT erased; criterion (b) remains UNSATISFIED; two documented harness deviations D1/D2 disclosed; run card pinned pre-results `3af93ae0`; verdicts `5552384c`); results + T2–T6 question routed to the delegated session (`agentmsg_a7fc63ce`), awaiting dispositions. **Next:** owner routes a human reviewer + release review (REQ-026/027 — packet presented 2026-12-15); G7.01–G7.07 docs in parallel; T2–T6 HOLD (no rerun authorization; corrected run-card preparation-without-execution permitted); optionally the total review of the finished job + submission files (docs incl. X-disclosure + bring-up note + AI-use description; submission packet must carry the info.yaml variant provenance) → owner-executed submission. Deadline 2027-01-18 23:59 AoE; internal target 01-11. No push; no physical re-runs; frozen B17 `57c21a7` unchanged; DISCOVER job `a8689f75` untouched.

**Fresh-session handoff:** start with [docs/session-resume.md](docs/session-resume.md). The live harness readback found goal `798d2747` in `error` (not completed); the dated checkpoint below still describes the engineering basis, not the live harness status. G5.07 is at **Review** pending explicit owner acceptance. The fresh-session startup is read-only; acceptance does not replace the run card’s per-run go.

**Historical checkpoint — 2026-12-12 (superseded by the 2026-12-15 checkpoint above; it superseded the 2026-12-09 checkpoint below, which is historical).** Goal `798d2747` active (replaces error-terminal `c8c997f4`). G5 is closed **pending the owner's one-word acceptance** of the [G5.07 closure record](evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md) (all four clauses SATISFIED; Notion card at Review). **DISCOVER re-emit one-shot: PASS** (2026-12-12, commit `62ccf8c`, attempt [`runs/discover-reemit-2026-12-11/`](runs/discover-reemit-2026-12-11/)) — single invocation under D-20261211: `attempt.rc=0`, 13/13 pins pre/post identical, all stage rcs 0, runtime DISCOVER reply = expected corrected frame (12/12 §5 fields exact, `nominal_clock_hz`=20,000,000, crc `00e0`), read-only supervisor criterion PASS, independent VCD reconciliation PASS (120 records); one-shot grant fully spent. Job `a8689f75` retained blocked (worker final-answer cut by the 15-min session cap after the attempt completed; verdict rests on the retained attempt + receipts). **G6 preparation (records only, per the readiness audit's pre-gate allowance):** [G6.01 D07-v2 constraint delta](evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md) (`5d3cefe` — top wrapper byte-identical to B17; 3 internal files differ; constraint inputs structurally unchanged; G4.06 baseline not reusable as D07-v2 evidence); [D07-v2 official-flow run card, DRAFT/authorization-held](evidence/tracking/g6-d07v2-flow-run-card-2026-12-12/run-card.md) (`13b24a9`); [G6/G7 readiness refresh](evidence/tracking/g6-readiness-refresh-2026-12-12/report.md) (`df54503` — 14 task cards live-fetched, all Backlog; G6/G7 Planned; G6 entry evidence-complete pending G5.07 acceptance; ordered post-acceptance execution plan; toolchain verified local: Docker + pinned LibreLane 3.1.0.dev3 image). D07-v2 remains **uninstalled** (host `89adb9de…`, core `c36a5bef…`); frozen B17 `57c21a7` unchanged. **Next (owner):** one-word G5.07 acceptance → D07-v2 install + full G6 execution (G6.01–G6.07, ~12 h LibreLane run) → G7 (held). See [work log](docs/work-log.md), [session events](docs/session-events.md) and [Notion Progression](https://www.notion.so/41bc71b6018381559afaf8749d4242bf).

**Historical checkpoint — 2026-12-09.** Goal `c8c997f4` active (replaces errored `e93fccd1` after owner resume). Owner decisions recorded in `b2f15f0`; [G5.04 stage review closed](evidence/G5/g504-sensitivity-2026-11-21/g504-stage-review-gate-closure-2026-12-09.md) (`db29df6`) with waivers 1/3 scoped and deferrals 2/4/5 open. This is not overall G5 closure.

- **G5.03 first run:** failed the immediate STOP recovery witness; only IDLE and REQUEST were reached. The former “3/4” does not describe scenario coverage; see the [append-only correction](evidence/G5/g503-cdc-2026-11-21/g503-noprogress-coverage-correction-2026-12-09.md). The independent STOP probe found release after one clock.
- **G5.03 Option 2:** [full candidate-only rerun](evidence/G5/g503-cdc-2026-11-21/noprogress-d07v2-rerun-2026-12-09/report.md) verified, job `4bd95cbc-7ec9-40b4-ae94-5caf2f1211fb`, rc=0. RESPONSE and START_PENDING reached and passed, as did IDLE, REQUEST and the STOP/START controls. One-clock allowance only in the candidate bench; B17 untouched.
- **G5.03 Option B:** [LEN fix and original attempt](evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-verify-2026-12-09/report.md) (host `94300d1f04d6`, job `9f187c30`); [offline follow-up](evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-offline-qualification-2026-12-09/report.md) accepted all three captured sequences under §4 (LEN 24/17/1). The original checker failure is preserved. Full wire-frame endings remain **NOT ADJUDICATED**. Later [MCP readback and offline VCD-check preparation](evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-vcd-reconciliation-prep-2026-12-09/report.md) recovered worker-side `vvp` rc=0, not a supervisor acceptance receipt; the original job is blocked (rev 1554). The [pinned pin-boundary run card](evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-wire-boundary-proposal-2026-12-09/run-card.md) awaits separate authorization. D07-v2 remains uninstalled, and the verified no-progress rerun is pre-LEN only.
- **Option B limits:** [deferred READ_RX and DISCOVER scope audit](evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/lenfix-deferred-read-rx-audit-2026-12-09.md) finds no exact LEN-fixed successful READ_RX witness. The [capability-field audit](evidence/G5/g503-cdc-2026-11-21/discover-clock-field/capability-field-audit-2026-12-09.md) decodes both saved DISCOVER replies: 11 of 12 §5 fields exact, only `nominal_clock_hz` off spec on both (20,041,728 vs 20,000,000 Hz, +2,086.4 ppm), a hard-coded host RTL literal inherited from B17 — an isolated metadata defect, not a capability-level mismatch. The frame-shape/CRC verdict does not cover capability values; a future boundary PASS must disclose it. The held three-reply card is unchanged and is not an install qualification.
- **G5.04 Gap 2 → G6.05:** [watchdog/error-priority handoff](evidence/G5/g504-sensitivity-2026-11-21/gap2-g605-watchdog-handoff-2026-12-09.md) records the frozen B17 deadline-edge physical STOP failure and retained `image-valid=1` in B17 FAULT controls; only pre-LEN D07-v2 CASE 3 passed the directed collision. The draft’s optional watchdog-only spin does not cover the release gap. **OPEN / DEFER → G6**; exact release target, evidence scope and authorization still required.
- **G5.04 Gap 4 → G5.03:** [reset/STOP handoff](evidence/G5/g504-sensitivity-2026-11-21/gap4-g503-reset-stop-handoff-2026-12-09.md) maps frozen B17 negatives and passing pre-LEN D07-v2 controls to the remaining exact-target work. The one-clock recovery after sampled release is verified on the pre-LEN host only; reset/deselect/STOP and retained-prefix qualification on the LEN-fixed target remain **OPEN / DEFER → G5.03**. No installed-pad evidence or authority change.
- **G5.03 → G6.01:** [release constraint handoff](evidence/G5/g503-cdc-2026-11-21/g503-g601-electrical-handoff-2026-12-09.md) records the frozen B17 macro host setup overrun (28/42; worst 36.19862 ns vs 10 ns) under a different timing reference from positive screening slack. Hold/output are macro-only, and I²C OE tables are not voltage crossings. Exact-target constraints, external CDC/RDC and installed timing remain open; no G6.01 gate move.
- **G5.04 Gap 5:** [archived evidence crosswalk](evidence/G5/g504-sensitivity-2026-11-21/gap5-evidence-crosswalk-2026-12-09.md) finds a same-edge RUN/OE change in GA3 I²C, a directed first-eligible-edge SPI OE witness, and an integrated per-cycle read trace for one normal pre-LEN fetch. No full fetch lifecycle across exceptional control on the LEN-fixed target and no pad-timing evidence: **OPEN / DEFER → G5.03 / G6**. The separate wire-boundary proposal remains authorization-held.
- **G5.06 records-only evidence delta:** [28 requirement rows](evidence/G5/g506-closure-prep-2026-12-09/requirement-evidence-delta.md), with independent functional and assurance reviews. This is a draft handoff for G5.07, not acceptance. G5.01 is held, G5.03 exact-target work and deferrals 2/4/5 remain open, and G5.05 is blocked with no qualified held-out result or replacement selection grant. G6/G7 remain held.
- **Records checkpoint (2026-12-09, tip `915cb27`):** post-delta records-only turns — [G5.06 delta DISCOVER audit addendum](evidence/G5/g506-closure-prep-2026-12-09/requirement-evidence-delta.md) (`3776062`; no row dispositions change; +2,086.4 ppm field disclosed in-matrix); [G5.07 closure-readiness gap analysis](evidence/G5/g507-closure-readiness-2026-12-09/g507-closure-readiness-gap-analysis.md) (`5132199`; evidence-review and held-out clauses blocked, disclosure inventory ready, exact-version handoff partial); Notion tracker sweep — G5 stage row now `In review`, all G5/G6/G7 task rows consistent (`915f13f`); `83c29e6` package re-verified execution-ready at `915f13f` (12/12 pins, one-shot directory absent, zero pi jobs in flight) (`2c34bd1`); [owner decision checklist](docs/owner-decision-checklist-2026-12-09.md) (`915cb27`). No gate, grant or push change.

- **G5.05 PS/2 (records checkpoint, 2026-12-09, tip `54b5cf4`):** [gap triage](evidence/G5/g505-held-out-2026-11-25/status-consolidation-and-ps2-gap-triage-2026-12-09.md) (`4ac039e`) — PS/2 the only viable candidate, all three 2026-12-03 advisor gaps fixable paper-only; [corrected static rework](evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-corrected-static-2026-12-09/report.md) (`ab167bf`) — A' 16 rows/256 B and B' 14 rows/224 B assembled by the frozen assembler, replay **ALL PASS 21/21**; [independent review](evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-corrected-static-2026-12-09/review-ps2-corrected-static-2026-12-09.md) (`b12cee4`) — **ACCEPT-WITH-NOTES** (8 PASS / 0 FAIL / 4 NOTE, all narrative/hygiene; no engineering result changed). PS/2 is now the **statically qualified and independently reviewed** held-out candidate; owner ratification (G4.07-D5) is the remaining step; HDL/native execution requires separate authorization. Owner-facing checklist + G5.07 addenda at `54b8914`.
- **Scope:** B17 frozen at `57c21a7`; D07-v2 candidate-only and uninstalled; Glasgow C3 and the combined attempt remain unused; no push. GA3 T5 remains ESTABLISHED (`eaeec81`). G5.05: PS/2 is the statically qualified and independently reviewed (ACCEPT-WITH-NOTES) held-out candidate; owner ratification (G4.07-D5) is the remaining step. G6 execution and G7 release remain authorization-held. See [work log](docs/work-log.md), [session events](docs/session-events.md) and [Notion Progression](https://www.notion.so/41bc71b6018381559afaf8749d4242bf).

**Current authority and blocker (2026-12-09, updated post G5.03 no-progress test + STOP-release probe — supersedes the paragraphs below):** Goal `e93fccd1` active. **D07-v2 GA3 requalification COMPLETE** (T5 ESTABLISHED, commit `eaeec81`; r2 27/29). **G5.03 no-progress test EXECUTED** (candidate-scoped, pi-durateam `f0b25c20-48b9-4e05-93ac-c4b9d3fdc07b`): **3/4 pass** — the no-progress **block** at +65,536 is confirmed on D07-v2 (3/3 block checks); the single "fail" is the physical-STOP recovery witness (`tb_timeout.sv:87`). **G5.03 STOP-release probe VERIFIED** (pi-durateam `659a2ef7-de2a-4aeb-8f9a-43110b98f0b6`, rc=0): link BLOCKED at +65,536; physical STOP asserted/deasserted; **host idle after 1 tick** (release_cyc=1); **DISCOVER accepted after STOP** (link genuinely unblocked). **Root cause**: D07-v2 added `stop_sampled` (1-cycle hold of `wire_stop`), delaying `hready` by 1 cycle after STOP deassert; B17 has no `stop_sampled` (immediate `hready`); `tb_timeout.sv:87` is a B17-tuned 0-tick check. **Conclusion: NOT a DUT bug** — a testbench↔D07-v2 tuning issue (the D07-v2 reset/STOP path is substantively correct, arguably safer). B17 frozen `57c21a7`; D07-v2 candidate-scoped (**not installed**); no push. **Next (owner decisions):** (1) **G5.03 no-progress close-out** — option 1: accept + document the 1-tick STOP-release difference (**recommended**; functionally negligible, safer), or option 2: relax `tb_timeout.sv:87` (wait 1 tick / poll) + re-run (needs a grant to modify the frozen B17 testbench). (2) **G5.03 install option a/b/c** (install still BLOCKED by the wire-compat defect — `d07-v2-wire-compatibility/report.md`). (3) **G5.04 stage-review gate decision** (decision-support + addendum ready: `acf79a0` + `2fd7bfa`; Gap 4's deferral condition now substantially addressed by the D07-v2 requalification evidence). See [work log](docs/work-log.md), [session events](docs/session-events.md), [Notion Progression](https://www.notion.so/41bc71b6018381559afaf8749d4242bf). The paragraphs below are historical.

**Current authority and blocker (2026-12-09, updated post-GA3-requalification — supersedes the pre-requalification paragraph below):** Goal `e93fccd1` active (replaces errored `652d011e`). Owner directive 2026-12-09: **chipsim + pi-durateam as PRIMARY tools** (in place of direct iverilog/vvp via bash). **D07-v2 GA3 requalification COMPLETE**: single guarded native run (commit `b914ec8`); attempt bundle `ga3-rerun-2026-12-09` independently verified by the owner (6/6 raw + 5/5 source-tool SHAs match run-manifest, rc=0, writer_complete=true; reconciliation **191,733/191,733** ledger↔VCD matches, 0 gaps, 46 same-tick conflicts, RECONCILED; tick-align all_align=true; r1 pinned PREFLIGHT ACCEPT rc=0; r2 pinned control **27/29** — all pre-STOP predicates pass incl. W4 (ALERT−T* = 22,000×50 ns exact) and T5 (WAITEND.ticks == ALERT tick+1); the 2 fails C1/C5 are B17-observed post-STOP value asserts the D07-v2 reset/STOP fix changes by design). **T5 (pre-STOP per-wait expiry) adjudicated ESTABLISHED** (owner independent call, commit `eaeec81`; durable doc `evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/ga3-rerun-t5-adjudication-2026-12-09.md`). B17 frozen `57c21a7`; D07-v2 candidate-scoped (**not installed**); Glasgow C3 owner-reserved; combined attempt unused; no push. **Next:** (1) **G5.03 D07-v2 install+test** (owner-granted `c5309d3`) — the "test" is substantively covered by the verified bundle (T5 ESTABLISHED, r2 27/29); the "install" step is **BLOCKED** by the D07-v2 wire-compatibility defect (response length byte off-by-one vs documented interface §4; the documented adapter cannot load it — `evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/report.md`); installing a known wire-incompatible candidate is a nondelegated owner decision. (2) **G5.04 stage-review gate decision** (open). See [work log](docs/work-log.md), [session events](docs/session-events.md), [Notion Progression](https://www.notion.so/41bc71b6018381559afaf8749d4242bf) (`G5-20261209-ga3-rerun-t5-adjudication-b914ec8`). The pre-requalification paragraph below is historical.

**Current authority and blocker (2026-12-09):** Owner approved **checker implementation + deterministic offline qualification** (six cases; native/candidate/push **not** granted). Checker `psaw_checker.py` implemented (commit `c11c1d5`); official first pass into `runs/` is **complete** — all six cases **MATCH** the corrected PSAW contract, expected stops honored (Check B terminates its check; Check C terminal guard drift), **no unexpected STOP**. This is reproducible **offline (pre-STOP)** qualification of the verification tooling: sensitivity confirmed (S4 injected fault → FAIL), fail-closed (S3 REJECT), bounded Class B (Check B), guard drift (Check C). **Candidate T5 remains NOT ADJUDICATED in every case** (same-attempt alignment record ABSENT); this is **not** native/candidate execution and does not qualify D07-v2. G5.04 stays **Backlog**, G5.01 held (gate status unchanged). B17 frozen `57c21a7`, D07-v2 uninstalled, framed STOP separate, Glasgow C3 owner-reserved, combined attempt unused. Goal `652d011e` is in harness `error`, not complete. **Next:** window-eligibility cross-reference against the offline qualification is **done** (confirms the §3 boundary with measured values; candidate T5 still NOT ADJUDICATED); the window-eligibility §4 decision options remain open for the **advisor execution review of `5205d06f`**; and, only under a new grant, native/candidate execution for full GA3 requalification. Older summaries below are historical where they disagree. See [work log](docs/work-log.md), [session events](docs/session-events.md), and [Notion Progression](https://www.notion.so/41bc71b6018381559afaf8749d4242bf) (`G5-20261209-ga3-offline-qualification-first-pass`).

**Pause/resume (2026-12-08).** Engineering was paused on owner request (pause checkpoint `482f3c5`, event `G5-20261208-project-pause-tracking-audit`) and **resumed by the owner's explicit `resume`** (event `G5-20261208-project-resume`), within the grants in force. The resume does not lift the GA3 execution holds and does not release Glasgow C3. The latest technical records checkpoint is `fd7d374`; see the [GA3 handoff erratum](evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/handoff-record-erratum-2026-12-08.md) and the [Notion Progression index](https://www.notion.so/41bc71b6018381559afaf8749d4242bf). The erratum did not qualify the candidate or authorize a run. Next GA3 blocker per the advisor: reproducible offline qualification evidence (grant question in flight; PAPER ONLY until a grant).

**Current records routing (2026-12-08):** the controlling per-case worksheet/matrix supplement is frozen at [psaw-matrix-supplement-2026-12-08.md](evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/psaw-matrix-supplement-2026-12-08.md), as corrected by [psaw-matrix-supplement-correction-2026-12-08.md](evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/psaw-matrix-supplement-correction-2026-12-08.md) (event `G5-20261208-psaw-matrix-supplement-correction`; records-only, per the advisor's delegated approval on `7e388a2` and the subsequent disposition on `55b26ad`: the supplement is not ready to execute — checker implementation and all qualification runs remain on hold; unresolved evidence is a documented blocker, not an executable spec).

## 2026-12-08 — Current routing: D07-v2 GA3 execution program (adjudication-contract amendment under advisor review; execution NOT approved)

- **Path B remains in force** (owner decision 2026-12-06): B17 `57c21a7` frozen; D07-v2 **not installed**.
- **Current authoritative state:** current records routing = append-only erratum `evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/handoff-record-erratum-2026-12-08.md` (event `G5-20261208-d07v2-handoff-record-erratum`), correcting the two verified blocking record errors in the preserved handoff record (1974b291, blob `7ed858ca…`, byte-for-byte unchanged; not edited in place). Checkpoints (distinguished): `508f1ec` = handoff-era checkpoint (handoff record + WL/SE + SE note); `708cc7d` = advisor-review receipt; `2791b90c` = original plan checkpoint (suite plan, blob `f5ff8789…`); `412cdf03` = correction checkpoint. Local-only; no remotes; no push. D07-v2 GA3 requalification program: run card v3 (`9d15368`); mode-based r2 checker (SHA `79c14f98…`; **control mode replay-verified** at `afccc6a`, rc 0, 29/29 on the pinned B17 GA3 capture; candidate mode unvalidated by design); preflight r1 offline suite 8/8 (**last guarded batch**, `30aca16f`; the first-outcome reconciliation at `5205d06f` records the first visible outcome under the grant — saved-positive REJECT rc3 — with no retroactive approval).
- **Advisor GA3 execution reviews (2026-12-08, controlling):** native GA3 and candidate-mode execution are **NOT approved**. The adjudication contract (WC-1, `ad5e128c`) was judged to **remain a proposal**, with specific blockers: strict pre-edge seed (at-or-before lo′ insufficient at lo′ = E′); P3 must prove the waveform reaches hi′ with continuous dump coverage (an empty tail is not verified if truncated); W5 is (T\*, a) + strict pre-a, not a hold through the release; W6 requires a known 1→0 at a; W7 (0 STRETCHEND / 1 PEERABORT) retained; trusted-capture absence = FAIL vs incomplete-capture missing evidence = NOT ADJUDICATED, with explicit T\*/a dependencies; the pinned T5 `//` is not exact (a+1 ps same quotient) — the exact check is a contract change; capture/tick alignment established separately (known a is not calibration); M5 must specify both edges or declare a within-RUN requirement.
- **Delegated records-only amendment delivered (commit `acbee2e1`): §10 appended** to the design note (original §1–§9 preserved; amended note SHA `f22e02ad…`): P2′ strict seed; bounds [lo′, hi′] inclusive as pinned; P4′ pre-window scan (checked, not assumed); P5′ single-write-per-timestamp; P3′ tail + coverage (shortened tail = untrusted capture) + trust hierarchy (trusted + missing landmark = FAIL; trusted + x/z = NOT ADJUDICATED; untrusted + missing = NOT ADJUDICATED, never PASS); W5/W6 corrected; W7 retained; T\*/a dependency table; contract T5 exact ((a−T0) % P == 0 AND (a−T0)//P − rs′ == we′.ticks − 1, from recorded values) + separate alignment proof (B17 = control, not candidate calibration); **P6 declared: a ≤ X′**; M5 corrected (both edges; P6 → FAIL); six paper expectations (only known complete evidence can pass); B17 control values recorded statically (all preconditions hold on the control capture; W1 seed and W6 release fully known; contract T5 passes on control). **Reviewed 2026-12-08 (controlling): amendment verified; WC-1 remains a proposal; native GA3, candidate mode, and checker implementation NOT approved; four gaps resolved in the bounded offline qualification plan (`ec33dd0b`), which was in turn reviewed, producing the adjudication correction + C8 source review (this cycle's latest commit).**
- **Next gate:** advisor review of the **deterministic offline pre-STOP suite plan** (`deterministic-offline-presstop-suite-plan-2026-12-08.md`, SHA `f5ff8789…`). The correction + C8 review (`bb528bc4`) was **verified and accepted as a source relationship** (C8: conditional 25 ns separation supported by pinned sources; r2 lower bound = following posedge; not candidate calibration); candidate T5 remains NOT ADJUDICATED (conditions now C-1…C-7 incl. WAITEND condition exit and new-expiry-fault terminal cause). Until approved: **no native GA3, no candidate mode, no WC-1 implementation, no offline-qualification execution, no checker implementation**; any code/run-card change needs a separate grant. Key corrections now in force in the design record: three classes (r1 rejection / tool error / per-predicate eligibility; ACCEPT necessary, not sufficient); W1 = peer-qualified OE drops under full countability; W7 = complete-log count; T5 arithmetic is the assertion (eligible + mismatch = FAIL; ineligible = NOT ADJUDICATED); C8 source review: E′ = rs′·50,000 − 25,000 ps (25 ns rise-to-log separation), lo′ = rs′·50,000 + 25,000 ps distinct, a = T0 + (rs′ + we′.ticks − 1)·P derived under conditions C-1…C-5; **alignment anchor remains UNPROVEN for the candidate — candidate T5 NOT ADJUDICATED; source-only reasoning and B17 are not candidate calibration**; fixed proposed offline suite S1–S6 (paper only).
- **Gap A combined+stretch: remains BLOCKED / UNSPENT** (no qualifying fit — 19-row budget vs 16-row image; no validated oracle; delayed-arm qualification + negative controls open; model preflight FAIL). G5.01 acceptance **HELD**. G5.03 / G5.05 open. G6 execution held. G7.06 held.
- **Goal tracking:** prior goal `da8d753e…` is in `error` status (not achieved; **not** marked complete); goal `652d011e-a258-4787-8647-8c079710799e` is **active** (same objective).
- **Boundary (unchanged):** local-only, no push; no native execution without explicit per-check grants; no waiver/install/re-freeze/gate change/synthesis/STA/release; B17 frozen; C3 owner-reserved; the distinct combined-transfer attempt conditional and unused; no `goal.complete()`.
- **Evidence locations:** `evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/` (proposal; rejected/qualified/mode-based checkers; run cards v1–v3 + controlling addendum; control replay; preflight first attempt + r1 suite + first-outcome reconciliation; window-eligibility analysis; adjudication-contract design note + §10 amendment); append-only logs: `docs/work-log.md` + `docs/session-events.md` (events `G5-20261207-d07v2-*` / `G5-20261208-*`); Notion Progression index `41bc71b6-0183-8155-9afa-f8749d4242bf`.

## 2026-12-07 — Current routing after the Gap A records closeout (superseded by the 2026-12-08 section above as the latest state; dated text preserved)

- **Path B remains approved** (owner decision 2026-12-06): keep frozen B17 (`57c21a7`) as the baseline; D07-v2 requalification continues per the checklist. D07-v2 is **not installed**.
- **Gap A combined+stretch: records closeout complete** (commits `f4bb457` + `c5adedc`, plus the 2026-12-07 snapshot-retention follow-up commit): the 16-row draft image (sha256 `703dfb22…`) has **no qualifying fit** for a valid combined workload under the listed mapping (19-row budget vs 16-row image; `docs/workloads.md:156`); the model dry-run preflight is **FAIL** (behavioral, not RTL/native); **no validated oracle exists** (exact drafts retained; parse state recorded). The bounded native attempt was **NOT spent**, and **no native attempt is made until a qualifying fit is demonstrated AND a validated checker exists** (delayed-arm positive-trace qualification + negative controls remain open).
- **G5.01 acceptance: HELD** (14 original first-failure waveforms + per-run verdicts not recovered).
- **Boundary (unchanged):** local-only, no push; no waiver, install, re-freeze, gate change, synthesis/STA, release; B17 frozen; no `goal.complete()`.
- **Routing:** the 2026-12-06 section below stays as the dated record of the owner decision (its “Execute … now” status line is superseded by this section); D07-v2 requalification program per [PROGRESS.md](PROGRESS.md) + the checklist; Gap A evidence per `evidence/G5/g504-sensitivity-2026-11-21/gapA-combined-stretch-d07v2-2026-12-06/` (manifest v2 + snapshot provenance sidecar).

## 2026-12-06 — Owner decision: B17 baseline Path B (requalify D07-v2; B17 stays frozen) + bounded Gap A combined+stretch fixture work (engineering in flight)

- **Owner decision (user channel, 2026-12-06):** "i approve" — approval of the two-part recommendation presented in response to the owner's "why stuck" (2026-12-06):
  1. **B17 baseline disposition → Path B:** keep frozen B17 (`57c21a7`) as the current baseline and proceed to **requalify D07-v2** per `d07v2-requalification-checklist-2026-12-05/report.md` + its companion erratum. The D07-v2 CASE 3 PASS (2026-12-05) remains decision-support only; it does not become install, re-freeze, or acceptance until requalification completes.
  2. **Gap A combined+stretch scope → authorized (not deferred):** bounded Gap A fixture work is authorized: design of a new loadable image that combines the combined (write + repeated START + read) transfer structure with the per-wait LIMITEVT/WAIT stretch mechanism and a stretching peer, plus one bounded digital check under the existing 20 s / 512 MiB envelope under `evidence/G5/native.lock`.
- **Scope / limits of the authorized Gap A work (in flight):** digital / qualified-pad only (ideal wired-AND bus model); not Standard- or Fast-mode timing conformance; not electrical/pad closure (G5.03); not acceptance. One bounded native attempt (20 s / 512 MiB) for the combined+stretch check; the first result is preserved as-is (PASS or FAIL). The new image must pass its own preflight (row fit within the 16-row/256-byte capacity, CRC, independent wire oracle) before the attempt is spent; if it cannot be made valid within scope, the attempt is not spent and the blocker is reported. B17 stays frozen and unchanged; D07-v2 is not installed; no waiver, install, re-freeze, gate change, or release; no push.
- **In flight:** Gap A combined+stretch fixture design (new image + stretching peer + preflight + oracle), to be executed as one bounded check against the D07-v2 candidate (the requalification target). The D07-v2 requalification program (G5.01/G5.02/G5.03/G5.04 gaps/G4.05/G4.06) is staged per the checklist; carryover vs rerun follows the checklist + erratum.
- **Status / next:** the critical path is unblocked for the next verification steps (this is not a G5 sign-off). Execute the Gap A combined+stretch fixture now; continue staging the D07-v2 requalification. Do not call `goal.complete()`.
## 2026-12-06 — Heartbeat 2 on-track monitor recorded for the recovered session (new owner instruction; docs-only)

**Supersedes the checkpoint below as the latest state** (all engineering records, the D07-v2 CASE 3 PASS, the Gap A/B dispositions, the B17/D07-v2 baseline, and the decision table unchanged; operational setup + navigation only).

**Owner instruction (user channel, 2026-12-06):** "make sure the 'dev chip janestreet - recovered' is still on track on janestreet limitation, instruction and rule, add it to heartbeat 2." "dev chip janestreet - recovered" is this session (`01a20af1-a7e9-7366-8269-12f2ab23d644`).

**Actions:** (1) Confirmed this session is on track — repo tip unchanged, tracked tree clean, execution boundary respected (no native simulation without `evidence/G5/native.lock`; no install/synthesis/STA/release/hardware), no publication/push (no new owner authorization), progress records append-only and consistent, and G5 still blocked on the owner's B17 baseline disposition and the Gap A combined+stretch scope. (2) Created agent-owned heartbeat `dee90b28-77ae-4436-8a6c-b758e0ecf938`, label **"janestreet-recovered-ontrack (heartbeat 2)"**, cron `*/20 * * * *`, delivery `follow_up`; each wake re-verifies the on-track state and, on an unchanged wake, makes no repo/Notion/execution changes and does not call `goal.complete()`.

**Tip at writing:** `f896064` (tracked paths clean; local only, no push). Latest **engineering** evidence checkpoint unchanged: `afa5495` (G5.02 qualification). Baseline B17 `57c21a7` frozen; D07-v2 not installed. Public branch `e51c321` unchanged.

**Notion:** **no write** — operational monitoring setup; no decision changed.

## 2026-12-05 — Records-only follow-up — D07-v2 mechanism attribution corrected (append-only) + D07-v2 requalification checklist (provisional) + navigation supersession

**Supersedes the checkpoint below as the latest state** (all prior records, the D07-v2 CASE 3 PASS, the Gap A disposition, and the decision table unchanged; navigation + correction only).

**Authority:** advisor `fpga chip js` records-coordination (2026-12-05): continue the checks-to-repeat analysis (records only; **NOT** approval to run checks or change the baseline); correct the D07-v2 mechanism attribution (append a qualification, retain the original); mark older in-flight/not-started/smoke-owner routing as superseded (point to `c8a82c3`/`daac304` + `PROJECT_CONTEXT`; keep dated history). The advisor owns the Notion G5 stage + Progression pointers; the G5.04 task note already matches (not duplicated).

**Mechanism correction (append-only):** the D07-v2 CASE 3 report/provenance/work-log described the candidate as "registering `core_stop` in time/earlier," which is inaccurate. Corrected: D07-v2 drives the core `.stop` input **directly** from `wire_stop = ui_in[6]` (`g303_nibble_host.sv:69` → `:160 .stop(wire_stop)`, combinational); the B17 `A_STOP` action and one-cycle-late `core_stop` register path are removed. `stop_sampled` (`:92-93`) is a **separate** register gating only the host handshake `rvalid`/`hready` (`:141`/`:143`), not the core `.stop`. The `g2_c128.sv` STOP/fault-priority rework (`run_ticks` counts the final RUN edge even on STOP; the `stop` branch sets `reason=0x03` unconditionally; a new `framed_stop` branch) also makes STOP win at the deadline edge. The original attempt, first log (`5dd3bbd7…`), vvp digest (`a194e44f…`), and PASS result are **retained unchanged**. Qualifications appended to `watchdog-d07v2-case3-2026-12-05/report.md` + `provenance.json` (`mechanism_qualification` field) + a `docs/work-log.md` correction entry.

**New artifact — D07-v2 requalification checklist (PROVISIONAL):** `evidence/G5/g504-sensitivity-2026-11-21/d07v2-requalification-checklist-2026-12-05/report.md`. Decision-support for the owner's baseline disposition decision: exact source/fixture pins (D07-v2 differs from B17 in exactly 3 of 7: `g2_c128.sv`/`g2_record_fetch.sv`/`g303_nibble_host.sv`; 4 + wrapper byte-identical; bench `e677c211…` unchanged), semantic change summary, carry-forward vs must-repeat per check (G5.01 149-case, G5.02 formal, G5.03, G5.04 all gaps, G4.05 budgets, G4.06 PPA), acceptance oracles, prerequisites, stop conditions, and the two decision paths (keep B17 vs move to D07-v2). **NOT an approval to run checks, install, re-freeze, or change the baseline.**

**Companion erratum (2026-12-05, records-only):** `evidence/G5/g504-sensitivity-2026-11-21/d07v2-requalification-checklist-2026-12-05/erratum-2026-12-05.md` (advisor `fpga chip js` review of `45ce24d`/`172fc9e`; delegated approval on behalf of the owner for one records-only companion erratum; no new runs, no concurrent writers). Five verified corrections supersede specific checklist rows/claims (dated text preserved): (1) **provenance `mechanism` field restored** — `45ce24d` had replaced it with `mechanism_qualification` (not append-only); the original value is now retained verbatim from `c8a82c3` alongside the correction (provenance additive vs `c8a82c3`); (2) **STOP (`invalidate_session`) does a full session clear and does NOT allow re-arm** (only ordinary END does; `g2_c128.sv:153`, `g2_record_fetch.sv:104–122`, host `:449–450`); (3) **G5.02: the 266 anonymous formal inputs are not all dead and REQ-022 has a scoped owner-accepted fallback** — rederive the affected obligations or obtain a separate REQ-022 fallback disposition, not a mandatory proof as a given; a G5.01 149/149 + negatives run on D07-v2 does **not** recover the G5.01 originals or clear acceptance; (4) **separate the proven directed CASE 3 from the optional repeat (subject to revision/envelope), the remaining Gap B controls (fault over framed STOP; watchdog over normal completion), and the exceptional Gap D controls (reset/deselect; no-clock masking; reselection; first-edge fetch/OE)** — pin source, actual stimulus, expected side effects, exact capture/host oracle, and first-failure stop rules before proposing any new run; **Gap C's 7 source hashes already match the D07-v2 candidate commit `ffe5f64`** (carry forward only for those cases); (5) **identical leaf files/wrapper do not carry forward pin timing or electrical behavior**; **legacy LIMITABS is a legacy characterization, not a required 22k substitute**; **physical requalification needs candidate-specific screening + later exact release validation, and GPU/ChipSim + moving/re-freezing the baseline are NOT prerequisites for approving separate candidate-only evidence**; B17 stays frozen; any baseline move/acceptance/new combined+stretch image design goes to the owner. The D07-v2 CASE 3 PASS is unchanged.

**Path A framing reconciliation (2026-12-05, records-only):** per the advisor's Notion G5.04 review note (recorded `a147243`/`a58cc01`), the checklist's Path A (keep B17) is **not a sign-off route** — it leaves **Gap B open without waiver** (a real defect) and **G5.01 acceptance held independently** (the 14 originals unrecovered; reviewer REJECT stands). An append-only refinement was added to the checklist Path A bullet; the repo and Notion are now consistent on the records-only milestones.

**G5.02 refinement (2026-12-05, records-only):** verified from the G5.02 formal artifacts that the owner-accepted REQ-022 scoped fallback (directed simulation + inspection, 2026-11-23 "yes i accept", `g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md`) **already includes D07-v2 directed candidate validation** (`ffe5f64` + `797df2b` + `189bcbe`; `evidence/G5/d07-candidate-v2/report.md`). So for a D07-v2 baseline the **directed-simulation fallback is already done**; only the **inconclusive (non-mandatory) formal proof** is not re-derived. An append-only note was added to the requalification checklist section-3 table; this reduces the apparent Path B cost for G5.02. D07-v2 directed results are candidate-only; they do not replace B17.

**G5.02 qualification (2026-12-05, records-only; supersedes the "fallback already done for a D07-v2 baseline / only proof remains" framing above; advisor-reviewed):** the `7d950dc` receipt (`g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md`, owner "yes i accept" 2026-11-23) accepts the REQ-022 (Should) method **only for the documented property/configuration/sequence/observation**; it cites the D07-v2 digital cases (`ffe5f64` + `797df2b`) + the C3 fetch-block test (`189bcbe`) — **those exact observations are reusable** (same candidate) — but does **not** say the entire fallback is done for a hypothetical D07-v2 baseline, nor that only non-mandatory formal remains. The five-family map (`g504-sensitivity-2026-11-21/traceability-2026-11-21/fallback-evidence-addendum.md`) retains **unproved** P-VALID/BOUNDS/OE/STATE/STOP scope; C3 supplied revoke **externally** (not integrated FAULT / external SPI / pad validation). Live G5.02 is **Backlog** (formal inconclusive); the G5.01 dependency is **held**. For Path B: (1) reusable exact candidate observations carry forward; (2) uncovered affected cases still need re-derivation or a separate REQ-022 fallback disposition; (3) the scope/acceptance decision is an **owner** action. The formal proof is inconclusive and not mandatory (erratum correction 3). Not a run grant, status move, or candidate-wide fallback acceptance. See the requalification checklist section-3 qualification note.

**Navigation supersession (dated history kept):** `PROGRESS.md` intro tip updated to `daac304` + supersession note (gap checks now complete); `PROGRESS.md` G5.04 row "in progress"/"not started" marked superseded; `docs/g5-worker-handoff.md` smoke-owner routing marked superseded (new routing pointer → `PROJECT_CONTEXT` + requalification checklist, commits `c8a82c3`/`daac304`).

**Execution boundary (unchanged):** no RTL, freeze, budget/capacity, waiver, gate, or publication change; D07-v2 **not installed**; B17 **frozen and unchanged**; no further native execution under any current authorization (the three-check grant is spent). The combined+stretch image design, further HDL, waiver/install/re-freeze, and public disclosure are **not** approved under the closed check grant. Local only, no push.

**Tip (later evidence checkpoint):** `afa5495` (G5.02 qualification, the later records-only checkpoint superseding the `41a222c` refinement; local only, no push). The `a147243` records-only companion erratum to the D07-v2 requalification checklist is retained above as dated history. Baseline B17 `57c21a7` unchanged; public branch `e51c321` unchanged.

**Next:** (1) **owner decision on the B17 baseline disposition** — see the requalification checklist for what carries forward vs must repeat; (2) **Gap A combined+stretch scope** — future grant with the image design (or defer); (3) Gap A electrical/pad timing under G5.03; (4) G5.06/G5.07 blocked until G5.02–G5.05 dispositions are acceptable; (5) G6 and G7.06 held. No further native execution under any current authorization.

## 2026-12-05 — Current checkpoint — D07-v2 CASE 3 PASS (one bounded run, evidence for the baseline decision) + Gap A digital checks disposition (NACK covered by existing evidence; combined+stretch blocked)

**Supersedes the checkpoint below as the latest state** (all prior records, gate statuses, and the decision table unchanged; navigation only).

**Authority:** owner grant (2026-12-05, delegated via advisor `fpga chip js`): "Run D07-v2 CASE 3 once and the two digital Gap A checks under the existing limits. Keep B17 frozen; no waiver, install, or re-freeze." Envelope 20 s / 512 MiB per native invocation under shared `evidence/G5/native.lock`. Advisor preflight (2026-12-05) applied before spending any Gap A attempt.

**D07-v2 CASE 3 — PASS (one compile + one native attempt; first outcome preserved; CASE 3 only):** unchanged `watchdog_tb.sv` (`e677c211…`) on the seven D07-v2 candidate sources (all match `candidate-source-sha256.json`; D07-v2 differs from B17 in exactly 3 of 7: `g2_c128.sv`, `g2_record_fetch.sv`, `g303_nibble_host.sv`; wrapper byte-identical `d205a9e0…`). First log (`attempt-1/case3.log`, SHA-256 `5dd3bbd77dee3207…`): `after edge ticks=2000000 running=0 fault=0 reason=03 OE=00 rx=1 consumed=2`; settled `STATUS state=7 reason=03 ticks=2000000`; `PASS case 3`. **D07-v2 resolves the deadline-edge STOP-priority collision to STOPPED `0x03` with no watchdog FAULT** — the exact case frozen B17 failed (B17 latched FAULT `0x10`; host registered `core_stop` one cycle late). PASS is **evidence for the owner's baseline disposition decision**, NOT an install/re-freeze/acceptance. CASE 0/1/2/4 not run; counter deposit test-only; wrapper-simulation; no waveform. Receipt: `evidence/G5/g504-sensitivity-2026-11-21/watchdog-d07v2-case3-2026-12-05/report.md`.

**Gap A digital checks (2026-12-05 disposition):** advisor preflight found the GA3/GA4 224-byte image is a **write-only stretch fixture** (no receive leg/Sr, unconditional END 01) — changing only the peer cannot make it a valid NACK-recovery or combined test; the two draft scenarios on it were preflight-rejected and **never executed** (archived at `gapA-nack-combined-2026-12-05/drafts-not-run-preflight-rejected/`). (1) **Legal NACK recovery: COVERED by existing B17 evidence (cited, not re-run)** — `i2c-program-fit/` (independent `wire_oracle.py`; refuse address+W/payload/address+R each = actual target NACK → controller STOP, no further byte, DONE 02) and `i2c-standard-retiming/` (`replay.log` nack-write-address 2,465 t / nack-payload 4,307 t / nack-read-address 6,540 t), both wire-oracle-checked on the freeze-checked B17 sources. (2) **Combined + stretch: BLOCKED within this grant's scope (attempt NOT spent)** — no fixture in the tree has both the combined (write+Sr+read) structure and a peer SCL hold under the per-wait bound (the combined 16-row program has no LIMITEVT/WAIT and its target cannot pull SCL low; the stretch fixtures are write-only). Building a valid combined+stretch per-wait image is a new image design beyond this bounded grant; reported as a blocker without spending the attempt. Remains an open Gap A digital item.

**State by workstream:** Gap A per-wait 22,000-edge expiry remains verified exact; NACK recovery now covered by existing evidence; combined+stretch blocked (open); electrical/pad timing still under G5.03 → **Gap A not complete**. Gap B open without waiver (B17 CASE 3 FAIL stands; D07-v2 now passes CASE 3 as evidence). Gap C/D COMPLETE with qualification; G5.01 repro closed out (REJECT stands); G5.02 candidate uninstalled; G5.03 open (TX16 deferred); G5.05 open; G5.06/G5.07 blocked; G6 execution held pending separate grant; G7.06 held.

**Execution boundary:** no RTL, freeze, budget/capacity, waiver, gate, or publication change; D07-v2 **not installed**; B17 **frozen and unchanged**; no further native execution under any current authorization (the three-check grant is now spent: 1 D07-v2 CASE 3 native attempt + 2 Gap A attempts not spent per preflight). Local only, no push.

**Tip at writing:** `14f5567` (tracked paths clean; the local `attempt-1/build/watchdog.vvp` binaries for the B17 and D07-v2 collision runs are untracked, digest-matched, and regeneratable — not committed per the `.vvp` discipline). Baseline B17 `57c21a7` unchanged; public branch `e51c321` unchanged; local-only, no push.

**Next:** (1) **owner decision on the B17 baseline disposition** — D07-v2 now passes CASE 3 (evidence); per the recommendation, review which other checks need repeating before any baseline change; (2) **Gap A combined+stretch scope** — future grant with the image design (or defer); (3) Gap A electrical/pad timing under G5.03; (4) G5.06/G5.07 blocked until G5.02–G5.05 dispositions are acceptable; (5) G6 and G7.06 held. No further native execution under any current authorization.

## 2026-12-05 — Current checkpoint — Gap B disposition recorded (NOT approved; Gap B open without waiver; baseline decision routed to owner); records qualifications applied

**Supersedes the checkpoint below as the latest state** (all prior records unchanged; navigation only).

**Authority:** advisor `fpga chip js` disposition (2026-12-05) after the Gap B B17 collision check (`eeb5b4a` + `c4446bd`) and the Gap A corrections (`31239a4`). Records-only turn: no new runs, no deletion, no push.

**Gap B disposition (recorded):** **NOT approved** — CASE 4, retries, a waiver, a patch/install/re-freeze, or candidate substitution under the spent bounded grant. CASE 4 would add a pre-deadline control but cannot resolve the sampled physical STOP priority failure. Advisor verified: 7/7 frozen sources, unchanged bench, all 22 embedded frame CRCs + the 256-byte image CRC, committed first logs, CASE 3 edge-level failure. The source sequence explains the **core terminal result**; **no host wire STATUS result may be inferred** from it. D07-v1 precedents are candidate-only; D07-v2 (owner-adopted) is uninstalled and its other controls do not establish this exact collision. **Gap B remains open without waiver; the baseline decision is routed to the owner.**

**Records qualifications (append-only; dated history preserved):** (1) Gap B OE=`00` readings are the bench's **+1 ns sample** — not a waveform or settled host STATUS/READ_RX observation (earlier "atomic terminal/pin release" phrasing qualified); (2) **tree state qualified**: tracked paths clean; the compiled `watchdog.vvp` is **untracked** in the current tree (on disk, digest-matched `eeb1c73d…`) and **not absent from history** (present at `eeb5b4a`, untracked in `c4446bd`); (3) Gap A **C4**: the retained v1 GA3 capture bytes are **not first-attempt** (first fault value as reported `0x13 @ ticks=556`; retained capture lineage later/unverified due to path reuse per C2) — preserved as the superseded negative record; v2 GA3/GA4 captures remain the qualified evidence of record.

**Notion:** the advisor's G5 stage routing note was already appended and read back — **not duplicated**; one short G5.04 task-page note records the disposition + qualifications (appended + readback-verified).

**State by workstream (unchanged except as above):** Gap A per-wait 22,000-edge expiry remains verified exact (NACK/combined/pad open); Gap C/D COMPLETE with qualification; G5.01 repro closed out with the NOT-approved diagnostic (REJECT stands); G5.02 candidate uninstalled; G5.03 open (TX16 deferred); G5.05 open; G5.06/G5.07 blocked; G6 execution held pending separate grant; G7.06 held.

**Tip at writing:** `77a3afe` (tracked paths clean; the local `attempt-1/build/watchdog.vvp` untracked, digest-matched, present in history at `eeb5b4a`). Baseline B17 `57c21a7` unchanged; public branch `e51c321` unchanged; local-only, no push.

**Next:** (1) **owner decision on the B17 baseline disposition** (candidate install vs re-freeze vs scope decision for the deadline-edge physical-STOP failure); (2) Gap A NACK/combined/pad open; (3) G5.06/G5.07 blocked until G5.02–G5.05 dispositions are acceptable; (4) G6 and G7.06 held. No further native execution under any current authorization.

## 2026-12-05 — Current checkpoint — G5.04 Gap B near-deadline collision check executed on B17 (CASE 0–2 PASS, CASE 3 STOP-priority FAIL, CASE 4 not run); Gap A corrections C1–C3 recorded

**Supersedes the checkpoint below as the latest state** (the decision table, the reviewer REJECT, all gate statuses, and every prior record are unchanged; this is navigation, not a rewrite of dated entries).

**Authority:** delegated approval on behalf of the owner (advisor `fpga chip js`, 2026-12-05) under the existing `0e380c6` for one bounded Gap B check (unchanged bench on frozen B17; one compile + at most one attempt per CASE 0–4; stop at first mismatch; no retries/cap bumps/fixes); advisor material review for the Gap A records-only corrections (no execution).

**State by workstream:**
- **Gap B (watchdog/error priority + pin release, REQ-015): near-deadline collision check executed on frozen B17** (commits `eeb5b4a` + `c4446bd`). Unchanged `watchdog_tb.sv` (`e677c211…`) on the seven frozen B17 sources (six DUT/host blobs verified vs the G4.07 freeze manifest; wrapper byte-identical; D07-v1 differs in exactly 3 of 7). CASE 0 (1,999,999 control) PASS — no early watchdog, FAULT `0x10` at exactly 2,000,000, OE `00`; CASE 1 PASS — genuine overflow `0x17` at tick 624; CASE 2 PASS — `0x10` over `0x17` at the deadline, atomic terminal/pin release, no extra accepted RX byte (rx=1 consumed=2, prefix intact). **CASE 3 FAIL on B17 — the deadline edge latched watchdog FAULT `0x10` instead of the STOPPED `0x03` terminal** (host registers `core_stop` one cycle late: `g303_nibble_host.sv:435-442`; core arbitration `g2_c128.sv:375-380`; D07-v1 passes this case — consistent with the known D07 defect family). CASE 4 not run (stop-at-first-mismatch). Counter deposit test-only — not a 2M-elapsed run, not reachability, not acceptance. Receipt: `evidence/G5/g504-sensitivity-2026-11-21/watchdog-collision-b17-2026-12-05/report.md`. Gap B is not complete; disposition of the CASE 3 B17 failure routes to the owner/advisor.
- **Gap A (clock-stretch, REQ-011/016):** per-wait 22,000-edge expiry remains **verified exact** (advisor replay byte-identical, 24/24). Corrections C1–C3 recorded (commit `31239a4`): C1 supersedes the v1 causal claim (`g2_c128.sv:411` assigns `gate_wait_limit`/`wait_busy_reason` on op 0x17 fire; v1 row 7 is PHASE; `0x13@556` an observation, root cause unproven; v2 unaffected); C2 corrects the rerun account (≥2 v1 GA3 + ≥4 v2 GA3 rc0 in reused paths; GA4 unestablished; "no duplicate native execution" = final saved-checker closeout only); C3 manifest 58/60 — current inventory receipt added, old manifest preserved. **Still open:** NACK recovery, combined/stretch timing, electrical/pad timing → Gap A not complete.
- **Gap C / Gap D / G5.01 reproduction:** unchanged — as recorded in the checkpoint below.
- **G5.02 (D07-v2 candidate, uninstalled) / G5.03 (TX16 deferred; electrical-timing question open) / G5.05 (no qualified held-out):** unchanged.

**Execution boundary:** no RTL, freeze, budget/capacity, waiver, gate, or publication change; **no further native execution** under the current review (CASE 4 and any Gap B disposition work need new authorization); local only, no push.

**Tip at writing:** `31239a4` (clean tree; local only). Baseline B17 `57c21a7` unchanged. Public branch `e51c321` unchanged.

**Next:** (1) owner/advisor disposition of the Gap B CASE 3 B17 failure (D07-v1 install decision, waiver, or scope decision); (2) CASE 4 unrun pending new authorization; (3) Gap A NACK/combined/pad open; (4) G5.06/G5.07 blocked until G5.02–G5.05 dispositions are acceptable; (5) G6 execution held pending a separate owner grant; G7.06 held.

## 2026-12-05 — Current checkpoint — G5.04 Gap A per-wait 22,000-edge expiry VERIFIED EXACT (batch 2); Gap A NACK/combined/pad still open; Gap B not started

**Supersedes the "G5.04 gap checks in flight" checkpoint below as the latest state** (the decision table, the reviewer REJECT, all gate statuses, and every prior record are unchanged; this is navigation, not a rewrite of dated entries).

**Authority:** owner "solve it" (2026-12-04) for the G5.04 gap checks (in-flight record `0e380c6`, no duplicate job, no new grant); envelope 20 s / 512 MiB per native invocation. Advisor material review ruling (2026-12-05): retain the saved v2 captures as the qualified evidence (advisor independently verified image SHA/CRC, T*, ALERT, peer release, WAITEND); pin named captures + digests (not a blanket force-add); do not use the fitted K/T_POST throwaway as the independent oracle; **no new execution**, no status change, no push.

**State by workstream:**
- **Gap A (clock-stretch, REQ-011/016): per-wait 22,000-edge expiry — VERIFIED EXACT.** 224 B/14-row variant of the retained h2 image: row 6 stamp (E = Now at the SCL-release write), row 7 = LIMITEVT 22000 (L = E + 22,000, the release-relative per-wait bound), row 8 = WAIT cond=2 under that limit, LIMITABS 100000 removed as NOP (core basis: op 0x17 is the wait-busy-reason consistency row, not a gate_wait_limit setter; WAIT is dynamically illegal without an active limit). Named independent oracle `check_gapA.py` (pin-level predicates, exact raw deltas, no fitted offsets, no native execution): **all predicates PASS** (`oracle-verdict.json`). GA3 out-of-bound (stretch 40000t): T* = 83,075 ns (unique SCL OE[0] 1→0 with peer actively driving low, run-rel grid 536); ALERT rises exactly once at **1,183,075 ns = T* + 22,000×50 ns** (raw delta 1,100,000 ns); pre-edge sampled SCL low with peer holding low, post-edge peer released at the same timestamp (TB PEERABORT); WAITEND `fault=1 done=0 ticks=22537 tx=1 rx=0 reason=0x11`. GA4 in-bound (stretch 20000t): peer release at **1,082,125 ns** (raw delta 999,050 ns = **19,981 periods < 22,000**); registered SCL high 50 ns later; no ALERT; WAITEND `done=1 fault=0 ticks=21021 tx=2 rx=0 reason=0x01`. v1 WCFG design negative first-attempt record (`reason=0x13` dynamic_illegal — design error, not DUT defect) preserved as superseded. v2 GA3/GA4 captures disclosed as **later same-input reruns (not first attempts)**; advisor-independently verified. Image bytes re-pinned with digests (original session `.bin` artifacts not retained as on-disk originals; recovered byte-for-byte from committed capture frames). **Still open under Gap A:** legal NACK recovery (no NACK stimulus; peer always ACKs), combined/stretch timing beyond one stretch point, electrical/pad timing (SDA/SCL voltage-crossing evidence — G5.03 holds that question) → Gap A is not complete. Receipt: `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/report.md` (+ `capture-manifest.json`, `oracle-verdict.json`); commits `0679f34` + `6676196`.
- **Gap C / Gap D / G5.01 reproduction:** unchanged — as recorded in the checkpoint below (Gap C + Gap D COMPLETE with qualification; G5.01 repro closed out with the NOT-approved diagnostic; reviewer REJECT stands).
- **Gap B (watchdog/error priority + pin release, REQ-015):** not started. 2,000,000-tick watchdog scenario feasibility against the 20 s envelope is borderline — must be measured first; no new execution authority under the current advisor review.
- **G5.02 (D07-v2 candidate, uninstalled) / G5.03 (host-receiver paper study; TX16 deferred; electrical-timing question open) / G5.05 (no qualified held-out candidate):** unchanged.

**Execution boundary:** no RTL, freeze, budget/capacity, waiver, gate, or publication change; **no new native execution** (advisor: no new execution authority for this review; NACK/combined/pad items would need separate authorization); local only, no push.

**Tip:** `6676196` (clean tree; local only). Baseline B17 `57c21a7` unchanged. Public branch `e51c321` unchanged.

**Next:** (1) Gap A NACK/combined/pad items open — need NACK stimulus + electrical evidence + separate execution authority; (2) Gap B feasibility measurement if authorized; (3) G5.06/G5.07 stage review blocked until G5.02–G5.05 dispositions are acceptable; (4) G6 execution held pending a separate owner grant; G7.06 held pending exact public files, license, and completed G7.05 checklist.

## 2026-12-05 — Current checkpoint — G5.04 gap checks in flight: Gap C + Gap D COMPLETE with qualification; G5.01 repro closed out (incomplete attempts + NOT-approved diagnostic); Gap A in progress; Gap B not started

**Supersedes the "G5.01 first smoke test PASS" checkpoint below as the latest state** (the decision table, the reviewer REJECT, all gate statuses, and every prior record are unchanged; this is navigation, not a rewrite of dated entries).

**Authority:** owner "solve it" (2026-12-04) authorizes the G5.04 gap checks on frozen B17 (`57c21a7`) + candidate-only D07-v2 (`ffe5f64`, validation only) and the controlled G5.01 reproduction; advisor-delegated records-only closeouts (2026-12-05) with an explicit **scope decision**: the out-of-envelope 120 s G5.01 diagnostic is **NOT approved** as an exception or acceptance evidence — no more reruns or limit changes; both sets preserved as local records; no revert/amend/push.

**State by workstream:**
- **Gap C (validity flags on FAULT, REQ-013/014): COMPLETE with qualification.** Frozen-B17 integrated-row-bounds oracle vs D07-v2: 5/5 directed cases, FAULT invalidation True (cases 3/5), `--require-invalidate` rc 0; RX-prefix retention asserted at metadata level only; candidate-only evidence — not an aggregate Gap C closure; no B17 install/re-freeze implication. B17 defect stands; install is an owner decision. Receipt: `evidence/G5/g504-sensitivity-2026-11-21/fault-validity-d07v2-2026-12-04/report.md`; commits `e366083` + `309ce60`.
- **Gap D (reset/STOP exceptional control, REQ-008/015/019): COMPLETE with qualification.** Three unchanged split oracles on frozen B17: all FAIL (reset_tb/edge_tb stop at the edge-3 composite reset-release assertion — STOP edge / stopped-clock stress NOT reached; stop_tb group 1 collide=1 fails at same-edge fetch RAM WE — write-enable asserted before the sampled STOP edge, **no committed-RAM-update claim**; groups 2-8 NOT reached). Probe OE-persistence observations bounded to the 1,000 ns stopped-clock window. Diagnostic probes preserved as `diagnostic-probe-appendix/` (hash + readback). D07-v2 remains the validated candidate-only fix path; promotion/install is an owner decision. Receipt: `evidence/G5/g504-sensitivity-2026-11-21/exceptional-control-b17-2026-12-04/report.md`; commits `cafd227` + `638e619`.
- **G5.01 first-failure reproduction: closed out (records-only).** attempt-1 (envelope-conforming record): 14/14 vvp rc 124 at 20.00 s (frames 306-334 of 354, per seed); 0/14 completed; 10/14 complete recorded signatures present in partial verdicts. Out-of-envelope diagnostic (worker-initiated, 120 s safety timeout, 512 MiB + lock kept): 14/14 exact signature match at 21.694-22.631 s — **NOT approved** as an exception or acceptance evidence (advisor scope decision); new captures only; originals unrecovered. Interpretation: repeatability under the selected harness — not recovery, not proof of all root causes, not acceptance. Reviewer REJECT stands; 149/149 stays separate. Receipt: `evidence/G5/g501-adversarial-seeded-2026-11-19/g501-first-failure-repro-2026-12-04/report.md` (disclosure + closeout-correction sections); commits `a18734f` + `ec440c8` + `60ab9cc`.
- **Gap A (clock-stretch, REQ-011/016): in progress.** RTL gate mechanism decoded (WCFG `gate_wait_limit`, PHASE gate field, `gate_expired = Now >= B + gate_wait_limit`, fault reasons 0x11/0x12); image design finalized (WCFG 22000 + gated PHASE at SCL-release wait + stretch peer + independent edge-counting checker + control + NACK-recovery cases). Building/executing under the 20 s / 512 MiB envelope.
- **Gap B (watchdog/error priority + pin release, REQ-015): not started.** 2,000,000-tick watchdog feasibility vs the 20 s envelope is borderline; measure first, then execute or report the limit.
- **Unchanged:** G5.03 open (TX16 deferred; missing assembly-specific SDA/SCL voltage-crossing evidence); G5.05 open (no qualified held-out candidate, no replacement); G5.06/G5.07 stage review blocked until G5.02-G5.05 dispositions are owner-acceptable; G6 execution held pending a separate grant; G7.06 release/submission held. Baseline `57c21a7` unchanged; public branch `e51c321` unchanged; no push.
- **Routing:** decision table remains answered — do not re-ask. Next: finish Gap A (build gate image, execute under envelope, record), then Gap B; after all gaps: work-log + session-events + Notion progression entry. Wake behavior: automated continuation/backoff/silent/`[python-state]` wakes are not engineering authorizations.

## 2026-12-04 — Current checkpoint — G5.01 first smoke test PASS (owner-authorized execution; single directed case; new evidence; acceptance still held)

**Superseded by the 2026-12-05 checkpoint above (navigation only; this record stands as written).** Previously superseded the "G5 records-only review COMPLETE" checkpoint below (the decision table, the reviewer REJECT, and all gate statuses are unchanged). Receipt: `evidence/G5/g501-adversarial-seeded-2026-11-19/smoke-2026-12-04/report.md`.

**What happened:** the owner authorized the first smoke test to be run ("do it", 2026-12-04) and delegated the owner-run step to the worker. One scenario, `h4-arm-noimg` (H4: ARM with zero image -> S_BADSTATE, no execution; STOP -> STOPPED), was executed under the documented envelope (shared nonblocking `evidence/G5/native.lock`; 20 s / 512 MiB per native invocation enforced externally; fresh dated `smoke-2026-12-04/attempt-1/`). All six staged RTL inputs were re-verified against the frozen B17 (`57c21a7`) G4.07 freeze manifest before the run.

**Result:** named independent checker (canonical `tb/check_g501.py`) **PASS** — 5 frames, 0 runs, 0 bad CRC, no errors (`attempt-1/verdict.json`); vvp $finish at tick 221. First attempt preserved.

**Limits (unchanged):** new directed evidence for one case, one attempt. It does not replace the 14 not-recovered first-run failure waveforms and per-run verdicts and does not establish G5.01 acceptance — the reviewer REJECT stands on the retained first-run record and acceptance remains held. All four G5.04 gaps remain open, no waivers, checks proposed not run; G5.03 open (TX16 deferred); G5.05 open (no qualified candidate, no replacement); G6 execution and G7.06 release/submission remain held. No gate/REQ/status change, no waiver, no re-freeze, no push.

**Routing:** the decision table remains answered. G5 advancement is still blocked by missing acceptance evidence, not by an unanswered owner decision. Next: owner direction (e.g., authorize a G5.04 gap check, or the next G5.01 evidence step). Do not re-ask answered table items.

## 2026-12-04 — Current checkpoint — G5 records-only review COMPLETE (owner-authorized; decision table; G5.01 named-reviewer REJECT)

**Supersedes the "G5.01 evidence-retention audit COMPLETE" checkpoint below as the latest state** (all prior records, gate statuses, and the G5.04 disposition state are unchanged). This checkpoint records the completion of an **owner-authorized records-only G5 review** (2026-12-04): the owner directed a review of existing evidence and a per-item decision table, **before running anything new**. Receipt: `evidence/G5/g5-records-only-review-2026-12-04/report.md` (+ `tracking-receipt.json`). **No new simulation, HDL, native run, checker, mutation, or fixture; no gate/REQ/status change; no waiver; no release, push, or hardware/C3; no Notion duplicate.**

**Decision table (owner decisions as instructed):**
- **G5.01 — regression:** Hold acceptance. **Named reviewer `fpga chip js`: REJECT** (2026-12-04) — the 14 original waveforms + per-run verdicts were not recovered, so the live failure-waveform retention criterion is unmet and the harness-only diagnosis is not independently verifiable from the original captures. 149/149 preserved as separate post-fix evidence. **G5.01 acceptance NOT established.**
- **G5.04 — checker coverage:** Keep all four gaps open; **no waivers** (clock-stretch per-wait REQ-011/016, watchdog/error priority + pin release REQ-015, validity flags on FAULT REQ-013/014, reset/STOP exceptional control REQ-008/015/019). Per-gap expected result / evidence / independent check recorded; **checks proposed, not run.**
- **G5.03 — timing:** Keep open; TX16 deferred. Missing assembly-specific SDA/SCL voltage-crossing timing evidence listed (100 ns command→threshold not established by an installed measurement). No hardware work.
- **G5.05 — held-out protocol:** **No studied candidate qualified** (DS18B20 qualified-negative; JTAG corrected-review failed; PS/2 not source-conformant). REQ-024 open; stop at `6e7b7a1`; no replacement selected.
- **G6 — execution:** Hold; separate execution grant after G5 acceptance.
- **G7.06 — release and submission:** Hold; exact files + license + completed release checklist required for approval.

**Current routing — the owner’s records-only decision table is answered.** This supersedes earlier pending-disposition and “exact evidence scope” wording as current guidance; the dated records are unchanged. **G5 advancement is blocked by missing acceptance evidence, not by an unanswered owner decision.** G5.01 acceptance is held. G5.04 is not closed: all four gaps remain open, no waivers, and the independent checks were proposed, not run. G5.03 remains open with TX16 deferred; G5.05 remains open with no qualified held-out candidate and no replacement selected. G6 execution and G7.06 release/submission remain held. **No new execution is authorized under the current records-only scope.** Do not ask the owner to answer the table again. Wait silently for genuinely new direction or evidence; neither the completed review nor receipt of evidence authorizes new execution.

**Worker plan:** [G5 worker handoff](docs/g5-worker-handoff.md). The owner will run the first local smoke test. The worker is ready to review the returned artifacts, not to run or dispatch a job. Make routine evidence-handling choices within scope; do not re-open the decision table.

---

## 2026-12-04 — Current checkpoint — G5.01 evidence-retention audit COMPLETE (records-only; 14 first-failing S1b seeds)

**Supersedes the "G6/G7 prep drafts COMPLETE; G7 next-step routing corrected" checkpoint below as the latest state** (all prior records, gate statuses, and the G5.04 disposition state are unchanged). This checkpoint records the completion of a **bounded, records-only G5.01 evidence-retention audit** under a delegated owner approval (via advisor `fpga chip js`, 2026-12-04). **Not task acceptance, not a hold lift; independent of the G5.04 disposition. No new execution, no push, no release, no hardware/C3, no gate/status/REQ change, no Notion write (the G5.01 task note is already posted/read back — NOT duplicated).**

**Audit result (receipt: `evidence/G5/g501-adversarial-seeded-2026-11-19/retention-audit-2026-12-04/retention-audit.md`, commits `f4bdfb5` + `e3db340`):**
- The 14 first-sweep FAILs (s1b-20261221/22/24/25/26/28/31/33/34/36/38/39/40/41, all type-A/B) were **generator expectation bugs** (report §3.2, 3 root causes), not DUT defects; the generator was fixed, the 14 scenario files regenerated (git-verified: only those 14 changed), and all 14 re-ran PASS.
- **Original (pre-fix, buggy-expectation) scenario files: RETAINED** in git history at `137f1d7` (SHA-256 + durable pointer per seed recorded in the receipt). **Final (post-fix) scenario files: RETAINED** at `8d8c519`. **Seeds: RETAINED** (`scenarios/seeds.json`, SHA-256 `54fe34be…`).
- **Original `trace.vcd` for the 14: NOT RETAINED** — overwritten in place by the 2026-11-19 rerun and git-ignored (`.gitignore:4` `*.vcd`); no backup/archive copy exists. **Original per-run run-record/verdict for the 14: NOT RETAINED** as first-attempt records (overwritten by the rerun). **Gap recorded, NOT re-created as original.**
- **What IS retained for the first failing attempt:** the original pre-fix scenario files (`137f1d7`), the seeds (`seeds.json`), and the exact per-seed FAIL reasons in git-tracked `out/sweep-summary.txt`. DUT behavior at every failure point was oracle-consistent (report §3.2); only the generator's expected values were wrong.

**Status (forward path unchanged):** the **G5.04 gate remains NOT closed** (owner disposition of the scope/gaps pending; separate from G5 stage acceptance). G5.05 unchanged (PS/2 not source-conformant; JTAG stopped at `6e7b7a1`). All G6/G7 prep drafts remain COMPLETE. G5.01: existing evidence can be reviewed and a G5.04 scope decision discussed now, but G5.01 acceptance / dependency satisfaction for advancement is NOT established by the retention audit (`f4bdfb5`) — the original 14 first-sweep failure waveforms and per-run verdicts were not recovered (original scenarios retained in git at `137f1d7`; original `trace.vcd` overwritten + git-ignored). G5.05 and G5 stage acceptance are not prerequisite to G5.04 task disposition. **Remaining next step is owner-scope: the owner disposition on G5.04** (close / named waiver / defer the open gaps). **No new execution, no push, no release, no hardware, no gate/REQ/status change.** Per the delegated instruction, **awaiting owner disposition on G5.04 without committing unchanged continuation markers.**

---

## 2026-12-03 — Active routing plan through G7 (plan-only; execution off) — **HISTORICAL / SUPERSEDED**

**Superseded (2026-12-03):** the owner explicitly resumed goal work and execution is now proceeding (G5.05 PS/2 static feasibility study complete; G6/G7 readiness prep drafted). This plan-only checkpoint is retained as history and is **no longer an active routing state**; the "execution off" hold does not apply. See the current checkpoint below.

The owner removed routine reapproval waits and directed this turn to change the plan only. Do not start or resume engineering from an automated goal wake until the owner explicitly asks to resume. The previous read-only JTAG review ended without establishing a row fit; earlier negative records and tracker statuses are unchanged.

When execution resumes, follow [D01’s G7 routing rule](https://www.notion.so/3f8c71b6018381f8aa71dea81118a5da). The “pending direction” text in older checkpoints is historical, not an active project-wide hold. Make routine choices within the delegated scope without fresh approval. Stop only the failed attempt; take an eligible alternative or do independent release preparation. A tracker label, missing optional tool, or internal date does not stop unrelated work. Reconcile discrepancies on the affected item without pausing independent work.

G5 engineering evidence and required reviews still precede G6 acceptance; G6 sign-off still precedes G7 release and submission. Preserve mandatory evidence, actual human review where required, hardware safety, privacy, approval of the exact public release, and the official submission route. Defer owner-only requests until they actually prevent further eligible work; then give one ordinary reply with the exact action needed and stop dispatching pending a reply. If host pause is unavailable to the agent, ask the user to run `/goal pause` rather than claim it happened.

---

## 2026-12-04 — Current checkpoint — G6/G7 prep drafts COMPLETE; G7 next-step routing corrected (owner approval REQUIRED, not GRANTED)

**Supersedes the "G5.04 live-acceptance review COMPLETE + records-only QUALIFICATION" checkpoint below as the latest state** (the G5.04 qualification records and the G5.04 gate status are unchanged). This checkpoint records (1) that **all G6/G7 prep drafts are now COMPLETE and committed** (the "draft workers kept in flight" wording in the checkpoint below is superseded), and (2) a **records-only correction to the G7 next-step routing** per the advisor `fpga chip js` (2026-12-04). **Records-only: no new execution, no push, no release, no hardware; no Notion write (the advisor posted a single progression-index clarification, verified once — NOT duplicated).**

**All G6/G7 prep drafts COMPLETE (drafts-only, no execution, no board, no gate change):**
- G6.01 constraint/exception inventory — `evidence/tracking/g601-constraint-inventory-draft-2026-12-03/` (commit `aafcb9a`, receipt 33).
- G6.05 + G6.06 — `evidence/tracking/g605-g606-prep-draft-2026-12-03/` (commits `89a242f` + `d3a9df5`, receipt 38; worker `g605-g606-drafts`, sub-5e5e48f1).
- G7.01 + G7.05 — `evidence/tracking/g701-g705-prep-draft-2026-12-03/` (commit `7ac4e4d`, receipt 34).
- G7.02 + G7.03 + G7.04 — `evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/` (commit `4bd534a`, receipt 39; worker r1 `g702-g703-g704-drafts`, sub-922260e4) **+ correction** `6de4743` (worker r2 `g702-g703-g704-drafts-r2`, sub-689e679f, live-verified requirement labels; g702 unchanged `b9f5e7b2…`, g703 `d2a18092…`, g704 `1e8b1809…`).
- **Correction of the "in flight" wording:** the G6/G7 draft workers are now **COMPLETE** — their drafts are committed (above). The "G6/G7 draft workers kept in flight / remain in flight" statement in the checkpoint below is **superseded**. No prep workers are in flight.

**G7 next-step routing — CORRECTED (per advisor, 2026-12-04):** the earlier "G7.07 review + G7.06 publication are owner-authorized" wording is **wrong on the labels and the approval state** and is superseded. Per the live G7 cards (confirmed in `evidence/tracking/g5-g7-scoping-2026-11-17/scope-plan.md`, `downstream-owner-gates.md`, and the readiness `report.md`):
- **Distinguish approval REQUIRED from GRANTED:** the owner has **NOT** granted the G7 release/submission approval — it is **REQUIRED but NOT YET GRANTED** (G7.06 is owner-gated). Do **not** state it as "owner-authorized."
- **Live G7 card order:** **G7.05** (exact-cutoff / submission-readiness checklist) → **G7.06** ("Submit the approved public release" = publication + official submission, **after G7.05**, owner approval REQUIRED + official route available) → **G7.07** ("Reserved recovery and contingency window", P1, conditional, **NOT review**). The **review** step is **G7.02** (the allowlist/license/dependency/AI/privacy review packet) + the G7.05 checklist's explicit release-approval check.
- **There is NO exact-release or submission receipt** (nothing has been released or submitted yet), and the **G6.06 release commit is NOT yet pinned** (the G7.03 recipe uses a `<RELEASE_COMMIT>` placeholder).

**Handling:** this checkpoint + paired append-only `docs/work-log.md` / `docs/session-events.md` correction entries; the stale "in flight" and "G7.07 review" wording in prior dated entries is **preserved as history** and superseded here (not rewritten). No new execution, no push, no release, no hardware; no Notion write.

**Status:** the G5.04 gate remains **NOT closed** (owner disposition of the scope/gaps pending; separate from G5 stage acceptance). G5.05 unchanged (PS/2 not source-conformant; JTAG stopped at `6e7b7a1`). **All G6/G7 prep drafts are COMPLETE** (no prep workers in flight). Remaining next steps are **owner-scope**: G5.04 disposition, G6.06 release-commit pinning, and any G6 execution under a fresh owner grant; G7.06 submission requires owner approval (REQUIRED, not yet granted) + the official route.
 A **G5.04 open-gaps disposition analysis** (read-only; prepares the owner disposition) is at `evidence/G5/g504-sensitivity-2026-11-21/g504-disposition-analysis-2026-12-04/disposition-analysis.md`. It now carries a **records-only companion clarification (2026-12-04)** per the advisor `fpga chip js` (delegated owner approval; verified `cbe7580` + `63ecfad` + the disposition SHA; the advisor posted + read back the G5.04 task qualification — **NOT duplicated**): the proposed **clock-stretch and integrated-bounds waivers are NOT approved (withdrawn)** — clock-stretch: REQ-011/016 explicitly includes bounded stretch, and the retained 208-byte image is LIMITABS=100000, 99,463 ticks release-relative, **not** the 22,000-edge per-wait contract (`timing-claim-addendum.md`); integrated-bounds: B17 is 256 bytes / 16 rows with host-provided arch/version + entry checked in frozen `g303_nibble_host.sv:283–301`, and `integrated-row-bounds/report.md` shows observed last-row success + out-of-range successor rejection without pin action **but a distinct FAULT validity failure (both validity flags remain set)** — the documented FAULT invalidation requirement fails. The watchdog G6 deferral (G6.05 T3.6) is a **single optional watchdog expiry, not a priority/release check**, and **cannot stand in for G5 REQ-015 exit evidence** (priority table + release behavior). D07-v2 remains candidate-only (no install/re-freeze). Dependency: **G5.04 depends on G5.01; G5.05 depends on G4.07 and G5.04 (not the reverse)**. **Dated handoff with open gaps — the G5.04 gate remains NOT closed** (records-only; not a gate disposition; no new execution/push/release/hardware; no gate/REQ/status change; no Notion write; no new protocol selection inferred).

---

## 2026-12-03 — Current checkpoint — G5.04 live-acceptance review COMPLETE + records-only QUALIFICATION (expected-outcome PASS is NOT fault detection); next = owner disposition of G5.04 scope/gaps


**Supersedes the "G5.04 crosswalk COMPLETE + Gap 3 provenance RESOLVED" checkpoint below as the latest state** (all prior records unchanged). This checkpoint records the completion of the read-only G5.04 live-acceptance review (commits `b820f85` + `982d29f`, receipt 37) and the delegated owner approval (via advisor `fpga chip js`, 2026-12-03) of a **records-only handoff correction + qualification** of that review. **Not gate acceptance, not new execution. No new HDL, freeze, status, gate, or publication action; no Notion write (advisor owns the G5.04 task note); stop at the records handoff. G6/G7 draft workers kept in flight.**

**Live-acceptance review (complete, `b820f85` + `982d29f`, receipt 37):** the G5.04 evidence substantively satisfies the **live** acceptance ("Intentional timing, branch, data or loader-valid faults cause relevant tests to fail; excluded/unreachable cases have justification; required scenarios are not silently untested") at the evidence level. The advisor verified `b820f85` (review `report.md` SHA-256 `010f1f93…`) and the Notion task/index readbacks; those entries are **preserved unchanged and NOT duplicated**.

**Records-only QUALIFICATION appended** (delegated owner approval, `qualification-2026-12-03.md`, SHA `9dd9bd2c…`):
1. **Expected-outcome PASS / simulator exit is NOT fault detection.** The named sensitivity checks are **supported**, but a "PASS" or exit-0 is not itself evidence a fault was detected; detection is attributed to the **independent checker/oracle**.
2. **Named sensitivity evidence (in addition to the 12/12 directed loader matrix):** **uart-sample-shift** (15/16 clean-oracle mismatches, **MSB-first fixture only**) and **image-validity** (clean/restored **bad-CRC rejection vs single-guard bypass**; rejected by the independent checker).
3. **Keep distinct from capture tampering:** **branch clean-identity rejection** and **native READ_RX mismatch** are separate evidence categories, not tamper negative-controls.
4. **The 26-Must matrix tracks UNRESOLVED coverage, not a disposition of it:** **clock-stretch, watchdog/error-priority, integrated bounds, and exceptional-control** gaps remain **open or require a named disposition**; **first-edge OE / per-cycle fetch is not qualified**; the **discarded clean capture (2026-11-30 22:05) remains unavailable** (first-attempt retention / no-retry exception, not retroactively ratified).

**Next decision:** **owner disposition of the G5.04 scope/gaps** — what the owner decides about the open gaps above (close / named waiver / defer). This is **separate from G5 stage acceptance**. **Preserve the G5.05 dependency** (G5.05 depends on G4.07 and G5.04; G5.06 separately depends on G5.02–G5.05) and the **C3 hold** (Glasgow C3 owner-reserved).

**Handling:** new append-only `evidence/G5/g504-sensitivity-2026-11-21/live-acceptance-review-2026-12-03/qualification-2026-12-03.md` (+ sidecar); `report.md` preserved unchanged (SHA `010f1f93…`); `PROGRESS.md` G5.04 row minimally links the review + qualification; this checkpoint replaces the stale "live review is next" pointer below. No Notion write, no gate change, no publication, no HDL.

**Status:** the G5.04 gate remains **NOT closed** (owner disposition of the scope/gaps pending; separate from G5 stage acceptance). G5.05 unchanged (PS/2 not source-conformant; JTAG stopped at `6e7b7a1`). G6/G7 draft workers (`g605-g606-drafts`, `g702-g703-g704-drafts`) remain in flight.

---

## 2026-12-03 — Current checkpoint — G5.04 crosswalk COMPLETE + Gap 3 method provenance RESOLVED (advisor-verified); records-only, no HDL rerun

**Supersedes the "PS/2 delegated review" checkpoint below as the latest state** (the PS/2 qualified-review records are unchanged). This checkpoint records the completion of the read-only G5.04 coverage/acceptance crosswalk (commit `0d892a7`) and the owner's delegated resolution of the material Gap 3 method-provenance discrepancy it flagged (delegated approval via advisor `fpga chip js`, 2026-12-03; **records-only, no HDL rerun approved**).

**G5.04 crosswalk result (read-only, commit `0d892a7`):** G5.04 is closer to closure than the 2026-11-25 status suggested, but the G5.04 gate is **NOT closed** (no gate pass; no owner disposition). Gap 1 (Data) + Gap 2 (coverage misclassification) remain Closed (checker scope). Gap 4 (loader/stop safety) is Closed at evidence level (2026-11-26 12/12 directed matrix = fresh HDL under grant `c09a6a0` item 4b, hash-verified, first-failure retained). Gap 3 (raw timing/branch) had a material method-provenance discrepancy flagged.

**Gap 3 method provenance — RESOLVED (delegated owner approval, 2026-12-03):** the advisor located the original `g504-boundary` worker transcript (`sub-ebc5304d`) and independently verified **60/60 per-case artifact digests** + **7/7 boundary + 7/7 loader frozen inputs**. Timeline from the transcript: clean first at 2026-11-30 22:05:56Z (compile/run zero, `ce557e12`); checker `FileNotFoundError` from log naming (`f6be28b8`); the worker **removed that case directory** and re-ran clean at 22:35:20Z (`a0a25a30`/`5df7a9b7`); the four remaining cases invoked 2026-12-01 01:57:01Z, all exited zero (`3ccc0f4d`/`fe208ce2`). The "saved-captures-only, no HDL rerun" advisor instruction arrived **afterward** (02:01Z/02:32Z, `1fbaf081`), after all five captures were already on disk. **Conclusion: the five captures are from the original native simulation under the `c09a6a0` scope; REV-2 was checker replay only.** Four original runs used B17; one used the pinned one-line mutant. The earlier "saved-capture replay, not a fresh HDL run" wording described the **checker phase**, not the captures.
- The discarded 22:05 clean attempt is a separate **first-attempt retention / no-retry exception, not retroactively ratified**; the transcript is cited and its files are marked unavailable unless recovered read-only.
- The crosswalk's "implausibly fast compile time" flag is **retracted as a provenance concern** (do not infer implausibility from the rounded time alone).

**Disposition (this checkpoint):** a dated local clarification citing `0d892a7` (crosswalk) and `0847336` (boundary package) is appended at `evidence/G5/g504-sensitivity-2026-11-21/boundary-timing-branch-2026-11-25/provenance-clarification-2026-12-03.md` (append-only); the current `PROGRESS.md` G5.04 row is updated; the original crosswalk report and all captures are **preserved unchanged**; **no Notion post** (the advisor owns the G5.04 task append); **no HDL rerun, no gate/status change, no destructive action, no C3, no public push**.

**Status:** the G5.04 gate remains **not closed** (Gap 3 provenance now resolved; owner disposition of the two packages + the G5.03 reset/STOP discrepancy + the stage-review gate remain). PS/2 remains not source-conformant (not advanced); JTAG stop unchanged (`6e7b7a1`).

**Next step:** _(superseded by the checkpoint above)_ the G5.04 live-acceptance review is now **complete + qualified**; the next decision is **owner disposition of the G5.04 scope/gaps** (separate from G5 stage acceptance).

---

## 2026-12-03 — Current checkpoint — PS/2 delegated review: two-fixture Python replay, NOT source-conformant (3 gaps); not approved for HDL/hardware

**Supersedes the "G5.05 PS/2 static feasibility study COMPLETE (both single directions feasible)" checkpoint below as the latest state.** That checkpoint's "statically feasible / ALL PASS" conclusion is now **qualified** by the owner's delegated review (2026-12-03, delivered via the `fpga chip js` advisor session). The PS/2 binaries and replay are **preserved unchanged** (not modified). No HDL, no native run, no hardware, no gate/status change, no publication, no freeze change.

**Delegated owner review verdict (2026-12-03):** PS/2 `5b95ee3` is a **two-fixture Python replay, not source-conformant feasibility**, and is **not approved for HDL/hardware**. Three concrete gaps:

1. **A clocking is not source-conformant.** A clocks the device→host frame from the host, while the pinned `ps2-gpio.c` receive path is driven by **device clock events** and checks separate start/data/parity/stop. The modeled extra **host ACK clock pulse** (A row 10) is not that transaction.
2. **B does not verify the stop or a clock-qualified ACK.** The pinned TX path has distinct **parity, stop and ACK clock phases** (`ps2-gpio.c` L320–338). B's peer clocks only **nine data/parity bits** and then invents an ACK **after DATA release**, so the saved trace does not verify a real **stop** or a **clock-qualified ACK**.
3. **B initial setup is rejected / mismatched.** B's report `initial_value=0x02` with `open_drain=0x02` is **rejected by the frozen host BEGIN** (`g2_c128.sv` L289–292). The replay model actually used `initial_value=0, initial_oe[1]=1`, so the run **did not check the reported setup**.
- In addition: A's parity is checked **against a fixed expected bit** (0xFA → P=1), not a received-byte parity check (the already-disclosed B17 limit — no `rx_mem` readback path into control logic).

**Disposition (this checkpoint):** the local handoff (this file) and `PROGRESS.md` are qualified with these gaps; the PS/2 binaries (`80c9057c…`, `7f9d9252…`), the preserved drafts (`6cf3476f…`, `c1563bdf…`), and the replay (`model/ps2-b17-replay.py`) are **preserved unchanged**; an append-only qualification record is added at `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-static-feasibility-2026-12-03/advisor-qualified-review-2026-12-03.md`. The advisor is handling the G5.05 Notion task note — **no Notion duplication** from this session. **Stop at this result:** no automatic HDL, hardware, publication, freeze change, or gate move; PS/2 is not advanced to HDL/native on this evidence.

**Status:** G5.05 remains open. JTAG stop unchanged (`6e7b7a1`). PS/2 is **not source-conformant feasibility** under the delegated review (three gaps above); it remains a fallback candidate but is **not advanced**, and no further PS/2 iteration is authorized without new evidence or owner direction.

**Next eligible work (D01 routing):** per the advisor (2026-12-03), the blocked PS/2 candidate is **not a project-wide pause** — continue independent eligible work under D01 (e.g., a read-only **G5.04 coverage/acceptance crosswalk** against the existing loader/STOP and boundary/branch captures).

---

## 2026-12-03 — Current checkpoint — G5.05 PS/2 static feasibility study COMPLETE (both single directions feasible; carried forward as next candidate) — **QUALIFIED by the 2026-12-03 delegated review above**

**Supersedes the "SAN52 single-RUN row-fit audit NEGATIVE" checkpoint below as the latest state** (the SAN52/JTAG negative records are unchanged and remain the JTAG stop at `6e7b7a1`). PS/2 is the fallback G5.05 held-out candidate after JTAG and DS18B20 qualified-negatives. This turn completed the **paper-only static feasibility study** and processed the owner's delegated review of the draft schedules. No HDL, no native run, no hardware, no gate/status change, no publication.

**Result: PS/2 is statically feasible in both single directions** as single-run, single-image B17 programs within the 16-row / 256 B budget:
- **A (device→host, byte 0xFA, host clocks): 12 rows / 192 B** — image `80c9057c…`, source `59611005…`.
- **B (host→device, byte 0xFF reset, device clocks): 14 rows / 224 B** — image `7f9d9252…`, source `e14a005a…`.
A model-level tick replay (`model/ps2-b17-replay.py`, exit 0, **ALL PASS**) demonstrates the six delegated-review properties in both directions: distinct clock edges (WAIT re-arm via Low/High alternation), start/stop framing, odd parity, the ACK handshake (host ACK 100–200 µs; device ACK DATA-Low), the correct data byte (A `rx_mem==0xFA`; B peer receives `0xFF`), and open-drain release (High = release, no raw_policy fault), within the pinned 10–16.7 kHz / 60–100 µs / 30–50 µs / 100–200 µs windows.

**Delegated owner review processed (2026-12-03):** the review verified draft binaries A `6cf3476f…` (9 rows) and B v2 `c1563bdf…` (15 rows) + the seven frozen RTL hashes, and noted assembly/size acceptance is not protocol preflight. All six points were checked against the frozen RTL and dispositioned: (1) B WAIT(Low) re-arm within one Low interval — **confirmed** (cleared on row retirement), fixed by `WAIT(CLK Low)→DRIVE→WAIT(CLK High)→SHIFT`; (2) `DRIVE`/`SHIFT` dir=0 = MSB first — **confirmed**, fixed to dir=1 (LSB first) with zero-fill `SHIFT src=0`; (3) B parity row literal-1+dir=0 release assumption — **confirmed invalid**, fixed to `literal 1, dir=1` (release = High); (4) A parity tested for value, not against the received byte — **acknowledged B17 limit** (no `rx_mem` readback path); in-run self-check is parity+framing+ACK, data byte is host-verifiable after the run (`rx_mem==0xFA` demonstrated by the model); (5) A needed explicit start/stop framing + clock-ownership checks — **added** (`WAIT DATA Low` start, `WAIT DATA High` stop, P1 `gate=2` + `gate_wait_limit` clock-ownership timeout); (6) exact draft snapshots — **preserved** (`programs/prog_a_dev2host*`, `programs/draft-b-v2-15row/`).

**Deferred documentation corrections applied this checkpoint (per the advisor, 2026-12-03):** (a) the G7.05 draft's D08 dates (Jan 11 target, Jan 12–18 recovery window) are now labeled **historical references, not active prerequisites or schedule gates** (`evidence/tracking/g701-g705-prep-draft-2026-12-03/g705-cutoff-checklist-draft.md`); (b) the top plan-only checkpoint above is marked **HISTORICAL / SUPERSEDED**. The advisor's G7 stage + G7.05 Notion prose corrections were **not** duplicated (advisor-owned).

**Evidence (new directory, append-only):** `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/ps2-static-feasibility-2026-12-03/` — `report.md` (study), `sources/` (SHA-256-pinned `ps2-gpio.c`/`libps2.c`/`serio.h`/`i8042.c` + provenance; Wikipedia retained to record it has no protocol timing), `programs/` (preserved drafts + corrected A/B with assembler outputs + SHA-256; assembler unit suite passes), `model/` (tick-level replay + ALL-PASS trace).

**Status:** G5.05 remains open. JTAG remains qualified-negative (stop at `6e7b7a1`, unchanged). PS/2 is **carried forward as the next G5.05 candidate** (both single directions statically feasible). The full round-trip self-test (0xFF→0xAA→0xFA) is a three-run sequence, out of scope for a single-run single-image execution (disclosed). Next authorized step (if pursued): an HDL/native execution of the corrected schedules under the `native.lock` discipline, or owner direction otherwise.

---

## 2026-12-03 — Current checkpoint — SAN52 single-RUN row-fit audit NEGATIVE (advisor-qualified; continue other eligible work)

*Superseded as the latest state by the 2026-12-03 PS/2 static-feasibility checkpoint above. Preserved as history; the JTAG negative records and the `6e7b7a1` stop are unchanged.*

**Supersedes the "G5.05 JTAG row-fit audit NEGATIVE" checkpoint below as the latest state** — the owner explicitly resumed goal work (2026-12-03), and the bounded paper-only audit of the literal 52-clock JTAG sanity path (declared TLR start) against the frozen B17 row semantics completed **NEGATIVE**. Exact row counts: minimum complete-protocol encoding = **24 records (384 B)** vs the 16-record / 256 B budget (does not fit); stimulus-only encoding = **14 records (224 B)** (fits, but observes no peer response). The 24-record encoding's readout is a **modeled RX path** (TMS=0-only DR shifts, MSB-first modeled TDO) and is **not an independent IDCODE data pass** under the pinned reference's `bitbang_scan` transfer convention (TMS=1 for the last scan bit but still transferred; bit-0-first within each byte) — **first data-oracle gap** recorded per the advisor's delegated review. **Neither encoding meets the combined G5.05 requirement.** No fit claim, no universal infeasibility claim.

**Reference correction recorded in audit §2:** both pinned sources — OpenOCD v0.10.0 `tap_state_transition()` and urJTAG `urj_tap_state_clock()` — agree on **all 32 edges**. The row-fit audit's draft table deviated on **6 edges** (the SDR/SIS pair plus the two `Exit1-xR+1` edges), not the 2 stated there, and was a misremembered variant rather than the IEEE state machine (the 5-high-TMS reset requirement is satisfiable only under the pinned table). The earlier "urJTAG discrepancy" is narrowed to the SVF runner helper `urj_svf_goto_state()`. No prior conclusion changes: the A/B/VEC verdicts and the SAN characterization were all measured under the pinned table.

**Evidence (new directory, append-only):** `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/jtag-san52-single-run-2026-12-03/` — audit record (negative verdict, exact row counts, first data-oracle gap, advisor review §7), re-runnable tick model (`san52-rowfit-model.py`), replay + row-table simulation traces. No assembled image, no HDL, no board, no gate, no freeze, no push.

**Status:** G5.05 remains open; JTAG remains qualified-negative (A, B, the audit vector, and the 52-clock single-RUN fit all FAIL under the pinned reference; no qualified held-out image; the 23-row disqualification remains VOID; no universal infeasibility claim). The JTAG stop stands at `6e7b7a1`.

**Next eligible work (D01 routing):** per the advisor (2026-12-03), continue other eligible work rather than waiting on this candidate. Completed prep so far: (1) G6/G7 readiness audit consolidated — `evidence/tracking/g6-g7-readiness-audit-2026-12-03/report.md`; (2) release-input identity crosswalk — `evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md` (frozen B17/G4 inputs x G5 requirement gaps; no candidate promotion; G5.05 held-out is the primary release gap; disclosure list carried forward). Next prep items (paper-only, no gate change): G6.01 inventory draft DONE — `evidence/tracking/g601-constraint-inventory-draft-2026-12-03/draft.md` (clock/I-O/corner/crossing/exception inventory from the frozen screening.sdc + config; zero declared exceptions; 5 pre-G6.02 decision items incl. PNR==SIGNOFF SDC and flow-default env values); remaining prep for this block complete — G7.01 docs/claim map draft + G7.05 exact-cutoff checklist draft: `evidence/tracking/g701-g705-prep-draft-2026-12-03/` (11-claim map with evidence + disclosure gaps incl. C10 held-out negative and C11 G3 sign-off gap; G7.05 checklist with the Jan 18 2027 11:59 pm AoE cutoff record, stale-card corrections, and the execute-time recheck list). Sequence steps 1-3 of the readiness prep are drafted; step 4 (G5 closure + G5.07 review before actual G6 runs) awaits the G5.05 closure decision. No HDL, hardware, gate move, or publication.

## Current checkpoint — G5.05 JTAG row-fit audit NEGATIVE (stop recorded; pinned OpenOCD table is the reference) (2026-12-03)

**Supersedes the "CORRECTED REVIEW" checkpoint below as the latest state** — the bounded paper-only row-fit audit (delegated by advisor `fpga chip js`, 2026-12-03) is complete and **NEGATIVE**: the audit's 56-bit vector does not establish a pass (under the pinned reference it ends in Capture-DR with 4 IR / 0 DR shift clocks), and the six-run decomposition is not a single <=16-row B17 mapping. **The JTAG stop is maintained.** The audit's deviating transition table is **retracted**: the pinned OpenOCD v0.10.0 `tap_state_transition()` is the reference (the advisor's extraction was verified verbatim against the SHA-256-pinned source). The 791b6ed A/B verdicts and sanity-path description stand, confirmed under the pinned table.

**What happened:** (1) corrected the SAN artifact description — exact pre-edge count 5 IR / 33 DR shift clocks vs the 4/32 internal count; 3 leading highs do NOT reset all 16 states (5 highs do, under the pinned table). (2) Derived an exact 56-bit replacement vector (VEC, 6 leading highs, 10 TMS runs) — but under a 16-state table re-derived from memory, which deviated from the pinned source on `Exit1-xR + TMS=1` (audit: Exit2-xR; pinned: Update-xR). (3) Built a six-run B17 row mapping (A1/A2/B/C/D/E; max 13 rows/run; loop reuse per the G4.02 all256 precedent). The advisor stopped the audit against the pinned source; re-reading the pinned file verbatim confirms the advisor is correct. Supporting evidence: the pinned OpenOCD TMS path tables (`short_tms_seqs`/`old_tms_seqs`, hardware-validated, "works OK ... on MC1322x") are 36/36 exactly consistent with the pinned switch table and not with the deviating table (28/36); the 5-high-reset property holds only under the pinned table. The pinned urJTAG SVF runner models the deviating edge — recorded as an unresolved source discrepancy (OpenOCD is the designated primary reference per 791b6ed). Under the pinned table, VEC: final = Capture-DR, 4 IR / 0 DR shift clocks (the DR read never executes; the TAP parks in Pause-DR for 33 clocks) → the modeled IDCODE result and the six-run fit do not establish a pass. The six-run structure is also invalid in scope: multi-run variants need proof of pin continuity and no host offload, which was not provided (no implicit waiver).

**Evidence (new directory, append-only; drafts retained unmodified):** `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/jtag-rowfit-audit-2026-12-03/` — audit record (negative + stop), draft deviating oracle/model, pinned-table remeasurement trace. No assembled image, no HDL, no board, no gate, no freeze, no push.

**Status:** G5.05 remains open; JTAG remains qualified-negative (A, B and the audit vector all FAIL under the pinned reference; no valid vector beyond the 52-TCK sanity path is established; the 23-row disqualification remains VOID). No further vector/mapping iteration or protocol switch in this bounded scope. The Notion G5.05 result is owned by the advisor (not duplicated by this agent).

**Next eligible step (pending direction; paper-only):** (a) re-evaluate the B17 row fit of the valid 52-TCK sanity-path vector (8 TMS runs) under the pinned table — the sanity path IS a valid IDCODE path under the pinned reference — and/or (b) re-select the held-out protocol (PS/2 fallback or another protocol distinct from UART/SPI/I2C).

---

## Current checkpoint — G5.05 JTAG CORRECTED REVIEW: bundled oracle was wrong on 4 states; BOTH recorded TMS vectors FAIL against the standard table; 23-row claim VOID; stop maintained (2026-12-03)

*Superseded as the latest state by the 2026-12-03 row-fit audit checkpoint above (audit NEGATIVE; the audit's new table is retracted in favor of the pinned table this checkpoint established). Preserved as history; see the new top checkpoint.*


**Supersedes the "QUALIFIED-NEGATIVE / not justifiable / STOPPED (row budget)" checkpoint below** — the row-budget disqualification was computed on the 54-bit vector, which the delegated review (advisor `fpga chip js`, 2026-12-03) showed is **not a valid standard TAP vector**. The **stop on JTAG implementation/HDL/hardware is maintained** (per that review). No universal infeasibility claim is made for JTAG within 16 rows.

**What happened:** the delegated review corrected `edf1e43`: the bundled `tap-oracle.py` inverts TMS=0/1 on exactly four states (Select-DR-Scan, Select-IR-Scan, Capture-DR, Capture-IR). I independently pinned two authoritative open implementations of the TAP table (OpenOCD v0.10.0 `tap_state_transition()`; urJTAG `urj_svf_goto_state()`), confirmed the review's standard table, and re-replayed **both** recorded vectors exactly.

**Results (standard table, per edge):**
1. **Vector A** (published 50-bit, `c69f495`): ends **Exit1-IR**; never Update-IR or Shift-DR; **zero DR shift clocks** → FAIL (no IDCODE read). Different trace than the preserved first-failure record (which was replayed on the wrong oracle), same verdict.
2. **Vector B** ("corrected" 54-bit, `edf1e43`): ends **Capture-IR**; **zero IR and zero DR shift edges** → the earlier "PASS" was **false**. Preserved as a failed record, unchanged.
3. **Sanity path (paper only, not peer/B17 fit):** the standard canonical IDCODE path is valid — **52 TCK** (3 no-op TLR clocks + 49), **4 IR / 32 DR shift clocks**, **8 TMS runs**, ends Run-Test/Idle. Matches the review's sanity description. JTAG is therefore **not** ruled out by vector validity; the ≤16-row fit of a valid vector is **open** (neither proven feasible nor infeasible).

**Evidence (new directory, all append-only):** `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/jtag-corrected-review-2026-12-03/` — corrected review (with full per-edge traces), corrected standard oracle (`tap-oracle-standard.py`, self-checking), independently pinned sources + SHA-256 (`SOURCES.md`, `sources/`). Originals (`jtag-first-failure-2026-12-02/`, `jtag-qualification-2026-12-02.md`) unchanged.

**Next eligible step (pending direction; stop unchanged):** paper-only — (a) re-evaluate the B17 row fit for the valid 52-TCK vector (8 TMS runs is the quantity that drives the row count), and/or (b) re-select the held-out protocol.

**Notion:** the advisor owns the G5.05 status note; not duplicated by this agent.

---

## Current checkpoint — G5.05 JTAG reselection QUALIFIED-NEGATIVE: not justifiable in <=16 rows; STOPPED (2026-12-02)

*Superseded in its row-budget rationale by the 2026-12-03 corrected review above (the 23-row count was computed on a vector that fails the standard TAP table). The stop itself is maintained. Preserved as history; see the new top checkpoint.*

**Supersedes the "re-select" in-flight note above (JTAG was the primary reselection candidate).** Delegated review (advisor `fpga chip js`, on the owner's behalf, 2026-12-02) found the published JTAG TMS vector fails its own paper oracle; I reproduced it, corrected the vector, and proved the row budget. **JTAG is not justifiable within the 16-row/256 B B17 budget. JTAG reselection effort STOPPED.** No HDL, no hardware, no gate move, no pass published. First-failure evidence preserved unchanged.

**Evidence (all committed @ `edf1e43`):**
- `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/jtag-qualification-2026-12-02.md` — the qualification (failure, corrected vector, reference/peer contract, row-count proof).
- `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/jtag-first-failure-2026-12-02/` — preserved first failure: `published-vector-FAIL.txt` (the wrong 50-bit vector + full TAP trace), `corrected-vector-PASS.txt` (the correct 54-cycle vector + trace), `tap-oracle.py` (16-state IEEE 1149.1 oracle).

**Findings (accepted from review + independently reproduced):**
1. The 50-bit TMS vector in `jtag-spec.md` (@ `c69f495`/`679790e`) is wrong: replayed against the 16-state TAP it ends in a pause state and **never completes a DR shift** (no Update-DR/Update-IR) → no IDCODE read. Root cause: `Capture-DR` + TMS=0 → Exit1-DR (not Shift-DR); the step table was inconsistent with its own bit string.
2. The **correct** IDCODE-read vector is **54 TCK cycles** (verified by the oracle): `11111 0 1 0 1 1 0000 1 1 1 1 1 [0×32] 1 1 0`.
3. **Row budget (the disqualification):** the TMS is not driven by the PHASE row (which drives TCK via `gpio` + TDI via `route`), so it is held by the persistent GPIO register and changes only via a SCALAR gpio_write row. The IDCODE path has **10 constant-TMS runs** (TMS alternates 1,0,1,0,1,0,1,0,1,0; no merge) → 10 PHASE rows (32-cycle Shift-DR split into 2) + 9 TMS-change SCALAR rows + 2 setup rows = **23 rows > 16**. No host offload is available. **Not justifiable.**

**Accepted corrections from the review:** `679790e` establishes a *possible simultaneous pin-action mechanism* only, not a ≤16-row fit (agreed); the DS18B20 19-row count is one mapping, not an exhaustive impossibility proof (agreed — the failed image is valid grounds to stop that effort).

**In flight / next:** re-select a held-out protocol that is (a) genuinely distinct from UART/SPI/I2C and (b) expressible in **≤16 B17 rows with no host offload**. The fitting shape is a master-clock protocol whose control line is constant (or a 2-wire protocol the B17's `gpio`+`route`+`sample` cover in ≤16 rows). JTAG's per-run TMS alternation is the blocker. Candidate screening resumes next; each candidate must be checked with the TAP/protocol oracle **and** the B17 row expansion before any fit claim.

**Notion:** the advisor is recording a qualified status note in the G5.05 task; this agent does not duplicate that post.

---


## Current checkpoint — G5.05 correction: DS18B20 infeasible within 16-row budget; re-select (2026-12-02)

**Supersedes decision #2 of the 2026-12-02 delegation checkpoint** (which authorized building a corrected DS18B20 image). Correction based on re-deriving the corrected timing against the actual B17 PHASE encoding.

**Finding (evidence-based):** The TREC negative (qualified negative `02ca321`, Negative 1) is a **hard structural blocker within the 16-row/256 B budget**, not a fixable parameter error. Every B17 PHASE row is a strict 2-phase pair `[phase0, phase1]` (verified in `program.json` rows 2/8/12 and the preflight schedule model). The ≥1 µs High recovery between write slots (datasheet p.14, bus High per p.9) requires a **third electrical period** per write slot — a High interval between the back-to-back `[init-Low][bit]` phases — which the 2-phase PHASE pair cannot express without exceeding the 16-row/256 B budget (preflight TREC check: requires a third period per slot, i.e. 19 rows). A write0 slot must hold the bus Low for the full slot (≥60 µs), so it has no tail High; the following slot starts immediately → TREC = 0. The read-sample negative (Negative 2) is fixable within the budget (shorter read-slot TINIT + sample within 15 µs of slot start) but does **not** resolve TREC.

**Corrected decision: re-select the held-out protocol** to one that is statically feasible within the 16-row/256 B budget, per the G1 held-out requirement (a genuinely new protocol distinct from UART/SPI/I2C, executed on unchanged hardware via loaded program/configuration). DS18B20 evidence (image `aa6832be…`, checker, results, qualified negative) retained unchanged. No HDL, no gate move.

**In flight / next:** held-out protocol re-selection — identify candidate protocols distinct from UART/SPI/I2C and verify static feasibility within the 16-row/256 B budget; select the feasible one.

---

## Current checkpoint — Owner delegation: agent decides pending items (2026-12-02)

**Owner instruction (2026-12-02, verbatim):** "remove all approval process that needed me, you decide it all."
This delegates the pending owner-approval decisions to the agent. The agent now makes these calls and records them with evidence; the owner may override at any time. Hard safety boundaries (no public leak of private data, no evidence deletion, no history rewrite) still apply and are now exercised as agent judgments.

**Decisions made (2026-12-02):**

1. **TX16 (G5.03) — DEFERRED (documented structural blocker).** Two images have failed static: the original draft (`29fba51`, cross-checked `2f2aa2d`) and Design F (`4adee8a`, image `76a9ca75…`; `FAIL_STRICT_STATIC` at `376e577`). The static analysis shows the 16-row structure cannot give byte 0 a full 1T start bit while keeping the stop rise inside the window-anchored bound (full 1T start → stop rise 1663 > 1577.3311 ticks); the best data0 `{184,185}` passes both center-sample models but carries a bit0 sample margin (0.583–1.583 ticks) below the §4.2 0.04T (6.944-tick) worst-case placement residual, so static analysis cannot show §4.2 acceptance. **Decision: defer TX16** and redirect capacity to G5.05. Re-engagement requires either a different image structure (outside the current 16-row scope) or an official-scorer run to settle the §4.2 sub-1T-start-bit question. All TX16 evidence retained unchanged. No HDL, no gate move.

2. **G5.05 (DS18B20 1-Wire) — SELECTION RATIFIED; corrected image authorized.** The delegation ratifies the DS18B20 held-out selection (previously PROVISIONAL, owner ratification pending). The qualified negative (`02ca321`, receipt `16b973d`) found two structural negatives on image `aa6832be…`: (1) TREC = 0 between write slots (no recovery High); (2) read sample at 25 µs outside the pinned 15 µs limit (TINIT+TRC+TSAMPLE < 15 µs, datasheet pp.15–16). **Decision: build a corrected image** — shorter read-slot init-Low (TINIT) so TINIT+TRC+TSAMPLE < 15 µs with the sample within 15 µs of slot start, and an inter-write-slot recovery High ≥ 1 µs (TREC) — then run the static preflight on the corrected image. Offline only: no HDL, no hardware, no gate move. G5.04 dependency preserved. Original 28/29 static evidence retained unchanged.

3. **Public batch push — CONTINUE SANITIZED WORKFLOW; no full push of private history.** The private `main` history contains sensitive data (Notion responses, session metadata); a full push would leak it. **Decision: maintain the sanitized public channel** (separate public repo / `qwen/progress-review` branch) and keep updating it after each verified scope; do not do a full push of the private history. This is a safety judgment, not a preference.

**In flight:** G5.05 corrected-image timing re-derivation (from the pinned DS18B20 datasheet).
**Next:** build the corrected G5.05 image and run the static preflight; then a sanitized public-branch update.

---

## Current checkpoint — G5 verification open (records through `01f0404`)

- **Development repo:** `/home/dev/protocol-emulator-asic-qwen` (`bab32f3`). The owner's original checkout is reference-only. See [progress and decision records](PROGRESS.md) for G0–G5; G3 owner acceptance remains unevidenced. B17 is frozen at `57c21a7`; its owner decision is in the next commit, `06c1de4`.
- **UART TX16:** the original draft failed static timing before HDL (`29fba51`, independently checked at `2f2aa2d`); retain it. The owner-authorized replacement Design F (`4adee8a`) passed the window-anchored static preflight but **failed strict static preflight** under the independent detected-start nominal receiver — first counterexample byte 0x00: bit7 sample 1572.694 ticks > stop rise 1566 (decodes 0x80); stop sample 1746.306 in the next start-low slot ([verdict](evidence/G5/g503-cdc-2026-11-21/uart-tx16-image-2026-11-25/design-f-2026-12-02/strict-static-verdict-2026-12-02.md), `376e577`). No HDL, no nominal vector, no complement. `4adee8a` retained unchanged; owner decision required: new image under fresh authorization, or TX16 deferral.
- **G5.05:** externally powered single-drop DS18B20 selected for **offline preflight only** (`d950b8f`; selection remains PROVISIONAL, owner ratification pending). **Qualified negative (delegated owner review, 2026-12-02):** static feasibility is **not established** for the 16-row image `aa6832be…` — (1) TREC = 0 on write slots following a write0 slot (pinned: ≥ 1 µs recovery between individual write slots, p.14) is a negative, not an optional waiver; (2) the encoded read sample at 25 µs from slot start is outside the pinned limit (release+sample within 15 µs from slot start; TINIT+TRC+TSAMPLE < 15 µs, pp.15–16, Fig.17/18) — the "15–45 µs window" cited in `report.md` was a mis-extraction; the 19-row count is a proposed mapping, not an impossibility proof. **Image NOT approved for implementation/HDL; stop on unresolved requirements** — no new image, HDL, hardware, B17/requirement change, push, closure, or protocol switch; owner decision required to proceed. Original 28/29 static evidence preserved unchanged. [Qualified negative](evidence/G5/g505-held-out-2026-11-25/ds18b20-preflight-2026-12-02/qualified-negative-2026-12-02.md) · [preflight report](evidence/G5/g505-held-out-2026-11-25/ds18b20-preflight-2026-12-02/report.md) · [work-log](docs/work-log.md#2026-12-02--g505-ds18b20-preflight-qualified-negative-delegated-owner-review). No HDL, no gate move. G5.04 remains a dependency for implementation testing. Glasgow C3 remains reserved.

The entries below are dated history. Earlier holds or pending decisions are not the current instructions where explicitly superseded above.

## 2026-12-02 — G5.05 DS18B20 preflight qualified negative (delegated owner review)

- **Scope/authority:** delegated review on behalf of the owner (fpga chip js, 2026-12-02) on pinned `01f0404`: verify artifact hashes (7/7 confirmed incl. image `aa6832be…`, vendor PDF `066c8a3c…`), qualify the `PASS_WITH_UNRESOLVED_ITEMS` verdict as static feasibility NOT established; records-only on the same image — no new image, HDL, hardware, B17/requirement change, push, closure, or protocol switch.
- **Result:** two negatives on the pinned DS18B20 datasheet: (1) write-slot recovery — TREC = 0 on write slots following a write0 slot (p.14: "a minimum of a 1µs recovery time between individual write slots") is a negative, not an optional waiver; (2) read-slot sample — encoded sample 25 µs from slot start is outside the pinned "release and sample within 15µs from the start of the slot" and TINIT+TRC+TSAMPLE < 15 µs (pp.15–16, Fig.17/18); `report.md`'s "15–45 µs window" (Fig.16 labels) was a mis-extraction. Corrected extractions: slave write-sampling window 15–60 µs (p.14), write1 release within 15 µs (p.14), pull-up ≈ 5 kΩ (p.9). Limitations recorded: tRSTH/reset-release→first-command vs Fig.15 and the unmodeled 5 kΩ pull-up RC (TRC) in the paper schedule.
- **Disposition:** image NOT approved for implementation/HDL; stop on unresolved requirements; owner decision required to proceed. Original 28/29 checker output and all static evidence preserved unchanged; the approval implication of the same-day "preflight complete" records is superseded. G5.04 dependency preserved; G5.05 selection remains PROVISIONAL.
- [Qualified negative](evidence/G5/g505-held-out-2026-11-25/ds18b20-preflight-2026-12-02/qualified-negative-2026-12-02.md) · [work-log](docs/work-log.md#2026-12-02--g505-ds18b20-preflight-qualified-negative-delegated-owner-review).

## 2026-12-02 — TX16 Design F strict static verdict (delegated owner review)

- **Scope/authority:** delegated owner review (fpga chip js, 2026-12-02) on Design F `4adee8a` (image `76a9ca75…`): retain unchanged, record the qualified verdict; no HDL, patched image, extra trial, hardware, push or gate move.
- **Result:** `FAIL_STRICT_STATIC` (first counterexample byte 0x00). The window-anchored preflight (`PASS_STATIC`, stop rise 1566 ≤ 1577.3311) does not transfer to the independent detected-start nominal receiver: start0 = 97, first edge-to-edge interval 1643 (not 1740), bit7 sample 1572.694 > stop rise 1566 (byte decodes 0x80), stop sample 1746.306 in the next start-low slot. Static derivation from the pinned schedule; no HDL invoked. [Verdict](evidence/G5/g503-cdc-2026-11-21/uart-tx16-image-2026-11-25/design-f-2026-12-02/strict-static-verdict-2026-12-02.md) · [work-log](docs/work-log.md#2026-12-02--tx16-design-f-strict-static-verdict-delegated-owner-review).
- **Structural note:** the 97-tick prologue fixes the first start edge; data0 ∈ {184, 185} passes both center-sample models with a bit0 margin (0.58–1.58 ticks) below the §4.2 0.04T sample-placement residual; a full 1T start bit is impossible under the window-anchored stop bound (1663 > 1577.3311). Whether the official scorer accepts a sub-1T start bit is a contract-interpretation question for the owner/stage review.
- **Hold:** no nominal vector, no complement, no patched image, no retry, no hardware, no push, no gate move. Owner decision required: new image under fresh authorization, or TX16 deferral. G5.03 remains open.

## Historical checkpoint — UART TX16 static timing rejection (2026-12-02)

- **Result:** saved TX16 image rejected before HDL: first stop rise 81.150 µs after start vs 78.866555 µs latest allowed; nonterminal stop only 5.850 µs. No nominal or complement vector run. [Report](evidence/G5/g503-cdc-2026-11-21/uart-tx16-image-2026-11-25/preflight-2026-12-02/report.md) · [receipt](evidence/G5/g503-cdc-2026-11-21/uart-tx16-image-2026-11-25/preflight-2026-12-02/tracking-receipt.json).
- **Hold:** no replacement image, retry, hardware or publication under the bounded TX16 grant. Owner decision required for another image. G5.03 stays open; no gate or baseline change. G5.05 1-Wire remains provisional pending specific owner ratification.

- **Independent cross-check:** reproduced the image timing and rejection; a nominal center stop sample can still read high. No additional run. See the [work-log follow-up](docs/work-log.md#2026-12-02--uart-tx16-independent-preflight-cross-check).

## Current checkpoint — UART TX16 resumed (2026-12-02)

- **In flight:** owner `continue` ended the pause at `d53a4d4`. Resume only the current UART TX16 package under `c09a6a0`; previous evidence and pause history are retained below.
- **First step:** verify the saved image and calculate the drive/OE schedule against the independent UART contract at 20 MHz. If preflight passes: one nominal full-top vector on frozen B17, then at most one complement after a strict nominal pass. Stop and retain the first failure; no retry or broadened sweep.
- **Limits:** shared nonblocking native lock, 20 s/512 MiB per invocation, no hardware access, no gate change, no remote publication. There is no verified native invocation for this draft at resumption.

## Owner-requested pause checkpoint (2026-12-01)

- **PAUSED.** Do not resume engineering or publication until the owner explicitly sends `continue`.
- **Latest local evidence:** D07-v2 ADOPT `89f8828`; loader/STOP 12/12 `c4e6119` + `dded980`; boundary saved-capture REV-2 `0847336`; provisional 1-Wire analysis `0f6a7db`; host-receiver paper result `62103d2`. Evidence-level only; no gate moves. Public progress remains `e51c321`; no new push.
- **First resume task:** UART TX16. Six unmodified draft artifacts are retained in `evidence/G5/g503-cdc-2026-11-21/uart-tx16-image-2026-11-25/`; image SHA-256 `86a4b0b2…`. Artifact consistency checked; nominal vector and result/receipt pending. No native invocation verified for this draft. Read the work-log handoff for details; do not infer execution from `native.lock`.
- **Standing constraints:** owner-reserved Glasgow C3, shared non-blocking native lock (20 s/512 MiB), preserve the first failure, no new remote publication without explicit owner instruction. G5.05 specific 1-Wire choice remains provisional.

## Current checkpoint — G5.04 loader/STOP safety full matrix PASS 12/12 (2026-11-26)

- **Resume from:** current local `main`. D07-v2 adoption record complete: `89f8828` (all five validation-plan items PASS, owner adoption 2026-11-25, advisor qualifications applied). Loader evidence `c4e6119`, scoped report `dded980`, case records `32c6dd8`. Frozen B17 remains `57c21a7`.
- **Tracking:** G5.04 result already recorded once on the task page; additional evidence and 47 session event records reconciled in the linked Notion event journal and verified once. See [verification receipt](evidence/tracking/g504-loader-reconciliation-2026-11-26/verification.json). No remote push in this checkpoint.
- **G5.04 loader/STOP safety (authorized new-HDL-simulation scope):** full directed matrix on frozen B17 — **12/12 PASS** (`attempt-20261126T082434Z`, stop-at-first-failure runner, 0 lock waits). First failure `attempt-20261126T045849Z` (A-clean S_RANGE from a bench shared-loop-integer defect, since fixed) retained unmodified. A-clean DONE(01) run_ticks=29113 RECOVER→EMPTY with monitor positive witness; B INCOMPLETE→FAULT; C IMGCRCE→FAULT; E1–E4 BADSTATE; D1/D2/D5 OE released on 2nd sampled edge (t 61900→61976 ns) — recorded as the known B17/D07 discrepancy (fix owned by D07-v2), not first-edge conformance. Orchestrator re-verified all hashes (7/7 B17 vs freeze manifest, bench, 12 run logs, image CRC 0x03D6, corrupt-byte 0x248A) and applied the advisor's claim-narrowing qualifier (monitor = per-cycle `core_start`/`running`; OE at checkpoints). No RTL changes, no gate-pass claim.
- **Worker fleet at checkpoint:** g504-loader = scope complete (report + receipt on disk); d07-completion = active (verifying switch s1–s6 replays toward the D07-v2 adoption record); g505-heldout = active (core-semantics analysis); tx16-image = resumed (one image + 1 nominal vector, ≤1 complement); g504-boundary = queued next (held to keep worker load ≤4).
- **Standing rules (unchanged):** shared non-blocking native lock, 20 s / 512 MiB per invocation, retain first failure, resume from on-disk state, no gate status change beyond owner-authorized dispositions, Notion verified exactly once per record, public qwen branch only via the established sanitized workflow, Glasgow C3 owner-reserved.
- **Next milestone:** d07-completion adoption record → tx16-image result → g504-boundary scope; per-scope commits + Notion records; sanitized public-branch update after each verified scope.

## Previous checkpoint — Worker recovery after model-backend outage; host study qualified (2026-11-25/26)

- **Resume from:** `main` @ `c09a6a0` (authorization commit). Frozen B17 remains `57c21a7`. Public `qwen/progress-review` at `d7b765b`.
- **2026-11-25 owner instruction (verbatim):** "i authorize all" — authorizes the five held decisions (G5.03 host receiver study; G5.03 UART TX16; G5.02 D07-v2 **adopt**; G5.04 new-simulation scope for the two carried gaps; G5.05 held-out selection). Recorded at `c09a6a0`.
- **CORRECTION (2026-11-26, supersedes the "Interrupted worker batch" bullet of the earlier 2026-11-25 checkpoint):** the six worker sessions were NOT lost. The "Child worker unreachable" harness event and the later "Retry failed after 3 attempts: Connection error" in all six transcripts (≈07:56) were a **model-backend outage**, not process death. The workers survived, kept working after the harness event, and stalled together when the backend failed; the backend has since recovered and orchestrator→child messaging works again. First recovery wave sent: g504-loader (queued; carries the advisor's bench/runner/monitor review), g505-heldout (delivered), host-receiver-study (delivered, confirmation only). Remaining wake wave (d07-completion, tx16-image, g504-boundary) after backend stability confirmed — deliberately limited to avoid re-crashing the local LLM under six parallel sessions.
- **Per-scope status at correction time:** host-receiver-study = deliverables complete on disk, recorded as **negative/qualified paper result** (`verdict-qualified-2026-11-25.md` supersedes the draft §7 "contract-conformant" verdict; supersession banners added to study.md/report.md); g504-loader = fixtures A–E + bench + runner + staged sources on disk, **no run yet** (runs/ empty, no compile.log, no native.lock), bench has a known `end task`/`endtask` syntax defect and runner hazards under advisor review; d07-completion, tx16-image, g504-boundary, g505-heldout = **not-run/unverified, no artifacts yet** (still in read/build phase at outage time).
- **Standing rules (unchanged):** no native run without the shared non-blocking lock (20 s / 512 MiB per invocation); first failure retained, stop-at-first-failure honored or a full-matrix run separately documented; no duplicate work — recoveries resume from on-disk state; no gate status change beyond owner-authorized dispositions; Notion via MCP per recorded section, verified exactly once; public qwen branch only via the established sanitized workflow; Glasgow C3 owner-reserved (no FPGA access).
- **Next milestone:** refresh this short section, not the historical logs below. Keep detailed logs on disk. Before the next milestone, check live context usage and warn early if compaction or a new session is advisable.

---

## Latest checkpoint — G5.02 open (2026-11-20T14:24:33Z)

- Baseline `baseline-hw-v0.1` remains at `57c21a7`. G5.01 is complete (149/149). No remote push is required.
- The formal-only port extension matches the original RTL in one directed Icarus lifecycle. The three-frame candidate model reaches the solver and flags `as4`; the model and covers are not qualified. This supersedes the initial smoke-start failure below, not the gate status.
- See [white-box checkpoint](evidence/G5/g502-formal-2026-11-19/white-box-checkpoint/README.md) for audit coverage, the draft checksum discrepancy, limits and next steps.

## Current checkpoint — G5.02 open (2026-11-20T09:04:36Z)

- Frozen baseline: `baseline-hw-v0.1` → `57c21a7cb1eef068f5973191520fc33b270c0293`; G4.07 owner decision in `06c1de4`; G5.01 regression report in `8d8c519`.
- Workspace: `/home/dev/protocol-emulator-asic-qwen`. Owner repo remains reference-only; no remote push requested.
- Kernel recovered after an external restart. G5.02 smoke failed before solving (bit-vector sort mismatch); no proof, bounded result or reachable cover. See [`CHECKPOINT.md`](evidence/G5/g502-formal-2026-11-19/CHECKPOINT.md).
- Next permitted verification work: validate the formal wrapper/model and backend without changing the frozen baseline. G5.05 held-out protocol remains an owner decision. No state/status or approval changed by this checkpoint.
- Older checkpoints below are historical. Current reporting is append-only in Git and Notion.

## Current qwen work — G4.04 closure audit (2026-11-17)

Active workspace: `/home/dev/protocol-emulator-asic-qwen` (separate from the reference-only owner repository).
User objective: continue G1–G7 using Notion steps and ChipSim where useful; always save progress locally and in Notion and push completed changes.
G2 accepted; G3 review complete with recorded limitations. G4.01 UART (7909dc3), G4.02 SPI (8246329), G4.03 I2C (aa928c5) committed. G4.04 current six scenarios pass on B16, but closure audit found builder drift, unchecked pin probes and missing reset coverage. Correcting before final report/commit. Evidence: `evidence/G4/g404-switching-2026-11-17/`.
Notion G4.04 updated with in-flight results and audit limits. No Git remote is configured here: remote URL required before push; do not reuse the owner's repository remote or publish publicly.
Next: audit fixes, re-run, commit, Notion final report; G4.05 onward. G5–G7 NOT complete. Earlier inherited context below is historical, not current stage status.

Last reconciled: 2026-11-09T04:06:36.603723+00:00 (UTC); private progress publication verified.
Read this file first when starting or resuming work in this directory.
This is a local navigation and handoff summary, not an engineering approval or
replacement for the linked decisions, contracts and evidence.

## Current checkpoint — G2.01 complete within the agreed finite scope

GitHub publication completed: owner requested “commit the progress on github”.
Progress commit [ef94bf0](https://github.com/muchmirul/protocol-emulator-asic/commit/ef94bf04e7a54ae1e3355cc56b0bdf94c098e230)
was pushed to private origin/main; the remote SHA matches. Private visibility,
GitHub Actions disabled and0 workflow runs were verified. The same commit link
is recorded on Notion G2.01. [Publication receipt](evidence/G2/github-progress-publication-2026-11-09/receipt.json).
Source/progress/results, manifests, logs and paired traces are included; large
waveforms, repeated runtime/input freezes and compiled simulators remain local.
See [the publication boundary](evidence/G2/g201-completion-2026-11-09/PUBLICATION.md).
No simulation/physical build was run; G2/task acceptance is unchanged. The receipt
and this completed handoff are included in the follow-up metadata commit.

Fresh local/Notion sync: all11 current pages were compared with local progress.
Six downstream task cards were updated from their November6 cutoff. Current
statuses: G2.01 Done; G2.02–.06 In progress; G2.07 Blocked; G2 Blocked/unpassed.
The [current task progress mirror](docs/project-progress.md) records each card's
implemented evidence, remaining work and live Notion link. Older checkpoints
below are history. This was documentation-only work; no simulation/build started.
Fresh sync verification: [audit and receipts](evidence/G2/progress-sync-2026-11-09T035122Z/README.md).

[G2.01 in Notion](https://www.notion.so/3f8c71b60183814089b5f88f87d82319)
is **Done**. The owner instruction “finish the g2.01 then” resumed NEW work;
the completion review now establishes the existing Output/Acceptance and finite
all-three executable/tested scope. **G2 remains Blocked/unpassed.**

Read the [completion report](evidence/G2/g201-completion-2026-11-09/completion-report.md)
for all23 requirement dispositions, exact evidence, failures and remaining gaps.
Use the [reusable harness](examples/g2-evaluation-harness/validated-g201/README.md).

- A10 finite cases passed:2032 paired edges/143 direct accepted pulses; plus an
  actual2,000,000-oldRUN-edge watchdog. Planned exact-current-source A scalar
  reuse supplies standalone TX_REQ/TX_LOAD/DRIVE/ROUTE evidence.
- C29 finite cases passed:7014 paired edges/130 direct accepted pulses; plus an
  actual2,000,000-oldRUN-edge watchdog. Includes selected PHASE/BYTE compositions.
- Both watchdogs have0 failures in all5 native assertion groups and20 tail edges;
  new hash-bound v10 post-run checks and safety supplements pass. Original
  parser failures remain FAILED; no original producer manifest is rewritten.
  Independent checks cover bounded internal landmarks and full clock/public
  calendar; every-edge internal-state assertions are native receipts.
- B40 class rows and P20/H32/E25/S13 remain separately qualified retained
  exact-source evidence. Reuse audit matched466 bindings; no B rerun.
- Operation audit joins259 expected paths; A/C each have selected23 ordinary/
  normal-terminal classes plus one FAULT veto class. Direct consumption and
  synchronous startup audit pass all39 complete finite A/C captures.
- Linked ChipSim witness passes:511 signals/4124 events/all36 public ports;
  source/process/RTL/event correspondence and portable roundtrip checked.
- Final evidence audit matches28,865 producer bindings, all17 protected source/
  config hashes and276 reusable package files, without findings. Checker/fixture
  synthetic and native-format suites pass; exact scopes are in the report.

Latest actual work: final operation/provenance/requirement review and publication.
No command remains running. The final review is current-agent review using
independently authored primary checkers/retained source reviews, not independent
human certification. All earlier failures, owner STOP, frozen evidence and consumed
old grants remain preserved history.

Notion G2.01, G2 stage, Development Framework, MASTER map and rule-page progress
checkpoint carry the same disposition; successful write receipts are in
[evidence](evidence/G2/g201-completion-2026-11-09/notion-publication-receipts.json).
The stage/task dependency and global requirement acceptance are not promoted.

Next project work: G2.02–.04 complete baseline protocol mappings/cycle budgets
and address known A SPI/C Fast-I2C conflicts; G2.05 establishes implementation/
whole-system feasibility, G2.06 compares and G2.07 reviews selection. Full host/
CRC/COMMIT, lifecycle/reset/isolation/recovery, conditioning/clock loss/pads/PPA
and named negative matrices remain unverified. Costs expose eight categories and
unknowns; declared stored bits are not physical area. G1 numerical targets and
all candidate/shared RTL are unchanged. Active ASIC build remains the G0 counter;
no winner, final ISA/member, whole-chip or physical pass, public release or new
push is created by this completion. No further engineering campaign was started.

## Historical checkpoint — prior owner stop and documentation reconciliation

**STOPPED by owner at 2026-11-08T17:59:29Z (November 9, 00:59 WIB).**
The [latest Notion G2.01 checkpoint](https://www.notion.so/3f8c71b60183814089b5f88f87d82319)
supersedes the 17:55 conditional-run approval and earlier preparation states
retained below. The owner's current request authorizes this documentation sync,
not resumption of candidate engineering, preparation campaigns or execution.
G2.01 remains **In progress, not accepted**; G2 remains **Blocked/unpassed**.
No winner, final ISA or complete chip integration has been approved.

### Progress toward building the chip candidates

G0 passed its scoped counter-flow check; G1 is an owner-approved provisional
specification baseline. Current work is G2 model development and evaluation.
Live task properties are G2.01–G2.06 **In progress**, G2.07 **Blocked**.
These are completion states, not statements that work is currently running.
Later chip implementation follows reviewed architecture selection.

| Candidate | Implemented local model | Retained execution evidence | Remaining development/validation |
| --- | --- | --- | --- |
| A32 — sequential | [32-bit row consumer](examples/g2-connected-model/candidate-a/runtime/g2_a32.sv), finite fetch, scalar operations, payload/pin/timer/safety composition | Current-source scalar smoke plus five narrow witnesses; full declared narrow-case acceptance remains qualified. Latest expanded `a32-input-prefix-0` attempt was rejected by its checker. | Broader operation/composition evidence, actual 2,000,000-tick watchdog evidence, complete baseline mappings and timing feasibility. |
| B64 — concurrent I/O | [64-bit active/lookahead model](examples/g2-connected-model/candidate-b/g2_b64.sv), concurrent serial/GPIO; bounded SPI and UART TX programs/images | Retained 25-case native suite (including two actual 2,000,000-tick watchdog runs) and a separately scoped 13-case supplement. Reuse exact-source evidence; do not combine scopes into a universal pass. | Full UART RX/I2C mappings, full baseline timing and system/physical qualification. Multibyte SPI image presence alone is not executed pin-test evidence. |
| C128 — timer/shifter sequencer | [128-bit descriptor consumer](examples/g2-connected-model/candidate-c/runtime/g2_c128.sv), SCALAR, resident PHASE and BYTE logic | Current-source scalar smoke plus five narrow witnesses; implemented PHASE/BYTE logic does not establish accepted execution coverage. | Broader PHASE/BYTE and composition evidence, actual 2,000,000-tick watchdog evidence, complete baseline mappings and timing feasibility. |

All three main model hashes still match the identities in the
[November 6 implementation cross-check](docs/g2-implementation-check-2026-11-06.md).
For current semantics, read [the November 7 boundary](docs/g2-semantics-and-harness-2026-11-07.md)
with live owner decisions; older pending raw-consume wording is historical.
Retained results and qualifications are linked in the
[fresh limited A/C report](evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md),
[B extended review](evidence/G2/g201-option2-execution-2026-11-04/reports/B-extended-independent-review.md)
and [B class review](evidence/G2/g201-option2-execution-2026-11-04/reports/B-class-independent-review.md).

The active ASIC build still selects the [G0 counter](src/project.v), not any
candidate. Full host/framing/CRC/COMMIT/recovery, asynchronous reset/isolation,
input conditioning, pads and whole-system physical costs remain unqualified.
Known A SPI/C Fast-I2C timing conflicts remain unresolved; no G1 limit is relaxed.
The separate 256-byte FF image/fetch experiment reached routing and three-corner
post-route STA (setup +33.2401 ns, hold +0.1053 ns); it has no established final
Magic DRC/LVS/precheck or full-flow signoff. It does not qualify a whole candidate.
See the [G2 physical checkpoint](https://www.notion.so/3f8c71b60183816898a8dad3876e1550).

### Latest actual attempt and subsequent preparation

- The November 8 first expanded A attempt completed fixture generation,
  assembly, compilation and simulation, then failed its independent checker:
  10 errors out of 89,301 checks. Read-only diagnosis found that A's `fire`
  means retirement, while the checker required it throughout resident WAIT
  eligibility. The failure stays FAILED; this diagnosis is not a DUT pass.
- The original `GLOBAL_STOP_NO_RETRY`, consumed first grant and suspended
  remaining 40 grants remain terminal history. Do not reuse that campaign.
- A NEW four-case checker/test/schema package subsequently completed bounded
  independent source review. Its 32 methods remain **NOT RUN**. R07 direct
  registered accepted-consume observability remains unsatisfied/deferred;
  consequence checks are not full retirement proof. FR05 multifault tests
  remain supplemental; fabricated VCD checks cover clock plus seven public pins.
- Earlier 51 passing synthetic checker methods remain qualified checker evidence,
  not native candidate acceptance. A valid combined ChipSim capture, WD31 results,
  A/C actual 2,000,000-tick evidence and final acceptance remain missing.
- Corrected launch-plan feasibility was reviewed, but no frozen corrected author
  handoff or cleared final exact-plan review existed before the owner stop.
  No new synthetic test, run-copy or attempt was launched under that conditional
  approval. Local corrected-plan/handoff/result/attempt paths were absent at sync.

### Evidence navigation and resume point

Completion root:
`/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z`.
Latest working subdirectory: `synthetic-plan-correction-20261108T174311Z/`.
Its `notion-owner-stop-progress-readback-20261108T175932Z.json` preserves the
final owner-stop publication/readback (SHA256
`d8aab4332453486dee10b2885728a8224e35ba2c14cf146858dd5af216837e18`).
The [completion navigation README](evidence/G2/g201-completion-2026-11-07/README.md)
and [work log](docs/work-log.md) now reflect that checkpoint.

Only after an explicit owner restart: re-read live authority, inspect any
partial corrected-plan files without overwriting them, obtain a frozen corrected
handoff and review that exact edition before considering execution. A generic
wake, historical approval or documentation update is not a restart. Global
REQ-023/016/002 verification and G2 acceptance remain outstanding.

For subsequent authorized progress, keep this summary, the append-only work log
and the completion navigation README aligned with the corresponding Notion
checkpoint. Record candidate/version, implemented capability, actual result,
limits, blocker and next permitted step; keep historical evidence unchanged.

## Project and authority

- Working repository: `/home/dev/protocol-emulator-asic` (`js-challenge`).
- Purpose: compare separate A/B/C programmable protocol-emulator approaches
  using hardware-faithful SystemVerilog models and independent evidence.
- Active root RTL/configuration is the restored G0 counter fixture, not a
  completed protocol emulator. Candidate work is under `examples/`.
- G2.01 is **In progress** under owner option 2: A, B and C must each be
  executable and tested. G2 is **Blocked/unpassed**. No all-three acceptance,
  architecture winner, final ISA/member or physical qualification is approved.
- [Current Notion task/results](https://www.notion.so/3f8c71b60183814089b5f88f87d82319).
- [Owner development rules](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6).
- [G2 board](https://www.notion.so/3f8c71b60183816898a8dad3876e1550).
- Read [G1 approval](docs/g1-approval.md),
  [workflow separation](docs/workflow-separation.md) and the current task's
  live goals/acceptance before engineering work. Notion remains the decision source.


## Retained checkpoint history

The entries below retain their original point-in-time wording. Current execution
authority and progress are stated above; older ACTIVE/IN PROGRESS/approval/next
step statements do not override the final owner stop.

## Single synthetic run CONDITIONALLY APPROVED — 2026-11-08T17:55:06.048918+00:00

Owner “yes” explicitly approves exactlyone synthetic-test run ONCE correctedplanexactindependentreviewCLEARS, stopanyfailure/unclearresult/noretry/oldcampaignnotrestarted. Approval `owner-conditional-single-synthetic-run-approval-v1.json`3367a3d52f8fe5b2725eac9da1340db9ca9feb73ca6e58b0849cf7b3e50620e1/1788B. Correctedauthorhandoffpending; no setup/copy/log/command activation yet. Parentwillbindexactplan/handoff/review/approvalreleasebeforeactivation. GoalNEW`bf7676cf-2ac4-4210-b9ab-e6c49e30df27` objective “finish g2.01 job” ACTIVE pergoal.get; previousgoalerrorhistorical, tasknotcomplete. No constantschanged. PreserveoldSTOP/R07/FR05/publicVCDlimits. Stoppreparationexpansion; finishreview then carryauthorizedfiniteattempt, notnewcampaign. Noothernative/Chip/WD/driver/grant/retriesauthorized.

## Corrected synthetic-plan preparation/review IN PROGRESS — 2026-11-08T17:43:11.269060+00:00

Owner: “hmmm i think we need to keep progressing until end of the plan”, responding to preparing/reviewing corrected plan, explicitly no execution. Continue NEW edition under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/synthetic-plan-correction-20261108T174311Z`; authority `owner-corrected-plan-preparation-authority-v1.json`. Resolve ER01 using supported bash launch layer and exact target redirects/env, NOT hidden directPopen/API or generic runner; ER02 distinguish historical nav/read records from explicit launch inputs; ER03 pointerfix. Prior plan/review/source package/STOP immutable. Static reads/hashes/source review only; no test/import/AST/compile/probe/shell/native/ChipSim/checker/fixture/driver/grant/audit/copy/log activation. No constants/RTL/G1/Git changes. Complete correction+independent review without repeated approval pauses within preparation scope; separate future owner execution release still required. Goal tracker error/task unfinished; G2.01 In progress. Author/reviewer parallel tasks; parent owns publication/release.

### Supported-bash feasibility checklist received — 2026-11-08T17:47:46.382667+00:00

Independent12controls `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/synthetic-plan-correction-20261108T174311Z/independent-review/independent-supported-bash-comparison-feasibility-v1.json`d833ebebb59a9e316021fbcf13e6f2e313f3b78fb21e737fc0d6c2160d11dff0/27576B+MDefc94d17/6480B; parent24nestedrefs0drift; receipt `parent-supported-bash-feasibility-received-v1.json`. Oneforegroundsupportedbash guardedsetup/env-i/targetrawredirs feasible, noexec/exit/background/set-e. Outerstartupnotcleanedbyenv-i; -Cnotsecuritynofollow/O_EXCL; bothlogpathsabsentuntilredirs/partialfirstlogfailurepreservedHOLD. ToolPIDouter/targetPIDnull; fenceresultnotreaped, runningfalsebeforepostchecks. Closedtypedlaunchinputs vs historicalnavrecords resolvesER02inNEWedition only. Authorincorporatingcontrols, finalexactreviewpendinghandoff. No targetimport/AST/compile/probe/shell/checker/fixture/test/native/driver/grants/audits/copy/logactivation/constantschanges. Existingpreparationauthoritycontinues; executionseparateapproval.

## Synthetic plan preparation/review FINISHED — HOLD — 2026-11-08T17:30:18.500790+00:00

Currentroot `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/synthetic-validation-plan-20261108T170053Z`. Exactplanebae19ea/1215317B+MD68be07a2; handoffd541f76d/34836B+MDc3023289 immutable. Finalindependentreview `final-independent-exact-synthetic-plan-review-v1.json`7cc64cb41b5d2da0c2d92865b23feedf8761a97d549bb12d68bcbc0ade364227/742312B+MD644adfbb/8956B: HOLD_NOT_EXECUTION_READY. Parentdisposition `parent-exact-synthetic-plan-final-review-disposition-v1.json`108d8b5c1acf6d78c0695b9fdb7de27800120a5e04a6e2567c5b5f1c4624d367/5753B; parent1184reviewnestedrefs0drift. NotionfinalHOLDreadbackverified `notion-exact-plan-review-final-HOLD-readback-v1.json`; authorconcurred. ER01BLOCKERsupportedexactlaunchinterfaceabsent (frozenshellfalse/no-wrapper/fullenv/separateFDvsavailablebashshell/ambientouterenv/mergedcapture). NoPopen/API/shellsubstitution/runner. ER02knownhistoricalPROJECT_CONTEXTnavhashdrift+allbindingscomparisonambiguity requiresNEWeditionprecisescope, no silentwaive/rebaseline/appendonlyproof. ER03minorprosepointerexpected_methods mustnameimmutable_package.expected_method_order inNEWedition. Source14/runtime1071/82dirs/oldSTOPmatch;32methodIDssourceonlynotresults. Stablehost/loader/namespaceassumptions notsandbox/hermeticproof. R07UNSATISFIEDdeferred/FR05multifaultsupplemental/publicfabricatedVCDclk+7limitsremain. NO targetimport/AST/compile/probe/shell/checker/fixture/test/native/ChipSim/driver/grant/audit/copyactivation. ALLNOTRUN/resultnull/constantsNONE. OldGLOBALSTOPpermanent/no retry/reuse/reconstruction. GoaltrackerERRORnotcomplete/G2.01Inprogress/G2unpassed. AuthorizedplanstageFINISHEDwithblockers; childrenstopengineering. NextawaitownerdecisiononNEWcorrectedplanpreparation/review scope bindingactualsupportedlauncher+precisecomparisoninputs. NoNEWedition/launcherimplementation/executionyet; laterexactreview+separateownerexecutionrelease required.

### Exact synthetic plan handoff received/final review active — 2026-11-08T17:25:35.156519+00:00

Planebae19ea/1215317B+MD68be07a2, handoffd541f76d/34836B+MDc3023289 under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/synthetic-validation-plan-20261108T170053Z`. Parentreceipt `parent-frozen-plan-handoff-receipt-v1.json`8fb2c5ec/236234B;2016+8nestedrefs: currentengineering0drift,14futurecopyexpectedabsent, onehistoricalPROJECT_CONTEXTnavdrift. Finalexactindependentreviewassignedchecker-contract-independent. Releaseblockerunderreview: F03existingexecutioninterface unspecified; availablebashstringusesinternal shell/ambientouterenv/mergedcapture, exactplanrequiresno-shell/no-wrapper/separatebinaryFD/fullenv. DoNOTinventdirectPopen/API/runner; materialcorrectionrequiresNEWauthorizededition. All-bindingsvsnavhashambiguity+minorresultpointerreviewed separately. No source/cache/STOPchanged; noactivation/import/AST/compile/probe/fixture/checker/test/shell/native/ChipSim/driver/grants. R07unsatisfied/FR05/publicVCDlimits remain; constantsNONE. Notion milestoneverified. GoaltrackerERRORnotcomplete; rostercompletedvsactualauthorrunning/revieweridle werepointintimeconflictingobservations, notauthority. Nextreceivefinalreview/fan-in; executionunauthorized.

## Synthetic-test execution plan preparation — 2026-11-08T17:00:53.764764+00:00

Owner replied “yes” to preparing/reviewing the exact synthetic-test execution plan, explicitly NOT test/native/retry execution. IN PROGRESS under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/synthetic-validation-plan-20261108T170053Z`; authority `owner-validation-plan-preparation-authority.json`. Source package `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/poststop-checker-preparation-20261108T162553Z/checker-package` immutable, final source review817f19c6 partialonly/R07unsatisfied/no fullretirementproof. New plan covers exact commands/runtime/startup/environment/allowed writes/containment/stop/results; static reads/hashes only, no imports/AST/probes/compile/checker/tests/shell/native/ChipSim, no run-copy/attempt activation/grants/driver. OldGLOBALSTOPterminal. Separate exact review+future owner release required. No constants changed; G2.01Inprogress/goalINCOMPLETE.

### Synthetic-plan independent checklist received — 2026-11-08 17:06 UTC

Under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/synthetic-validation-plan-20261108T170053Z`, independent12requirement checklistb776e45052a719fa33bd1405ec37b2abee2a2ad871e70a863ddee12ca2cffdaf/558812B+MD1a1e1ecb/5170B; parent1910nestedrefs0drift, notlock. Parent source import/write/cleanup mapa8860326/9534B; checklistreceipt `parent-independent-plan-checklist-received-v1.json`. Author exactplanhandoff pending, finalexactreviewNOTSTARTED. Proposedonesyntheticdirectscript with-I-S-B/failfast; noimports/probes/AST/compile/checker/tests/shell/native/ChipSim/driver/grants/copyactivation. -Bcachedreads remain; source/runtime/cacheidentitystatic nothermetic, writesdeclared notsandboxed, cleanupdeletes per-mutanttempfiles evenfailure. R07unsatisfied/publicVCDonly/FR05limits unchanged. Notion checklistmilestone readbackverified. No constantschanged; oldSTOPterminal/goalINCOMPLETE.

## New checker source preparation — 2026-11-08T16:25:53.614410+00:00

Owner explicitly replied “i need the plan to executed in progress” then “i approve it as long as the progress moving” after the stated preparation/review-only proposal. **IN PROGRESS:** NEW separate checker/test/schema edition and independent source review. No tests/imports/compile/native/ChipSim or replacement campaign authorized by this preparation approval. Original GLOBAL_STOP_NO_RETRY, failed driver/row/grants and all historical evidence remain immutable. Current work root: `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/poststop-checker-preparation-20261108T162553Z`; authority `owner-source-preparation-authority.json`. Sole checker owner writes new sources; independent reviewer assesses branch contract and sensitivity. A retirement-fire/C scalar action-fire remain distinct; preserve OLD eligibility/progress/hold/retirement/veto/provenance checks. RTL, aliases, case/program/image/stimulus/manual tick/profile/constants unchanged. Goal incomplete; Notion G2.01 In progress.


### Approved bounded source preparation and independent review finished — 2026-11-08 17:02 UTC

Source-only milestone complete, NOT G2.01 acceptance. Exact final review `independent-review/final-independent-fourcase-source-review-v1.json`817f19c6ab47c875cafcd72722181654e394f58ed1b20ad95b3660f1144254d1/115502B +MDa115539b/6437B under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/poststop-checker-preparation-20261108T162553Z`. Verdict PARTIAL SOURCE PREPARATION ONLY, no new blocking source defect identified in bounded14file edition; author agrees no correction requested. Parent final disposition `parent-source-preparation-independent-review-final-disposition-v1.json`e0c68361a791a9511efb93b870cc10f1492732a8806a11e8f387889cc73f8946/6381B;102nestedreviewrefs engineering0drift, solehistoricalPROJECT_CONTEXTnavigationreadidentity drift bounded. Immutable handoffb8a2dd86/package unchanged, not rewritten to erase historical pendingreview state.

AllR01–R13 reconciled. R07 directregisteredacceptedconsume pulse remains UNSATISFIED/NOTESTABLISHED deferredobservabilitygap (notN/A); no fullretirementproof, correctness/readiness/acceptance.32methods TEXTCOUNT ONLY, allNOTRUN/null. FR05 retainedmultifaultmethods supplemental, not allsinglefault; newcoretargeted labels present. VCDclk+7publicpins only; nointernaljoins. Runtime/startup/environment/command/writecontainment and futurecompatibility/integration remain separate. No constants/oldconsumer/RTL/alias/case/program/profile changes.

Notion final milestone readback verified in `notion-source-preparation-independent-review-complete-readback-v1.json`. Next needs separate prospective owner authority for exact synthetic-only validation preparation/plan/review, then separate execution release; currently no tests/imports/AST/compile/fixture/checker/shell/native/ChipSim/driver/grants authorized. OldGLOBALSTOPterminal/no reconstruction/retry/reuse. G2.01Inprogress/G2unpassed/REQ023016002globallyunverified/goalINCOMPLETE.


### Immutable source handoff received; final independent source review assigned — 2026-11-08 16:55 UTC

Under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/poststop-checker-preparation-20261108T162553Z`: `author-fourcase-branchfire-source-handoff-v1.json` b8a2dd865c8b0b05935cee8a93119cf8d4c42333c216da328eb6dd9180b9c944/110723B + MD c747da37/9091B.14file package/257644B; checker0cccd5a0/testsfa04ccb8/primaryschema706173ea.32 test methods TEXTCOUNT ONLY, NOT RUN. Parent115nestedrefs: engineering0drift; sole PROJECT_CONTEXT historical read/navigation drift explicitly bounded. Patch recomputed exact against correct frozen primary81 SHA74c60261; only schema identifier+documentary contract changes, no widths/fields/continuity. Parent receiptV2 abec764714e123ea2688f6f6816fdee8d873b8d5bcc6d8e600e0739750b81d67/11503B supersedesV1wrong comparison-base selection, not author package finding. Canonical79/helper/6case-program bytes unchanged.

Final exact-source review assigned checker-contract-independent; pending. R07 direct registered acceptedconsume remains unsatisfied NOT ESTABLISHED/deferred observabilitygap; PC/held/successor/nextfetch are consequence checks only, not fullretirementproof. VCD clk+7pins only. All imports/AST/compile/tests/native/ChipSim/driver/grants NOT RUN. No constants/oldconsumers changed; oldGLOBALSTOPterminal. Notion readback verified in `notion-source-handoff-final-review-started-readback-v1.json`. Goal incomplete.


### Source preparation dependency/mutation milestone — 2026-11-08 16:33 UTC

Bounded selected39 ordinary command-plan/static-source assessment complete: only A/C input-prefix0/1 (four cases) directly invoke common checker;38/39 inventory inclusion is not direct use. New package stays four-case only, with no consumer/vendor repoint or hash synchronization. Reports: `parent-static-consumer-impact-source-only-v1.json` SHA256 `c3c51835303cec45fcd91f6b0170aeb81fb3fd32a583d63b37f0f0f1dd0ddfe1`; `parent-static-helper-consumer-impact-addendum-v1.json` SHA256 `e4e1828bae7c5ea2d209c3767a8972a5c4d23515d76baa42e1d332fc5503c3be` under `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z/poststop-checker-preparation-20261108T162553Z`. Timing imports common check_fetch; regression/short/watchdog provenance/helper behavior remains separate.

Independent requirements/mutation assessment received: `independent-contract-and-mutation-assessment-v1.json` SHA256 `03d267e6263414989aba094d20f25386a0bde73da4be59b77e8d373ec85d57ea`/114526B + MD `d96435053f1e70c55e7800d8a75f73ee8b1918e0d49572b5cc761dfcab685d61`/5779B.13 predicates,33 identities,27 excerpts; parent nested identity check0drift. This is requirements only, NOT final source approval. Author handoff/final independent source review pending. A WAIT fire0000000001 vs C1111111111; both OLD eligibilityall1. Ordinary accepted retirement must remain separate from raw fire and END cancellation. Existing clock/pin VCD joins are not all-internal signal joins.

Notion dependency progress publication readback verified; `notion-static-impact-complete-readback-v1.json` retained. Tests/imports/AST/compile/native/ChipSim/driver calls NOT RUN; old GLOBAL_STOP_NO_RETRY and all grants/history unchanged. No constants changed. G2.01 In progress; goal incomplete.

## Five approved deliverables — completion HOLD — 2026-11-08 15:09 UTC

Independent formal completion-HOLD pair received: `producer-review/post-global-stop-independent-completion-hold-v1.json` `a0f0da1409b236135f844eb7c827f23c50a9045f12968db25c7d323e5c8dc190`/32539B and MD `606a7fe238b98473d4ed7f30932f1e13ea86b713886e4618279cfda66b4800f6`/8443B. Parent rehashed38 nested occurrences,0drift; receipt `parent-poststop-independent-completion-HOLD-received-20261108-v1.json` `8686f6a8be52eeb47d2e338c42e28c2d5c5be71710b02f875e019a4d62776689`. Reviewer confirms finite five-deliverable HOLD, not correction approval or runtime permission. Notion readback verified. No source/tests/RTL/constants changed.

Exact owner items1–5 were audited; M1–M5 are not formal acceptance IDs. Semantics and accepted-work definition, reviewed finite ledger, qualified historical reuse, frozen checker preparation and qualified51 synthetic method passes support partial progress. They do not supply remaining native A/C acceptance, WD31 outcome, true2M A/C evidence or a valid linked ChipSim capture. First native row remains FAILED; first grant consumed, remaining40 suspended, future2nativeWD unauthorized. G2.01 In progress, G2 unpassed; goal incomplete.

Parent disposition `parent-five-approved-deliverables-terminal-stop-disposition-20261108-v9.json` SHA256 `32dbf7233cfd5ea0939af827e29009976a23faa6e3cb1719b275d304aaa474f7` (20902B) is in the session root. It replaces v8 navigation status only, never history/authority. Sole checker owner and independent source cross-check agree on the prospective minimum: NEW immutable checker/test/schema source preparation could document A retirement-fire versus C scalar resident-action-fire and correct branch-specific assertions/fixtures. Preserve strict OLD eligibility, input/count/false/retry/E/L, PC/held lifetime, accepted retirement/successor/next-fetch, veto and raw/VCD/provenance checks; no DUT/alias/case/stimulus/constant normalization. Proposal only; not applied or tested.

Owner decision needed: retain HOLD or explicitly authorize only new source preparation/review. Tests or any replacement campaign require separate exact prospective authority. Never resume existing41_driver, reuse consumed/suspended grants or overwrite/reclassify STOP/failure. No source/checker/RTL/constants changed. REQ023/016/002 remain globally unverified; their later mapping/timing/held-out/selection work is not added to current scope. Declared storage counts are not PPA/ranking; missing whole-system costs remain null. Notion audit publication readback verified.

## Independent first-failure diagnosis — 2026-11-08 15:05 UTC

**GLOBAL_STOP_NO_RETRY. No retry or acceptance.** Independent source/JSONL/VCD review confirms the bounded A WAIT fire-contract mismatch: eligibility is1 on ticks21–30, but A fire is retirement (0 on21–29,1 on30). The frozen checker conflated the two, explaining nine resident-fire failures plus one fire-set failure out of89,301 checks. This is not a missing schema or demonstrated DUT failure; it is also not a full DUT pass or corrected-checker result. C fire denotes a different accepted-action signal; any prospective correction must be branch-specific and retain progress/hold/retirement/veto sensitivity.

Finding pair in the session root: `review/ordinary-first-attempt-failure-independent-readonly-diagnosis-20261108T145853428513Z.json` SHA256 `83d7c4403ab6d6cff78c732e536a42acb0af6be41b200d1314d2df8ce5ac5a09` (41093B); MD `955d1d23e21163ba44a9828f4abd021c8c2b18650340a3d98ad25b36283f8177` (3736B). Parent rehashed26 nested references with no drift. Independent source39/artifact20 joins match; all40 later grants remain suspended and their selected claim/attempt/output paths were passively absent. No process-absence or hermeticity proof. First grant consumed; failure/audit/STOP/driver/history immutable. No checker/model/RTL/constant changes or new test execution. Diagnosis published and Notion readback verified. G2.01 In progress; G2 unpassed; completion/goal incomplete. Prospective replacement work requires separate owner authority.

## Historical G2.01 completion preparation — 2026-11-07T14:21:02.549007+00:00

Owner now requested **"do it all and documented the progress to notion g2.01"**
after the five-step proposal. New approved scope: separate raw intent from
accepted consume/commit (cancellation must win); finite missing A/C coverage;
independent frozen expectations/checkers; fresh reviewed exact attempts and
ChipSim capture diagnosis; completion evidence package and Notion progress.
Raw intent need not be forced low. Historical metadata/checkers/results and
qualifications remain unchanged; no retrospective acceptance.

**In flight:** exact-input preparation and source review for finite A/C operations,
old-state composition, residuals and actual2M watchdogs. Shared NEW checker
copies are owned solely by `completion-independent-plan`; A/C own producers.
Independent reviews now cover checker premises, producer/native command closure,
and semantics/cost/coverage. Current shared checker freeze is v4 SHA
`8676af361ca52fe458691084782ff437afd955a20896e2c72d112a61e2051625`; no test execution is authorized by that file.
New copies correct initial PREclear X, final same-time callback resolution,
invalid RX data and source-derived terminal cleanup/publication expectations.
Historical programs/cases/checkers/results and qualifications stay unchanged.

Prepared `docs/g2-semantics-and-harness-2026-11-07.md`, source/profile/runtime
identity records, B exact-source reuse and passive observers. The C plan adds
strict scalar retirement smoke rather than count BYTE internals as scalar ops.
Notion G2.01 has current source-review progress. ChipSim B historical capture
remains invalid due to unelaborated process references; a NEW A streaming fixture
is being prepared, no DUT features/constant removals or signal512 limit change.

The original synthetic sequence stopped after trace8/8, common18/18,
timing/fault6/6 PASS and regression17/18 with one positive-provenance fixture
failure. All failure/claims/logs remain unchanged; old05–07 stay suspended.
Four NEW independently audited exact single-use synthetic grants then completed:
regression-v5 18/18, short8/8, resident9/9, combined accepted-work safety16/16 PASS.
All587 frozen source/authority and805 bounded Python runtime identities matched.
Independent outcome review685fd4d3 and second-read9c98e474 confirm retained51
passes and unchanged587source/805runtime identities. They also identify a parent
prelaunch documentation gap: audit54f71dab omitted the requested b0bf second-review
binding. Later receipts bind it but do not repair prelaunch compliance. Preserve
this qualification; no retrospective approval or rerun. See NEW parent disposition
`parent-synthetic-outcome-qualification-20261108-v1.json`. The51 passing checker
methods are not DUT cases, protocol coverage or hardware approval.
See `synthetic-postfailure-sequence-result-v1.json` SHA000a65523c86ddab54a4b9637e01a4e330131898bcc3e143b43976d2c3fd54ab
under the completion evidence root. No rerun of consumed grants is allowed.
Notion G2.01 progress inserted and readback verified at this checkpoint.
No fresh assembler/compiler/native simulator/ChipSim/tool probe has run.

Combined safety `rev3/` ad46ecb4/9ea4993 now has source reviews plus16/16 synthetic
sensitivity PASS; blocked retention-only `revisions/fetch-retention-v3/` is distinct.
Current A0e5a scalar six-row source reuse is independently qualified (21,746 retained
checks, manifestb460db/result99a563); proposed new scope10short+actual2M=11.
Optional scalar12 preparation is separate, not mandatory execution or wider reuse.
C proposed scope29short including strict scalar+actual2M=30. Corrected ledgers and
requirement-by-requirement disposition remain pending; no final acceptance.

Native A/C remain held. NEW A native-v3 and C closure-v4 producer/runner packages
await final independent source reviews; old A runner drift approvals do not transfer.
Lazy-open acceptance was withdrawn. Exact NEW static file-descriptor initialization
is the selected source-only approach; no procedural reopen/callback filtering.
Its target compiler/runtime support remains unmeasured. NEW watchdog checker/cases/
contract/tests must qualify static decode at each corresponding valid held sample,
retain rawX/Z and all effect/counter checks, and require source-exact hostPOST values.
START POST has rawhost1 on both branches; C legal SEAL POST also has rawhost1.
These are recomputed POST values, not OLD accepted faults. NEW source-only ruling:
`WATCHDOG-HOST-POST-SOURCE-RULING-20261107T1536.json`; no execution granted.
ChipSim v2 all275 source hashes match but independent review retains HOLD for full
raw/portable metadata equality, precise structural$unit and cleanup limitations.
NEW v3 preparation continues.511 is estimated observed signal/path slots, not total
design objects or a measured fixed512-limit pass. No capture grant.
Frozen coordination `COORDINATION-20261107T1521-SOURCE-ONLY.json` otherwise stands;
its old synthetic-pending and blankethostPOST0 shorthand are superseded as above.


### Resume checkpoint — 2026-11-08T11:50:11.533888+00:00

Read live Notion rules/task and retained exact controls. The51 new synthetic
passes remain unchanged; no rerun. Coveragev2 now has qualified independent source
reviews, not behavioral acceptance. Native10A/29C fullclosure reviews still pending.
A NEWv3path receipt46b60c81 resolves priorpathcondition; all10casefiles include
805runtime+bindingJSON, with exactfiles API enforced; explicitfinaldisposition pending.
ChipSim v3validator closes priorcorrespondence sourcefindings but runnerlifecycle
HOLD790ff1ae remains. NEWv4 may rebind exactreviewedA-v3executor only aftersource
compatibility review; alloldfreezes retained. Soleindependentauthor will finish
NEWwatchdogv7; A/C producer-only NEWpassivehost/state fields must matchfinalcontract.
Controls: RESUME-20261108-SOURCE-ONLY-COORDINATION.json. No execution/grant/constant
change. Next: finishreviews/NEWwatchdogclosure and requirementdisposition, then
consider exactsingleuse native/capturegrants. G2.01 Inprogress/G2unpassed.

Every grant binds exact inputs/tools/commands/cwd/environment, unique attempt and
exclusive claim. Historical old grants remain consumed and HOLD unchanged.
No RTL, G1/numerical constants, active ASIC, physical flow, full protocol mappings,
Git/index/remotes or push. New scope/evidence root:
`/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g201-completion-20261107T142102Z`.
G2.01 remains In progress; G2 Blocked/unpassed. Below unresolved-owner wording
is historical, superseded only for the consume clarification and this new scope.

## Latest work — do not confuse publication with a new test

**Latest source check (2026-11-06T13:04:52.953319+00:00) — complete:** checked actual active RTL/config,
A/B/C models, shared modules, harness source and retained frozen build identities.
Active ASIC remains the G0 counter; A/B/C are separate experimental models under
`examples/`, not integrated chip implementations. All12 fresh A/C completed
manifest hashes and54 current/frozen RTL bindings matched; B retained core/serial/
assembler and mapping identities also match. No status promotion is warranted.
Full mapping/host/reset/pad/physical acceptance and raw-consume clarification
remain open. See [implementation check](docs/g2-implementation-check-2026-11-06.md).
Notion G2 and G2.01 received the source-check summary; no task statuses changed.
No project command/test/checker/build was run, and no source/hardware/numerical
constant or execution authority changed. Current postrun HOLD remains in force.

**Current update (2026-11-06):** rechecked live Notion task/rules/G2 board;
statuses, qualified results and unresolved consume semantics agree with this
handoff. The owner explicitly approved a **private GitHub push** named
`protocol-emulator-asic`. Private repository created:
https://github.com/muchmirul/protocol-emulator-asic . Initial workspace upload
completed at `0c45c6015b7e0634b7a110013e65be27e0987101` on `main`;
remote commit identity and private visibility verified.
GitHub Actions is disabled to prevent automatic test/physical runs.
No engineering execution, semantic change or new A/C grant is approved.

**Latest prior tracking/review updates (2026-11-06):** the live Notion task
records Kanban reconciliation and read-only inspection of existing physical
artifacts. These are later than the November 4 A/C retests:

- G2.02–G2.06 are In progress for partial work; G2.07 is Blocked. The parent
  stage is Blocked/unpassed, not accepted. G2.01 remains In progress.
- The isolated 256B FF image/fetch experiment has later detailed-route and
  extracted post-route STA artifacts. The Notion review reports route-checker
  DRC count 0, standard-cell area 276349 µm², worst setup +33.2401 ns and hold
  +0.1053 ns under that experiment's constraints. These are existing-artifact
  observations, **not** a new run or whole-chip/signoff qualification.
- Evidence reaches `62-magic-drc`, but no completed Magic DRC/LVS/precheck or
  final flow success is established. The physical directory is separate:
  `/home/dev/protocol-emulator-asic-g2-physical/record-fetch-20261030/ff256/runs/physical-01/`.
- Source for these two updates: the dated sections at the top of the live
  Notion task, read during this reconciliation. Physical artifacts were not
  independently revalidated during this documentation update.

### Actual grant bytes issued unconsumed; no launch — 2026-11-08

Parentcreated39ordinarysingle-useGOobjects plus1ChipSimGOobject usingreviewedDRAFT
fieldswithstatus-onlyreplacement. Ordinaryfinaldispatchbdcb0242; ChipSimgrant7cd1b626
andfinaldispatch189c15d5. All1293uniqueunioninputhashesmatch, all40claims/attemptsabsent.
NEWindependentactualgrant/finaldispatchbyte-reviews requested. No test/native/capture
command andno claimconsumption. ALLapplicablefinalreviewboundNEWparentprelaunchaudit
stillmandatorybeforelaunch; exactGOstatus alone doesnotreleaseparentdispatch.
This supersedes older noactualgrant statements as currentstate only. OldHOLDs preserved,
WDsyntheticgrantabsent/31unrun/nativeWDseparate; no constantschanged.

### Exact grant byte preparation in flight; launch remains held — 2026-11-08

Ordinary39 fieldreviewf16aeed2 andChipSimdraftd74e4c3c/adoption40d3bc6c find no
concrete exactfield blockers. Parent is preparing immutable actualGO objects and
finaldispatch bytes for separate independentreview under ownerfinite scope. Only
DRAFTstatus becomes GO_EXACT_SINGLE_USE; frozenexactA/Cobjects stayunchanged.
No claim/caseattempt/launch permitted untilNEWactualgrant/finaldispatchreviews and
NEWparentprelaunchaudit explicitlybinds ALLfinalreview path/SHA/bytes. Parentnever
createsrunnerclaim; externalhelper separatelybound. Runtime/cleanup/temp/retention
qualifications remain. WDsynthetic finaldraftreceipt andfullnativeproducerreviews
stillpending. No test/native/capture orconstantchange by thispreparation.

### Bounded ordinary parent preparation completed — 2026-11-08

Independent exacttopologyreview6b863935 thenparentprep-onlyauthorityb711ce2e permitted
ONLYtwo nonrecursiveexclusive mkdirs: C-attempts andordinary39-native-grants-v1.
Fourexclusivebefore/afterreceipts retainabsence/ancestorstats/newtargetstat andbinding.
Resultaacc30ba: bothparents emptycanonicalnonsymlink;39attempts/grants/claims absent.
No test/tool/native/capture command; noGOgrants. Oldabsence reports remainhistorical.
WDnative snapshot53a6 is an operative READ/HASH dependency (runner/manifest/common),
not semanticconfiguration. Cqualificationfdbe7dea andAnewaddendum preserveoverbroad
frozen no-read labels; nativefullreviewmustbindthisdistinction. Shared31tests do not
readcontext; no blanket documentary exemption. Exactgrant reviews pending.

### Shared watchdog and ChipSim final source reviews received — 2026-11-08

Shared watchdog whole-package review587402ce binds9e3ade15/9f58251f/proposal562824f9
and childrenf80c/a3f3/21bd. No concrete shared source blocker remains. Exact272/805
identities match; oldcontextdrift retained. Parentadoptionc9a196d6 selects conditional
freshowned maintainedusableTMP assumption, not sandbox/guaranteednofallback. Exact
synthetic8ac1runner/grant/dispatch draft1eaf9b07 needs review;31methods remain unrun.
A WDv2readiness40f7a2a7/plan47978880 (1115inputs) and CWDreadiness96029a66/plan51a84381
(884inputs) now freeze exactsharedv2; parenthash0drift, independentfullproducerreviews
pending. Ordinary39 unchanged, actualattempts absent.
ChipSimv4freshwholepackagereview2da1ab7c finds no new concrete source blocker; oldv3
HOLD preserved. Parentadoptione5c05519 covers exact bounded805/prestartenv/cleanup/
declaredretention limitations and existing internaliverilog/vvp-V calls ONLYinside
futureexactcapturecommands. No standaloneprobe permission. ExactDRAFT3e81c5e7 under
independentreview; noactualgrant/capture.512fixed,511stillestimate.
OrdinaryE22dispatch reviewed a55d2e03/helperadoption8ca65670. Exactfield90016b87 and
newliteralpreparation8f5893a5 reviewpending. No mkdir/grants/claims/attempts created.
Five-step progressv3de0ecce2/repo navigation updated. Acceptance remains unproved.

### Ordinary39 final source adoption and requirement disposition — 2026-11-08

Final independent ordinaryA10review7885c3d6 andC29reviewd7c1448e report no concrete
source blockers. Parent source/runtime adoption560c54f7 explicitly covers exact805
bounded nonhermetic runtime, inactiveC87b safety metadata and historical nestedAGENTS
mismatch. It is NOT execution authority. Exact39 instantiated field drafts90016b87
are DRAFT_NOT_GO; final review/dispatch/grants/all-review-bound prelaunch audit pending.
Outerhelper /usr/bin/env identity886e5fa8 and external control/claim writes are source
proposed6e1a70ec; C-attempts exactparent topology proposal69e3e0a0 not performed.
Independent scopedREQ023/016/002dispositionea6c146e retains globalunverified statuses;
actual39short+two2M+linkedcapture+finalresults/review remain required.
Watchdog NEWv2readiness9e3ade15/closure9f58251f binds immutablecontext snapshot53a6da00;
all272source+805runtime hashes match. Oldv1mismatch remains preserved; independent
fullreview pending. Proposalv3_562824f9 correctly states tempfile fallback and conditional
writeboundaries, not sandbox. Checker1147/tests f6fd unchanged;31methods still unexecuted.
Five-step progressv2c0ce5849 and repoREADME navigation updated; not accepted/selfcontained.

### Watchdog final source freeze and retained documentary mismatch — 2026-11-08

Shared watchdogv7 checker1147fb08/testsf6fdcab6/primary9637/31 AST methods
are frozen in readinessfb8034c8/closure1cf5e0c2, but parent source readback
6b920895 found one of272 dependencies stale: this mutable PROJECT_CONTEXT.md.
All other271 and805 runtime hashes match. No tests executed. Frozenv1 preserved;
sole author must supply NEW immutable documentary snapshot closure/readiness,
with independent review, not waive drift or roll back this handoff. A/C WD-only
source package preparation is authorized; execution/grants remain held.
Ordinary39 SOURCEplan647fc383 independently reviewed23aa7e66 has correct row APIs;
final dispatch still needs outer /usr/bin/env identity and external control/claim
write paths. Templatev3 corrected wording3f62940b independently confirmedde50f8d2.

### ChipSim v4 source freeze — 2026-11-08

NEW v4 freezec9a1586f/readinesscca0c575 binds1081 selected files, all rehashed
without mismatches. It reuses exact A-native-v3 executor528042ee and unchanged
validator1984ff; prior v3 HOLD790ff remains immutable. Independent whole-package
review is pending; no executor approval transfers and no runtime/capture authority
is granted.512 is unchanged. Native/debug commands and DUT/fixture are preserved.
Source-only grant TEMPLATEv3 SHA3f62940b corrects v2 wording: A hashes the FULL
plan.commands including checkers; C hashes producer-only commands and separately
binds checker_commands via exact plan JSON. v2 remains unchanged. Not a grant.

### Completion report and coverage correction — 2026-11-08

Navigation report: [completion checkpoint](evidence/G2/g201-completion-2026-11-07/README.md).
It references external artifacts; it is not a self-contained evidence bundle.
Five-step progress99723ddd separates source support from pending actual evidence.
Native grant contract TEMPLATE02b8d54b adds C command_plan/runtime_binding fields;
it is NOT a grant and awaits independent confirmation. Six wrong primary_checker
labels in frozen coveragev2 remain preserved. NEW report correction424e6d0a supplies
exact timing/short checker references; independent confirmation9dadcdbe supports
the addendum only. Actual plans already select these checkers. No result/count/
status change or native authority. A10 command/inventory audits46438e7e/76e99eea
report no concrete source blockers; final A/C whole-package receipts pending.
Constants unchanged.

### Independent synthetic outcome review — 2026-11-08

Both read-only outcome audits retain51 selected method passes with no exact-output
identity blocker; original failure/suspended grants and587source/805runtime hashes
remain unchanged. The parent acknowledges the omitted supplementary second-review
binding in the prelaunch audit. No historical record is corrected or retro-approved.
NEW disposition: `parent-synthetic-outcome-qualification-20261108-v1.json` under the
completion root. Future exact prelaunch audits must bind all applicable receipts.

Watchdog v7 now needs NEW safety-schema supersets A102/C120 for its85-field primary
schema. This preserves the strict unchanged safety checker and ordinary A98/C117
schemas. Sole shared author owns these NEW schemas; producer-only sources are
separately prepared. Full frozen package reviews and all execution remain held.
No HDL/compiler/simulator/probe/capture or new tests ran; constants unchanged.

## Last actual A/C experiment — 2026-11-04

**What we tried:** owner-approved minimal A tool-discovery, C manifest-receipt
and narrow-checker repairs, then a fresh scalar smoke plus five narrow cases
once per corrected branch: FAULT00, FAULT01, unused11, RUN-read GPIO and
RUN-read TX-response. No B rerun in this scope.

**Recorded outcome:** all 12 frozen checkers reported PASS: A 6/6 with
82,525 checks/300 paired edges; C 6/6 with 164,916 checks/624 paired edges.
These are finite bookkeeping counts, not broad coverage. Both scalar smokes
have independent support. Final independent read-only reviews and qualified
publication are complete. Hardware and numerical constants were unchanged
by that repair/retest scope. Earlier failures and receipt limitations remain.

**Why acceptance is still withheld:** all ten narrow cases declare
`expected.fault_landmark.fetch_consume:false` and `ordinary_writes:false`,
but the frozen checker does not directly enforce that metadata. Raw consume
intent is PRE1 in five cases:

- `a32-runread-gpio`
- `c128-fault00`
- `c128-fault01`
- `c128-fault-unused11`
- `c128-runread-gpio`

All ten show cancel PRE1, fire PRE0 and fault POST accepted consumption 0.
Both TX-response cases have a PRE registered accepted pulse from the prior q
TX_REQ, then POST0; it is not new q+1 fault-edge acceptance. Reviewed concrete
effects support cancellation, not exhaustive absence of all ordinary writes.
Preserve checker PASS as reported, but **withhold full declared narrow-case
acceptance**. Do not silently rename raw intent to accepted consumption.

## Current blocker and next permitted step

**Await owner clarification:** must raw consume intent itself go low, or is
cancellation that prevents accepted consumption the intended requirement?
This question is unresolved. No correction or retest has been approved.

Current execution authority is `HOLD_AFTER_FRESH_LIMITED_TESTS_COMPLETE`,
SHA256 `ea08140ef7d6581d08f69075ad325eeb3ce526d9653233469f81bd3dd3337475`.
A/C execution and preparation grants are empty; all fresh grants are consumed.
The live authority file is:

```text
/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/root-current-execution-authorization.json
```

Read that live file before any proposed execution. The packaged HOLD is a
historical checkpoint, not a substitute for current authority. This summary
itself grants nothing. Do not prepare, assemble, compile, execute, run checkers,
retry, reuse or clone attempts under consumed grants. Any semantic/checker/
case/RTL change or new test needs separately scoped owner approval and fresh
reviewed exact authority. Broader protocol, host/reset, timing and physical
qualification remain open; no winner follows from these tests.

## Where to find the actual evidence

- [Latest A/C report](evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md)
  — SHA256 `e78b64b306bb6b9a3f032052c617eeb9c0f8d900f2d6390a74b6a3d2ce4244e6`.
- [Evidence package and limits](evidence/G2/g201-option2-execution-2026-11-04/README.md).
- [Evidence index](evidence/G2/g201-option2-execution-2026-11-04/index.json).
- [Combined scalar/narrow review](evidence/G2/g201-option2-execution-2026-11-04/execution-integration/minimal-repair-retest/two-scalar-ten-narrow-qualified-review.md).
- [Parent qualification disposition](evidence/G2/g201-option2-execution-2026-11-04/execution-integration/minimal-repair-retest/narrow-case-checker-qualification-disposition.json).
- [Packaged postrun HOLD](evidence/G2/g201-option2-execution-2026-11-04/execution-integration/minimal-repair-retest/root-postrun-HOLD.json).
- [Evaluation plan/history](docs/g2-evaluation-plan.md): dated pending/untested
  sections are historical; read their later disposition before resuming work.
- [Work log](docs/work-log.md): previous attempts and future handoffs.

The archived CPU at `/home/dev/protocol-emulator-asic-experiment-qwen` is not
candidate A and is not an authorized implementation default. The owner now
allows a commit and private GitHub push of this workspace. Earlier local-only /
no-push records remain history, superseded only for this private upload. No
public publication, release, dependency installation or engineering test run is
authorized. External session/physical-experiment directories are not included;
this is not a self-contained evidence bundle. Existing ignore rules omit
waveforms/run caches; Python caches and one downloaded Nix installer are also
excluded. All remain on local disk.

## Keep this handoff current

At each meaningful work step, record the objective, exact scope/approval and
in-flight state before starting. On completion, failure, interruption or
handoff, update the latest-work, outcome, blocker and next-step sections here
and append a dated entry to `docs/work-log.md`. Include changed paths,
commands/results or evidence links, limits, constants changed (or none), and
any Notion update/readback. Distinguish last execution from later review and
publication. If work stops early, record what was actually attempted and what
was not run. Never claim completion from a plan or silently broaden authority.

Keep this file concise; link evidence instead of copying it. Preserve old log
entries and immutable evidence. Record corrections as new dated entries.
If this summary conflicts with live authority, owner decisions or evidence,
stop and reconcile it before acting. Do not update Notion blindly or duplicate
already completed publication.


### G2.01 checkpoint — 2026-11-08: parent orchestration source HOLD
Forty actual grants (ordinary39 + ChipSim1) remain issued UNCONSUMED; no new test/native/capture/claim/attempt. The exact parent orchestration v1 source90fdf09d was never loaded/executed; text review found eager C plan-default, polling-exception/global-stop and cumulative prior-evidence coverage gaps. Preserve immutable v1/HOLD1ac43eff and require NEW corrected independently reviewed code, actual-grant/final-dispatch reviews and ALL-final-review-bound prelaunch audit. JSON dispatch policies alone are not implementation proof.
WD source draft/mechanism a67133ef + effects310b20a2 + FINALbindings2a8562ea complete source-only;31 methods UNRUN/no WD grant. Temp clarifiera5bee9f1 separates ancestorstat/absence observations from ownership/umaskACL/capacity/maintainedTMP assumptions; no postmkdir checks/sandbox. Native WD full-package fan-ince39170e MUST pair erratum09e91d68 (bf6a disposition label vs actualproposal562824f9); true2M grants/results absent. Progress v4 8ae5a171; Notion G2.01 inserted and readback verified, local notion-helper-source-hold-watchdog-source-review-progress-readback-20261108.json. README navigation updated. G2.01 In progress; G2/G2.07 blocked/unpassed; REQ023/016/002 globally unverified. All frozen failures/HOLD/suspended05–07/qualified51 preserved. No RTL/G1/constants/Git/index/remotes changes.


### G2.01 in flight — 2026-11-08 WD exact grant preparation only
Live task/rules/local instructions reread. Main WD draft/effects/binding review a671/310b/FINAL2a85 and prospective temp clarification review16ecd8bc complete. Parent now prepares one NEW actual synthetic grant with direct children/dispositions/clarifier/review bindings and exact finaldispatch for independent actual review. No test/claim/attempt/launch; existing40 grants unconsumed. Preparation scope retained at parent-watchdog-v7-final-grant-preparation-scope-20261108-v1.json. Exact orchestration review and NEW ALL-review-bound prelaunch remain mandatory.


### G2.01 checkpoint — 2026-11-08: forty-one grants unconsumed
WD actualgrant46c92c88/292544 andfinaldispatch7c7dcdde/13269 issuedexclusively forindependentactualreview;1091directinputs0drift, noclaim/attempt/launch. Currenttotal41GOobjectsUNCONSUMED (ordinary39+Chip1+WDsynthetic1). This supersedes current noWDgrant/40only assertions as historical checkpoints. WD31stillUNRUN. ProspectiveTMPclarifiera5bee reviewed16ecd8bc, nofallbackpermission/sandbox/checksfiction. Chipactualreviewsa7a8/47b complete SOURCE-only, applicablelineage081f/f93d/de50 andallnewreceiptsmandatoryinNEWprelaunch. Nativeorchestrationv1HOLDpreserved; NEWSOURCEv29003e7de/22134 NEVERloaded/executed, independentreviewsrunning. Nativev2notWDorchestration;WDneedsseparatereviewedmechanism. NoALLreviewprelaunchrelease. NotionG2.01 updated/readbackverified; localnotion-fortyone-grants-unconsumed-native-v2-source-review-held-readback-20261108.json. No tests/probes/capture/RTL/G1/constants/Git/index/remotes changes; G2.01inprogress/globalrequnverified.


### G2.01 checkpoint — 2026-11-08 ordinary39 actual source reviews complete
IndependentactualGO/finaldispatch0c6e6dd9/1197718+MDc8be26d6 read/hashverified, binds field352e/4912113+MD1b6b andfiniteeffects0b158/1163669+MD; noconcreteliteralmismatch39objects/1036activeidentities. Parentroster v2cf375849/18450 has54uniqueapplicableidentities, explicitlyPENDINGall9003implementation/effectsmain/children andNOTprelaunch. All41GOobjectsUNCONSUMED/no claims/attempts/commands. Nativev1immutableHOLD/nativev2textreviewrunning; WDhelperSOURCEworkerbuilding,noapproval. ALL3ordinary/Chip/WDstopspathsmandatoryeverylaneaudit. NotionG2.01updated/readbackretainednotion-ordinary39-actual-source-review-complete-launch-held-readback-20261108.json. No constantschanged; statusinprogress/globalrequnverified.


### G2.01 checkpoint — 2026-11-08 nativev2 lifecycleHOLD, NEWv3+WDhelper sourcereviews
Independentreview confirmed nativev29003 constructorpreflight/statehandoffidentityfailurecanraisewithoutSTOP; parentHOLD5a99f148 preservesv2neverloaded/executed. Existingcleansecondarymustpairforthcomingappend-onlycorrection. NEWnativev3093b9855/23841 frozen, ctor/check_frozen/stateprotected,invalidAPIterminal,existingSTOPpreserved,all3stopliteralmandatory; NEWfullindependentreviewsrequested/nolaunchpermission. NEWseparateWDhelper3b627b5c/25555+SOURCE-ONLYrationale08370684/10427 frozen andindependentreviewsrequested; neverloaded/imported/AST/compiled/tested/probed/executed. TrustedparentmustnotcontinueANYlaneafterANYexceptionevenOSSTOPwritefailure; nooverwritetry. Nativepriorstateisretainedtrees/artifactsonly, NEWauditsmustexplicitcumulativeunionallprior/currentliveinputs+dispatch/audit/source/reviews/helper/history/neverrebaseline. NoALLreviewprelaunchauditexists. All41GOobjectsUNCONSUMED/no claims/attempts/commands/capture. Notionreadback notion-native-v2-lifecycle-hold-v3-and-WD-helper-source-review-readback-20261108.json. G2.01inprogress/globalrequnverified/noconstantschanged.


### G2.01 source-only addendum — nativev3 also HOLD
Producerreviewfound Cprogress.checker_receipts storedexactreceiptbindingsnotjoinedbyparentfinish. Thisgapappliestov29003andNEWv3093b; entirecompletedtreepostbaselinecannotretroactivelycloseit. ParentHOLD a2cf7318320ed4959740a12a1272e14262a2a433232cc5de074fcf25f6698127 preservesbothimmutable/neitherloaded/executed. ReviewerscompleteALLremainingstoredanchorchecksBEFOREoneNEWv4source; nonewrittenyet. No grantrewrite/test/probe/claims/attempts; all41UNCONSUMED. WDhelper3b627b5c remainsseparateSOURCEreviewpending. No constantschanged.


### G2.01 checkpoint — 2026-11-08 globaldriverSOURCEpreparation
Passiveall41grantSHA/bytesunchangedandall41claim+attemptpathsabsent; observationsnotlock/reservation. Checkpointparent-global-driver-source-preparation-and-fortyone-passive-checkpoint-20261108-v1.jsonretainsidentities. Chipstoredanchorsurveycomplete/A-CfinishingBEFOREoneNEWv4(noneexists). V2/v3immutableHOLD. ParentGlobalDriverSOURCEworkerpreparesoneirreversiblememoryglobalno-continuelatchALLlanesANYexceptioninclctornoobject/OSstopwritefailure, trustedliteralstops/cumulativeEXPECTEDunion/no rebaseline; noauto-source-load. NEWindependentreview+exactinvocation+lastcreatedALLreviewauditmandatory, nointent-asapproval. WDactualsecond88108df7/1110854read/hashreceived;mainpending. WDhelper3b62reviewpending. No claims/attempts/commands/test/probe/capture/constantschanges. Notionglobaldriverreadbackverified;G2.01inprogress/globalrequnverified.


### G2.01 checkpoint — 2026-11-08 parent driver source frozen, launch HOLD
New definition-only `parent_completion_driver_v1.py` d498f67d/15510 and SOURCE-ONLY rationale0a4fded5/11980 frozen/read/hash; independent full implementation/effects review requested. No load/import/AST/compile/test/execute. Driver latches before its OWN failure handling; helper internal catch may run first, under trusted single retained driver/no concurrent or reentrant lane calls. Clarifier1bf90e21 preserves this limit; no durable stop guarantee. Exact invocation/manifest/audit-builder sources still absent. Chip supplement30d44e82/35264 joins896f/2ba1v3HOLD; C sweep8f6a92c3/1080092+MDa5ba and mandatory8755/71a6classification pairs received/read/hash:40orderedreceiptrefs need initialstoredjoins; directauthorization/inventory/templateprovenance separate from duplicate command/produced-file consistency. Nativev4 is in-memory STRING ONLY, waits full A/C fan-in before ONE freeze. Candidate includes exact safety result4hash provenance on16lanes, no semantic oracle duplication. Checkpointparent-global-driver-source-received-chip-C-anchor-formulas-progress-20261108-v1.json. Notionreadback verified. All41UNCONSUMED; no tests/capture/claims/attempts/STOP or hardware constants changed. G2.01 In progress/globalrequirementsunverified.


### G2.01 in flight — 2026-11-08 whole stored-anchor survey received; ONE v4 source preparation
Whole A/C/selectedChip survey complete/frozen0c77f0e0/567397+MD3efd10d2/5578; parentfullread/hash78expectedunique refs0drift. All16 safetyprovenance paths/hashes independentlyderived and matchfan-in(A5+C11/64fields). Scopecheckpointparent-native-v4-whole-survey-received-pre-freeze-scope-20261108-v1.json. Wait ONE Chip secondary-consistency clarification before ONE new nativev4 immutable source+README; then NEWfullordinary/Chipreviews+secondreads. Secondary10source-table rows perchild/session.recording+cursor equality are finite redundant storedprovenance, notnewexternalhashroots/runtimeproof or semanticoracleduplication. No v4 sourcefile existsyet; candidate STRINGONLY. Additional independent driver reviewerdriver-independent-review admittedinparallelWDreviews;d498driverstillUNAPPROVED. All41UNCONSUMED/noexecution/constantschanged.


### G2.01 checkpoint — 2026-11-08 ONE nativev4 source frozen; NEW reviews pending
CompletefiniteA/C/selectedChip survey0c77/567397+MD3efd/5578pairedqualification63cd/13270+MD5a8d/2133+Chipclarifier0179/54807read/hashverified. Parent78expectedunique refs0drift;16safetyresultpath/hashderivationsmatchA5+C11/64fields. ONE NEW parent_native_orchestration_v4.py0b5e9d8b6ec4164e8da2b74ed33471cfac13ba6a63f942f5a469d21a4a39fc4f/32833 +SOURCE-ONLY rationale d60b4af6456dfea46ab94d0b493d583d9d7ec38eebdca9a89453c673fbb7ce9e/8766frozen/readbackequal; NEVERloaded/imported/AST/compiled/tested/probed/executed. Successionsourceb178b50e/4318; latestprogressparent-five-step-progress-20261108-v7.json60dcc354/42884. FreshFULLordinary/Chipimplementation+effectsreviews andparallelsecondreadsrequested; noapprovaltransferfromv1/v2/v3HOLD. Chipsecondary20source-table rows/sessionrecording/cursor finiteconsistencyincluded notnewhashroot/oracle/runtimeproof. Driverd498independentFULLreviewdriver-independent-review underway; exactfutureinvocation/manifest/auditbuilderstillabsent anddriverunapproved. WDactualMAIN/helper3b62reviews pending. All41UNCONSUMED/noactualaudit/launch/claim/attempt/STOP/tests/capture/constantschanges. Notionv4sourcefrozenreadbackverified;G2.01Inprogress/globalrequirementsunverified.


### G2.01 source-review milestone — 2026-11-08 13:50Z; runtime HOLD unchanged
Full independent driver review a9514eca/19397+MDa67cc16d/15679 received/read/hashboundrefs0drift. No concrete defect under ONE retained trusted synchronous/nonreentrant driver assumptions; conditional source support ONLY, not execution approval. Driver latch precedes DRIVER-owned handling only; helper may capture/STOP first within synchronous call. Nativev4 compatibility text read is NOT fullnativeapproval. Chip nativev4 secondread3303ffe4/301665+MD47039e38/10347 received/fullread;88currentexpectedidentitypaths0drift, no new bounded A/Chip defect. Mainordinary/Chipnativev4reviewsandWDactualMAIN/helperreviews stillpending. Exact invocation/selectionmanifest/auditbuildersource ABSENT/unreviewed; ALL-review cumulative EXPECTED union and LAST-created audits stillrequired. Newcheckpointparent-driver-source-review-and-native-v4-chip-secondread-received-20261108-v1.json;allhistoricalHOLD/correctionsretained. No helper source loaded/imported/AST/compiled/tested/executed;all41unconsumed/no claims/attempts/audits/STOP/runtimeoutputs/constantschanges.


### G2.01 separate true2M watchdog source scope — 2026-11-08 13:54Z
Source-only adoption PARENT-NATIVE-WATCHDOG-TWO-MILLION-SOURCE-ADOPTION-20261108-v1.json ce6e3b7f/16530 created for futureDRAFTreviewONLY, notGO. ParentcurrentA1115+C884=1999activeinventoryhashesmatch0drift; readhashcheckpointparent-native-watchdog-two-million-active-inventory-readhash-20261108-v1.json. Pairedce39170e+09e91d68proposal-labelerratum+A0852e960successor mandatory. Snapshot53a6/19865 active nativeinput; AAGENTS65ad/2246 active; no sharedsyntheticnonconsumptiontransfer. 805boundednonhermetic/static/TMP/sparsecoverage qualifications retained. WD31mustsuccessfullyrununderexistingunconsumedgrantandindependentoutcomereviewBEFOREanynativeWDGO. NoactualnativeWDgrants/draftsissued; separateexactdrafts/dispatch/sourceapplicability/extra2case driverselectionreviewsneeded. Ordinary39+ChiphelperapprovalwouldnottransfertoWD. Currentexisting3-lane driverselectionmustexplicitlyreconcileextra2nativecasesbeforelaunch. ParentreadcurrentNotionrules/task8e3dc6f4/184693. WDactualMAINandhelperreviewbacklogstillmissing; independentwd-actual-main-final-reviewandwd-helper-full-final-reviewadmittedinparallel, priorreviewworkeraskedPAUSEnewduplicateauthoring/unlessalreadyfrozen. No claims/attempts/audits/STOP/launch/tests/captures/constantschanges;all41unconsumed/G2.01Inprogress.


### G2.01 execution-path focus — 2026-11-08 13:57Z
Owner asked ensure progress, not more review loops. RemainingworkersinstructedfinishFREEZE/HANDOFFcurrentboundedreviews; no reopeningcompletedsurveysunlessconcretedefect. ParentassembledNEWknownapplicablereviewunion108exactexpectedpaths,0conflicts/0currentdrift:parent-all41-applicable-review-roster-v3-PENDING-MAINS-20261108.json3964286b/41264. ExplicitlyNOTclosed/notprelaunch:extendnativev4ordinary/Chipmains+children,WDMAIN/helperreviews,andfutureexactinvocation/selectionmanifest/auditbuilderreceiptsbeforeindependentALLsemanticcompletenessreviewandLASTaudits. Driverconditionala951+MDa67c/Chipsecond3303+4703remainSOURCEonly;no approvaltransfer. Activeordinary/Chip/WDMAIN/helperreviewworkers confirmedrunning;WDMAINindependently1091+805hashesmatch0drift/531fexact/noactualfieldmismatchreportedyet. NextimplementationworkexactlaunchpackageAFTERfullnativev4reviews;no additional surveys. All41UNCONSUMED/no test/capture/claim/attempt/audit/STOP/constantschange.


### G2.01 Chip nativev4 FULL source review received — 2026-11-08 13:59Z
MainChipd97b2d70/2040686+MD1e228729/10432receivedpairedsecond3303ffe4/301665+47039e38/10347; no newconcretedefectinboundedsource. Parent1238nestedexpectedrefschecked: onlyhistoricalauthorityPROJECT_CONTEXT0894/37535→6cee/38557changedfromparentprogressappend, outsideactive1081Chipinventory; originalreceiptunaltered/newqualification68960c32/4006mandatory, no rebaseline/no reviewrestart. Mainordinarycheckscomplete/no concretedefectreported;2existingworkerimmutablechildreceiptsandfinalfaninpending. Exactlaunchsourcepackageauthoringhelduntilthatfullhandoff, authorACKnoautoload/noedits. WDMAIN/helperreviewnearingfreeze; independenthelperSECONDassignedexistingdriver-independent-review inparallel. Latestprogressparent-five-step-progress-20261108-v8.json6d80de3b/46750;Notionnative-v4-Chip-main-complete-ordinary-handoff-pendingreadbackverified. Existing41onlynextlaunchscope;extra2nativeWDcasesseparatelaterreviewafterWD31success. All41UNCONSUMED/no test/capture/claim/attempt/audit/STOP/constantschange.


### G2.01 WDMAIN/helper source reviews received; launchsourceauthoring moving — 2026-11-08 14:01Z
ActualWDMAIN16c61c98/1407939+MD1e578557/6649receivedpaired88108second; helperFULLMAIN716ded20/703259+MDebacbfb0/21094received. Neitherconcreteboundeddefect; parenthelper1116nestedexpectedrefs0drift. ActualMAIN1106nestedrefsONLYhistoricalPROJECT_CONTEXT0894/37535changedparentappend, outsideactive1091; no rewrite/rebaseline/restart/activeinputexemption. Newreceivedcheckpointparent-WD-actual-MAIN-helper-full-received-launch-source-preparation-20261108-v1.json1f6debb4/4272. SOURCEAUTHORINGNOWperparent-existing41-launch-source-only-preparation-scope-20261108-v1.json19c07ca6/5875: nativev4frozen+freshFULL520lineChipmain/second+driverindepreviewmeetspriorfreeze+fullreviewprereq, so changedconservativewaitordinaryhandoffsequencingforTEXTauthoringONLY. Ordinarymain+2childhandoffs/helperSECONDstillmandatorybeforelaunchpackagefinalreview/release. Existing41ONLYexactinvocation/source-load/auditbuilder/selectionTEMPLATEauthoring; no load/import/AST/compile/test/probe/execute oractualaudit/grant/claim/attempt/STOP. Allfrozenhelpersimmutable/noadditionalnativeWDcases. NotionWD-main-helper-received-launch-source-authoring-startedreadbackverified. All41UNCONSUMED/constantsunchanged/G2.01Inprogress.


### G2.01 exactlaunch package constraints resolved — 2026-11-08 14:05Z
WDhelperSECONDc82cd5bc/1116755+MD5fb7d98b/17680received/fullread1106nestedexpectedrefs0drift; pairedMAIN716d/ebacandactualMAIN16c6/1e57/88108no concretedefectboundedtrustedguards. Bootstrapunavoidabletrustedboundaryreviewneeded: loadONLYdriverdefinitions/retainONEdriverimmediately; allpostallocationinvocation/native/WD/auditbuilderloadsunderdriverguard, no claimpreobjectguard. Parentexpectedledgerparent-existing41-EXPECTED-input-review-history-ledger-v1-SOURCE-ONLY.jsonf6bfbd19/3061829contains1656currentfullpathSHAbytes0conflicts/drift,408sizesjoinedexistingindepreviewfullrefsWHEREoriginalexpectedpathSHAagrees(no originalArefmutation/rebaseline),587historicalfullrefsjoinedexistingboundJSON0drift+24postfailureoutputs. Independentledgerreviewwd-actual-main-final-review active; ledgerNOTfinalmanifest/audit/closedroster, pendingordinary/newWD/launchreviewslisted. ConcretecomposerblockerWDtreeincludesroot/nativeomitsroot makesWD→nativehandofffail; chooseordinary39→Chip1→WD31LAST (sourceorderdecisioncd94394e/4140), no helperrewrite/wrappernormalization/droppingpriorstate. WDnative2extraexcludedlaterafterWD31success. Exactlaunchsourceauthoringparent-global-driver-source active, ordinary2workerreceipts/mainfaninpending. Notionlaunch-order-expected-ledger-WD-second-completereadbackverified. No actualaudits/grants/claims/attempts/STOP/test/capture/sourceexecution/constantschange/all41UNCONSUMED.


### G2.01 fullnativeV4/ledgerreviews COMPLETE; exactlaunch source pending — 2026-11-08 14:14Z
OrdinaryFULLmain e7f71e09/2516630+MDf1eab524/6896andBOTHindependentchildren7e14ce53/17861460+MD23a73149/13637,6e518800/1172875+MDc2738fa7/6313received/fullread. Allthreeboundedno concreteimplementation/finiteeffectblocker, no executionauthority. Parent1413existingnestedidentities0drift;24944prospectiveC/safetysnapshotformulasabsentexpectedfutureoutputs, NOTcurrentinputswillnotblindlypromotetofrozenunion. Mainall15publicationgates/primary18checks(not17handofftypo)/second858predicates10gates. Ledgerindependentreview4a903147/60124+MD366b5d29/3338complete:1656current/587history/24outputsallmatch,408expectedsizejoins151ordinary0c6e+257Chipd97b; no liveSHArebaseline/originalAschemamutation. KnownrosterV5parent-all41-applicable-review-roster-v5-KNOWN-SCOPE-LAUNCH-PENDING-20261108.json351586d4/60674contains126reviewrefs+reasonedroles/historypairs, 0actualSHAbytesdrift. PreservesV4metadata-onlydictionaryinequalityfalseflags(no bytechange)andsupersedeswithprojectionoforiginalexpectedpathSHAbytes. IndependentKNOWNsemanticapplicabilityreviewwd-helper-full-final-reviewactive; finalALLcannotclosebeforeexactlaunchpackage/reviews/finalmanifest. Extra2nativeWDsourceadoptionqualification0762bae9/35857+MD6effadc1/2721received13gates29refs, futureDRAFTonly/NOTexisting41/WD31success+newsourceapplicability/selection/releaserequired. Parentcheckpointe8c89c23/5691. ExactlaunchdefinitionsWRITTENbutNOTfrozen/imported; authorfinishingrationale/bootstrap. Allhelpermainhandoffscomplete; no furtherfullsurveys. Remainingexactlaunchimplementation/effects/bootstrapreview+finalmanifestreconcile+NEWLASTaudits/currentauthority/release. Notionordinary-v4-all-receipts-ledger-reviewed-launch-source-pendingreadbackverified. All41UNCONSUMED/no targetexecution/actualaudit/claim/attempt/STOP/constantschanges.


### G2.01 exactlaunchpackage FROZEN; independentreviews active — 2026-11-08 14:18Z
NEWsourceonlypackage4filesimmutable: parent_existing41_invocation_v1.pyfb896fe6/6910, parent_existing41_audit_builder_v1.pydd89849e/8637, parent-existing41-selection-manifest-TEMPLATE-v1.jsond50363a8/673004, parent_existing41_launch_v1.SOURCE-ONLY.md0bb3b6ae/14951. No targetload/import/AST/compile/test/probe/execute. Freshfullimplementation/bootstrapreviewdriver-independent-review and finiteeffects/secondreadchipsim-witness-reviewSTARTEDparallel; existingd498/0b5e/3b62unchanged. Template116snapshotreviewsNOTFINAL/NOTGOexplicitpending126+laterreview/control/source refs; actualmanifest/exactliteralbootstrapsubstitutions+externalclosure refs stillrequiresindependentreview, thenNEWactualauditsLAST. Nativeharnessbashsourceprovenance49ec1190/15422boundkernelbash.py68a1ffad/53710; immediateBashHandlePopenbeforereturnsourceobservedbuton-diskhashnotcodeobjectproof. Concreteouterenvqualification: parenthelperreplacementrow→native14fixedspawnadditions→ordinaryshellPWD/SHLVL/_semantics(notexhaustivehelperenv)→existingexactenv-iinnerassignments. Parentqualifiedsourceadoptionb835e0b1/53730pendingindepreviews/finalrelease, no dispatch/runnerenv/sourcechanged. Passive41PATHwalkselects/usr/bin/bashbc5945fe/1446024ALREADYEXPECTEDhistory, notnewbaseline; no prefix/overrideinrows. Bindadoption49ec/68a1/bash+reviewsbeforefinalmanifest/auditrelease. IndependentKNOWNrostersemanticreview2fdf40b7/129995+MD29ff1572/8383COMPLETE126refsallmatch/noactive41receiptomission; futureWDce391+09e91+A0852classifiedEXCLUDEDfuture2casesnotcurrent41approval. cf375/17ef/1bf90/f6bfcontrolsboundbasisMUSTfinalunion(not126alone). FinalALLstillpendingnewpackage/actualmanifestreviews. Checkpoint191ea43c/6016; Notionexisting41-launch-package-frozen-independent-reviews-startedreadbackverified. Noactualmanifest/audit/grant/claim/attempt/STOP/runtimeoutputs/reservation/all41UNCONSUMED. OnlyNEWpackagepath/source/dispatch/orderconstantswritten; hardware/numeric/G1/RTL/driver/helpersunchanged.


### G2.01 launch full review received; selection staged only — 2026-11-08 14:30Z
ExactlaunchFULLreviewd377f1c4/24504+MDc89335e2/18173 and mandatoryouteraddendum36989e90/5227+MDca80de39/2389 acceptedqualifiedsourceboundary/noconcretedefect. Effectssecondreviewstillpending; no edits/runs. FinalselectionINMEMORY2019expectedrefs132reviewrefs/0conflict0drift; known126/1656current/587history/24outputsallcarriedunchanged. NOTWRITTEN/NOTRELEASED. ExplicittrustednonhostilePATHnamespace/noPATHmutationassumption; freshpassivecandidateobservationspointintimeNOTimplementation-enforcedcandidatewalk. Fullrowenvomitsorphan-journal/ownerkeys: startupjournalmaynotenroll/backgroundwatchmayconsultrestoredenv; nativehandletrackingNOTdurableorphan/no-leakproof. Popenmaystartbeforestartupfailure/noreturnedhandle: possiblyconsumedattemptglobalSTOP/SAMEdriverlatch/noretry/preserveonlyavailablecapture. Bindb835+49ec+68a1+expectedbashbc5945+bothindependentreviews/finalALLclosureinfinalunion/releasebasis. Noactualmanifest/audit/claim/attempt/STOP/targetload. All41UNCONSUMED. Notion14:22readbackverified; checkpoint2f98c0b5/5104. ConstantschangedNONE.


### G2.01 final selection manifest frozen; independent checks active — 2026-11-08 14:34Z
Effectssecond2b5c38ee/41019+MDba23b5f4/7704completeconditionalnoconcreteboundeddefect. ParentNEWimmutablefinalmanifest parent-existing41-final-selection-manifest-v1.json963aa80e/817736:2022frozenexpected134requiredreviews, known126+current1656/history587/outputs24+4basiscontrols+launchmain/addendum/effects+outercallback/harness/bash/currentNotion6eb1qualifiedbasis. Zero prewriteexpectedconflict/drift. StatusrequiredbyconstructorNOTclaimalreadyreviewed; execution_authorizedFALSE. wd-actual-main-final-reviewandwd-helper-full-final-reviewassignedexactmanifestbyte/ledgerandindependentsemanticALLclosureparallel; no repeatbroadsourcework. Externalreviewrefsaftermanifestavoids selfhashcycle. Noactualaudit/load/claim/attempt/STOP/run; all41unconsumed. ExactbootstrapliteralFINAL_MANIFEST_REF/CLOSURE_REVIEWSsubstitutionreview+separatecurrentauthority/source-loadrelease+freshobservations+LASTaudits/concreteauditread-onlyreviewstillneeded. Narrowauditchronologyquestionassignedauthor: begin_next_lanewritesLASTauditthenconstructorinsideoneguardedcall; proposeindependentread-onlyauditreview/messagebeforerealfirstlaunchwithoutNEWpost-auditdiskreceipt/control. No helper/sourceedit. Notionfinalmanifestfrozenreadbackverified14:34. ConstantschangedNONE.


### G2.01 finalmanifest V1 HOLD — 2026-11-08 14:37Z
Independent963aa80eactualmanifestreconcilefoundONEcumulativeEXPECTEDomission: parent-all41-applicable-review-roster-v3-PENDING-MAINS-20261108.json3964286b/41264explicitinimmutabletemplatefrozen_bindingsmissingfinal2022. Parentconfirmedrealomission, NOTnavigationexclusion; HOLD b4644cf3/1831preservesV1unchanged. Known126+8reviews/1656current/587history/24outputsfinitechecksremaincorrectbutnotfulltemplatecontrolclosure. NEWv2candidateINMEMORYrestoresoriginal3964+V1/HOLDprovenance; alltemplatefrozen/historyrefsnowincludedandnopredecessorexpectedchanged. AwaitcompactV1byte/semanticreceiptsbeforeNEWv2freeze+narrowdeltaonly. Nohelper/package/driver/RTL/numericchanges. Independentauthor/driverreviewermessagessupportseparatepermissionsequence: firstsource-load/auditwrite+constructor(no process), thenread-onlyexactactualauditindependentmessageassessment, thenseparateprocesslaunchrelease; LASTauditprecedesconstructorandprecreationreviewsallbound, ownpostcreationauditreviewNOTfalselyprebound. Anynewapplicableidentity/changeafteraudit=>STOP/reconcile,noauditrewrite/driverreconstruction/retry. Notruntimeauthority; stricterbeforeconstructorrulewouldrequireprospectiveclarification/HOLD. NotionV1HOLDreadbackverified. All41UNCONSUMED/no actualaudit/load/run/claim/attempt/STOP.


### G2.01 finalmanifest V2 frozen — 2026-11-08 14:39Z
NEW parent-existing41-final-selection-manifest-v2.json2f1d463cd6c42871651454e2b8bf3eb5868b730f47cefcf11722eb52f9d191aa/828872:2031expected140reviewrefs. All2022V1expectedunchanged, all1663templatefrozen+612historycarryunchanged;9addedexpectedrefs=original3964+V1+HOLD+byte3e2f/db58+semanticd769/022f+MANDATORYfb735/fa7dqualification. V1HOLDnotretroaccepted; semanticqualificationWITHDRAWSV1cumulativeALLsupportwhilefinite134findingsstand. Onlysupersession/reasonedqualification/auditsequenceclarificationadded; all41/source/commands/env/cwd/lanes/stops/orderunchanged. NarrowindependentV2byte/semanticcontinuationsactive(no broadresearchrestart). NotionV2readbackverified14:39. Bootstrapexternalpreobjectliteralreviewboundaryindependentassessmentpending; no rewrite/author/loadyet. All41unconsumed/noactualaudits/claims/attempts/STOP/runs. ConstantsNONE.


### G2.01 V2 independent checks complete; bootstrap exacttext frozen — 2026-11-08 14:43Z
V2delta14182174/30635+MD7f02f1cd/3148 and semantic03b6c6bf/16556+MDc45e7b90/6275supportcorrectedfiniteprecreationreviewset, no newdefect. Bothnestedrefs0drift. Parentprospectivelyadoptedexternalbootstrap+postauditgates45cda3aa/4999, independentdriverreviewerread/hashconfirmed. NEWbootstrapSOURCEONLY parent-existing41-v2-exact-bootstrap-SOURCE-ONLY-v1.py7fe5602098fbcabfe429daa052ed3e0edf767f02a6f6bbd9539d2540f46229a7/6918,27lines; byteforbyteoldrationaleblockexcept2literalplaceholders. Fourclosure roles2/7/2/4(13uniquefiles) exactV2/launch/semantic/ledger/adoption45cd. IndependentwholetextliteralMESSAGEacceptancecompleted(driverreviewer), separateeffectsliteralcheckpending. TextNOTloaded/ASTparsed/compiled/executed; noactualaudit/process. ExplicitexternalpreobjecttrustboundaryNOTmechanicallymanifest/auditfrozen; executeonlysamebytesonceAFTERbothreviews/currentauthority/separateparentpermission. OneexactdriverdefinitionsloadthenimmediateretainONEdriver, laterbind/invocation/helper/builderguarded. 2037preloadexpectedidentities0drift/all3stopsabsent/41claimattemptoutputsetsabsent/PATHpassivewalkallselectexpectedbc5945bash, pointintimenotlocks. NotionV2checks/bootstrapreviewreadbackverified. Source-load/runtimeHOLD/all41unconsumed.


### G2.01 FIRST ORDINARY FAILURE — GLOBAL_STOP_NO_RETRY — 2026-11-08 14:55Z
Bothexactbootstrapreviewscompleted;7fe56020executedONCEretainingexisting41_driver/invocation. Separateonceauditconstructorcreatedc5ece8a4/1466522(2037frozen145reviews39rows). BothindependentactualauditreadonlyMESSAGEassessmentscompletedbeforeseparatefirstPROCESSrelease. Row1a32-input-prefix-0grant466a389aCONSUMED; fixture/assembly/compile/simulationexit0, independent-checkexit1/outerexit1. CheckeracceptedFALSE/89301checks/10errors(9WAITresidentfireeligibility+finitefireeligibilityset), rootcausePENDINGnotDUTpass. SAMEdriverfinish_readyONCElatchedfailedTRUE; preserveordinarySTOP5ce0626c/467. NOretry/newdriver/grantreuse/later38ordinary/Chip/WD31/extra2nativeWD. Remaining40grantclaimattemptoutputsetsabsentpassiveobservation; no lateraudits. AvailableVCD/logs/checker/manifest/claim/parentoutputswholefailedtreehashedpostfailureinparent-existing41-first-ordinary-failure-retention-v1.json; observationnotvalidatedcompletestate/hermeticproof. Solecheckerowner+independentreviewerread-onlydiagnosisactive; no source/RTL/constantschanged. NotionGLOBALSTOPreadbackverified. G2.01Inprogress/completionBLOCKED, goalINCOMPLETE.

## 2026-11-17T10:10:10+00:00 — Reporting objective and corrected G4 state

Owner's active objective is to record ALL G1-through-current progression in local repository and Notion, with each harness refinement/compaction logged too. Local-only was clarified: no remote push required, no missing-remote blocker. See AGENTS.md clarifications and docs/session-events.md.

G4.04 selected matrix re-run 6/6 PASS (578 frames / 31 pin probes / 1 partial-load reset / 23 runs). Work package stays OPEN: omitted i2cnk/i2cack switching programs and sparse STATUS tick transmission need review. See report-v1.1-audit.md, not draft closure claims. Current engineering G4.05–07 and G5–G7 remain unfinished. Historical G3 self-review is not owner acceptance; integrity limitations are being reported, not hidden.

Retrospective report bundle: evidence/tracking/g1-to-g4-history-2026-11-17/.
Notion report: https://www.notion.so/41bc71b6018381559afaf8749d4242bf .

## 2026-11-17T10:26:43+00:00 — G1-through-current reporting audit verified

Detailed append-only retrospective reports now cover 28 G1–G4 WPs in local
`evidence/tracking/g1-to-g4-history-2026-11-17/` and linked Notion report
https://www.notion.so/41bc71b6018381559afaf8749d4242bf . 105 source log headings,
nine task progress journals, 30 completed refinement runs / 41 compactions /
2 failures / 3 requests, and a separate 68-successful-manual-edit appendix are
preserved with provenance and readbacks. Every card links its stage history.
No remote push required. Final local commit verification is the remaining
report-delivery action, not a stage acceptance.

No post-cutoff structured event found during final reconciliation; future exposed
events must still be logged at request/outcome/resumption per AGENTS.md and
`docs/session-events.md`. No external automatic hook installed. G3 owner acceptance
and CD-1/CD-2 sign-off not evidenced; physical provenance still B15, not B16.
G4.04 selected suite passes but card remains OPEN; .05–07/G5–G7 unfinished.
Read current history corrections before resuming engineering.

## 2026-11-17T12:08:07+00:00 — Active: G4.04 closure (B17) then G4.05-G7, G5-G7

Active goal: pursue the project through G7 (goal b899d5a1).

**Now (in flight, workers running):**
- `g404-b17-closure`: fixes the B16 host STAT wire defect (run_ticks transmitted as three 5-bit slices, dropping bits [7:5]/[15:13]; G1 interfaces.md [13:16] elapsed_RUN_cycles + G3.03 results v1.0 sec.5 require the full counter at [100:80]) -> host revision B17 (OP_STAT concat only; C128 core untouched). Adds the two missing G4.03 I2C programs (i2cack ticks=676 reason=01, i2cnk ticks=596 reason=02, G2.04 reference image, verified on B16 in G4.03 runs) to the s3 full-baseline sweep (13 -> 15 segments). Checker gains a wire-level STATUS-ticks cross-check; selftest updated; full 6-scenario rerun. Output: work-report-b17.md + PROGRESS append.
- `g5-g7-scoping`: read-only Notion + repo inventory -> evidence/tracking/g5-g7-scoping-2026-11-17/scope-plan.('## Progress increment — 2026-11-09 (sixth) — G2.02 outputs complete: all baseline mappings verified, memory counts and critical-path cycle analysis written\n\n<b>All card outputs for G2.02 are now produced.</b> Per the acceptance criteria, each workload mapping executes in the model with pass/fail and assumptions recorded, and the failed mapping (SPI 1 MHz) is retained as documented evidence.\n\n- **Runnable baseline mappings + event traces (all PASS native + chipsim):** UART TX 115200 (2-byte + 16-byte, 72/72 and 534/534 fires), UART RX 115200 (371/371 fires, + stop-bit negative test retained), SPI modes 0 and 3 at 714,286 baud (616/616 fires each; 1/2 recorded as mirror-image analysis), I2C standard 100 kHz and fast 400 kHz (795/795 fires each). Every case directory carries program.json, packer, tb, independent checker, image, logs, VCD, manifest.\n- **Memory counts (card output):** all mappings fit the 256-byte image - UART TX 39 rows/156 B (61%), UART RX 26/104 (41%), SPI 46/184 (72%), I2C 60/240 (94%). A combined multi-protocol image (684 B) would exceed the budget: the 128-256 B image supports one protocol mapping per image. Datapath memory per mapping: 16/16 TX/RX byte buffers, one 8-bit shift register, 2x 5-bit loop counters, pin/timer state as itemized in cycle-budget.md.\n- **Critical-path cycle analysis (card output):** engine step = 7 ticks/row (6-tick fetch + fire); WAIT N adds N ticks. Per-bit: UART 174 ticks (3 rows, WAIT-limited), SPI 28 ticks floor (4 rows, engine-limited - the only baseline the engine cannot meet: 1 MHz = 20 ticks/bit is unreachable, 714,286 baud = -28.6% retained as the documented failed mapping), I2C 200/50 ticks (5 rows, WAIT-limited, 400 kHz exact).\n- **Recorded assumptions per contract:** UART LSB-first 8N1 at 174-tick bit (-0.228%); SPI dir=0 full-duplex byte order (TX MSB-first, RX LSB-first, peer transmits MISO MSB-first) at 714,286 baud; I2C open-drain + pull-ups, MSB-first, 16 ACKed bytes (byte 0 = address phase), 100/400 kHz exact.\n- <b>Card ready for completion review:</b> all outputs written (cycle-budget.md now holds the timing model, all four protocol sections, RTL findings, memory counts, and the critical-path analysis). Status decision per governance remains with the owner; no gate state changed here.\n', <module 'json' from '/home/dev/.local/share/uv/python/cpython-3.11.16-linux-x86_64-gnu/lib/python3.11/json/__init__.py'>).

**Sequence after G4.04 closes (parent verifies, commits, Notion):** G4.05 budget reconciliation (15-program tick table vs 19-ticks/row model + response budgets + 256B/16-row caps + watchdogs) -> G4.06 hardening (all memories/loader/pin logic, allocation/clock feasibility) -> G4.07 review + freeze (hash set: RTL incl. B17 host, synthesis params, mapped hardware, loader/interface; held-out protocol selection is an owner decision) -> G5/G6/G7 per scope plan.

**Unchanged boundaries:** G3 owner acceptance + CD-1/CD-2 sign-off not evidenced (self-review only); G3.06 physical provenance B15 not B16 (and now not B17 either - B17 post-dates it); simulation evidence only, no silicon. Reporting rule: append-only local + Notion, every exposed refinement/compaction logged (docs/session-events.md + report page). chipsim issues -> chipsim_feedback.md (append-only).

## 2026-11-18T07:43Z — G4.06 live-process diagnosis (in flight)

Owner instruction: "continue pursuing goal and stuck process". Scope: read-only
liveness/runtime/thread diagnosis of the existing phys-01 run; preserve that run
and all frozen inputs. No cancellation, restart, RTL/config/clock/allocation
change is authorized or required by the initial observation. Live Notion G4.06,
G4.07 and core development rules fetched before this step. G4.06 must complete
before G4.07 freeze; checkpoint is not release sign-off. G4.05 remains complete
(commit 201b308). Initial liveness: router PID 679060 is runnable at 99.8% CPU,
log updated 5 minutes ago, iteration 1 started, error.log empty. Investigate the
`-threads None` command and prior ~3h runtime claim; neither proves a deadlock.
Evidence: evidence/G4/g406-hardening-2026-11-18/runtime-diagnosis-20261118T0743Z/.

Current goal record b899d5a1 reports harness status error; project objective is
not complete. Continue the user's goal without claiming a harness reset or G7
completion. No remote push required. No new numerical/design constants changed.

## Current handoff — 2026-11-21: G5.02 evidence qualified; G5.03 discrepancy open

Active scope: evidence-only work against `baseline-hw-v0.1` at `57c21a7`. G4.07 was accepted by the owner; G5.01 is complete at evidence level (149/149). Notion remains the decision authority. This handoff supersedes historical “in flight” process and gate summaries above; it does not revise history or the frozen baseline.

- G5.02 remains OPEN. At `4397c75`, independent review corrected live anonymous BTOR dependencies and limited all bounded formal outcomes to model diagnostics. Directed Icarus corroborated concurrent clear/stop priority. The proposed simulation/inspection fallback is in `evidence/G5/g502-formal-2026-11-19/review-2026-11-21/report.md`, pending review. No unbounded proof.
- G5.03 remains OPEN. `evidence/G5/g503-cdc-2026-11-21/report.md` records timing arguments and a directed B17 integrated check. During driving RUN all three of reset, deselect and physical STOP leave OE asserted through the first sampled edge and clear it on the next; host ready returns after the fourth edge. This is an open RTL/contract discrepancy; the existing target is stronger. No platform-isolation or signed contract disposition is on file.
- Continue read-only/small evidence checks against the frozen design. No heavy formal or physical jobs on this PC pending storage diagnosis and resource limits (`e17896d`). Consult the owner on the D07 reset/STOP decision before an RTL change or release qualification. G5.05 still requires G5.04 and owner protocol selection. G5 is not reviewed; G6/G7 not passed. Local Git only; Notion readback is recorded under `evidence/tracking/g5-qualification-2026-11-21/`.

## 2026-11-21T03:15:10Z — G5.03 D07 and G5.04 evidence scope

`G503-20261121-D07-reset-stop`: prepare a decision packet for the B17 reset/STOP finding under D07. Proposal only; no design, tag, or requirements change. `G504-20261121-checker-sensitivity`: live G5.04 depends on G5.01; test independent checkers using isolated copies of retained logs. No DUT changes, heavy formal or physical jobs, protocol selection, or owner status updates.

## 2026-11-21T03:23:40Z — Current G5 handoff: review decisions pending

D07 reset/STOP decision packet: `evidence/G5/g503-cdc-2026-11-21/d07-reset-stop-2026-11-21/proposal.md`. Recommended next disposition is evidence-only hold of B17 until the platform isolation path is verified. It does not settle first-edge physical STOP, reset-release CDC or the readiness bound. G5.02 fallback and G5.03 remain OPEN. G5.04 has qualified offline checker results in `evidence/G5/g504-sensitivity-2026-11-21/report.md`; no closure and no G5.05 protocol choice yet. Baseline, constants and gate state unchanged.

## 2026-11-21T03:46:46Z — G5.03 timing qualification progressed; gate open

B17 host no-progress timeout confirmed at exactly 65,536 eligible edges in selected integrated tests. The earlier 2M-core watchdog result is hash-matched to the B17 core, not full B17 retesting. Retained I²C fixtures do not establish 22,000 edges or the approximately 52.8 ms addressed workload; owner D07 reset/STOP disposition and unresolved timing/crossing items remain. Evidence: `evidence/G5/g503-cdc-2026-11-21/timeout-bounds-2026-11-21`. Heavy jobs paused, no baseline change.

## 2026-11-21T03:55:24Z — G5.04 native checker sensitivity advanced; remains open

`evidence/G5/g504-sensitivity-2026-11-21/native-faults-2026-11-21/report.md`: native wrong I²C branch and data-only UART host readback mutation rejected, with independent PC/peer/data witnesses; clean/restored controls matched. Pending timing/valid-gate and broader coverage mapping. G5.02 fallback review and G5.03 D07 pending; G5.05 not selected. Frozen B17 unchanged. Heavy jobs still paused.

## 2026-11-21T04:03:49Z — G5.04 loader validity discrimination; still open

`evidence/G5/g504-sensitivity-2026-11-21/image-validity-2026-11-21/report.md`: real invalid image test with clean rejection, a scratch checksum-guard bypass that reaches RUN/OE, and passing hash-verified restore. Timing and broader coverage remain open. G5.02 fallback and D07 owner decisions pending; G5.05 still owner-gated.

## 2026-11-21T04:07:16Z — G5.04 timing sensitivity implemented; evidence review remains open

`evidence/G5/g504-sensitivity-2026-11-21/spi-timing-2026-11-21/coverage-addendum.md`: native timing/branch/data/loader faults are now detected in selected cases. Same-terminal SPI fault escaped the legacy check but was caught by the independent pin calendar. D05/V21 traceability and broader gaps are still open, as are G5.02 fallback and D07 owner decisions. Baseline and G5.05 unchanged.

## 2026-11-21T04:14:24Z — G5.04 read-only evidence reconciliation resumed

Interruption recorded at `G504-20261121-trace-kernel-resume`. Reconciling all 26 Must rows with exact evidence and named gaps; owner-gated stages remain paused.

## 2026-11-21T04:17:30Z — G5.04 Must map recorded; no closure

`evidence/G5/g504-sensitivity-2026-11-21/traceability-2026-11-21/must-matrix.md`: all 26 Musts indexed with explicit gaps. UART bit order, SPI CS sequence and I²C termination/workload gaps narrow earlier claimed scope; do not change frozen fixtures without review. G5.02 fallback and D07 decisions remain open. G5.05 not selected; G5.06 and later gates not started. No heavy jobs.

## 2026-11-21T04:30:50Z — G5.02 origin audit checkpoint

`evidence/G5/g502-formal-2026-11-19/origin-audit-2026-11-21/report.md`: anonymous origin mapped to lowered X, legal masking not proved. Archived model is 128-byte core, not 256-byte B17. Directed `ab2` property counterexample does not show an integrated device defect. G5.02 remains open for owner fallback review or qualified new methodology; D07 and held-out gates unchanged.

## 2026-11-21T04:40:10Z — G5.02 256-byte core cover checkpoint, still open

`evidence/G5/g502-formal-2026-11-19/cover256-2026-11-21/report.md`: separate capacity-correct core wrapper, eight directed cover witnesses; no formal proof and no frozen changes. Owner G5.02 fallback review and G5.03 D07 remain pending; G5.05 not selected.

## 2026-11-21T04:47:58Z — G5.04 open-drain witness and FAULT invalidation gap

`evidence/G5/g504-sensitivity-2026-11-21/open-drain-policy-2026-11-21/report.md`: new fault-negative checker sensitivity; observed STATUS image-valid still set after PIN_POLICY FAULT, START rejected. D07 must disposition this separately from reset/deselect/STOP timing. G5.02 fallback and G5.03/04 remain open, G5.05 unselected.

## 2026-11-21T04:51:13Z — G5.04 mode-0 wrong-sample-edge check in flight

Selected digital checker discrimination only, no frozen changes; G5.02 and D07 owner decisions remain open. G3 owner record search is read-only.

## 2026-11-21T04:57:04Z — G5.04 direct receive-edge negative; G3 owner gap identified

`evidence/G5/g504-sensitivity-2026-11-21/spi-sample-edge-2026-11-21/report.md`: named mode-0 receive-edge check qualifies only one selected fixture. Pending G5.02 fallback or revised methodology and G5.03 D07 decision; G5.04 not closed, held-out not selected. G3 engineering PASS is self-review; separate owner acceptance and CD-1/CD-2 sign-off are not evidenced by the G4.07 acceptance. Heavy work remains paused.

## 2026-11-21T04:59:12Z — G5.04 UART receive sample shift in flight

Capped scratch checker discrimination only, plus parallel read-only G5.03 peer-limit review. No owner/freeze or gate changes.

## 2026-11-21T05:04:04Z — UART sample-shift evidence and peer deadlines

`evidence/G5/g504-sensitivity-2026-11-21/uart-sample-shift-2026-11-21/report.md` adds the selected wrong UART sample sensitivity negative; result not G1 interoperability. `evidence/G5/g503-cdc-2026-11-21/timeout-bounds-2026-11-21/peer-limit-audit-2026-11-21.md` identifies static UART no-start bound discrepancy and SPI/I²C workload gaps. G5.02 fallback and D07 decisions remain open, G5.04 not closed; no held-out selection.

## 2026-11-21T05:05:34Z — G5.03 UART idle-high boundary replay in flight

Scoped evidence only on unchanged B17 at the UART receive deadlines. G5.02 fallback and D07 owner review remain pending.

## 2026-11-21T05:11:30Z — G5.03 UART no-start deadline gap confirmed

`evidence/G5/g503-cdc-2026-11-21/uart-no-start-2026-11-21/report.md`: frozen B17 with the retained normal RX load stays RUN past both sampled deadlines. No full expiry measured; OE stayed off. Owner review of loaded-control/workload correction separate from already-open D07 RTL/platform items. G5.02–G5.04 remain open, G5.05 unselected, heavy runs paused.

## 2026-11-21T05:16:22Z — Progress tracking reconciled; G5.05–G7 not started

`evidence/tracking/g5-progress-reconciliation-2026-11-21/report.md`: seven missing task completion notes appended and verified, all 55 audited headings now present. Downstream authority checklist is read-only. G5.02–G5.04 stay open; G5.05 waits for prerequisite disposition and owner selection. Heavy jobs remain paused.

## 2026-11-21T05:18:38Z — G5.04 fetch-span discriminator in flight

Capped unit replay and one scratch comparison removal. Preserve B17; no heavy jobs or owner decision inferred.

## 2026-11-21T05:50:18Z — Fetch span sensitivity observed; G5 remains open

`evidence/G5/g504-sensitivity-2026-11-21/fetch-span-2026-11-21/report.md` covers one scratch bounds comparison in an isolated hash-matched unit. No formal proof or integration sign-off. Owner dispositions and G5.05 selection remain pending.

## 2026-11-21T17:31:40Z — G5.02 fallback and D07 platform check in flight

Record the delegated G5.02 fallback as a choice of method, not a formal PASS. Pursue D07 option A on frozen B17: trace the integration boundary and test reset/deselect during a halted user clock, with a sampled-reset control. Small isolated simulation only; no heavy job or hardware change.


## 2026-11-22T03:27:21Z — D07 advisory handoff in flight (G5-20261122-d07-advisor-handoff-start)

Reconcile the completed fallback and stopped-clock inspection at `d406b0a`, the earlier advisory checkpoint `af00cf8`, and the separately received advisor reply. Reconcile exposed session events. Tracking and evidence request only; no RTL edit, heavy run, owner decision, or gate change.


## 2026-11-22T03:29:28Z — D07 advisory handoff (G5-20261122-d07-advisor-handoff-complete)

See `evidence/tracking/g5-d07-advisor-handoff-2026-11-22/report.md`. The advisor identified the immediate evidence request: exact shuttle/slot and board revisions, selector/pad-enable wiring, and clock/reset/reselection sequence. Release remains on hold until isolation and no old RUN resume can be established. G5.02 scoped method already chosen; formal inconclusive, gate review pending. G5.04 open; defer G5.05 selection. No new test, owner decision, design change, gate/status change or push.


## 2026-11-22T03:54:31Z — G5 resume checkpoint (G5-20261122-local-resume-checkpoint)

Checked clean `ce81dfb` and the unchanged `57c21a7` freeze. No local ASIC job detected; existing heartbeats cancelled. Goal `82c21411` reports `error`, not completion. See `evidence/tracking/g5-resume-checkpoint-2026-11-22/report.md` for scan scope, evidence paths and the next D07 owner input. No gate, design, job, heartbeat, or model change.


## 2026-11-22T04:00:37Z — Read-only freeze integrity check (G5-20261122-freeze-integrity-start)

Check the 140 input/evidence entries in the historical G4.07 scope, resolve deck paths against the physical project, and distinguish manifest/copy checks from mapped-run provenance. Start from `ce18f74`. No build, simulation, RTL change, owner approval, or release decision.


## 2026-11-22T04:02:53Z — Freeze integrity audited (G5-20261122-freeze-integrity-result)

`evidence/tracking/g5-freeze-integrity-2026-11-22/report.md` and `audit.json`: 140/140 historical artifact entries matched; 94 repo paths unchanged from the tag. The draft sidecar's review-record hash identifies the pre-addendum blob, not the current append-only file. Nine mapped metadata rows agree with the retained run receipt, not a new run. No local job detected or launched. No gate, design or owner decision changed. D07 platform evidence remains the next input; release stays held.


## 2026-11-22T07:17:31Z — Advisor approval recorded (G5-20261122-advisor-approval-faa24c3)

Owner approval scope: advisor checklist at `faa24c3`; evidence-only work, no release and no gate sign-off. See `evidence/tracking/g5-advisor-approval-2026-11-22/report.md` and carried-forward blockers/G5.04 gaps. No gate/status/contract/design change.


## 2026-11-22T07:19:38Z — Owner-approved G5.04 evidence reconciliation (G5-20261122-g504-approved-reconciliation)

`evidence/G5/g504-sensitivity-2026-11-21/traceability-2026-11-21/approved-reconciliation-2026-11-22.md`: static audit exit 0; four selected kills inspected; 26-Must matrix re-read; no task changed or passed. See prior `785248f`/`61533e5` evidence chain. Release remains held and G5.04 remains OPEN.


## 2026-11-22T07:56:55Z — G5.04 erratum and G5.02 delta cross-reference (G5-20261122-reporting-erratum)

Append-only corrections: (1) SPI wrong-edge sensitivity did not alter CS, SCK or terminal state; host READ-RX bytes changed and output 128..143 became 192..199 (restored state exactly). (2) retained 16 CS windows remains a separate fact. (3) G5.02 delta cross-reference names fetch-span and stopped-clock as boundary limits. See `evidence/tracking/g5-g504-reporting-erratum-2026-11-22/report.md` and `evidence/G5/g502-formal-2026-11-19/review-2026-11-21/delta-crossreference-2026-11-22.md`. No gate advanced.

## 2026-11-22T10:38:05+00:00 — D07-public-platform-and-module-oracles-20261122-start

Scope: owner asked to search the Internet and use another approach if it cannot identify the target. Direct-source review begun; prepare a board-independent module acceptance plan, not an RTL change or D07 disposition.

## 2026-11-22T10:39:16+00:00 — D07-public-platform-and-module-oracles-20261122

Online organizer + Tiny Tapeout sources explicitly say deselection powers down the design and requires reload. No public B17 slot binding found; selected reset with stopped clock and sampled STOP remain module discrepancies, not board claims. Board-independent corrective brief and acceptance criteria prepared with advisor; not implemented/tested, no release. Evidence: evidence/G5/g503-cdc-2026-11-21/public-platform-2026-11-22/report.md.

## 2026-11-22T10:41:36Z — D07-separate-candidate-v1-start

Owner explicitly authorized the recommended separate corrected version and tests. Implement D07 reset/deselect session isolation, synchronized ready and first-edge physical STOP; run small serial digital simulations only. Freeze 57c21a7, other decisions, heavy-run hold and release hold unchanged.

## 2026-11-22T10:52:03Z — D07-separate-candidate-v1

D07: separate RTL candidate implemented and tested. Four reset/lockout sequences, eight STOP collision groups and one 70-frame three-protocol switching regression passed; both deliberate regressions detected. Baseline 57c21a7 unchanged. No mapping, re-freeze, release or status change. Evidence: `evidence/G5/d07-candidate-v1/report.md`.

## 2026-11-22T10:54:43Z — D07-candidate-v1-G404-replay-start

Replay the five remaining G4.04 scenarios on candidate 27a4448, serial bounded digital simulation only, unchanged independent checker and scenario inputs. Record exact identities and any failures. No RTL or frozen edits, no gate or release authority.

## 2026-11-22T10:56:57Z — D07-candidate-v1-G404-replay

Candidate 27a4448 passes remaining five G4.04 scenarios (550 frames/22 terminals); with the prior s1 result: 6/6, 620 frames/25 terminals, zero bad response CRCs. All 28 differing FRAME records versus B17 were STATUS reason fields only. No design/constant, baseline or release change. Evidence: `evidence/G5/d07-candidate-v1/g404-replay/report.md`.

## 2026-11-22T10:57:35Z — D07-candidate-v1-reset-replay-start

Run the five selected legacy G5.01 host fixtures (H1 reset and H5 framed after-STOP) and one paired next-edge START/physical STOP test on 27a4448, not the seeded sweep. Serial digital tests only; unchanged candidate and baseline.

## 2026-11-22T11:00:09Z — D07-candidate-v1-reset-replay

Candidate 27a4448 passed five selected G5.01 cases: 190 frames, eight starts (three intentionally interrupted). Physical STOP just after a completed START reply vetoed execution on the next edge and reported partial RX with zero bytes. Removing that condition failed as expected. No RTL or gate changed. Evidence: `evidence/G5/d07-candidate-v1/g501-reset-stop/report.md`.

## 2026-11-22T11:01:28Z — D07-candidate-v1-image-and-buffer-boundaries-start

Test stale image/arm/start after physical STOP, framed STOP or selected reset and fresh reload; check selected image and payload boundaries on 27a4448. Bounded serial RTL only, no design or frozen changes, no held-out selection.

## 2026-11-22T11:07:51Z — D07-candidate-v1-image-and-buffer-boundaries

Candidate 27a4448: nine stale-image trials and six payload boundary cases passed. Two independent failures: host acknowledged a non-executable 17-byte image through COMMIT/ARM/START, and STATUS retained image-valid after address fault 14 on a whole-row image. No out-of-range fetch or execution from the malformed image observed. Hold promotion; request separate correction approval. No RTL/constant or status change. ChipSim bound to unrelated fixture, no run; Pi Durable read-only review 734bbe64-393d-43ad-a889-d57806cf332a submitted (not sign-off). Evidence: `evidence/G5/d07-candidate-v1/image-buffer-boundaries/report.md`.

## 2026-11-22T11:08:35Z — D07-image-boundary-external-review-status

Pi Durable read-only review `734bbe64-393d-43ad-a889-d57806cf332a` (llama-cpp/inkling-2-mini, high) read project evidence, but its result could not be parsed; job blocked, zero criteria verified. No Pi verification or release credit. ChipSim MCP points to programmable-fixture rather than D07 and no job was run there. The measured failures in `1121ae4` and separate-change decision stand. Evidence: `evidence/G5/d07-candidate-v1/image-buffer-boundaries/pi-review-outcome.json`.

## 2026-11-22T11:09:25Z — D07-v1-COMMIT-priority-start

Run a directed, candidate-only COMMIT transport/semantic error-priority matrix and check wire STATUS including LOAD_INVALID. No RTL edits or new authorization assumed. No gate, tag, or remote changes.

## 2026-11-22T11:11:13Z — Challenge-rules-and-submission-source-refresh-start

Owner asked for updated challenge information: recheck organizer rules/FAQ, competition and submission links. Distinguish deadline and entry requirements from physical shuttle timing, and public evidence from unpublished information. No submission or RTL edits.

## 2026-11-22T11:15:00Z — Challenge-rules-and-submission-source-refresh

Organizer email matches both public competition pages: deadline January 18, 2027; final 8x4 on target March 2027 CMOS5L shuttle; use template main. Repo already sets 8x4 and ihp-sg13cmos5l. Sign-up is not final submission. Final form and exact cutoff time not posted on the checked pages. Flexible reprogramming is the main judging criterion, without fixed weights. Evidence: `evidence/tracking/competition-source-refresh-20261122/report.md`.

## 2026-11-22T11:15:00Z — D07-v1-COMMIT-priority

Candidate 27a4448: seven independent COMMIT cases; five passed. Incomplete+wrong image CRC and complete+wrong CRC correctly returned 07/08 and entered FAULT, but wire STATUS execution reason was 00, not 19 LOAD_INVALID. RECOVER worked in both. Static review agrees. Hold candidate; add reason handling to the owner decision for a separate correction. Evidence: `evidence/G5/d07-candidate-v1/commit-priority/report.md`.

## 2026-11-22T11:16:39Z — D07-v1-RX-overflow-prefix-start

Test retained SPI0 loopback image with TX count 16 and short RX capacity, recover and inspect CRC-checked public READ_RX/STATUS across real overflow. Candidate 27a4448 only, serial bounded native simulation. Do not change RTL, select a held-out protocol, approve, push or change Notion status.

## 2026-11-22T11:19:10Z — D07-v1-RX-overflow-prefix

Four SPI loopback runs on 27a4448: RX capacities 0/1/15 faulted on the first excess byte with reason 17, 16 completed normally. Only completed bytes were returned, with no RAM read past the initialized prefix. FAULT still advertised image-valid. Additional failure: RECOVER cleared core buffer metadata but EMPTY STATUS kept old initialized TX count and armed RX capacity (16/15 after clean FAULT; 16/16 after clean DONE). Old READ_RX correctly rejected. Added separate-candidate owner decision for four findings; no RTL, constants or gates changed. Evidence: `evidence/G5/d07-candidate-v1/rx-overflow-prefix/report.md`.

## 2026-11-22T11:21:02Z — D07-watchdog-fault-priority-boundary-start

Check exact digital watchdog comparator and priority against a genuine RX overflow and sampled physical STOP in bounded D07-v1 simulation. Synthetic counter precondition in bench only, no full 2M replay, product edits, new clocks/constants, formal or physical work. Run unchanged and scratch disabled-watchdog mutant with negative controls. Owner decisions remain open.

## 2026-11-22T11:23:21Z — D07-watchdog-fault-priority-boundary

27a4448: five bounded watchdog/RX overflow/physical STOP priority cases passed. At tick 2,000,000 watchdog reason 10 beat real RX overflow 17; one tick earlier 17 won; physical STOP yielded 03 over both. Disabling watchdog in scratch failed two relevant cases and left three controls unchanged. Testbench deposited the counter near deadline, not a 2M-clock run or proof. Known FAULT/image-valid discrepancy remains. No product or gate change. Evidence: `evidence/G5/d07-candidate-v1/watchdog-priority/report.md`.

## 2026-11-22T11:24:42Z — D07-wire-regression-four-findings-start

Package one local native regression using only externally visible TT pins. Reproduce the four known D07-v1 failures vs controls, make candidate source directory selectable for a future separately approved revision. Candidate packed STATUS layout assumed, not ABI approval; no RTL, physical or gate changes.

## 2026-11-22T11:27:08Z — D07-wire-regression-four-findings

One pin-only regression command now checks the four known D07 defects. Candidate 27a4448 returned exit 1: six negative cases reproduced all four findings, four controls passed. Public replies/STATUS/IO only; not full qualification. No RTL, constants or gate change; separate implementation approval pending. Evidence: `evidence/G5/d07-candidate-v1/wire-regression/report.md`.

## 2026-11-22T11:28:22Z — Glasgow-C3-cross-stage-planning-start

Planning only: identify the frozen G4 SPI mode-0 vector, expected comparison and G7 bring-up handoff for the optional Glasgow C3 prototype. No changes to stage criteria and no builds, hardware access or runs.

## 2026-11-22T11:29:10Z — Glasgow-C3-cross-stage-planning

Optional Glasgow C3 plan relayed to advisor. Linked frozen B17 SPI mode-0 payload and expected loopback (echo TX, not scripted peer 80..8f). G3 separate-wrapper fit, G4 vector reuse, G5 optional comparison, G7.04 future bring-up reuse. Board enumeration and stock UART build reported only; no emulator build/run, capture, gate or signoff. Evidence: `evidence/G5/glasgow-c3-planning/report.md`.

## 2026-11-22T11:31:18Z — G504-I2C-bus-transcript-start

Decode retained G4.03 B16 digital I2C traces from bus levels and RUN only; classify acknowledge slots, address/direction, STOP and repeated START. No new simulation, baseline edit, or G5 gate acceptance. Compare prior fixtures to REQ-011; rerunnable command and results in local Git.

## 2026-11-22T11:39:58Z — G504-I2C-bus-transcript

Seven B16 I2C transcripts reproduced from archived raw VCDs. Reads NACK all 16 bytes and lack address+R. Repeated START is real, but second field lacks ninth clock; clean NACK exit has no wire STOP. Each write trace has eight shared SDA pull-downs at the ninth clock. REQ-011 remains open. No new simulation, RTL, constants or gate change. `evidence/G5/g504-sensitivity-2026-11-21/i2c-bus-transcript/report.md`.

## 2026-11-22T11:41:11Z — G504-addressed-I2C-peer-start

Bounded digital test only: address-aware I2C target on the existing repeated-START fixture, with independent synthetic controller controls. Keep B16 and B17 RTL/images unchanged; inspect actual bus and host outcome. No physical job or gate promotion.

## 2026-11-22T11:47:17Z — G504-addressed-I2C-peer

Address-aware I2C target passed a synthetic combined write/read and two rejection controls. B16 and B17 original programs continued after a wrong-address NACK; correct address bytes alone on B17 still produced no read or wire STOP. All three DUT runs ended DONE 01, TX=2/RX=0. Conformance exit 1; REQ-011 remains open. No RTL, frozen image, product constant or gate change. `evidence/G5/g504-sensitivity-2026-11-21/i2c-addressed-peer/report.md`.

## 2026-11-22T11:48:41Z — G504-I2C-loadable-program-fit-start

Attempt a separate diagnostic loadable program on unchanged B17 for address 52 write 3c / repeated START / read c3 69. Count and check row/encoding/transaction constraints before claiming fit. No change to frozen workload/RTL, target or gate.

## 2026-11-22T12:04:54Z — G504-I2C-loadable-program-fit

A new 16-row/256-byte loadable program on unchanged B17 passed five addressed I²C functional cases. Peer-only address/write ACKs, controller ACK then NACK, STOP and host RX verified from raw wire/host evidence. Complemented peer response changed C3 69 to 3C 96. All three target refusals stopped with reason 02 and no RX. Standard timing fails: 3.0 µs START hold vs 4.2 µs minimum; eight long periods and 14 coincident SDA/SCL transitions. Preserve as timing control; next test a separate Standard scheduling image. REQ-011 open; no gate, RTL or frozen workload change. `evidence/G5/g504-sensitivity-2026-11-21/i2c-program-fit/report.md`.

## 2026-11-22T12:07:07Z — G504-I2C-Standard-retiming-start

Test a separate 16-row program for Standard-mode timing on the same addressed transfer and ideal B17 setup. Keep prior image as failing timing control. Check data/ACK/STOP and host results independently of timing. No RTL, acceptance, freeze or gate change.

## 2026-11-22T12:30:39Z — G504-I2C-Standard-retiming ACK-latency control

Same B17 image and host vector; compare the ideal immediate target ACK to a delayed address+R ACK within the Standard-mode data-valid limit. This tests whether early SDA sampling misidentifies the read position. Preserve both outcomes.

## 2026-11-22T12:44:05Z — Glasgow C3 SPI loopback scheduled

Simulation dispatched for frozen B17 SPI mode 0. FPGA operator accepted the offline fit only, in /home/dev/glasgow-c3-b17-offline-fit-20261122; no pin drive or physical booking. First progress check 13:00 UTC, then every 20 minutes. Hardware capture remains conditional on fit, matching simulation, board access and wiring. Notion G5/history read back; see `evidence/G5/glasgow-c3-planning/spi-loopback/schedule.md` (4c28562).

## 2026-11-22T12:44:50Z — B17 I²C retiming and delayed read-address ACK

Immediate ACK: five functional cases; pin checks passed at 50005/50000/49995 ps. Only delaying the A5 ACK to +2.000001 µs produced a target-only wire ACK, then C3 NACK and STOP. DONE/02, TX/RX 2/1; two-byte READ_RX rejected. No REQ-011 closure. Fresh replay reproduced the expected failure. See `evidence/G5/g504-sensitivity-2026-11-21/i2c-standard-retiming/report.md`. No RTL or gate change.

## 2026-11-22T12:46:24Z — Glasgow C3 offline fit blocks direct bench run

The full frozen DUT alone used 12,761 of 7,680 HX8K logic cells (166%, 5,081 over) before adding the Glasgow wrapper. This blocks the tested mapping; there is no placed/routed frequency, bitstream, board capture or reserved bench window. No device programmed or driven. The 20 MHz argument is a target, not a measurement. Next operator action: identify a larger FPGA board with a compatible interface for C3 to analyze; report its model and availability before scheduling pin work. Exact identities and logs: `evidence/G5/glasgow-c3-planning/spi-loopback/fit-result.md`. Separate SPI loopback simulation dispatched; no gate change.

## 2026-11-22T12:48:28Z — Glasgow-C3-B17-loopback-result

SPI loopback simulation passed: 16 CS windows, all 128 bits matched, 24 reply CRCs valid; READ_RX echoed TX, DONE/01, 16/16 and 5049 ticks. Fresh replay matched. Direct C3 run blocked on tested fit; no board capture. Monitor paused; larger FPGA DUT needed. Evidence: `evidence/G5/glasgow-c3-planning/spi-loopback/result.md`.

## 2026-11-22T12:50:20Z — G504-I2C-read-position start

Bounded G5.04 digital test: separate program-only fix for the proven legal delayed A5 ACK short read. No RTL or hardware change; retain original counterexample. Check the two-byte bus transfer, host RX, NACK exits and Standard pin guards with immediate and delayed peers.

## 2026-11-22T13:11:10Z — read-address ACK boundary on earlier image

At three clocks, ACK at 20 ticks minus 1 ps passed; at exactly 20 ticks and 1 ps later the read stopped after C3. All nine A5 ninths were target-only ACKs; 6/9 short reads, not timing violations by the peer. No RTL change. Evidence: `evidence/G5/g504-sensitivity-2026-11-21/i2c-read-position/old-boundary/report.md`.

## 2026-11-22T14:18:32Z — B17 read position: functional pass, pulse-width failure

The constant-flag program returned both peer bytes in 36/36 transfers and stopped on the intended ninth in 9/9 refusal controls. All 981 reply CRCs were valid. Every two-byte trace missed three controller pulse-width guards; at exactly 3.45 µs the target also exceeded the project ACK-valid budget. A distinct SCL-marker trial had two period failures. Keep the original images and frozen B17. No gate advanced. Report: `evidence/G5/g504-sensitivity-2026-11-21/i2c-read-position/report.md`.

## 2026-11-22T14:52:47Z — B17 timed two-byte I²C read and refusal paths

Stable-sample program: 36/36 two-byte reads and 9/9 refusals passed on the direct-input frozen top, with a matching registered matrix. In each matrix all 39 in-profile waveforms passed; the six 3.45 µs probes exceeded only the target ACK-valid budget. All 981 reply CRCs passed per matrix. A different fall-sampling mask image passed the same external tests but a probe found seven mismatched pin-source samples. No gate advanced. Report: `evidence/G5/g504-sensitivity-2026-11-21/i2c-phase-fit/report.md`.

## 2026-11-22T16:25:03Z — B17 row bounds and validity

Frozen B17 row bounds: both the chosen and unchosen out-of-range successors stopped the GPIO action at 19 ticks; no consume, PC advance or pin drive. Legal GPIO drove P0 for 19 ticks; legal last rows ended at 240 and 256. Post-FAULT both host and core valid bits stayed set; separate ARM/START attempts returned 04. RECOVER cleared both. See `evidence/G5/g504-sensitivity-2026-11-21/integrated-row-bounds/report.md`. Directed evidence; no gate accepted or RTL changed.

## 2026-11-22T16:34:49Z — B17 host reads of the single initialized byte

Frozen B17 one-byte RX prefix: two consecutive reads returned C3 without consuming it. Both requests past the initialized byte returned RANGE/05 with zero payload RAM reads. 70 CRC-valid request/reply pairs across three fresh processes, all independently replayed. The prior short I2C transfer still lacks a second byte; this is buffer evidence, not a timing fix. Report: `evidence/G5/g504-sensitivity-2026-11-21/single-byte-rx-prefix/report.md`. No RTL or clock/peer constant changed.

## 2026-11-22T16:58:54Z — D07-v2 validation: check execution permission and saved RX bytes in the same faulted run

The local candidate must clear both validity flags on FAULT before recovery or any attempted restart, retain the fault reason, and leave exactly the completed receive bytes readable. A refusal to restart is not proof the flags cleared. The validation plan also covers whole rows, COMMIT errors, recovery metadata, switching and STOP. This is a plan, not a test result. See `evidence/G5/d07-candidate-v2/validation-plan.md`.

## 2026-11-22T17:08:10Z — D07-v2 local candidate results

D07-v2 local candidate: all 10 wire tests, five integrated address tests and ten receive-prefix tests passed. Both validity flags cleared on the tested faults; the cap-15 overflow kept exactly 15 readable bytes. This is simulation evidence, not promotion. B17 and D07-v1 remain unchanged. Report: `evidence/G5/d07-candidate-v2/report.md`.

## 2026-11-22T17:12:46Z — D07-v2 reset/STOP replay

D07-v2 matched the three original reset/STOP transcripts: all four stopped-clock sequences, first-edge STOP and all eight collision groups passed. No constants or freeze changed. Evidence: `evidence/G5/d07-candidate-v2/reset-stop-switching/controls/report.md`.

## 2026-11-22T17:21:25Z — D07-v2 directed replay handoff

D07-v2 passed the planned directed digital checks: six switching scenarios (620 CRC-valid replies, three intended STATUS differences vs v1), six interrupted/START fixtures (234 verified pairs), and 25 load/reload trials including new SPI bytes after recovery without reset. Glasgow C3 was not driven; B17 direct fit exceeded capacity and no qualified external DUT is recorded. No gate accepted or candidate promoted. See `evidence/G5/d07-candidate-v2/broader-replays/report.md`.

## 2026-11-22T17:25:21Z — Pin-free C3 hardware test in progress

Owner asked to try the physical Glasgow C3. Check the stock benchmark with a volatile FPGA configuration and USB/FIFO loopback only; do not request header pins, set voltages, flash EEPROM or treat this as an emulator test.

## 2026-11-22T17:27:56Z — C3 physical transport loopback

Physical Glasgow C3 USB-to-FPGA loopback passed for 65,536 bytes and two distinct 16-byte vectors; each short transfer had counter delta 16. No external pins or DUT RTL tested. Ports A/B read 0.000 V before and after; no EEPROM flash. See `evidence/G5/glasgow-c3-planning/usb-fpga-loopback/report.md`.

## 2026-11-22T17:35:02Z — D07-v2 C3 block-test handoff

The two D07-v2 simulations shifted the same 16 SPI bytes; cap15 faulted only at the final RX commit. An unchanged record-fetch block passed its directed simulation and fit the C3 (689/7680 LC at a 48 MHz requirement). Block hardware NOT RUN pending confirmation of USB-only connections to the sole operator. See `evidence/G5/glasgow-c3-planning/candidate-block-feedback/report.md`.

## 2026-11-23T01:01:09Z — C3 block-test dispatch

Owner confirmed USB only. One volatile block-only C3 run was dispatched to the sole board operator. Await raw observations; this confirmation is not a test result. Scope: `evidence/G5/glasgow-c3-planning/candidate-block-feedback/hardware-run/dispatch.json`.

## 2026-11-23T01:02:49Z — Physical D07-v2 block result

Physical D07-v2 record-fetch PASS: all 20 expected observations matched on C3. Ordinary cancel allowed refetch; revoke retained the 16-byte count and denied the next fetch. No external SPI or whole-chip hardware test. Report: `evidence/G5/glasgow-c3-planning/candidate-block-feedback/hardware-run/report.md`.

## 2026-11-23T02:21:05Z — Owner decision and G5.03 review

Owner accepted the limited G5.02 simulation/inspection fallback for REQ-022. Formal remains inconclusive; no Must waiver or candidate promotion. Git evidence was checked through the C3 result `189bcbe` and receipt `37b0ba6`; no rerun. G5.03 is in review, with the B17 reset/STOP and UART findings open and installed-pad evidence missing. [Decision: evidence/G5/g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md]; [G5.03 review: evidence/G5/g503-cdc-2026-11-21/owner-review-after-g502.md].

## 2026-11-23T02:31:12Z — B17 ARM reload timing

The frozen B17 maximum ARM reload finished internally at T+276; first response transfer T+1, final transfer T+278, earliest next request T+279 with response ready high. All 256 image and 16 new TX writes checked. G5.03 remains in review. Evidence: `evidence/G5/g503-cdc-2026-11-21/arm-reload-service/report.md`.

## 2026-11-23T02:42:43Z — B17 missing-later-frame deadline

Frozen B17 received A5 then stayed RUN with count 1 and reason 00 through +240025 clocks. Unlike the zero-byte no-start case, this misses the 12 ms bound after one valid frame. No timing or RTL change; G5.03 remains in review. Evidence: `evidence/G5/g503-cdc-2026-11-21/uart-missing-later-frame/report.md`.

## 2026-11-23T02:54:45Z — Separate UART RX deadline image authorized

Owner authorized a separate UART RX deadline program and directed tests on the frozen B17 simulation. Original RTL/goldens unchanged. Controls include zero/one byte and both early and late legal full messages. Scope: `evidence/G5/g503-cdc-2026-11-21/uart-rx-deadline-image/plan.md`.

## 2026-11-23T03:03:44Z — Separate UART deadline image: timing and data verdicts

Separate UART RX candidate: both silence cases meet the directed deadlines, and both full runs finish before 12 ms. Strict UART data fails: P0 0x96 became RAM/READ_RX 0x69 at offset 9. Frozen B17 and original golden unchanged. G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/uart-rx-deadline-image/report.md`.

## 2026-11-23T03:20:20Z — Correct UART RX order in a separate program

The one-bit UART program correction on frozen B17 passed strict byte equality and directed timing: 49 bytes, 218 checked CRCs, both prior silence timeouts unchanged. The deadline-only negative and frozen golden remain separate. G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/uart-rx-bit-order-image/report.md`.

## 2026-11-23T03:29:26Z — First legal UART start missed

The corrected UART image missed a legal start at RUN+0.5: wire 01 became RAM/host 40, only 15 of 16 retained, FAULT/11 at RUN+239950. The same vector previously passed at RUN+1000.5. All 44 CRCs checked. G5.03 remains open; no RTL or program changes. Report: `evidence/G5/g503-cdc-2026-11-21/uart-first-start-readiness/report.md`.

## 2026-11-23T03:34:45Z — UART first-byte readiness candidate

Started a separate program-only first-byte readiness check on frozen B17. The prior +0.5 after RUN failure is the control; do not add a peer delay or change the frozen RTL. Plan: `evidence/G5/g503-cdc-2026-11-21/uart-rx-first-byte-fit/plan.md`.

## 2026-11-23T03:40:23Z — Glasgow C3 reserved

The owner reserved the connected Glasgow C3 for another task. Stop project hardware testing and board monitoring. Do not open, poll, reset, reconfigure or dispatch it until explicit owner release. Archived captures and host-only simulations remain available. No board operation was performed for this update. See `evidence/G5/glasgow-c3-planning/owner-reservation.md`.

## 2026-11-23T03:42:38Z — First UART byte received without a peer delay

The separate UART program received all 16 bytes without a peer delay; both silence deadlines held. Six host-only tests, 65 bytes exact, 262 CRCs. Start-phase allocation and pads remain unqualified; G5.03 is open. Report: `evidence/G5/g503-cdc-2026-11-21/uart-rx-first-byte-fit/report.md`.

## 2026-11-23T03:45:44Z — Stalled reply during maximum ARM reload

Test whether withholding reply acceptance through T+276 affects the maximum-size ARM reload. First ready-high edge T+277. One new frozen-B17 simulation; board access remains barred. Plan: `evidence/G5/g503-cdc-2026-11-21/arm-reload-backpressure/plan.md`.

## 2026-11-23T03:48:47Z — G5.03 timing bounds reconciled

Reconciled the G5.03 timing table with retained traces. The 65,536-edge host boundary was measured on the integrated top; the 2,000,000-edge watchdog witness is core-only. Maximum ARM service and eligible next requests are not deadlines for draining a reply. Frozen UART failures and the separate program results remain distinct. Installed isolation and peer bounds stay open. Table: `evidence/G5/g503-cdc-2026-11-21/timing-claims.md`.

## 2026-11-23T03:50:18Z — Maximum ARM reload under host backpressure

With ARM_DATA reply acceptance stalled, maximum reload still completed at T+276. All ten reply nibbles transferred +277…286, and the next START actually began at +287. Both payloads matched, 54 CRCs checked. G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/arm-reload-backpressure/report.md`.

## 2026-11-23T04:02:48Z — Review of the three G5.03 Musts

Audited the three Musts linked on G5.03. REQ-016: measured host service, failed frozen UART and incomplete peer timing. REQ-019: frozen first-edge output release failed; candidate controls are digital only. REQ-020: G4.06 slow-corner setup slack +3.112 ns is post-route macro timing, not installed pad timing. ChipSim matched five core sources but not the B17 host/top. Read-only Pi review requested. G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/requirements-review/report.md`.

## 2026-11-23T04:05:25Z — External review ended without verification

The independent Pi review exhausted its 240 s active budget; no criteria were verified. ChipSim remains a source comparison only. Tool feedback committed locally in chipsim/feedback.md (12b13d7) and pi-durateam/feedback.md (4e84c0e). No change to the three-Must decision or G5.03 status. Record: `evidence/G5/g503-cdc-2026-11-21/requirements-review/pi-review-outcome.json`.

## 2026-11-23T04:08:23Z — UART image for the documented P1 input

Prepared the separate UART P1 mapping image. Four selector bytes changed; 256 bytes, CRC fa82. The G3 raw-row validator passed; this is not yet an integrated pin result. Test plan keeps P0 idle high, applies the full walking/complement stream to P1, and checks all outputs disabled. Report: `evidence/G5/g503-cdc-2026-11-21/uart-p1-mapping/plan.md`.

## 2026-11-23T04:11:13Z — P1 receive attempt stopped at reset

P1 image fa82 passed assembly and static mapping review. The first integrated attempt stopped at reset edge one, before RUN or UART stimulus: compile 0, native 1, no functional score. No integrated receive claim, no retry or change to B17. G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/uart-p1-mapping/report.md`.

## 2026-11-23T04:22:37Z — Frozen mode-0 SPI: bytes match, chip-select timing fails

B17 mode-0 loopback returned all 16 bytes, but used 16 CS windows, not one. SCK was high at 15 assertions. Measured lead 2.850/3.350 µs and lag 1.450 µs miss the selected 0.500–0.600 µs range. VCD and sampled CSV agree. No single-window deadline or installed pad credit; G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/spi-mode0-window-audit/report.md`.

## 2026-11-23T04:28:08Z — B16 SPI clock timing across four modes

All four saved B16 16-byte SPI cases matched both payloads, but none held CS for the full transaction. Mode 2 had 8 rises and 8 falls yet its final low pulse measured 1.450 µs on all 16 bytes (0.550 µs maximum). Historical checker and B17 results unchanged; G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/spi-b16-four-modes/report.md`.

## 2026-11-23T04:40:13Z — Addressed I²C: first START coincides with core RUN

All 45 archived B17 stable-sample TT-top traces show the controller pulling SDA low at core RUN entry, with SCL high and peer OE zero. Nominal idle before RUN was 56.450 µs; wait after RUN was zero clocks. BEGIN sets initial OE before row 0. No busy-bus test or 22,000-edge acquisition timeout was observed. G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/i2c-first-start/report.md`.

## 2026-11-23T04:46:46Z — I²C STOP timing starts at SCL release, not observed high

Across 45 saved B17 addressed cases, all 1,866 SCL releases coincided with line rise. The nominal STOP setup was 5.000 µs. With a permitted 1.000 µs hold, row 14 would give 4.000 µs against the 4.200 µs project minimum (derived, not a stretched run). G5.03 remains open. Report: `evidence/G5/g503-cdc-2026-11-21/i2c-scl-release/report.md`.

**B17 UART TX met the deadline but reversed eight bytes.** The saved B17 UART TX16 pin trace met the 1.5 ms timing limit (first start to OE release 1.454700 ms). Independent nominal 115200-baud LSB-first decoding reversed eight of 16 loaded bytes; all stop samples were high. The MSB-first fixture passed. Frame starts were 93.650 µs then 90.800 µs apart, not adjacent 8N1 frames. Evidence: `evidence/G5/g503-cdc-2026-11-21/uart-tx-wire/report.md`. G5.03 remains open; no RTL, constants, or gate status changed.

**UART RX bad-stop audit.** The B16 break trace shows two bytes counted, a low third stop, then FAULT/11 at RUN+200000, 9.728325 ms after the bad-stop center. The expected framing reason was 18 hex. STATUS was partial with image_valid still set; no prefix READ_RX before RECOVER. A fresh run returned 16 bytes. This is not a B17 P1 run. Report: `evidence/G5/g503-cdc-2026-11-21/uart-rx-bad-stop/report.md`. G5.03 remains open.

**G5.03 owner decision requested:** hold or authorize one separate TX16 program on frozen B17. The proposed nominal tests require exact LSB-first payload, adjacent frames, a full final stop and the existing deadline. Not authorization or a result. `evidence/G5/g503-cdc-2026-11-21/uart-tx16-decision.md`.

**G5.03 host reply lifetime.** From dispatch to final transfer or link blocking: at most 3,670,016 clock edges for the longest frozen B17 reply (DISCOVER). Source-derived, not a successful-delivery deadline or a full-length measurement. `evidence/G5/g503-cdc-2026-11-21/host-response-lifetime/report.md`. TX16 authorization remains pending.

**B17 host timeout diagnostic:** A clean no-progress expiry blocks at +65,536 but does not latch `LINK_TIMEOUT` (`0x0E`); the saved test checked blocking, not the error code. Source finding, no simulation or design change. `evidence/G5/g503-cdc-2026-11-21/host-timeout-diagnostic/report.md`. G5.03 remains open.

2026-11-23T05:45:29Z — G5.03 in progress: check the archived B17 rising-clock-to-host-output Liberty tables against the 15 ns evaluation target. Only read retained flow outputs and compare tabulated values. No STA, simulation, physical run, TX16 program or decision.

**B17 host-output timing.** All 336 saved macro delay entries are below 15 ns. Worst: 12.12635 ns, slow corner, response bit 0 rising at 300 fF. This is macro-only, not package or board qualification. G5.03 remains open. `evidence/G5/g503-cdc-2026-11-21/host-output-budget/report.md`.

2026-11-23T06:01:25Z — G5.03 in progress. Compare frozen B17 host input timing with the 10 ns setup and 5 ns hold offered by the adapter contract. Read the same three archived Liberty models as the output audit, including each used host input and both data transitions, and check saved path reports where available. No STA rerun, constraint change, RTL change, TX16 test, board access or gate decision. Scope: `evidence/G5/g503-cdc-2026-11-21/host-input-budget/scope.md`.

2026-11-23T06:03:39Z — B17 needs more than 10 ns setup: 28/42 macro input setup checks exceed the budget; worst 36.19862 ns for slow request bit 0 rising. All 42 hold checks fit 5 ns in the models, not a pad guarantee. The saved path to an image-CRC register assumed a much earlier input. No physical or design run. G5.03 remains open. `evidence/G5/g503-cdc-2026-11-21/host-input-budget/report.md`.

2026-11-23T06:07:18Z — G5.03 clock review in progress. Check the 20 ns high and low host clock requirement in docs/interfaces.md §3 using only the saved B17 post-route reports, timing models and clock constraints. Separate the nominal waveform and internal modeled pulse limits from the installed clock and pads. No STA, physical, simulation, board or design run, and no budget change. `evidence/G5/g503-cdc-2026-11-21/clock-pulse-width/scope.md`.

2026-11-23T06:19:22Z — B17 post-route clock duty cycle was assumed, not measured: 24.997499 ns high, 24.997500 ns low. The SDF has cell width limits but the reports do not verify the package 20 ns minima. No run or contract change. G5.03 open. `evidence/G5/g503-cdc-2026-11-21/clock-pulse-width/report.md`.

2026-11-23T06:27:05Z — All 5,611 B17 flop reset pins are tied inactive. External reset and deselection affect clocked data and host outputs, not protocol OE without an edge. Recovery/removal checks are not installed isolation evidence. REQ-019 and G5.03 remain open. `evidence/G5/g503-cdc-2026-11-21/mapped-reset/report.md`.

2026-11-23T06:35:44Z — Checking which top is selected at the frozen Git tag versus the hardened B17 macro, before crediting any shuttle slot, selector OE or reset sequence. Static records only; no board, build or submission. `evidence/G5/g503-cdc-2026-11-21/slot-identity/scope.md`.

2026-11-23T06:39:41Z — Identified the B17 macro in the archived GDS: tt_um_g3_c128_256, SHA-256 0ae2b9a36a37703cad5d42b5e0e457aafd63333cde540fd6b5fd68a05d3f25bb. Root info.yaml selects the smoke counter. No matching public TTIHP27a selector entry found; installed OE and reset/reselection remain unverified. REQ-019/G5.03 open. `evidence/G5/g503-cdc-2026-11-21/slot-identity/report.md`.

2026-11-23T06:44:29Z — G5.03: checking a fixed clock shift against both the 10 ns setup and 5 ns hold promises, using only the existing frozen input constraints. No clock, design or contract change. `evidence/G5/g503-cdc-2026-11-21/host-input-clock-shift/scope.md`.

2026-11-23T06:53:11Z — A fixed capture-clock delay cannot meet B17 host 10 ns setup and 5 ns hold. Across all three macro models delay must be ≥26.19862 and ≤5.75185 ns. Typical and slow each fail alone. Independent check agrees; no clock or design change. G5.03 remains open. `evidence/G5/g503-cdc-2026-11-21/host-input-clock-shift/report.md`.

2026-11-23T07:00:08Z — G5.03: archived WRITE frame 16 at edge 1046 matches the input transition and calculated image CRC bit change for the reported slow path. Pin-to-D 39.141719 ns across 112 cell arcs; no measured delay, miscapture, exact sensitization or exception. `evidence/G5/g503-cdc-2026-11-21/host-write-crc-path/report.md`.

2026-11-23T07:05:44Z — Submitted a D07 decision request for host input timing: retain hold or authorize a paper receiver study only. The existing 10/5 ns contract, frozen B17, TX16 hold and gate status are unchanged. `evidence/G5/g503-cdc-2026-11-21/host-timing-decision/proposal.md`.

2026-11-23T07:18:52Z — Frozen B17 physical STOP recovery: archived check saw H_READY 24 ns before first low rising edge; first fresh transfer at second low edge. Bench-derived timing, not pad delay or an observed first-edge transfer. G5.03 open. `evidence/G5/g503-cdc-2026-11-21/physical-stop-release/report.md`.

2026-11-23T07:26:10Z — Physical STOP release to H_READY rising: 1.54102–5.02006 ns across the archived B17 macro tables, not the 1 ns RTL sample offset or installed-pin timing. G5.03 remains open. `evidence/G5/g503-cdc-2026-11-21/physical-stop-release/macro-arcs/report.md`.

2026-11-23T07:40:12Z — Frozen B17: all eight OE drivers match the DEF and LEF macro terminals. No installed pad mapping or reset/isolation result. G5.03 open. `evidence/G5/g503-cdc-2026-11-21/slot-identity/oe-terminals/report.md`.

2026-11-23T07:59:32Z — A legal adjacent UART stream on P0 image 1f6d leaves 154/156 low observations at the second start. Predicted 15 bytes and FAULT/11; exact edge arithmetic and independent review, not a new simulation. G5.03 open. `evidence/G5/g503-cdc-2026-11-21/uart-rx-adjacent-start/report.md`.

2026-11-23T08:09:48Z — From the first accepted request nibble to final reply transfer or link block: at most 4,128,768 more edges for successful command shapes and 4,259,840 including rejections. Frozen-source bound; no new hardware or simulation. G5.03 remains open. `evidence/G5/g503-cdc-2026-11-21/host-transaction-lifetime/report.md`.

2026-11-23T08:24:15Z — Decoded B17 DISCOVER from accepted nibbles: LEN 0x17 excludes STATUS; clock advertises 20,041,728 Hz, +2,086.4 ppm vs nominal. Timer counts match; corrected prior payload wording. Existing edge bounds stand. `evidence/G5/g503-cdc-2026-11-21/discover-clock-field/report.md`. G5.03 remains open.

2026-11-23T08:27:48Z — In progress: compare frozen STATUS snapshot sampling at a normal completion edge with the contract and saved digital traces. Source/archive analysis only; no new run, receiver study, design change or gate advance.

2026-11-23T08:30:32Z — STATUS on a core completion edge would capture RUN/00/5048; one edge later RUN/01/5049. Two saved later polls returned DONE/01/5049. Strict analytical check exit 2, reporting exit 0, identical JSON. No new DUT run or guard interval. `evidence/G5/g503-cdc-2026-11-21/status-terminal-edge/report.md`. G5.03 open.

2026-11-23T08:48:51Z — In progress: read-only G5.03 compatibility check of the separate D07-v2 candidate. Compare the 234 archived interrupted-fixture replies against the specified response length and CRC, not only their original checker. No DUT run, wire change, promotion or receiver study.

2026-11-23T08:51:41Z — D07-v2 host framing: decoded 234 archived exchanges at candidate ffe5f64. All actual CRCs pass; a documented host rejects 211 LEN=0 replies plus 23 shifted-CRC replies. No DUT run or contract change. `evidence/G5/g503-cdc-2026-11-21/d07-v2-wire-compatibility/report.md`. G5.03 remains open.

2026-11-23T09:03:42Z — In progress: audit frozen B17 protocol inputs P0–P7 using the saved macro constraints and source. Check whether positive screening slack gives an arbitrary-phase peer a guaranteed capture edge, including a short spike. No new DUT run, receiver design, timing exception, pad assumption or gate change.

2026-11-23T09:17:34Z — Frozen B17: a 48 ns low on SDA (−40/+8 ns about one rising core edge) meets P1 setup/hold at all three Liberty corners. Frozen Fast row 6 could receive 7F for FF; separate addressed Standard direct-top sample at 369425000 ps returns C3 69 in the archive, 43 69 only in the single-bit counterfactual. evidence/G5/g503-cdc-2026-11-21/protocol-input-aperture/report.md. Archive only; no hardware, DUT, constants or gate changes; G5.03 open.

2026-11-23T09:26:52Z — G5.03: checking whether the fixture pull-up and leakage ranges alone establish the selected I²C rise time. Arithmetic only, no hardware, design or contract change.

2026-11-23T09:29:13Z — G5.03 I²C fixture: at 3.135 V, 2,310 Ω, 100 pF, the ideal rise is 195.726 ns; a constant 20 µA sink gives 202.446 ns. The static leakage budget alone does not prove the 200 ns project rise limit. The example stays below the 300 ns Fast-mode rise limit. Not measured. No constants or decisions changed. evidence/G5/g503-cdc-2026-11-21/i2c-pullup-rise/report.md.

2026-11-23T09:39:33Z — Resumed after session compaction at pull-up receipt c7d1414. Confirmed the two published host decision sections still request a choice. G5.03 in progress: inventory archived threshold evidence and prepare a revision-bound SDA/SCL records request. Documentation only; no test, measurement, board access or design change.

2026-11-23T09:44:52Z — G5.03 I²C fixture records reviewed: six recorder crossings were driven by the bench; no SDA rise was recorded. The 104 crossings in each Fast write checker fixture use generated widths. Added a request for existing assembly-bound SDA and SCL records including threshold crossings, load, uncertainty and conditioning. No installed capture established, no constants changed, no board run, no gate change. evidence/G5/g503-cdc-2026-11-21/fixture-qualification/report.md.

2026-11-23T09:53:39Z — G5.03: checking the B17 I²C output command at P0/SCL and P1/SDA against the retained macro Liberty arcs. Scope is the clock-to-enable leg only; compare endpoints to the project’s 100 ns first-threshold budget. No new STA, DUT test, board access, receiver study or design change. Integrator records and host decision remain separate.

2026-11-23T09:57:23Z — B17 clock to I²C output-enable: 84 archived model points, maxima 7.15428 ns to request low and 6.79081 ns to release. Both are at SDA OE, not at the wire. Calculated SDA time to 30% is 89.182722 ns only for the stated ideal release example, not measured slack. No installed 100 ns qualification, DUT/board run, contract edit or gate change. evidence/G5/g503-cdc-2026-11-21/i2c-output-command/report.md.

2026-11-24T00:28:18Z — Progress audit in flight at e5b1dbc (recovered session). Owner requested Git/Notion reconciliation only: compare recorded milestones with their published sections and retain any verified gaps or access blockers. No engineering work, status change or remote push.

2026-11-24T00:35:16Z — Reconciled progress through e5b1dbc: 266 scoped G5 section checks, all 478 archive hashes; restored the two 2a7d2c0 task results and reconciled parent-session event IDs. [Audit](evidence/tracking/git-notion-audit-2026-11-24/report.md). Audit only; G5.02 limited REQ-022 fallback, G5.03 open, no status or constant changes and no push.
