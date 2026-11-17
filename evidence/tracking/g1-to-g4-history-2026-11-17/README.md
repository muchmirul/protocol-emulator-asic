# G1 → current G4 — append-only progression report

Report ID: `history-g1-current-2026-11-17-v1`.

## Scope and authority

This retrospective report records available previous progression steps in both the
**local repository** and Notion. Earlier reports remain history. Corrections are
explicit and dated. Publication does not rerun engineering acceptance or grant a
gate approval. No remote push is required. Owner engineering work through G7 is
not complete.

- [Notion report](https://www.notion.so/41bc71b6018381559afaf8749d4242bf)
- [G1 history](g1-history.md): all 7 work packages; provisional baseline approval.
- [G2 history](g2-history.md): all 7 work packages; owner gate decision vs stale properties.
- [G3 history](g3-history.md): all 7 work packages; test/review evidence vs owner sign-off.
- [G4 history](g4-history.md): all 7 work packages; .01–.03 evidenced, .04 open, .05–.07 unfinished.
- [Chronological source log](work-log-source-snapshot.md): 105 original recorded sections, mirrored in 11 Notion pages.
- [Harness event history](session-events-history.md) and [structured ledger](session-events.json): 76 exposed parent-prefix events; 30 completed refinements, 41 completed compactions, 2 failed outcomes and 3 requests.
- [Reporting work progression](reporting-work-progress.md).
- [Publication map and receipts](publication-map.json).
- [Notion readback checks](notion-readback-coverage.json): 105/105 source headings, 76/76 event IDs.
- [Source event hash checks](session-events-source-verification.json): fixed prefix and 106/106 per-record hashes verified.

Original source snapshots and provenance live under `sources-g1/` through
`sources-g4/`. See each report for retained commit IDs, missing files, changed
historical hashes and decisions. Exact original local snapshots are preserved;
Notion Markdown rendering may normalize formatting and auto-link filenames.
No raw parent transcript, hidden reasoning or full memory bodies were exported.

## Current engineering boundary

G4.04 selected matrix: 6/6 PASS, 578 frames, 23 runs, 31 asserted pin probes,
one actual partial-load reset. The work package remains OPEN: omitted I2C
programs and sparse wire STATUS ticks need disposition/review. Earlier closure
claims are superseded, not erased. See `report-v1.1-audit.md` and retained audit.
G4.05–07 and G5–G7 are unfinished. Notion property changes requiring owner UI
remain owner actions. G3 self-review is not owner gate acceptance.

## Continuing logging rule

Every exposed refinement/compaction is appended to `docs/session-events.md` and
Notion at request/outcome/resumption as appropriate. Requests are not completed
events. On resumption reconcile unlogged exposed events before engineering.
`AGENTS.md` and the persisted preference carry the rule forward; no external
automatic hook is installed. Available historical parent-session prefix only;
prior/child/unattributed events are explicitly outside this audit's claim.

## 2026-11-17T10:26:12+00:00 — Reporting inventory verified

All four stage reports and 28 WP card links are published and read back. Coverage:
105/105 original source headings; 25/25 headings across nine task journals;
76/76 normalized event IDs; all stage report headings (13+21+40+8).

[Manual harness edit appendix](manual-harness-edits.md) records 68 successful
edits, 5 API failures and 4 unreached sites, plus one separate invalid API attempt.
It is separate from refinement-run counts; current-turn narratives are deduplicated
by ID+timestamp. Manual appendix Notion headings: 86/86; call/result hash checks:
154/154. No new structured event found after fixed prefix in final reconciliation.

[Published report inventory](published-inventory.md), [WP card readbacks](notion-wp-readback-checks.json),
[manual source verification](manual-harness-source-verification.json), and
[completion audit](completion-audit.json) record actual checks. Future exposed
events must still be appended; this snapshot does not install automation or
cover inaccessible historical sessions. Final local checkpoint is recorded in
`delivery.md` after commit; no remote push required.
