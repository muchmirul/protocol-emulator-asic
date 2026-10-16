# G1 independent AI integration review — preliminary

Date: 2026-10-16T03:26:55.733603+00:00
Reviewer: separate AI agent, read-only technical review. This is not independent human certification, owner approval, a gate pass, or requirement verification. No Notion or git operation performed. No existing project files changed. Report only written under /tmp.

## Disposition

**INCOMPLETE — final cross-document review awaits parent notification that workloads.md, interfaces.md and reset-recovery.md are ready.** No confirmed architecture-blocking defect in the four available specification documents alone. That is not acceptance of the missing contracts. G1.02–G1.07 remain for individual owner report/approval; G1.01's historical approval is separately recorded.

## Early findings and actions

1. **Medium / pending contract check — completion-check inputs are not yet established.** `validate_specification.py` declares PASS for bounded UART completion using first-start≤10ms plus an extra10ms cumulative inter-frame allowance. It declares PASS for I2C using162 pulses at20µs plus2ms bus/start/stop guards. These constants must be justified by the final workload's explicit upper-bound contract; bit-rate targets and the current source tables alone do not provide an upper bound on pauses. Otherwise the check establishes only arithmetic for invented assumptions, not that every admitted workload finishes before the earliest99.990001ms watchdog. Action: derive calculations from the exact final UART gap and I2C phase bounds, or state/check those bounds as proposed operating restrictions.
2. **Medium / deferred final review — source and timing correctness not established by matrix completeness.** All26Must requirements have nonempty obligations, assumptions, pass/fail criteria and planned artifact paths. The `sources_resolved` structural check means source keys exist; it does not establish that vendor sections support future wire timing numbers. Action: keep this limitation explicit and perform the source-backed final timing review.
3. **Low / audit clarity — G1.01 history contains old pending/Review language.** `requirements.md` clearly declares it a retained dated snapshot at the top; this is not presently a contradiction. Action: retain the supersession notice in any shortened owner report/Notion copy to avoid revoking the already recorded G1.01 approval.

## Checks actually performed

- Read FINAL-COORDINATION, checklist, G1 and G1.01–G1.07 acceptance snapshots and D07 review policy.
- Read all28 live requirement statements/acceptances; compared planned matrix coverage and priorities:26Must,1Should,1Could. No requirement execution success found.
- Read verification-plan.md, resource-budgets.md (including parent's24+24B staging addition), g1-decisions.md and requirements.md.
- Read every currently present JSON in dated specification evidence; inspected validate_specification.py without running it because it writes an existing report.
- Read resource-source-audit.md. Its G0/tool/source assertions are a reviewed report, not independently replayed by this reviewer. Current dirty user RTL is neither G0's counter nor a G1 implementation and was not reviewed.
- Independently recalculated: core902417.2416µm²; die916213.9392µm²; raw image+TX/RX+host staging1664..2688bits; earliest/latest2M-cycle watchdog99.990001..100.010001ms; maximum combined I2C162 address/data/ACK pulses. No arithmetic defect in those figures.
- Programmability invariant is preserved in purpose, generic-pin intention, whole-system accounting, fixed-hardware hash obligations and post-freeze held-out-case plan. Merely running fixed UART/SPI/I2C blocks would not fulfill the stated purpose.
- New numerical targets are proposals, not measured or owner-approved results. No constants changed by this reviewer.

## Explicitly unreviewed

- Workloads, host interface, reset/recovery and final G1 review record: not yet available at start; await parent notification before final read. Consequently actual UART invalid-stop/gap recovery, SPI CPHA0 and all four peer modes, I2C rising threshold/stretch timing, CRC atomicity, stale frame recovery, image safety and live STOP/reset priority remain unreviewed.
- Protocol source PDF/text technical content and numerical extraction: deferred until workload tables exist. Source manifest/retrieval failures inspected, but no source provenance authenticity certification claimed.
- Current RTL/config/tests/untracked architecture/assembler, G0 raw physical artifacts, hardware simulations, formal/CDC/physical closure, silicon/pad/board measurements and private FAQ original are unreviewed. No such execution is claimed.
- Source/tool audit's linked raw records were not independently traversed. No assumption that a structural PASS establishes these facts.

## Exact phase-1 reviewed inputs (SHA-256 of read text bytes)

Resource-budgets.md hash below is the staging-updated snapshot. Other files may be edited later by the preparing agents; final review must refresh hashes. Inputs used only for record/metadata are not thereby source-authenticated.

| Input | SHA-256 |
| --- | --- |
| `/home/dev/protocol-emulator-asic/docs/g1-decisions.md` | `e9bc878a2a204ad92735955702cae1322fb0d10748dbdd5287f68f5ad918a8bb` |
| `/home/dev/protocol-emulator-asic/docs/requirements.md` | `e30884137640931f4d1389dbb634b0a6d8776f32fc85bc3627216ab1cd89ee95` |
| `/home/dev/protocol-emulator-asic/docs/resource-budgets.md` | `08417f8f55f6d6b1b8b22c2b454b20834c36ed0a989729cd1226dded30c9366a` |
| `/home/dev/protocol-emulator-asic/docs/verification-plan.md` | `232f65387298e2068203b2c28c9c65c4423b2f9840785229a6f2980ed26f824d` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/document-validation.json` | `500b53edac866ddb6d605eb7e708dbdbf2a7d74608ce3a2e7f5bfacde3764ff2` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/notion-input-metadata.json` | `4504bda051f839c888245cd67f465ca6ab3f78f24e7f498a0ef176b523dd1411` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/preexisting-worktree.json` | `6c40b819f8efad8c451ed9fef90f9ed3d65a9581a1cd775b5f047cdbf0c921d6` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/project-bounds.json` | `178a2d06a1a7d7a375c061e14ef98be6843170041b828a5f5c26d1985aeb7bb7` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-manifest.json` | `12aa060116477d555554e5b6ca1d5384e0b19946d9ab10795ab9c5d12e411ec9` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-retrieval-failures.json` | `f1cc690297a8474b3bf28d8d066ab5c38a0d14633369ed8ab2102bfa7bb307f9` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/resource-source-audit.md` | `f8f3797a99f21846338dfd599bb480e57fc512264ba2ffe5711b292a5ab65646` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/validate_specification.py` | `c37e6a7c04c0b96ef0d0e7c79a40a1858f3d9d17570838f0c665194fe9d11bd2` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/verification-matrix.json` | `8e83248e5222f9737bb309ab5f763cdae876c863fa526bcc94b147c6e8339ba4` |
| `/tmp/g1-context/D07.json` | `0056182105dd936f8e14ce91f9e17ce802c8d897f9aa20c577991371d14299c3` |
| `/tmp/g1-context/FINAL-COORDINATION.txt` | `070af0708c61f8e88c0f46158c7305b380c83234e3732cefa562c20e6e1c0b86` |
| `/tmp/g1-context/G1.01.json` | `70fe09afbd3b4631afbe543e41f372a81926d487c0e2edef52e444733df5de5e` |
| `/tmp/g1-context/G1.02.json` | `185c4e0e301d54534df46b828e6918800f426b3049e58421d1c6e19f8cd3e7c5` |
| `/tmp/g1-context/G1.03.json` | `2dea3d97833f1f5b487ac3c66222e816c213c7f876ae18a60fa84ef36a431944` |
| `/tmp/g1-context/G1.04.json` | `e23c93a1fb33f4829f2d0c8bdb24ab7ef2f76d8e1f0bade903e97ed9a5242b0d` |
| `/tmp/g1-context/G1.05.json` | `2a935458dbae22410bd47e5bdf574a5a92ce089787661e08fae9491a98573fef` |
| `/tmp/g1-context/G1.06.json` | `2b498174f4704d31d786bb48d0a7b3275a5172ac4a267beb08b36edb4a13ae4e` |
| `/tmp/g1-context/G1.07.json` | `9d3e3bc0214c99f9e0baca63f18d6fcf85bcb725b40951623f9fce6e6e95fe37` |
| `/tmp/g1-context/G1.json` | `52d2fa6f4f1e05fa16ac84e248fb02505417045d775f566f3fb100ac98ebc96f` |
| `/tmp/g1-context/requirements-live.json` | `233ae2106252d35a0fd7ca6c22fbba47c287053f1fae20e00da0c3f80726c2bb` |
| `/tmp/g1-context/review-checklist.md` | `bd19951c0b1249c36d7d938946944bbecd89ea12d5523393f8c817ded40aade6` |
