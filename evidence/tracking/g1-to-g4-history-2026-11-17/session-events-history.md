# Parent-session refinement and compaction history

## Scope and provenance

- Session: `01a1be9e-3365-7110-88b3-f11dee226227`.
- Fixed source snapshot: `/home/dev/.prime/agent/sessions/01a1be9e-3365-7110-88b3-f11dee226227.jsonl`, lines 1–11,350 (30,982,626 bytes).
- Observed UTC range: 2026-11-09T04:43:21.317Z through 2026-11-17T10:12:59.607Z.
- Source-prefix SHA-256: `e96ef73ef316dfd0729e58932cc50a5231545c37a3102680a5cdba509b35e291`.
- Tail refreshed before publication to include the reporting-audit compaction at L11339. Source is live. Later appends are outside this audit. Per-record hashes below exclude the line terminator.
- Source inspection was read-only. Only this report and `session-events.json` were written. No git, Notion writes, harness edits, or new refinement/compaction was performed.
- Export contains concise event summaries and metadata, not raw transcript, hidden reasoning, full compaction summaries, full memory contents, credentials, or private user data.

## Counts

- **30 completed refinements**, with **55 applied edits**: 29 outcome/notice pairs plus one applied notice-only completion.
- **41 completed compactions** (saved replacement summaries).
- **2 failed compaction outcomes**, separate from successes.
- **1 explicit refinement request** and **2 /compact requests**, separate from outcomes.
- **76 normalized events** total. The 59 refinement outcome/notice source records do not represent 59 separate refinements.
- All 30 refinement IDs match the exposed local refinement history. Its 122 other records are out-of-scope attribution, not missing session events.

## Limits and interpretation

- Only the supplied parent-session prefix and its exact matching local refinement IDs are covered. This is not a claim that prior sessions, child sessions, or earlier G1 history are complete.
- Timestamps below are source-provided UTC. No time was inferred from an event ID. An unavailable value would be `unknown`.
- A request or scheduling acknowledgement does not establish an applied change. Requests and failures have their own section.
- Compaction context may include stale or provisional progress. A saved summary is not a fresh test result, an RTL change, a gate approval, or proof that a pending action completed.
- Direct manual harness memory CRUD is outside completed-refinement counts. The parent records current-turn manual memory changes separately in `docs/session-events.md`.
- The audit worker did not publish to Notion. The parent can publish these redacted summaries.

## Completed harness refinements

Paired notices/outcomes are one event by `refinementId`. Changes list only applied edit metadata; no memory bodies are copied.

### Refinement 01 — 2026-11-09T11:26:40.280Z

- ID: `refine_20261109112325428`. Scope: local. Initiator: auto.
- Change summary: Created local memories for the G2.02 multi-byte UART TX blocker and the verified A32 row/WAIT timing model with I2C scheduling context.
- Applied edits (2):
  - create memory `g202-uart-tx-16byte-blocker` — G2.02 UART TX 16-byte blocked: 8000-cycle guard too short; tx_response_data stuck at 0
  - create memory `g202-a32-wait-timing-model` — A32 row/WAIT timing model verified (row=7 ticks; WAIT N>0=7+N; N=0 indefinite) + I2C 100 kHz schedule
- Session source: L988 (`f858336b`, refinement_outcome); SHA-256 `38c7b39be3181e1b15bff57558aafa8c59fb7ef44f2908394d990bc92f4ac4cf`.
- Session source: L989 (`302a2ba5`, refinement_notice); SHA-256 `52830471bec7f53e0c6e31e6c7de8256bc2fa8a25795b56227a259cf3265922f`.
- Matching local history: `/refinements/122`, lines 2271–2281 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-09T11:26:40.273Z; span SHA-256 `edd4aca365a3eba178a8e130320e7783c8c10b702cfd2deb1bc339cb21032c6f`.

### Refinement 02 — 2026-11-09T20:58:27.973Z

- ID: `refine_20261109205657657`. Scope: local. Initiator: auto.
- Change summary: Created local memories for G2.03 B64 protocol-mapping status/UART RX resynchronization and G2.04 C128 architecture entry points.
- Applied edits (2):
  - create memory `g203-b64-mapping-status-session-state` — G2.03 B64 mapping statuses and UART RX in-progress blocker (protocol-emulator-asic, v1)
  - create memory `g204-candidate-c-c128-context-session-state` — G2.04 candidate-C C128 architecture and entry points (protocol-emulator-asic, v1)
- Session source: L1574 (`76ac15c5`, refinement_outcome); SHA-256 `ac821a37dfc64addafd73b7c0f718ffffc1e5775b3d281b1ee25d5487862b33e`.
- Session source: L1575 (`ad56bfef`, refinement_notice); SHA-256 `fece70fa2fbc562eaa1275f3d1861140836996cecd30f5f75a2e99d66ca3efcb`.
- Matching local history: `/refinements/123`, lines 2282–2292 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-09T20:58:27.967Z; span SHA-256 `2061aa99bf3b5eec80da126d53efc3ba7f0f1fd2f6e05555603c38ef70f217af`.

### Refinement 03 — 2026-11-09T22:14:16.640Z

- ID: `refine_20261109221037049`. Scope: local. Initiator: auto.
- Change summary: Updated C128 context with the resolved 16-byte UART TX state and MSB-first/stop-literal lessons.
- Applied edits (1):
  - update memory `g204-candidate-c-c128-context-session-state` — G2.04 candidate-C C128 UART TX resolved: stop literal 0x80 and MSB-first peer
- Session source: L1721 (`6434dafa`, refinement_outcome); SHA-256 `39e0d3d83b0c38ea2dc918045427a3c9ab62f54ef3ea67e735fa5113fc3f0ef0`.
- Session source: L1722 (`acc400f5`, refinement_notice); SHA-256 `586dd6848f727fc4b8ed55644e5c5999097ace7406d0cedf0de2d954335ad9ca`.
- Matching local history: `/refinements/124`, lines 2293–2302 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-09T22:14:16.632Z; span SHA-256 `2e4690606ba0be5ad9e1f5336d15e3e3e2f3a2f9e5180bd35cc04890dc1f4b35`.

### Refinement 04 — 2026-11-09T23:13:41.640Z

- ID: `refine_20261109230946417`. Scope: local. Initiator: auto.
- Change summary: Created C128 UART RX context with corrected phase/timing details and the stale assembler-output blocker.
- Applied edits (1):
  - create memory `g204-c128-uart-rx-context-session-state` — G2.04 C128 UART RX: corrected N=155 single-PHASE program + PHASE even-pair / WAIT N / LIT_LOAD-legality lessons + assembler overwrite blocker
- Session source: L1918 (`3525e408`, refinement_outcome); SHA-256 `afd381de9b992c8bea6e67d598b3a283dba5c9038854aa7bf114b7db72ed1db2`.
- Session source: L1919 (`b681fd4f`, refinement_notice); SHA-256 `137bdda49a571eb58a67a28328ff3f7f27968d71e96a2ae7dd39826dce658689`.
- Matching local history: `/refinements/125`, lines 2303–2312 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-09T23:13:41.633Z; span SHA-256 `f2958085feed8f0afc822a98f0fe8edb5290daa2c3b8085ded478693a59ef61a`.

### Refinement 05 — 2026-11-10T00:24:13.159Z

- ID: `refine_20261110002106292`. Scope: local. Initiator: auto.
- Change summary: Created C128 SPI0 context covering the image-load correction, MISO mismatch and targeted diagnosis.
- Applied edits (1):
  - create memory `g204-c128-spi0-context` — G2.04 C128 SPI0 full-duplex context and current MISO/peer mismatch blocker
- Session source: L2176 (`848e77b0`, refinement_outcome); SHA-256 `b8422d78ebf5ce6157812146675b1ec280ec7189e110c1a22c9db1412c292f4a`.
- Session source: L2177 (`4b6b4f62`, refinement_notice); SHA-256 `b4c18c7ee176e382bf8230ebba9f685e7976b02e26e6c52bf1dd1e569ceb7d7b`.
- Matching local history: `/refinements/126`, lines 2313–2322 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T00:24:13.152Z; span SHA-256 `dcc17a74170009861d67f3b4b5225190f905cd1385d2e2256760040b3f0b1abf`.

### Refinement 06 — 2026-11-10T00:58:11.602Z

- ID: `refine_20261110005604922`. Scope: local. Initiator: auto.
- Change summary: Updated C128 SPI0 context with verified pin-command encoding and the remaining RX/peer-timing mismatch.
- Applied edits (1):
  - update memory `g204-c128-spi0-context` — G2.04 C128 SPI0 full-duplex context and current MISO/peer mismatch blocker
- Session source: L2213 (`e5bbadda`, refinement_outcome); SHA-256 `7365381958cb70ee80e918d397064cba3b330a1c572e69c00663176e8c7643de`.
- Session source: L2214 (`c97e19fe`, refinement_notice); SHA-256 `34f864196a49bb1e3019e1b611fca6e7ac343440b43eff303c2b1afa372f353a`.
- Matching local history: `/refinements/127`, lines 2323–2332 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T00:58:11.588Z; span SHA-256 `6108de1e9378ada9b6688ee5c2366fe0a469a287c950b090317853bbc4f277a9`.

### Refinement 07 — 2026-11-10T01:52:06.995Z

- ID: `refine_20261110014855683`. Scope: local. Initiator: auto.
- Change summary: Created C128 SPI3 context with passing native/checker results and pending supporting evidence/documentation.
- Applied edits (1):
  - create memory `g204-c128-spi3-context` — G2.04 C128 SPI mode 3 @1 MHz full-duplex: native and checker PASS; chipsim pending
- Session source: L2440 (`8785adbc`, refinement_outcome); SHA-256 `be5cbc2b8dc338904da5132b084d6aa7ac6e2d1eec0836116bc48a1c9fde2c7a`.
- Session source: L2441 (`05c50736`, refinement_notice); SHA-256 `c68280f6af80006513c34645c10fb1438d9fc511646b1f7506842ab61e470602`.
- Matching local history: `/refinements/128`, lines 2333–2342 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T01:52:06.988Z; span SHA-256 `15680c480ca8c3e45c80827c3688c38c904e597eb4f7941fd0872b8cc29d4853`.

### Refinement 08 — 2026-11-10T04:46:22.555Z

- ID: `refine_20261110044056001`. Scope: local. Initiator: auto.
- Change summary: Created C128 extended-I2C test context, including open-drain SDA hold and the repeated-START/STOP peer issue.
- Applied edits (1):
  - create memory `g204-c128-i2c-extended-tests-session-state` — G2.04 C128 I2C extended tests (RS/stretch/NACK) 15-row designs, open-drain SDA-hold insight, and i2c-rs STOP blocker (protocol-emulator-asic/g2.04/i2c-extended)
- Session source: L2753 (`05d92f35`, refinement_outcome); SHA-256 `838d7aadad083be6d5e7f599bb59ede6e37f05e5813b13eaae4e74a3423bc04f`.
- Session source: L2754 (`628aa739`, refinement_notice); SHA-256 `306a350e997d7ef751a8ed5e326d43e1ee3ac1cee68b990902fbf1a64d8f3fe7`.
- Matching local history: `/refinements/129`, lines 2343–2352 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T04:46:22.548Z; span SHA-256 `e3c357e843453eaac1ba6e9da83ef2810fa743efb9474d93c0cff643007d9a97`.

### Refinement 09 — 2026-11-10T07:30:36.574Z

- ID: `refine_20261110072531646`. Scope: local. Initiator: auto.
- Change summary: Created memories for the three-candidate synthesis launch failures and reusable Icarus VCD-parsing behavior.
- Applied edits (2):
  - create memory `g205-candidate-core-synthesis-session-state` — G2.05 candidate-core synthesis: A32/B64/C128 adapters PASS sim; LibreLane runs exit 2 (debug pending)
  - create memory `iverilog-vcd-parsing-quirks` — iverilog VCD parsing: ID-before-name, one-line $scope, cross-scope ID collisions
- Session source: L3309 (`0a0a4131`, refinement_outcome); SHA-256 `4a4843b032b2711adb0f7077e25c073ae08360ace298004807a80e266795eb04`.
- Session source: L3310 (`4b23557d`, refinement_notice); SHA-256 `e90ae9fc5b8b424bdbe4ba436c43891c0733eec9c6c77af64b86b80bf1f0a9ba`.
- Matching local history: `/refinements/130`, lines 2353–2363 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T07:30:36.567Z; span SHA-256 `27f5c2a8c323a54aa0be278b8a86e56ede15e3e61bf7de541d087a5b86cfda31`.

### Refinement 10 — 2026-11-10T10:07:39.715Z

- ID: `refine_20261110100333623`. Scope: local. Initiator: auto.
- Change summary: Corrected the G2.06 continuation pointer: G2.07 was complete, but owner G2 acceptance was still required before G3.
- Applied edits (1):
  - update memory `g2_06_comparison_provisional_selection_complete_c128_selected_20_mhz_256b_ff_sto` — G2.06 comparison + provisional selection COMPLETE: C128 selected, 20 MHz, 256B FF store (draft ADR-001); G2.07 done, G2 gate pending owner
- Session source: L3634 (`f48ad058`, refinement_outcome); SHA-256 `43e487e0e7ac8bdc4494ead892ed2e25b72ec6c2f064ab2204570370e0439e65`.
- Session source: L3635 (`e506d977`, refinement_notice); SHA-256 `052bed9a3137d7786e423b2d28d2aea27b6953679fcee9fddc718eb43115fb1c`.
- Matching local history: `/refinements/131`, lines 2364–2373 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T10:07:39.707Z; span SHA-256 `3d8c0b62b508f60cbac117ea68b7967e9e49e4a1b7fd65217836feb324b8d5f5`.

### Refinement 11 — 2026-11-10T11:12:04.934Z

- ID: `refine_20261110110833546`. Scope: local. Initiator: auto.
- Change summary: Updated G2.07 memory to avoid repeating completed verification/recording and to distinguish stale Notion reads from acceptance.
- Applied edits (1):
  - update memory `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g` — G2.07 baseline v1.0-draft DELIVERED + spec verified vs RTL (7 corrections) + all recording DONE; gate still BLOCKED (verify stale Notion reads)
- Session source: L3940 (`37b6c91f`, refinement_outcome); SHA-256 `21cd14f23b453b963544794698d81b61e868457cd25800c0b30a21fac5d4f2f4`.
- Session source: L3941 (`2e97659e`, refinement_notice); SHA-256 `a6475e4c0b2628805004622c5c1c35fa00adc25d259dd4fbf06500e1ee0df99b`.
- Matching local history: `/refinements/132`, lines 2374–2383 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T11:12:04.923Z; span SHA-256 `a1ace0cf8d1027e144b950aabdb1ece8af1ba9635dbcc0b3f375ea2ecf4e43a7`.

### Refinement 12 — 2026-11-10T12:25:01.165Z

- ID: `refine_20261110122208727`. Scope: local. Initiator: auto.
- Change summary: Updated G3 preparation memory with committed plans and corrected reset-path facts while retaining the G2 acceptance boundary.
- Applied edits (1):
  - update memory `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions` — G3 entry plan: pre-gate complete, G2 gate blocked, G3.01-G3.03 analysis state
- Session source: L4252 (`2f779081`, refinement_outcome); SHA-256 `d58e91e4f972f8bdec5f2a1eb79e64ad11ef4ab11cb81aab4589519f3d2e3236`.
- Session source: L4253 (`d16d1162`, refinement_notice); SHA-256 `35a8a72b218ee568d74d4641702711462fccc30dc235832852da6a905a49aeeb`.
- Matching local history: `/refinements/133`, lines 2384–2393 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T12:25:01.158Z; span SHA-256 `7cd493b09aead16383931920293a8dc76dd3e2a1d98c64cd7da45d4559f1e453`.

### Refinement 13 — 2026-11-10T13:24:31.173Z

- ID: `refine_20261110131725382`. Scope: local. Initiator: auto.
- Change summary: Created a resume card for completed G3 preparation/audits and the G2 acceptance runbook, with no premature G3 execution.
- Applied edits (1):
  - create memory `g3-prep-complete-audits-clean-gate-blocked-runbook-ready` — G3 pre-gate prep complete for all 7 WPs; audits clean; G2 acceptance runbook committed; G2 gate still Blocked (do not re-audit or start G3)
- Session source: L4487 (`f87f37ce`, refinement_outcome); SHA-256 `c611b1112d91014d5370cc1d5d02b90db98ec2d98e3f46f6fd454f8aa8d50a2e`.
- Session source: L4488 (`1c0282cf`, refinement_notice); SHA-256 `7df5579e38383369a77f827b4f0c086eaea0b6169bc3450542d0fe34f48a0afd`.
- Matching local history: `/refinements/134`, lines 2394–2403 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T13:24:31.166Z; span SHA-256 `866c534e751f0b3181fe2809e4d0cc1c5efc612afc3e22848785ad716e84310c`.

### Refinement 14 — 2026-11-10T15:14:51.207Z

- ID: `refine_20261110151319940`. Scope: local. Initiator: auto.
- Change summary: Updated the local waiting-policy prompt to suppress repetitive status messages and limit redundant gate rechecks.
- Applied edits (1):
  - update prompt `wait_silently_on_owner_decision` — Wait silently after the recorded owner decision request
- Session source: L5153 (`e28c90a0`, refinement_outcome); SHA-256 `ba275ca4b6a0378c67f37443c9e64727f43e8d3acdcd49939fc20de523348006`.
- Session source: L5154 (`69ffc64a`, refinement_notice); SHA-256 `c774ceb844ffdc71edfe8732136b5e570b0110cd73513adc039f91c1e6573da0`.
- Matching local history: `/refinements/135`, lines 2404–2413 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T15:14:51.201Z; span SHA-256 `75fab7996a34a60af664bcef50812f905f863d7ae44675017950b7eda6ac1ed7`.

### Refinement 15 — 2026-11-10T15:59:45.934Z

- ID: `refine_20261110155612038`. Scope: local. Initiator: auto.
- Change summary: Updated four memories and the waiting prompt to record G2 acceptance/G3 execution and retire obsolete gate-wait behavior.
- Applied edits (5):
  - update memory `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions` — G3 entry plan: G2 accepted, G3 executing; G3.01 delegated, G3.02-G3.07 and G4-G7 next
  - update memory `g2_06_comparison_provisional_selection_complete_c128_selected_20_mhz_256b_ff_sto` — G2.06 comparison COMPLETE: C128 selected and G2 gate accepted; G3.01 executing
  - update memory `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g` — G2.07 baseline DELIVERED and G2 gate ACCEPTED; no rework, G3.01 executing
  - update memory `g204-candidate-c-c128-context-session-state` — G2.04 candidate-C C128 session state: complete; G2 gate accepted, G3 front active
  - update prompt `wait_silently_on_owner_decision` — Retire G2 gate wait; proceed with G3-G7
- Session source: L6017 (`4cc8285b`, refinement_outcome); SHA-256 `45ddc9f5c76847813bf2e5cddeae35431e09164aababbfe3ade7570755cca376`.
- Session source: L6018 (`29a5727c`, refinement_notice); SHA-256 `59fdaf10f49a8a94b2c4e416b1959e458617cd5c35711b0f53aeeede7546d0d4`.
- Matching local history: `/refinements/136`, lines 2414–2427 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-10T15:59:45.925Z; span SHA-256 `34a9ba614e1dd1b2b73c090c801c1e9038e59bd3631a4a660201f37ab13eea4e`.

### Refinement 16 — 2026-11-11T07:55:42.764Z

- ID: `refine_20261111074652605`. Scope: local. Initiator: auto.
- Change summary: Recorded G3.01 F2 completion, verified PHASE/WAIT/limit semantics, worker anomalies and the updated F1/F3 continuation state.
- Applied edits (4):
  - create memory `g301-f2-flow-family-complete` — G3.01 F2 flow/timer family COMPLETE: all cases PASS incl. watchdog 2M and tevt-off65535 (corrected gate/WAIT/limit expectations recorded)
  - create memory `g301-c128-phase-wait-limit-rtl-semantics` — C128 runtime verified semantics: PHASE B/O per-entry reset, gate re-recognition, phase_missed vs gate_expired, limit/WAIT priority (matrix 0x12 claim is wrong)
  - create memory `g301-worker-f1-f3-anomalies-next-actions` — G3.01 workers: f1 'completed' with 0 artifacts (do F1 inline per parent decision); f3 errored with 63 case JSONs to run; verify artifacts before trusting worker status
  - update memory `g3-prep-complete-audits-clean-gate-blocked-runbook-ready` — G2 accepted; G3.01 in progress: F2 complete (all PASS), F1 inline, F3 pending; owner wants G7 completion
- Session source: L6152 (`42124df0`, refinement_outcome); SHA-256 `d125b116175e84d96e7d733a974426ed4642d0c45d3eaa950f70a67817e4a85c`.
- Session source: L6153 (`b1a910ae`, refinement_notice); SHA-256 `b2b7b953410f812e06fa9c5f6d6bfba285adc9d8dc09b7e643ae02ca2119ed57`.
- Matching local history: `/refinements/137`, lines 2428–2440 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-11T07:55:42.755Z; span SHA-256 `d0d501b18e15602e781d54b698598dd1c2ba9c0c1e8dafa3b06f9b188556a430`.

### Refinement 17 — 2026-11-12T06:50:44.087Z

- ID: `refine_20261112064654775`. Scope: local. Initiator: auto.
- Change summary: Updated the G3 continuation state with the qwen work repo, G3.01 close-out and active G3.02/G3.03/G3.04 workers.
- Applied edits (2):
  - update memory `g3-prep-complete-audits-clean-gate-blocked-runbook-ready` — G3.01 closed; G3.02/03/04 workers active in qwen repo
  - update memory `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions` — G3 plan: qwen repo active, G3.01 done, G3.02-04 parallel, then G3.05-07 and G4-G7
- Session source: L6554 (`794b93b8`, refinement_outcome); SHA-256 `eeb2af2f44a202c3de2ca1dbc56aaf50cfdf47e5e198690fc096c056bdd8268e`.
- Session source: L6555 (`cc4240fb`, refinement_notice); SHA-256 `1eefd952a7d83b062793ce6ac5d2bb7b6e1a70a504d68938230fa6857db812ce`.
- Matching local history: `/refinements/138`, lines 2441–2451 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-12T06:50:44.071Z; span SHA-256 `74338f2086fa9cf0baaae92bb77c26f1e379bd4756e934a98f168e032403ca94`.

### Refinement 18 — 2026-11-14T03:12:11.666Z

- ID: `refine_20261114025624889`. Scope: local. Initiator: auto.
- Change summary: Created memories for G3.04 closure, in-progress G3.03 nibble-host work and local evidence/worker-verification lessons.
- Applied edits (3):
  - create memory `g304-pin-timer-buffer-crossing-closed-f887baf` — G3.04 CLOSED 40/40: pin/timer/gate/buffer + crossing inventory (commit f887baf, 2026-11-14)
  - create memory `g303-nibble-host-rtl-b1b10-state-build2-wedged` — G3.03 state: nibble-host RTL B1-B10 applied; TB/goldens/cases/runs remaining; g303-build2 wedged, parent taking inline
  - create memory `g3-local-lessons-manifest-fstring-worker-verify` — G3 local lessons: manifest self-exclusion, f-string literal-brace escaping, verify worker artifacts before trusting status
- Session source: L6834 (`12c0e4ef-c89d-4a88-84c7-edb02efaa910`, refinement_outcome); SHA-256 `02fd09dc7065c63e2046f4f16d0074decd01f2a030ff1d6ff0caa68242edd199`.
- Session source: L6835 (`09906c3e-2f7e-4794-863f-30b1eaa91e3c`, refinement_notice); SHA-256 `f8dbdcf7aa66ca8e7178765e96fb2b15967d49541145e50dab199026395c80e6`.
- Matching local history: `/refinements/139`, lines 2452–2463 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-14T03:12:11.655Z; span SHA-256 `a0f1b82efb17eae69bd8caa2599477e2b4a9d5697cb052128f8675569f82e4fe`.

### Refinement 19 — 2026-11-15T02:13:24.748Z

- ID: `refine_20261115021118113`. Scope: local. Initiator: auto.
- Change summary: Updated G3.03 with the testbench timing fix, working runner and self-test; created a testbench sampling lesson.
- Applied edits (2):
  - update memory `g303-nibble-host-rtl-b1b10-state-build2-wedged` — G3.03 state: recv_nib timing fixed, run_case_nibble works, selftest-disc passes, build loader/error cases
  - create memory `g3-nibble-tb-negedge-sample-lesson` — G3/G4 local lesson: sample nibble response on negedge, not posedge
- Session source: L7100 (`89f382c9-4cb1-4aee-b493-b15b4d4adcbf`, refinement_outcome); SHA-256 `98673811d9b17b240bcd343ca98c9f6aa1f3d9e658a5806c7bec0cad282f80e7`.
- Session source: L7101 (`b50dc586-b320-4c1d-80aa-07fc3919c7a1`, refinement_notice); SHA-256 `adcc110b5237d0be42cafbcb4a15a1e79b52ce543b1b381de1fc604bebd4bcdd`.
- Matching local history: `/refinements/140`, lines 2464–2474 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-15T02:13:24.738Z; span SHA-256 `a16863977c88b935c7f20dbc9bc16b56affc5373afdafa3ad85ea197a7e4e25d`.

### Refinement 20 — 2026-11-15T03:55:06.441Z

- ID: `refine_20261115034946629`. Scope: local. Initiator: auto.
- Change summary: Updated G3.03 to the clean-generator decision/remaining loader-case work; recorded a shadowed MCP binding workaround.
- Applied edits (2):
  - update memory `g303-nibble-host-rtl-b1b10-state-build2-wedged` — G3.03: standardize on gen_tb_nibble_clean (FRAME/TERMINAL); runner rewrite pending; clean-DISC unverified; next build >=12 loader cases
  - create memory `chipsim-mcp-live-mcpw-shadowed` — chipsim MCP live (25 tools) via mcpw helper; bare `mcp` kernel name is shadowed by the raw SDK
- Session source: L7128 (`840382b9-8cfb-4f80-807a-3bb8eeb18aeb`, refinement_outcome); SHA-256 `23fccd30045f2107d3ec8a7224c67f29df3d80f3646a4a8eec4cf48e753e7312`.
- Session source: L7129 (`da3a9746-23ab-4d28-bfb9-5cb855bda5c8`, refinement_notice); SHA-256 `c48c8c9850b1ee1aeafc1e4147c96f291d4b0d49b328b537e8c0b451ff3db9de`.
- Matching local history: `/refinements/141`, lines 2475–2485 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-15T03:55:06.399Z; span SHA-256 `704dfdd24f43b6148c6a64ee03772e974dec3de6595e44c5c75867d4ddfdf70b`.

### Refinement 21 — 2026-11-15T05:44:57.457Z

- ID: `refine_20261115054136522`. Scope: local. Initiator: auto.
- Change summary: Updated G3.03 with full-response capture and per-frame CRC fixes, the p01 pass and the corrected fetch-timing observations.
- Applied edits (1):
  - update memory `g303-nibble-host-rtl-b1b10-state-build2-wedged` — G3.03: TB full-response + B14 per-frame CRC fixes applied; p01 PASS 6 frames; C128 tick model mismatch (observed 18/36/38, NOT 19/58) — derive exact model
- Session source: L7405 (`35e9ebfd-f0c2-4468-b22b-2b5a93126eab`, refinement_outcome); SHA-256 `8cf5bd18855f8f268dea9a43aeb5d45405a8761e4db42aa2046e50b0b1821a58`.
- Session source: L7406 (`1be9f0a8-5663-4371-8b25-2fe78da0a7a1`, refinement_notice); SHA-256 `86afd5665ac09ee33e9c9aa7646ccfa11518f547cdbad26907f9278b3fad96bd`.
- Matching local history: `/refinements/142`, lines 2486–2495 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-15T05:44:57.447Z; span SHA-256 `9eb1d8cb491786497a52636b0adbf4ef2a1e0d8002b8d7f818757585c25da4e9`.

### Refinement 22 — 2026-11-15T12:22:33.983Z

- ID: `refine_20261115121003004`. Scope: local. Initiator: auto.
- Change summary: Updated G3.03 decode context and recorded a hex-format parsing lesson, G3.05 worker state and G3.06 launch-CLI failure.
- Applied edits (4):
  - update memory `g303-nibble-host-rtl-b1b10-state-build2-wedged` — G3.03 state v5: p01 PASS, 18/36/38 tick model, debug-DUT decode confirms d_body/d_crc, p08 programmatic byte compare pending
  - create memory `g3-iverilog-display-h-trim-lesson` — iverilog $display %h trims leading zeros: use padded %0Nh widths or decode fields programmatically
  - create memory `g305-e2e-worker-running-session-state` — G3.05 e2e worker g305-e2e (sub-6030d2b0) running; 10-scenario suite; monitor via rlm.collect/PROGRESS.md
  - create memory `g306-flow-project-ready-launch-cli-error` — G3.06 flow project ready (tt_um_g3_c128_256); first launch FAILED on --force-run-dir CLI; full 62-step flow required
- Session source: L8033 (`00545610-ab45-4071-90fd-fb93a3fa5d0e`, refinement_outcome); SHA-256 `d0e94e0e2ba396d62e9b09303864c1194402ef368d9cf27a28ea92c135980a02`.
- Session source: L8034 (`e7a25460-9c03-40c4-8962-791885d4b04b`, refinement_notice); SHA-256 `1d60f3c4fc67a5ea70471e3e5a0e614df260870e52c79b0be6cb1d5f8aeca31e`.
- Matching local history: `/refinements/143`, lines 2496–2508 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-15T12:22:33.961Z; span SHA-256 `759868e447ac51bb2fa552dafb5ccda7dbcf27c9c44332df08d654cac14e9ed0`.

### Refinement 23 — 2026-11-15T13:27:40.276Z

- ID: `refine_20261115131115190`. Scope: local. Initiator: auto.
- Change summary: Updated G3.06 with the prepared flow project, clean wrapper compile and corrected pinned-LibreLane launch guidance.
- Applied edits (1):
  - update memory `g306-flow-project-ready-launch-cli-error` — G3.06 flow project built, top compiles; LibreLane 3.1.0.dev3 launch debugged to the --manual-pdk fix
- Session source: L8061 (`61992e76-41d7-486c-a6ba-6e76cbfaf8e3`, refinement_outcome); SHA-256 `4eebf48f8b2a8bedacfc66e58ba2b7bdb8f5bdf49a15f7692e26afbd0a216aa9`.
- Session source: L8063 (`b6ac3393-0030-41b5-ae7f-a5ce7afc2021`, refinement_notice); SHA-256 `100e0ad7b8def6222ba3c7b346e7d7162750211ceefd529590e5e685e88f864d`.
- Matching local history: `/refinements/144`, lines 2509–2518 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-15T13:27:40.261Z; span SHA-256 `82579b1fcbf39cc9ab9b3cdf71c018d6228ffd0145a35f2eff747fb1b739a287`.

### Refinement 24 — 2026-11-16T13:23:25.628Z

- ID: `refine_20261116131838178`. Scope: local. Initiator: auto.
- Change summary: Updated G3.05 to worker-completed/parent-verified and recorded ChipSim VCD/debug limitations and capture-fix direction.
- Applied edits (2):
  - update memory `g305-e2e-worker-running-session-state` — G3.05 e2e worker g305-e2e-r2 completed 10/10 PASS (B16); parent-verified; S02 chipsim corroboration in flight (windowed-dump fix next)
  - create memory `chipsim-hdl-adapter-vcd-inspection-limitations` — chipsim hdl-adapter pitfalls: debug capture fails on TBs with tasks/initial; debug:false triggers VCD inspection (512 signals / 100k events); waveform:null still expects trace.vcd (ENOENT); windowed $dumpon/$dumpoff is the fix
- Session source: L8511 (`d9e0a52e-56cf-44e9-9b9d-1842b673ea5c`, refinement_outcome); SHA-256 `2b8b10ff9e1dd1300a807447a4ad1ecb45477cbe917f4c3486100aed9a02528a`.
- Session source: L8512 (`63b60a27-f89c-464f-bd5f-dc6b081bbd91`, refinement_notice); SHA-256 `ee7fc38f33cae6db73edb1d8786a60b5b15b623f8a2e6599de1f0840047e8690`.
- Matching local history: `/refinements/145`, lines 2519–2529 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-16T13:23:25.599Z; span SHA-256 `3dac568046057e6fa6b3190ae687cf3dcef00f26af47ead36ea82fb30237855b`.

### Refinement 25 — 2026-11-16T18:18:27.168Z

- ID: `refine_20261116181110204`. Scope: local. Initiator: auto.
- Change summary: Recorded the actual G4.01 UART harness status and two Icarus/UART peer-sampling lessons, replacing stale sub-state.
- Applied edits (3):
  - create memory `g4_01_uart_acceptance_harness_10_scenario_matrix_g1_g2_pass_byte_exact_9_in_flig` — G4.01 UART acceptance harness + 10-scenario matrix: g1/g2 PASS byte-exact, 9 in flight (protocol-emulator-asic-qwen, v1)
  - create memory `iverilog_do_not_procedurally_assign_a_tb_reg_tied_to_a_dut_output_port_protocol_` — iverilog: do not procedurally assign a TB reg tied to a DUT output port (protocol-emulator-asic/sim, v1)
  - create memory `uart_peer_sample_data_at_bit_center_phase_bit_2_not_the_boundary_verify_alignmen` — UART peer: sample data at bit center (phase=BIT/2), not the boundary; verify alignment from VCD (protocol-emulator-asic/sim, v1)
- Session source: L9228 (`8f7ea26d-5cd8-482d-906c-f63fb1fd79bd`, refinement_outcome); SHA-256 `810278423416d505bce2f8d6d6e6f014fdf8274c8643fc1161fc2e99060306ba`.
- Session source: L9229 (`966979b8-78b3-48e4-8be7-9c619dbc45cb`, refinement_notice); SHA-256 `39a9009d5aeb868f5ad61cd02a03918a1307e40a3b506b6d8c2fea7eb4234e2c`.
- Matching local history: `/refinements/146`, lines 2530–2541 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-16T18:18:27.152Z; span SHA-256 `365f72da3280289f83ced9c1ea958887cea200b2534f38bb9d44f5c64bd70991`.

### Refinement 26 — 2026-11-16T22:50:56.971Z

- ID: `refine_20261116224334654`. Scope: local. Initiator: auto.
- Change summary: Updated G4.01 completion, recorded in-flight G4.03 I2C scenario/image issues and extended the VCD parsing memory.
- Applied edits (3):
  - update memory `g4_01_uart_acceptance_harness_10_scenario_matrix_g1_g2_pass_byte_exact_9_in_flig` — G4.01 CLOSED: 10/10 PASS on B16; commit 7909dc3; generated-TB harness pattern + C128 fault codes; next G4.02 SPI0
  - create memory `g403-i2c-acceptance-inflight-s1s4-pass-s8-read-image-anomaly` — G4.03 I2C in flight: s1-s4 PASS (s1 ticks=27971 reference-exact); s5-s7 are checker fixes; s8 0x13 fault + i2c100r image anomaly
  - update memory `iverilog-vcd-parsing-quirks` — iverilog VCD parsing: ID-before-name, one-line $scope, cross-scope ID collisions, 'b' prefix on multi-bit values
- Session source: L10052 (`fc0dc015-163f-436d-aa8c-f4917ce8655f`, refinement_outcome); SHA-256 `136a3fc61281acadefd3935ccd81b2c17a20732a0d864436a5a370d814fa3377`.
- Session source: L10053 (`72eaff15-d66e-4e57-9aa7-2d262e39649d`, refinement_notice); SHA-256 `8ae261c4bb1a44db7d42fd666a1e609d139934da8ef3ed79457060af0c470081`.
- Matching local history: `/refinements/147`, lines 2542–2553 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-16T22:50:56.958Z; span SHA-256 `7f0f5173525b4f9ae2a413ffe224b7d1019c2f9f36e4d7f8ee2444cb921ac4ad`.

### Refinement 27 — 2026-11-17T03:08:48.012Z

- ID: `refine_20261117030620948`. Scope: local. Initiator: auto.
- Change summary: Updated G4.03 checker/scenario context with the read-fault signature and invalid golden-image blocker.
- Applied edits (1):
  - update memory `g403-i2c-acceptance-inflight-s1s4-pass-s8-read-image-anomaly` — G4.03 I2C: s1-s4 PASS; s5/s6/s7 checker-only fixes; s8 read 0x13 fault + i2c100r image mostly-zero (next blocker)
- Session source: L10058 (`99f4fef6-0cb3-4981-af4a-b574b2677ff4`, refinement_outcome); SHA-256 `ff6c4440615a7facc7811dc34c0e81de03edd6cc2bb295bc47a5dc78403a24a6`.
- Session source: L10059 (`f6fc223c-3c5f-4249-8017-1f8b56882426`, refinement_notice); SHA-256 `f03aa5735610413a29af2544953f9b44a8651ce8be284e8c721768eabed66080`.
- Matching local history: `/refinements/148`, lines 2554–2563 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-17T03:08:47.993Z; span SHA-256 `f5b1bd333550cf3a340812847788b158bb66300bb31ece6ebb8793c5074c70b2`.

### Refinement 28 — 2026-11-17T03:24:49.055Z

- ID: `refine_20261117031848796`. Scope: local. Initiator: self.
- Change summary: Created a stale-child-handle deletion correction and updated G4.03 with the testbench fix, alert/fault details and corrupt golden-image blocker.
- Applied edits (2):
  - create memory `dead-child-handles-correction-delete-subagent-works-on-restored-handles` — CORRECTION: rlm.delete_subagent() succeeds on kernel-restored handles (stale daemon 'running' state); 'not in spawn ledger' applies only to truly lost handles
  - update memory `g403-i2c-acceptance-inflight-s1s4-pass-s8-read-image-anomaly` — G4.03 I2C: s1-s4 PASS; s5 wire-exact; s7 alert=1 (timeout reason=11); 8'h TB fix applied; i2c100r image corrupt (only row 5) = golden-assembler bug blocking s8/s9/s10
- Session source: L10105 (`2e194e39-240e-43d4-a5e9-21be7aab8f78`, refinement_notice); SHA-256 `6b866a6032cf55f55b15d5ae75e13f748af158c1633ba328e037c382ffd69471`.
- Matching local history: `/refinements/149`, lines 2564–2574 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-17T03:24:49.038Z; span SHA-256 `bf886f1841b85ebee9287f6498ae9259b1b52851572b3e2e870aaacaacc0aa53`.
- Limit: No separate refinement_outcome record is exposed for this ID. Completion is supported by the notice applied=true edits and matching local refinement history, not by the request alone.

### Refinement 29 — 2026-11-17T09:03:53.585Z

- ID: `refine_20261117085712719`. Scope: local. Initiator: auto.
- Change summary: Recorded the reported six-scenario G4.04 pass/fixes and an Icarus uninitialized-monitor X-propagation lesson.
- Applied edits (2):
  - create memory `g404-protocol-switching-matrix-all-6-pass` — G4.04 protocol-switching matrix COMPLETE: all 6 scenarios PASS on B16; fixes + result-byte decode + next (report/commit/Notion)
  - create memory `verilog-x-propagation-uninitialized-int-monitor` — Icarus/Verilog TB: uninitialized reg is X — X%N==0 never fires (silent dead $display); zero-init counters
- Session source: L11187 (`05fa95ff-d2cc-49a0-85cc-10aa3be705cd`, refinement_outcome); SHA-256 `3a2c2e59ea6c7a32da4f869a1cedb5727f9b0b62d868de3f655b9a1cf0d77b9a`.
- Session source: L11188 (`4d0dd6a0-0b6a-4301-a239-f22a3b4fbc85`, refinement_notice); SHA-256 `bf28784ccde674039052629ba83ab30198f658e876de2836275ce1a390e2a2bf`.
- Matching local history: `/refinements/150`, lines 2575–2585 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-17T09:03:53.548Z; span SHA-256 `bf0f8d7e9a8ce146b22a8edfd49339d0deabab0e9b9a67e2519e0a59ddf1e726`.

### Refinement 30 — 2026-11-17T10:02:59.022Z

- ID: `refine_20261117100230479`. Scope: local. Initiator: auto.
- Change summary: Updated G4.04 memory to preserve the reopened audit and pending closure requirements, superseding an unconditional completion reading.
- Applied edits (1):
  - update memory `g404-protocol-switching-matrix-all-6-pass` — G4.04 closure REOPENED: audit fixes, reset coverage and reruns pending
- Session source: L11278 (`026cb250-8d75-4ca2-8d16-31f5287240b9`, refinement_outcome); SHA-256 `848f48606e48553e653dc76c32c590c4b907826da4a5188d9fd589ac0b909fb0`.
- Session source: L11279 (`57022c20-f303-4b0d-b4f8-b34ce624cc89`, refinement_notice); SHA-256 `4036b1e4960f2bbfb6e72bb6ab15d613575666613376b422b76e2d7fe2e65036`.
- Matching local history: `/refinements/151`, lines 2586–2595 of `/home/dev/.prime/agent/sessions/harness/harness_state.json`; recorded 2026-11-17T10:02:58.995Z; span SHA-256 `e8507de8704abd76505baf1f8ffe3f5d85a34461ce5708acd253687113c48ebf`.

## Completed session compactions

Each event saved a replacement context summary. Raw saved summaries are not exported; their content hashes and full event metadata are in `session-events.json`.

### Compaction 01 — 2026-11-09T07:13:15.582Z

- ID: `3d6cba1a`; tokens before: 262,143; first retained entry: `87a33493`.
- Saved-context summary: Saved context for candidate-A UART TX response-data debugging; G2 acceptance and architecture decisions remained pending.
- Session source: L325 (`3d6cba1a`, compaction); SHA-256 `a3aa162b0db456fc9ebd3aa85ed2472b193f5b731ed4132f65b831676b56fb61`.
- Saved-summary SHA-256: `168a9a5ae71f380386efb8846ffb9b12bc57ea3ccf3db2b47f05d31ccc041334`.

### Compaction 02 — 2026-11-09T09:14:23.473Z

- ID: `e9c748cc`; tokens before: 262,175; first retained entry: `d39cb4b6`.
- Saved-context summary: Saved the unresolved UART TX response-data and fault-reason investigation, plus the need for a longer multi-byte test timeout.
- Session source: L603 (`e9c748cc`, compaction); SHA-256 `a2866fa3db8b78f4d749701b8b451a2c3a6023520f1681b79513a0284c92ebb1`.
- Saved-summary SHA-256: `2b9196d689247dcb4ba00ed79710b120cd558654123f07b3fb7344497012d9e3`.

### Compaction 03 — 2026-11-09T11:23:25.408Z

- ID: `1f40742f`; tokens before: 262,141; first retained entry: `bb705386`.
- Saved-context summary: Saved candidate-A SPI fault debugging and the planned I2C mappings; G2 acceptance remained pending.
- Session source: L985 (`1f40742f`, compaction); SHA-256 `5180ffc7d2b75687fad5deba5619fa41db879d0bf8e1b9fd8746dd08774d66cb`.
- Saved-summary SHA-256: `1b8ae16a8f8de230ac3ec3b9a6f875e4366eebbbb1e51ba414eb73ae17245c59`.

### Compaction 04 — 2026-11-09T18:09:04.054Z

- ID: `66983375`; tokens before: 262,165; first retained entry: `e0a5cb29`.
- Saved-context summary: Saved the candidate-A I2C 100 kHz fault/false-STOP investigation, with I2C verification and 400 kHz work still pending.
- Session source: L1229 (`66983375`, compaction); SHA-256 `71194f0ea21d8a8262d516c6f9cd753219d1a0f5116b80b98a2eeacddc701f06`.
- Saved-summary SHA-256: `03c3662226bfd6de6c49ea45c878a63e709fc36846a1620a8f1fe8c63998e1cc`.

### Compaction 05 — 2026-11-09T20:27:10.995Z

- ID: `70f208da`; tokens before: 262,141; first retained entry: `53ff04cc`.
- Saved-context summary: Saved candidate-B SPI output-enable/RX-push corrections and the start of candidate-C C128 mapping work.
- Session source: L1493 (`70f208da`, compaction); SHA-256 `218984f62bfcd9fdb1f208dc565554cbe06fadc58fa31c6063c0d7f900f05e8a`.
- Saved-summary SHA-256: `91009971b0135a6c2e66f92a3fe8a7bac0d90c449a1b6ced47a66035f0ff7319`.

### Compaction 06 — 2026-11-09T20:56:57.638Z

- ID: `8e258011`; tokens before: 166,604; first retained entry: `e939d489`.
- Saved-context summary: Saved candidate-B UART RX drift/resynchronization as unresolved and the handoff toward C128 protocol mappings.
- Session source: L1571 (`8e258011`, compaction); SHA-256 `1bbf8f6186d5643cc52abd626b5a0a120a122d08df64fac594eb9c89ef3e94cc`.
- Saved-summary SHA-256: `695db3afe22a2160a83f00b742ab7a5ff22e93edd289e778800521a0726659a0`.

### Compaction 07 — 2026-11-09T22:02:23.525Z

- ID: `10c16b53`; tokens before: 154,556; first retained entry: `8a9c8e6b`.
- Saved-context summary: Saved the C128 UART TX stop-literal/timing correction and the unresolved candidate-B UART RX issue.
- Session source: L1703 (`10c16b53`, compaction); SHA-256 `79d31278d9b94453d6661cf81f40b23046f28f86859d68458b1d2eebfd63bc7e`.
- Saved-summary SHA-256: `9564608b76a7e31a7d86504913f98d627214baa678c7978fd4685980db2154c2`.

### Compaction 08 — 2026-11-09T22:57:56.002Z

- ID: `aa3dbf0d`; tokens before: 170,262; first retained entry: `c33659f6`.
- Saved-context summary: Saved the pending C128 UART TX terminal-drain confirmation and remaining C128 protocol mappings.
- Session source: L1888 (`aa3dbf0d`, compaction); SHA-256 `0379abfb77aaed76aa547413e60881ede2cfa47c7c90722cce9c203664d7cb14`.
- Saved-summary SHA-256: `5857d685b326334cb30982d2c6598503c8a5c1890ecdaa1cd83d714433ea8501`.

### Compaction 09 — 2026-11-09T23:55:09.668Z

- ID: `7e5cd500`; tokens before: 150,172; first retained entry: `b8e03d68`.
- Saved-context summary: Saved C128 SPI0 program/testbench construction; later SPI/I2C mappings and G2 review remained pending.
- Session source: L2044 (`7e5cd500`, compaction); SHA-256 `e41213adf74d7e5da641e91d2990c6c748262b8d077881ee4f133d9db6cbbcf5`.
- Saved-summary SHA-256: `0805a4b4ee4a2db4f452d679e9f4b12a490ed7259143cab317fdb1b714c95d2d`.

### Compaction 10 — 2026-11-10T00:49:06.721Z

- ID: `a898b10b`; tokens before: 159,665; first retained entry: `ea8f576b`.
- Saved-context summary: Saved the C128 SPI0 pin-command encoding correction and the need to rebuild images before rerunning.
- Session source: L2204 (`a898b10b`, compaction); SHA-256 `02d4f2b5d16fe3bbbbff8b6635cb8f3ead1e96f3923868edd1eb3a9e63f72845`.
- Saved-summary SHA-256: `9af6f2a45fd395d9b20e91486a4420bfd983144488ca7d4cb6f0f3a785215abd`.

### Compaction 11 — 2026-11-10T01:45:12.291Z

- ID: `5f92b255`; tokens before: 170,649; first retained entry: `5315ad86`.
- Saved-context summary: Saved C128 SPI3 peer/testbench construction, with I2C mappings and G2 review still to follow.
- Session source: L2407 (`5f92b255`, compaction); SHA-256 `9e89a678cd8323589affb5bb149933b1264b3845d63fdc93faa07caff356e037`.
- Saved-summary SHA-256: `17628b5e6abc79cf5f11989f9b41b7ed6a697d3e6b9c468e44ee11e736cad717`.

### Compaction 12 — 2026-11-10T02:36:07.744Z

- ID: `6ffc8798`; tokens before: 147,812; first retained entry: `cfb9a1b6`.
- Saved-context summary: Saved the C128 I2C peer byte-capture issue and pending SPI3 supporting evidence/documentation.
- Session source: L2547 (`6ffc8798`, compaction); SHA-256 `edcc7f6089e3180db519420207a756a857bff2edc1a6ca9fe875dcb3d0cf6d84`.
- Saved-summary SHA-256: `8c0fbfee46500ce11c344e9d2270d487cfd6e3e63fbe1369f4af7bfb555af68d`.

### Compaction 13 — 2026-11-10T04:34:45.722Z

- ID: `e3625884`; tokens before: 199,503; first retained entry: `98e44ae4`.
- Saved-context summary: Saved pending ChipSim checks and documentation for C128 I2C, with candidate-B UART RX still unresolved.
- Session source: L2735 (`e3625884`, compaction); SHA-256 `e9730a009d1d950cd3bf212eed5141fa41b806c35237fe036b13ab17e12cbc23`.
- Saved-summary SHA-256: `57f744b37c40d6273d695cef29961d6aaa20888d670a764e8661dd59849ad417`.

### Compaction 14 — 2026-11-10T05:41:52.891Z

- ID: `41c6f427`; tokens before: 167,975; first retained entry: `6b89e25e`.
- Saved-context summary: Saved the move toward G2.05 synthesis experiments and later architecture comparison/review; candidate-B UART RX remained open.
- Session source: L2964 (`41c6f427`, compaction); SHA-256 `dfad9f82aa60f7dff3fc0c776013eb6c32cfec6946075e7b49d558dc6f60c41e`.
- Saved-summary SHA-256: `459c5727108c4428b56cc85bf1ce16f5c5ab2e6466c4b9d3d90a37a16cc1a594`.

### Compaction 15 — 2026-11-10T07:25:31.625Z

- ID: `0404f5a1`; tokens before: 248,492; first retained entry: `b24dd5f2`.
- Saved-context summary: Saved the in-progress three-candidate G2.05 synthesis experiments and the dependencies for G2.06/G2.07.
- Session source: L3307 (`0404f5a1`, compaction); SHA-256 `68c4b71e1a8538857b1bd49e91bb59500136ffab81667ec827bde597d8fb4d3a`.
- Saved-summary SHA-256: `bcb99d1858fcdfd116124297139f6e443fe89460971b60185d273ff2f8e8091c`.

### Compaction 16 — 2026-11-10T09:59:38.800Z

- ID: `af6820f3`; tokens before: 179,534; first retained entry: `cb262f80`.
- Saved-context summary: Saved the pending final physical DRC result and G2 owner-acceptance boundary; G3 had not started.
- Session source: L3607 (`af6820f3`, compaction); SHA-256 `c68fdb848c6f6d75b4440bb39540cb279702e2731383e96057ab953e4fbca793`.
- Saved-summary SHA-256: `62b3eddb4cf135295fc163fdc62b336057d7e190395a9f7482de858bb8f0c561`.

### Compaction 17 — 2026-11-10T11:00:01.913Z

- ID: `ccb555c5`; tokens before: 162,358; first retained entry: `7faf2725`.
- Saved-context summary: Saved the completed G2 evidence/audit package and owner-acceptance boundary; follow-on G3 execution remained gated.
- Session source: L3894 (`ccb555c5`, compaction); SHA-256 `9782c0019853efad17c9c19396fe3a8ee18934d53ab05b6f59ce33c446a88213`.
- Saved-summary SHA-256: `5165012a2fb4718190597dae72f507c3b8728c2bc6a4cdf123907942bf0984d1`.

### Compaction 18 — 2026-11-10T12:05:47.021Z

- ID: `6e06bc74`; tokens before: 158,648; first retained entry: `39ba4be7`.
- Saved-context summary: Saved the complete G2 gate package and prepared G3.01/G3.02 plans while waiting for G2 acceptance.
- Session source: L4176 (`6e06bc74`, compaction); SHA-256 `c90ac26effea951b0192f9ff753b733916d0829fa788cb0f7ce4c863d0bd5dde`.
- Saved-summary SHA-256: `a2cbfe74ad184aa258a422446ec7304c685915abc51be852d76ae6d532a32e4f`.

### Compaction 19 — 2026-11-10T13:09:37.915Z

- ID: `481c1819`; tokens before: 152,776; first retained entry: `c597ea99`.
- Saved-context summary: Saved the complete G2 package and four prepared G3 work-package documents; implementation still awaited acceptance.
- Session source: L4444 (`481c1819`, compaction); SHA-256 `51ccf03ce4b0441f12148fddbcc8f00482951d0b9f57bd823eef6aee4e0d8b4a`.
- Saved-summary SHA-256: `ae556b63c07309931eaeabb6d1a3ce6d8026053d9afbd278262e44f93831582d`.

### Compaction 20 — 2026-11-10T14:14:52.290Z

- ID: `29f1ded9`; tokens before: 155,172; first retained entry: `ce086dc5`.
- Saved-context summary: Saved the G2 acceptance runbook, draft decisions and expanded G3 preparation; owner acceptance was still pending.
- Session source: L4673 (`29f1ded9`, compaction); SHA-256 `420fab80e23acf0a08e4daaab8b7e76f871a13268e05da0705234b2c6bd25d9a`.
- Saved-summary SHA-256: `6b11f9014cff89b2bdee070066755fba0351a9a87d67198110aac1c71e500c3f`.

### Compaction 21 — 2026-11-10T15:11:11.937Z

- ID: `c5cc886e`; tokens before: 147,477; first retained entry: `e769a5fd`.
- Saved-context summary: Saved all-seven G3 preparation and the G2 acceptance wait, including a temporary Notion query-limit blocker.
- Session source: L5143 (`c5cc886e`, compaction); SHA-256 `9e76aacf87bd99d9c559776c184cf59279d70265849dc6af4ab2b0e81184abf9`.
- Saved-summary SHA-256: `7fa8d8773fefa543aef1653bfdda3a8050200d97b7e4d5ad97b617bb29d438b7`.

### Compaction 22 — 2026-11-10T15:55:20.774Z

- ID: `4a9eee9e`; tokens before: 169,987; first retained entry: `11d7547f`.
- Saved-context summary: Saved G2 acceptance/G3 execution context, an active G3.01 test suite, and remaining non-blocking Notion property actions.
- Session source: L6016 (`4a9eee9e`, compaction); SHA-256 `0971dc454b851d803019af70dd040694952a37ec93735b3ce3c0ce89390129e2`.
- Saved-summary SHA-256: `a1e8c9c6c8df17eef6bc7553016bb2e0ecefc83ec2ddc4dc4b6dfa9d1a3c554b`.

### Compaction 23 — 2026-11-11T07:21:22.557Z

- ID: `a259109e`; tokens before: 188,563; first retained entry: `da767db4`.
- Saved-context summary: Saved G3.01 worker-output anomalies and the need to inspect/repair test families before closing G3.01.
- Session source: L6141 (`a259109e`, compaction); SHA-256 `2662be4d9a6464534219538f11d53aefda1edc2784023974eb371fc6f5f1e311`.
- Saved-summary SHA-256: `989e68f33c973d30e0ed652e0933827ece9c37078e9f4ec5c309c8711c2e8755`.

### Compaction 24 — 2026-11-11T19:53:11.177Z

- ID: `9cc514b8`; tokens before: 194,368; first retained entry: `9b98114a`.
- Saved-context summary: Saved G3.01 F3 failure repair and pending F1/F2 result confirmation, before evidence closure.
- Session source: L6354 (`9cc514b8`, compaction); SHA-256 `14c1cae7a89fa9dfb8c9e4169d1f556aaa747646a6bef2bf34ae4c8e4cb27ed0`.
- Saved-summary SHA-256: `8bc3a93abcf073a9e09c05db8210fc47b6263439329756f2ba539a43f46a1129`.

### Compaction 25 — 2026-11-12T06:36:15.845Z

- ID: `a3f21af1`; tokens before: 164,667; first retained entry: `b09976ad`.
- Saved-context summary: Saved the qwen work-repo handoff and parallel G3.02 loader, G3.03 tools and G3.04 pin/timer/buffer campaigns.
- Session source: L6526 (`a3f21af1`, compaction); SHA-256 `b55ce62c9033a47f3e0e17255b8a5042db2473c4c0968117759eaa7b6692e27c`.
- Saved-summary SHA-256: `3e280223ffe23e368f45eed948a4b9803d9f42fe28ed3a8540e11ee29d86563b`.

### Compaction 26 — 2026-11-14T01:42:09.694Z

- ID: `758ee7de-6384-4bfb-8eab-d73849787a36`; tokens before: 171,297; first retained entry: `1630f325-a354-4641-97d8-ef04fe9866b3`.
- Saved-context summary: Saved the G3.03 nibble-loader/testbench worker and pending verification/closure before end-to-end and physical work.
- Session source: L6818 (`758ee7de-6384-4bfb-8eab-d73849787a36`, compaction); SHA-256 `2f690bf9e835bc282133099e54e209d69379375bce8297b63950fcfb37eac54e`.
- Saved-summary SHA-256: `05f2ce8adac98cf8cab36aa91015ba24e8599c7e6fbf7a93c56ee617786af7b3`.

### Compaction 27 — 2026-11-14T22:06:27.910Z

- ID: `13d2fba9-0f84-40a8-9289-18960992ee9d`; tokens before: 262,144; first retained entry: `d8b815e4-1382-4f89-be5c-0cfc07e247b4`.
- Saved-context summary: Saved parent-inline G3.03 loader-case construction, later runs and closure artifacts; G3.05-G3.07 remained ahead.
- Session source: L7001 (`13d2fba9-0f84-40a8-9289-18960992ee9d`, compaction); SHA-256 `2ed4b6b9f64e9398aff0fccbb5dd346748d3c63beeb5099349d7110dadbcc0ea`.
- Saved-summary SHA-256: `ac407dc1ef4b479b6eb5eeda63f47e834f6c2c49b64d00e7d20ecbb6aaa8fa33`.

### Compaction 28 — 2026-11-15T02:11:17.994Z

- ID: `0f27f2a6-4d07-49be-886e-dc097ef71464`; tokens before: 224,457; first retained entry: `e5414f08-2a05-4d12-9b79-298760138766`.
- Saved-context summary: Saved working G3.03 runner/testbench generation and the remaining loader-case construction/verification work.
- Session source: L7099 (`0f27f2a6-4d07-49be-886e-dc097ef71464`, compaction); SHA-256 `b5b9091f35344241238de10d825ebd32eb34e2925bfbdfa65479ef08bf032a64`.
- Saved-summary SHA-256: `30454460b304d7ed5d2f021c9b6e29f782dccdd578110f615794c37fe46a6c60`.

### Compaction 29 — 2026-11-15T05:41:00.164Z

- ID: `2a15e90b-c75f-4c92-9b9f-b3dfc1f1df53`; tokens before: 262,143; first retained entry: `2c034455-26c9-497e-ba23-eeba8a0bf441`.
- Saved-context summary: Saved G3.03 exact fetch-timing derivation, response CRC byte-order correction and runner/case rebuilding.
- Session source: L7404 (`2a15e90b-c75f-4c92-9b9f-b3dfc1f1df53`, compaction); SHA-256 `b078151926ec94d4d6186d88918cfb693782b886c951982ad69b1ce2c09225c8`.
- Saved-summary SHA-256: `66cd9ae2504d7c6807d02f5ad9f7acb648e5e50b0671ebba575aa457f11ca2ff`.

### Compaction 30 — 2026-11-15T07:56:27.085Z

- ID: `54ecbdf6-477b-4a7d-9ca8-bfe7fbe8142e`; tokens before: 262,144; first retained entry: `02b7e7f4-a8b6-40e4-ad41-384ecab01c0d`.
- Saved-context summary: Saved the G3.03 19-case rerun with corrected timing expectations and recover/STAT diagnosis.
- Session source: L7725 (`54ecbdf6-477b-4a7d-9ca8-bfe7fbe8142e`, compaction); SHA-256 `24d2cc0541bbc92854013b110a7630c444b5bc0ca12bd08fe2086a3c5423db3d`.
- Saved-summary SHA-256: `4aef96689aea62cc23d726bbf6c814bc328fa5e49390ec5f848dc34e2bb84a92`.

### Compaction 31 — 2026-11-15T12:10:02.846Z

- ID: `9e357832-07d4-4663-9498-42db5bcca91e`; tokens before: 205,887; first retained entry: `c0e4487c-f1d2-462e-aa2e-2dca6802b607`.
- Saved-context summary: Saved G3.03 expected STAT/READRX byte-layout corrections, the pending 19-case rerun and a launched physical flow.
- Session source: L8029 (`9e357832-07d4-4663-9498-42db5bcca91e`, compaction); SHA-256 `660e051d9c2e830cd1aa9b6b5f44d251e5db208c65c1614df6d35e8b615310d7`.
- Saved-summary SHA-256: `fb6268b1ab4c0363bd7c0dd84aa7a4d75855ef53218d66ca5473ccab2b0c1d49`.

### Compaction 32 — 2026-11-16T13:04:21.831Z

- ID: `d7b8fb95-66ce-496b-a97a-6ed39407d3e7`; tokens before: 221,968; first retained entry: `ed1967a8-4479-416b-99cd-e7a8bbee6022`.
- Saved-context summary: Saved a G3.05 READ_RX rejection-CRC RTL issue and the need for correction, regression and re-freezing before later evidence.
- Session source: L8493 (`d7b8fb95-66ce-496b-a97a-6ed39407d3e7`, compaction); SHA-256 `d0e4666a259387f291cd70f9efbf4dad1fbc36bf52e63d10981691d0a746d777`.
- Saved-summary SHA-256: `ac72246299255299c556de8352729c322cc5b47c8dd985c7e870ae651148b1f4`.

### Compaction 33 — 2026-11-16T17:22:40.365Z

- ID: `4fa3fdf5-08f4-447f-b08f-c9802ba84f22`; tokens before: 262,143; first retained entry: `68f591f5-918e-4816-ac05-c2c00e4df202`.
- Saved-context summary: Saved the pending G3.05 ChipSim corroboration attempt and VCD capture limitations.
- Session source: L9007 (`4fa3fdf5-08f4-447f-b08f-c9802ba84f22`, compaction); SHA-256 `2f420d660895bc360fb6d27cdfe73510a5374f136f42881f5cc082e2f3e9ba28`.
- Saved-summary SHA-256: `d0b1d93188d29fcc92cbd8bcc69281ad64f9abf7521781d85f6553904fa49920`.

### Compaction 34 — 2026-11-16T18:11:09.699Z

- ID: `13576042-5a07-4a42-8501-dd67a2aa2d55`; tokens before: 159,179; first retained entry: `2a43632c-4d23-47b0-b628-823ddbd225d9`.
- Saved-context summary: Saved the G4.01 UART peer first-byte sampling investigation, not a final acceptance result.
- Session source: L9223 (`13576042-5a07-4a42-8501-dd67a2aa2d55`, compaction); SHA-256 `f44a25086ecd131965ca68442b750bfc774cd8c08e1b69290700f0a44393b4d8`.
- Saved-summary SHA-256: `b91627fef67538b6bb9af1c83c0ec1962fd99e076bc4e31c0962e29345ea2ab9`.

### Compaction 35 — 2026-11-16T19:05:45.273Z

- ID: `8fde92c5-dfe7-461d-b749-842a65362b2b`; tokens before: 155,096; first retained entry: `8e5fd4de-1e4b-464d-b832-624693991f0b`.
- Saved-context summary: Saved G4.02 SPI acceptance-harness construction using the G4.01 harness pattern.
- Session source: L9455 (`8fde92c5-dfe7-461d-b749-842a65362b2b`, compaction); SHA-256 `623ced5e977baa56fd61a899ec635064c9fee08a2555b84d7e84205df008babb`.
- Saved-summary SHA-256: `09e953652540a462caf597ae7f37f6c64d5a7d377b091e123db7bf010c7d3250`.

### Compaction 36 — 2026-11-16T21:02:33.589Z

- ID: `d9643de2-ae33-4adb-8898-f40b8601a95b`; tokens before: 262,179; first retained entry: `de99e37e-7fcd-4df1-9505-c4de78012840`.
- Saved-context summary: Saved G4.02 matrix execution with report/manifest/tracking closure still in progress.
- Session source: L9733 (`d9643de2-ae33-4adb-8898-f40b8601a95b`, compaction); SHA-256 `ce466582de6fb59234449288a698f16c052d51ce9fe8e753a02a416056c08a34`.
- Saved-summary SHA-256: `5e9fbf853e6705257f12fac26dd3db0585bbed35593c04e1673cd78150dd210d`.

### Compaction 37 — 2026-11-17T03:05:14.984Z

- ID: `5de55401-944d-4c5d-b038-1be2de1d127d`; tokens before: 262,637; first retained entry: `7ac7e090-2291-4b3e-b913-87e0a3008b8b`.
- Saved-context summary: Saved G4.02 final commit/Notion/memory closure work; this is a context checkpoint, not proof those writes completed.
- Session source: L10056 (`5de55401-944d-4c5d-b038-1be2de1d127d`, compaction); SHA-256 `a10dfa0229e1b320f024a40a7db6a33b06cfbf8231a9a91aa740bb312b121950`.
- Saved-summary SHA-256: `9dd7b1463f99f6d2ce58b0802db100787160270d6e68fbe1b046b9b5b0a1b827`.

### Compaction 38 — 2026-11-17T05:06:26.606Z

- ID: `05761e61-fdac-4e0d-9ca2-99b7bfc547bf`; tokens before: 262,381; first retained entry: `d1d9791b-99a4-4031-b391-09e2c4a9363b`.
- Saved-context summary: Saved a reported 10-scenario G4.03 I2C pass with report/manifest/commit/Notion closure still pending.
- Session source: L10436 (`05761e61-fdac-4e0d-9ca2-99b7bfc547bf`, compaction); SHA-256 `ad9b87eccfa38128406be17d79ff18a743dfe1f03dab0276ccf022d6ff9ec543`.
- Saved-summary SHA-256: `6a2be9c5614eafd92205711854a5f9ce1a7dbdcb40be44dfd31419a4ced2f152`.

### Compaction 39 — 2026-11-17T06:56:31.945Z

- ID: `697cf7a2-fc0f-4b5f-a109-cfc2bfca1d27`; tokens before: 262,144; first retained entry: `69d76052-80d5-44e8-b053-b62f076e64e7`.
- Saved-context summary: Saved G4.03 I2C closure-artifact work still in progress.
- Session source: L10845 (`697cf7a2-fc0f-4b5f-a109-cfc2bfca1d27`, compaction); SHA-256 `72c1f3b170e8ed55935fade87b5f0720bd46a6934a348e076eaa90a40599e6d6`.
- Saved-summary SHA-256: `edd280242b96485a1f61e6b8e9cba4fc8938ea968fbc10ee46c63ac9050c7dee`.

### Compaction 40 — 2026-11-17T08:57:12.499Z

- ID: `30dc5f4b-6978-476e-ab8b-2bd24fa55b51`; tokens before: 262,142; first retained entry: `409168ed-b5b6-4844-ae7f-d301266a6eb5`.
- Saved-context summary: Saved G4.04 switching closure work: remove debug monitors, clean-run six scenarios, then write the closure artifacts.
- Session source: L11181 (`30dc5f4b-6978-476e-ab8b-2bd24fa55b51`, compaction); SHA-256 `fcca18211c71e88bb672f443d836e75f3177e65b358318b06c6b52bc95102e5d`.
- Saved-summary SHA-256: `c763328e0d210605a3080b6be89db1a083f52e6b3489682f38eacd8f146834f5`.

### Compaction 41 — 2026-11-17T10:12:16.459Z

- ID: `e5e7f885-37c1-43b2-bf64-59ebc26e3c53`; tokens before: 131,581; first retained entry: `2c9cbaa2-3490-4f7c-845b-1557d05ac902`.
- Saved-context summary: Saved the active G1-through-current retrospective reporting audit, paired repository/Notion history tracking and the need to reconcile evidence, corrections and missing or unverified history.
- Session source: L11339 (`e5e7f885-37c1-43b2-bf64-59ebc26e3c53`, compaction); SHA-256 `2fb55019754fdd1c38005d3250d848abe07bec2711ba81b979f103ec917d4683`.
- Saved-summary SHA-256: `9a1c2baf8efbd0789b5014fe7505aecac4fa7cc8bf8e1a4cdf98599fcc166680`.
- Reporting alias reconciliation: parent journal alias `resume-compaction-2026-11-17-reporting-audit-01` refers to this structured event. The alias is not an additional compaction.

## Requests and failed outcomes

These five events are not included in the 71 completed refinement/compaction events.

### session_compaction_failed — 2026-11-09T14:57:05.894Z

- ID: `31142010`.
- Summary: Automatic threshold compaction failed during turn-prefix summarization due to a connection error.
- Established change: No successful replacement-summary event is established by this failure notice.
- Session source: L1226 (`31142010`, compaction_outcome); SHA-256 `9a2f3cf4035d9132b3e5711d5e750659b045ef8ab0e0934f259400bf2986d9b2`.

### session_compaction_requested — 2026-11-09T18:01:49.323Z

- ID: `request-compaction-10ae1b29`.
- Summary: User issued /compact. This is a request, recorded separately from any successful or failed outcome.
- Established change: None established by request alone.
- Session source: L1227 (`10ae1b29`, session_slash_command); SHA-256 `76b725920c090a4bb3d3007dac96d880f5205687d24de1e89161f8d97597ef69`.
- Next observed completed compaction: `66983375` at L1229. This is chronological only; the source has no explicit request/result correlation ID.

### session_compaction_failed — 2026-11-16T22:43:34.494Z

- ID: `a0f4d883-6119-4be2-a4a3-14f6833ecc01`.
- Summary: Context-overflow recovery failed after one compact-and-retry attempt; the outcome does not establish a successful compaction.
- Established change: No successful replacement-summary event is established by this failure notice.
- Session source: L10050 (`a0f4d883-6119-4be2-a4a3-14f6833ecc01`, compaction_outcome); SHA-256 `39b29b6039643c4fc1aed910f9e2e0d88f24cbef659083c3af366d9c59b403a2`.

### session_compaction_requested — 2026-11-17T02:57:53.087Z

- ID: `request-compaction-d6a178b6-9a50-49cf-ac3a-03d25940f9da`.
- Summary: User issued /compact. This is a request, recorded separately from any successful or failed outcome.
- Established change: None established by request alone.
- Session source: L10054 (`d6a178b6-9a50-49cf-ac3a-03d25940f9da`, session_slash_command); SHA-256 `91c6cc27759d7dff06c1a6554aa2dff047b4b2b079d85c42105f1f27221fa081`.
- Next observed completed compaction: `5de55401-944d-4c5d-b038-1be2de1d127d` at L10056. This is chronological only; the source has no explicit request/result correlation ID.

### harness_refinement_requested — 2026-11-17T03:18:33.378Z

- ID: `request-refinement-b14bcd14-f90e-43d9-8217-884c348f1b1c`.
- Summary: Agent requested correction of the stale-child-handle deletion memory. The next tool result said the refinement was scheduled; neither request nor acknowledgement alone proves applied changes.
- Established change: None established by request alone.
- Session source: L10102 (`b14bcd14-f90e-43d9-8217-884c348f1b1c`, message); SHA-256 `a46b6194f803c1a9ba8514bdece863d6143eb685787a543f0e4b45ce648c9965`.
- Session source: L10103 (`639804a7-5f54-4325-ab67-e8fef211247f`, message); SHA-256 `3ca7cb9c94fd9cd02d13a711c3131e016b8eb4aa7318913ad4c920610da8f14f`.
- Later independently supported completion: `refine_20261117031848796`. The applied notice also includes additional G4.03 state; the request alone is not completion evidence.

## Local refinement-history inspection

- Read-only source: `/home/dev/.prime/agent/sessions/harness/harness_state.json`.
- Source SHA-256: `c73543543ea3b9179cc693706db1863971fd9c65aa3c78a96f356ec85e58aced`.
- Exposed history: 152 records; 30 exact matches to the parent-session refinement IDs.
- The 122 unmatched records have no reliable parent-session attribution. Their contents are omitted; they are not labeled missing session events.
- Also inspected `/home/dev/.prime/agent/harness/harness_state.json` for refinement history only: zero exposed history records.
- Local-history span hashes use UTF-8 source lines joined by LF, without a trailing newline. The JSON artifact gives line spans and JSON pointers.

## Machine-readable ledger

- `session-events.json` contains all 76 normalized events, every source line/hash, applied-edit IDs and matching local-history pointers.
- The source transcript and full harness state remain outside the repository report.
