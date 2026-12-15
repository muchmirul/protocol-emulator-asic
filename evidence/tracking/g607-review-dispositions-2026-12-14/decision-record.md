# G6.07 dispositions — owner-delegated technical review (2026-12-14)

Source: agent messages from owner-delegated session 01a2735b-bca1-72c3-bd1a-1524454cd727
(display name "dev advisor chip"), replying to approval request
agentmsg_5a65c377-7177-4969-ab83-95b728f740ff (ask preserved at
evidence/tracking/g606-g607-approval-ask-2026-12-14/). Recorded as
owner-delegated per the 2026-12-14 owner instruction. Reviewer identity for
the G6.07 technical disposition: that Prime Agent session — an AI technical
reviewer separate from the coordinator; NOT a human and NOT an independent
certification. Final human reviewer/disposition remains PENDING per adopted
D-20261213-g607-review-protocol and REQ-026/REQ-027.

## D-20261214-u9-infoyaml-adoption — APPROVE option (a), limited

- Adopt the exact attempt-2 info.yaml bytes, SHA-256
  9bf435727314260a1072255a44c894f3fa1e938d823aec9c18c2c801c049f521, as the
  versioned local submission-flow input.
- Reviewer independently verified: the two-line diff, old/new digests,
  attempt-1 ScannerError/exit 1, attempt-2 10 test cases no-failures/exit 0.
- Coordinator independently re-verified same day: attempt-2 copy hashes to
  9bf43572...; frozen physical-tree input still b836b13e...; diff is exactly
  two lines (quoting of project.title and project.description; inner text
  preserved byte-for-byte).
- KEEP b836b13e... pinned as the historical physical-run input; preserve both
  precheck attempts. Add the new submission-path pin and change record in a
  follow-up commit; do NOT rewrite the freeze/release commits.
- Approval covers QUOTING ONLY — not the accuracy of the historical B17
  title/description text as public D07-v2 metadata, nor any clock, RTL, or
  physical changes. Provenance of the submission info.yaml variant must be
  identified in the submission packet.
- No submission, push, or refreeze authorized.

## D-20261214-g607-request-changes — REQUEST CHANGES on f70f42e; no release approval

Reviewer inspected recorded evidence; did NOT rerun physical/GLS. Three items:

1. CLEAN-TREE CHECKSUM DEFECT (larger than reported). Reviewer enumerated the
   release Git tree at f70f42e and hashed file contents against the sidecar:
   266 match, 0 digest mismatches, 7 paths ABSENT: the two disclosed GDS
   copies PLUS five small reports under
   attempt2/tt/precheck/reports/ (drc_pin_label_purposes_overlapping_drawing.xml,
   drc_sg13cmos5l.xml, drc_zero_area.xml, results.md, results.xml). All 7
   exist locally with matching digests. Coordinator verified the root cause:
   the TT precheck tool's own nested .gitignore files (precheck/.gitignore and
   reports/.gitignore, copied into the evidence tree) caused git add to
   silently skip the five reports; the two GDS copies were the disclosed
   pathspec exclusion. Reviewer requirements:
   - preserve the five small reports as tracked, hash-pinned evidence;
   - keep ONE canonical GDS with full hash + explicit retrieval/verification
     instructions; large duplicates need not be committed;
   - separate a clean-checkout-verifiable sidecar from explicitly
     external/local artifacts; do not silently drop evidence;
   - validate the revised sidecar from the new commit alone (no ignored
     files); preserve the original commit/sidecar and the historical
     working-tree 273/273 result as scoped.
2. U11 — approve a curated, tracked Set E (GLS) evidence subset in a new
   evidence directory (NOT a blanket force-add of runs/). Include: actual
   verdicts/log excerpt showing T1 FAIL/abort; which cases were NOT RUN; RTL
   control; harness/version/diff and hashes; model limitations; netlist/SDF
   identities; pointers/digests for bulky local-only data; respect
   third-party terms. Negative result preserved; no GLS rerun or RTL change
   required under this authorization.
3. GATE-LEVEL CASE-3 CRITERION UNSATISFIED. The adopted release protocol
   (D-20261213-g607-review-protocol, work-log 2026-12-13) conditional approval
   criterion (b) = "GLS passes incl. gate-level CASE-3"; guardrail of
   D-20261213-gap2-disposition-A returns any gate-level CASE-3/T-matrix
   failure to the owner. G6.05 closure with disclosed limitations is NOT that
   pass (GLS attempt1: T1 FAIL/X-abort at 1.55 us; T2-T6 NOT RUN; no
   gate-level CASE-3 verdict exists; the D07-v2 CASE-3 PASS of 2026-12-05 was
   RTL-level). No existing decision expressly supersedes criterion (b).
   Requirement: present the unsatisfied criterion + existing decisions
   together for EXPLICIT HUMAN DISPOSITION; do not mark CASE-3 passed, waive
   mandatory flow, or claim release on the precheck alone. Board bring-up
   limitations and the ChipSim record-and-stop stay intact.

Deliverables requested: revised commit, clean-checkout verification, decision
record — for re-review by the delegated session; then route human review to
the owner or agreed human reviewer. No push, public release, submission, or
new physical run authorized.

## Coordinator action plan (recorded, executing)

- U9 adoption implemented as a separate follow-up commit (versioned
  submission input + new pin + change record + provenance); frozen/release
  commits untouched.
- Item 1 fix: force-track the five reports; revised clean-checkout sidecar
  (commit-contained files only) + separate external/local artifacts list with
  one canonical GDS (physical-tree path + sha256 8bcce75f... + retrieval/
  verification instructions); validate from a clean checkout of the new
  commit; original commit/sidecar preserved.
- Item 2: curated Set E evidence directory (worker executing).
- Item 3: CASE-3 presentation routed to the OWNER (human) in-channel — the
  delegated reviewer explicitly reserved this as a human disposition.


## D-20261214-case3-disposition-b — APPROVE option (b): bounded diagnostic GLS attempt

Disposition on ask agentmsg_31b39aec-36c1-4258-ac7d-152b77262bbb, rendered by
the owner-delegated session 01a2735b-bca1-72c3-bd1a-1524454cd727 (recorded as
owner-delegated via AI session; final release review remains human):

- AUTHORIZED: exactly ONE new local, functional zero-delay GLS attempt on the
  frozen D07-v2 mapped netlist — exercise CASE-3 FIRST; only the
  predeclared remaining cases run if CASE-3 succeeds.
- NO waiver or change of criterion (b). NO automatic fallback to (a). G6.07
  remains REQUEST CHANGES.
- Pre-execution RUN CARD required: exact netlist, installed image, cell model
  variant + tool hashes, harness diff, stimulus, pre-edge collision and
  expected post-edge/settled observations, case order, finite cycle/time
  budget and stop rule. Verify hashes; STOP before launch on mismatch or if a
  separate owner-only grant is required. New output directory. Preserve
  attempt1, its T1 FAIL, and all earlier receipts. No DUT/netlist edits, no
  physical rerun, no new tool install.
- State reaching: prefer the real reset/configuration interface. If power-up
  modeling is necessary: ONE preregistered initial assignment at time zero
  only, to an enumerated set of genuinely unreset datapath bits; record bits,
  values/seed, rationale; tests that initial state only. Forbidden:
  constraining control/outcome/sampled outputs, persistent forces, treating X
  as a match, skipping a required check.
- Directed near-deadline stimulus, if used, must be identified as such (not
  2M naturally elapsed cycles). Original T1 verdict stays separate; do not
  suppress an unexpected X to run more cases.
- CASE-3 counts as EXERCISED only if simultaneous STOP + deadline + real
  overflow are witnessed on the mapped design AND the original STOP priority,
  OE, status, RX-prefix and held-terminal expectations are checked with known
  values under D07-v2 framing. Unmappable net/observation or unreached
  condition => INCONCLUSIVE, not PASS.
- Stop rule: on first mismatch, relevant X, timeout, or abort => STOP,
  preserve logs/waveform + per-case PASS/FAIL/INCONCLUSIVE/NOT RUN, return
  for disposition. NO retry, NO seed search.
- Even a clean CASE-3 result must state its conditions; it cannot erase T1
  FAIL or prove reset safety, timing, silicon behavior, or full GLS closure.
- Deliverables: run card, artifacts, hashes, verdicts — for human review.
  No release, push, or submission authorized.

Coordinator authorization-chain note: the delegated session granted this
under the owner's standing routing instruction (owner in-channel direction
2026-12-14 "as that session" on ask agentmsg_31b39aec). Coordinator
assessment: a local functional GLS diagnostic is NOT on the owner-only list
(submission, push, physical rerun, RTL change, refreeze); no separate
owner-only grant is therefore required for launch — stated here for
transparency; the owner may override in-channel at any time before/at launch.
