# Final read-only review — G1 revision 1.1 acceptance correction

Reviewed: 2026-10-16T11:00:41.479122+00:00. Repository: `/home/dev/protocol-emulator-asic`.

## Verdict

**No blocking issue found in the two corrected acceptance/checklist gaps.** The current documents, operative revision1.1 matrix and stored Notion requirement readback agree on the substantive acceptance changes. This closes the identified **plan-adequacy gaps**, not the hardware requirements themselves. All design obligations remain **Not run**. G1.01 remains approved; G1.02–G1.07 and G1 still require owner approval.

## Findings resolved

1. **REQ-002/V02 cannot close on baseline examples alone.** V02 explicitly gathers baseline evidence at G4 and requires V24 at G5 for final closure. This removes the premature-G4-closure issue.
2. **REQ-024/V24 requires a genuinely new protocol.** At least one previously unimplemented protocol distinct from UART/SPI/I2C must be selected after freeze, executed by generic loaded operations on identical RTL/synthesis parameters/mapped hardware through the same loader, and checked independently for data and pin timing within a finite resource/electrical/worst-case timing contract. Baseline rate/mode/length variants and host execution of the claimed timed behavior cannot substitute. Failed/preselected/hardware-changed attempts cannot pass; failures and renewed freeze/selection are recorded. No held-out protocol is selected now.
3. **No unnecessary route-before-G5 prerequisite.** `g1-correction.md` expressly defines mapped hardware as the compared mapped implementation revision, not routed GDS or pad qualification. Existing G6 physical obligations remain in place.
4. **No unnecessary assembler/checker freeze.** The correction explicitly permits new assembler/checker software after freeze. The frozen execution semantics/resources and loader hardware cannot change to make the held-out protocol work. The shorter “same loader” wording is therefore not a blanket ban on software development.
5. **REQ-005/V05 and REQ-007/V07 explicitly cover one entry per team.** Recorded team/entry identity, current-rule recheck and duplicate/unconfirmed identity rejection are required. Actual official receipt plus the release record must unambiguously link the same entry/team, repository, exact commit and on-time timestamp. Sign-up remains insufficient. These remain future G7 conditions, not present claims of eligibility/submission.
6. **Current-versus-historical authority is clear.** `requirements.md` explicitly supersedes the historical OR alternative while preserving the approved G1.01 snapshot. Current plan points to the correction matrix. Review/owner/decisions/change-record documents describe the correction without inferring broader owner approval. Dated source addendum distinguishes current Notion's later FAQ review from historical G1's unread-email limitation and from this correction's indirect review. No private mailbox link was found in the reviewed correction documents.

## Independent consistency and preservation checks

Performed read-only Python text/JSON/hash comparisons and `git diff --check`:

- Same ordered 28 unique requirement IDs; same titles, basis, priority and accountability.
- Exactly four matrix rows changed: REQ-002, REQ-005, REQ-007, REQ-024.
- Every row and obligation remains Not run.
- All obligation method/stage/environment/pass/fail/artifact fields match the current Markdown after only whitespace/range-glyph normalization. No mismatch found.
- Stored four-row Notion readback equals its expected accepted text and retains original classifications/approval/verification states. D08/G4.07/G5.05/MASTER and task/gate state checks are recorded true in the parent's readback output.
- All **30 original-evidence file hashes** match their preservation manifest. The entire original specification-evidence subtree also matches the supplied commit8efdccd archive. `git diff --numstat -- evidence/G1/specification-2026-10-16` is empty.
- All **11 preserved user-file hashes** match, including dirty RTL/config/tests, architecture draft and assembler/tool cache. Their existing Git differences were not evaluated as G1 evidence.
- All **39 original SHA256SUMS entries** match the supplied historical archive. Current revised docs are correctly not claimed to match that old manifest.
- `git diff --check` exits 0.

Reviewed parent-produced outputs report **27/27 original document checks** and **12/12 correction checks** passing. The retained initial correction diagnostic contains only four old Markdown/JSON formatting variations; the narrow normalization is explained, and no unrelated matrix row was rewritten. I inspected the validator but did not run it, because it writes repository output; independent comparisons above were read-only. None of these are hardware tests.

## Remaining packaging boundary / limits

No acceptance-code change is requested by this rereview. The parent is publishing new private Notion attachments next; that final attachment upload, hash/readback and superseding-current-copy check is still a packaging follow-up and was **not** certified here. Old attachments/receipts must remain labelled historical rather than used as the current revision1.1 copy.

The Notion live service was not independently called by this reviewer. The four exact requirement fields and task/content states were reviewed through the parent's saved `notion-readback.json`; D08 checklist content is represented there by the parent's successful content check, not a full fresh D08 page captured by this reviewer. This is the stated evidence scope, not an assertion of independent private-source authentication.

Hardware mapping/fit, protocol execution, image capacity, physical timing/pads, final rules/form/cutoff, actual eligibility/one-entry declaration, publication authorization, real receipt and independent human review remain future obligations. No simulation, formal, synthesis, route, precheck, ChipSim job, external publication or repository/Notion edit was performed. No numeric/design/tool constants changed.

## Exact reviewed SHA-256 snapshot

| File | SHA-256 |
| --- | --- |
| `docs/g1-correction.md` | `90b8bfae67f7bc4f343937f9d9ea903f3baadbee6ca5a1878bf6bade756b21b5` |
| `docs/verification-plan.md` | `c73f6a41bffa9e8452dbb544415a115e3fd0b2a3a2046e9f7163cca17e7b2fcc` |
| `docs/requirements.md` | `98fde8fa2e8b44cff919d59d85bcefe625ef62a7dab05ecda5db7f23e2ebe488` |
| `docs/g1-review.md` | `fc945e09e5c71a58d5693aeb7d75278c85897e276c0549ce13e63875933dac96` |
| `docs/g1-owner-report.md` | `d208ad6cc87a909de08a66f70c81bf886f4983a457a35b31973390b976ed1498` |
| `docs/g1-decisions.md` | `20909de283aec49c4cd4e4489f57aa864e620e4e163b74cb6d7362b89080bf36` |
| `docs/change-record.md` | `ab53712364d4a219f8648d88370359e0b15f28af23a31dc4847706a04c779df5` |
| `evidence/G1/correction-2026-10-16/verification-matrix.json` | `53be6f8ca1c6c696f55d44be5e9255b146d528a0425e033bf0e868210ba0c52b` |
| `evidence/G1/correction-2026-10-16/validate_correction.py` | `8674c02ff02a72094d2d782585c937ab4155731a0147b1d467f2b5cf68932eeb` |
| `evidence/G1/correction-2026-10-16/correction-validation.json` | `82b16ff769e0fa27b167870511f36835dbfaa91026cefcdeb933e69d3d2f46b4` |
| `evidence/G1/correction-2026-10-16/correction-validation-initial.json` | `0cbeffd2598d976cfcf5ddb65af70e122c9f96810c8d8539c79ddea9eb3551a5` |
| `evidence/G1/correction-2026-10-16/original-document-validation.json` | `a2ea4e1601d6409196bfc2835c953f8a184cbdd32f84ad62aa9170fac052ba1b` |
| `evidence/G1/correction-2026-10-16/notion-readback.json` | `366c194d1a8815c96054b892db602181347d978f3187d83a5f2e7f1479dffc22` |
| `evidence/G1/correction-2026-10-16/expected-notion-requirements.json` | `16a46f7a81704aebb5d130e2ead3d396323aba25e2d4b9526b9aa6785d32bc42` |
| `evidence/G1/correction-2026-10-16/checks.md` | `60998061aa6d4500d3343215c24d1ab53b85503f439721ec0e773a1408f1116a` |
| `evidence/G1/correction-2026-10-16/original-evidence-hashes.json` | `8a3353629368632239374cbf9fc140f5aa96709a98c54c8598191711d37f6974` |
| `evidence/G1/correction-2026-10-16/preserved-user-files.json` | `fb8cf46ae570c52dcfb20e513c6d282ebb12dfe3794e34665109ebe440750774` |

Assumptions: parent-provided source-review/readback records accurately represent their recorded live read; authorization covers the two specified corrections, not G1 gate acceptance or implementation/publication. This is a separate read-only AI review, not independent human sign-off.
