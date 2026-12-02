# Independent Notion-tracked workflow

Read `PROJECT_CONTEXT.md` first for the latest work, last actual experiment,
current HOLD/approval boundary, blockers and next permitted step. It is a local
handoff, not a replacement for live Notion decisions or exact execution grants.
Before each meaningful work step, record scope/authority and in-flight state;
after completion, failure, interruption or handoff, update that file and append
a dated entry to `docs/work-log.md`. Record actual attempts/results/limits and
evidence links; distinguish tests from review/publication. Preserve old entries
and frozen evidence. If the handoff and live authority disagree, stop/reconcile.

Read docs/g1-approval.md and docs/workflow-separation.md before changes.
Before each engineering step, read the owner-adopted project development rules:
https://www.notion.so/3fdc71b601838188b94dd4a0235247f6 (All Theses — Core Convictions and Development Rules).
Notion is the current thesis/decision source; do not create a competing local rule list.
Use the evidence of the work as the primary source for engineering status: check the exact revision, inputs, outputs, failures and limits. Use explicit decision records for approvals. If a summary or tracker label conflicts, correct the summary; never infer a pass or permission.
Work in `/home/dev/protocol-emulator-asic-qwen` (`bab32f3`); the original checkout is reference-only. G2 selected C128 (`7c7e199`); follow [the progress index](PROGRESS.md) for the frozen revision and gate evidence.
The previous AI-generated CPU is isolated at
/home/dev/protocol-emulator-asic-experiment-qwen. Do not use its code, ISA,
register count or timing/loader assumptions as candidate A or a starting default.
Any import/reuse requires an explicit owner review; the independent candidate
proposals must follow the approved contracts and shared evaluation assumptions.
Keep G0/G1 evidence unchanged. The restored RTL is only the G0 counter fixture.
No active root ChipSim run cache remains after separation. Use fresh evidence
before readiness claims. Preserve failed results. Prefer combined source/RTL/
waveform HDL review, but disclose unsupported or unverified tool coverage.
Ask the owner for material decisions. Owner authorized a private GitHub push
on 2026-11-06 to muchmirul/protocol-emulator-asic. Keep the repository private;
no public release or automatic workflow runs. This upload permission does not
lift A/C execution HOLD or authorize tests/physical runs. Check current context
and owner scope before subsequent publication or engineering work.

## Owner rule — append-only progress reporting

The owner requires a visible history of progress in both this repository and
Notion. This applies to every agent working in this repository.

- Before a meaningful work step, append its scope and in-flight state. After
  completion, failure, interruption or handoff, append a dated progress report to
  `docs/work-log.md` and to the relevant Notion task/stage page. Keep task-specific
  evidence and progress notes in the repository too.
- Preserve earlier progress entries, reports, failures and decisions. Never
  replace history to make the latest result look final. Append corrections with
  the reason, the superseded claim and the new evidence. Source code and current
  navigation summaries may be updated normally; they do not replace the log.
- Record what changed, actual commands/tests and results, evidence paths,
  assumptions or constants changed, limitations/blockers and the next step.
  Distinguish planned, attempted, verified and accepted work.
- Save source, evidence and reports locally. Commit completed checkpoints and
  push to the authorized private Git remote. Append the commit ID and the actual
  push outcome to Notion and the repository log. Do not claim a push or tracker
  update succeeded without a receipt or verification.
- If the remote is absent, credentials fail or Notion is unavailable, append the
  blocker locally, report it to the owner and reconcile the missing publication
  later. Do not invent a remote or silently use the reference-only owner's repo.
- Notion remains the decision/tracking authority; Git remains the artifact
  authority. Publication does not itself pass an engineering stage gate.

### Owner clarification — local repository only

The owner clarified that “repo” means this **local repository**. For progress
tracking, save artifacts and reports here, commit local checkpoints, and append
matching reports in Notion. A remote/GitHub push is **not required**, and an
unconfigured remote is **not a blocker**. This clarification supersedes the push
requirement in the earlier owner rule above. Do not publish remotely unless the
owner gives a new explicit instruction.

### Harness refinements and session compactions

Track each observed harness refinement and session compaction in both the local
repository and Notion, not only engineering milestones.

- Before requesting refinement or compaction, append its purpose and current
  checkpoint. After a result/notification is visible, append its actual outcome,
  changed harness entries or retained handoff, limitations and next action.
  Distinguish a requested event from a completed event.
- On resumption after compaction, inspect the saved event log and exposed session
  events; append any unrecorded event before continuing engineering work. Do the
  same for automatic refinement/compaction notices at the first opportunity.
- Use `docs/session-events.md` as the append-only local event journal and link
  relevant detailed records under `evidence/tracking/`. Append the matching
  event report to the current Notion task or project progress page. Include
  stable event identifiers/source references to avoid duplicate publication.
- Record a safe summary and provenance, not raw transcripts, credentials or
  hidden reasoning. Preserve previous entries and corrections. Do not claim
  an event or tracker write succeeded without observed evidence.
- If an event is not exposed to the agent or a destination is unavailable,
  record that limitation and reconcile when possible. This is an agent workflow
  rule, not a claim that an external automatic hook has been installed.

#### Canonical history and event report locations

- Local retrospective bundle: `evidence/tracking/g1-to-g4-history-2026-11-17/`.
- Notion progression/event index: `https://www.notion.so/41bc71b6018381559afaf8749d4242bf`.
- Append new refinement/compaction events to `docs/session-events.md` and this
  Notion index (or a new linked event-history child page). Check stable event IDs
  before appending. The retrospective ledger has a fixed source cutoff; new
  exposed events after that cutoff still require new paired entries.
- Source auditing found historical missing/changed artifacts and stale statuses.
  Read current stage history reports before asserting closure. G3 self-review
  is not owner acceptance; G4.04 remains open after its selected-matrix PASS.
