# G6/G7 readiness refresh — 2026-12-12

Records-only refresh of the G6 (physical closure and release candidate) and G7
(submission and contingency) readiness map, superseding the 2026-12-03 baseline
audit (`evidence/tracking/g6-g7-readiness-audit-2026-12-03/report.md`, which is
preserved and not modified). Read-only: no Notion writes, no gate/status change,
no execution, no git mutation, no publication. Verified facts are marked
verified; estimates and inferences carry their dated source or are labeled as such.

## 1. Scope and method

- **As-of:** 2026-12-12, local repo tip `5d3cefe` (verified read-only via
  `git log`/`git show`, no mutating operations).
- **Notion:** live `notion-fetch` (read-only) of the G6 and G7 stage pages and
  all 14 G6/G7 task cards, plus G5.07 (gate-critical prerequisite). Fetched
  2026-12-12; page snapshot timestamps reported by the tool range
  2026-12-02..2026-12-11. No `notion-update-page` or `create-pages` call was made.
- **Local records read:** 2026-12-03 readiness audit; `PROJECT_CONTEXT.md`,
  `PROGRESS.md`, `docs/work-log.md` (entries through 2026-12-12);
  `evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md`;
  `evidence/G5/g503-cdc-2026-11-21/g503-g601-electrical-handoff-2026-12-09.md`;
  `evidence/G5/g504-sensitivity-2026-11-21/gap2-g605-watchdog-handoff-2026-12-09.md`;
  `evidence/tracking/g601-constraint-inventory-draft-2026-12-03/draft.md`
  (sha256 `8b249060…`, unchanged); `evidence/tracking/g605-g606-prep-draft-2026-12-03/`
  (`g605-draft.md` `37f4c803…`, `g606-draft.md` `14941576…`);
  `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md` (new,
  commit `5d3cefe`); `evidence/G4/g406-hardening-2026-11-18/checkpoint-report.md`;
  `runs/discover-reemit-2026-12-11/` (attempt receipts); flow project
  `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-20261118/c128/`
  (read-only).
- **Toolchain check (read-only, no containers started):** Docker 29.1.3 present;
  pinned image `ghcr.io/librelane/librelane:3.1.0.dev3`
  (`sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`)
  present locally — verified against the G4.06/freeze-manifest digest.
- **Source list for the deltas in §3:** parent-supplied verified context
  (G5.05 ratification, G5.06 acceptance, G5.07 record at Review, DISCOVER
  re-emit PASS `62ccf8c`, D07-v2 host shas, D-20261211), cross-checked against
  the local work-log entries of 2026-12-11/2026-12-12 and the cited evidence
  files (all present, verified 2026-12-12).

## 2. Live state (Notion, fetched 2026-12-12)

### 2.1 G6 stage — <https://app.notion.com/p/3f8c71b601838126b5fdd4bf1d3bcb79>

- State **Planned**; Evidence field **empty**; Review record: "Physical release
  review: NOT REVIEWED." Entry: "G5 release-blocking logic bugs closed. Baseline
  physical checkpoint already exists. Late bug fixes require regression and
  renewed implementation checks." Exit criteria unchanged from the 2026-12-03
  audit: "Required flow and precheck pass; all intended paths constrained; no
  unreviewed required timing failures; release evidence matches one commit."
  All six exit-review checklist items unchecked. **No state/evidence/exit
  changes vs the 2026-12-03 audit (verified: property-by-property comparison).**

| Card | Title | Status | Gate-critical | Dep | Acceptance (one line) |
|---|---|---|---|---|---|
| G6.01 `…d74a2221` | Audit final implementation constraints | Backlog | YES | G5.07 | All intended paths constrained; clock uncertainty and I/O assumptions explicit; exceptions justified; pad assumptions stay qualified |
| G6.02 `…6ac7bf42f` | Run release-candidate place and route | Backlog | YES | G6.01 | Correct CMOS5L/template/config; complete logic; reproducible from recorded inputs; failures retained |
| G6.03 `…424acfd86a9` | Close setup and hold timing | Backlog | YES | G6.02 | Required timing checks pass in supported corners; no unconstrained intended path; clock/rate changes propagate to protocol revalidation |
| G6.04 `…361d4365cda` | Complete physical checks and precheck | Backlog | YES | G6.03 | All official mandatory checks pass; memory views and power agree; warnings/unsupported analyses identified |
| G6.05 `…3402cd63c8` | Validate the mapped netlist | Backlog | YES | G6.04 | Reset-load-run and baseline pin checks pass on the mapped netlist; annotation/equivalence use specified; unsupported checks disclosed |
| G6.06 `…db7a3827c246` | Assemble signoff reports and release manifest | Backlog | YES | G6.05 | Hashes match all release artifacts; reports located; quantity classes distinguished; limitations explicit |
| G6.07 `…5886d40a6` | Review the physical release candidate | Backlog | YES | G6.06 | Stage checklist and mandatory checks pass; reviewer/limitations recorded; exact candidate handed to G7; no manufactured-silicon claim |

Card fields (live, 2026-12-12): all P0 Baseline; G6.01–G6.04 Physical, G6.05
Verification, G6.06–G6.07 Release; estimates 3/6/4/4/4/3/2 h (26 h total).

### 2.2 G7 stage — <https://app.notion.com/p/3f8c71b6018381bb8605dc67dfb97342>

- State **Planned**; Evidence **empty**; Review record: "Submission review:
  NOT REVIEWED. Submission receipt: none." Entry and exit criteria unchanged vs
  the 2026-12-03 audit. **One body change vs the audit:** the Dates section now
  carries the confirmed organizer cutoff inline — "January 18, 2027 at 11:59
  p.m. Anywhere on Earth (UTC−12), equivalent to January 19 at 11:59 UTC /
  18:59 WIB" with the organizer announcement link and "Recheck the cutoff and
  official form before submitting" — i.e., the stale-date condition the audit
  flagged has been corrected on the card.

| Card | Title | Status | Gate-critical | Dep | Acceptance (one line) |
|---|---|---|---|---|---|
| G7.01 `…2467d493f8` | Complete architecture and user documentation | Backlog | YES | G6.07 | Instructions match the release; claimed modes/rates identify evidence and assumptions; rationale and limitations included |
| G7.02 `…f35ecf9bec95` | Review licensing, provenance, privacy and AI use | Backlog | YES | G7.01 | Dependencies/IP terms recorded; AI use accurately described; no credentials/private content in the public release |
| G7.03 `…69748333` | Reproduce a clean release checkout | Backlog | YES | G7.02 | Clean checkout generates images, runs examples/tests and physical build; versions match manifest |
| G7.04 `…d1675edf6a` | Prepare board interfaces and silicon bring-up plan | Backlog | YES | G7.01 | Board voltage/pins/components explicit; smallest test first; no fabrication/delivery date promised |
| G7.05 `…26c12d6b98` | Review current rules and submission readiness | Backlog | YES | G7.03, G7.04 | Repository contents, public-release review and passing build evidence present; deadline/time zone/form rechecked; exact release identified |
| G7.06 `…8703d5b1` | Submit the approved public release | Backlog | YES | G7.05 | Actual submission confirmation identifies repo and release commit; links work; receipt retained before cutoff |
| G7.07 `…57a0d6c774db5d864a` | Reserved recovery and contingency window | Backlog | **NO** | G7.06 attempted | Activate only for actual failure or authorized non-functional repair; no new features; record "Not activated" if unused |

Card fields (live, 2026-12-12): all P0 Baseline except G7.07 (P1 Assurance);
tracks: G7.03 Verification, rest Release; estimates 3/2/3/2/2/1/0 h.

### 2.3 G5.07 (gate-critical prerequisite) — `…9dbc67345b2`

Live Status: **Review** (was Backlog at the 2026-12-03 audit). Gate-critical
YES; dependency G5.06; acceptance: "Required evidence reviewed; held-out result
checked against freeze; unknown/conditional results disclosed; exact versions
handed to physical closure." The closure record satisfying all four clauses is
authored locally (`evidence/G5/g507-closure-2026-12-11/`); **owner acceptance
pending** (verified: no acceptance recorded on the card or in the work log as
of 2026-12-12).

## 3. Deltas since the 2026-12-03 audit

1. **G5.05 ratified (D-20261210, 2026-12-10).** The 2026-12-03 audit recorded
   G5.05 open with a qualified-negative held-out record. The owner ratified the
   PS/2 held-out selection (G4.07-D5): corrected static rework 21/21 ALL PASS,
   source-conformant both directions, independent review ACCEPT-WITH-NOTES
   (`sub-77484126`, `b12cee4`). Qualifier: static/model-level; HDL/native
   execution belongs to G6 scope. Notion G5.05 read back Status Done.
2. **G5.06 accepted (D-20261210, 2026-12-10).** The 28-row requirement-to-
   evidence delta (`f5bc3126…`, independently reviewed) is the accepted G5
   closure evidence map; non-passing Must rows carried as accepted
   dispositions (scoped waivers 1/3, open deferrals 2/4/5, NOT ADJUDICATED
   rows), not as review failures.
3. **G5.01 accepted, option A (D-20261211, 2026-12-11).** 14 unrecovered
   first-run waveforms labeled unavailable (limitation, not mismatch).
4. **G5.07 closure record authored (D-20261211, 2026-12-11).**
   `evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md`:
   all four acceptance clauses SATISFIED; G5 review record per substage;
   verification baseline (frozen B17 `57c21a7…`; D07-v2 core `c36a5bef…`, host
   `89adb9de…`; assembler `2a4aa29d…`; D07-v2 uninstalled → physical versions =
   frozen B17 + pinned candidate deltas); 8 qualified claims; full disclosure
   inventory. Notion G5.07 moved Backlog → **Review**; owner acceptance
   (one word) is the only remaining step on the G5→G6 gate.
5. **Owner decision D-20261211 (2026-12-11, "ok, i approve implement all of
   it"):** G6 execution **granted** (new pi-durateam regular job, after G5.07
   closes); D07-v2 install **folded into the G6 grant** (materializes REQ-020
   installed evidence); DISCOVER re-emit granted as a bounded one-shot
   (`83c29e6` pattern); G7 release **remains held** until G6 results; release
   acceptance stays with the owner.
6. **DISCOVER re-emit one-shot PASS (2026-12-12, commit `62ccf8c`).** Single
   invocation of the granted one-shot: `runs/discover-reemit-2026-12-11/`,
   `attempt.rc=0`, 13/13 SHA-256 pins OK pre and post (pre == post), all stage
   rcs 0; runtime DISCOVER reply = expected corrected frame, all twelve §5
   fields exact, `nominal_clock_hz` = 20,000,000 Hz (wire `00 2d 31 01`), body
   CRC `00e0` (frozen `83c29e6` capture had disclosed the defective `00 d0 31
   01`/crc `9fd8`); read-only supervisor criterion PASS; independent VCD
   reconciliation PASS (120 records); 21-file archive force-added per the
   `83c29e6` precedent. Job `a8689f75` retained **blocked** (worker final-answer
   turn cut by the 15-min session cap after the attempt completed; engineering
   verdict rests on the retained attempt + receipts, not job phase). One-shot
   grant fully spent.
7. **D07-v2 candidate identity updated.** Host `g303_nibble_host.sv`
   `94300d1f04d6befc…` → `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf`
   (LEN fix `d_len+1` at L410; DISCOVER clock literal `8'hD0`→`8'h2D` at L276).
   Core `g2_c128.sv` `c36a5bef01152c15…` (adds `framed_stop` and related
   cancel/revoke paths); `g2_record_fetch.sv` differs; top wrapper
   `tt_um_g3_c128_256.v` byte-identical to B17. D07-v2 remains **UNINSTALLED**.
8. **New local record: G6.01 D07-v2 constraint delta** (commit `5d3cefe`,
   `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md`):
   constraint inputs structurally unchanged for D07-v2 (top + PDK + flow +
   corners identical; `screening.sdc` byte-identical to frozen `78ac1cd6…`);
   new internal paths (framed_stop/invalidate_session/revoke_execution/STOP
   run_ticks edge) are for the flow to expose — STA must re-verify; **G4.06
   baseline checkpoint not reusable as D07-v2 evidence** (3 RTL files differ;
   result sets cannot be combined per the 2026-12-03 audit §4); toolchain
   verified local 2026-12-12.
9. **G4.06 B17 baseline physical checkpoint: unchanged (verified).** phys-01:
   72/72 steps, 0 flow errors; clean DRC/LVS/antenna; 69.2233% utilization;
   slow-corner setup margin +3.112 ns; 18 slow max-slew flags within tolerance;
   ~11 h 45 m walltime (single-core routing bug; follow-up: set explicit
   integer `OPENROAD_THREADS` for later runs). It satisfies the G6 entry
   "baseline physical checkpoint already exists" only — a full D07-v2 flow run
   is required for the release.
10. **Live G6/G7 Notion cards: unchanged** vs the 2026-12-03 audit (all 14 task
    cards Backlog with identical properties; stage pages Planned with identical
    state/evidence/exit criteria; only the G7 Dates body section updated, §2.2).
    Minor local observation: `PROGRESS.md`/`PROJECT_CONTEXT.md` checkpoint
    headers still say 2026-12-09 while the work log carries 2026-12-11/12
    entries (navigation drift; no records were modified here).

## 4. G6 entry-criteria status

Per the live G6 stage card, entry requires: "G5 release-blocking logic bugs
closed. Baseline physical checkpoint already exists. Late bug fixes require
regression and renewed implementation checks."

| Entry clause | Status | Basis |
|---|---|---|
| G5 release-blocking logic bugs closed | **Evidence-complete, awaiting owner acceptance of G5.07** | G5.07 record authored, all four clauses SATISFIED, card at Review; G5.05 ratified (G4.07-D5), G5.06 accepted (D-20261210), G5.01 accepted (A), G5.02 accepted within scope, G5.03 complete, G5.04 stage review closed (waivers 1/3 scoped; deferrals 2/4/5 open as disclosures). The open deferrals are carried disclosures, not release-blocking logic bugs, per the accepted G5.06 delta. Gate remains on the owner's acceptance of the G5.07 record. |
| Baseline physical checkpoint exists | **SATISFIED (verified)** | G4.06 phys-01 B17 checkpoint, frozen at G4.07 (`evidence/G4/g407-freeze-20261118/`), unchanged 2026-12-12. |
| Late bug fixes → regression + renewed implementation checks | **APPLICABLE and planned** | D07-v2 host fixes (LEN L410; DISCOVER clock L276) are late fixes vs B17. Regression side: DISCOVER re-emit one-shot PASS at runtime (`62ccf8c`), LEN qualified in `83c29e6` scope; renewed implementation side: full D07-v2 flow run (G6.02) + G6.03–G6.05 — B17 result sets cannot be combined in (audit §4, delta.md §3). |

**What owner acceptance of G5.07 unblocks** (per D-20261211 grant lines,
work-log 2026-12-11): (a) the D07-v2 install (folded into the G6 grant;
materializes REQ-020 installed evidence, pre/post pin pattern per `83c29e6`);
(b) **full G6 execution** — the new pi-durateam regular job carrying G6.01–
G6.07 with the supervisor + independent-reconciler evidence contract; (c) the
downstream path to G7 — which itself **remains held** until G6 results exist,
and release acceptance stays owner-only. Nothing in the grant lifts the G7
hold or authorizes publication/submission.

## 5. Ordered G6 execution plan (post-acceptance)

Sequence follows the live card dependencies (linear G6.01→G6.07). All steps are
already execution-granted by D-20261211 except where flagged owner-only.
Walltimes: card estimates are engineer-effort; the LibreLane full run is
~12 h wall (G4.06 reference: 11 h 45 m, single-core routing bug — set explicit
integer `OPENROAD_THREADS` to avoid it, G4.06 checkpoint follow-up).

| # | Task | Deliverable | Input evidence | Tooling | Authorization | Walltime |
|---|---|---|---|---|---|---|
| 0 | **Install D07-v2** (granted, folded into G6 grant) | Installed candidate core + pre/post pin evidence; REQ-020 installed evidence materialized | D07-v2 core `c36a5bef…` / host `89adb9de…`; `83c29e6` pattern; delta.md | repo edit + iverilog/chipsim fixture scope | Granted D-20261211; **re-freeze (new baseline tag) is owner-only** if the release target moves from B17 | <1 h |
| 1 | **G6.01** constraint audit | Reviewed clock/IO/corner/crossing/exception inventory + final release constraint file decision | 2026-12-03 draft (`8b249060…`); G5.03→G6.01 handoff (STOP macro-boundary setup overrun 28/42 carried open); delta.md (`5d3cefe`); `resolved.json` flow defaults | read-only records + flow config review | Execution-granted; final pad/IO constraint scope decision → owner/advisor disposition (no transplanted constraints, D06) | ~3 h effort |
| 2 | **G6.02** release-candidate P&R | Reproducible 72-step LibreLane run on the installed D07-v2 core (new run tag; not phys-01) | Pinned flow identity (LibreLane `3.1.0.dev3` digest `d109140b8f17…`, PDK `ihp-sg13cmos5l`, 8x4 tile, top `tt_um_g3_c128_256`, 3 corners); G6.01 constraint set | Docker (verified) + pinned image (verified local); `python -m librelane --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l --run-tag <run> --overwrite …` (freeze-manifest launch command); `OPENROAD_THREADS` set explicitly | Execution-granted D-20261211; run via the authorized pi-durateam job route | **~12 h single-core** |
| 3 | **G6.03** setup/hold closure | Per-corner (3) STA setup/hold closure, exception dispositions, no unconstrained intended path; clock/rate change → protocol revalidation if any | G6.02 run STA reports; G6.01 inventory; B17 reference margins (D1 +3.112 ns slow) | flow STA reports (in-run) | Execution-granted | in-run |
| 4 | **G6.04** physical checks + precheck | DRC/LVS/antenna/IR-drop/disconnected-pins + required-checks audit of the official TT flow (missing mandatory check = gate failure, not waiver) | G6.02/03 outputs; G4.06 baseline as reference only (not combined) | flow checkers (magic/netgen/odb, in-run) | Execution-granted; **true waivers owner-only, never for mandatory checks** | in-run |
| 5 | **G6.05** mapped-netlist validation | Gate-level T1–T5 matrix on `final/nl` netlist: 15 baseline cases vs B17 s3 references, STOP/reset/load/run, X-escape monitor, SDF subset (typ), equivalence + unsupported-checks dispositions; watchdog/error-priority coverage per Gap-2 handoff (exact release target + B17-negatives disposition must be recorded first) | `g605-draft.md` (`37f4c803…`) spec; frozen 15-case set + s3 reference table; Gap-2 watchdog handoff (B17 CASE 3 FAIL + image-valid retention vs pre-LEN D07-v2 CASE 3 PASS) | iverilog 12.0 / SDF-capable simulator + frozen harness pattern | Execution-granted; release-scope decision (which target's negatives must be dispositioned) owner/advisor | ~4 h effort + GLS wall |
| 6 | **G6.06** signoff + release manifest | One-commit release set with `release-manifest.json` (sets A–H, performance table with quantity classes, append-only limitations, review block) | `g606-draft.md` (`14941576…`) skeleton; G6.01–G6.05 evidence; crosswalk identity rules | repo commit (local only, no push) | Commit made under the grant; **tag/release acceptance owner-only** | ~3 h effort |
| 7 | **G6.07** physical release review | Stage checklist + mandatory-check verification; reviewer/limitations recorded (REQ-026/027: actual recorded reviewer, preferably independent; no AI impersonation); exact candidate + evidence handed to G7 | G6.06 commit; stage exit-review checklist (6 items) | records review | **Review disposition owner-adjacent**: packet autonomous, human review mandatory | ~2 h effort |

Total: ~26 h card effort + ~12 h LibreLane wall (+GLS wall), dominated by the
single full flow run. After a passing G6.07: G7.01 → (G7.02→G7.03 ∥ G7.04) →
G7.05 → G7.06 (owner submission) → G7.07 contingency; G7 remains held until
G6 results exist.

## 6. Boundaries

- Records only: this report and its directory are the only local writes. All
  historical records (audit, drafts, handoffs, freeze, attempts) are preserved;
  this file is an append-style refresh and supersedes the 2026-12-03 map for
  current-state questions only.
- Notion read-only (`notion-fetch` only); no page updates, no status changes,
  no gate moves. No execution, no flow launch, no install, no re-freeze.
- No git operations (read-only inspection only: `git log`/`git show`/
  `git status`); no push. G6/G7 remain Planned/Backlog.
- Verified vs inferred: live Notion states and local file/commit facts were
  directly re-verified 2026-12-12 (marked verified above); the ~12 h flow
  walltime is a reference from G4.06 (verified record), not a re-measurement.

## Source references

- Live Notion (fetched 2026-12-12): stage pages `3f8c71b6…d3bcb79` (G6),
  `3f8c71b6…dfb97342` (G7); cards G6.01–G6.07, G7.01–G7.07 (ids in task
  prompt); G5.07 `3f8c71b6…67345b2`.
- Baseline audit: `evidence/tracking/g6-g7-readiness-audit-2026-12-03/report.md`.
- G5.07 record: `evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md` (+`receipt.json`).
- Work log: `docs/work-log.md` entries 2026-12-11 (D-20261211, G5.07 record) and
  2026-12-12 (re-emit resume/round-5 root cause/one-shot PASS `62ccf8c`).
- D07-v2 delta: `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md` (`5d3cefe`).
- Handoffs: `evidence/G5/g503-cdc-2026-11-21/g503-g601-electrical-handoff-2026-12-09.md`;
  `evidence/G5/g504-sensitivity-2026-11-21/gap2-g605-watchdog-handoff-2026-12-09.md`.
- Drafts: `evidence/tracking/g601-constraint-inventory-draft-2026-12-03/draft.md`
  (`8b249060…`); `evidence/tracking/g605-g606-prep-draft-2026-12-03/{g605,g606}-draft.md`
  (`37f4c803…`, `14941576…`).
- Re-emit attempt: `runs/discover-reemit-2026-12-11/` (21 files incl.
  `supervisor-receipt-2026-12-12.txt`, `vcd-reconciliation-2026-12-12.txt`),
  commit `62ccf8c`; package `evidence/G5/discover-reemit-2026-12-11/`.
- Baseline: `evidence/G4/g407-freeze-20261118/` (freeze manifest: image digest,
  launch command, corner identities); `evidence/G4/g406-hardening-2026-11-18/checkpoint-report.md`
  (walltime, `OPENROAD_THREADS` follow-up).
