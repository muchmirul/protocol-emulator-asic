# G7.05 draft — exact-cutoff and submission-readiness checklist (2026-12-03)

**Draft for G7.05 ("Review current rules and submission readiness", card
<https://app.notion.com/p/3f8c71b60183814fa4e1f026c12d6b98>, P0, gate-critical, Status
Backlog, dependencies G7.03 + G7.04).** Acceptance: "All required repository contents,
public-release review and passing build evidence present; official deadline/time
zone/form rechecked; exact release identified." Output: "Submission-readiness review,
current official form/cutoff record and approved release selection." Paper-only
preparation; **not** a G7.05 closure, no gate/status change, no submission.

## 1. Cutoff record — current state (verified 2026-12-03)

| item | value | source / date |
|---|---|---|
| official deadline | **Jan 18 2027, 11:59 pm AoE** (= Jan 19 11:59 UTC = 18:59 WIB) | Jane Street competition blog, live-checked 2026-12-03 |
| G7.05 card body | "retrieved organizer FAQ states January 18, 2027 without an exact time zone/cutoff hour. Do not assume Jakarta midnight." — **stale relative to the 2026-12-03 live check** (the time zone/cutoff hour is now stated by the organizer) | card fetched 2026-12-03 |
| G7 stage page "Dates" | "Organizer deadline: 2027-01-18. The organizer's exact cutoff time/time zone is not stated in the retrieved FAQ." — **stale**, superseded as above | readiness report section 2 |
| repo 2026-11-22 record | `evidence/tracking/competition-source-refresh-20261122/report.md` — superseded | readiness report section 2 |
| internal target (**historical**) | Jan 11 2027 (D08) + Jan 12-18 recovery window — historical D08 references, **not active prerequisites or schedule gates** | D08 (retained) |
| final submission form | **still unpublished** by the organizer (organizer FAQ + TT what-to-submit both say the final form will be added) | live-checked 2026-12-03 |
| tile / flow | 8x4 confirmed for the contest; official flow on the CMOS5L template main | live-confirmed records |

## 2. Recheck checklist (execute at G7.05, after G7.03 + G7.04)

1. **Deadline/time zone/form recheck** (acceptance item): re-fetch the Jane Street
   competition page + FAQ and the Tiny Tapeout "what to submit" page **on the day of
   G7.05**; record the exact cutoff (date + time + time zone) and whether the final
   submission form is now published; store the record with fetch date and URLs. Do not
   assume Jakarta midnight (card body); do not reuse the 2026-12-03 snapshot as current.
2. **Submission route**: confirm the official entrant route / TT account mechanism is
   available and authorized (owner action per REQ-007/D08; a prepared repository is not
   a submitted entry — G7 exit item 4).
3. **Exact release identified** (acceptance item): the G6.06 one-commit manifest +
   release commit/tag (per the identity rules in
   `evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md` section 3).
4. **Required repository contents present** (acceptance item): the G7.01 document set
   (release README, architecture/operation reference, tool/example guide, verification
   write-up, limitations section), the G7.02 review packet (licensing, provenance,
   privacy, AI use), the G7.03 clean-checkout reproduction evidence, the passing
   GDS/precheck artifacts (from G6), and the disclosure list (crosswalk section 3.5).
5. **Public-release review** (acceptance item): the owner's review and explicit
   approval of the actual public contents/license (G7 entry; owner-only).
6. **Team/entry identity**: real team/entry identity, one-entry eligibility, no
   duplicate entry (owner confirmation, REQ-005/007).
7. **Receipt plan**: how the submission receipt + exact commit will be recorded (G7
   exit items 5; G7.06 executes only with real release approval and the official form).
8. **Reserve policy (historical)**: the Jan 12-18 recovery window was, per D08, for
   failures or non-functional flow repair, not new protocol features (G7 exit item 6;
   D08). It is a **historical D08 reference, not an active prerequisite or schedule gate**.

## 3. Timeline anchors

- internal target: Jan 11 2027 (D08) — **historical reference, not an active prerequisite**
- recovery window: Jan 12-18 2027 (D08) — **historical reference, not an active prerequisite**
- hard cutoff: Jan 18 2027 11:59 pm AoE (Jan 19 11:59 UTC)
- G7.05 executes after G7.03 + G7.04 (dependencies) and before the submission window;
  G7.06 follows G7.05 (G7.07 is conditional, P1, non-gate).

## 4. Non-claims

- Checklist draft for preparation; G7.05 remains Backlog; no recheck was performed in
  this draft (the 2026-12-03 live check is the only current snapshot cited); no
  submission, no form, no account action.
