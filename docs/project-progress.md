# Current project progress

Reconciled against live Notion on November 10, 2026 (supersedes the
November 9, 2026 reconciliation). Notion is the decision/task authority; this
is its local progress mirror. Original dated reports and failed attempts
retain their historical meaning.

| Work package | Current status | Established progress and remaining work |
| --- | --- | --- |
| [G2.01](https://www.notion.so/3f8c71b60183814089b5f88f87d82319) — semantics and harness | Done | Complete within the agreed finite scope: executable/tested A32/B64/C128, reusable harness, observation/cost definitions, selected native coverage and evidence review. |
| [G2.02](https://www.notion.so/3f8c71b6018381848e04f4454f44ef9b) — candidate A (A32) | Done | Six baseline mappings mapped and simulated (UART TX/RX 115200, SPI0/SPI3, I2C 100/400 kHz); SPI average rate 714,286 baud (28.6% below the 1 MHz contract) recorded as the negative result; cycle-budget.md complete. Evidence: evidence/G2/g202-mapping-2026-11-09/. |
| [G2.03](https://www.notion.so/3f8c71b60183814ea013e8219e0cf7d3) — candidate B (B64) | Done | Five of six baseline mappings PASS; UART RX 115200 open (bit sampling correct within a byte, inter-byte drift, 12-14 of 16 bytes) recorded as the candidate's open issue; cycle-budget.md complete. Evidence: evidence/G2/g203-mapping-2026-11-09/. |
| [G2.04](https://www.notion.so/3f8c71b6018381ce8f30c864e1a7149e) — candidate C (C128) | Done | Six of six baseline mappings PASS plus three extended I2C behavior probes (repeated START, clock stretching, conditional NACK/ACK), each native + chipsim + independent checker; cycle-budget.md complete. Evidence: evidence/G2/g204-candidate-c-2026-11-09/. |
| [G2.05](https://www.notion.so/3f8c71b6018381908a7becf2812f5bf2) — implementation feasibility | Done | All three integration adapters verified natively (A32 3522 / B64 28037 / C128 8771 ticks); all three cores synthesized at 8x4 (0 unmapped / 0 latches / 0 lint); C128 full PnR closed: zero OpenROAD DRC, post-route 418,112 um^2 (34.6% core), clean post-route STA at all three corners, 0 PDN / 0 antenna, Magic DRC COUNT 0. Evidence: protocol-emulator-asic-g2-physical/g205-candidates-20261110/report-synthesis.md. |
| [G2.06](https://www.notion.so/3f8c71b6018381e3889fd0ccdb663d23) — compare/select | Done | REQ-023 measured comparison on one common workload and five cost axes; provisional selection C128 / 20 MHz / 256-byte FF store (no SRAM); ADR-001 drafted in the D03 required format; cost erratum applied (+8.0% vs B64). Evidence: evidence/G2/g206-comparison-2026-11-10/. |
| [G2.07](https://www.notion.so/3f8c71b6018381958356e710552341ba) — architecture review | Done (v1.0-draft) | Review record with the explicit self-review limitation (REQ-026); architecture specification v1.0-draft (verified field-by-field against the assembler and RTL, seven pre-baseline corrections); operation/configuration contract v1.0-draft; hash manifest. Evidence: evidence/G2/g207-baseline-2026-11-10/ + docs/. |

[G2 stage](https://www.notion.so/3f8c71b60183816898a8dad3876e1550):
**Blocked in Notion, presented for owner acceptance** (past planned finish
2026-11-08). All five stage outputs now have evidence: candidate models
(G2.01), mapped programs (G2.02/03/04), cycle budgets (per-mapping
cycle-budget.md), memory feasibility builds (G2.05, incl. the C128 full PnR),
and the architecture decision record (G2.06 comparison + ADR-001 draft + G2.07
review/spec/contract). The provisional baseline is C128, 20 MHz (49.995 ns
screening), 256-byte FF image store, 16B/16B FF TX/RX buffers, no SRAM. The
gate decision brief (docs/g2-gate-decision-brief.md) maps each exit criterion
and stage output to its evidence. The active ASIC build remains the G0
counter; G0 passed its scoped flow check; G1 is the approved provisional
specification baseline.

Status-sync note: the Notion work-package Status properties (G2.01 In
progress, G2.02-04 Backlog, G2.05/06 In progress, G2.07 Blocked) lag the
completed deliverable states above; updating them is an owner action at gate
acceptance (Notion = decision authority).

G3 preparation (pre-gate, no G3 work executed): the G3.01 operation test
matrix v0.1-draft is written (docs/g301-operation-test-matrix-v0.1-draft.md),
covering all 28 operations, row-level legality, control flow, timers/due/
limit/gate, data-path boundaries, pin/route/policy, host transitions and
simultaneous effects; every entry verified against the assembler/RTL. On gate
acceptance: update the Notion ADR-001 page, apply the owner record decisions
(info.yaml 6x4 -> 8x4, cmos5l branch), then start G3.01.

Historical: the November 9, 2026 reconciliation of this file (G2.02-04/05/06
in progress, G2.07 blocked on mappings) is superseded; its underlying
documents (g201 completion report, requirement disposition, G0/G1 reports)
remain in force as written.
