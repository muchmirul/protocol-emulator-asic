# Root disposition — two A/C runtime source defects

G2.01 remains In progress, G2 unpassed. Static independent source review found two concrete defects in integrated A/C supervisors, outside the six-scalar initial smoke. No native counterexample has been run. Existing A93/C237 smoke evidence remains true ONLY for its exact frozen hardware images; it is not broad validity and cannot be aggregated with a future corrected source image as if one DUT passed all cases.

## Read sources / evidence
- A 8cd22775c4406ce6b0bdfc98bb29b2e38d0b5c92a94a5fd637311adeaf5a64d7 at candidate-a/runtime/g2_a32.sv, host_count64–71 / reason113–116.
- C a7ddf3e33c13b424a6343851bb2b9e07d1ff0c9cac1d8af24f2b20297cc9c688 at candidate-c/runtime/g2_c128.sv, command_count81–90 / reason345–357.
- Public fixture interface says rx_re is offRUN only. fixture-lifecycle-qualification.md says ALL onRUN host controls reject and ordinary/pending automatic effects veto atomically.
- Exact A/C fields FAULT OP16 permits ONLY11/12/13/18, unused bits zero. Decoder correctly flags illegal00/01 etc; supervisor nonetheless admitted arg as fault reason.

## 1. RUN rx_re omitted from host rejection
A host_count and C command_count omit rx_re, and payload only suppresses read-valid while RUN. A public rx_re=1 alone on eligibleGPIO/SHIFT or q+1automaticcommit edge is silently ignored; action/commit may occur. Expected known independent hostillegal13/globalveto instead.
**Required narrow correction:** add `(running && rx_re)` to supervisor host_illegal in A and C. Do NOT add rx_re to offRUN command_count or invent an offRUN conflict requirement in this bugfix. Leave normal offRUN committed-prefix/invalid-zero reads unchanged; no new state, port, shared payload edit or host protocol semantics.

## 2. Invalid FAULT encoding feeds programmable reason
A admits arg01 through minimumreason and yieldsFAULTO1 instead of13; C arg00 can reset computed13 to0, producing no reject and allowing retirement, while01 can yieldFAULTO1. Such rows are not legal programmed faults.
**Required narrow correction:** admit programmed FAULT reason only when scalar encoding is legal (`!static_illegal` / corresponding shared decoder legality). Keep current activeOLDheld/eligible qualification, distinct staticbounds14 and minimumreason arbitration. Do not collapse bounds14 into encoding13 or change any bounds/valid-FAULT priority as part of this fix. Full-address legality is an independent flag and retains existing handling; this disposition only blocks encoding-invalid programmable reasons, including reserved00/01/highunusedbits. Shareddecoder/ISA/assembler unchanged.

## Verification before fresh native
Independent checker/expected workers derive and freeze concrete public loaded cases BEFORE new native: rawFAULT00/01 (and unused-bit illegal with otherwise allowed reason), RUN rx_re on legalordinaryedge plus q+1pendingTXresponse/RXcommit, prefixretention/realpinrelease/STOPnewfaultpriority. Preserve exact raw bits/producerpatch joins and fixed public schedules, no privateDUTwrites/PC-triggered stimuli. Minimal cases, not exhaustive Cartesian. Scopeguards/actions/postsettledcallbacks fromtime0/VCDthroughterminaltail. Fresh initialscalar rerun under correctedimage too, using unchanged independent sixrowexpectations; do not count historicimage as coverage of newrevision.

A/C implementers may EDIT ONLY their own supervisor and author harness proposals now. They are NOT authorized to compile/native by this disposition. They must document exactbefore/afterSHA/line diff and new actualstateinventory (no newQ expected), preserve all oldattempts. RootGO still requires independentlyfrozenexpected/checker/readiness and exact revisionbinding. Any other materialbug requires separate rootdisposition. Source reviewer remains readonly, reports if furtherissues. B remains unchanged/independentcompactauthoringhold.

Assumptions nominal20MHz/50ns, idealconditionedregisteredresolvedinput; physical/async/fullhostunknown. Constantschanged=[]; noG1numeric/ownersemanticchange/newarchitecture/resetapproval. This is defect repair, not failedconstraintwaiver.
