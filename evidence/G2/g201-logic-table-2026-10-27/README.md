# G2.01 logic-table-first draft — 2026-10-27

Owner sequence: "we need to create a logic table first", then "continue".
Immediate deliverable: docs/g2-logic-table-draft.md. Review state/condition/action/
next-state/timing/simultaneity before blocks, resource sizing or RTL extension.
This is document/source analysis, not an executable table, selected chip or G2 pass.

## Actual work

- Read Notion Theses, G2.01 goals/acceptance and its linked REQ-023/016/002.
- Read approved G1 and local workload/host/reset/safety/resource contracts.
- Two independent AI workers extracted SPI/I2C and UART/host/safety obligations.
- Parent wrote proposed elementary transitions and grouped workload logic tables.
- Separate read-only static reviewer checked the integrated draft; findings and
  disposition are retained alongside this file.
- Updated current next-step pointers in the representation/evaluation drafts
  and Notion, preserving unrelated history and acceptance/property values.

## Files / evidence scope

- `logic-table.md`: exact completed document snapshot; source hashes in checks.json.
- `spi-i2c-proposal.md`, `uart-safety-proposal.md`: independent source extractions.
- `static-review.md`, `review-disposition.md`: static AI review and parent handling.
- `source-inputs.json`: input file hashes and original task goal/acceptance.
- `checks.json`: document/preservation checks, not protocol tests.
- `notion-*-after.txt`: saved resulting decision/current-next-step record.
- Full before snapshots, update requests and metadata are in local session
  artifact folder `g201-logic-table-2026-10-27/`.

## Assumptions and remaining decisions

Existing G1 one-active-protocol scope; separate UART TX/RX; SPI full duplex;
20 MHz ±100 ppm and finite workloads are read as provisional approved contracts,
not measured silicon. No numerical constants/capacities/latencies are changed.
No toy model default or archived Qwen material is reused. Metadata for the Notion
fetches reports "as of 2026-10-21" even though this step is dated 2026-10-27; retain
that response metadata and do not infer latest-edit freshness from a fetch alone.

Row names are logical program phases, not dedicated fixed peripherals. Actual
sources/destinations/latency/dispatch/memory bandwidth and legal compound controls
are not yet selected. Source-time uncertainty, final-byte commit/terminal order,
UART timeout edges and specific I2C end/wait details remain explicit review items.
Owner review is pending. G2.01 remains In progress; G2 is not accepted. Three-
candidate scope/REQ-023 is not decided or changed by this step.

No RTL/config/model/test edit, simulation, compiler, formal, synthesis, routing,
physical qualification, public push or release was performed. Failed earlier
runs and protected ASIC/G1/history remain untouched. Static AI review and file
checks are neither independent human certification nor hardware verification.
