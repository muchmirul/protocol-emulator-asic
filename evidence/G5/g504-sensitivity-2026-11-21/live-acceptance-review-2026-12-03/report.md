# G5.04 — live-acceptance review (read-only)

Date: 2026-12-03
Scope: read-only cross-reference of the G5.04 evidence against the **live** G5.04
acceptance criterion (fetched from the Notion task card
`3f8c71b6-0183-81ed-88bb-f2b4e737bf80` at 2026-12-03T11:15Z). **No new simulation,
HDL, native run, checker, mutation, or fixture; no gate/REQ/status change; baseline
`57c21a7` unchanged. No Notion write; no git commit (parent commits).**

## Live acceptance criterion (verbatim, from the Notion card)

> Intentional timing, branch, data or loader-valid faults cause relevant tests to
> fail; excluded/unreachable cases have justification; required scenarios are not
> silently untested.

Live card properties: Status = **Backlog**; Gate critical = **Yes**; Dependency =
G5.01; Output = "Fault-injection results, coverage-gap review and updated
independent checks"; **Evidence property = (empty)**.

## Cross-reference (evidence vs each acceptance clause)

| Acceptance clause | G5.04 evidence | Method | Satisfied? |
|---|---|---|---|
| Intentional **timing** faults cause relevant tests to fail | `boundary-timing-branch-2026-11-25/`: peer-driven UART RX phase shift PSH=88 (zero margin, bit LOST, byte15 0xD2→0x69) and PSH=89 vs clean PSH=0; 5/5 verdict PASS + 5/5 negative controls (tampered capture → checker detects) | Fresh HDL simulation under `c09a6a0` (provenance clarified 2026-12-03; REV-2 checker replay) | Yes (evidence level) |
| Intentional **branch** faults cause relevant tests to fail | `boundary-timing-branch-2026-11-25/`: one-line DUT core mutant `g2_c128.sv:309` `serial_dir=held_record[111]`→`~held_record[111]` in isolated copy vs clean twin; 5/5 verdict PASS + negative control | Fresh HDL simulation under `c09a6a0` | Yes (evidence level) |
| Intentional **data** faults cause relevant tests to fail | `read-data-endtoend-2026-11-24/`: DUT READ_RX vs independently decoded wire payload, 5/5 PASS, 2 isolated log mutations detected (data `c369`→`0069`; count 2→3); `native-faults-2026-11-21/`: READ_RX XOR-bit-0 data fault | Checker-only over retained captures (+ native fault for selected case) | Yes (evidence level) |
| Intentional **loader-valid** faults cause relevant tests to fail | `loader-stop-safety-2026-11-25/`: 12/12 directed A–E matrix — B-incomplete (128/256)→INCOMPLETE(07)→FAULT; C-badcrc (CRC 0x248A≠0x03D6)→IMGCRCE(08)→FAULT; E-illegal-start (from EMPTY / after FAULT / after RECOVER)→BADSTATE(04); per-case vvp exit 0; first-failure retained | Fresh HDL simulation under `c09a6a0` (item 4b) | Yes (evidence level) |
| **Excluded/unreachable** cases have justification | `exclusion-classification-2026-11-25.md`: SPI CS / PHASE (and D05 carry-forwards) classified tested / limited-deferred / provably-unreachable with justification; clock-**stretch** = limited/deferred (not modeled as a distinct decoder event) | Analysis-only | Yes (with the stretch caveat) |
| **Required scenarios not silently untested** | `traceability-2026-11-21/` (26-Must matrix; owner-approved reconciliation 2026-11-22: "G5.04 is OPEN, not passed and not signed off"); coverage-gap crosswalk `crosswalk-2026-12-03/report.md` | Analysis-only | Yes (evidence level; 26-Must scope retained) |

## Conclusion

**The G5.04 evidence substantively satisfies the live acceptance criterion at the
evidence level**: all four fault categories (timing, branch, data, loader-valid)
have named fault-injection evidence that causes the relevant tests to fail, with
negative controls (tamper-detection); excluded/unreachable cases carry a recorded
classification with justification; and the required scenarios are tracked by the
26-Must matrix rather than left silently untested. The Gap 3 method-provenance
question that the crosswalk flagged is now resolved (the boundary/branch captures
are fresh HDL outputs under `c09a6a0`; REV-2 is checker replay only), so the
timing and branch clauses rest on fresh-simulation evidence.

**G5.04 as a gate is NOT closed** (this is a review, not an acceptance):
- Live **Status = Backlog**; the card's **Evidence property is empty**; **no owner
  disposition** of the two new packages (boundary/branch, loader/stop) is recorded.
- **G5.03 reset/STOP discrepancy** (B17 releases protocol OE on the 2nd sampled
  edge of reset/deselect/STOP) is open under D07-v2 (adopted, not installed into
  B17) and is explicitly excluded from the loader/stop package's credit.
- **Clock-stretch** is classified limited/deferred (not modeled as a distinct
  decoder event), so it is not asserted by a check.
- Gate critical = Yes; closure requires the owner disposition + the stage-review
  gate decision, not this read-only review.

## Non-claims

No G5.04 gate pass, closure, or acceptance. No new simulation, HDL, native run,
checker, mutation, or fixture was performed (read-only; no tool launched). The
frozen baseline `57c21a7` and all prior evidence are unchanged. No Notion write,
no git commit by this review. No claim that the empty Evidence property or the
Backlog status was changed.

## Provenance

- Live card: Notion `3f8c71b6-0183-81ed-88bb-f2b4e737bf80`, fetched
  2026-12-03T11:15Z (acceptance, status, gate-critical, empty Evidence property).
- Evidence: `evidence/G5/g504-sensitivity-2026-11-21/` —
  `boundary-timing-branch-2026-11-25/` (+ `provenance-clarification-2026-12-03.md`),
  `loader-stop-safety-2026-11-25/`, `read-data-endtoend-2026-11-24/`,
  `exclusion-classification-2026-11-25.md`, `traceability-2026-11-21/`,
  `native-faults-2026-11-21/`, `crosswalk-2026-12-03/report.md`.
- Generated: 2026-12-03, read-only.
