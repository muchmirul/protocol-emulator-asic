# Human review handoff index — D07-v2 release packet (2026-12-15)

PREPARED BY: coordinator session 01a26d68 (AI), per the owner-delegated
advisor's note that packet preparation need not wait for a named reviewer
(D-20261215-advisor-4item-disposition item 1) and the standing delegation
(D-20261215-owner-delegation-to-advisor, 4cb1a8ff). This index ORGANIZES the
handoff; it is NOT a review, NOT an approval, and NOT a certification. The
human examination gate (REQ-026/027) remains OPEN; reviewer UNASSIGNED.
Publication remains gated on the human review + explicit owner go.

## 1. What is being reviewed

The D07-v2 protocol-emulator ASIC release packet: physical signoff evidence,
official precheck, release manifest + clean-checkout sidecar, GLS evidence and
its adjudicated record, the G7 documentation set, the review packets, the
sanitized public candidate (staged, unpublished), and the criterion-(b)
planning set. Design: tt_um_g3_c128_256, IHP sg13cmos5l, 8x4 tiles, die
boundary 0 0 1724.16 710.64 (matches the official tile size exactly).

## 2. Review anchors (exact commits/receipts)

- Release commit: f70f42e (manifest JSON v1.2 + working-tree sidecar
  273/273, historical receipt sidecar-check-output.txt).
- Fix package: 927c47a6 (manifest v1.3; 5 precheck reports force-tracked;
  sidecar split from external-artifacts.md) — validated 320/320 at 6d905485.
- Corrections successor: bd018eb0 (manifest v1.4) — validated 320/320 at
  e0bcd62c; THIS is the sidecar's pinned revision for independent re-check.
- Key pins: netlist 164f1be2...dd3b (7,741,254 B); final GDS
  8bcce75f...dbc36 (40,411,592 B); adopted info.yaml 9bf43572... (historical
  b836b13e... retained); run card pre-results 768ba147...; verdicts
  post-addendum 76a501d0...; criterion-(b) set f236df45 (runcard 69380aac...,
  T2-T6 e199d642..., decision-support d4d943a7..., diff f4b0c867...).
- Known sidecar behavior: at HEAD the sidecar reads 319/320 — the sole drift
  is the living append-only decision-record.md (expected; see REVIEW.md §1).
  Independent re-check must use the pinned revision (command below).

## 3. Read-only commands the reviewer may run

- Sidecar validation from the pinned revision:
  git archive bd018eb0 | tar -x -C /tmp/review && cd /tmp/review &&
  sha256sum -c evidence/G6/g606-release-manifest-2026-12-14/release-manifest-v1.4-clean-checkout.sha256
  (expect 320/320 OK, rc=0).
- Assembler self-test (generated-code test; stdlib unittest, no pytest):
  cd examples/g2-connected-model/candidate-c && python3 -m unittest test_assemble
  (test_assemble.py sha256 bfefc3dd...; assemble.py sha256 2a4aa29d... —
  both match Packet C pins).
- Flow re-invocation / external-artifact retrieval procedure:
  evidence/G7/g702-g703-final-2026-12-15/recipe-release.md (publication
  steps there are owner-gated placeholders).

## 4. Suggested reading order

1. PROJECT_CONTEXT.md — current checkpoint (authoritative live state).
2. evidence/tracking/g7-total-review-2026-12-15/REVIEW.md — coordinator
   total review (10 sections; findings; open gates; objective audit).
3. evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md
   — all 15+ dispositions with sources and scope limits.
4. evidence/G6/g606-release-manifest-2026-12-14/ — release-manifest.json
   (v1.4), sidecar, validation outputs, external-artifacts.md.
5. evidence/G7/g701-release-docs-2026-12-15/ — the five release docs
   (README-release, ARCHITECTURE-OPERATION, VERIFICATION, LIMITATIONS,
   TOOLS-EXAMPLES) + combined MANIFEST.
6. evidence/G7/g702-g703-final-2026-12-15/ — packets A-E + recipe.
7. evidence/G6/gls-evidence-d07v2-2026-12-14/ (Set E) +
   evidence/tracking/g607-case3-gls-runcard-2026-12-14/ (CASE-3 card,
   verdicts + addendum, logs) + the adjudication entry.
8. evidence/tracking/g607-criterion-b-prep-2026-12-15/ — corrected run card
   v2 + T2-T6 checks + decision-support (accepted for this handoff;
   bytes pinned f236df45).
9. evidence/tracking/g7-sanitized-package-asm-2026-12-15/REPORT.md +
   evidence/G7/g704-board-plan-2026-12-15/BOARD-BRINGUP-PLAN.md.
10. docs/work-log.md — append-only history (background, not primary).

## 5. Evidence map by topic

- Physical signoff: physical tree runs/phys-d07v2-01 (§4 PASS 72/72; STA
  3-corner 0 violations worst slow 4.3313 ns; DRC 0; LVS unique;
  manufacturability Passed; util 68.716%; area 1,208,170 um2) — bulky
  artifacts local-only; retrieval via external-artifacts.md.
- Official precheck: evidence/G6/g606-precheck-d07v2-2026-12-14/ (attempt1
  FAIL = U9 finding; attempt2 PASS 10/10, KLayout DRC 332 categories 0
  violations) + U9 provenance evidence/tracking/u9-infoyaml-adoption-2026-12-14/.
- GLS: Set E (attempt1 curation; T1 FAIL; RTL control 6/6) + CASE-3
  adjudication (authorized verdict INCONCLUSIVE; run6 outside-grant
  corroboration only) + criterion-(b) planning set.
- Candidate (staged): ~/js-challenge-public-candidate-20261215/ (outside the
  repo; not a git repo; 278 files; dispositions in 1691961d).

## 6. What was verified, and by whom (AI-to-AI; NOT human review)

- Advisor (delegated AI session) independent from-git-objects check of
  v1.3 (927c47a6): 320/320 byte-for-byte matching the receipt; re-review
  ACCEPT for human handoff; packet-D factual approval (internal only);
  criterion-(b) two rounds + accept; assembly dispositions.
- Coordinator (this session): worker-output re-verification (named
  manifests/documents), v1.4 validation (same-actor integrity check),
  candidate hash verification (273 copies, 0 mismatches; GDS pin), privacy
  re-scans, the 455-ref cited-path sweep, and this total review.
- These are AI separations of production and check. NO human examination of
  generated tests or release evidence is recorded under the release-review
  protocol; reviewer unassigned. This is not a claim that no person ever
  looked at any artifact.

## 7. Open / unresolved (must stay visible during review)

- T1 gate-level FAIL (X-escape; 129 un-reset datapath FF bits) — stands.
- Authorized CASE-3 verdict INCONCLUSIVE / not exercised (grant spent).
- Run6: outside-grant corroboration only; overflow proxy-inferred.
- T2-T6: NOT RUN / HOLD. SDF-annotated GLS impossible locally (disclosed).
- Criterion (b) UNSATISFIED (official rule: GLS strongly recommended, not
  mandatory; internal rule NOT amended).
- Final submission form not yet posted (G7.05 monitor; rechecked 2026-12-15).
- Owner-only items: final entrant AI-use statement ([OWNER-FILL]; delegated
  AI must not attest as the entrant); publication vehicle/timing (advisor
  recommendation: separate clean-history public repo); submission execution.

## 8. Review record template (to be filled by the reviewer at review time)

- Reviewer (real name; no handles/session IDs): ____
- Role/independence relative to the design: ____
  (if the owner reviews personally, label OWNER SELF-REVIEW and record the
  limits)
- Date: ____
- Exact commit(s)/receipt(s) reviewed: ____
- Evidence inspected (include the generated-code tests run, with commands +
  results): ____
- Findings: ____
- Decision (approve / request changes / reject, with scope): ____
- Signature or explicit written confirmation: ____

## 9. Limits of this index

Prepared by AI from the documented record; repo-relative pointers only; no
publication, push, submission, or execution authorized by it. If any pointer
here conflicts with the underlying records, the underlying records govern.
