# Harness refinement and session compaction events

Append-only safe summaries. Requests do not prove completion. This journal starts retrospectively; it does not prove that every earlier event was exposed.

## 2026-11-17T10:06:55+00:00 — Harness refinement and compaction tracking required

- Owner now requires every observed harness refinement and session compaction recorded in the local repository and Notion, alongside engineering progress. Rule appended to `AGENTS.md`.
- New local event journal: `docs/session-events.md`; detailed safe event history under `evidence/tracking/g1-to-g4-history-2026-11-17/`.
- Record requests separately from completed outcomes; append on automatic notice or resumption and reconcile missed exposed events before continuing. No external automatic hook is installed or claimed.
- Retrospective session-event audit started alongside the G1/G2/G3 history audits. Hidden reasoning/raw transcripts/credentials will not be published. Missing timestamps/history will be explicitly marked unknown.

### 2026-11-17T10:06:55+00:00 — Completed harness memory update (agent-managed)

- Event ID: `asic-qwen-harness-events-tracking` (global memory); created via `rlm.harness.create_memory` with a successful returned entry.
- Change: persist the owner requirement to append safe refinement/compaction event summaries in local repo and Notion; local-only scope, request/outcome distinction and resumption reconciliation.
- Earlier preference memory `asic-qwen-always-repo-notion-push` was updated this turn to supersede its obsolete push requirement with local-only tracking.
- No DUT source, timing constants or stage acceptance changed. Next: audit and publish historical events and G1-through-current progression.

### 2026-11-17T10:10:40+00:00 — Completed correction to persisted tracking preference

- Stable memory ID: `asic-qwen-always-repo-notion-push`; successful `rlm.harness.update_memory` retained its ID and changed the title to **ASIC qwen: append progress in LOCAL repo and Notion**.
- Outcome: persisted the owner's explicit local-only clarification and removed the obsolete push requirement. Remote publication is not required or authorized by this tracking request.
- This is an observed direct memory edit, not a `refine.run` completion; it is counted separately in the event journal. No engineering evidence or acceptance changed.
