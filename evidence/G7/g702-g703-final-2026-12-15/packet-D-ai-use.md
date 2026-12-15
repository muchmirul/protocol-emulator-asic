# G7.02 Packet D — AI-use disclosure DRAFT (FINAL-STATE UPDATE, 2026-12-15)

**SUCCESSOR REVISION (2026-12-15):** corrected per the advisor's Packet-D
exact-text disposition (REQUEST DOCUMENT CORRECTIONS — not factual approval of
the `998d2208` text as written) plus the advisor's source-pointer addendum
(ADR-001 recommendation-vs-acceptance distinction; B17 RTL baseline
citations; pinned D07-v2 input labeling per the install receipt 3/7; pinned
flow -> D07-v2 GDS -> precheck attempt 2 on the same GDS). Superseded text is
preserved in git history; the directory MANIFEST is regenerated.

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
> scope and approvals. Direct human decisions recorded in the project decision
> records include the G1 provisional-baseline scope approval, the G2 acceptance
> of the selected C128 baseline (the agent's C128 recommendation and the
> owner's acceptance are distinct acts), and the G4.07 freeze acceptance.
> Technical dispositions on the U9 info.yaml question and on the CASE-3/GLS
> questions were made by an owner-delegated AI advisor session and are
> attributed to that delegation, not to a human reviewer. The AI/agent
> contributions include: the candidate RTL and testbenches produced during the
> G2 candidate evaluation (candidate C128 core); the assembler and its
> supporting tools; the physical-build flow configuration; the verification
> harnesses and their execution; and the project documentation (architecture,
> operation, verification, limitations, tool guide, board bring-up plan, and
> the release review packets).
>
> **What the AI executed.** Agents ran functional, zero-delay gate-level
> simulation of the mapped D07-v2 netlist: T1 failed; the authorized CASE-3
> attempt stopped before the collision; T2–T6 were not run. A later CASE-3
> diagnostic was outside that grant and is corroboration only. The
> SDF-annotated limitation is disclosed in the limitations document. Earlier
> RTL-level functional runs (the 15 baseline golden programs and the
> loader/switching matrix) were against the frozen B17 RTL baseline, not the
> final D07-v2 artifact. Static timing analysis (3 corners) and the DRC/LVS
> runs were on the final physical data. The precheck was the local official
> precheck.py run with KLayout from the pinned flow image; it is not an
> organizer certification. Agents prepared the flow inputs and invoked the
> pinned LibreLane flow (3.1.0.dev3, image digest `d109140b…`), which
> generated the final D07-v2 GDS.
>
> **Where checks were independent of the author.** Named worker-produced
> outputs (the release documentation set, the board bring-up plan, the
> criterion-(b) preparation documents, the review packets) were re-verified
> by a coordinator session separate from the producing worker, via hash,
> manifest, and content checks recorded in the project work log. The
> delegated AI advisor independently checked 320 tracked entries from the Git
> objects at v1.3 (927c47a6; receipt 6d905485) and accepted the evidence
> package for handoff to human review. The coordinator validated 320/320
> against v1.4 (bd018eb0; receipt e0bcd62c). These checks establish file
> integrity for the specified revisions, not design correctness or human
> signoff. The coordinator's v1.4 validation is an integrity check of the
> successor revision by its producing session; the independent-session checks
> are the advisor's v1.3 verification and the separately performed G6.07
> technical re-review. These are AI-to-AI separations of production and
> check; they are NOT human review.
>
> **What a human reviewed.** No human examination of the generated tests or
> release evidence is recorded under the release-review protocol; reviewer
> unassigned. The human release review (required before submission) is
> PENDING. This records the protocol state; it is not a claim that no person
> ever looked at any artifact. The owner made the direct human decisions
> listed above (G1 provisional scope, G2 acceptance, G4.07 freeze); the U9
> and CASE-3/GLS dispositions were made by the owner-delegated AI advisor
> (routing recorded in the project decision records). None of these is a
> completed release review or a certification of the design. AI assistance is
> labeled as such throughout and is not presented as independent human review
> or certification. AI agents did not impersonate any human or certifier.
>
> [OWNER-FILL: name the exact AI tool(s)/model(s) and versions used, and the
> date ranges — EDA tools are named separately; they are not AI models. For
> historical gaps where a version is not recorded, say so or omit.]
> [OWNER: add any personal statement the owner wants at the level of detail
> they prefer.] [OWNER: approve/edit the exact text above; until then this
> paragraph set is a draft and ships nowhere.]

## 2. Factual basis (from the work record; every item traceable)

| statement above | work-record basis (repo-relative) |
|---|---|
| AI agents designed/verified/documented under owner direction | decision records at `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`; work-log entries for commits `56ebc896` (G7 doc production scope), `88881420` (G6.07 dispositions), `e179b0bd` (U9 adoption) |
| G2 acceptance of the selected C128 baseline (direct human decision); the agent's C128 recommendation is distinct from the owner's acceptance | `docs/adr/ADR-001.md:3–9` (commit `7c7e1993`) — "Deciders: dev agent (G2.06 comparison), subject to owner review at the G2 gate"; `evidence/tracking/g1-to-g4-history-2026-11-17/g2-history.md` §Current evidence and decision; freeze record `evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md` |
| agents prepared the flow inputs and invoked the pinned LibreLane flow, which generated the final D07-v2 GDS | manifest `flow_identity` (image digest + verification); `evidence/G6/g6-d07v2-run-20261213/` (run tag phys-d07v2-01, 72/72 steps) |
| GLS functional zero-delay on the mapped D07-v2 netlist: T1 FAIL; authorized CASE-3 stopped before the collision; T2–T6 not run; a later CASE-3 diagnostic was outside the grant = corroboration only; SDF limitation disclosed | `evidence/G6/gls-evidence-d07v2-2026-12-14/` (attempt1 report: iverilog has no SDF annotation support; functional zero-delay mode); CASE-3 adjudication record `evidence/tracking/g607-case3-gls-runcard-2026-12-14/` + decision D-20261215-case3-verdict-adjudication |
| local official precheck.py with KLayout from the pinned flow image — not an organizer certification; attempt 2 tested the final D07-v2 GDS with the quoted info.yaml | `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` (attempt2 PASS 10/10) |
| coordinator re-verification, scoped to the named worker outputs actually checked (no blanket independent reproduction of verification runs claimed) | work-log: G7.04 board plan verification (`8d9d5a7a`); G7.01 doc-set verification (`d227cd0e`); criterion-(b) set (`d0a1b69b`); G7.02/G7.03 packet set (`998d2208`) — hash/manifest/content checks |
| 320/320 checks split by revision and actor: advisor independent check of v1.3 (927c47a6; receipt 6d905485) from Git objects; coordinator v1.4 validation (bd018eb0; receipt e0bcd62c) is a same-actor integrity check, NOT claimed independent; re-verified at d227cd0e (`69949b8a`) | advisor re-review record (D-20261215-g607-rereview-accept); `evidence/G6/g606-release-manifest-2026-12-14/clean-checkout-validation-v1.4-output.txt`; advisor clarification at `c9d4799f` |
| G6.07 technical re-review separate from producing coordinator | decision D-20261215-g607-rereview-accept (recorded in `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`; work-log entry before the v1.4 validation section) |
| human release review PENDING; reviewer unassigned; no human examination recorded under the protocol (not a claim that no person ever looked at any artifact); current routing per `4cb1a8ff` (superseded: the earlier owner-naming ask at `c9d4799f`) | manifest `status` ("release NOT approved"); `unresolved_issues` U1; D-20261215-owner-delegation-to-advisor (`4cb1a8ff`) |
| tools used | chipsim MCP (project acceptance track; the physical track was STOPPED by decision D-20261214-chipsim-physical-stop — no new chipsim physical action without authorization); LibreLane pinned image; iverilog v12.0; KLayout via the official precheck (Packet C §2) |
| no AI impersonation | no work-record instance of an AI agent presenting as a human reviewer; REQ-026 review-method description in the release docs |
| AI-use draft routed to advisor as delegate; human examination gate open | standing decision in `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md` (D-20261215-owner-delegation-to-advisor, commit `4cb1a8ff`): "send the exact AI-use draft to the advisor for factual review/approval as delegate — NOT as a fabricated first-person entrant or human-review attestation"; "HUMAN EXAMINATION GATE REMAINS OPEN … Reviewer UNASSIGNED; NO review performed by this delegation" |
| 15 golden programs / loader-switching functional runs were against the frozen B17 RTL baseline | `evidence/G4/g405-budgets-2026-11-17/reconciliation.md`; `evidence/G4/g404-switching-2026-11-17/work-report-b17.md` |
| stream-out inputs labeled pinned D07-v2, not unchanged B17 — 3 of 7 candidate RTL files differ per the install receipt (`g303_nibble_host.sv`, `g2_c128.sv`, `g2_record_fetch.sv`; 4 identical) | `evidence/G6/g6-d07v2-run-20261213/install-receipt-20261213.json` (pre_pins_b17 vs post_pins_d07v2; 3/7 re-verified by the coordinator 2026-12-15) |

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
6. The GLS wording cannot be read as a successful verification layer, and
   the human-examination statement is protocol-scoped (not a claim that no
   person ever looked at any artifact).

## 4. Non-claims

- This packet is a DRAFT: it is not the owner's statement, it carries no
  attestation, and it is not approved for publication.
- It does not claim any human review of the design has occurred; the human
  release review is pending and the reviewer is not yet named.
- It does not claim silicon measurements: this design has no silicon
  measurements; pad round-trip (~10 ns) and ~66 MHz ceiling figures in the
  board plan are organizer estimates, labeled as such in that plan.
- The 2026-12-03 draft is preserved unchanged as history. No gate/status
  change.
- The unrelated CPU-experiment aside was removed from the §1 draft prose per
  the advisor's Packet-D disposition (not essential to the disclosure); the
  isolation fact remains in the project context records.
