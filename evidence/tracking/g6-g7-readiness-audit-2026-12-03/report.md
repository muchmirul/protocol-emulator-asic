# G6/G7 readiness audit — consolidated local record (2026-12-03)

Read-only readiness audit of stages G6 (physical closure and release candidate) and
G7 (submission and contingency), run by subagent `g7-readiness-audit` (session
`01a23a2a-e6f6-772c-994f-61d15697d3cb`, completed) on 2026-12-03 against the live
Notion cards and the local repository. This file consolidates the child's findings
into a persistent local record (the child delivered the findings in-session; nothing
was written to the repository before this file). Paper/records only: no gate status
change, no execution, no board, no publication, no submission.

## 1. Live state — G6

- Page: <https://app.notion.com/p/3f8c71b601838126b5fdd4bf1d3bcb79>
- State: **Planned**. Evidence field: empty. Review record: **NOT REVIEWED**.
- Problem: "Does the verified logic fit and satisfy implementation constraints in the
  official CMOS5L flow?"
- Exit criteria (live card): "Required flow and precheck pass; all intended paths
  constrained; no unreviewed required timing failures; release evidence matches one
  commit."
- Output (live card): "Release-candidate netlist/GDS, timing and precheck reports,
  gate-level tests and constraints audit."
- Entry (live card): "G5 release-blocking logic bugs closed. Baseline physical
  checkpoint already exists. Late bug fixes require regression and renewed
  implementation checks."
- Planned outputs (live card): pinned physical configuration; clock/input/output
  constraints; mapped netlist; layout; extraction/timing reports; DRC/LVS and precheck
  results as supported/required by the official flow; gate-level tests; exceptions
  log; release-candidate manifest.
- Exit review checklist (live card, all unchecked):
  1. Verify setup and hold for all intended constrained paths in supported process corners.
  2. Review generated clocks, synchronizers, false paths and multicycle exceptions individually.
  3. Confirm memory views, power connections and the actual tile allocation.
  4. Run gate-level functionality; document whether timing annotation is supported and used.
  5. Separate internal timing closure from uncharacterized pad/board performance.
  6. Pass Tiny Tapeout required physical checks; a generic flow is not a substitute.
- Stage kanban database: <https://app.notion.com/p/3f8c71b6018381c083b3> (inline DB on the stage page).
- Task cards (7, all **Backlog**, from the stage page `Tasks` field):
  - <https://app.notion.com/p/3f8c71b60183810cb74ade99d74a2221> (G6.01)
  - <https://app.notion.com/p/3f8c71b601838139a832f236ac7bf42f> (G6.02)
  - <https://app.notion.com/p/3f8c71b601838156b677c424acfd86a9> (G6.03)
  - <https://app.notion.com/p/3f8c71b6018381738a57f361d4365cda> (G6.04)
  - <https://app.notion.com/p/3f8c71b6018381618e4bce3402cd63c8> (G6.05)
  - <https://app.notion.com/p/3f8c71b6018381158110db7a3827c246> (G6.06)
  - <https://app.notion.com/p/3f8c71b6018381e7bc5ae3d5886d40a6> (G6.07)
- Structure: linear G6.01…G6.07; G6 is final physical closure in the official CMOS5L
  flow, not a first feasibility experiment.

## 2. Live state — G7

- Page: <https://app.notion.com/p/3f8c71b6018381bb8605dc67dfb97342>
- State: **Planned**. Evidence field: empty. Review record: **Submission review:
  NOT REVIEWED. Submission receipt: none.**
- Problem: "Can a reviewer reproduce and assess the entry before the deadline?"
- Exit criteria (live card): "Submission delivered and receipt stored; public artifact
  links work; reports and programs reference the frozen release; exceptions
  disclosed."
- Output (live card): "Public release repository, architecture/verification write-up,
  examples, submission receipt and silicon bring-up plan."
- Dates (live card, STALE): "Organizer deadline: 2027-01-18. The organizer's exact
  cutoff time/time zone is not stated in the retrieved FAQ." **Superseded 2026-12-03
  by the live organizer check: Jan 18 2027 11:59 pm AoE** (Jan 19 11:59 UTC / 18:59
  WIB), confirmed on the Jane Street blog; the final submission form is still
  unpublished by the organizer. Retain the Jan 11 internal target and the Jan 12-18
  recovery window per D08.
- Entry (live card): "G6 passing release candidate. User reviews public content and
  license before publishing; do not expose private email contents, credentials or
  unrelated project notes."
- Exit review checklist (live card, all unchecked):
  1. A clean checkout reproduces the documented examples and build invocation.
  2. Licensing and third-party provenance reviewed.
  3. Rule/form/cutoff rechecked directly with current official sources.
  4. Submission is actually delivered; a prepared repository is not a submitted entry.
  5. Receipt and exact commit are recorded.
  6. Reserve is used for failures or non-functional flow repair, not new protocol features.
- Post-submission boundary (live card): fabrication, board delivery and silicon
  validation depend on organizer selection and shuttle timing; no dates or successful
  tapeout are assumed; the bring-up plan is documentation only.
- Task cards (7, all **Backlog**, from the stage page `Tasks` field):
  - <https://app.notion.com/p/3f8c71b601838143acf5d42467d493f8> (G7.01)
  - <https://app.notion.com/p/3f8c71b6018381a0bd0af35ecf9bec95> (G7.02)
  - <https://app.notion.com/p/3f8c71b60183813b8b69e5dc69748333> (G7.03)
  - <https://app.notion.com/p/3f8c71b60183817c9a90f8d1675edf6a> (G7.04)
  - <https://app.notion.com/p/3f8c71b60183814fa4e1f026c12d6b98> (G7.05)
  - <https://app.notion.com/p/3f8c71b601838187858fe0df8703d5b1> (G7.06)
  - <https://app.notion.com/p/3f8c71b601838157a0d6c774db5d864a> (G7.07)
- Structure: G7 enters on a G6 passing release candidate; G7.05 rechecks after
  G7.03+G7.04; G7.06 = publication + official submission; G7.07 is a conditional P1
  non-gate item.

## 3. G5.07 — the gate-critical prerequisite

- Card: <https://app.notion.com/p/3f8c71b601838187bbcff9dbc67345b2> — Status
  **Backlog**, gate-critical YES, dependency G5.06.
- Acceptance (live card): "Required evidence reviewed; held-out result checked
  against freeze; unknown/conditional results disclosed; exact versions handed to
  physical closure."
- G5.06 depends on G5.02/.03/.04/.05 (every approved Must covered, no blocking
  defect). G5.05 is open with a qualified-negative held-out record (DS18B20 and JTAG
  attempts retained; no qualified held-out image; stop at `6e7b7a1`; the SAN52
  single-RUN fit is NEGATIVE with the modeled RX qualified per the 2026-12-03 advisor
  review — see `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/`).

## 4. Owner-boundary analysis (from the live cards)

- No specific signer name, cryptographic signing mandate, or official account/login
  mechanics appear in the live G6/G7 cards or the decision cards fetched by the child
  (D05/D06/D07/D08). The card `Owner` field is the project owner user
  (`user://39bd872b-594c-81e0-964f-0002fcb402bc`) — an assignment, not a routine
  per-step approval requirement.
- Owner-only (nondelegated) steps:
  1. Review and explicit approval of the actual public contents/license and final release (G7 entry).
  2. Confirm real team/entry identity, one-entry eligibility, no duplicate entry (REQ-005/007).
  3. Supply or authorize the GitHub publication account/route and the official entrant route once available (REQ-007/D08); authenticated publication and actual submission are external authorized-actor operations, not standing engineering permission.
  4. True scoped waivers require owner approval and can never waive mandatory competition checks or known invalid protocols (REQ-026/027).
- Review requirements (REQ-026/REQ-027): packet preparation is autonomous; an actual
  recorded reviewer/disposition is required — preferably an agreed independent
  reviewer; if unavailable, label self-review and its limits; AI must not impersonate
  a human or certifier. REQ-027 requires actual human review of tests for generated
  contributions.
- B17 screening (G4 checkpoint) is **not** a G6 release sign-off: 72/72, three
  CMOS5L STA corners at ~20 MHz, clean DRC/LVS/antenna, 69.2233% utilization,
  +3.112 ns slow setup, 18 slow max-slew flags within prior checker tolerance,
  11h45 walltime — not pad timing, mapped behavior, or full mandatory submission
  evidence (`evidence/G4/g406-hardening-2026-11-18/checkpoint-report.md`).
- D07-v2 `ffe5f64` adoption is **candidate-only**: no baseline install/re-freeze/STA.
  If a release uses it instead of B17, record the change, verify affected semantics,
  re-freeze, and rerun held-out and impacted physical checks; result sets cannot be
  combined.
- The G4 freeze (`evidence/G4/g407-freeze-20261118/`) and the G3 missing-receipt
  review (`evidence/tracking/g3-owner-receipt-review-2026-11-21/report.md`) remain the
  current evidence baseline; G3 self-review is not owner acceptance.

## 5. Recommended sequence (child audit, retained)

1. Fix the evidence/release input identity: one manifest crosswalk from the frozen
   B17/G4 physical inputs and the G5 requirement gaps; no candidate promotion.
2. Draft G6.01's real-constraint/exception inventory; plan the local official flow /
   mandatory checks; the G6.06 one-commit manifest skeleton; G6.05 independent
   reset/load/run and pin tests — without claiming execution.
3. In parallel draft G7.01 docs/claim map; G7.04 bring-up (paper-only); G7.02 clean
   allowlist/license/dependency/AI/privacy review packet; G7.03 reproducibility
   recipe; G7.05 exact-cutoff/form/team/receipt checklist. Deduplicate docs, exclude
   private material, do not touch board/publish/tag.
4. Close G5 evidence/real blockers and get the G5.07 review before actual G6 runs /
   closures; after a passing G6.07, finalize G7.01 → (G7.02→G7.03 ∥ G7.04) → G7.05;
   hand the owner the exact approved artifact/commit and the authorized-submission
   checklist; G7.06 only with real release approval and the official form.

## 6. Boundaries and non-claims

- Readiness/records only. G6 and G7 remain Planned; no task state was changed.
- G5 closure (evidence + G5.07 review) is the first dependency for actual G6 work.
- Constraint, verification, documentation, and clean-checkout preparation can proceed
  without treating any gate as passed.
- Human review, public-release approval, and official submission remain separate,
  owner/authorized-actor actions.
- 8x4 tile confirmed for the contest; official flow on the CMOS5L template main.

## Source references

- Child session: `01a23a2a-e6f6-772c-994f-61d15697d3cb` (`g7-readiness-audit`),
  completed 2026-12-03; live Notion fetches in its transcript (stage pages G6/G7,
  cards G5.07/G6.01-G6.07/G7.01-G7.07, decisions D05-D08, Canonical).
- Repo: `PROGRESS.md`, `PROJECT_CONTEXT.md`, `evidence/G4/g407-freeze-20261118/`,
  `evidence/G4/g406-hardening-2026-11-18/checkpoint-report.md`,
  `evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/` (DS18B20 + JTAG
  records incl. the SAN52 audit), `evidence/tracking/competition-source-refresh-20261122/`
  (superseded cutoff record), `docs/verification-plan.md:120-142,288-301`.
- Live organizer: <https://blog.janestreet.com/protocol-emulator-asic-competition/>
  (cutoff confirmed 2026-12-03).
