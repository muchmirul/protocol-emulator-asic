# D07 advisor handoff and session events

Recorded 2026-11-22T03:29:28Z. Tracking only, against local advisory checkpoint `af00cf8` and the evidence at `d406b0a`. Frozen `baseline-hw-v0.1` verified at `57c21a7cb1eef068f5973191520fc33b270c0293`.

## Immediate owner input

Which exact shuttle/slot and board revisions are targeted, and where are the selector/pad-enable wiring and clock/reset/reselection sequence? If unavailable, keep release on hold. For D07 option A, check actual pad isolation with no user clock when deselected and when selected under reset, and establish that old RUN cannot resume. Frozen B17's stopped-clock test observed asserted user OE, not pad isolation. An output mux by itself cannot clear the saved RUN state. Do not repeat the same test as a substitute for platform records.

The requested advisor `01a1ff21-e8e2-7763-acdb-1bb892239373` received `agentmsg_76f05e52-25ea-4c83-9d07-ad6210ea29c6`; reply observed as saved record `434b61e5`. G5.02's scoped simulation/inspection is the delegated method already recorded at `d406b0a`; formal is inconclusive and G5.02 owner gate review is separate. D07 evidence-only work may proceed without editing B17. Corrective RTL and re-freeze require separate authority; first-edge STOP, reset release/ready and FAULT image validity are separate unresolved findings. Do not seek G5.05 selection before G5.04 and other prerequisites are met.

Readback found exactly one `G5-20261121-fallback-platform-boundary-complete` section referencing `d406b0a` on G5.02, G5.03 and project history. D07 showed the proposal and the separate FAULT discrepancy, not an owner decision. Prior `af00cf8` publication was not found on the inspected event, history or D07 pages. No gate/status change, build, simulation, solver run, frozen-file edit or push in this step.

## Observed session events

Bounded snapshot in session `01a1be9e-3365-7110-88b3-f11dee226227` through notice `597627ce`. Counts are the host's pre-compaction figures, not provider maxima. No transcript or raw model reasoning copied.

| Record | UTC | Type | Tokens before |
|---|---|---|---:|
| `d4e34628` | 2026-11-22T01:55:52.978Z | compaction | 826250 |
| `dde643d6` | 2026-11-22T01:58:40.543Z | compaction | 688510 |
| `22dbf6d0` | 2026-11-22T02:03:46.934Z | compaction | 706307 |
| `00d7db43` | 2026-11-22T02:04:05.678Z | refinement_outcome | — |
| `382c6666` | 2026-11-22T02:04:05.697Z | refinement_notice | — |
| `f1599375` | 2026-11-22T02:06:30.434Z | compaction | 694341 |
| `434b61e5` | 2026-11-22T02:06:30.491Z | agent_message | — |
| `61df0ad6` | 2026-11-22T02:11:16.397Z | compaction | 706220 |
| `401fc566` | 2026-11-22T02:14:18.370Z | compaction | 548656 |
| `352dec6f` | 2026-11-22T03:01:50.614Z | compaction | 559669 |
| `aef0c093` | 2026-11-22T03:02:02.574Z | refinement_outcome | — |
| `597627ce` | 2026-11-22T03:02:02.576Z | refinement_notice | — |

Notices `00d7db43`/`382c6666` report a local handoff note and suppression of unchanged goal replies. Notices `aef0c093`/`597627ce` report a handoff update for the saved Inkling limit. These are observations of notifications, not independent store verification. Advisor reply `434b61e5` supersedes the notice's stale “pending” label. Compaction summarizes active context; this step did not delete archived turns. Saved Inkling context is 197,000 (output limit 32,768 unchanged), verified with `prime-agent model list inkling` and the saved model stanza. The session was on GPT-6.2-Sol and still reported 1,048,576; no live per-session cap change verified.
