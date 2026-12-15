# Criterion (b) decision support — DRAFT (2026-12-15)

> **Successor revision (2026-12-15, ROUND 2):** round-2 successor of
> ba1db30b, corrected per D-20261215-advisor-rereview-criterion-b-round2
> (recorded at commit d43d9b81; same decision record,
> evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md)
> plus the T2-T6 source-check addendum. The round-1 successor (ba1db30b)
> corrected the d01c/d0a1b69b draft per
> D-20261215-advisor-rereview-criterion-b; the original is preserved in git
> history at d0a1b69b. This revision is DOCUMENTS ONLY: no simulation, no
> implementation, no execution approval.

**STATUS: DRAFT FOR THE OWNER / HUMAN REVIEWER. NOT A DECISION. NOT AN
AUTHORIZATION.** This document presents, neutrally, the no-new-run alternative
ALONGSIDE the corrected one-shot run preparation (companion drafts in this
directory: runcard-v2-draft.md, t2-t6-checks-proposal.md), per
D-20261215-advisor-4item-disposition item 2
(evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md).

Internal rule context (unchanged by this document): the adopted release
protocol (D-20261213-g607-review-protocol) conditional-approval criterion (b)
= "GLS passes incl. gate-level CASE-3". On record, criterion (b) is
UNSATISFIED: the attempt1 T1 FAIL stands; the authorized-attempt CASE-3
verdict is INCONCLUSIVE/not exercised; the later run6 result is outside-grant
corroborating evidence only; T2-T6 are NOT RUN/HOLD. Nothing here relabels
criterion (b) as passed, waives it, or amends it.

## 1. What the current evidence package already carries

All items tracked and hash-pinned (clean-checkout sidecar of record:
evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json, manifest
v1.4; lineage f70f42e -> 927c47a6 -> bd018eb0; 320/320 clean-checkout
validated from its own commit):

1. **Gate-level attempt1 (negative result preserved honestly)** —
   evidence/G6/gls-evidence-d07v2-2026-12-14/ (Set E): T1 reset_idle_contract
   FAIL (RUNNING/ALERT pins X instead of 0; 2 check errors) and the X-escape
   monitor auto-abort at t=1.55 us; all other gate-level cases NOT RUN; full
   logs, verdicts.json, results.xml, harness pins, and the root-cause analysis
   (129 genuinely-un-reset datapath FF bits: record_data 104 + core.arg 20 +
   alt_row 4 + data_unit.running 1). Inventory clarification: Set E
   04-harness tracks the functional cell-model variant + its diff and the
   harness sources; the stock PDK model and UDP model are local-only in the
   attempt1 run dir (07-local-only-pointers.md), not tracked copies.
2. **RTL control 6/6 PASS** — the same acceptance tb passes all 6 cases at
   D07-v2 RTL. 6/6 on the RTL control; the cause of any later gate-level
   failure STILL REQUIRES INVESTIGATION and is not pre-attributed to a tb or
   RTL/gate divergence (runcard-v2-draft.md section 4 discloses the same;
   per D-20261215-advisor-rereview-criterion-b-round2 this replaces the
   earlier "not a tb defect" claim): Set E 03-rtl-control/.
3. **CASE-3 bounded diagnostic record** —
   evidence/tracking/g607-case3-gls-runcard-2026-12-14/ (run card pre-results
   pin at commit 3af93ae0; verdicts + adjudication addendum; nine tracked
   logs + final-hashes.json):
   the first scored run aborted on a stale LEN-oracle harness assertion
   BEFORE the collision (grant spent => authorized-attempt verdict
   INCONCLUSIVE/not exercised); run6 (outside grant) reached the full
   collision scenario with STOP-priority, STATUS, RX-prefix and held-terminal
   checks at known values, prior ticks=623 cycle-exact and $finish time
   identical to the RTL reference — but overflow was INFERRED from the
   preregistered named-state proxy (raw_rx_full/rx_push/reject_reason are
   combinational and absorbed into unnamed gates), so it is corroboration
   only, with no unconditional real-overflow/CASE-3 signoff.
4. **Physical signoff** — evidence/G6/g6-d07v2-run-20261213/ (run
   phys-d07v2-01): section-4 flow PASS 72/72 steps, 0 flow errors; STA 3
   corners 0 violations (worst slow 4.3313 ns); KLayout DRC 0 errors; LVS
   unique match; manufacturability Passed; antenna clean. Final GDS sha256
   8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36
   (40,411,592 B; retrieval:
   evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md).
5. **Official Tiny-TT precheck PASS** —
   evidence/G6/g606-precheck-d07v2-2026-12-14/: attempt2 PASS 10/10, exit 0,
   with the minimally-quoted info.yaml (sha256 9bf43572...; adoption
   D-20261214-u9-infoyaml-adoption; provenance
   evidence/tracking/u9-infoyaml-adoption-2026-12-14/). Attempt1's FAIL
   (unquoted ": " in the frozen info.yaml b836b13e...) is preserved.
6. **Full disclosures** — no SDF-annotated simulation is possible locally
   (no SDF-capable simulator; disclosed, Set E 05-model-limitations.md);
   functional zero-delay GLS evidence class; the functional cell-model
   variant is disclosed with its diff; the 129 un-reset datapath bits are a
   disclosed position; SDF-annotated GLS and any timing-in-GLS claim are
   explicitly out of scope.

## 2. What a new one-shot run would add (option (b) preparation)

A future prospective authorization for exactly one run under the corrected
card (runcard-v2-draft.md) would add:

1. A CASE-3 outcome under grant, which COULD YIELD PASS, FAIL, OR
   INCONCLUSIVE: the collision scenario exercised in a single scored run with
   the corrected D07-v2 LEN oracle (the deviation that aborted the prior
   first scored run is fixed and preregistered), the directed counter
   injection mechanism (with a bounded, separate pre-launch probe), and the
   hardened stop rule. The run MAY NEVER REACH the collision: a pre-witness
   abort records CASE-3 INCONCLUSIVE/not exercised under the runcard section
   9 item-5 sole verdict rule (round-2 corrected), so even a CASE-3 verdict
   is not guaranteed. A PASS relying on the overflow proxy is subject to the
   pre-launch adjudication standard (runcard-v2-draft.md section 8) and does
   not automatically unlock T2-T6.
2. NOT gate-level T2-T6 verdicts: a CASE-3-only authorization cannot yield
   them. The CASE-3 run may never reach the collision, and alone cannot
   produce a T2-T6 verdict; T2-T6 (t2-t6-checks-proposal.md: the five
   acceptance-tb cases at gate level, against the 6/6 RTL-control baseline)
   require ANOTHER authorization AFTER a qualifying CASE-3 result. That
   future authorization would SUPPLEMENT the record and would NEVER replace
   it — the T1 FAIL, the authorized-attempt INCONCLUSIVE, the outside-grant
   status of run6, and all disclosures are preserved.
3. A cleaner evidentiary story for the write-up: one authorized,
   hash-pinned, ledger-clean gate-level record instead of a spent grant plus
   outside-grant corroboration.

What it would NOT add (stated plainly): no SDF-annotated or timing GLS (no
SDF-capable simulator locally); no timing claim beyond the existing 3-corner
STA; no silicon or pad/electrical behavior; no erasure of the T1 FAIL; no
direct observation of the unmappable combinational overflow signals — the
overflow witness remains the preregistered proxy, and a human reviewer would
still decide whether proxy evidence satisfies criterion (b).

Costs/risks of option (b):
- A new prospective authorization is required (the prior grant is spent;
  D-20261215-case3-verdict-adjudication permits preparation only).
- Compute: roughly hours (ESTIMATE: the directed CASE-3 scenario is
  ~0.3-0.5 ms sim at ~7.8 us sim/s measured throughput, i.e. minutes of
  vvp wall time inside a 45 min/case budget; the T2-T6 acceptance binary is
  ~13 ms sim, estimated tens of minutes to ~1 h at gate level; bring-up
  probes and compile add more — all estimates from the attempt1 measurements).
- Residual X-artifact questions: the 129 un-reset datapath bits remain
  disclosed; a new run tests the 0-fill convention, it does not change
  silicon power-up behavior; an X finding would end the attempt
  (INCONCLUSIVE/FAIL on record).
- Any mismatch, timeout, or suspected harness defect ends the attempt with no
  retry (hardened rule) — the run could again end INCONCLUSIVE, spending
  another authorization for no new verdict.
- Harness implementation work (tb port, launcher, probes) must be built,
  reviewed, and hash-pinned BEFORE launch; that work itself carries
  review risk (the prior abort was caused by exactly such a harness defect).

## 3. Official competition context (recorded, not applied as a rule change)

Direct live recheck of the official pages on 2026-12-15 (docs/work-log.md,
commit 40769b83) records: "Gate-level simulation is STRONGLY RECOMMENDED" —
a recommendation, NOT a pass requirement. The official submission asks for a
public repo with RTL, tests, passing GDS + precheck, architecture/ISA docs,
assembler/toolchain with examples, and a verification write-up; judging has
no fixed weighting and weights the write-up heavily. The recheck explicitly
notes this does NOT amend the adopted internal rule (criterion (b) is an
internal release condition, stricter than the official requirement). STA and
GLS answer different questions; the package carries 3-corner STA (0
violations) and the official precheck PASS alongside the GLS disclosures.
Other recorded official facts relevant here: the ~10 ns pad round trip and
~66 MHz max output figures are organizer ESTIMATES (no CMOS5L silicon back
yet); designs need rst_n to reach a known state ("flops do not start at 0 on
an ASIC") — consistent with the disclosed 129-bit don't-care-until-written
datapath position.

## 4. Decision options (stated neutrally; no recommendation made here)

The advisor disposition (D-20261215-advisor-4item-disposition item 2)
recorded a recommendation to PREPARE option (b) documents for human review
alongside this alternative — that recommendation is recorded fact here; the
decision itself belongs to the owner/human reviewer.

**Option (a) — HOLD: no new run; retain the evidence for human review.**
Consequences: no new run is authorized; the existing evidence package —
physical signoff PASS, official precheck PASS 10/10, 3-corner STA 0
violations, RTL-control 6/6, the preserved negative gate-level record, the
outside-grant CASE-3 corroboration, and the full disclosures — is retained
as the record for human review. This option is a HOLD, NOT an approval for
release: choosing no new run is NOT itself a waiver and NOT itself a release
approval — a no-new-run/hold decision needs NO change to the internal rule
and leaves criterion (b) UNSATISFIED on record. Approval for release —
including any disposition recording criterion (b) as not-required-for-
release or waived — is a separate, express records/rule action with its own
disposition (option (c) below or an explicit human release decision) and
must be recorded expressly. Risks: the write-up must honestly carry
T1 FAIL + X-abort + INCONCLUSIVE authorized CASE-3 + no gate-level CASE-3
pass; against an official "strongly recommended" GLS line this is a weaker
verification story than option (b) would produce, though the official rules
do not require a GLS pass. No new compute, no new authorization, no new
failure modes.

**Option (b) — AUTHORIZE the corrected one-shot run (this preparation).**
Consequences: a separate prospective authorization is recorded; the harness
is implemented, reviewed and hash-pinned pre-launch; one scored run under the
hardened card. Best case would be a CASE-3 PASS (the outcome could yield
PASS, FAIL, or INCONCLUSIVE), plus gate-level T2-T6 verdicts only if the
separate acceptance binary is explicitly enabled. Risks as listed in section 2 (another
INCONCLUSIVE is possible; hours of compute; harness-build review burden).
T1 FAIL is NOT rerun and NOT erasable by any outcome.

**Option (c) — CHANGE THE INTERNAL RULE EXPRESSLY.**
Consequences: the owner/human reviewer records an express disposition that
amends or retires criterion (b) for release, WITH the risks, disclosures and
scope recorded (per the advisor disposition: do NOT relabel criterion (b) as
passed; record the change itself). This is a records/decision action, not an
engineering one: the evidence picture is identical to option (a) unless
combined with (b). Risk: weakening an internal gate that exists to protect
honesty — the record must show exactly what was given up (gate-level CASE-3
pass, T2-T6 verdicts) and what disclosures remain.

Combinations are possible (e.g. (b) now, with (a)/(c) mechanics decided on
its outcome, or (c) now with (b) as optional strengthening); the decision
record should state which.

## 5. On record regardless of option (unchanged by any choice)

- T1 FAIL (attempt1, 2026-12-14) stands; the X-escape root cause is disclosed.
- Authorized-attempt CASE-3 verdict: INCONCLUSIVE/not exercised (grant spent).
- Run6: outside-grant corroborating evidence only; overflow proxy-inferred;
  no unconditional real-overflow/CASE-3 signoff.
- T2-T6: NOT RUN / HOLD.
- Criterion (b): UNSATISFIED until an explicit human disposition.
- G6.07: REQUEST CHANGES; technical re-review ACCEPTED for handoff to human
  review (D-20261215-g607-rereview-accept); human release review PENDING
  (REQ-026/027); release NOT approved; no push or submission.

## 6. Provenance of this draft

Prepared 2026-12-15, documentation-only, for the owner/human reviewer;
successor revision corrects the d0a1b69b draft per D-20261215-advisor-rereview-
criterion-b + T2-T6 source-check addendum. Facts
trace to: the decision record
(evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md),
Set E (evidence/G6/gls-evidence-d07v2-2026-12-14/), the CASE-3 run-card
directory (evidence/tracking/g607-case3-gls-runcard-2026-12-14/), the
physical run records (evidence/G6/g6-d07v2-run-20261213/), the precheck
records (evidence/G6/g606-precheck-d07v2-2026-12-14/), the release manifest
v1.4 (evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json),
and docs/work-log.md (incl. commit 40769b83 for the official-page recheck).
Items labeled ESTIMATE are estimates; nothing else in this document is
projected or assumed.
