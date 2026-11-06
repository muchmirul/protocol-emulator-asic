# C exact copy-only preparation handoff

All six exact prepare CLIs ran **once**, in reviewed order, each exit0. All C commands ended. No tool-version, assembler, HDL compile, native/DUT or checker command ran. A untouched.

Handoff JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/C/copy-only-prepared-handoff-20261104T091243839602Z.json`  
SHA256 `1058c93a8052dc7b98d304d452e875f18c086519924e59ca3ac1caa90b081ce6`

Authority: designated root `549149b78a956c7a3a63da9ea66d605be6c04c3143f8aa2284174c386a352213`, `GO_PREPARE_ONLY`. Current A/C execution allowed cases remain empty. Proposal `bf16ca96c878e5826e4374870978029819211c43fe81730c049c799b44da0fbc`; runner `972be4a35b20678af8709774ca9a92ec75a68cb53334da0205eff7381b7e2189`.

| Case | Actual inventory files | Actual inventory SHA256 |
|---|---:|---|
| scalar-smoke | 375 | `52137b8845612872bebe7dd0285ce17061984e03280879e1123663355390b3e2` |
| c128-fault00 | 451 | `f2e1095bc3ca7e341f0784d39a90d0a9ec4a822b036868df8cf5953593de1005` |
| c128-fault01 | 451 | `85428b955d7b4b8865439c8a66b4b1fc3af11dbc4596a125f87b518cd28eed65` |
| c128-fault-unused11 | 451 | `00a96136b32c7b67a9836d56906ae74ba75a4945d919ccecbda8346c9a883b4a` |
| c128-runread-gpio | 451 | `11dfc4f842d70d0a77988d1ca56cf4a522efde84c961b582b82afe5b01e3eb81` |
| c128-runread-tx-response | 451 | `b3040a60405a7ac5dabe51f7cb85a526c168f183a259e813b6b3ee535c93ecda` |

JSON includes exact outer argv/cwd/PID/start/end/exits/log hashes, actual inventory/stage/manifest/before-commands/producer+checker plan/tool identity/prepare-claim/root-snapshot paths+SHA+bytes, every actual inventory file and live-original join, selected-role joins, tool resolution/environment and exact fixture data. All2630 actual inventory file bindings and live-original joins matched. Final404authoring source and57tool live/frozen identities/PATH/permissions/resolutions match. Plans equal reviewed static plans. All manifests remain prepared-only, commands`[]`, native`null`; execution claims/checker-start/native outputs absent. Claims preserved. Historical12 success/rejection bindings and four old prepared-only attempts unchanged.

Inactive inventory-bound execution draft: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/C/copy-only-preparation-20261104T091243839602Z/inventory-bound-execution-DRAFT-INACTIVE.json`  
SHA256 `eff72100f0ed5c64690509e1700f95d21b76c0413b97d1de1dd53bd0645f2610`

The draft and outer execute CLIs are **not authority**. Parent must independently inspect actual inventories/plans and separately adopt an exact inventory-bound `GO_SCOPED_DUT_EXECUTION`. First mismatch/nonzero/rejection stops whole C series; no retry/resume/clone of consumed grants. Actual producer outputs must feed public DUT loading; reference image may not substitute them. Known tools are not a hermetic whole host.

No source/HDL/constants changes; Q0. Preparation is not native coverage or acceptance. Historical fault00 remains rejected. WAIT for root direction; no execution.
