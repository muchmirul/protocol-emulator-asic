# G5 worker handoff — apply the records-only decision table

**2026-12-04 · Planning and records only.** The [owner’s decision table and its
append-only correction](../evidence/G5/g5-records-only-review-2026-12-04/report.md)
are answered. [Current routing](../PROJECT_CONTEXT.md) supersedes their dated
“next owner decision” wording. Missing acceptance evidence blocks G5 advancement;
there is no unanswered table or routine worker decision to send back to the owner.
Frozen B17 remains `57c21a7`. This handoff does not authorize worker execution.

## Current status (2026-12-04, after the first smoke)

The single G5.01 `h4-arm-noimg` smoke is **complete** (attempt-1 PASS; receipt [evidence/G5/g501-adversarial-seeded-2026-11-19/smoke-2026-12-04/report.md](../evidence/G5/g501-adversarial-seeded-2026-11-19/smoke-2026-12-04/report.md), commits `2a3c0b4` / `0ee8cee`; advisor follow-up correction appended to that receipt). The **one-time execution grant is exhausted**. The text below remains the dated plan of record and no longer describes a pending action; do not rerun the smoke or dispatch work without new owner authorization.

> **Routing pointer (2026-12-05, added later — dated text above unchanged):** the
> records-only G5 review is complete (Gap A batch 2 per-wait 22,000-edge expiry verified
> exact with corrections C1–C3; Gap C/D complete with qualification; G5.01 repro closed
> out with the NOT-approved diagnostic; Gap B near-deadline collision check executed on
> B17 — CASE 3 physical-STOP-priority FAIL, see
> [evidence/G5/g504-sensitivity-2026-11-21/watchdog-collision-b17-2026-12-05/report.md](../evidence/G5/g504-sensitivity-2026-11-21/watchdog-collision-b17-2026-12-05/report.md)).
> Current state: `PROJECT_CONTEXT.md` 2026-12-05 checkpoint (tip `9683574`, superseded by
> the Gap B run commits `eeb5b4a`/`c4446bd` as of this pointer). Execution grants: the
> G5.04 gap-check "solve it" scope is in force; no further native execution without new
> owner authorization.

> **Routing pointer (2026-12-05, added later — supersedes the smoke-owner routing below and the
> `9683574`/`eeb5b4a` checkpoint above; dated text unchanged):** the G5.01 first smoke was run
> (attempt-1 PASS) and the G5.04 gap checks executed under the owner's 2026-12-05 grant
> (commits `c8a82c3`/`daac304`): **D07-v2 CASE 3 PASS** (evidence for the baseline decision, not an
> install/re-freeze/acceptance), Gap A legal NACK recovery covered by existing B17 wire-oracle
> evidence (cited, not re-run), Gap A combined+stretch **blocked** (attempt not spent, open), Gap B
> executed on B17 (CASE 3 STOP-priority FAIL) with disposition **NOT approved** (open without
> waiver). The one-time execution grant is spent; no further native execution, baseline change,
> or combined+stretch image design without new owner authorization. The owner's next actions are
> (1) the B17 baseline disposition and (2) the Gap A combined+stretch scope. Current routing:
> [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) (tip `daac304`) and the [D07-v2 requalification
> checklist (provisional)](../evidence/G5/g504-sensitivity-2026-11-21/d07v2-requalification-checklist-2026-12-05/report.md).

> **Routing pointer (2026-12-07, added later — supersedes the 2026-12-05 pointers above as current routing; dated text unchanged):** the owner’s two pending actions are now answered. **Path B approved and in force** (B17 `57c21a7` frozen; D07-v2 requalification staged, not installed). **Gap A combined+stretch: records closeout complete** (commits `f4bb457` + `c5adedc`, plus the 2026-12-07 snapshot-retention follow-up): no valid combined workload fits the 16-row draft image under the listed mapping (19-row budget vs 16-row image; `docs/workloads.md:156`), the model dry-run preflight is FAIL (behavioral, not native), and no validated oracle exists (exact drafts retained as non-executable evidence). **The bounded native attempt was NOT spent; no native attempt until a qualifying fit is demonstrated AND a validated checker exists** (delayed-arm positive-trace qualification + negative controls open). **G5.01 acceptance HELD** (14 originals not recovered). No push, no baseline change, no waiver. Current routing: [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) (2026-12-07 section).

> **Routing pointer (2026-12-08, added later — supersedes the 2026-12-07 pointer above as current routing; dated text unchanged):** the D07-v2 GA3 requalification program is in flight under Path B (tip `acbee2e1`, local-only, no push): run card v3 + mode-based r2 checker (control-mode replay-verified 29/29 on the pinned B17 GA3 capture; candidate mode unvalidated by design) + preflight r1 offline suite 8/8 (last guarded batch) + first-outcome reconciliation, all recorded in the proposal dir and the append-only logs. **Advisor GA3 execution review (2026-12-08): native GA3 and candidate-mode execution are NOT approved**; the adjudication contract (WC-1, `ad5e128c`) remains a proposal; the delegated records-only amendment **§10 (`acbee2e1`)** — P2′ strict seed, P3′ tail reach/coverage + capture-trust hierarchy (trusted absence = FAIL; incomplete missing = NOT ADJUDICATED, never PASS), P4′/P5′, W5 (T\*,a) + strict pre-a, W6 known 1→0, W7 retained, T\*/a dependencies, exact contract T5 + separate tick-alignment proof, P6 (a ≤ X′), corrected M5 (both edges), six paper expectations, B17 control values recorded statically — is delivered and **under advisor review**. **No native GA3, no candidate mode, no WC-1 implementation until approved** (any code/run-card change needs a separate grant). Gap A combined+stretch: UNSPENT (no qualifying fit; no validated oracle). G5.01 acceptance HELD. Current routing: [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) (2026-12-08 section).

> **Routing pointer (2026-12-08, added later — supersedes the 2026-12-08 pointer above as current routing; dated text unchanged):** the D07-v2 GA3 review cycle continued under Path B (local-only, no push). The §10 amendment (`acbee2e1`) was **reviewed — verified; WC-1 remains a proposal; native GA3, candidate mode, and checker implementation NOT approved** (gaps: uniqueness needs full countability; preflight ACCEPT is necessary but not sufficient — the C3–C5 equivalence was false; T5 arithmetic is the assertion, not the eligibility gate; candidate STOP distinct). The **bounded offline qualification plan** (`ec33dd0b`) was delivered and **reviewed**, producing the **adjudication correction + C8 source review** (this cycle's latest commit): three distinct classes (r1 rejection / tool error / per-predicate eligibility); W1 (peer-qualified OE drops) and W7 (complete-log count) corrections; T5 correction (eligible + mismatch = FAIL; ineligible = NOT ADJUDICATED); C8 source derivation with exact pinned references (E′ = rs′·50,000 − 25,000 ps, 25 ns rise-to-log separation; lo′ = rs′·50,000 + 25,000 ps a different timestamp; a = T0 + (rs′ + we′.ticks − 1)·P derived under conditions C-1…C-5); **the alignment anchor remains UNPROVEN for the candidate — candidate T5 NOT ADJUDICATED; source-only reasoning and B17 are not candidate calibration**; fixed proposed offline suite S1–S6 (PAPER ONLY, not constructed, not run). **No execution of any kind is approved.** Current routing: [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) (2026-12-08 section).

> **Routing pointer (2026-12-08, added later — supersedes the earlier 2026-12-08 pointers above as current routing; dated text unchanged):** the D07-v2 GA3 review cycle continued under Path B (local-only, no push). The correction + C8 source review (`bb528bc4`) was **verified and accepted**: the conditional 25 ns RUNNING-rise-to-RUNSTART-log separation is supported by the pinned sources; the r2 lower bound is the following posedge; this is not candidate calibration; **candidate T5 remains NOT ADJUDICATED**. The advisor's T5 refinement (grid-aligned uo[6]/ALERT alone does not establish stable up or distinguish a new expiry fault from sticky/link-block; WAITEND can exit at its bound) and the paper-suite defects (mid-suite stop; alternatives not fixed inputs; no stage/bounded fault mechanism) were processed into the **deterministic offline pre-STOP suite plan** (this cycle's latest commit): per-case expected dispositions separated from suite-level STOP (4 exact stop conditions); tool rc vs adjudicated outcome (r1 0/3/1, r2 0/1 with rc1 on false predicates = a verdict); fixed deterministic inputs (T2 VCD lines 1–2676; T3 delete log line 76; T4 three exact line edits moving the alert/uo[7] rise to X′+P; T6 scenario[:5048]; B1 manifest SHA flip); exact expected outputs per case (S1 PASS-merits + T5 NA; S2 pre-STOP NA not PASS with no T*/a borrowing; S3 REJECT no verdict; S4 FAIL complete evidence, never relabeled); program = Check A (S1–S4) → Check B (Class B self-test, terminal) → Check C (guard self-test, terminal); first-outcome/no-retry per the 5205d06f reconciliation (30aca16f final eight were not a clean first pass); T5 conditions now C-1…C-7 (WAITEND wt < bound = 80,000; terminal cause fault=1 ∧ reason ∈ {0x11,0x12} ∧ running=0 ∧ done=0). **PAPER ONLY — nothing constructed or run; no execution of any kind is approved.** Current routing: [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md) (2026-12-08 section).

## Next action *(superseded — see the 2026-12-05 routing pointer above: the smoke was run PASS and the G5.04 gap checks executed under the owner's grant; the owner's next actions are the B17 baseline disposition + Gap A combined+stretch scope)*

**The owner runs the first smoke test; the worker does not run or dispatch it.**
Use the existing G5.01 [`h4-arm-noimg.json`](../evidence/G5/g501-adversarial-seeded-2026-11-19/scenarios/h4-arm-noimg.json)
and [`tb/run_g501.py`](../evidence/G5/g501-adversarial-seeded-2026-11-19/tb/run_g501.py)
with the six recorded, hash-matched B17 RTL inputs. The scenario expects ARM with
no image to return `S_BADSTATE` without starting RUN, then STOP to reach STOPPED.
Use a fresh dated attempt directory as the runner’s explicit absolute `OUTDIR`;
never use the default output directory or the old `run_sweep.sh`. Enforce the
shared nonblocking `evidence/G5/native.lock` and the 20 s / 512 MiB limit externally:
the existing runner does not enforce those project limits. If the lock, limits,
or source identity cannot be verified, do not start.

**On receipt, do a records-only intake.** Record the revision and input hashes,
command, environment, resource limits and exit code. Preserve the log, waveform,
checker verdict and available partial artifacts even on failure or timeout. Check
that the observed result and artifacts match the claimed attempt; distinguish a
checker failure from a tool/resource failure or incomplete record. Append one
progress record for any new evidence. A smoke pass is new directed evidence, not a
replacement for the fourteen first-run records or a G5 acceptance result. A
failure is preserved and scoped; do not retry, fix RTL, or start the sweep. If
there are no new artifacts, record nothing new and do not reopen the table.

## Plan by item

| Item | Recorded decision | Evidence needed to advance; not an execution instruction |
| --- | --- | --- |
| G5.01 regression | **Acceptance held.** Named reviewer `fpga chip js`: REJECT on retained first-run evidence. Keep 149/149 separate as post-fix evidence. | The 14 original first-failure waveforms and per-run verdicts were not recovered. Only authenticated originals can answer that historical retention question. If a new acceptance path is later authorized, preserve each new first outcome and submit the new evidence for separate review; never label a rerun as original. |
| G5.02 formal/fallback | Preserve the documented scoped fallback; no new disposition in this table. | REQ-022 fallback applies only to its recorded cases; formal remains inconclusive. D07-v2 is candidate-only, not an installation or a pass. |
| G5.03 timing | **Open; TX16 deferred. No hardware work.** | Need assembly-specific SDA and SCL command-to-voltage-crossing evidence for the 100 ns contract, with qualified loads, drivers and conditions. Macro clock-to-OE is not voltage-crossing evidence. |
| G5.04 A — clock stretch (REQ-011/016) | **Open, no waiver; proposal only.** | Independent per-wait counter oracle: exact 22,000-edge expiry; legal NACK recovery and combined/stretch timing under qualified pad assumptions. The retained absolute timeout is not a per-wait bound. |
| G5.04 B — watchdog/error priority and pin release (REQ-015) | **Open, no waiver; proposal only.** | Independent collision checks of reason, state and pin release. [Reset/recovery §3](reset-recovery.md#3-priority-at-a-rising-edge): lowest code for simultaneous new execution faults; watchdog beats normal completion; physical STOP/reset outrank both. A lone watchdog expiry is not enough. |
| G5.04 C — validity on FAULT (REQ-013/014) | **Open, no waiver; proposal only.** | Check both validity flags clear on execution FAULT while reason and complete RX prefix are preserved. Frozen B17 evidence shows both flags stayed set. Any fix validation requires a separately identified and authorized revision; no B17 patch or re-freeze. |
| G5.04 D — exceptional control (REQ-008/015/019) | **Open, no waiver; proposal only.** | Check reset/deselect masks outputs without a clock, physical STOP clears on its first sampled edge, and reselection cannot resume stale RUN. Check the integrated first-edge OE/fetch contract separately. If authorized later, validate D07-v2 (`ffe5f64`) on a separately identified revision; never install into or re-freeze B17 under this scope. |
| G5.05 held-out protocol | **Open; stop work on the studied candidates. No replacement selected.** | No studied image qualified. REQ-024 needs a source-conformant, previously unimplemented protocol on unchanged frozen hardware. Candidate selection is not part of this handoff. |
| G5.06/.07 and G6 | **No G5 advancement or G6 execution.** | Review missing Must evidence and exact revisions under G5.06/.07 before G6. G6 execution requires a separate grant after G5 acceptance; its preparation drafts are not sign-off. |
| G7.06 release/submission | **Hold.** | Prepare the exact file list, license and completed G7.05 checklist before seeking release approval; do not publish or submit. |

## Worker decision rule

Choose routine review details within the current scope: artifact layout, provenance
checks, evidence routing and how to report a tool failure. If an input is missing,
name the exact missing artifact or criterion and continue any independent work
already in scope. If nothing is in scope, stop cleanly at the documented hold
rather than opening a pending owner question. Do not ask for a new disposition
on already answered rows. Treat new execution, scope changes, Glasgow C3 access,
baseline changes, waivers, gate changes and release as separate authority boundaries,
not routine choices. Do not dispatch a worker just to wait for the smoke result.
