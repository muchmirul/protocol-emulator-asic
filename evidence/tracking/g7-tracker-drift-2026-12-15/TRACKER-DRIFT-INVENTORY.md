# Notion tracker drift inventory + property-sync proposal (2026-12-15)

Prepared by coordinator session 01a26d68. Purpose: the Engineering Work
Packages database (Notion) carries stale Status labels for most G2-G7 rows
while the repository records their actual dispositions. Established
practice in this project has been to RECORD tracker drift locally and NOT
silently relabel (G5.02: "drift recorded 915f13f, not corrected" in the
G5.07 closure record; G3: "record properties" listed as an owner decision
still requested in g3-history.md; g4-history.md: "UI property was not
changed"). This inventory therefore proposes, row by row, the evidence-backed
label and the authority needed to apply it. No Notion property has been
changed by this document.

Authority classes:
- A = advisor-approvable (routine record sync; underlying decision/results
  already recorded; delegation 4cb1a8ff routes delegable choices to the
  owner-delegated advisor).
- O = owner-required (gate acceptance or sign-off was never established;
  relabeling would infer a pass/permission the record does not contain).

Data source queried 2026-12-15: collection://7ad58721-c149-4291-a23b-aeecb6cf597d
(56 rows; Status values Backlog 29 / Done 21 / In progress 6).

## Proposed sync (authority A — advisor may approve as a batch)

| Row | Current | Proposed | Evidence-backed status | Required note on the row |
|---|---|---|---|---|
| G2.02-G2.06 | In progress | Done | G2 complete; C128 selected (7c7e199); ADR-001; g2-history.md; packet-D records G1/G2 as direct human decisions (recommendation-vs-acceptance distinction in ADR-001.md:3-9 noted) | "Sync reflects recorded G2 completion + C128 selection; see ADR-001 and g2-history." |
| G4.01 | Backlog | Done | Simulated acceptance 10/10 PASS (g4-history.md; evidence/G4/g401-uart-2026-11-16/report.md) | "Simulation evidence, not silicon validation." |
| G4.02 | Backlog | Done | Simulated acceptance 8/8 PASS (g4-history.md; evidence/G4/g402-spi-2026-11-16/report.md) | "1 MHz within active CS windows; simulation maturity." |
| G4.03 | Backlog | Done | Simulated acceptance 10/10 PASS (g4-history.md; evidence/G4/g403-i2c-2026-11-17/report.md) | "Digital low/release model; no analog rise-time validation." |
| G4.05 | Backlog | Done | COMPLETE (evidence level) 2026-11-18: 15/15 execution-table rows EXACT 0-delta; storage 15/15 fit; budgets 3188/3188 frames (evidence/G4/g405-budgets-2026-11-17/PROGRESS.md) | "Evidence-level completion; see reconciliation.md C1-C5." |
| G4.06 | Backlog | Done | COMPLETE 2026-11-19: 72/72 steps 0 errors; LVS unique; DRC 0; antenna ok (evidence/G4/g406-hardening-2026-11-18/PROGRESS.md) | "B17-vs-B15 delta documented; supersedes G3.06 baseline." |
| G5.02 | Backlog | Done | "Accepted within scope" per owner-accepted G5.07 closure record (evidence/G5/g507-closure-2026-12-11/): formal inconclusive; fallback accepted (delta REQ-022 row) | "Accepted WITHIN SCOPE; formal inconclusive disclosed — not a formal verification pass." |
| G5.03 | In progress | Done | "Complete (stage evidence accepted via G5.06)" per closure record: GA3 191,733/191,733; T5 ESTABLISHED; boundary attempt PASS 12/12 pins | "Stage evidence accepted via G5.06 (owner D-20261210); r2 candidate-as-control limitation disclosed." |
| G5.04 | Backlog | Done | "Stage review closed" per closure record: owner disposition b2f15f0; stage review closed db29df6; scoped waivers 1/3 owner-confirmed | "Deferrals 2/4/5 OPEN — carried as disclosures, NOT resolved. Waivers are stage-scoped." |
| G6.01 | Backlog | Done | SDC constraints + STA 3 corners 0 violations, worst slow 4.3313 ns (phys-d07v2-01 signoff; PROJECT_CONTEXT checkpoint) | — |
| G6.02 | Backlog | Done | phys-d07v2-01 run reproducible from recorded inputs; failures retained (precheck attempt1 FAIL preserved) | — |
| G6.03 | Backlog | Done | STA passes required corners, 0 unconstrained intended paths (same signoff) | "Pad-dependent claims remain explicit." |
| G6.04 | Backlog | Done | DRC 0 errors; LVS unique match; manufacturability Passed; official precheck attempt2 PASS 10/10 | "Attempt1 FAIL (U9) preserved; U9 adoption recorded D-20261214." |
| G6.06 | Backlog | Done | Release manifest v1.4 + sidecar 320/320 validated from pinned revision bd018eb0; hashes match; limitations explicit | "Sidecar validates from its own commit; living decision-record HEAD drift expected." |
| G6.07 | Backlog | Done | Fix package 927c47a6 + successor bd018eb0; re-review ACCEPTED for human-review handoff (D-20261215-g607-rereview-accept); handed to G7; no manufactured-silicon claim | "Human reviewer UNASSIGNED (REQ-026/027 gate OPEN) — Done reflects the recorded re-review accept for handoff, not human release review." |
| G7.01 | Backlog | Done | 5-doc release set committed d227cd0e; 43/43 cited paths verified; wire payloads byte-verified vs frozen RTL | — |
| G7.02 | Backlog | Done | Packets A-E + recipe committed 998d2208 + 3c7bba18; privacy scan clean; AI-use accurately described as DRAFT (internal-only approval b5fabe2c) | "Public AI-use statement still needs separate exact owner approval (A1.21 HOLD)." |
| G7.04 | Backlog | Done | Board plan committed 8d9d5a7a (42,778 B); paper-only, smallest-test-first; 27 VERIFICATION-PENDING by design; no fabrication/delivery dates | — |
| G7.05 | Backlog | In progress | Readiness review active: deadline rechecked 2026-12-15 (x2), form NOT posted; acceptance requires public-release review -> not Done | "Monitoring active (G7.05 loop); human release review pending (reviewer unassigned)." |
| G7.06 | Backlog | Blocked | Submission execution not started; gated on human review + owner go + official form posting | "Owner-only execution; custom GDS action route (flow ~12h > 6h Actions limit); deadline 2027-01-18 23:59 AoE." |

## Owner-required items (authority O — do NOT relabel without owner decision)

| Row | Current | Recorded state | What is missing |
|---|---|---|---|
| G3.01-G3.07 | Backlog | All seven reported closed by 2026-11-16 at evidence level; G3.07 self-review recommended PASS (g3-history.md) | Owner gate acceptance of G3 + CD-1/CD-2 sign-off never established ("No fetched G3 source establishes that those actions occurred"); "record properties" sync was listed as an owner decision still requested. Integrity caveats travel: G3.01 172 missing manifested VCDs + 1 changed matrix; G3.03 2 changed close-manifest entries; B15-vs-B16 physical provenance gap. Proposed ONLY after owner disposition: Done (acceptance) or Review (if caveats keep it open). |
| G4.04 | Backlog | REOPENED after audit; selected six scenarios PASS (578 frames), NOT whole-card closure; 2 I2C programs absent from sweep; B16 wire STATUS loses six run_ticks bits (no hardware change) | Owner acceptance decision (AGENTS.md: "G4.04 remains open after its selected-matrix PASS"). Proposed after owner disposition: Done or named-waiver note; NOT Done now. |
| G6.05 | Backlog | GLS attempted: T1 FAIL (X-escape, 129 un-reset FF bits) disclosed; authorized CASE-3 INCONCLUSIVE (grant spent); run6 outside-grant corroboration only; T2-T6 NOT RUN/HOLD; criterion (b) UNSATISFIED; planning set accepted for internal human-review handoff (bytes pinned f236df45) | Acceptance requires "reset-load-run and baseline pin checks pass on the mapped netlist" — NOT achieved at gate level. NOT Done. Proposed: Review (work complete with disclosed FAIL + pending human disposition). Any new run needs separate prospective authorization. |
| G7.03 | Backlog | Recipe-release.md committed; clean-checkout sidecar validations recorded (v1.3/v1.4 outputs); assembler self-test runnable | Acceptance includes "invoke physical build from documented inputs" — NOT performed (chipsim physical track stopped D-20261214; no rerun authorization). Proposed: Review; Done only if the acceptance is re-scoped by owner or a physical re-invocation is authorized and executed. |

## Not proposed for change

- G7.07 (Backlog, gate=NO): reserved recovery/contingency window; acceptance says "if
  unused record Not activated rather than invented work." Remains Backlog; if the
  competition closes without activation, append a "Not activated" record.
- Done rows (G0.01-G0.07, G1.01-G1.07, G2.01, G2.07, G4.07, G5.01, G5.05-G5.07): no drift found.

## Execution note (if the sync is approved)

Apply via notion-update-page property updates on the Engineering Work Packages
rows; append the required note text above to each row page (append-only);
verify each change by re-fetch; record the applied set + receipts in
docs/work-log.md and the Notion Progression index; commit this inventory's
update noting what was applied vs deferred. Class-O rows stay untouched
until an explicit owner decision record exists.


## Addendum (2026-12-15, append-only — original inventory above stays immutable)

### Advisor disposition recorded

D-20261215-advisor-tracker-sync-adjusted (decision-record.md): Option 2 —
adjusted 24-row sync approved (20 Done; G6.07 + G7.02 -> Review, NOT Done;
G7.05 -> In progress; G7.06 -> Blocked). Class O untouched. Execution per the
advisor's constraints; applied-vs-held receipts in SYNC-RECEIPTS-2026-12-15.md
(this directory) + docs/work-log.md + the internal Notion index.

### G4.04 annotation (per advisor instruction; discrepancy NOT resolved by property change)

Three distinct records must not be conflated for G4.04:
1. EARLIER B16 selected six/578-frame audit (g4-history.md;
   evidence/G4/g404-switching-2026-11-17/report-v1.1-audit.md): initial
   six-scenario matrix 574->578 frames/23 runs PASS under the repaired
   checker; closure was REOPENED by the independent audit (missing reset, pin
   assertions, builder drift, sparse STATUS ticks, omitted i2cnk/i2cack);
   "G4.04 remains open" as of the 2026-11-17 history capture. This early
   snapshot is NOT the final uncontested state.
2. SUBSEQUENT B17 six/620-frame report (evidence/G4/g404-switching-2026-11-17/
   PROGRESS.md:58; work-report-b17.md:138): fresh full matrix on B17 —
   6/6 PASS, 620 frames, 0 CRC failures, 25 run starts/terminals, 33 pin
   probes, 1 RESETMID, 0 budget overruns; wire cross-check 24/24 exact.
3. G4.07 freeze record explicitly citing G4.01-.04 closed
   (evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md:8 "G4 gate:
   PASS ... G4.01-G4.04 closed, G4.05 closed"; owner-decision-packet-
   20261119.md:9 "G4.04 closed (fa3534c) on B17").
AGENTS.md still states "G4.04 remains open after its selected-matrix PASS" —
a genuine discrepancy with record 3. Per the advisor: this discrepancy is NOT
resolved by changing a property; only direct historical evidence or an actual
human statement can establish what the owner did then. G4.04 stays Class O
(no property update); the annotation travels with the inventory.
