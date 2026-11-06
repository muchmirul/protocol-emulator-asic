# Current project context

Last reconciled: 2026-11-06T13:04:52.953319+00:00 (UTC).
Read this file first when starting or resuming work in this directory.
This is a local navigation and handoff summary, not an engineering approval or
replacement for the linked decisions, contracts and evidence.

## Project and authority

- Working repository: `/home/dev/protocol-emulator-asic` (`js-challenge`).
- Purpose: compare separate A/B/C programmable protocol-emulator approaches
  using hardware-faithful SystemVerilog models and independent evidence.
- Active root RTL/configuration is the restored G0 counter fixture, not a
  completed protocol emulator. Candidate work is under `examples/`.
- G2.01 is **In progress** under owner option 2: A, B and C must each be
  executable and tested. G2 is **Blocked/unpassed**. No all-three acceptance,
  architecture winner, final ISA/member or physical qualification is approved.
- [Current Notion task/results](https://www.notion.so/3f8c71b60183814089b5f88f87d82319).
- [Owner development rules](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6).
- [G2 board](https://www.notion.so/3f8c71b60183816898a8dad3876e1550).
- Read [G1 approval](docs/g1-approval.md),
  [workflow separation](docs/workflow-separation.md) and the current task's
  live goals/acceptance before engineering work. Notion remains the decision source.

## Latest work — do not confuse publication with a new test

**Latest source check (2026-11-06T13:04:52.953319+00:00) — complete:** checked actual active RTL/config,
A/B/C models, shared modules, harness source and retained frozen build identities.
Active ASIC remains the G0 counter; A/B/C are separate experimental models under
`examples/`, not integrated chip implementations. All12 fresh A/C completed
manifest hashes and54 current/frozen RTL bindings matched; B retained core/serial/
assembler and mapping identities also match. No status promotion is warranted.
Full mapping/host/reset/pad/physical acceptance and raw-consume clarification
remain open. See [implementation check](docs/g2-implementation-check-2026-11-06.md).
Notion G2 and G2.01 received the source-check summary; no task statuses changed.
No project command/test/checker/build was run, and no source/hardware/numerical
constant or execution authority changed. Current postrun HOLD remains in force.

**Current update (2026-11-06):** rechecked live Notion task/rules/G2 board;
statuses, qualified results and unresolved consume semantics agree with this
handoff. The owner explicitly approved a **private GitHub push** named
`protocol-emulator-asic`. Private repository created:
https://github.com/muchmirul/protocol-emulator-asic . Initial workspace upload
completed at `0c45c6015b7e0634b7a110013e65be27e0987101` on `main`;
remote commit identity and private visibility verified.
GitHub Actions is disabled to prevent automatic test/physical runs.
No engineering execution, semantic change or new A/C grant is approved.

**Latest prior tracking/review updates (2026-11-06):** the live Notion task
records Kanban reconciliation and read-only inspection of existing physical
artifacts. These are later than the November 4 A/C retests:

- G2.02–G2.06 are In progress for partial work; G2.07 is Blocked. The parent
  stage is Blocked/unpassed, not accepted. G2.01 remains In progress.
- The isolated 256B FF image/fetch experiment has later detailed-route and
  extracted post-route STA artifacts. The Notion review reports route-checker
  DRC count 0, standard-cell area 276349 µm², worst setup +33.2401 ns and hold
  +0.1053 ns under that experiment's constraints. These are existing-artifact
  observations, **not** a new run or whole-chip/signoff qualification.
- Evidence reaches `62-magic-drc`, but no completed Magic DRC/LVS/precheck or
  final flow success is established. The physical directory is separate:
  `/home/dev/protocol-emulator-asic-g2-physical/record-fetch-20261030/ff256/runs/physical-01/`.
- Source for these two updates: the dated sections at the top of the live
  Notion task, read during this reconciliation. Physical artifacts were not
  independently revalidated during this documentation update.

## Last actual A/C experiment — 2026-11-04

**What we tried:** owner-approved minimal A tool-discovery, C manifest-receipt
and narrow-checker repairs, then a fresh scalar smoke plus five narrow cases
once per corrected branch: FAULT00, FAULT01, unused11, RUN-read GPIO and
RUN-read TX-response. No B rerun in this scope.

**Recorded outcome:** all 12 frozen checkers reported PASS: A 6/6 with
82,525 checks/300 paired edges; C 6/6 with 164,916 checks/624 paired edges.
These are finite bookkeeping counts, not broad coverage. Both scalar smokes
have independent support. Final independent read-only reviews and qualified
publication are complete. Hardware and numerical constants were unchanged
by that repair/retest scope. Earlier failures and receipt limitations remain.

**Why acceptance is still withheld:** all ten narrow cases declare
`expected.fault_landmark.fetch_consume:false` and `ordinary_writes:false`,
but the frozen checker does not directly enforce that metadata. Raw consume
intent is PRE1 in five cases:

- `a32-runread-gpio`
- `c128-fault00`
- `c128-fault01`
- `c128-fault-unused11`
- `c128-runread-gpio`

All ten show cancel PRE1, fire PRE0 and fault POST accepted consumption 0.
Both TX-response cases have a PRE registered accepted pulse from the prior q
TX_REQ, then POST0; it is not new q+1 fault-edge acceptance. Reviewed concrete
effects support cancellation, not exhaustive absence of all ordinary writes.
Preserve checker PASS as reported, but **withhold full declared narrow-case
acceptance**. Do not silently rename raw intent to accepted consumption.

## Current blocker and next permitted step

**Await owner clarification:** must raw consume intent itself go low, or is
cancellation that prevents accepted consumption the intended requirement?
This question is unresolved. No correction or retest has been approved.

Current execution authority is `HOLD_AFTER_FRESH_LIMITED_TESTS_COMPLETE`,
SHA256 `ea08140ef7d6581d08f69075ad325eeb3ce526d9653233469f81bd3dd3337475`.
A/C execution and preparation grants are empty; all fresh grants are consumed.
The live authority file is:

```text
/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/root-current-execution-authorization.json
```

Read that live file before any proposed execution. The packaged HOLD is a
historical checkpoint, not a substitute for current authority. This summary
itself grants nothing. Do not prepare, assemble, compile, execute, run checkers,
retry, reuse or clone attempts under consumed grants. Any semantic/checker/
case/RTL change or new test needs separately scoped owner approval and fresh
reviewed exact authority. Broader protocol, host/reset, timing and physical
qualification remain open; no winner follows from these tests.

## Where to find the actual evidence

- [Latest A/C report](evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md)
  — SHA256 `e78b64b306bb6b9a3f032052c617eeb9c0f8d900f2d6390a74b6a3d2ce4244e6`.
- [Evidence package and limits](evidence/G2/g201-option2-execution-2026-11-04/README.md).
- [Evidence index](evidence/G2/g201-option2-execution-2026-11-04/index.json).
- [Combined scalar/narrow review](evidence/G2/g201-option2-execution-2026-11-04/execution-integration/minimal-repair-retest/two-scalar-ten-narrow-qualified-review.md).
- [Parent qualification disposition](evidence/G2/g201-option2-execution-2026-11-04/execution-integration/minimal-repair-retest/narrow-case-checker-qualification-disposition.json).
- [Packaged postrun HOLD](evidence/G2/g201-option2-execution-2026-11-04/execution-integration/minimal-repair-retest/root-postrun-HOLD.json).
- [Evaluation plan/history](docs/g2-evaluation-plan.md): dated pending/untested
  sections are historical; read their later disposition before resuming work.
- [Work log](docs/work-log.md): previous attempts and future handoffs.

The archived CPU at `/home/dev/protocol-emulator-asic-experiment-qwen` is not
candidate A and is not an authorized implementation default. The owner now
allows a commit and private GitHub push of this workspace. Earlier local-only /
no-push records remain history, superseded only for this private upload. No
public publication, release, dependency installation or engineering test run is
authorized. External session/physical-experiment directories are not included;
this is not a self-contained evidence bundle. Existing ignore rules omit
waveforms/run caches; Python caches and one downloaded Nix installer are also
excluded. All remain on local disk.

## Keep this handoff current

At each meaningful work step, record the objective, exact scope/approval and
in-flight state before starting. On completion, failure, interruption or
handoff, update the latest-work, outcome, blocker and next-step sections here
and append a dated entry to `docs/work-log.md`. Include changed paths,
commands/results or evidence links, limits, constants changed (or none), and
any Notion update/readback. Distinguish last execution from later review and
publication. If work stops early, record what was actually attempted and what
was not run. Never claim completion from a plan or silently broaden authority.

Keep this file concise; link evidence instead of copying it. Preserve old log
entries and immutable evidence. Record corrections as new dated entries.
If this summary conflicts with live authority, owner decisions or evidence,
stop and reconcile it before acting. Do not update Notion blindly or duplicate
already completed publication.
