# G2 history reconstruction — 2026-11-17

**Documentation audit only. No new engineering acceptance.** All source reads were read-only. No test, checker, synthesis or routing was rerun. No git write, original Notion edit or owner-repository edit was made. Reports and source snapshots below are new artifacts.

## Current evidence and decision

- Stage: [Architecture exploration and selection](https://app.notion.com/p/3f8c71b60183816898a8dad3876e1550) — page `3f8c71b6-0183-8168-98a8-dad3876e1550`.
- **Owner accepted G2 on 2026-11-10.** The work log, live stage content, accepted ADR-001/002/003 and existing commit `7c7e1993f3110683ea5c5186261945334c9e4e95` establish that decision. G3 was unblocked. This audit does not repeat or enlarge that acceptance.
- Selected baseline: **C128**, 256B FF image, 16B TX + 16B RX, nominal 20MHz / 49.995ns screening constraint, 8x4 tiles, no SRAM.
- **Notion properties are stale:** stage `Blocked`; G2.01 `Done`; G2.02–G2.06 `In progress`; G2.07 `Blocked`. The owner-facing WP status sync remained a UI action. These fields are not evidence that the dated gate decision was revoked.
- A32 was retained as a rejected alternative with measured SPI rate failure. B64 was retained with UART RX incomplete and slow-corner setup failure. Their negative results were not converted to passes by selecting C128.
- Physical experiment repository remains local-only pending an owner-provided remote URL. Only C had full routed evidence in G2; later integrated G3/G4 evidence is outside this reconstruction.

## Evidence and provenance rules

- Planned Notion Start/Finish properties are not actual start/finish evidence. Dates below follow source headings; approximate times stay approximate.
- Owner decision, agent self-review, independently authored checker/source review, actual simulation, synthesis, routed timing, route DRC, Magic DRC and silicon are different evidence types.
- Current source copy: `/home/dev/protocol-emulator-asic-qwen`. Historical sources often name `/home/dev/protocol-emulator-asic`; those paths are provenance, not a claim that this audit edited the owner repository. The work-log switch to the qwen work repo is dated 2026-11-12.
- Physical source: `/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110`; input manifest pins work-repo source `6293e0c` and file hashes. A/B/C examples are not the old active G0 counter top or later integrated implementation. The prior CPU was excluded and archived separately.
- **Assumptions/constants:** no implementation, test, timing or resource constant changed. Integer-baud arithmetic below is an audit calculation only. No new completion date is inferred from a title.
- [Structured report](g2-history.json); [exact source inventory and SHA256 snapshots](sources-g2/source-index.json); [read-only work-repo git history](sources-g2/git-log-g2-readonly.txt); [physical git history](sources-g2/git-log-g205-physical-readonly.txt); [full original work log](sources-g2/docs-work-log.snapshot.md). Raw Notion responses and decoded text are preserved in `sources-g2/notion-live-*.json` / `.txt`.

## Source inconsistencies retained

### G2-history-01: Stale Notion state properties
Live stage State Blocked; G2.01 Done; G2.02–.06 In progress; G2.07 Blocked. Dated owner acceptance is in live content/work log and7c7e199.

**Disposition:** Keep both; use dated acceptance for history, not a title/status inference. Owner controls any administrative sync.
Sources: [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt); [sources-g2/notion-live-g203.txt](sources-g2/notion-live-g203.txt); [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt); [sources-g2/notion-live-g206.txt](sources-g2/notion-live-g206.txt); [sources-g2/notion-live-g207.txt](sources-g2/notion-live-g207.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md)

### G2-history-02: A UART RX storage mismatch
Comparison table says120B. Current A uart-rx/program.json has26rows×4B=104B; cycle budget corroborates26rows. Representative aggregate then684B, not700B if computed from120B.

**Disposition:** Report source inconsistency; do not rewrite comparison or infer an older missing program.
Sources: [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md); [evidence/G2/g202-mapping-2026-11-09/uart-rx/program.json](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/uart-rx/program.json); [evidence/G2/g202-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/cycle-budget.md)

### G2-history-03: UART named baud versus programmed integer timing
174ticks/bit at20MHz equals114942.52873563218baud,−0.223499% from115200. C fixture explicitly uses MSB-first. These fixture checks do not independently establish standard UART/electrical acceptance.

**Disposition:** Keep historical115200-named result, state actual timing/fixture boundary. No constants or source changed.
Sources: [evidence/G2/g202-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/cycle-budget.md); [evidence/G2/g203-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/cycle-budget.md); [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md)

### G2-history-04: B physical smoke protocol label
G2.05 report labels B smoke SPI0. Retained b64/test/tb_b64.sv configures TX16/RX0 and UART-like pin0 transmission;28037ticks matches retained B UART TX log.

**Disposition:** Mark protocol identity inconsistent. Adapter smoke remains recorded result; no additional SPI proof granted.
Sources: [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/b64/test/tb_b64.sv](sources-g2/g205-physical/b64/test/tb_b64.sv); [evidence/G2/g203-mapping-2026-11-09/uart-tx/native.log](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/uart-tx/native.log)

### G2-history-05: Acceptance note time versus commit time
Live stage note approximates~15:55Z on2026-11-10; gate commit7c7e199 records22:40:50+07:00 (15:40:50Z).

**Disposition:** Use calendar date for owner acceptance; preserve each source timestamp, no invented exact decision instant.
Sources: [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [sources-g2/git-log-g2-readonly.txt](sources-g2/git-log-g2-readonly.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md)

### G2-history-06: A physical run.log is a retained failed attempt
a32/test/run.log records done0/fault0/reason13/tx0 and ADAPTER FAIL, whereas later report/work-log/replays record A pass3522ticks/tx2.

**Disposition:** Keep original fail and later recorded pass distinct; this audit did not rerun or relabel either.
Sources: [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/a32/test/run.log](sources-g2/g205-physical/a32/test/run.log); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md)

## Work-package history

### G2.01 — Define candidate semantics and evaluation harness

- Notion: [3f8c71b6-0183-8140-89b5-f88f87d82319](https://app.notion.com/p/3f8c71b60183814089b5f88f87d82319); [live source snapshot](sources-g2/notion-live-g201.txt).
- Live status property: **Done**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Candidates share approved workload and environment assumptions; pin events, stalls, memory latency and total-cost metrics are observable.
- Required output: Trace-capable evaluation harness and explicit parameter/operation definitions for three bounded candidates.

**Current evidence**

- Finite G2.01 scope completed 2026-11-09 and included in owner-accepted G2 gate on 2026-11-10. A10 short cases plus actual2M; C29 short cases plus actual2M; B evidence reused only with exact-current-source qualifications.
- 32/32 corrected checker tests; A2,032/C7,014 paired finite edges and143/130 accepted pulses. Linked A32 ChipSim witness:511signals/4,124events/36publicports.
- The completion review separately records259 selected expected operation paths,39/39 finite startup captures,28,865 producer bindings/17 protected sources/276 package files, and466 B reuse bindings. These counts have different meanings and are not one summed test suite.

**Dated milestones**

1. **2026-10-18 — G2.01 planning and independent-workflow boundary.** Shared comparison draft starts from owner-approved G1; prior CPU excluded. Active owner repo restored to G0 counter 8c6c4b8; old Qwen CPU preserved separately, not Candidate A. G2 unpassed.
   Evidence type: `owner_direction_and_documentation`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [docs/g2-evaluation-plan.md](sources-g2/local-repo/docs/g2-evaluation-plan.md); [docs/workflow-separation.md](sources-g2/local-repo/docs/workflow-separation.md); `evidence/G2/g201-planning-2026-10-18/`.
   Existing commits: `c70c2a13521b76e66ff77bf9e6772ffb92f8a738`.
2. **2026-10-18 — Owner thesis, strict programming policy and timing representation.** Owner chooses fine-grained state/control of fixed generic hardware; whole-system area/flexibility over programming ease. Reject unsupported schedules, no silent repair; Hz/cycle representation and explicit tolerances, no new numerical limits. Textual input/memory examples are hand-derived, not hardware qualification.
   Evidence type: `owner_direction_and_documentation`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [docs/g2-state-representation-draft.md](sources-g2/local-repo/docs/g2-state-representation-draft.md); `evidence/G2/g201-representation-examples-2026-10-18/`.
3. **2026-10-19 — Visual input/memory demonstrations and control-table direction.** Input demo trace100→110→111 and reset/six stated pipeline states pass; separate memory demo reset/nine legal edge checks pass. Owner approves visual representation only, not memory/resources. Program→compiled control table→unchanged hardware; distinguish issue/effect and known versus variable delay.
   Evidence type: `bounded_simulation_and_owner_method_approval`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `examples/g2-state-demo/`; `evidence/G2/g201-control-timing-direction-2026-10-19/`.
4. **2026-10-20 — HDL-first method and isolated control model.** Owner chooses SystemVerilog hardware modeling. Isolated control demo15/15 Icarus cases pass; intentionally too-early-output expectation fails edge3. Initial missing-VCD/setup captures retained. Prototype capacities/latencies not approved chip resources.
   Evidence type: `bounded_simulation_and_owner_method_approval`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `examples/g2-control-model/`; `evidence/G2/g201-hdl-first-model-review-2026-10-20/`.
5. **2026-10-21 — Control framework agreed.** Owner agrees loaded controls act on fixed hardware with explicit issue/effect offsets; not exact model interface, memory, ISA or architecture approval.
   Evidence type: `owner_direction`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `evidence/G2/g201-control-framework-approval-2026-10-21/`.
6. **2026-10-27 — Logic-table correction and cross-protocol search order.** Owner replaces operations-list/diagram-first ordering with real state+connections→next-state table; reset_release_s1 remains proposed, no executable reset proof. Search order: protocol similarities→connections→logic→timing.
   Evidence type: `owner_direction_and_source_review`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [docs/g2-logic-table-draft.md](sources-g2/local-repo/docs/g2-logic-table-draft.md); [docs/g2-hardware-state-01.md](sources-g2/local-repo/docs/g2-hardware-state-01.md); `evidence/G2/g201-proposal-reevaluation-2026-10-27/`.
7. **2026-10-27 — Protocol similarity fixtures.** 13 bounded native/instrumented reference cases pass: UART TX/RX and errors, SPI0–3, I2C Standard/Fast/read/write/repeated START/stretch/timeout. Independent decoding and intentional wrong SPI check retained. Event-driven ideal fixtures are not programmable candidate or physical proof.
   Evidence type: `bounded_reference_simulation`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `evidence/G2/g201-protocol-similarity-2026-10-27/report.md`; `examples/g2-protocol-similarity/`.
8. **2026-10-30 — Connected serial slice and fetch components.** New explicit ChipSim checkout feature20/20 focused tool tests. Serial slice2,432 correspondence cases plus557,056 independent one-edge cases/4,352 sequences; six fetch variants24,126 edges/847,062 comparisons. First import inconclusive and wrong expectations fail as intended. Component evidence only; no candidate winner.
   Evidence type: `component_and_tool_tests`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); `evidence/G2/g201-connected-model-2026-10-30/`.
9. **2026-10-30T12:45:40.049114+00:00 — Bounded search report cutoff.** A32 analytic SPI conflict≥28ticks/bit; C128 analytic timing/storage conflicts; B64 best measured continuation, not winner. B20 positives/28,892 comparisons and3 intended failures; original same-edge lookahead bypass and untaken-invalid-target bugs retained before corrected final-source results. B262 optimized execution bits exceeds256 guardrail. Isolated physical run still detailed-routing,694 intermediate violations, not final result.
   Evidence type: `historical_report_cutoff`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); `evidence/G2/g201-connected-model-2026-10-30/search-report-support/`.
10. **2026-11-03 — Reusable HDL harness verified; owner rejects B-only completion.** B64 happy/timeout/STOP simulations exit0 with11,920/11,929/11,660 checks;14 checker tests and12 corrupted-input rejections. Instrumented B capture INVALID due12 unelaborated p: events, not PARTIAL. Owner retains A/B/C and selects option2: all three executable and tested before G2.01 closes.
   Evidence type: `owner_scope_and_bounded_tests`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `evidence/G2/g201-evaluation-harness-2026-11-03/`.
11. **2026-11-04 — Owner resolves C ORIGIN0/static-invalid timing.** C ORIGIN0 faults first edge strictly after a missed enabled deadline, no catch-up; A/C reject known static invalidity once complete resident OLD-held-valid before due. Dynamic guards remain eligible-edge; global veto precedes effects.
   Evidence type: `owner_semantic_decision`. Sources: [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt); [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt); [evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md](sources-g2/local-repo/evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md).
12. **2026-11-04 — Fresh A6/C6 limited retests; qualified publication and HOLD.** 12 frozen checker PASS results: A82,525 checks/300 paired edges; C164,916/624. Scalar witnesses supported. Ten narrow cases metadata not enforced; five raw-consume PRE1 contradict literal false metadata although accepted effects vetoed. Full declared narrow acceptance withheld; old A prefreeze fail/C provenance-qualified smoke/FAULT00 rejection remain; empty grants/postrun HOLD.
   Evidence type: `qualified_simulation_not_full_acceptance`. Sources: [evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md](sources-g2/local-repo/evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md).
13. **2026-11-06 — Read/hash progress check and private backup.** A/B/C remain separate examples, active top counter; all12 completed manifests and54 RTL bindings matched in then-current inspection. G2.01–.06 In progress,.07/G2 Blocked. Existing isolated fetch post-route artifacts reviewed without new run. Private backup0c45c60 pushed with Actions disabled; no engineering restart.
   Evidence type: `read_only_review_and_historical_publication`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/g2-implementation-check-2026-11-06.md](sources-g2/local-repo/docs/g2-implementation-check-2026-11-06.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt).
   Existing commits: `0c45c6015b7e0634b7a110013e65be27e0987101`.
14. **2026-11-07T14:21:02.549007+00:00 — Owner approves new G2.01 completion preparation.** Owner adopts accepted-work/global-veto semantics with raw intent separate. Fresh evidence preparation starts; prior HOLD and exact grant boundary preserved; no automatic native execution.
   Evidence type: `owner_restart_scope`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [docs/g2-semantics-and-harness-2026-11-07.md](sources-g2/local-repo/docs/g2-semantics-and-harness-2026-11-07.md).
15. **2026-11-07T15:02:35.162491+00:00 — Synthetic sequence stops on genuine fixture failure.** Trace8/8/common18/18/timing6/6 pass; regression17/18 with missing base-trace-schema source binding. Strict checker rejects; sequence stops, remaining grants suspended; no retry of old attempt.
   Evidence type: `failed_attempt_and_stop`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt).
16. **2026-11-07T15:41:28.254818+00:00 — Fresh reviewed synthetic sequence51 passes.** New regression18/18+short8/8+resident9/9+safety16/16 pass. Native still held. 2026-11-08 independent outcome review retains prelaunch missing-second-review-binding qualification; no retrospective waiver.
   Evidence type: `checker_tests_with_process_qualification`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt).
17. **2026-11-08T11:50–14:44Z (source checkpoint labels) — Repeated source-only HOLD/review/grant preparation.** Old orchestration versions held for concrete exception/STOP/stored-receipt gaps; new versions reviewed without inherited approval.41 grants issued unconsumed; final manifestv1 HOLD for omitted carry-forward identity, v2 preserves history. Source definitions are not execution or DUT passes; every checkpoint retained in work-log ledger.
   Evidence type: `source_preparation_holds`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `evidence/G2/g201-completion-2026-11-07/README.md`.
18. **2026-11-08T14:55Z — First ordinary native run fails; GLOBAL_STOP_NO_RETRY.** A input-prefix0 assembly/compile/simulation exit0, checker exit1:89,301 checks/10 errors. A WAIT fire-retirement conflated with resident eligibility (9 resident failures+fire-set). Not established DUT failure or pass. First grant consumed, later40 suspended; no later native/Chip/WD continuation.
   Evidence type: `failed_attempt_and_global_stop`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt).
19. **2026-11-08T15:09–17:55Z (source checkpoint labels) — Completion HOLD then source-only correction plan.** Five-deliverable audit incomplete. Owner permits new four-case checker/source review, then synthetic plan; 17:30 plan HOLD because required no-shell launch unsupported. Corrected supported-bash plan preparation follows;17:55 one conditional synthetic run approval is not actual test.
   Evidence type: `owner_scoped_preparation_and_hold`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt).
20. **2026-11-08T17:59:29Z — Owner STOP supersedes conditional approval.** Conditional17:55 synthetic run never occurred; corrected handoff/final clear/result absent at sync. Documentation reconciliation only18:06–18:09; old GLOBAL_STOP and evidence unchanged.
   Evidence type: `owner_stop`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); `evidence/G2/g201-completion-2026-11-07/README.md`.
21. **2026-11-09T01:52:14.909292+00:00 — Explicit owner resume; new paths.** Owner says finish G2.01; new completion root, not old driver/grant reuse. Four-case checker32/32 actual tests pass01:54. Old STOP/failures preserved.
   Evidence type: `owner_restart_and_checker_tests`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); `evidence/G2/g201-completion-2026-11-09/restart-authority-and-source-baseline.json`; [evidence/G2/g201-completion-2026-11-09/checker-baseline32-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/checker-baseline32-result.json).
22. **2026-11-09T02:09:35.027713+00:00 — A10 finite native suite complete.** 2,032 paired edges/143 accepted pulses; direct registered consumption/internal VCD joins. Dependency/fixture/parser/host-pulse integration failures retained; unchanged candidate/shared RTL. Not full protocols.
   Evidence type: `finite_native_evidence`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g201-completion-2026-11-09/A-finite-results.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/A-finite-results.json).
23. **2026-11-09T02:21:37.820360+00:00 — C29 finite native suite complete.** 7,014 paired edges/130 accepted pulses; SCALAR/PHASE/BYTE/origins/gates/limits/prefix/cancellation/capacity. Failed helper import retained; sibling layout fix not DUT rewrite.
   Evidence type: `finite_native_evidence`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g201-completion-2026-11-09/C-finite-results.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/C-finite-results.json).
24. **2026-11-09T02:32–02:45Z (source checkpoint labels) — Actual2M and linked ChipSim evidence.** A/C native2000000oldRUN edges each, five assertion groups0 failures. Original watchdog parser checks fail on initial parameter VCD; v9 parser33 tests and separate exact v10 postrun checks/safety pass, no producer relabel. Older same-basename applicability rejection retained. A linked witness511signals/4124events/36ports passes unchanged validator after EOF fixture fix/six variants; old B capture remains invalid.
   Evidence type: `bounded_native_and_capture_evidence`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g201-completion-2026-11-09/completion-report.md](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/completion-report.md); [evidence/G2/g201-completion-2026-11-09/watchdog-A-v10-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/watchdog-A-v10-result.json); [evidence/G2/g201-completion-2026-11-09/watchdog-C-v10-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/watchdog-C-v10-result.json); [evidence/G2/g201-completion-2026-11-09/chipsim-linked-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/chipsim-linked-result.json).
25. **2026-11-09T02:52:08.666803+00:00 — Finite completion reviewed and published.** Current-agent final audit28,865 producer bindings/17 protected sources/276 package files no findings; reuse466 bindings;259 selected operation paths;startup39/39. Notion G2.01 Done finite scope; G2 still Blocked/unpassed at this point. No independent human certification.
   Evidence type: `current_agent_review_and_publication`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [evidence/G2/g201-completion-2026-11-09/completion-report.md](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/completion-report.md).
   Existing commits: `ef94bf04e7a54ae1e3355cc56b0bdf94c098e230`, `6293e0c62d765cb3e23dec10a1d1c9627d6ad3be`.
26. **2026-11-10 ~15:55Z (Notion acceptance note) — Owner accepts G2 stage.** Owner accepts baseline/ADRs/record updates and allows G3; does not enlarge finite G2.01 coverage or erase stopped attempts.
   Evidence type: `owner_gate_acceptance`. Sources: [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- Finite selected semantics and operands, not full protocol qualification, universal/formal retirement or reset/clock-loss proof.
- Original native watchdog attempt checker failures remain failed; new v10 post-run checks bind exact v9 checker separately. Independent checks cover bounded internal landmarks and full public/clock calendar; full2M every-edge internal assertions are native SHA-bound receipts, not independently proved state.
- Linked A witness is not repaired historical B capture, same-timestamp delta-order/statement-stepping/writer causality, or physical proof. Earlier STOP/HOLD, exhausted/suspended grants and failed attempts remain history.
- Final audit is current-agent review, not independent human certification or G2 gate acceptance by itself.

**Artifacts**

- [evidence/G2/g201-completion-2026-11-09/completion-report.md](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/completion-report.md)
- [evidence/G2/g201-completion-2026-11-09/A-finite-results.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/A-finite-results.json)
- [evidence/G2/g201-completion-2026-11-09/C-finite-results.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/C-finite-results.json)
- [evidence/G2/g201-completion-2026-11-09/watchdog-A-v10-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/watchdog-A-v10-result.json)
- [evidence/G2/g201-completion-2026-11-09/watchdog-C-v10-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/watchdog-C-v10-result.json)
- [evidence/G2/g201-completion-2026-11-09/chipsim-linked-result.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/chipsim-linked-result.json)
- [evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md](sources-g2/local-repo/evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md)
- [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md)

**Next / blocked**

- No G2.01 engineering restart in this audit. Preserve reusable package and failed campaigns; later verification/physical stages own wider coverage. Live property Done agrees only with finite completion.

**Detailed source steps:** work-log journal indices 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42. Verbatim text is in the JSON and full work-log snapshot.

### G2.02 — Model and map candidate A: sequential engine

- Notion: [3f8c71b6018381848e04f4454f44ef9b](https://app.notion.com/p/3f8c71b6018381848e04f4454f44ef9b); [live source snapshot](sources-g2/notion-live-g202.txt).
- Live status property: **In progress**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Each workload mapping executes in the model; pass/fail and assumptions are recorded for each contract; failed mappings are retained as evidence.
- Required output: Runnable baseline mappings, event traces, memory counts and critical-path cycle analysis for candidate A.

**Current evidence**

- A32 sequential row engine mappings delivered; alternative rejected for measured SPI rate constraint, not for missing all outputs.
- UART TX156B, UART RX104B in retained current26-row program, SPI0/3 each184B, I2C100/400 each240B. One image at a time; current representative aggregate684B exceeds256B.
- SPI0/3 complete16B full-duplex at28ticks/bit (714,285.71baud), failing1MHz; I2C200/50tick data periods meet nominal100/400kHz in ideal digital fixture.

**Dated milestones**

1. **2026-10-30 — A32 bounded proposal, not executable full mapping.** 32-bit scalar/one-held-row/no-lookahead analysis predicts≥7ticks/action and≥28ticks full-duplex SPI bit versus20tick1MHz budget. No complete executable A mapping or architecture adoption at cutoff. Prior CPU excluded.
   Evidence type: `analytic_negative`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt).
2. **2026-11-03–04 (source date labels) — A branch retained, executor built; narrow tests qualified.** Owner option2 requires all3 tested. Scalar A witness21,746 checks/93 paired edges supported; fresh6-case A checker PASS counts82,525/300edges but five A/C raw-consume metadata contradictions mean no full declared narrow acceptance. Static-invalid immediately on OLD held-valid owner decision; postrun HOLD.
   Evidence type: `qualified_finite_tests`. Sources: [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt); [evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md](sources-g2/local-repo/evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md).
3. **2026-11-06 — Partial tracking, no mapping promotion.** Read-only current-source check confirms A executable but full UART/SPI/I2C mappings incomplete; G2.02 In progress, exact grants exhausted.
   Evidence type: `read_only_progress`. Sources: [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt); [docs/g2-implementation-check-2026-11-06.md](sources-g2/local-repo/docs/g2-implementation-check-2026-11-06.md); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md).
4. **2026-11-09T07:31:05.441+00:00 — UART TX mapping.** 39rows156B,2byte and16byte native+independent checker;16B run27882ticks and exact1740tick frame periods. ChipSim16B supporting run-2 agrees.7ticks/row model exposed; readmemh single-word-range quirk retained.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g202-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/cycle-budget.md); `evidence/G2/g202-mapping-2026-11-09/uart-tx-16byte/`.
5. **2026-11-09T08:15:04.350+00:00 — UART RX mapping.** 26rows104B;371FIRE events,16 readback bytes,END28090ticks. Initial direction0 reversed nonpalindromic data; direction1 corrected. Native+ChipSim+checker PASS on ideal peer.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); `evidence/G2/g202-mapping-2026-11-09/uart-rx/`.
6. **2026-11-09T08:37:33.642+00:00 — UART RX contract-pin fix and stop-fault limitation.** Rebase RX pin0→contractuio1; condition9 unconnected-high stop check replaced by observed1. Negative low-stop byte5 causes relock/desync then TLIMreason11 with15RX, not immediate full-width framing error. WAIT no per-wait timeout/gate_wait_limit not consumed; carry gap forward.
   Evidence type: `corrected_mapping_and_negative_limit`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); `evidence/G2/g202-mapping-2026-11-09/uart-rx/stopfault-negative/README.md`; [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt).
7. **2026-11-09T10:49:08+00:00 — SPI0/3 full-duplex measured;1MHz FAIL.** 46rows184B;616FIRE events/16MOSI/16RX and4312ticks, native+ChipSim+checker. Four7tick rows/bit gives28tick714286baud max,28.6% below1MHz; modes1/2 structural analysis only. Route OE, LOOP next, source-select issues fixed in mapping/TB; no silently faster primitive.
   Evidence type: `measured_failed_baseline_constraint`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g202-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/cycle-budget.md); `evidence/G2/g202-mapping-2026-11-09/spi0/`; `evidence/G2/g202-mapping-2026-11-09/spi3/`.
8. **2026-11-09 — I2C100/400 mappings and outputs complete.** 60rows240B,16ACKed bytes;795FIRE events;29325/7725ticks;200/50tick SCL periods native+ChipSim+checker PASS. Ninth SHIFT illegal, release uses LIT80+DRIVE. Storage156/104/184/240B per mapping, aggregate684B over256B; one protocol/image. All card outputs ready for owner completion review, failed SPI retained.
   Evidence type: `protocol_mapping_and_budget_analysis`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g202-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/cycle-budget.md); [sources-g2/notion-live-g202.txt](sources-g2/notion-live-g202.txt).
   Existing commits: `4272f9df95e1b28847fa9910956b16a5ff7834af`.
9. **2026-11-10 — Rejected alternative retained; gate accepted.** Comparison rejects A for SPI constraint despite lowest pre-route area; owner accepts selected C128 baseline, directs G2.02–.07 Done status sync. A negative and RX stop limitation not repaired or waived by gate.
   Evidence type: `owner_gate_acceptance`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- A UART RX stop-fault negative eventually TLIM reason11/rx15; not immediate full-bit framing error. WAIT has no per-wait timeout.
- SPI1/2 only structural analysis in this multibyte mapping. UART174tick bit period is about114,942.53baud, not exact115200; peer fixtures match their programmed timing.
- A low pre-route area does not establish full PnR closure. Historical comparison lists120B UART RX whereas retained program is104B; both source claims retained.

**Artifacts**

- [evidence/G2/g202-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g202-mapping-2026-11-09/cycle-budget.md)
- `evidence/G2/g202-mapping-2026-11-09/uart-tx/`
- `evidence/G2/g202-mapping-2026-11-09/uart-tx-16byte/`
- `evidence/G2/g202-mapping-2026-11-09/uart-rx/`
- `evidence/G2/g202-mapping-2026-11-09/spi0/`
- `evidence/G2/g202-mapping-2026-11-09/spi3/`
- `evidence/G2/g202-mapping-2026-11-09/i2c100/`
- `evidence/G2/g202-mapping-2026-11-09/i2c400/`

**Next / blocked**

- Owner-directed Done sync is administrative and still stale in live Notion. Retain rejected-candidate failed SPI and RX stop limits; no A engineering work requested.

**Detailed source steps:** work-log journal indices 43, 44, 45, 46, 47, 48. Verbatim text is in the JSON and full work-log snapshot.

### G2.03 — Model and map candidate B: concurrent I/O

- Notion: [3f8c71b60183814ea013e8219e0cf7d3](https://app.notion.com/p/3f8c71b60183814ea013e8219e0cf7d3); [live source snapshot](sources-g2/notion-live-g203.txt).
- Live status property: **In progress**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Pin-event cycle, simultaneous effects and stall behavior are explicit; mappings meet or fail the same contracts used for candidate A.
- Required output: Exact compound-operation semantics and runnable baseline mappings for candidate B.

**Current evidence**

- B64 concurrent active/lookahead candidate executable and tested; baseline mapping UART TX/SPI0/SPI3/I2C100/I2C400 pass retained fixture checks. UART RX remains not PASS.
- Retained UART RX native log ends done0/fault0/reason00/ticks60000/rx12. Narrative describes12–14 of16 in attempts; do not promote partial bytes to success.
- Storage UART TX144B/RX120B/SPI176B/I2C152B;20tick SPI and200/50tick I2C data periods have disclosed cold-fetch boundary overhead.

**Dated milestones**

1. **2026-10-30 — Executable B64 search member, not winner.** Final-source independent20 positives/28892 checks SPI0–3 single-byte/UARTTX;3 deliberate wrong requirements fail. Old lookahead same-edge bypass/invalid untaken target bugs retained before corrected final results.267declared/262optimized execution bits exceeds256guardrail plus107support, not mapped chip cost. Multibyte images assembled-only at cutoff.
   Evidence type: `bounded_candidate_simulation`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g203.txt](sources-g2/notion-live-g203.txt).
2. **2026-11-03–04 (source date labels) — Reusable B harness and separately scoped extension evidence.** Happy/timeout/STOP139 paired-edge traces; counts11920/11929/11660,checker14tests/12corrupt rejections. P20/H32/E25/S13 andB40 named-class ledgers retained separately, no arithmetic mega-suite. Combined B ChipSim capture invalid p: identity. Owner retains B branch and all3 executable requirement.
   Evidence type: `finite_tests_and_invalid_capture`. Sources: [sources-g2/notion-live-g201.txt](sources-g2/notion-live-g201.txt); [sources-g2/notion-live-g203.txt](sources-g2/notion-live-g203.txt); `evidence/G2/g201-option2-execution-2026-11-04/reports/B-extended-result.md`.
3. **2026-11-09 — Qualified B reuse, no rerun for G2.01.** 466bindings in reuse audit;E25cases25 andS13cases13 passing, other ledgers scope retained; G2.03 still needs baseline mappings.
   Evidence type: `qualified_exact_source_reuse`. Sources: [evidence/G2/g201-completion-2026-11-09/qualified-reuse-audit.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/qualified-reuse-audit.json); [sources-g2/notion-live-g203.txt](sources-g2/notion-live-g203.txt).
4. **2026-11-09 — Baseline UART TX and SPI0.** Warm due>0 pipeline1tick, cold due0/jump8edges. UARTTX18rows144B16bytes PASS;174tick bits. SPI022rows176B16MOSI/16RX PASS;20tick1MHz within bytes,~882kHz average due32tick byte boundary. Native+ChipSim+checker. Route OE and peer bit-order bugs fixed.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g203-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/cycle-budget.md); [sources-g2/notion-live-g203.txt](sources-g2/notion-live-g203.txt).
5. **2026-11-09 — I2C100/400 after host-counter bug.** Initial host_bad13 from shared peer/host module counter corrupting tx_address; separate counter fixes TB.19rows152B;16bytes/ACK PASS. SCL200/50ticks exact within byte,~93.3/~359kHz averages with cold-fetch overhead. Spurious init START/STOP disclosed. Native/checker and limited supporting ChipSim artifacts.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g203-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/cycle-budget.md); [sources-g2/notion-live-g203.txt](sources-g2/notion-live-g203.txt).
6. **2026-11-09 — SPI3 PASS; UART RX not PASS.** SPI322rows176B,16MOSI/16RX native PASS; modes1/2 only structural analysis in this multibyte mapping. UART RX15rows120B174tick within-byte sampling but waits~2.3k ticks vs~522between starts,12–14of16received; retained log ends60000ticks done0 fault0 rx12. Not complete.
   Evidence type: `partial_mapping_and_unresolved_failure`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g203-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/cycle-budget.md); [evidence/G2/g203-mapping-2026-11-09/uart-rx/native.log](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/uart-rx/native.log).
   Existing commits: `4272f9df95e1b28847fa9910956b16a5ff7834af`.
7. **2026-11-10 — B rejected with measured implementation risk.** B pre-route11slow-corner setup violations WNS−3.024ns and UART RX open; no B full PnR. Strong fallback, not selected. Owner gate acceptance includes documentation/status sync, not a new UART RX pass.
   Evidence type: `owner_gate_acceptance_with_rejected_candidate_limits`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- No repaired valid linked B ChipSim capture inherited from G2.01; component/native ledgers stay separately scoped.
- B slow-corner pre-route setup has11 violations and−3.024ns WNS. No full B PnR.
- Final mapping SPI1/2 structural only; earlier bounded single-byte SPI0–3 tests are different scope. UART RX budget remains inadequate; no silent relaxation.

**Artifacts**

- [evidence/G2/g203-mapping-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g203-mapping-2026-11-09/cycle-budget.md)
- `evidence/G2/g203-mapping-2026-11-09/uart-tx/`
- `evidence/G2/g203-mapping-2026-11-09/uart-rx/`
- `evidence/G2/g203-mapping-2026-11-09/spi0/`
- `evidence/G2/g203-mapping-2026-11-09/spi3/`
- `evidence/G2/g203-mapping-2026-11-09/i2c100/`
- `evidence/G2/g203-mapping-2026-11-09/i2c400/`
- [evidence/G2/g201-completion-2026-11-09/qualified-reuse-audit.json](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/qualified-reuse-audit.json)

**Next / blocked**

- Retain B as rejected alternative/fallback with UART RX and timing risk open. Owner G2 acceptance did not turn its RX attempt into a pass; stale In progress property awaits owner sync.

**Detailed source steps:** work-log journal indices 49, 50, 51. Verbatim text is in the JSON and full work-log snapshot.

### G2.04 — Model and map candidate C: timer/shifter sequencer

- Notion: [3f8c71b6018381ce8f30c864e1a7149e](https://app.notion.com/p/3f8c71b6018381ce8f30c864e1a7149e); [live source snapshot](sources-g2/notion-live-g204.txt).
- Live status property: **In progress**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Conditional responses, repeated start, stretching and runtime input dependencies are evaluated; configuration storage and control overhead are included.
- Required output: Configuration semantics, sequencer model and actual baseline protocol configurations.

**Current evidence**

- C128 SCALAR/PHASE/BYTE selected and owner accepted as G2 baseline. Six named baseline mapping fixtures (UART TX/RX, SPI0/3, I2C100/400) pass in model; repeated START/stretch/ACK–NACK branch probes also pass.
- Each baseline mapping uses16rows×16B=256B, no remaining row headroom. Extended repeated-START/stretch/branch probes use15/13/15rows.
- Native simulation, fixture checker and supporting ChipSim observations exist for selected cases. Runtime wire input determines ACK/NACK branch and stretch wait behavior.

**Dated milestones**

1. **2026-10-30 — C128 analytic proposal/conflicts.** SCALAR/PHASE/BYTE format, one resident descriptor/two timed phases/no lookahead;391proposed execution/fetch bits vs256guardrail. Separate19tick ACK/ownership descriptor too late in that Fast-I2C mapping. Not executable baseline, no universal impossibility proof.
   Evidence type: `analytic_negative`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt).
2. **2026-11-03–04 (source date labels) — C branch executable; semantic decision and qualified tests.** Owner ORIGIN0 earliest missed-deadline fault and immediate known-static-invalid rejection. Fresh6C checkerPASS164916checks/624edges; narrow raw-intent metadata qualification and old receipts/failures preserved. No full mapping acceptance.
   Evidence type: `owner_semantics_and_qualified_tests`. Sources: [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt); [evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md](sources-g2/local-repo/evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md); [evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md](sources-g2/local-repo/evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md).
3. **2026-11-09 — G2.01 C29 finite completion separate from mapping.** 29shortcases+actual2M watchdog later reviewed; resident microcommands do not automatically cover standalone scalar classes. No full protocol or physical result transferred from this finite harness.
   Evidence type: `finite_native_evidence`. Sources: [evidence/G2/g201-completion-2026-11-09/completion-report.md](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/completion-report.md); [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt).
4. **2026-11-09 — C mapping starts; UART TX.** 16rows256B full image;TX115200-named MSB-first fixture,174tick data grid/1816tick frame;16CAP+stopPASS,29113ticks native+ChipSim+checker. Stop literal1 wrong forMSB fixed80; peer bit-order and absolute-loop-limit bugs corrected.19ticks/row,WAIT=N+19;TXwrites beforeseal,256B parameter explicit.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md); [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt).
5. **2026-11-10 — UART RX PASS after PHASE count fault.** Initial attempt raw_illegal13tick2126 due doubled residualPHASE/ninthshift; fixed startWAIT155/single8-pairPHASE.16RXREADexact,28083ticks,native+ChipSim+checker. WAITstop2/commit carrier andMSB-first peer documented.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); `evidence/G2/g204-candidate-c-2026-11-09/uart-rx/`; [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md).
6. **2026-11-10 — SPI0/3 1MHz within CS windows.** Both16rows256B;20ticks/bit,16MOSI/16RX. Mode0ticks5049/312tickbyte;mode3ticks5353/331tickbyte. Mode3 extraDRIVE and halves swapped. pin_cmd3 wasrelease notLow, hardcoded zero image/integer MISO index issues retained/fixed in fixture mapping. Native+ChipSim+checker PASS for0/3; no multibyte1/2result inferred.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md); `evidence/G2/g204-candidate-c-2026-11-09/spi0/`; `evidence/G2/g204-candidate-c-2026-11-09/spi3/`.
7. **2026-11-10 — I2C100/400 baseline PASS.** 16rows256B: BYTE load/drive+PHASE. SCL200/50ticks data period;byte1737/537;run27971/8771;16CAP+RXzeros. Initial SDA-Low causes empty START/STOP before real pair (2starts/2stops),19tickACK windows disclosed. Native+ChipSim+wirechecker PASS; ideal digital behavior not full electrical envelope.
   Evidence type: `protocol_mapping_simulation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md).
8. **2026-11-10 — Extended behaviors and configuration overhead.** RepeatedSTART15rows/3499ticks(2S1P,secondbyte noACK);stretch13rows/500ticklow/1521ticks;ACK/NACK15rows branch reason01ticks676 versus02ticks596/noSTOP. All native+checkers+ChipSim PASS; runtime wire input changes control path.16rowcap;128/256Bimage,16Bbuffers,32static+14armbits,~366control+~300payloadstate,21+Nhostticks.
   Evidence type: `extended_behavior_simulation_and_cost_documentation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g204.txt](sources-g2/notion-live-g204.txt); [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md).
   Existing commits: `4272f9df95e1b28847fa9910956b16a5ff7834af`.
9. **2026-11-10 — C selected; owner accepts baseline.** C128only all6named baseline mappings plus3extendedprobe families and fullPnR, adopted by owner gate. Simulated/mapping scope, earlier Fast-I2C analytic/physical limitations and nonstandard UART fixture must stay visible.
   Evidence type: `owner_gate_acceptance`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- Simulated fixtures are not the later integrated G3/G4 design, all protocol modes, pad/electrical envelope or silicon. C128 baseline is provisional even though G2 gate accepted.
- UART mappings explicitly use MSB-first fixtures; do not silently claim standard LSB-first UART qualification.174ticks at20MHz gives114,942.53baud (−0.2235% from115200), with boundary overhead.
- I2C initialization discloses extra empty START/STOP and19tick ACK windows. SPI1/2 not independently established by these multibyte C mappings; all six cases do not mean every mode/protocol requirement.
- Known initial UART RX PHASE/raw_illegal, pin_cmd3 release versus Low, source/pattern/loop-limit fixture failures are retained.

**Artifacts**

- [evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md](sources-g2/local-repo/evidence/G2/g204-candidate-c-2026-11-09/cycle-budget.md)
- `evidence/G2/g204-candidate-c-2026-11-09/uart-tx/`
- `evidence/G2/g204-candidate-c-2026-11-09/uart-rx/`
- `evidence/G2/g204-candidate-c-2026-11-09/spi0/`
- `evidence/G2/g204-candidate-c-2026-11-09/spi3/`
- `evidence/G2/g204-candidate-c-2026-11-09/i2c100/`
- `evidence/G2/g204-candidate-c-2026-11-09/i2c400/`
- [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md)

**Next / blocked**

- Proceed from accepted C baseline into later implementation/verification stages; those reports, not this audit, decide their acceptance. Preserve fixture and physical boundaries. Live In progress property is stale.

**Detailed source steps:** work-log journal indices 52, 53, 54, 55, 56, 57. Verbatim text is in the JSON and full work-log snapshot.

### G2.05 — Run memory and datapath implementation experiments

- Notion: [3f8c71b6018381908a7becf2812f5bf2](https://app.notion.com/p/3f8c71b6018381908a7becf2812f5bf2); [live source snapshot](sources-g2/notion-live-g205.txt).
- Live status property: **In progress**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Compare actual memory latency, mapped logic cost and integration views; SRAM power/geometry/timing checked if used; no unsupported macro or clock assumption remains hidden.
- Required output: Synthesis results for critical structures and a physical experiment for the riskiest storage/control option.

**Current evidence**

- A/B/C full candidate-core critical-structure experiments at256B FF image: pre-route areas259742/265027/286154um². All synth flow exit0; B setup failures and pre-route hold issues remain.
- Only C has full routed result:418112um²,34.6% core;all3internal setup/hold corners closed,OpenROAD route DRC0 and final Magic DRC0.
- Source experiment is separate local repository and captured at work-repo source6293e0c. Three committed-source adapter replays are reported PASS; the old a32/test/run.log still records its earlier host13 failure.

**Dated milestones**

1. **2026-10-30 — Isolated FF image/fetch synthesis.** Official pinnedCMOS5L6x4/LibreLane:128B/256B FF writable image+R8fetch+adapter areas101398.4622/192704.3622um²;all1024/2048imagebits retained,noarrayreset. Slowpreplacementsetup+16.032889/−15.456334ns,hold−0.440382/−0.456194ns plus slew/capviolations. Exit0 not timing pass;SRAMviews inspected not integrated.
   Evidence type: `critical_structure_synthesis_not_routed_closure`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt); `evidence/G2/g201-connected-model-2026-10-30/search-report-support/physical/`.
2. **2026-10-30T12:45:40.049114+00:00 — Original physical cutoff incomplete.** FF256run stilldetailedrouting;about276143um² at postglobalroute incl5225timingrepairbuffers;694intermediateviolations not finalDRC. Clock20ns→49.9950005ns/uncertainty0.25→0.5ns isolatedexperiment only,IOmax5/min0ns/internal assumptions. No finalSTA/DRC/LVS/precheck orcandidateacceptance.
   Evidence type: `incomplete_physical_attempt`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt).
3. **2026-11-06 — Read-only later FF256 artifacts.** Existingroutechecker0DRC,area276349um²;postroute3cornerSTAsetup+33.2401ns/hold+0.1053ns,nolistedsetup/hold/cap/slewviolations.62magicdrcempty/no completedstate, no completedMagic/LVS/precheck/finalflow success. Not rerun; October cutoff not rewritten.
   Evidence type: `read_only_existing_partial_physical_evidence`. Sources: [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); `/home/dev/protocol-emulator-asic-g2-physical/record-fetch-20261030/ff256/runs/physical-01/`.
4. **2026-11-10 — Candidate-core adapters and native smokes.** Newseparate g205-candidates-20261110 fromworkrepocommit6293e0c,256BFFstore. NativeadapterPASSrecordedA3522tx2/B28037tx16/C8771tx16. HostTXaftersealhostillegal13fixedbyTXbeforeseal. Adapter isexperimentalbyte-serialloader,NOTG1framedCRC/safetyhost. Audit finds B labeledSPI0inreportbutretainedTBconfig/data correspondUARTTX; do nottransferthis asSPIproof.
   Evidence type: `critical_structure_native_smokes_with_label_discrepancy`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/input-manifest.json](sources-g2/g205-physical/input-manifest.json); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/b64/test/tb_b64.sv](sources-g2/g205-physical/b64/test/tb_b64.sv).
5. **2026-11-10 — All3 STAPrePNR synth experiments.** 8x4die1724.16×710.64um,49.995nsscreening/0.5nsuncertainty,LibreLane3.1.0.dev3ihp-sg13cmos5l;80/80stagesexit0each. AreaA259742/B265027/C286154um²;instances14289/13730/17781;0unmapped/latches/linterrors. B11slowsetupviolationsWNS−3.024ns;allpre-routeholdviolations retained,notclosure. Flowvectorpower2.926/3.507/3.302mWnotmeasuredsilicon.
   Evidence type: `synthesis_pre_route_not_full_candidate_closure`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/synthesis-comparison-staprePNR.csv](sources-g2/g205-physical/synthesis-comparison-staprePNR.csv).
6. **2026-11-10 — C128 OpenROAD routed result.** FullPnRriskiestC:DRC14→2→0;26958cells418112um²/34.6%core;870083umwire;setupslow/typ/fast+15.58/+26.43/+32.66ns,hold+0.990/+0.399/+0.097ns,0setup/hold/cap/slew violations.0PDN/antenna,86mVworstIR.6682holdbuffers within8719timingrepairbuffers. A/B fullPnR notrun.
   Evidence type: `routed_internal_timing_and_route_checker`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/c128/runs/physical-01/55-openroad-stapostpnr/summary.rpt](sources-g2/g205-physical/c128/runs/physical-01/55-openroad-stapostpnr/summary.rpt).
7. **2026-11-10 — C128 final Magic step closes.** 62magicdrccompletesexit0,NoerrorsfoundCOUNT0;finalviews generated. Distinctfrom earlier record-fetch runthatneverestablishedMagicclosure. NoLVS/precheck/production/silicon proof inferred.
   Evidence type: `completed_routed_magic_drc`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/c128/runs/physical-01/62-magic-drc/reports/drc.magic.rpt](sources-g2/g205-physical/c128/runs/physical-01/62-magic-drc/reports/drc.magic.rpt).
8. **2026-11-10 — Experiment versioned and3committed-source replays.** Initiallocalphysicalexperimentcommit494ed1e115files/~1.2M;no remote. ReplayA3522tx2/B28037tx16/C8771tx16allrecordedPASS;priorfailurea32/test/run.logretained (done0reason13),not relabeled. G2.05metric/reportmanifests preserved;sectionrenumber521dc01reportMagic6notoldreference8.
   Evidence type: `historical_version_control_and_replays`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt); [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/a32/test/run.log](sources-g2/g205-physical/a32/test/run.log); [sources-g2/git-log-g205-physical-readonly.txt](sources-g2/git-log-g205-physical-readonly.txt).
   Existing commits: `494ed1ebbda233a8bb0f01bfbac6a02a53049d12`, `9e7eded701d03adffc4f78c3c1d3ae1ca5a402d6`, `3d25758faac02e36a702d58d058882936a7a895e`, `521dc01be0507851bdd48acbcc34fe42b82c19a9`, `03658dc27ecf1e20660815857f65e330522abfe9`.
9. **2026-11-10 ~15:55Z (Notion note) — Owner gate accepts evidenced critical structures.** 8x4officialrule geometry accepted;info.yaml6x4→8x4ownerapproved. Physicalrepo retainedlocal-onlyuntilremoteURL. Criticalcandidateexperimentnot integratedfuturechipclosure;noSRAMorpad/siliconclaim.
   Evidence type: `owner_gate_acceptance`. Sources: [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/adr/ADR-003.md](sources-g2/local-repo/docs/adr/ADR-003.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- Experiments use byte-serial loader adapter, not complete G1 framed/CRC/safety host or final chip top. Synthesis, route checker, final Magic, LVS, precheck and silicon are distinct: no unstated LVS/precheck/silicon proof here.
- A/B not full routed. Old FF256 isolated structure ended with no established final Magic closure; C candidate run is a new experiment and does not rewrite that history.
- 49.995ns/0.5ns uncertainty/5ns IO max are screening assumptions, not exact20MHz or pad closure. No SRAM chosen/integrated. Flow-estimated vectorless power is not measured silicon.
- Report labels B smoke SPI0, but retained tb_b64.sv sends16TX bytes with CNT_RX0 and60000tick timeout and result28037 matches B UART TX; classify as protocol-label inconsistency, not a new SPI pass.

**Artifacts**

- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md](sources-g2/g205-physical/report-synthesis.md)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/input-manifest.json](sources-g2/g205-physical/input-manifest.json)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/synthesis-comparison-staprePNR.csv](sources-g2/g205-physical/synthesis-comparison-staprePNR.csv)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/artifact-hashes-synthesis.json](sources-g2/g205-physical/artifact-hashes-synthesis.json)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/b64/test/tb_b64.sv](sources-g2/g205-physical/b64/test/tb_b64.sv)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/a32/test/run.log](sources-g2/g205-physical/a32/test/run.log)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/c128/runs/physical-01/55-openroad-stapostpnr/summary.rpt](sources-g2/g205-physical/c128/runs/physical-01/55-openroad-stapostpnr/summary.rpt)
- [/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110/c128/runs/physical-01/62-magic-drc/reports/drc.magic.rpt](sources-g2/g205-physical/c128/runs/physical-01/62-magic-drc/reports/drc.magic.rpt)
- [docs/adr/ADR-003.md](sources-g2/local-repo/docs/adr/ADR-003.md)

**Next / blocked**

- Physical experiment repository remains local-only pending owner remote URL, per acceptance runbook. Preserve owner-controlled push boundary; later integrated physical evidence is outside G2. Live In progress status is stale.

**Detailed source steps:** work-log journal indices 3, 58, 59, 62, 63, 64, 87, 88. Verbatim text is in the JSON and full work-log snapshot.

### G2.06 — Compare total cost and select provisional architecture

- Notion: [3f8c71b6018381e3889fd0ccdb663d23](https://app.notion.com/p/3f8c71b6018381e3889fd0ccdb663d23); [live source snapshot](sources-g2/notion-live-g206.txt).
- Live status property: **In progress**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Selected candidate has demonstrated baseline mappings and feasible critical structures; rejected alternatives and pad-dependent assumptions are recorded; minimum claim is limited to stated evidence.
- Required output: Candidate comparison, provisional clock/memory selection and draft architecture decision record.

**Current evidence**

- Comparison and clock/memory selection delivered with five cost axes. C selected for all six named modeled fixtures plus extended I2C and routed critical structure; A SPI rate failure/B UART RX and setup risk retained.
- Accepted ADR001 selects C128; ADR002 records baseline protocol cases; ADR003 records256B FF image,16B/16B buffers,20MHz nominal screening and8x4tile configuration.
- Prior cost erratum explicitly corrects C pre-route area premium versus B from+2% to+8.0%.

**Dated milestones**

1. **2026-10-30 — Bounded search comparison no winner.** AanalyticSPI/CanalyticFast-I2C+stateconflicts;Bbestboundedexecutablecontinuationbut262optimizedexecutionbits>256guardrail. Wholehost/conditioning/reset/physicalcostunknownsnotzero;reportdeliveredwithoutsolvingoriginalgate.
   Evidence type: `historical_qualified_comparison`. Sources: [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [sources-g2/notion-live-g206.txt](sources-g2/notion-live-g206.txt).
2. **2026-11-06–09 (source date labels) — Progress reconciliation still partial.** G2.01finitecompletionnotcandidatecomparisoncompletion; laterfullmapping/whole-systemcost/selectionremain. Noautomaticwinnerfromstoragecountsorsemanticscheckers.
   Evidence type: `partial_progress`. Sources: [sources-g2/notion-live-g206.txt](sources-g2/notion-live-g206.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g201-completion-2026-11-09/completion-report.md](sources-g2/local-repo/evidence/G2/g201-completion-2026-11-09/completion-report.md).
3. **2026-11-10 — Measured common-workload comparison delivered.** Sixnamedmappingfixtures at20MHz16B256Bimage16Bbuffers4protocolpins;fivecostaxeslogic/timing/capability/risk/power. A6mappedcasesbutSPIconstraintFAIL714286;B5/6UART_RXopen;C6/6namedcases+extendedI2C. C onlyfullPnR418112um²34.6%core;A/Bsynthonly. NoSPI1/2multibyteprooforpad-speedclaim.
   Evidence type: `evidence_comparison_not_new_tests`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md); [evidence/G2/g206-comparison-2026-11-10/clock-memory-selection.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/clock-memory-selection.md); [sources-g2/notion-live-g206.txt](sources-g2/notion-live-g206.txt).
   Existing commits: `4272f9df95e1b28847fa9910956b16a5ff7834af`.
4. **2026-11-10 — Provisional C128 choice and rejected alternatives.** C128selected20MHzscreen49.995ns,256BFFimage16B/16BFFbuffers,noSRAM. A rejectedSPIbelowrate/noextendedprobe/nofullPnR;BrejectedUART_RX/slowsetup/nofullPnR,retainedfallbacks. ADR001draftandexplicitREQ020no pad/siliconspeeds.
   Evidence type: `provisional_agent_selection`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g206.txt](sources-g2/notion-live-g206.txt); [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md); [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md).
5. **2026-11-10 — Area premium erratum and source audit.** Cpre-routeareavsBwaswrong+2%;correct+8.0%for286154vs265027. Powerprecise2.926/3.507/3.302mW;required9fieldADRformat;manifestrefreshanderratumsectionnumberfix. No conclusionchange,no newphysicalrun.
   Evidence type: `documentary_correction`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g206.txt](sources-g2/notion-live-g206.txt); [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md).
   Existing commits: `57690a88adb8e8169daccf06065c321cf64b6a6b`, `03658dc27ecf1e20660815857f65e330522abfe9`.
6. **2026-11-10 ~15:55Z (Notion note) — Owner accepts provisional baseline and ADRs.** Stageacceptanceisownerdecision,separatefromagentselection/review. ADR001/002/003Acceptedlocally;NotionpropertysyncstillownerUIaction. Doesnotcorrectsourcecomparisonminorerrorsoraddmissingtests.
   Evidence type: `owner_gate_acceptance`. Sources: [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- Comparison is documentary synthesis of existing tests/structures, not an additional independent verification suite.
- Its six named cases are not all SPI modes, standard UART/electrical qualification or pad-rate proof. Historical UART RX A120B conflicts with current104B program; no source rewritten.
- Whole-system future host/conditioning/reset/clock/pad cost cannot be silently set zero. No SRAM result inferred when FF storage selected.

**Artifacts**

- [evidence/G2/g206-comparison-2026-11-10/comparison.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/comparison.md)
- [evidence/G2/g206-comparison-2026-11-10/clock-memory-selection.md](sources-g2/local-repo/evidence/G2/g206-comparison-2026-11-10/clock-memory-selection.md)
- [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md)
- [docs/adr/ADR-002.md](sources-g2/local-repo/docs/adr/ADR-002.md)
- [docs/adr/ADR-003.md](sources-g2/local-repo/docs/adr/ADR-003.md)

**Next / blocked**

- Owner decision complete for G2. Later stages must validate integrated design and required modes/electrical constraints separately. Sync stale live In progress status administratively; no re-selection performed here.

**Detailed source steps:** work-log journal indices 60, 65, 73, 79, 88. Verbatim text is in the JSON and full work-log snapshot.

### G2.07 — Review and baseline the architecture

- Notion: [3f8c71b6018381958356e710552341ba](https://app.notion.com/p/3f8c71b6018381958356e710552341ba); [live source snapshot](sources-g2/notion-live-g207.txt).
- Live status property: **Blocked**. Historical disposition: Historical output/finite scope delivered and included in 2026-11-10 owner-accepted G2 gate; not new engineering acceptance.
- Acceptance: Reviewer or self-review limitation recorded; selected architecture and memory/clock assumptions explicit; blockers resolved or gate remains blocked.
- Required output: G2 review record, architecture specification and versioned operation/configuration contract.

**Current evidence**

- G2 review record, architecture spec and operation/config contract v1.0-draft baseline exist with source/hash manifests. Explicit dev-agent self-review limitation.
- Seven spec corrections and later source/manifest/section-number precision fixes documented; change record and acceptance runbook trace gate decisions.
- Owner gate acceptance recorded2026-11-10 in work log, live stage content and7c7e199. ADR001/002/003 now Accepted;info.yaml6x4→8x4 and approved historical push recorded; G3 unblocked.

**Dated milestones**

1. **2026-10-30–11-09 (source date labels) — Review remained blocked.** Octboundedsearchdeliveredbutnoarchitectureselected;Nov6partialtrackingandNov9finiteG2.01Done leavefullmapping/implementation/comparisondependencies. HistoricalBlockedwasvalidthen,notcurrentacceptance.
   Evidence type: `historical_blocked_state`. Sources: [sources-g2/notion-live-g207.txt](sources-g2/notion-live-g207.txt); [docs/g2-search-report-2026-10-30.md](sources-g2/local-repo/docs/g2-search-report-2026-10-30.md); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md).
2. **2026-11-10 — Self-review and draft baseline package.** Devagentexplicitself-reviewlimitationNOTindependenthumancertification. ProvisionalC12820MHz256BFF+16Bbuffers,noSRAM;architecture-specandoperation-configcontractv1.0-draft,index/hashmanifest. Issues:B_RX,Magicinflight,infoyaml6x4,slowBsetup,obsoletebranch,ADRs. Gateblockeduntilownerdecision.
   Evidence type: `agent_self_review_not_owner_acceptance`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g207.txt](sources-g2/notion-live-g207.txt); [docs/g2-architecture-review-2026-11-10.md](sources-g2/local-repo/docs/g2-architecture-review-2026-11-10.md); [docs/architecture-spec-v1.0-draft.md](sources-g2/local-repo/docs/architecture-spec-v1.0-draft.md); [docs/operation-config-contract-v1.0-draft.md](sources-g2/local-repo/docs/operation-config-contract-v1.0-draft.md); [evidence/G2/g207-baseline-2026-11-10/input-manifest.json](sources-g2/local-repo/evidence/G2/g207-baseline-2026-11-10/input-manifest.json).
   Existing commits: `4272f9df95e1b28847fa9910956b16a5ff7834af`.
3. **2026-11-10 — Magic addendum closes issue2.** C128MagicDRC0finalstepcomplete;reviewaddendumonly,no rewritinginitialinflightclaim. Remainingrejected-candidategapsandownerrecord/ADRdecisionsstayexplicit.
   Evidence type: `review_addendum_from_physical_artifact`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/g2-architecture-review-2026-11-10.md](sources-g2/local-repo/docs/g2-architecture-review-2026-11-10.md); [sources-g2/notion-live-g205.txt](sources-g2/notion-live-g205.txt).
4. **2026-11-10 — Architecture field-by-field audit7corrections.** PHASErepeat/tailbitpositions,WAITstableticks,conditiontable,minimumreasoncodefaultmodel,LOOPALTtarget,kind3–15illegal,host21+Nformula. Contractreasonlinealigned,manifestsrehashed;thesearespecfixesnotnewRTL/testpasses.
   Evidence type: `documentary_source_crosscheck`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [sources-g2/notion-live-g207.txt](sources-g2/notion-live-g207.txt); [docs/architecture-spec-v1.0-draft.md](sources-g2/local-repo/docs/architecture-spec-v1.0-draft.md).
   Existing commits: `2d12f7795b8411afc8d99648005ef039cd418beb`.
5. **2026-11-10 — Gate brief and record-completeness audit.** Briefmaps3exitcriteria/5outputs/evidence/ownerdecisions. Change-recordG2gapfilled;reviewevidencedircount10→9and6293e0cRTLprovenanceclarified;staleG206/G207manifesthashesfixed. RunbookD1–D4+owner-onlyNotionstates/pushpreconditionsandADR002/003draftsready;G3pre-gateplansnotG2testevidence.
   Evidence type: `gate_package_documentation`. Sources: [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/g2-gate-decision-brief.md](sources-g2/local-repo/docs/g2-gate-decision-brief.md); [docs/g2-acceptance-runbook-v0.1-draft.md](sources-g2/local-repo/docs/g2-acceptance-runbook-v0.1-draft.md); [docs/change-record.md](sources-g2/local-repo/docs/change-record.md).
   Existing commits: `b8b6c00dcaf929393cc2d30879c9e90a07be702c`, `03658dc27ecf1e20660815857f65e330522abfe9`.
6. **2026-11-10 ~15:55Z (Notion note) — Owner gate ACCEPTED; runbook executed.** Owneraccepts4items inclgate/ADR001002003/recorditems/WPsyncanddriveG7. ADRsAccepted,infoyaml8x4,cmos5lbranchdeleted,owner-approvedfastforwardpush6293e0c..7c7e199. G205local-onlypendingremote. G3unblocked. Stagecontentacceptanceandsourcecommitexist;StateBlocked/.02–.06Inprogress/.07Blockedpropertiesremainstale,donotrevokegate.
   Evidence type: `owner_gate_acceptance`. Sources: [sources-g2/notion-live-g2.txt](sources-g2/notion-live-g2.txt); [docs/work-log.md](sources-g2/local-repo/docs/work-log.md); [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md); [docs/adr/ADR-002.md](sources-g2/local-repo/docs/adr/ADR-002.md); [docs/adr/ADR-003.md](sources-g2/local-repo/docs/adr/ADR-003.md).
   Existing commits: `7c7e1993f3110683ea5c5186261945334c9e4e95`.

**Limits**

- Owner gate acceptance is distinct from self-review and engineering results. This audit does not grant new engineering acceptance, rewrite draft specifications, or waive rejected-candidate gaps.
- Live stage State Blocked and G2.07 Blocked conflict with dated acceptance content; live G2.02–.06 In progress are stale properties. Owner-facing D4 sync remained a UI action.
- Notion note approximates acceptance~15:55Z while gate commit is15:40:50Z. No exact owner decision timestamp inferred; both recorded sources retained.
- Older top/paths/backup identifiers are provenance, not evidence that future integrated design is unchanged or that owner source repository was edited during this audit.

**Artifacts**

- [docs/g2-architecture-review-2026-11-10.md](sources-g2/local-repo/docs/g2-architecture-review-2026-11-10.md)
- [docs/architecture-spec-v1.0-draft.md](sources-g2/local-repo/docs/architecture-spec-v1.0-draft.md)
- [docs/operation-config-contract-v1.0-draft.md](sources-g2/local-repo/docs/operation-config-contract-v1.0-draft.md)
- [docs/g2-gate-decision-brief.md](sources-g2/local-repo/docs/g2-gate-decision-brief.md)
- [docs/g2-acceptance-runbook-v0.1-draft.md](sources-g2/local-repo/docs/g2-acceptance-runbook-v0.1-draft.md)
- [docs/change-record.md](sources-g2/local-repo/docs/change-record.md)
- [evidence/G2/g207-baseline-2026-11-10/input-manifest.json](sources-g2/local-repo/evidence/G2/g207-baseline-2026-11-10/input-manifest.json)
- [docs/adr/ADR-001.md](sources-g2/local-repo/docs/adr/ADR-001.md)
- [docs/adr/ADR-002.md](sources-g2/local-repo/docs/adr/ADR-002.md)
- [docs/adr/ADR-003.md](sources-g2/local-repo/docs/adr/ADR-003.md)

**Next / blocked**

- Dated owner gate decision stands in sources; no G2 restart or re-acceptance requested. Parent may publish this append-only history; owner controls original Notion property edits and physical repo remote. Later G3/G4 history covers later engineering acceptance.

**Detailed source steps:** work-log journal indices 61, 65, 66, 67, 68, 73, 75, 79, 81, 82, 85, 86, 87, 88. Verbatim text is in the JSON and full work-log snapshot.

## Existing commit evidence

These are existing source commits read from git history. No audit commit was created. A commit records publication/versioning; it is not by itself test or owner-decision proof.

| Key | Existing recorded commit / date / subject | Repository |
|---|---|---|
| g201_start | `c70c2a13521b76e66ff77bf9e6772ffb92f8a738 2026-10-18T23:36:59+07:00 Record independent workflow boundary and archive separation` | `/home/dev/protocol-emulator-asic-qwen` |
| backup | `0c45c6015b7e0634b7a110013e65be27e0987101 2026-11-06T20:06:26+07:00 Preserve independent candidate work and qualified evidence for private backup` | `/home/dev/protocol-emulator-asic-qwen` |
| g201_done | `ef94bf04e7a54ae1e3355cc56b0bdf94c098e230 2026-11-09T11:05:18+07:00 Record G2.01 completion and synchronized project progress [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| g201_pushed | `6293e0c62d765cb3e23dec10a1d1c9627d6ad3be 2026-11-09T11:06:36+07:00 Record verified private progress publication [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| g202_207 | `4272f9df95e1b28847fa9910956b16a5ff7834af 2026-11-10T17:13:38+07:00 Record G2.02-G2.07 evidence and v1.0-draft architecture baseline [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| replay1 | `9e7eded701d03adffc4f78c3c1d3ae1ca5a402d6 2026-11-10T17:21:39+07:00 Record G2.05 version control and committed-state replay PASS [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| replay3 | `3d25758faac02e36a702d58d058882936a7a895e 2026-11-10T17:23:12+07:00 Record G2.05 3/3 committed-state replays PASS [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| cost_erratum | `57690a88adb8e8169daccf06065c321cf64b6a6b 2026-11-10T17:32:51+07:00 Restructure ADR-001 to D03 required record; correct G2.06 cost erratum (+8.0% vs B64) [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| spec_corrections | `2d12f7795b8411afc8d99648005ef039cd418beb 2026-11-10T17:52:07+07:00 Verify architecture spec against RTL; correct PHASE header, condition table, fault model, LOOP, kind, host cost [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| brief | `b8b6c00dcaf929393cc2d30879c9e90a07be702c 2026-11-10T18:07:34+07:00 Add G2 gate decision brief: exit criteria + stage outputs mapped to evidence, audit trail, owner decision list [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| manifests | `03658dc27ecf1e20660815857f65e330522abfe9 2026-11-10T19:44:57+07:00 Gate-brief line-by-line audit: fix erratum/report section numbering; restructure + re-hash G2.06 manifest; re-hash stale G2.07 entries [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| gate | `7c7e1993f3110683ea5c5186261945334c9e4e95 2026-11-10T22:40:50+07:00 G2 gate accepted by owner: ADR-001/002/003 accepted, info.yaml tiles 8x4, cmos5l branch deleted, acceptance recorded [skip ci]` | `/home/dev/protocol-emulator-asic-qwen` |
| physical | `494ed1ebbda233a8bb0f01bfbac6a02a53049d12 2026-11-10T17:20:14+07:00 Record G2.05 candidate-core synthesis experiment (a32/b64/c128) [skip ci]` | `/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110` |
| physical_section | `521dc01be0507851bdd48acbcc34fe42b82c19a9 2026-11-10T19:42:36+07:00 Renumber Magic-DRC section 8->6 (section-numbering gap; no content or figure changes) [skip ci]` | `/home/dev/protocol-emulator-asic-g2-physical/g205-candidates-20261110` |

## Detailed work-log navigation

The JSON retains every source entry below verbatim, including preparation-only grants, HOLD/STOP, failed attempts, source-only review and later acceptance. This avoids treating preparation as actual execution. Index order is source-file order; backfilled entries are not a fabricated execution order.

| Index | Original source heading | Related WP(s) |
|---|---|---|
| 2 | 2026-11-04 — Last A/C execution and qualified publication (backfilled summary) | G2.01 |
| 3 | 2026-11-06 — Later tracking and existing-artifact review (backfilled summary) | G2.01, G2.05 |
| 4 | 2026-11-06T12:52:30.300827+00:00 — Local context and tracking setup — complete | G2.01 |
| 5 | 2026-11-06T13:02:21.831962+00:00 — Notion recheck and private GitHub upload — in progress | G2.01 |
| 6 | 2026-11-06T13:04:52.953319+00:00 — Implementation versus G2 tracking — complete | G2.01 |
| 7 | 2026-11-06T13:07:31.563161+00:00 — Private upload verified | G2.01 |
| 8 | 2026-11-07T14:21:02.549007+00:00 — Owner-approved G2.01 completion — in flight | G2.01 |
| 9 | 2026-11-07T14:50:34.991674+00:00 — G2.01 completion source-review checkpoint | G2.01 |
| 10 | 2026-11-07T15:02:35.162491+00:00 — G2.01 synthetic tests, stop on fixture failure | G2.01 |
| 11 | 2026-11-07T15:23:09.365401+00:00 — G2.01 new synthetic authority awaiting audit; native held | G2.01 |
| 12 | 2026-11-07T15:41:28.254818+00:00 — G2.01 new synthetic sequence passed, native still held | G2.01 |
| 13 | 2026-11-08T12:00:27.630625+00:00 — Independent synthetic outcome review; process qualification retained | G2.01 |
| 14 | 2026-11-08T12:05:23.470827+00:00 — Coverage metadata correction and completion navigation | G2.01 |
| 15 | 2026-11-08T12:06:57.748481+00:00 — ChipSim v4 freeze and grant-template wording qualification | G2.01 |
| 16 | 2026-11-08T12:13:34.658158+00:00 — final watchdog source freeze and documentary mismatch retained | G2.01 |
| 17 | 2026-11-08T12:18:30.157589+00:00 — final ordinary reviews, exact draft grants and requirements disposition | G2.01 |
| 18 | 2026-11-08T12:32:01.302845+00:00 — shared watchdog and ChipSim full source reviews; all execution still held | G2.01 |
| 19 | 2026-11-08T12:33:44.033524+00:00 — exact two-parent directory preparation only | G2.01 |
| 20 | 2026-11-08T12:41:36.006098+00:00 — exact grant/final-dispatch byte preparation in flight | G2.01 |
| 21 | 2026-11-08T12:42:55.796809+00:00 — actual40grantobjects issued unconsumed, launchheld | G2.01 |
| 22 | Independent first-failure diagnosis — 2026-11-08 15:05 UTC | G2.01 |
| 23 | Five approved deliverables — completion HOLD — 2026-11-08 15:09 UTC | G2.01 |
| 24 | New checker source preparation — 2026-11-08T16:25:53.614410+00:00 | G2.01 |
| 25 | Synthetic-test execution plan preparation — 2026-11-08T17:00:53.764764+00:00 | G2.01 |
| 26 | Synthetic plan preparation/review FINISHED — HOLD — 2026-11-08T17:30:18.500790+00:00 | G2.01 |
| 27 | Corrected synthetic-plan preparation/review IN PROGRESS — 2026-11-08T17:43:11.269060+00:00 | G2.01 |
| 28 | Single synthetic run CONDITIONALLY APPROVED — 2026-11-08T17:55:06.048918+00:00 | G2.01 |
| 29 | 2026-11-08T18:06:26Z — Local candidate-progress reconciliation — started | G2.01 |
| 30 | 2026-11-08T18:07:45Z — Final owner stop backfilled; candidate-progress sync | G2.01 |
| 31 | 2026-11-09T01:52:14.909292+00:00 — Owner resumes G2.01 completion — started | G2.01 |
| 32 | 2026-11-09T01:54:07.081538+00:00 — Reviewed four-case checker validation — passed | G2.01 |
| 33 | A32 finite native coverage completed — 2026-11-09T02:09:35.027713+00:00 | G2.01 |
| 34 | C128 finite native coverage completed — 2026-11-09T02:21:37.820360+00:00 | G2.01 |
| 35 | 2026-11-09T02:32:39.093154+00:00 — Linked ChipSim witness passed; actual2M native assertions complete | G2.01 |
| 36 | 2026-11-09T02:45:26.462350+00:00 — G2.01 final evidence review active | G2.01 |
| 37 | 2026-11-09T02:52:08.666803+00:00 — G2.01 finite completion reviewed and published | G2.01 |
| 38 | 2026-11-09T03:51:59.390512+00:00 — Fresh local/Notion progress sync active | G2.01 |
| 39 | 2026-11-09T03:55:27.329238+00:00 — Local/Notion progress reconciliation complete | G2.01 |
| 40 | 2026-11-09T04:02:47.918153+00:00 — GitHub progress publication active | G2.01 |
| 41 | 2026-11-09T04:05:18.617749+00:00 — Private publication preflight passed | G2.01 |
| 42 | 2026-11-09T04:06:36.604091+00:00 — Progress commit pushed and private publication verified | G2.01 |
| 43 | 2026-11-09T07:31:05.441+00:00 — G2.02 UART TX mapping verified (modeled + simulated, candidate A) | G2.02 |
| 44 | 2026-11-09T08:15:04.350+00:00 — G2.02 UART RX mapping verified (modeled + simulated, candidate A) | G2.02 |
| 45 | 2026-11-09T08:37:33.642+00:00 — G2.02 UART RX rebased to contract pin (uio1) + stop-check limitation found | G2.02 |
| 46 | 2026-11-09T10:49:08.000+00:00 — G2.02 SPI mapping: mode 0 + mode 3 full-duplex verified at candidate A's maximum rate; 1 MHz baseline unreachable | G2.02 |
| 47 | 2026-11-09 — G2.02 I2C mapping: standard 100 kHz + fast 400 kHz verified, baseline rates met | G2.02 |
| 48 | 2026-11-09 — G2.02 outputs complete: memory counts + critical-path cycle analysis; card ready for completion review | G2.02 |
| 49 | G2.03 candidate-B (B64) baseline mapping started (2026-11-09) | G2.03 |
| 50 | G2.03 I2C 100/400 kHz completed (2026-11-09) | G2.03 |
| 51 | G2.03 SPI mode 3 verified + UART RX in progress (2026-11-09) | G2.03 |
| 52 | G2.04 candidate C (C128) started (2026-11-09) | G2.04 |
| 53 | G2.04 C128 UART TX 115200 verified (2026-11-09) | G2.04 |
| 54 | 2026-11-10 — G2.04 C128 UART RX 115200: PASS (native + chipsim + checker) | G2.04 |
| 55 | 2026-11-10 — G2.04 C128 SPI mode 0 @ 1 MHz full-duplex: PASS (native + chipsim + checker) | G2.04 |
| 56 | 2026-11-10 — G2.04 C128 SPI mode 3 @ 1 MHz full-duplex: PASS (native + chipsim + checker) | G2.04 |
| 57 | 2026-11-10 — G2.04 C128 I2C master 100/400 kHz: PASS (native + chipsim + checker) | G2.04 |
| 58 | 2026-11-10 — G2.05 candidate-core synthesis: adapters verified, all 3 candidates synthesized (8x4) | G2.05 |
| 59 | 2026-11-10 — G2.05 C128 full PnR completed (OpenROAD stages): zero DRC, clean post-route STA | G2.05 |
| 60 | 2026-11-10 — G2.06 candidate comparison + provisional architecture: C128 selected (draft) | G2.06 |
| 61 | 2026-11-10 — G2.07 review record + architecture spec + operation/config contract (draft baseline) | G2.07 |
| 62 | 2026-11-10 — C128 full PnR closed: Magic DRC cross-check PASS (0 errors) | G2.05 |
| 63 | 2026-11-10 — G2.05 experiment versioned (REQ-025) + committed-state replay PASS | G2.05 |
| 64 | 2026-11-10 — G2.05 committed-state replay completed: 3/3 candidates PASS | G2.05 |
| 65 | 2026-11-10 — ADR-001 restructured to D03 required record + comparison cost erratum | G2.06, G2.07 |
| 66 | 2026-11-10 — Architecture spec verified line-by-line against RTL/assembler; 7 corrections | G2.07 |
| 67 | 2026-11-10 — G2 gate decision brief (docs/g2-gate-decision-brief.md) | G2.07 |
| 68 | 2026-11-10 — REQ-025 gap closed: change record extended to the G2 period; review record precision fixes | G2.07 |
| 69 | 2026-11-10 — G3.01 operation test matrix drafted (v0.1); spec WAIT/fault refinements | Stage documentation / adjacent preparation |
| 70 | 2026-11-10 — project-progress.md reconciled to current state (Notion WP status sync noted) | Stage documentation / adjacent preparation |
| 71 | 2026-11-10 — G3.02 reset analysis drafted (v0.1); 4 gaps vs the G1.06 reset contract identified | Stage documentation / adjacent preparation |
| 72 | 2026-11-10 — G3.03 host-protocol analysis drafted (v0.1); GAP-4 corrected in G3.02 analysis | Stage documentation / adjacent preparation |
| 73 | 2026-11-10 — G2 gate-brief line-by-line audit; section-numbering + manifest staleness defects found and fixed | G2.06, G2.07 |
| 74 | 2026-11-10 — G3.04 pin/timer/buffer/crossing analysis drafted (v0.1); GAP-5 (ena) identified | Stage documentation / adjacent preparation |
| 75 | 2026-11-10 — G2 acceptance runbook drafted (v0.1) | G2.07 |
| 76 | 2026-11-10 — G3.05 end-to-end test plan drafted (v0.1); runbook aligned with official G3 acceptance criteria | Stage documentation / adjacent preparation |
| 77 | 2026-11-10 — Dedicated Notion documentation page "local-protocol-asic" created (owner request) | Stage documentation / adjacent preparation |
| 78 | 2026-11-10 — RSK-012 (G2 gate-delay schedule risk) recorded in the Notion risk register | Stage documentation / adjacent preparation |
| 79 | 2026-11-10 — ADR-002 and ADR-003 drafted (D03 9-field format); runbook step added | G2.06, G2.07 |
| 80 | 2026-11-10 — G3.06/G3.07 pre-gate plans drafted; all 7 WPs now have prep docs | Stage documentation / adjacent preparation |
| 81 | 2026-11-10 — Validation pass over this session's new documents (clean, 2 runbook fixes) | G2.07 |
| 82 | 2026-11-10 — D3 push precondition verified (clean fast-forward) | G2.07 |
| 83 | 2026-11-10 — G3 stage page updated with the complete pre-gate prep record | Stage documentation / adjacent preparation |
| 84 | 2026-11-10 — G3.06/G3.07 WP pages given their pre-gate prep notes | Stage documentation / adjacent preparation |
| 85 | 2026-11-10 — D3 record items 1-2 pre-states verified (runbook fully determined) | G2.07 |
| 86 | 2026-11-10 — D4 WP status sync table completed in the runbook | G2.07 |
| 87 | 2026-11-10 — D3 item 4 (G2.05 repo push) pre-state verified | G2.05, G2.07 |
| 88 | 2026-11-10 — G2 gate ACCEPTED by owner; acceptance runbook executed | G2.05, G2.06, G2.07 |

## Final audit boundary

No new engineering test or acceptance is asserted. No historical failure, STOP, HOLD, candidate limitation, source identity or physical qualification was overwritten. Parent publication may append this report and source journal; original Notion property changes and repository pushes remain owner-controlled.

## 2026-11-17T10:20:23+00:00 — Current tracking-scope clarification

The earlier remote-URL/pending-publication phrases above are historical source state, not a current blocker or requirement. Owner clarified that “repo” means **LOCAL repository**. Save reports/artifacts and local commits plus matching Notion entries; no remote/GitHub push is required, and no new authorization to publish remotely is implied. This correction does not revise the historical G2 engineering decision or its sources.
