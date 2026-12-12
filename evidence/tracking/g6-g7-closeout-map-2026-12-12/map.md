# G6→G7 closeout map — goal audit (records only, 2026-12-12)

**Purpose:** single decision view for the objective "finish the Jane Street ASIC
challenge": what is done, what is prepared and gate-held, what is pending, and the
exact post-acceptance sequence. Consolidates the committed readiness artifacts
(append-only; each row points at its evidence). Tip at authoring: `5d37696`.

## 1. Requirement → status audit

| item | status | evidence / reference |
|---|---|---|
| G5.01 adversarial seeded | **Accepted (option A, D-20261211)** | `evidence/G5/g501-adversarial-seeded-2026-11-19/g501-acceptance-evidence-package-2026-12-10.md` |
| G5.02 formal | Accepted within scope | G5.06 delta REQ-022 row |
| G5.03 CDC/boundary | Complete (stage evidence accepted via G5.06) | GA3 bundle `b914ec8`; 83c29e6 boundary PASS; **DISCOVER re-emit one-shot PASS** `62ccf8c` (corrected frame at runtime: 12/12 §5 fields, clock 20,000,000, crc 00e0) |
| G5.04 stage review | Closed (waivers 1/3 scoped; deferrals 2/4/5 open as disclosures) | `db29df6` |
| G5.05 held-out (PS/2) | **Ratified (G4.07-D5, D-20261210)**; corrected static rework 21/21, independent review ACCEPT-WITH-NOTES | `ab167bf`, `b12cee4` |
| G5.06 evidence map | **Accepted (D-20261210)** — 28-row delta, two independent reviews | `7e7b024`/`23d726c` |
| G5.07 closure | **Record authored, all four clauses SATISFIED; card at Review; owner one-word acceptance PENDING — the sole gate** | `evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md` |
| G6 entry: baseline physical checkpoint | **SATISFIED** (G4.06 phys-01 B17, verified unchanged 2026-12-12) | `evidence/G4/g406-hardening-2026-11-18/checkpoint-report.md`, freeze `evidence/G4/g407-freeze-20261118/` |
| G6 entry: G5 release-blocking bugs closed | **Evidence-complete, pending G5.07 acceptance** | G5.07 record (above) |
| G6 entry: late fixes → regression + renewed checks | APPLICABLE, planned (re-emit PASS = regression side; flow run + GLS = renewed-implementation side) | `62ccf8c`; run card; GLS plan |
| G6.01 constraint audit | **Prepared** (D07-v2 delta: constraint inputs structurally unchanged; G4.06 baseline not reusable as D07-v2 evidence) | `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md` (`5d3cefe`) |
| G6.02 release-candidate P&R | **Prepared + turnkey** (run card + launch script; flow identity pinned; toolchain verified) | run card `13b24a9`; `launch.sh` (`7ac60ee`/`43450fa`) |
| G6.03 setup/hold closure | In-flow (flow STA, 3 corners; success criteria in run card §4) | run card |
| G6.04 physical checks | In-flow (DRC/LVS/antenna; missing mandatory check = gate failure) | run card |
| G6.05 mapped-netlist validation | **Prepared** (D07-v2 GLS plan: DUT swap, Step 0 RTL baseline, T6 family, Gap-2 disposition precondition) | `evidence/tracking/g605-d07v2-gls-plan-2026-12-12/plan.md` (`f5092b4`) |
| G6.06 signoff + release manifest | **Prepared** (fill-ready skeleton; D07-v2 identities known) | `evidence/tracking/g605-g606-prep-draft-2026-12-03/g606-draft.md` |
| G6.07 physical release review | Pending (owner-adjacent human review mandatory; packet autonomous) | G6.07 card |
| G7.01–G7.07 (docs, license/AI review, clean checkout, bring-up, rules, submit, contingency) | **HELD until G6 results exist**; cutoff **Jan 18 2027 11:59 pm AoE** (confirmed on the G7 stage card) | readiness refresh `df54503` |

## 2. What the owner's one word unlocks

G5.07 acceptance (in-channel) → records update (card → Done with readback) →
**install** (`install.sh --go`, <1 h, receipt) → **flow run** (`launch.sh --go`, ~12 h
single-core, tag `phys-d07v2-01`) → G6.03/G6.04 from flow outputs → **G6.05 GLS**
(Step 0 RTL baseline first; Gap-2 release-target disposition — owner/advisor — before
GLS) → G6.06 manifest → G6.07 review → G7 sequence → submission (owner action, before
the Jan 18 2027 cutoff).

## 3. Post-acceptance execution checklist (ordered)

1. Record the owner's G5.07 acceptance (work-log + Progression, stable event ID); update the G5.07 Notion card to **Done** with readback.
2. `install.sh --go "<acceptance reference>"` → verify install receipt (pre/post pin tables, compile rc=0).
3. `launch.sh --go "<acceptance reference>"` → monitor the ~12 h run (log: project dir; receipts: `evidence/G6/`) → on finish, `collect.sh --go "<reference>"` (archives selected reports + STA `.rpt` + `run-artifacts.json` hashes + manifest + receipt; failed runs preserved flagged, `ef96683`).
4. Evaluate G6.03/G6.04 against run-card §4 success criteria (72/72 steps, clean DRC/LVS/antenna, setup/hold at 3 corners, utilization ≤ 100%); STOP macro-boundary overrun (28/42) carried as the disclosed host-macro-boundary item.
5. G6.05 per `f5092b4`: **Step 0 D07-v2 RTL baseline first**; record the Gap-2 release-target disposition (owner/advisor) before GLS; T1–T4 + T6 + SDF subset + dispositions; failed results retained.
6. G6.06: fill the skeleton (`g606-draft.md`) from G6.01–G6.05 evidence; single-commit release set (local commit only; no push).
7. G6.07: assemble the physical release review packet; **human review mandatory** (REQ-026/027); exact candidate handed to G7.
8. G7.01 → (G7.02→G7.03 ∥ G7.04) → G7.05 → G7.06 (**owner submission**) → G7.07 contingency; recheck cutoff + official form before submitting.

## 4. Standing invariants (unchanged)

- B17 frozen `57c21a7`; D07-v2 uninstalled until the granted install step; re-freeze (new baseline tag) **owner-only**.
- One-shot grant **fully spent** (re-emit PASS `62ccf8c`); job `a8689f75` retained blocked for the maintainer (verdict = retained attempt + receipts).
- No push/publication without a new explicit owner instruction (local repo = artifact authority; Notion = decision/tracking authority).
- Glasgow C3 owner-reserved; no hardware/board work; no silent re-runs over retained evidence.
- Owner decisions are made in-channel (chat), not via Notion.

## 5. Open items needing owner input (beyond the acceptance)

1. **G5.07 acceptance** — the gate (one word).
2. **Gap-2 release-target disposition** (owner/advisor, before G6.05 GLS): B17 negatives (deadline-edge STOP FAIL; image-valid retention) vs pre-LEN D07-v2 CASE-3 PASS — which target's negatives must be dispositioned in the release evidence.
3. **G6.07 review** — human reviewer identity/disposition (owner-adjacent).
4. **Re-freeze decision** — only if the release target moves from B17 (owner-only, after G6.07).
5. **G7.06 submission** — owner action before the Jan 18 2027 cutoff.

## 6. Non-claims

Records-only consolidation; no gate/status change; no execution; no Notion write by this
document; no new engineering facts — every row cites committed evidence. Supersedes no
history; where it summarizes, the cited record governs.