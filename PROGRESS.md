# Jane Street ASIC progress index

**Current checkpoint:** G5.03 is open. Frozen B17 remains `57c21a7` (`baseline-hw-v0.1`). D07-v1 and D07-v2 are separate, uninstalled candidates. This index is not an approval or release record.

| Milestone | Start here | What it establishes |
| --- | --- | --- |
| G1–G4 retrospective | [History and evidence audit](evidence/tracking/g1-to-g4-history-2026-11-17/README.md) | Retained requirements, design decisions and test history. Read the limitations and owner-approval boundaries with each result. |
| G4.07 — freeze | [Owner decision](evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md) · [Manifest](evidence/G4/g407-freeze-20261118/freeze-manifest.json) | Identifies the frozen source and evidence. The top-level `src/` counter fixture is not the frozen B17 emulator; use the manifest to locate the actual RTL and flow. |
| G5.01 — regression | [Seeded regression report](evidence/G5/g501-adversarial-seeded-2026-11-19/report.md) | 149/149 cases passed in the recorded sweep. Not full protocol coverage or installed-hardware qualification. |
| G5.02 — formal and fallback | [Owner's scoped acceptance](evidence/G5/g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md) | Directed fallback accepted for documented REQ-022 cases only. Formal remains inconclusive. |
| G5.03 — timing and crossings | [Requirements review](evidence/G5/g503-cdc-2026-11-21/requirements-review/report.md) · [Fixture evidence](evidence/G5/g503-cdc-2026-11-21/fixture-qualification/report.md) · [I²C output timing](evidence/G5/g503-cdc-2026-11-21/i2c-output-command/report.md) | Open. Macro enable timing is not a wire measurement. Assembly-specific SDA/SCL and revision-bound integration records are outstanding. Host receiver study requires explicit owner direction. |
| G5.04 — checker sensitivity | [Checker report](evidence/G5/g504-sensitivity-2026-11-21/report.md) · [Evidence reconciliation](evidence/tracking/g5-g504-approved-reconciliation-2026-11-22/notion-readback.json) · [Erratum](evidence/tracking/g5-g504-reporting-erratum-2026-11-22/report.md) | Scoped checks, not gate acceptance. G5.05 held-out protocol is not selected. No G6 release or G7 submission. |
| D07 — experimental | [v1 evidence](evidence/G5/d07-candidate-v1/report.md) · [v2 scope](evidence/G5/d07-candidate-v2/scope.md) | Experiments under `candidates/`, not shipped RTL; the B17 freeze is unchanged. |

[Restart checkpoint](PROJECT_CONTEXT.md) · [Full work log](docs/work-log.md) · [Local/Notion audit](evidence/tracking/git-notion-audit-2026-11-24/report.md) · [Notion progress index](https://www.notion.so/41bc71b6018381559afaf8749d4242bf)
