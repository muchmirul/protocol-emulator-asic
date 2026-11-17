# G1 independent AI integration review

Date: 2026-10-16. Reviewer: separate AI technical reviewer, read-only project review. **Not owner approval, independent human certification, gate acceptance, or hardware verification.**

## Disposition

**Revise before declaring the package technically ready for owner acceptance.** The baseline is well bounded and preserves new programs/protocols on unchanged fixed silicon. Source-backed protocol numbers largely check out. The remaining issues below are observable-contract ambiguities, not proof that the architecture is infeasible. Each is small enough to fix in the specification without selecting an ISA. Owner must still receive the per-step report and explicitly approve G1.02–G1.07 after technical review.

## Findings and required actions

| ID / severity | Exact issue and affected input | Action / acceptance for closure |
| --- | --- | --- |
| R1 / Medium, blocks contract closure | workloads§4.2–4.3 measures UART start/completion “after armed”; interfaces ARM_DATA arms READY and host idle may be unlimited before START. Same word can start incompatible deadlines. | Define all protocol arming/deadline epochs as RUN entry on final START-OK response nibble, not ARM_DATA. Include I2C acquisition epoch. |
| R2 / Medium, blocks contract closure | interfaces§3 latency list omits successful BEGIN_IMAGE; RESET service watchdog refers back to this incomplete list. | Assign successful BEGIN_IMAGE an exact response bound, e.g.16cycles if intended. Count from last request nibble and test timeout edge. |
| R3 / Medium, blocks contract closure | Host response timeout says cancel START; reset state transitions do not say where START_PENDING goes, whether image/arm invalidates, or what happens on coincident final nibble. | Explicit pending-start timeout transition with OE0, no execution, invalidation/disarm as chosen, blocked link until physical STOP/reset; define timeout/handshake priority. |
| R4 / Medium, blocks contract closure | reset§3 item3 says “Existing/new execution-control fault” precedes commands. Existing FAULT would indefinitely preempt STATUS/READ_RX/RECOVER and framed STOP, although state table permits them. | Priority applies to newly detected fault events/active hazardous side effects, not merely a latched terminal reason. Specify deterministic tie-breaking for multiple new faults on one edge. |
| R5 / Medium, blocks contract closure | workloads§6.1 promises NACK “byte location”; STATUS17 and reason PEER_NACK expose no defined address/phase/index. Consumed TX count alone is ambiguous. | Define observable NACK phase/index semantics in a generic result field or narrow the promise explicitly. Update payload length/storage accounting if needed. |
| R6 / Medium, clarification required | interfaces states bad CRC/wrong command length never mutates state; reset broadly says COMMIT failure enters FAULT. | Scope FAULT to CRC-valid, well-framed COMMIT semantic validation failures. Malformed COMMIT follows ordinary transport rejection/no mutation. |
| R7 / Medium, peer recovery contract | TI slave STE inactive halts shift rather than resetting phase. CS-high gap2µs does not repair a half-byte transfer. General “may require external reinitialization” is less explicit than the selected peer needs. | Require peer reset/reinitialization, drain/reload and renewed readiness after abort/uncertain transfer. Keep ordinary complete-byte continuous-CS transfer supported. |
| R8 / Low, arithmetic interpretation | UART0.353455 sum covers localRX versus peerTX; reciprocal localTX/peerRX normalized drift can be1.005/.985−1=2.0304569%, giving0.355393 rather than0.353455. Still<0.5. | Label direction and normalization, or use0.355393 conservative bound for both. Update validator if changed. |
| R9 / Low, evidence accuracy | owner/gate “Tools actually used” lists future G1.07 commit/Notion publishing before these happen. | Make final report tense match actual completed actions. Never imply this reviewer ran those tools. |

Held physical STOP is called idempotent. Preserve the already recorded partial-RX indication on later held-high edges; do not recompute it as false merely because the state became STOPPED. Add this explicitly to avoid hiding interrupted results.

## Retained architecture/physical risk, not a demonstrated contradiction

I2C Fast high-time compensation needs an actual capture timestamp or min/max observation latency proof. A maximum250ns alone cannot be subtracted from750ns minimum high. A conservative full750ns wait after a0..250ns observation gives up to2.75µs including1.4µs low+200ns rise+150ns fall, exceeding the2.631579µs period ceiling. The declared wire-level profile is possible, but the illustration does not prove a future architecture can schedule it across every delay corner. Keep this as a G2 rejection criterion and check input filtering, latency spread, output delay, fmin/fmax and actual observed thresholds together. Do not call the current arithmetic a proven schedule or change targets silently.

## Checks performed and positive results

- Read G1 and G1.01–G1.07 acceptance, D07 review policy, checklist/FINAL coordination, all28live requirement statements, nine final draft documents and every listed specification-evidence JSON. Matrix covers26Must/1Should/1Could with methods, environment, pass/fail and artifact paths. Design execution states remain Not run.
- Independently inspected relevant primary source text and visually rendered TI SLAU445I Figure23-4 (PDF page610) with Poppler `pdftoppm` plus attach-image. TI Table5-18 min/max values, inverse UCCKPH/CPHA mapping, active-low STE10, concurrent TX/RX and continuous operation are source-supported. No per-byte CS toggle requirement found. Actual firmware service/readiness remains a future qualification.
- NXP UM10204 Table10/11/footnotes match threshold, edge, setup/hold, stretch, spike suppression and hysteresis extraction. Pullup/rise arithmetic checks:2090..2310Ω fits1021.67..3540.66Ω; ideal passive rise35.417..195.726ns. Conditional3.3V/pad/translation claims are correctly not called measurements.
- Atmel§§19.4/19.8 and Table19-2 support the cited framing/vendor-specific sampling discussion; they are not universal UART guarantees. Adjacent-frame workload completion11.410040ms fits12ms once arming epoch is fixed. Missing frames do not imply indefinite waiting.
- I2C max162pulses,95kHz floor,1ms acquisition,100µs guards and50ms aggregate yield52.805264ms<earliest99.990001ms watchdog. SPI bound307µs<350µs is correct;1MHz is within-byte rate, not payload throughput. Parent validator now uses actual workload equations rather than preliminary invented ceilings.
-21bit2M-cycle watchdog,65536 host timeout requiring17bit literal/16bit overflow, geometry and1664..2688raw storage bits including staging recalculate correctly. Resource accounting includes loader/control/CDC/timers separately, not a core-only area claim.
- Generic image body, architecture/version discovery, runtime bounds, drive/open-drain masks and eight programmable pins preserve fixed-silicon flexibility. No dedicated-protocol dispatcher is required. Held-out after-freeze proof remains planned Must, not achieved or optional.
- Source manifest PDF hashes match the four retained files. Original private FAQ not reread. Current dirty user RTL is neither the frozen G0 counter nor a G1 implementation, and was not reviewed or changed.

## Tools and limits

This reviewer used Python for document reading/search, arithmetic and SHA-256; read the supplied project validator source/output without rerunning it because it writes an existing file; rendered one TI source page via Poppler; visually inspected it via attach-image; used agent messages for findings. Only /tmp report and one rendered image were written. **No existing repository files, Git state, Notion, RTL/config/tests or constants were modified.** No hardware simulation, formal run, synthesis, routing, precheck, CDC proof or measurement was performed.

All new numerical targets remain proposals, not measured results or owner-approved additions. Parent's27/27 document checks were inspected, not independently executed. Their arithmetic/field checks do not prove text consistency, source authenticity, architecture timing or hardware behavior.

## Explicitly unreviewed / residual limits

No sections of the nine listed final draft documents were intentionally skipped. Protocol source review was limited to cited timing/behavior/electrical sections and the TI figure, not every PDF page or errata. G0 raw physical artifacts/tool installations, source-audit linked raw records, current user hardware/software, private organizer FAQ and actual peer firmware/board/pads are unreviewed here. No notion state/history outside supplied snapshots was read. Requirements approval and all future implementation verification remain separate. Changes after the hashes below need targeted rereview.

## Exact final reviewed inputs — SHA-256

Hashes bind the bytes reviewed in this pass, not edits made afterward. Source PDF hashing does not imply exhaustive content review.

| Input | SHA-256 |
| --- | --- |
| `/home/dev/protocol-emulator-asic/docs/g1-decisions.md` | `7a61c35cc556d80c6f0dfc655e494165aa7fc967e6a7f302f80dc34f00a383c9` |
| `/home/dev/protocol-emulator-asic/docs/g1-owner-report.md` | `c15258ea3f9fb45dfbb2992dfc20d4e38a10045dd97bd140180cc09195f58f67` |
| `/home/dev/protocol-emulator-asic/docs/g1-review.md` | `0ecdaac6c2f34ed8a8ee6d99a49190bdefa2479eb83d8ab81092c2061b77162d` |
| `/home/dev/protocol-emulator-asic/docs/interfaces.md` | `393e9bcc98bf8b283a5885ecd13ef46e415eb8829f7128c62d1af797ecbc65dc` |
| `/home/dev/protocol-emulator-asic/docs/requirements.md` | `e30884137640931f4d1389dbb634b0a6d8776f32fc85bc3627216ab1cd89ee95` |
| `/home/dev/protocol-emulator-asic/docs/reset-recovery.md` | `cbe23fc1edd81d8220870c8776053703bf49095f2bde7dcfafb06c94c2daf3c2` |
| `/home/dev/protocol-emulator-asic/docs/resource-budgets.md` | `dd8c6ccaa33d9c97366fc463c7ef4833a14ef27e34d8dda3a23b063e95ad6d54` |
| `/home/dev/protocol-emulator-asic/docs/verification-plan.md` | `d8afbd2a35141408dac4cf8fac30b7e978d9769ff55f52b6e43cedfee0f92b5c` |
| `/home/dev/protocol-emulator-asic/docs/workloads.md` | `ff58c66bcb8adb92cf0cdaf90c110975b2d1dbe4f2a70a91583dbcab7de75f37` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/document-validation.json` | `02a462091b4a53c67d9008c2ed6ca71b0d9800278ae1ef05d2aec1f679ac23ef` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/g0-artifact-hash-audit.json` | `a917055d1317e84e3a60fa3148f65c7b39726365d1feb9455c70e0b35641b48f` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/notion-input-metadata.json` | `4504bda051f839c888245cd67f465ca6ab3f78f24e7f498a0ef176b523dd1411` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/official-announcement-metadata.json` | `becf8f444f82362b499b0ab82089607da9ab59659f38115a8d83d91f2ec5137f` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/preexisting-worktree.json` | `6c40b819f8efad8c451ed9fef90f9ed3d65a9581a1cd775b5f047cdbf0c921d6` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/project-bounds.json` | `da98dfd5d3bb2845eed59bf2eba543d2409d27d880ad550eecfbbb2f054ee307` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-hash-audit.json` | `be25f8c810c8178078da472f6b9c5a5af5a66313d31d6b6c7b9cb24213ae4afe` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-manifest.json` | `12aa060116477d555554e5b6ca1d5384e0b19946d9ab10795ab9c5d12e411ec9` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-retrieval-failures.json` | `f1cc690297a8474b3bf28d8d066ab5c38a0d14633369ed8ab2102bfa7bb307f9` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/resource-calculations.json` | `48675aab1a76ef180b1eda1684c397b611f8decd476f607f82ed49f2f82c9d5d` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/resource-source-audit.md` | `f8f3797a99f21846338dfd599bb480e57fc512264ba2ffe5711b292a5ab65646` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/run-record.json` | `b7aff49020a08de75cd377f84ceea713267cedcf2093706128d664bf321f8c9a` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/source-manifest.json` | `3a6a0916bb5428d8413b50928ad127958e5020c91218927b1c347bbc49f47d40` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/sram-availability-only.json` | `054770f1cf60c71568c384e74c7b42358962b5ca407e75394460938fa0f40d70` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/timing-values.json` | `ec7e6bf9717e1e57fb543dc79c79d9188285b0740e4bd05ae5a2d6cb0df45040` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/validate_specification.py` | `6dc76a5eea20b72a6746ce2ee934fd488c20fa4df2f3c0a1f70eb8290e829669` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/verification-matrix.json` | `3ac655ceacd4402594f0a47fe4d2056cba553aeae52713e00267d58e851add24` |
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
| `/tmp/g1-sources/ATmega328P.pdf` | `fb84858d0b12c695a12b13f0c74b962d81210247d440c7a24c0ed23dfabfdfaf` |
| `/tmp/g1-sources/ATmega328P.txt` | `d9ea2b1440c759869ba849fbbb865cc501c0df14edd5266ac08bdb6e8a2d9d05` |
| `/tmp/g1-sources/UM10204.pdf` | `dc91f00f65584e06ef36e26c93bf9d91a95fb3c8a1830a9223e53caf678b36af` |
| `/tmp/g1-sources/UM10204.txt` | `0d6e4354933bff85233d511bb95b39bb93874dd502d15e2b1f16c7f9bd658a96` |
| `/tmp/g1-sources/msp430fr2433.pdf` | `70c1ef07c0fc79ff4625533a9aba76a610f5a757a2857e3d7afa50ab1a6cf1e7` |
| `/tmp/g1-sources/msp430fr2433.txt` | `95b211d22cfbc09ba5190bd3af6b2c2ebe80e73812a36a7f4e91795357c2c241` |
| `/tmp/g1-sources/slau445i.pdf` | `51a7bf416ee131898fa0c9da2efa72058caff887112a5da526783e7cd4ebddcf` |
| `/tmp/g1-sources/slau445i.txt` | `2471a1843714ec790c73853a0b6f1f4e14c3788159531717c3ec066daebe9851` |
