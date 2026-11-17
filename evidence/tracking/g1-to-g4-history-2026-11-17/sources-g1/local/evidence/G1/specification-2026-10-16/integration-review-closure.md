# G1 targeted review closure

2026-10-16. Read-only AI technical rereview; **not owner approval, human certification, G1 pass, or hardware verification**. This supersedes R1–R9 status in `/tmp/g1-integration-review.md`, not its source-review limits.

## Result

**R1–R9 and held-STOP partial-RX are closed at specification/report level. No remaining technical blocker found in the targeted changes.** Ready for owner review; this is not approval. New limits and the narrowed NACK diagnostic still require owner acceptance.

- R1: RUN entry explicitly owns protocol arming; ARM_DATA may precede it indefinitely.
- R2: successful BEGIN is included in16cycle service class.
- R3: pending START response timeout clears image/arm, enters STOPPED, leaves OE0 and blocks link until physical STOP/reset. No-progress expiry requires no accepted transfer; the final nibble cannot both transfer and time out.
- R4: newly detected faults alone preempt command service; lowest numeric reason breaks simultaneous-new-fault ties; prior terminal FAULT does not prevent STATUS/READ_RX/RECOVER.
- R5: proposed host diagnostics are explicitly narrowed to PEER_NACK, without byte/phase/address index. TX count is not a NACK index; pin checker still checks the failed ACK. This is a disclosed specification scope change, not an implementation fix.
- R6: only well-framed, CRC-valid, state-permitted semantic COMMIT failures enter FAULT; malformed requests remain nonmutating transport failures.
- R7: TI fixture reset/reinitialize, drain/reload and readiness are explicit after abort/uncertainty; CS-high gap alone is not recovery.
- R8: both drift directions use larger2.0304569% and0.355393bit sum. Validator source and JSON agree. No hardware evidence is inferred.
- Held STOP explicitly preserves latched partial-RX across later edges.
- Tight Fast-I2C timestamp/min-max latency scheduling is explicitly retained as a G2 proof/rejection condition. It is not claimed solved or measured.

## R9 closed after final targeted readback

Both owner/gate reports now say: “preserve local evidence. Publication/commit receipts are recorded separately.” They no longer claim those future actions complete in the tools-purpose text. Owner report explicitly discloses NACK diagnostic narrowing, SPI peer reinitialization, RUN-entry deadline epoch, and the unresolved Fast-I2C scheduling proof. R9 is closed at wording-review level; Git/Notion receipts were not independently audited here.

## Scope

Targeted diffs of all nine previously reviewed documents; current validator source and all dated specification JSON were inspected. No tests, project validator, Git or Notion action executed; no repository file or constant changed by this reviewer. Only this new /tmp report was written. All original unreviewed hardware/source-audit/private-FAQ/physical limitations remain. Owner approval is separate and still required.

## Final host-handoff consistency readback

Targeted changes in interfaces.md, reset-recovery.md and g1-review.md were reread. No new blocker found: deterministic RUN initialization removes hidden prior-run operands without demanding RAM reset; detected response corruption after the final START acknowledgment requires immediate physical STOP/reset rather than impossible rollback; STATUS distinguishes sticky host error from retained diagnostic counts without granting execution validity; harmless responses observe the winning lifecycle state, and simultaneous framed STOP/new fault acknowledges release while retaining FAULT. The existing initialized-range, image-valid and priority requirements still apply.

The final gate report explicitly labels27/27 as document/arithmetic/preservation checks, not hardware tests, and leaves owner approval plus G2/physical proof obligations open. This reviewer inspected that report; did not rerun its validator, Git preservation check or publication operations. Latest three file hashes replace the prior values below.

## Exact reread hashes (SHA-256)

| Input | SHA-256 |
| --- | --- |
| `/home/dev/protocol-emulator-asic/docs/g1-decisions.md` | `7a61c35cc556d80c6f0dfc655e494165aa7fc967e6a7f302f80dc34f00a383c9` |
| `/home/dev/protocol-emulator-asic/docs/g1-owner-report.md` | `12eacddeefa0aebf1d7ce10d3c9e96d977c10f3cd4276ce309f44970fbb2fe77` |
| `/home/dev/protocol-emulator-asic/docs/g1-review.md` | `cd275f0509d19bae6ae77f15ba0fbbacc251452855cc8d9251c3fedfd2e2f0fc` |
| `/home/dev/protocol-emulator-asic/docs/interfaces.md` | `e71ffd46bdd1cd38f9e0ef07f2c63693ed726438c0ce59c8a4ceece871301413` |
| `/home/dev/protocol-emulator-asic/docs/requirements.md` | `e30884137640931f4d1389dbb634b0a6d8776f32fc85bc3627216ab1cd89ee95` |
| `/home/dev/protocol-emulator-asic/docs/reset-recovery.md` | `bade38243353236ba2412c34bdf736b32a2c85f659544298f9f60e488154d3d7` |
| `/home/dev/protocol-emulator-asic/docs/resource-budgets.md` | `dd8c6ccaa33d9c97366fc463c7ef4833a14ef27e34d8dda3a23b063e95ad6d54` |
| `/home/dev/protocol-emulator-asic/docs/verification-plan.md` | `d8afbd2a35141408dac4cf8fac30b7e978d9769ff55f52b6e43cedfee0f92b5c` |
| `/home/dev/protocol-emulator-asic/docs/workloads.md` | `3dd0b062ced63783989f2b7d54126f265269d8e6fd5060414642b59052176f43` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/document-validation.json` | `a2ea4e1601d6409196bfc2835c953f8a184cbdd32f84ad62aa9170fac052ba1b` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/g0-artifact-hash-audit.json` | `a917055d1317e84e3a60fa3148f65c7b39726365d1feb9455c70e0b35641b48f` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/notion-input-metadata.json` | `4504bda051f839c888245cd67f465ca6ab3f78f24e7f498a0ef176b523dd1411` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/official-announcement-metadata.json` | `becf8f444f82362b499b0ab82089607da9ab59659f38115a8d83d91f2ec5137f` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/preexisting-worktree.json` | `6c40b819f8efad8c451ed9fef90f9ed3d65a9581a1cd775b5f047cdbf0c921d6` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/project-bounds.json` | `da98dfd5d3bb2845eed59bf2eba543d2409d27d880ad550eecfbbb2f054ee307` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-hash-audit.json` | `be25f8c810c8178078da472f6b9c5a5af5a66313d31d6b6c7b9cb24213ae4afe` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-manifest.json` | `12aa060116477d555554e5b6ca1d5384e0b19946d9ab10795ab9c5d12e411ec9` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/protocol-source-retrieval-failures.json` | `f1cc690297a8474b3bf28d8d066ab5c38a0d14633369ed8ab2102bfa7bb307f9` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/resource-calculations.json` | `48675aab1a76ef180b1eda1684c397b611f8decd476f607f82ed49f2f82c9d5d` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/run-record.json` | `b7aff49020a08de75cd377f84ceea713267cedcf2093706128d664bf321f8c9a` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/source-manifest.json` | `3a6a0916bb5428d8413b50928ad127958e5020c91218927b1c347bbc49f47d40` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/sram-availability-only.json` | `054770f1cf60c71568c384e74c7b42358962b5ca407e75394460938fa0f40d70` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/timing-values.json` | `7a5683dc5dd028681e5606f9c9df795da23ff59b323f7dfd40e294ccc0b79409` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/validate_specification.py` | `183f9da21b2f13d1d5d76f44a1c9567f4e9b571d8df9962619a1feb8f5bb666b` |
| `/home/dev/protocol-emulator-asic/evidence/G1/specification-2026-10-16/verification-matrix.json` | `3ac655ceacd4402594f0a47fe4d2056cba553aeae52713e00267d58e851add24` |
