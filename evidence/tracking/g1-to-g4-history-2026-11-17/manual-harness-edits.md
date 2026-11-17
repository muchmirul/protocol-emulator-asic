# Direct manual harness edits — parent-session appendix

## Scope

- This complements the completed-refinement/compaction ledger. It does not change or add to the 30 completed `refine.run` events.
- Fixed source: `/home/dev/.prime/agent/sessions/01a1be9e-3365-7110-88b3-f11dee226227.jsonl`, lines 1–11350; through 2026-11-17T10:12:59.607Z.
- Source-prefix SHA-256: `e96ef73ef316dfd0729e58932cc50a5231545c37a3102680a5cdba509b35e291`.
- Included `rlm.harness` and observed `h` / `H` aliases. Export includes metadata only: no memory bodies, raw calls, raw results, transcripts or hidden reasoning.

## Counts

- 72 tool invocations contain 76 static harness mutator sites; one two-target loop yields **77 per-target records**.
- **68 successful edits**, including **2 persisted creations followed by an invalid-await TypeError**.
- **5 API failures** and **4 call sites not reached after assertions**, separated below. No unknown outcomes.
- Methods: 63 update-memory records, 13 create-memory records and 1 delete-memory record. No direct prompt/skill/subagent CRUD or `record_refinement` was observed in this prefix.
- One additional invalid top-level `rlm.update_memory` attempt failed with `AttributeError`; it is not a harness edit.

## Deduplication

- Canonical key: exact entry ID plus tool-invocation timestamp. Each actual call/loop target is recorded once.
- `docs/session-events.md` already summarizes `asic-qwen-always-repo-notion-push` and `asic-qwen-harness-events-tracking`. Merge those narrative entries with the corresponding stable IDs/timestamps here; do not count their descriptions as additional edits.
- Direct API edits are not new completed-refinement IDs. Do not add them to the completed-refinement count.

## Successful manual edits

Timestamps are source-provided UTC. Dynamic historical titles that are not literal in the call are `unknown`; no current title is substituted.

### 2026-11-09T05:29:07.789Z — rlm.harness.create_memory

- Entry: `js_asic_challenge_official_rule_state_rechecked_2026_11_09`.
- Title: JS ASIC challenge — official rule state (rechecked 2026-11-09)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L118 (`1e4f25ea`); SHA-256 `1959afd48d148c47f7c28180a227c02c0d30c8fbc875abdcfe1c270cd4742f05`.
- Result source: L119 (`2093f02d`); SHA-256 `628dddc70fb8ec015271c764a5c15031f132f2b5e9aac6ec859a1e3be65f613e`.

### 2026-11-09T07:33:49.852Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L448 (`e652bd70`); SHA-256 `c06d68b868b659eff57b7bfd230400928cd3feb0943dc57e8640a4417d5b060d`.
- Result source: L450 (`412cda5a`); SHA-256 `9f08cdbb12bb5590fcf6f89a952fe72fadcaebdea28677c89964377b27fc460f`.

### 2026-11-09T10:52:51.595Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L958 (`441b7089`); SHA-256 `6e897ca655cbc1ae9feb5ebdde8f27eac1625f125afbf7ae00ccf38b8c6fd574`.
- Result source: L960 (`e88058c4`); SHA-256 `b1146f8af56620317eb61ad232b6f975008bd5441771af8f323439cb706af412`.

### 2026-11-09T13:33:19.375Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L1131 (`09c23990`); SHA-256 `442b1b7c5de8662df7dc31760715b09456f653247affa1751d9b8f7535324283`.
- Result source: L1132 (`57046585`); SHA-256 `5e7d41ede4d065bc2948e66806b951f4704eeb39eaea5ae464b23c7c2afd69e3`.

### 2026-11-09T19:40:44.945Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L1407 (`832a6f8b`); SHA-256 `7d6b07e427da7b3994336ee4ccdcb028008410fd06c89c223439996e5a27889b`.
- Result source: L1408 (`3919d3ec`); SHA-256 `db1acbfdd4083f50c55d4e27abd3fad75b4ac02a2ace21ccac317d115d54f8c4`.

### 2026-11-09T22:29:54.366Z — rlm.harness.update_memory

- Entry: `g204-candidate-c-c128-context-session-state`.
- Title: G2.04 C128 UART TX 115200 PASS (native+chipsim+checker); C128 cost model + lessons
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L1818 (`eb7aa631`); SHA-256 `2df3a79e5a9acd47daecc0758a7cec2776aa3443639c1a7ef80611066d0771fb`.
- Result source: L1820 (`c6e45b3b`); SHA-256 `ded2f21626453417332f0a2a360a778455d81aea477e92c03d5afde71ab71e54`.

### 2026-11-09T23:31:16.550Z — rlm.harness.update_memory

- Entry: `g204-c128-uart-rx-context-session-state`.
- Title: G2.04 C128 UART RX 115200 PASS: N=155 single-PHASE program, PHASE even-pair / WAIT N / LIT_LOAD-legality semantics, MSB-first peer
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2001 (`f50baad4`); SHA-256 `d9aa673ec9b4009f37364f47bedad0ca5670ead26cd0633a3ac4fac951603ef1`.
- Result source: L2002 (`91b8d30d`); SHA-256 `7bb26c242bf36aa4392d471fdb8f9cf66250ca511287b809e22c78ce87657280`.

### 2026-11-09T23:32:02.067Z — rlm.harness.update_memory

- Entry: `g204-candidate-c-c128-context-session-state`.
- Title: G2.04 C128: UART TX + UART RX 115200 PASSED; C128 cost model + PHASE/WAIT/LIT semantics + lessons
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2006 (`5c1bf1f5`); SHA-256 `9e4dfb0f9670eb246e6d7fd66c494f4ea1f4478112a47f522534c8318658e5cd`.
- Result source: L2008 (`ec475265`); SHA-256 `54a57c027bff6df32cb577f43f86089f3b1609d9817dd44d6e9fabd3a1cb2359`.

### 2026-11-10T01:29:00.097Z — rlm.harness.update_memory

- Entry: `g204-c128-spi0-context`.
- Title: G2.04 C128 SPI mode 0 @1 MHz full-duplex: PASS (native + chipsim + checker); pin_cmd map + peer MISO schedule + TB lessons
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2362 (`c43e9cec`); SHA-256 `06d60fb9ce68745db554dc2529a73922372d2b798be93f8a0e3374f8a8065c62`.
- Result source: L2363 (`9b1cdb20`); SHA-256 `5584b6ca2f9089e0f27b175dff04c6716d00024432cc84b7eb9e1002eecea65a`.

### 2026-11-10T01:54:44.927Z — rlm.harness.update_memory

- Entry: `g204-c128-spi0-context`.
- Title: G2.04 C128 SPI mode 0 + mode 3 @1 MHz full-duplex: BOTH PASS (native + chipsim + checker); pin_cmd map, mode-3 deltas, peer MISO schedules, TB lessons
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2467 (`390d9620`); SHA-256 `39e3dba19bad0f9e6052b7cf7603904a6d457236e6cc573b23d22c139a78a43e`.
- Result source: L2468 (`ba7ab5b1`); SHA-256 `5293f0207a5f1b994caa9ebec3e6b82b6008ff4067d75b1c0f4d11429436164a`.

### 2026-11-10T03:07:37.515Z — rlm.harness.create_memory

- Entry: `g2_04_c128_i2c_100_400_khz_context_pass`.
- Title: G2.04 C128 I2C 100/400 kHz context (PASS)
- Outcome: success. create_memory returned HarnessEntry before an invalid await raised TypeError; matching local entry creation timestamp confirms the persisted side effect.
- Call source: L2666 (`2db3f7e3`); SHA-256 `9c37e156932dcfbfe9823fdf18b36611f9ab837fb7833dd1c85717bd1c3140d2`.
- Result source: L2667 (`7f6bae9a`); SHA-256 `52e639910c3b82024cd922c1a477a8bc8dd6adbb6f3d82bdda78141f9af93fb4`.
- Metadata corroboration: `g2_04_c128_i2c_100_400_khz_context_pass`, created 2026-11-10T03:07:37.515096+00:00, updated 2026-11-10T03:07:37.515108+00:00, version 1.

### 2026-11-10T03:09:01.054Z — rlm.harness.delete_memory

- Entry: `g204-c128-spi3-context`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2683 (`09cd7180`); SHA-256 `e1c1c4ddafcf04dbde3aef160654989a9e14dfe1243eba40cb20e835c6ad52be`.
- Result source: L2685 (`096989e5`); SHA-256 `87e5ffdf4ecc653d91f2619fb5142fea3aed8fe11f70dcc3db796d0a71f50916`.

### 2026-11-10T03:09:01.054Z — rlm.harness.update_memory

- Entry: `g204-c128-spi0-context`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2683 (`09cd7180`); SHA-256 `e1c1c4ddafcf04dbde3aef160654989a9e14dfe1243eba40cb20e835c6ad52be`.
- Result source: L2685 (`096989e5`); SHA-256 `87e5ffdf4ecc653d91f2619fb5142fea3aed8fe11f70dcc3db796d0a71f50916`.

### 2026-11-10T03:09:34.343Z — rlm.harness.update_memory

- Entry: `g204-candidate-c-c128-context-session-state`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2689 (`b6ca2b6c`); SHA-256 `7e2bb74798c661172fa206adb656b0eb95b44a38ad9d33ad177877bfa3ba49d3`.
- Result source: L2691 (`edca1bce`); SHA-256 `facd82e0c36d547b0f64f3da360f0da91b6d07aaff138478b4bae159b0eea69d`.

### 2026-11-10T05:30:17.657Z — rlm.harness.update_memory

- Entry: `g204-c128-i2c-extended-tests-session-state`.
- Title: G2.04 C128 I2C extended tests (RS/stretch/NACK) ALL PASS + config overhead documented (protocol-emulator-asic/g2.04/i2c-extended)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2940 (`9030c05d`); SHA-256 `c0459bad5f2f7abcc1335b2a12aa7980b20ac47fb377f2e2854275192f77f1ab`.
- Result source: L2942 (`6aa2bc25`); SHA-256 `a158eb077b254de32d779fb34a5c0031d834b873dfd071538ac0bbf30e67077c`.

### 2026-11-10T05:31:14.557Z — rlm.harness.update_memory

- Entry: `g204-candidate-c-c128-context-session-state`.
- Title: G2.04 candidate-C C128 session state: all acceptance items evidenced (baseline + extended + config overhead)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L2950 (`a8ed87a4`); SHA-256 `f8aff9379654e0741721865aad8c10876ee3ebefb7d277f0987b196beceebd5f`.
- Result source: L2951 (`327447f0`); SHA-256 `d0c72c98d665a913c757862680fb3fd4ed4a35788f29c5f01780d086c9d24217`.

### 2026-11-10T08:07:43.048Z — rlm.harness.update_memory

- Entry: `g205-candidate-core-synthesis-session-state`.
- Title: G2.05 candidate-core synthesis: all 3 candidates synthesized (8x4); C128 full PnR in flight
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3421 (`9eb613b5`); SHA-256 `85a8c4a14c955c967a71971eef17c4b09f7d9e6ca4dc6d916d00cac3cc557a55`.
- Result source: L3423 (`5478cc64`); SHA-256 `b1f591611ed82277921bd5713ec3c3504dccada81fd8ef4eab5174d57a2da528`.

### 2026-11-10T09:20:47.884Z — rlm.harness.update_memory

- Entry: `g205-candidate-core-synthesis-session-state`.
- Title: G2.05 candidate-core synthesis COMPLETE: 3 candidates synthesized (8x4) + C128 full PnR zero-DRC clean STA (Magic DRC cross-check in flight)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3479 (`7b1e162d`); SHA-256 `98846b4d5e19cb813fa920a2ca98fca8e31cef698029de98f17ea77fc55055cc`.
- Result source: L3480 (`6777702c`); SHA-256 `4f204573a1bb7dff04f7c6a9904fce89b870a02a251aae9e67e555f40af077fe`.

### 2026-11-10T09:35:07.918Z — rlm.harness.create_memory

- Entry: `g2_06_comparison_provisional_selection_complete_c128_selected_20_mhz_256b_ff_sto`.
- Title: G2.06 comparison + provisional selection COMPLETE: C128 selected, 20 MHz, 256B FF store (draft ADR-001)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3535 (`f501773b`); SHA-256 `966ca6a6de325f8b13be727135c0d9a45514c3bc88de474db0ce86f4616f6610`.
- Result source: L3537 (`3bfe8785`); SHA-256 `c08cfc86b6aeb8fd8fd4da2436af5fc98ec2e7b473c4fed7e5b4cf44921e24d9`.

### 2026-11-10T09:49:17.776Z — rlm.harness.create_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: G2.07 review record + arch spec + op/config contract delivered (v1.0-draft baseline); G2 gate awaits owner decision
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3586 (`a7b94fbc`); SHA-256 `1f69b3f42f941912ff96ca75a8b76d29cb3586be8179d8eece7c30f6a68e1987`.
- Result source: L3588 (`c7fe1651`); SHA-256 `eda9ec2c16fdc299684269b2d5b148871f0101a182b6e901b9795bf840d47249`.

### 2026-11-10T09:51:39.540Z — rlm.harness.update_memory

- Entry: `g204-candidate-c-c128-context-session-state`.
- Title: G2.04 candidate-C C128 session state: ALL G2.04-G2.07 work evidenced; G2 gate presented for owner acceptance
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3595 (`717112d2`); SHA-256 `5b8e63389ea7a571e8552efe23ac6007849318eed89e797d1e69bf382bf9d363`.
- Result source: L3597 (`c62798cc`); SHA-256 `78ad0cff838c336d8fc4315d07fd49957884df5ffa67bebd82c7a0637ed3fa8f`.

### 2026-11-10T10:02:45.861Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: G2.07 baseline deliverables v1.0-draft + C128 full PnR CLOSED (Magic DRC 0 errors); G2 gate awaits owner decision
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3622 (`3791b97e`); SHA-256 `1145a348d5e28091b5cd0c4bc2106333735cf1d8588f2db3e9e56b98a762eda9`.
- Result source: L3623 (`7d55dfa3`); SHA-256 `1e4ac1f9953a2535894b389a411d8b37b831986b5fe7b04fabdd801c68cce4cd`.

### 2026-11-10T10:15:04.473Z — rlm.harness.create_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: G3 entry plan: stage facts, 7 WPs, mapping to existing G2 C128 assets, first actions (awaiting G2 gate acceptance)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3697 (`a5d6f792`); SHA-256 `399f0bf5d46b0f716f44393e2dc9d362eb457e246954fac669b827fa7451f7c0`.
- Result source: L3698 (`e3435f55`); SHA-256 `06430afb0f9cdeb79b7d565df1825d5b72df43d1c430bf0114c39b32e4367254`.

### 2026-11-10T10:16:31.671Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: G3 entry plan: stage facts, 7 WPs, mapping to G2 C128 assets, confirmed RTL behaviors (awaiting G2 gate acceptance)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3703 (`a8ffc501`); SHA-256 `ef082c57f8e790bd0b749f44ec6708a90463325a2bfa9c378f6e7e031c9e07be`.
- Result source: L3704 (`0b237ed6`); SHA-256 `1b3dcab07e810022232e670c3f57ec591fd1238a0cb456cf0ec3d555c0f5b51f`.

### 2026-11-10T10:21:39.870Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: G3 entry plan: stage facts, 7 WPs, G2 asset mapping, confirmed RTL behaviors (awaiting G2 gate acceptance)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3730 (`5e78d04b`); SHA-256 `51d44fdc1019f1079122d29c2519f875f01bee25f1aca03bb974adabb8975297`.
- Result source: L3732 (`3e49a66b`); SHA-256 `1f3dcfbe8b8a3fa28ff7e7f4062478f4facbda82c0536b439a301082e08e5b88`.

### 2026-11-10T10:23:12.486Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: G3 entry plan: stage facts, 7 WPs, G2 asset mapping, confirmed RTL behaviors (awaiting G2 gate acceptance)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3742 (`e0895afd`); SHA-256 `1344e728c522cb99fd22e69f5b350978613b8124f061ada094a7e0ee8637da59`.
- Result source: L3744 (`62ecde8f`); SHA-256 `0c1c4112ba7ed19c09a620ff786880c3783e55fc227ccbf69924e0171237064e`.

### 2026-11-10T10:32:51.769Z — rlm.harness.update_memory

- Entry: `g2_06_comparison_provisional_selection_complete_c128_selected_20_mhz_256b_ff_sto`.
- Title: G2.06 comparison + provisional selection COMPLETE: C128 selected, 20 MHz, 256B FF store (cost erratum +8.0% vs B64 corrected); G2 gate pending owner
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3794 (`3dc7e666`); SHA-256 `23da580d801ceb6ac36440b216f59a0e9f1b6611b143daa9f42b198157e39c90`.
- Result source: L3796 (`90da0c91`); SHA-256 `08f2c6dc100d185100e45c50d02421c2cc4bbc41da13bb946f46de95343b33d2`.

### 2026-11-10T10:53:21.574Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: G2.07 baseline v1.0-draft DELIVERED + spec verified vs RTL (7 corrections applied); C128 full PnR CLOSED; G2 gate awaits owner
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3885 (`575da13d`); SHA-256 `c0358e31007d59034e83c2bbf1a284b0468faf84a22f0183d63c9e108de2e026`.
- Result source: L3887 (`8ba8fc18`); SHA-256 `8f719fa3502af759d67bfabd54a115fb61fad8404bb7057a85e4d86d69a8728f`.

### 2026-11-10T11:08:08.418Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3934 (`0a362088`); SHA-256 `5bc14d24639ff574ec118b9002ed75779c55baf6d6b91cacd73e7171ea67e62b`.
- Result source: L3935 (`6f690dc4`); SHA-256 `06a99d5460722ae9d048e487dcf91b117ebb5b0254ed445a9023d851a3219c47`.

### 2026-11-10T11:19:01.593Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L3978 (`64167ed9`); SHA-256 `49c1ac99e4dde0497229f751c3a0b3b0160948bb22b40a70b5eb0ac34a4ce691`.
- Result source: L3980 (`4399d62c`); SHA-256 `66d64913020fdbfe38ddb83c6ddfb47951297a645f2312198cf1ed64c7a382c6`.

### 2026-11-10T11:37:53.532Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4067 (`55c4bf88`); SHA-256 `897da0efa47cf5857d2c739b68b007390bcc0b830bcca4a46f361d5d88a05d77`.
- Result source: L4068 (`fd22c2dd`); SHA-256 `872cb536156ecc9c66dc68b4ade9cf29438f537cdc9c011699fbb7c356961611`.

### 2026-11-10T11:45:37.238Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4115 (`733dae12`); SHA-256 `750378f850764abe2e5f985371395301d52d04a97b047cb18d66fa86c749232e`.
- Result source: L4117 (`49593398`); SHA-256 `a90422c9573f7636200278b6167413519605b233776d6c926ef2827ec6ad575f`.

### 2026-11-10T11:59:10.225Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4170 (`637276b6`); SHA-256 `70fdcd01bc8474567dd25f77c1035d299b060f55111bd16c369c847e25348a15`.
- Result source: L4172 (`12311fd6`); SHA-256 `816b53c4500b93cdf830e6bc889731eb64026504e80f0b077bd58f92abd57b7d`.

### 2026-11-10T12:11:24.886Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4201 (`50939282`); SHA-256 `50598a78d498e9c8440fa66b6d0194dd860e48a80e74e365b398e9b38e8cb2f7`.
- Result source: L4202 (`ff57a9f2`); SHA-256 `eec98203b86f28167e4d358c7cc8871b91b7c8d2de276f9966853bde07849242`.

### 2026-11-10T12:20:49.221Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4245 (`9d6d64ba`); SHA-256 `1e654ebc7ec24fb7f631754830391996ce6d6522c449780a42462ab8211e8502`.
- Result source: L4247 (`74ecf0fa`); SHA-256 `0c800bd7f0d59a784d2109132dd88442586d292a96b34b1a0371ab4bb4ca93e1`.

### 2026-11-10T12:46:05.596Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4363 (`04ae863c`); SHA-256 `3b246afe6606f4345aaf4726c467e2a8cbb2cfb2e6a2930df777f8c8c771fb66`.
- Result source: L4365 (`9e006b08`); SHA-256 `8bbaf1e73001e7a3f2d821d44615051657037b72c34054ef974ccf4a3b89a83a`.

### 2026-11-10T12:47:42.423Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4375 (`c597ea99`); SHA-256 `ec1ec1ee7f13bf7f50215c8a7e182b3503237d77303961a3b615f9b687c7b474`.
- Result source: L4377 (`0b98826a`); SHA-256 `275edf1cb95cb8f5740006ba59930407b1313fdf0bc1f64a928a9905c39e5e30`.

### 2026-11-10T12:57:20.954Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4413 (`b158ef8d`); SHA-256 `abc4e91612d4f031608299ee4e26230d2f1147b518a41eb5b802825e1f67cc13`.
- Result source: L4415 (`98c18a67`); SHA-256 `221dc6ea47288b02a876925a677d695e18c0daccc909f065e989be995b44c09e`.

### 2026-11-10T13:16:40.449Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The first update completed and its marker was printed; a later assertion prevented the second update in this block.
- Call source: L4477 (`2f6d1fb9`); SHA-256 `03137d8f9fa844ec2bad848a0d64f86962e3ca3847483175a08d4125ee9ac8e2`.
- Result source: L4479 (`ffd34fbd`); SHA-256 `0cce9bbb1d47710f02f4a92a77530ee877587aa8de74ce3fd40799f0569a0e10`.

### 2026-11-10T13:16:54.692Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4480 (`65fc3a6b`); SHA-256 `77c08843970cc83cc8cf8ec0f87edc3760f4931ef89079bc865278d434f666ff`.
- Result source: L4482 (`2cc4d657`); SHA-256 `435618e7b123f1f8191347a5df72fa9304750c04b26cd6edad4f1de8e297dde0`.

### 2026-11-10T13:33:13.835Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4519 (`f47bc391`); SHA-256 `3dc872772a9a14324d7d668375fc84d3b4ccb64871f20cf894fcb87793fee094`.
- Result source: L4521 (`c0b62ae8`); SHA-256 `87873a8fcd56a598b00a9596400430da946196045eba2aaa8011c9b794b9b93e`.

### 2026-11-10T13:33:13.835Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4519 (`f47bc391`); SHA-256 `3dc872772a9a14324d7d668375fc84d3b4ccb64871f20cf894fcb87793fee094`.
- Result source: L4521 (`c0b62ae8`); SHA-256 `87873a8fcd56a598b00a9596400430da946196045eba2aaa8011c9b794b9b93e`.

### 2026-11-10T13:47:46.661Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4588 (`44dcf39f`); SHA-256 `f63d8f1dd1996281ca1d663834d52fa413e9375057a0e05fcda4dc5457c8f407`.
- Result source: L4589 (`1ad08efc`); SHA-256 `4de6aedcf8844cec2c0dec71acf499edeb63f763a4f7b394db9e0b6e62684033`.

### 2026-11-10T13:55:03.969Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4621 (`70dd65e9`); SHA-256 `381e53a28a5106c3086caec47376c632f190c36318b795a1b138cfdd7d2d45af`.
- Result source: L4623 (`946dd253`); SHA-256 `bae9c376b1fe05fc1ffff44f830661931b2d5239f19f3e1fa0b537b6ca87295d`.

### 2026-11-10T14:08:17.899Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4667 (`7ad26e8f`); SHA-256 `0eaf8afb97b71aa6ae8e0110fb29acec0e0dd10896ed29f78f46bb0bb36f4bdd`.
- Result source: L4669 (`05d399da`); SHA-256 `7d3409600197b67dd2b4da457986a57ed4eaab0d143695aaf7a8c7e4f2279725`.

### 2026-11-10T14:19:17.129Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4685 (`553c2e3e`); SHA-256 `31aaaeefcd542bfb7920f75001284fa9cebe1e0970bcfbdca39742bccb3908d1`.
- Result source: L4687 (`710b4386`); SHA-256 `4e0c993c28d6ba2614f9569c050c51b34ca5c8dbfda814df85cc5a54e9450402`.

### 2026-11-10T14:28:19.173Z — rlm.harness.update_memory

- Entry: `g3-prep-complete-audits-clean-gate-blocked-runbook-ready`.
- Title: G2 gate Blocked; pre-gate state complete; resume = recheck gate then runbook (do not re-audit, do not start G3 early)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4752 (`230ffbd8`); SHA-256 `482f73b4aad6b4c3abcc55ca8031ba19bd211aa9028ae7dd7bd347734307a21c`.
- Result source: L4753 (`f58cda26`); SHA-256 `d47890e53f67125dd1bdbec6d3a55300580c02265584403fe35be94806c202d6`.

### 2026-11-10T14:37:50.577Z — rlm.harness.update_memory

- Entry: `js-challenge-g201-session-state`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4806 (`e7b5c629`); SHA-256 `13021711ba4efd2f711f606b4ba8ab95f5b617751a0a6378c92e0d0a6e33f110`.
- Result source: L4807 (`ff66a606`); SHA-256 `a765e31f343738751ca463ffc08dcb9b086c9196bb868378f7a95b5b7c5525e8`.

### 2026-11-10T14:37:50.577Z — rlm.harness.update_memory

- Entry: `js-challenge-g201-final-grant-preparation-checkpoint`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L4806 (`e7b5c629`); SHA-256 `13021711ba4efd2f711f606b4ba8ab95f5b617751a0a6378c92e0d0a6e33f110`.
- Result source: L4807 (`ff66a606`); SHA-256 `a765e31f343738751ca463ffc08dcb9b086c9196bb868378f7a95b5b7c5525e8`.

### 2026-11-10T15:47:49.393Z — rlm.harness.update_memory

- Entry: `g3-prep-complete-audits-clean-gate-blocked-runbook-ready`.
- Title: G2 gate ACCEPTED; G3 executing (G3.01 delegated to g301-suite); owner wants completion through G7
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L6010 (`86c7e5c8`); SHA-256 `cef444150384032443c7a4679222b9f279acdab77909c17f5777e65f991180a4`.
- Result source: L6012 (`f8649c38`); SHA-256 `bf3bb154a95771992328c00aef4b3f142f1cd9b5c2cd749e2cbed60394b7a818`.

### 2026-11-11T02:01:50.966Z — rlm.harness.update_memory

- Entry: `g3-prep-complete-audits-clean-gate-blocked-runbook-ready`.
- Title: G2 accepted; G3.01 in progress (3 family workers on shared harness); owner wants G7 completion
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L6086 (`4b17f2f8`); SHA-256 `d0f24f3a40104042b487e08054ce6fb9f8010f5a049d0e0c9f724aa6fac8f2ff`.
- Result source: L6087 (`4a0d7ede`); SHA-256 `d0db810478bdce1776ad967cbe6aef0e707c89e8d554cbb15c9b7d3f39faa000`.

### 2026-11-11T10:01:08.285Z — rlm.harness.create_memory

- Entry: `g301-harness-contracts-verify`.
- Title: G3.01 harness contracts + verification pitfall (image_bytes flat; verify verdict files, not stdout filters)
- Outcome: success. create_memory returned HarnessEntry before an invalid await raised TypeError; matching local entry creation timestamp confirms the persisted side effect.
- Call source: L6217 (`f915e895`); SHA-256 `64f5b447c0eefd077f5d2b0ec53a858d7706038c90ade493d239d110d7306485`.
- Result source: L6218 (`3afbe2fc`); SHA-256 `34bbb184f254429b2ce7c9f7ad15ae687f625e932b23d1bfd099b7337afafab0`.
- Metadata corroboration: `g301-harness-contracts-verify`, created 2026-11-11T10:01:08.300243+00:00, updated 2026-11-11T10:01:08.300295+00:00, version 1.

### 2026-11-12T06:27:49.849Z — rlm.harness.create_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + chipsim instruction
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L6514 (`25d1d577`); SHA-256 `9f37e65921724c4feafa440b7ab6731d2f2be7a8b5e73771d3f144f17fa240b2`.
- Result source: L6516 (`f6fbd76e`); SHA-256 `70cbe45b61766d3fd7741342734fa1d23c4753d127da8653372eee0d28c0b7c3`.

### 2026-11-12T17:00:58.543Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + chipsim instruction
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L6647 (`80811008-56cb-4423-af77-73be094e1fbd`); SHA-256 `273af537045336ff540609958deed96055624c9326f385519e482dc868a5042c`.
- Result source: L6648 (`580a3394-77c2-4747-b06d-34e4bdb5713e`); SHA-256 `734a44af498a71d6570d37e19464bf9a23e014b7987d8ab779f03d794dd1ffac`.

### 2026-11-13T18:03:35.420Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + G3 state after pause/resume
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L6764 (`3c3facc3-a9f3-4507-9351-981b685c35a4`); SHA-256 `99dee7fb58aa44fb32ef03609b76ef9dae60daa80e8df3af0a836d3413bd68fa`.
- Result source: L6765 (`44f6ab04-a0a3-4cf3-84ab-d7930ce57dfc`); SHA-256 `70e6092d14c5713a7016b1425a39ed6b06eb29877808fe2a3a7241e95309648b`.

### 2026-11-14T01:12:09.758Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + G3 state (G3.04 closed, G3.03 in build)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L6814 (`a4893cb2-7f0d-45c8-b2f9-f529326c3ac4`); SHA-256 `21338cd1c6c0c036f64a50e64aa95ab5b4daec3147a8eba63890b43050ae18b2`.
- Result source: L6815 (`3218858b-b282-480d-ab96-9c270bb35799`); SHA-256 `a0379aadd1b9f19ee8078f97c785740003bbd50ee0ebb7a1893d1c9305c0edb4`.

### 2026-11-15T08:26:31.852Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + G3 state (G3.03 closed, G3.05 next)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L7867 (`4d7cab79-596e-4c4c-b47d-90095393c6b4`); SHA-256 `a69e0e1437376e48803eec3857ef86680457d319bf3a4e453093b1df6c07c15e`.
- Result source: L7868 (`3a25b6ab-b1d1-4f29-a6c9-4aaee83a52b9`); SHA-256 `3bd68dbbe0e601bc117d130602f081f44ea994b6996930201d877f60c486b646`.

### 2026-11-16T16:30:13.070Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + G3 COMPLETE, G4.01 next (B16 revision)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L8830 (`6b126a9f-abc3-476f-b715-429a78819d4a`); SHA-256 `d9ff70361e3ef179bf98680c200a591ca64a9e5cc76fa5eb435827b7b15707fa`.
- Result source: L8832 (`54fb2725-9e8f-4352-9169-2330c1073e03`); SHA-256 `ecf16f9d13db2b18a87f20ed4ca106e52443584d2a82b21d259e0046ca373c0f`.

### 2026-11-16T17:36:54.940Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L9073 (`88abcad5-d356-4922-a019-19405a67c20e`); SHA-256 `dadb79837a73e9ff4c8cba818ff9dbe07a399303b531e11e42d7d3b6683bff0b`.
- Result source: L9074 (`3c28df48-e548-40dd-8e21-a418076810a1`); SHA-256 `7581073bb4c849b7e51dc25c1410cd364363f28f5010dcffa611f2e4f1fdefb4`.

### 2026-11-16T18:58:58.227Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: unknown
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L9444 (`9c5aa8d3-317e-4844-b1df-17a152f3e938`); SHA-256 `0880d80351697c52be0db000c31994dfa3408f5844488e2cbab1a880dc760840`.
- Result source: L9445 (`2ae23932-5768-41fb-831b-1f363aed25bd`); SHA-256 `38a4dc9a9ddea6b6645ed91e6de7d6f97a2ff7523e0bf20dbc6bde6739ed4143`.

### 2026-11-16T18:59:41.177Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: work repo + G4.01 COMPLETE (10/10), G4.02 SPI0 next (B16)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L9449 (`eb086313-dae9-4a24-8e56-019ee857f7b3`); SHA-256 `ab8959c71bb5943666bbda485dd8586fcda9f2508af91f9e2b9f5e882e24a438`.
- Result source: L9451 (`28e2919b-5b77-4112-ad7c-9a360cbe7464`); SHA-256 `1de852c15dfdff7724dbbd0a03a8254067fdcc77279e218c7b28775cffebad73`.

### 2026-11-16T21:05:50.072Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: G4.02 SPI0-3 COMPLETE (8/8), G4.03 SPI3 next
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L9761 (`3cdd8144-bf6f-47b3-9a80-1774f6281f3e`); SHA-256 `2c627cfb59a98238519dea21bf44ca086b986b67a06db89cb3346692754a0c1d`.
- Result source: L9763 (`6b71fb11-944f-4cfb-9508-571bb9d58563`); SHA-256 `4a1ea57c6a4e0236da858201399e2bff6659dd6440d46914f0791dd84b716637`.

### 2026-11-16T21:06:11.853Z — rlm.harness.update_memory

- Entry: `verilog-toolchain-quirks-local`.
- Title: Local Verilog toolchain discovery and prior testbench pitfalls (general, v9)
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L9768 (`b846f164-8160-4c4d-8fde-19c990ba489f`); SHA-256 `d78edf8d70afe63a708233f19e539e1ed05c7c95c4af2f3f43de2c73973b5075`.
- Result source: L9769 (`f5888ffd-ecb8-4a7b-b895-fcd29e795bcf`); SHA-256 `19a2d45542e45f58d539380f2c4b0a128b4a4d3809302b971d52274128f98ca4`.

### 2026-11-17T05:14:23.851Z — rlm.harness.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`.
- Title: JS-ASIC qwen session: G4.03 I2C COMPLETE (10/10), G4.04 next
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L10522 (`f909bc44-a563-42d3-b6ff-f2122b61aa2e`); SHA-256 `acaeca92931d50fe85e18b8bed492e21303a33bb686b02c80b6ce0dd152f595f`.
- Result source: L10523 (`bf837321-18b5-4c86-b53f-b303090c9161`); SHA-256 `94cb6aad7e64024988c21ad8002bc6c4b07acb030db99abaf3f2415b98c19937`.

### 2026-11-17T10:01:20.844Z — rlm.harness.create_memory

- Entry: `asic-qwen-always-repo-notion-push`.
- Title: ASIC qwen: always persist local repo and Notion and push
- Outcome: success. The tool block reached this API call and returned without an exception; result markers or subsequent execution support completion.
- Call source: L11261 (`497c6b88-23d1-4051-8fa9-5b99b16de73d`); SHA-256 `f85bfa8ea984f65b27e7db019be95aa0ed73190efbd51d4c81fbcb3d41527bf4`.
- Result source: L11263 (`e3c5ac83-4352-4a11-ac9f-b9f14a3fb439`); SHA-256 `029e439e3d638a07fe45510e101bb88c471a079c797d2ab31dd77595c0435148`.
- Metadata corroboration: `asic-qwen-always-repo-notion-push`, created 2026-11-17T10:01:20.848240+00:00, updated 2026-11-17T10:06:07.214070+00:00, version 3.
- Already summarized by stable memory ID in `docs/session-events.md`; do not duplicate the canonical operation.

### 2026-11-17T10:02:29.056Z — rlm.harness.update_memory

- Entry: `asic-qwen-always-repo-notion-push`.
- Title: unknown
- Outcome: success. The conditional update targeted an already created exact entry; the completed tool block and later version-3 metadata support this intervening version-2 update.
- Call source: L11271 (`fc556500-98a6-4af9-9b6e-a00de8a58920`); SHA-256 `3bc717a9d1dabfe413e038f3c6ff3de1ad150d558b254456b12ef61cdd1e08d1`.
- Result source: L11274 (`f2c2fe22-e4bc-45d7-8713-7a418cd13ca3`); SHA-256 `12002dd0a8556c53062bf5af9adcbc22b42f86005286d97cfe873b10a2ac7479`.
- Metadata corroboration: `asic-qwen-always-repo-notion-push`, created 2026-11-17T10:01:20.848240+00:00, updated 2026-11-17T10:06:07.214070+00:00, version 3.
- Already summarized by stable memory ID in `docs/session-events.md`; do not duplicate the canonical operation.

### 2026-11-17T10:06:06.902Z — rlm.harness.update_memory

- Entry: `asic-qwen-always-repo-notion-push`.
- Title: ASIC qwen: append progress in LOCAL repo and Notion
- Outcome: success. The update completed; current entry updated_at metadata matches this tool-result interval.
- Call source: L11309 (`c68fd2e2-9878-40ca-a419-2e38caf6194f`); SHA-256 `ddeef3e730fd5dfaa1ac9fb1bf8283829f2dfaf6e32024b4795daf8c746c0ad8`.
- Result source: L11311 (`45d9c633-80c1-4287-baf6-4a9298fb476f`); SHA-256 `aadad856052cefd1ac0255d7b44232ecbac49671dc7d9a866a9df77800524952`.
- Metadata corroboration: `asic-qwen-always-repo-notion-push`, created 2026-11-17T10:01:20.848240+00:00, updated 2026-11-17T10:06:07.214070+00:00, version 3.
- Already summarized by stable memory ID in `docs/session-events.md`; do not duplicate the canonical operation.

### 2026-11-17T10:06:55.427Z — rlm.harness.create_memory

- Entry: `asic-qwen-harness-events-tracking`.
- Title: ASIC qwen: log refinement and compaction events
- Outcome: success. The create call completed; current entry created_at metadata falls within this tool invocation/result interval.
- Call source: L11313 (`5300f3a6-221c-401b-af8e-f85b347c2d5f`); SHA-256 `8a3e65093b1c274e78bac0641be160af85af0c34da3c97a36e51b94bb6396477`.
- Result source: L11315 (`58c1ea03-204c-42fc-8457-2ac44aed3a91`); SHA-256 `a1fe56ecd8f83261fe9a591a797f258e29029f2e65e614f6fff70af556b468e8`.
- Metadata corroboration: `asic-qwen-harness-events-tracking`, created 2026-11-17T10:06:56.070882+00:00, updated 2026-11-17T10:06:56.070920+00:00, version 1.
- Already summarized by stable memory ID in `docs/session-events.md`; do not duplicate the canonical operation.

## Failed API attempts

These five attempts are not successful edits.

### 2026-11-09T22:29:23.555Z — rlm.harness.update_memory

- Entry: `g204-candidate-c-c128-context-session-state`; title: G2.04 C128 UART TX 115200 PASS (native+chipsim+checker); C128 cost model + lessons
- Outcome: failure. RuntimeError: local harness store unavailable.
- Call source: L1813 (`5a005fff`); SHA-256 `7f5ec8dfd183b628d28348fc7bd7f1eb4e910c8bf7f295386f62fc4503266dc7`.
- Result source: L1814 (`ddff92c6`); SHA-256 `91758b5b4e6fa3a1789e9276f3fe55c9f9c09b42777beed597f023fe5d6c4693`.

### 2026-11-09T23:30:17.406Z — rlm.harness.create_memory

- Entry: `g204-c128-uart-rx-context-session-state`; title: g204-c128-uart-rx-context-session-state
- Outcome: failure. ValueError: entry already exists.
- Call source: L1994 (`4ff5ea55`); SHA-256 `7f137a4ebc09d49a87fa57ab8486d24b39010bb0001036225ab33f3a03a97618`.
- Result source: L1996 (`10636ee9`); SHA-256 `a46caa4ea1bb55c28240e970ee714ec0cc6dfdc9426ab8a95d23985ca3b1859e`.

### 2026-11-10T03:07:46.629Z — rlm.harness.create_memory

- Entry: `g2_04_c128_i2c_100_400_khz_context_pass`; title: G2.04 C128 I2C 100/400 kHz context (PASS)
- Outcome: failure. ValueError: entry already exists.
- Call source: L2668 (`fdd81ecf`); SHA-256 `64c0e36c6c08242dcaa9ec30c6972a23dc2cc4c7292c5310c4901626f7872655`.
- Result source: L2670 (`9fb66cc8`); SHA-256 `f120fb379fa1faf0cbfc3ec655ae05ec44468b8952ba1d2d2be635425340d197`.

### 2026-11-12T06:27:25.307Z — rlm.harness.create_memory

- Entry: `unknown`; title: G3-G7 session work repo is protocol-emulator-asic-qwen
- Outcome: failure. RuntimeError: local harness store unavailable.
- Call source: L6512 (`ddfd3c75`); SHA-256 `66410cea9f08eba390e98de77b71820b4265ca3211792c4abfa963001069d047`.
- Result source: L6513 (`9a831824`); SHA-256 `5f7effbabc2f76778b5883174dce98f738185edb05e7b21cb5d08a5b9601145b`.

### 2026-11-17T10:01:08.314Z — rlm.harness.create_memory

- Entry: `always-repo-notion-push`; title: Always persist progress in repo and Notion; push commits
- Outcome: failure. RuntimeError: local harness store unavailable.
- Call source: L11258 (`f94ff685-8c0c-4169-9387-63faba98358e`); SHA-256 `8f99ad93eb887a3772a5642466f75d39ae31e7e4f183f70e47811f4c4899b4be`.
- Result source: L11260 (`deda4946-cd0f-461a-9897-b5adde8f5a4d`); SHA-256 `f981a79ff863cce79f07ba885b80e5695de8e101b2c0a6d8f2e609b7242d85b9`.

## Call sites not executed

The enclosing tool block failed an assertion before these call sites. They are not edits or API failures.

### 2026-11-10T12:46:35.768Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`; title: unknown
- Outcome: not executed. An AssertionError occurred before this call site. No edit is established for this site.
- Call source: L4367 (`7c6593aa`); SHA-256 `0772c2f66b07714b663e40ff33099ec35cda2e422d6336edc6d06f56fca41c4e`.
- Result source: L4368 (`eff66787`); SHA-256 `a8ec63965a57a6b8920d4130cc3508842ee14d7ce0d7a6790b6b38cab2db6fb1`.

### 2026-11-10T13:16:09.129Z — rlm.harness.update_memory

- Entry: `g3_entry_plan_stage_facts_7_wps_mapping_to_existing_g2_c128_assets_first_actions`; title: unknown
- Outcome: not executed. An AssertionError occurred before this call site. No edit is established for this site.
- Call source: L4472 (`f31804bb`); SHA-256 `e0d4c5829ffb6761ad4030ec35749b262f293819e2c0ea1ccb5fd8c31db9d57d`.
- Result source: L4473 (`1a2ec9b2`); SHA-256 `4a1b77b6cba64e407a00672b1f6af7555f5997a305b30cc6ed2231e94a3cb826`.

### 2026-11-10T13:16:09.129Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`; title: unknown
- Outcome: not executed. An AssertionError occurred before this call site. No edit is established for this site.
- Call source: L4472 (`f31804bb`); SHA-256 `e0d4c5829ffb6761ad4030ec35749b262f293819e2c0ea1ccb5fd8c31db9d57d`.
- Result source: L4473 (`1a2ec9b2`); SHA-256 `4a1b77b6cba64e407a00672b1f6af7555f5997a305b30cc6ed2231e94a3cb826`.

### 2026-11-10T13:16:40.449Z — rlm.harness.update_memory

- Entry: `g2_07_review_record_arch_spec_op_config_contract_delivered_v1_0_draft_baseline_g`; title: unknown
- Outcome: not executed. An AssertionError occurred before this call site. No edit is established for this site.
- Call source: L4477 (`2f6d1fb9`); SHA-256 `03137d8f9fa844ec2bad848a0d64f86962e3ca3847483175a08d4125ee9ac8e2`.
- Result source: L4479 (`ffd34fbd`); SHA-256 `0cce9bbb1d47710f02f4a92a77530ee877587aa8de74ce3fd40799f0569a0e10`.

## Invalid top-level API attempt

### 2026-11-16T16:30:08.450Z — rlm.update_memory

- Entry: `js_asic_qwen_session_work_repo_chipsim_instruction`; title: JS-ASIC qwen session: work repo + G3 COMPLETE, G4.01 next (B16 revision)
- Outcome: failure. AttributeError: rlm has no update_memory attribute. This was not a successful rlm.harness operation.
- Call source: L8828 (`1383f543-49ac-4282-b7a6-32b62b7c70ea`); SHA-256 `e5038549d3609c93484d5c6d6c3f1c81c0c7fd87c60d3bc9a4e29ac6a613092f`.
- Result source: L8829 (`2f7159d2-ae5d-4f21-9409-debd4e05c999`); SHA-256 `6382e863ab17cf02077cd4d26798f8849cae35c14ebdbd690441b3e9dd66ba7e`.

## Limits

- The same fixed parent-session prefix is used as the completed-event ledger. Later calls, older sessions and child sessions are outside scope.
- Source timestamps mark tool invocation/result, not an invented API-level wall-clock time. Metadata timestamps are separately labeled.
- This is observable direct API-call history. It is not a restored historical filesystem, and it does not claim every indirect mutation is captured.
- No git, Notion, harness edits or new refinement/compaction was performed. Only `manual-harness-edits.json` and this file were written.
- `manual-harness-edits.json` carries stable event keys, deduplication keys, call/result source hashes and outcome details.
