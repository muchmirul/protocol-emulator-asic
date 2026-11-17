# G1 revision 1.1 — Acceptance corrections

> **Owner approval — 2026-10-16:** G1 is approved as a **provisional baseline for G2**.
> See [g1-approval.md](g1-approval.md) for the questionnaire decisions and conditions.
> Resource targets are temporary; detailed timing/electrical/interface proposals
> remain assumptions to test. Material changes need owner review. Pending-approval
> wording in the earlier review text below is historical, not the current status.
> This approval is not hardware verification or public-release permission.

Date: 2026-10-16. User authorized the correction, not G1 gate approval.
G1.01 remains owner-approved; G1.02–G1.07 remain Review and G1 In review.
This is a specification/acceptance correction, not hardware verification.

## What changed and why

### 1. New-protocol evidence (REQ-002, REQ-024; V02, V24)

Previously V02 only required the baseline examples. REQ-024/V24 permitted a
materially different operating case. Those checks could all pass with only
UART/SPI/I2C variants and no genuinely new protocol demonstration.

Corrected closure requires at least one previously unimplemented protocol
distinct from UART/SPI/I2C, selected after the G4 hardware/interface freeze.
The selection must postdate the frozen RTL, synthesis parameters, mapped hardware
and loader/interface hashes. Load its generic program/configuration through
the same loader. Independent data and pin-timing checks must demonstrate its
declared contract within implemented resources. Record selection, program,
checker and hardware hashes. Mapped hardware means the mapped implementation
revision used for the comparison; this does not move routed GDS or pad
qualification ahead of their existing stages. New assembler/checker software may
be written after freeze; frozen execution semantics/resources and loader hardware
may not change to make the held-out protocol work. V02 baseline evidence is
gathered at G4; final new-protocol closure also requires V24 at G5. A rate/mode/length variation of a
baseline protocol is extra stress evidence, not a replacement. Host support
must not execute the timed behavior claimed for the ASIC.

No protocol is selected now. If frozen hardware must change, preserve the
failed attempt, re-freeze, and select a different unimplemented protocol for a
new held-out experiment. One added protocol does not prove universal coverage.
The organizer requires post-fabrication flexibility; this freeze/held-out
procedure is our engineering acceptance method, not an organizer-prescribed test.

### 2. Submission eligibility (REQ-005, REQ-007; V05, V07; Notion D08)

The current Notion MASTER explicitly records one entry per team, but G1 only
had a generic rule-recheck obligation. The release checks now require recorded
team/entry identity, current-rule confirmation and no duplicate team entry.
A duplicate or unconfirmed identity blocks submission readiness. The actual
receipt and release record must unambiguously link the same entry, repository,
release commit and on-time timestamp within the confirmed cutoff. These are future G7 checks, not claims of eligibility or entry.

## Source-review addendum

Read current Notion MASTER §0, CANONICAL, D09, D08, G1 acceptance and the live
28-row requirement register. MASTER/D09, updated around07:18Z, record review
of the original October10 FAQ after the original G1 source collection. This
correction read those source-review records; it did not directly reread the
private email. That is a source-freshness update, not a contradiction of the
historical G1 limitation. No private mailbox link or correspondence is included
in this repository. No pad measurements follow from that FAQ review.

A separate read-only public audit retrieved the official announcement at09:36Z;
its SHA256389adfe7e65538c947f03d11915eafb5816ee1138fba6091af7c840d2d5caeab
matches the G1 source. Official CMOS5L template/action/support branch heads also
matched the pinned revisions. Current public allocation remains6x4; no final
submission form or exact cutoff/timezone was established. The one-entry rule
comes from the current internal organizer-FAQ record, not the public announcement.

REQ-027's human-reviewed-tests release condition remains an internal stronger
acceptance control; organizer AI-use disclosure alone does not establish that
review. Neither AI review nor this correction satisfies the human-review condition.

## Impact and unchanged boundaries

- Current review documents and the revision1.1 machine-readable matrix supersede
  the weaker acceptance wording. The approved G1.01 snapshot and all files in
  evidence/G1/specification-2026-10-16 remain unchanged; its SHA manifest applies
  to commit8efdccd, not revised current docs. New correction evidence is separate.
- Notion requirement IDs/classes/priorities/states stay unchanged. REQ-024's
  statement and relevant acceptance fields are tightened; future G4.07/G5.05
  acceptance and G7 checklist are aligned. No implementation task starts.
- No clock, image size, buffers, pins, transfer length, watchdog, stretching,
  rate, electrical fixture, tile allocation, tool pin or RTL/test constant changes.
- G2 must assess useful generality under the combined finite-resource limits;
  G1 does not establish actual mapping, image fit, response latency or physical fit.
  Any later change to those limits needs owner-reviewed impact and affected reruns.
- Architecture/memory selection, real pad/board qualification, Fast-I2C latency
  compensation, routed clock/area and final release form/timezone remain open.

## Verification, tools and review

Project .venv Python runs the original27 document/arithmetic/preservation checks
and the correction coverage checks. Correction validation compares the Markdown
obligations with the current28-row JSON matrix, checks unchanged classification,
Not-run states, original evidence and user files, and historical manifest hashes
at commit8efdccd. It does not execute protocol hardware. Read-back checks verify
Notion acceptance and unchanged approval/verification states. Exact output and
commands are in evidence/G1/correction-2026-10-16.

Tools: Notion MCP for current source/acceptance/readback; Python and exact edits
for documents/JSON/hashes; project .venv for checks; Git for local history;
separate read-only AI review for consistency. No ChipSim, protocol simulation,
formal, synthesis, route or precheck job. AI assistance is not human certification.

## Owner decision

The correction request authorizes these edits. It does not approve all G1
specifications or authorize G2/publication. Please review the revised G1 package
and explicitly approve G1.02–G1.07 as the specification baseline, or request changes.
