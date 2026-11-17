# G2 gate decision brief (2026-11-10)

One-page consolidation of the evidence supporting the G2 gate decision. The
Notion stage page remains the decision authority; this brief is the
repository view of the same evidence, for the owner's acceptance review.

## Gate status

- Stage: G2 — Architecture exploration and selection
- State: **Blocked** (awaiting owner acceptance; past planned finish 2026-11-08)
- Decision requested: accept the G2 stage with the provisional baseline and
  release G3.

## Exit criteria (G2 stage page) vs evidence

| exit criterion | satisfied by |
|---|---|
| At least three bounded candidates compared | G2.06: A32 / B64 / C128 compared on one common workload (six baseline mappings + three extended I2C probes) and a five-axis total-cost definition (area, timing closure, capability, implementation risk, power) — evidence/G2/g206-comparison-2026-11-10/comparison.md (REQ-023) |
| Chosen candidate supports baseline in the model | C128: 6/6 baseline mappings + 3/3 extended probes PASS (native iverilog + chipsim + independent checkers) — evidence/G2/g204-candidate-c-2026-11-09/; the baseline is specified in docs/architecture-spec-v1.0-draft.md and docs/operation-config-contract-v1.0-draft.md |
| Critical structures have implementation evidence | G2.05: all three candidate cores synthesized at 8x4 (0 unmapped / 0 latches / 0 lint errors); C128 full PnR: zero OpenROAD DRC, post-route 418,112 um^2 (34.6% core utilization, inside the provisional 40% objective), clean post-route setup/hold/cap/slew at all three corners, zero PDN / zero antenna violations, Magic DRC COUNT 0 — protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md |

## Stage outputs (5 of 5 evidenced)

| stage output (G2 stage page) | evidence |
|---|---|
| 1. Candidate models | G2.01: three executable bounded models (A32/B64/C128) with the validated harness — evidence/G2/g201-completion-2026-11-09/ |
| 2. Mapped programs | G2.02 (A32: 6/6; SPI 714,286 baud negative recorded), G2.03 (B64: 5/6; UART RX open issue recorded), G2.04 (C128: 6/6 + 3 extended) — evidence/G2/g202-mapping-2026-11-09/, g203-mapping-2026-11-09/, g204-candidate-c-2026-11-09/ |
| 3. Cycle budgets | cycle-budget.md in each of the three mapping directories above (measured cost models, per-protocol timing grids) |
| 4. Memory feasibility builds | G2.05: synthesis + C128 full PnR (see exit-criteria table); 256-byte FF image store + 16B/16B FF TX/RX buffers, no SRAM (no SRAM checks apply) |
| 5. Architecture decision record | G2.06 measured comparison + provisional selection (REQ-023); draft ADR-001 in the D03 required format — docs/adr/ADR-001.md; G2.07 review record (self-review limitation recorded, REQ-026) + architecture spec + operation/configuration contract — docs/g2-architecture-review-2026-11-10.md, architecture-spec-v1.0-draft.md, operation-config-contract-v1.0-draft.md, evidence/G2/g207-baseline-2026-11-10/input-manifest.json |

## Audit trail (both passes 2026-11-10)

1. ADR-001 restructured to the D03 nine-field required record; cost erratum
   applied (premium vs B64: +2.0% -> +8.0%; power values corrected);
   conclusion unchanged.
2. Architecture spec verified field-by-field against the assembler and the
   RTL; seven pre-baseline draft corrections (PHASE header layout, WAIT arg,
   condition-code table, fault model, LOOP target, kind range, host-cost
   formula). No measured evidence invalidated.
3. Committed-state replay (REQ-025/026 style): the G2.05 repo at 494ed1e
   reproduces all three adapter results exactly (ticks 3522 / 28037 / 8771,
   done=1 fault=0 reason=01). Documentation-only follow-up 521dc01 renumbered
   the report's Magic-DRC section (no content or figure changes).

## Decisions requested from the owner

1. Accept the G2 gate with the provisional baseline: **C128**, 20 MHz
   (49.995 ns screening clock), 256-byte FF image store, 16B/16B FF TX/RX
   buffers, no SRAM.
2. Approve ADR-001 (draft at docs/adr/ADR-001.md) and update the Notion
   ADR-001 page from "NOT SELECTED".
3. Record the open owner items: info.yaml tiles 6x4 -> 8x4; obsolete cmos5l
   branch references; push approval for local commits (work repo 4272f9d +
   follow-ups; G2.05 repo 494ed1e).

## Consequence of acceptance

- G3 (seven work packages, planned 2026-11-09 to 2026-11-22) starts with
  G3.01 operation-level equivalence tests against the verified spec.
- ADR-002 / ADR-003 (clock/memory baseline; integration scope) unblock.

## Known open items (none block acceptance)

- B64 UART RX inter-byte drift (12-14 of 16 bytes; recorded; B64 retained as
  fallback candidate).
- A32 SPI 714,286 baud (28.6% below the 1 MHz contract; recorded negative;
  the reason A32 is rejected).
- Self-review limitation: no human architecture certification (G0 D07
  precedent, recorded in the review record).
- Speed claims are at the simulated level (internal 20 MHz clock, behavioral
  wire model); on-pad and silicon claims are explicitly not made (REQ-020
  qualifications, comparison.md section 6).
