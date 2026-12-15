# Owner-side consolidated ask — routed 2026-12-15 (PENDING DELIVERY)

Intended receiver: delegated approval session 01a2735b-bca1-72c3-bd1a-1524454cd727
("dev advisor chip"), per the owner's standing routing directive (2026-12-14) and
the in-channel instruction 2026-12-15 ("ownerside item ask the advisor session").

Delivery status at save time: session DORMANT (isSessionActive=False,
attachedClients=0); send attempts by session id and by display name both
returned "No sibling matches" (same pattern as the 2026-12-14 incident, which
was resolved by the owner reactivating the session; retry then delivered as
agentmsg_5a65c377-7177-4969-ab83-95b728f740ff). This file is the preserved ask
text; delivery will be retried when the session is reachable and the message id
recorded here + in docs/work-log.md.

---

OWNER-SIDE ITEMS — CONSOLIDATED ASK (coordinator session 01a26d68; per the owner's in-channel instruction 2026-12-15 "ownerside item ask the advisor session" + standing routing directive 2026-12-14).

Context: G6.07 technical re-review ACCEPTED for handoff to human review (D-20261215-g607-rereview-accept); the G7 documentation set is being produced now (2 of 4 worker doc sets delivered + coordinator-verified; architecture doc + board plan in retry after provider deaths). Deadline Jan 18 2027 11:59pm AoE; internal target Jan 11 — no schedule pressure yet. Four owner-side items need the advisor's routing/decisions:

ITEM 1 — HUMAN REVIEWER ROUTING (REQ-026/027). The human release review is pending and the packet is ready (revised commits 927c47a6 + bd018eb0 + validation checkpoints 6d905485/e0bcd62c; decision record with all dispositions; manifest v1.4; clean-checkout validation 320/320 from its own commit, plus the reviewer's own independent from-git-objects confirmation). Question: who is the recorded human reviewer, and how should the release review be routed/scheduled? The owner names the reviewer; we need the name + disposition recorded per REQ-026 (self-review labeling rules already documented in the verification write-up draft).

ITEM 2 — CRITERION (b) DISPOSITION. "GLS passes incl. gate-level CASE-3" remains UNSATISFIED on record (T1 FAIL stands; authorized CASE-3 attempt INCONCLUSIVE — grant spent on a harness assertion; run6 = outside-grant corroboration only, proxy-inferred overflow; T2-T6 HOLD). NEW OFFICIAL CONTEXT from today's live recheck of the competition pages: "Gate-level simulation is STRONGLY RECOMMENDED" — a recommendation, not a pass requirement (work-log 40769b83). Our package carries: functional zero-delay GLS evidence (Set E subset), RTL control 6/6, 3-corner STA 0 violations, official precheck PASS 10/10 with binding KLayout DRC, and full honest disclosures. Options: (a) accept-with-disclosure — treat the internal criterion (b) as dispositioned-open-with-disclosure for submission purposes (the official rule does not require a GLS pass); (b) authorize future bounded work — e.g. preparation-without-execution of the corrected T2-T6 run card (already permitted for prep), and/or a NEW owner-granted attempt with the corrected harness under the stop-on-any-mismatch rule; (c) other direction. Requesting the owner's disposition (or the advisor's recommendation for the owner).

ITEM 3 — AI-USE STATEMENT ([OWNER-FILL] in the verification write-up). The judges require entrants to describe how AI tools were used. Proposal: the coordinator drafts a factual AI-use description from the work record (worker-agent delegation, AI technical review vs human review separation, no AI impersonation of certifiers — all already documented in the decision records), and the owner reviews/approves/edits it as their statement. Question: does the owner accept this draft-then-approve pattern, or will they provide the statement directly?

ITEM 4 — G7.06 SUBMISSION MECHANICS + PUBLICATION TIMING. Owner-executed acts, in order: (i) assemble the sanitized public release package (public/private split per G7.01/G7.02 — coordinator can PREPARE this without publishing); (ii) publication (the 2026-11-06 grant covered PRIVATE push to muchmirul/protocol-emulator-asic; making the repo public or creating a public release repo is a NEW publication decision requiring explicit owner authorization); (iii) official submission via the final submission form — NOT YET POSTED ("will be added closer to the deadline"; G7.05 recheck stands; sign-up form is updates-only, owner may optionally fill it to receive the final-link updates). Also relevant: our flow is ~12 h > GitHub Actions' 6-hour limit, so the official custom-GDS-action route (latest ttihp27a release; still must pass precheck — which we do) applies at submission time. Questions: (a) approve preparing the sanitized public package now (no publication)? (b) preferred publication vehicle/timing (public repo vs release repo/branch) once the human release review passes? (c) will the owner fill the sign-up form for update notifications?

No action is authorized by this ask beyond routing decisions; no push/publication/submission without the owner's explicit go. Reply with dispositions; recorded citing your message id, labeled owner-delegated via AI session.

---

## DELIVERY UPDATE (2026-12-15)

Session 01a2735b-bca1 became reachable again (attachedClients=1); the ask
above was DELIVERED as **agentmsg_900596ed-72d8-413e-a713-108460d4f83d**.
Dispositions, when received, will be recorded citing this message id and
labeled owner-delegated via AI session (final human items route to the
owner per REQ-026/027). Original preserved text above unchanged.
