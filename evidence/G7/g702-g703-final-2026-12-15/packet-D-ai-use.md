# G7.02 Packet D — AI-use disclosure DRAFT (FINAL-STATE UPDATE, 2026-12-15)

**Scope: DRAFT ONLY — DRAFT FOR OWNER APPROVAL/EDITION.** This is the
[OWNER-FILL] target referenced by `evidence/G7/g701-release-docs-2026-12-15/
VERIFICATION.md` (one [OWNER-FILL] marker there). It replaces the 2026-12-03
draft's Packet D text (`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/
g702-draft.md`, section 5), refreshed per owner-delegated advisor disposition
D-20261215-advisor-4item-disposition (recorded `c9d4799f`): the disclosure
must describe what AI actually authored, tested or reviewed; where checks were
independent of the author; and what a HUMAN actually reviewed. **The whole
packet is DRAFT — owner review pending. No human attestation or entrant
endorsement language is used until the owner edits/approves the exact text.**
UPDATE (later 2026-12-15): under the owner delegation of human decisions to
the advisor session (D-20261215-owner-delegation-to-advisor, recorded
`4cb1a8ff`), the exact AI-use draft is routed to the advisor FOR FACTUAL
REVIEW/APPROVAL AS DELEGATE — explicitly NOT as a fabricated first-person
entrant statement and NOT as a human-review attestation. The human
examination gate remains OPEN: reviewer UNASSIGNED; no review was performed
by this delegation.

The competition allows AI tools and requires entrants to describe their usage
in the write-up (official submission requirements, live-checked 2026-12-15;
see `docs/work-log.md` entry for commit `40769b83` — repo-relative pointer;
the work log itself is an internal document and does not ship).

## 1. Draft release text (owner finalizes the [OWNER-FILL] fields)

> **AI use (DRAFT — owner statement pending).** This design was developed with
> AI coding agents working under the direction of the project owner, who set
> scope, approvals and dispositions throughout. The AI/agent contributions
> include: the candidate RTL and testbenches produced during the G2 candidate
> evaluation (candidate C128 core; the candidate selection itself was an owner
> decision recorded in the project decision records); the assembler and its
> supporting tools; the physical-build flow configuration; the verification
> harnesses and their execution; and the project documentation (architecture,
> operation, verification, limitations, tool guide, board bring-up plan, and
> the release review packets).
>
> **What the AI executed.** The verification layers were AI-executed:
> RTL-level simulation of the 15 baseline golden programs and the loader/
> switching matrix; gate-level simulation of the frozen netlist (functional
> zero-delay mode; the SDF-annotated limitation is disclosed in the
> limitations document); static timing analysis at 3 corners; and the official
> Tiny-Tapeout precheck (via the pinned flow image's KLayout). The physical
> GDS was produced by the pinned LibreLane flow (3.1.0.dev3, image digest
> `d109140b…`) run on the frozen inputs — no AI-generated layout.
> [OWNER: confirm the statement about the physical artifacts.]
>
> **Where checks were independent of the author.** Worker-produced outputs
> (documents, evidence subsets, validation runs) were re-verified by a
> coordinator session separate from the producing worker, and the release
> manifest's clean-checkout validation (320/320 hash checks from a bare
> `git archive` extraction) was executed independently of the session that
> produced the manifest revisions. The G6.07 technical re-review that
> accepted the manifest handoff for human review was performed separately
> from the producing coordinator. These are AI-to-AI separations of
> production and check; they are NOT human review.
>
> **What a human reviewed.** As of this draft, no human has performed the
> release review. The human release review (required before submission) is
> PENDING, and the reviewer has not yet been named. The owner made scope,
> approval and disposition decisions recorded in the project decision records
> (for example the G1 provisional-baseline approval, the G2 candidate
> selection, the G4.07 freeze acceptance, the U9 info.yaml adoption decision,
> and the GLS dispositions), and some approvals were exercised through
> owner-delegated technical review; none of these is a completed release
> review or a certification of the design. AI assistance is labeled as such
> throughout and is not presented as independent human review or
> certification; self-review is marked as self-review where used. AI agents
> did not impersonate any human or certifier.
>
> [OWNER-FILL: name the exact AI tool(s)/model(s) and versions used, and the
> date ranges.] [OWNER: add any personal statement the owner wants at the
> level of detail they prefer.] [OWNER: approve/edit the exact text above;
> until then this paragraph set is a draft and ships nowhere. Routing note
> (D-20261215-owner-delegation-to-advisor): the exact draft goes to the
> advisor for factual review/approval as delegate; the delegate's approval
> is NOT a human attestation and does not close the human examination gate.]
>
> An earlier AI-generated CPU experiment in a separate repository is not part
> of this project and is not included in this release.

## 2. Factual basis (from the work record; every item traceable)

| statement above | work-record basis (repo-relative) |
|---|---|
| AI agents designed/verified/documented under owner direction | decision records at `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`; work-log entries for commits `56ebc896` (G7 doc production scope), `88881420` (G6.07 dispositions), `e179b0bd` (U9 adoption) |
| G2 candidate C128 selected by owner | G2 decision register (referenced in the 2026-12-03 draft Packet D; freeze record `evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md`) |
| physical GDS by pinned LibreLane flow on frozen inputs; no AI-generated layout | manifest `flow_identity` (image digest + verification); `evidence/G6/g6-d07v2-run-20261213/` (run tag phys-d07v2-01, 72/72 steps) |
| gate-level simulation AI-executed; SDF limitation disclosed | `evidence/G6/gls-evidence-d07v2-2026-12-14/` (attempt1 report: iverilog has no SDF annotation support; functional zero-delay mode); CASE-3 adjudication record `evidence/tracking/g607-case3-gls-runcard-2026-12-14/` + decision D-20261215-case3-verdict-adjudication |
| official precheck via pinned flow image | `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` (attempt2 PASS 10/10) |
| coordinator independent re-verification of worker outputs | work-log: G7.04 board plan verification (coordinator hash/manifest/scan checks, `8d9d5a7a`); G7.01 doc-set verification (`d227cd0e`); advisor clarification at `c9d4799f`: "prior independent 320/320 verification was of 927c47a6 (v1.3); e0bcd62c validated bd018eb0 (v1.4) (coordinator)" |
| clean-checkout validation independent of manifest producer | `evidence/G6/g606-release-manifest-2026-12-14/clean-checkout-validation-v1.4-output.txt` (320/320 OK from bd018eb0); re-verified at d227cd0e per work-log (`69949b8a`) |
| G6.07 technical re-review separate from producing coordinator | decision D-20261215-g607-rereview-accept (recorded in `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`; work-log entry before the v1.4 validation section) |
| human release review PENDING; reviewer not yet named | manifest `status` ("release NOT approved"); `unresolved_issues` U1 (human reviewer identity + disposition, owner/coordinator action); advisor disposition item (1): reviewer-naming ask routed to owner (`c9d4799f`) |
| tools used | chipsim MCP (project acceptance track; the physical track was STOPPED by decision D-20261214-chipsim-physical-stop — no new chipsim physical action without authorization); LibreLane pinned image; iverilog v12.0; KLayout via the official precheck (Packet C §2) |
| no AI impersonation | no work-record instance of an AI agent presenting as a human reviewer; REQ-026 review-method description in the release docs |
| AI-use draft routed to advisor as delegate; human examination gate open | standing decision in `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md` (D-20261215-owner-delegation-to-advisor, commit `4cb1a8ff`): "send the exact AI-use draft to the advisor for factual review/approval as delegate — NOT as a fabricated first-person entrant or human-review attestation"; "HUMAN EXAMINATION GATE REMAINS OPEN … Reviewer UNASSIGNED; NO review performed by this delegation" |

## 3. Reviewer checks

1. The [OWNER-FILL] fields are filled by the owner (tools/models/versions,
   date ranges, personal statement).
2. Every named AI contribution maps to a work-record item (§2).
3. No AI impersonates a reviewer or certifier; AI-to-AI separation of
   production and check is NOT described as human review (§1 paragraph 3
   says so explicitly).
4. The text contains no human attestation or entrant endorsement beyond what
   the owner writes.
5. The final approved text replaces the [OWNER-FILL] marker in
   VERIFICATION.md before publication (Packet A row A1.21 gate).

## 4. Non-claims

- This packet is a DRAFT: it is not the owner's statement, it carries no
  attestation, and it is not approved for publication.
- It does not claim any human review of the design has occurred; the human
  release review is pending and the reviewer is not yet named.
- It does not claim silicon measurements: no CMOS5L silicon exists yet; pad
  round-trip (~10 ns) and ~66 MHz ceiling figures in the board plan are
  organizer estimates, labeled as such in that plan.
- The 2026-12-03 draft is preserved unchanged as history. No gate/status
  change.
