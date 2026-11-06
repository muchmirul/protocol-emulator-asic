# Work log

This is the append-only local handoff history for `js-challenge`.
For current status read [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md).
Engineering authority stays in the linked owner decisions/contracts and exact
grants; an entry here does not authorize a run or declare acceptance.

## Recording convention

Append an entry for each meaningful work step and when work stops or changes
scope. Use UTC timestamps. Record:

- Request/objective and scope/approval; started, finished, blocked or partial.
- What was actually tried, including relevant paths and exact command/receipt
  links. Distinguish planned/uninvoked commands from executed commands.
- Outcome, failures, checks performed and limits; evidence/report links.
- Files changed, hardware/constants changed (or none), and Notion readback if updated.
- Current authority, unresolved decision and next permitted action.

Update the current handoff too; do not rewrite earlier entries to hide failures.
This log starts now. The entries below summarize existing records; they are not
new executions or a complete reconstruction of earlier history.

## 2026-11-04 — Last A/C execution and qualified publication (backfilled summary)

- Scope: owner-approved minimal runner/checker/receipt repair followed by the
  same six fresh cases once for each corrected A/C branch. B not rerun.
- Recorded result: A 6/6 and C 6/6 frozen checker PASS; both scalar smokes
  independently supported. Final independent reviews/publication complete.
- Qualification: five raw consume PRE1 observations contradict unqualified
  `fetch_consume:false` declarations; narrow checker metadata enforcement gap.
  Full declared narrow-case acceptance withheld; no reinterpretation adopted.
  Observed fault-edge accepted consumption/effects were canceled. TX-response
  PRE registered pulses refer to preceding q work, not new fault-edge work.
- Report: [fresh limited results](../evidence/G2/g201-option2-execution-2026-11-04/reports/fresh-minimal-repair-test-results.md).
  Exact argv/cwd/times/exits and failed attempts remain in indexed receipts;
  no command is reconstructed or rerun for this entry.
- Hardware/numerical constants unchanged in this scope; old failures retained.
- Stop/next: all grants consumed, postrun HOLD. Await owner consume-semantics
  clarification and separate authorization before any correction/new test.

## 2026-11-06 — Later tracking and existing-artifact review (backfilled summary)

- Source: dated sections on the [live Notion task](https://www.notion.so/3f8c71b60183814089b5f88f87d82319),
  read during the context update below. Not a new physical run.
- Kanban reconciled partial work: G2.01–G2.06 In progress; G2.07 Blocked;
  parent G2 Blocked/unpassed. No acceptance or new grant.
- Existing isolated 256B FF fetch artifacts reviewed through post-route STA;
  no completed Magic DRC/LVS/precheck/final flow success established. See
  Notion for exact metrics, paths and constraints. Not independently rerun or
  physically revalidated by this context update.
- A/C HOLD, metadata qualification and owner question unchanged.

## 2026-11-06T12:52:30.300827+00:00 — Local context and tracking setup — complete

- Owner request: keep the working directory contextual on every update,
  especially the last thing tried. Interpreted as documentation/handoff
  maintenance only, not approval to resume engineering execution.
- Read existing AGENTS/README, G1 approval, separation record, evaluation plan,
  live Notion development rules/task, current-stage record and live authority.
  Found the newer November 6 tracking/physical-review notes and kept them
  distinct from the November 4 A/C execution.
- Created `PROJECT_CONTEXT.md` and this log. Added read-first/maintenance
  instructions to `AGENTS.md` and a start-here link to root `README.md`.
  The AGENTS edit is an intentional owner-requested documentation-only change
  to a normally protected file; earlier preservation receipts remain historical
  and were not rewritten to claim its old hash still matches.
- Validation: relative documentation links resolve; latest report SHA matches
  the completed-publication checkpoint; authority, current-stage record and
  report/index/validation bytes unchanged; `git diff --check` passed.
  These are documentation/preservation checks, not hardware test coverage.
- No hardware, test/checker/case source, numerical constant, frozen evidence,
  permission or execution grant changed. No assembler/compiler/native/checker
  run, dependency install, commit or push. Notion read only; no remote update.
- Next: read the current handoff, obtain owner consume-semantics clarification;
  do not resume held A/C work without separate exact approval/grants.

## 2026-11-06T13:02:21.831962+00:00 — Notion recheck and private GitHub upload — in progress

- Owner requested a Notion recheck, then authorized private GitHub upload
  named `protocol-emulator-asic`. Live task/rules/G2 stage agree with the
  local handoff: G2.01 In progress, G2 Blocked/unpassed, qualified results,
  November 6 existing-artifact limits and semantic decision/HOLD unchanged.
  Notion read only, not modified.
- Created private https://github.com/muchmirul/protocol-emulator-asic .
  Prior origin muchmirul/protocolsim is unavailable and is not the target.
  Disabled repository Actions before push to prevent test/physical jobs.
- Initial upload in progress, not yet verified. Preserve source/reports and
  failures. Exclude existing ignored waveforms/run caches, Python caches and
  downloaded Nix installer; originals remain local. External session/physical/
  archived-CPU directories and submodule contents are not copied.
- README/AGENTS/context now record explicit private-upload permission;
  older local-only records remain history. No public release, dependency
  install, hardware/constants change or engineering execution authorized.
- Next: complete safety review; commit/push main without force; verify private
  visibility, remote commit identity and Actions remaining disabled.

## 2026-11-06T13:04:52.953319+00:00 — Implementation versus G2 tracking — complete

- Owner request: check the Kanban against `/home/dev/protocol-emulator-asic`
  implementation. Scope was read/hash-only source/configuration and retained
  build records; not a grant to execute held engineering work.
- Read active top/config/tests, separate A32/B64/C128 modules and shared
  fetch/payload/pin/decode and trace-harness source. Active build remains G0
  counter; candidate models are separate `examples/` experiments. B has SPI
  modes0–3 one-byte and multibyte images plus one-byte UART TX, not UART RX/I2C.
- Identity check: all12 fresh A/C completed manifests matched handoff hashes;
  54 current/frozen RTL bindings (9distinct paths) matched. B14 artifact entries,
  7November3 harness inputs and later B-class core/serial/assembler identities
  match current/frozen bytes. This is identity inspection, not test correctness.
- Outcome: partial G2.01–.06 In progress, .07 Blocked and gate Blocked/unpassed
  are supported. No promotion. Narrow metadata/checker qualification, exhausted
  grants and owner consume-intent question remain unchanged.
- Created `docs/g2-implementation-check-2026-11-06.md`; updated this log and
  PROJECT_CONTEXT. Detailed source/identity inspection artifacts are under
  `/home/dev/.prime/agent/session-artifacts/01a1b0e1-8858-74ef-b715-fd2c29aeab60/g2-source-check`. Appended source-check summaries to Notion G2/G2.01;
  both updates completed without warnings. No unrelated task fields changed.
- No assembler/compiler/simulator/checker/synthesis/physical command, dependency
  install, source repair, hardware/numerical constant change, commit or push.
  Next: owner clarification and separately scoped exact authorization before
  correction/new execution. Live HOLD hash remains
  `ea08140ef7d6581d08f69075ad325eeb3ce526d9653233469f81bd3dd3337475`.

### Upload preparation checks

- Read-only credential review found zero high-confidence matches in the
  initial tracked/nonignored inventory and all 662 unique history blobs.
  This is a best-effort scan, not a guarantee against every secret format.
- Staging excludes Python caches and downloaded Nix installer. Existing
  frozen independent checker `vendor/` sources remain included.
- Documentation-only diff check passed. Whole staged diff check reports
  pre-existing whitespace in archived/generated evidence; intentionally
  preserved original evidence rather than formatting it for Git.
- Live authority hash remains ea08140ef7d6581d08f69075ad325eeb3ce526d9653233469f81bd3dd3337475;
  root RTL/test/config bytes unchanged. No native/checker/build executed.

## 2026-11-06T13:07:31.563161+00:00 — Private upload verified

- Initial workspace checkpoint `0c45c6015b7e0634b7a110013e65be27e0987101`
  pushed to private `muchmirul/protocol-emulator-asic`, branch main; remote
  HEAD equals local checkpoint. No force push. Repository Actions remains
  disabled and GitHub reports zero workflow runs.
- GitHub accepted the 51.94 MiB historical expected.json with a size warning;
  it remains included to preserve review evidence. No history rewrite or LFS
  migration. Cache/installer exclusions above remain local and intact.
- A documentation follow-up records this receipt and preserves concurrent
  source-check context; no engineering execution or permission change.
