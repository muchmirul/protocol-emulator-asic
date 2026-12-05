# D07-v2 baseline disposition — requalification checklist (PROVISIONAL)

**Status: PROVISIONAL decision-support analysis, records-only.** This is NOT an approval to run checks, install, re-freeze, or change the baseline. B17 `57c21a7` remains frozen; D07-v2 remains uninstalled. The D07-v2 CASE 3 PASS is **counter-deposit wrapper-simulation evidence** (not a full elapsed-watchdog run); the B17 CASE 3 FAIL still stands. Prepared to inform the owner's baseline disposition decision (the immediate blocker for G5.04 Gap B closure). The owner's decision and fresh bounded grants are required before any "must repeat" item is executed. The combined+stretch image design, further HDL, waiver/install/re-freeze, and public disclosure are **not** approved under the closed check grant.

> **Erratum (2026-12-05, records-only):** `erratum-2026-12-05.md` (companion) supersedes five specific rows/claims in this checklist — section 2 (g2_record_fetch / `invalidate_session` re-arm), the G5.01 + G5.02 rows, the Gap A LIMITABS row, the Gap B / Gap D / Gap C rows, the G4.06 row, and section 8 (carry-forward) — per the advisor's verified corrections. The dated text below is **preserved, not rewritten**; read the erratum before relying on those rows.

## 1. Exact source / fixture pins

| file | B17 sha256 | D07-v2 sha256 | changed |
|---|---|---|:---:|
| `g2_c128.sv` | `1ff81bd578b7…` | `c36a5bef0115…` | **CHANGED** |
| `g2_record_fetch.sv` | `197b805d23d8…` | `b06f115ea228…` | **CHANGED** |
| `g303_nibble_host.sv` | `5d9b29037c15…` | `5a3ece45a995…` | **CHANGED** |
| `g2_ac_pins.sv` | `00c2aee19a1d…` | `00c2aee19a1d…` | same |
| `g2_ac_scalar_decode.sv` | `a7c3c95166c8…` | `a7c3c95166c8…` | same |
| `g2_ac_serial_payload.sv` | `647f631c7a39…` | `647f631c7a39…` | same |
| `tt_um_g3_c128_256.v` (wrapper) | `d205a9e07bcd…` | `d205a9e07bcd…` | same |

- D07-v2 source set: `candidates/d07-v2/src/`, pinned by `evidence/G5/d07-candidate-v2/candidate-source-sha256.json`.
- Bench (unchanged): `evidence/G5/d07-candidate-v1/watchdog-priority/watchdog_tb.sv`, sha256 `e677c211…610380`.
- B17 freeze manifest: `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (7-file set, `rtl_and_reviewed_semantics`).
- D07-v2 CASE 3 evidence: `evidence/G5/g504-sensitivity-2026-11-21/watchdog-d07v2-case3-2026-12-05/` (report + provenance + first log; vvp digest `a194e44f…`, binary not committed).

## 2. What D07-v2 changes (semantic summary)

- **`g2_c128.sv`** (controller): adds a `framed_stop` input; reworks STOP/fault priority — `if(running) run_ticks<=Now[20:0]` (the final sampled RUN edge counts toward elapsed cycles, even on STOP), the `if(stop)` branch sets `done<=0;fault<=0;reason<=8'h03` unconditionally (no fault guard), a new `framed_stop` branch, and a `new_fault` guard on the reject path; `fire` is additionally gated by `!framed_stop`. The `g2_record_fetch` instantiation now passes `.invalidate_session(stop||framed_stop)` and `.revoke_execution(new_fault)`.
- **`g2_record_fetch.sv`** (record fetch): adds `invalidate_session` and `revoke_execution` inputs; clears on `(clear_control||invalidate_session)`; on cancel/reject, `revoke_execution` clears `executable_valid` (faults revoke the image but retain `loaded_count` for diagnosis; an ordinary END/STOP must still allow a later re-arm).
- **`g303_nibble_host.sv`** (host): removes the `A_STOP` action; drives the core `.stop` **directly** from `wire_stop = ui_in[6]` (`:69` → `:160 .stop(wire_stop)`, combinational — the B17 one-cycle-late `core_stop` register path is gone); `stop_sampled` (`:92-93`) is a **separate** register gating only the host handshake `rvalid`/`hready` (`:141`/`:143`); reworks reset/deselect session revocation (`selected_reset_seen`, `release_pipe`, `up`); adds host-side COMMIT validation before the core is sealed by ARM_DATA.

## 3. Carry-forward vs must-repeat

| check | B17 status | affected by D07-v2? | disposition | why |
|---|---|:---:|---|---|
| G5.01 adversarial+seeded 149-case | PASS (evidence level) | yes (all 3 files exercised) | **MUST REPEAT** | STOP/fault/reset/host-handshake semantics changed; any of the 149 cases or a negative control could regress. |
| G5.02 white-box formal | open / inconclusive | yes (transition system changes) | **MUST RE-DERIVE** (downstream) | the 266-dead-input proof and the as4 clear/stop property must be re-derived on D07-v2; already open, so this is a downstream cost. |
| G5.03 host / no-progress / TX16 | open | yes (host changed) | **MUST RE-EVALUATE** | reset/deselect/handshake changed; the no-progress-at-65,536-edges result and host-receiver behavior may shift. Pin-level electrical (g2_ac_pins unchanged) is unchanged, but drive timing changed. |
| G5.04 Gap A 22,000-edge per-wait expiry | verified exact | yes (`g2_c128` WAIT/LIMITEVT) | **MUST REPEAT** | the per-wait counter lives in the changed controller. |
| G5.04 Gap A LIMITABS GA1/GA2 | PASS (first attempt) | yes (`g2_c128` WAIT) | **MUST REPEAT** | WAIT mechanism in the changed controller. |
| G5.04 Gap B CASE set | 0–2 PASS, 3 FAIL, 4 not run | yes (STOP/fault priority) | **MUST REPEAT (0–4)** | D07-v2 CASE 3 PASSES; the full set must be re-run to confirm 0/1/2 still pass and 3/4 behavior. |
| G5.04 Gap C fault-validity | complete w/ qualification | already D07-v2 (`e366083`) | **ALREADY ON D07-v2** (candidate-only) | the fault-validity run already used D07-v2 sources; confirm it used the current pins. |
| G5.04 Gap D START/STOP order/count | closeout complete | yes (STOP handling) | **MUST REPEAT** | STOP path changed. |
| G5.04 loader/STOP 12/12 + boundary/branch 5/5 | PASS | yes (STOP handling) | **MUST REPEAT** | STOP handling changed. |
| G4.05 per-row budgets (15/15) | complete | maybe (`run_ticks` + STOP/fault) | **MUST RE-VERIFY** | the `run_ticks` and STOP/fault rework may change cycle counts. |
| G4.06 PPA (8×4 die, 69.2233% util, DRC 0, LVS match, 0 tv) | complete (evidence level) | yes (RTL changed) | **MUST RE-RUN** | placement/routing/DRC/LVS/STA must be re-run on D07-v2; a re-freeze would be required (NOT approved). |

> **G5.02 refinement (2026-12-05, append-only; supersedes the G5.02 row's "MUST RE-DERIVE" framing, which the erratum already softened):** the owner-accepted REQ-022 scoped fallback (directed simulation + inspection; owner "yes i accept" 2026-11-23, `g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md`) **already includes D07-v2 directed candidate validation** — `ffe5f64` + `797df2b` (switching/interruption/reload) + `189bcbe` (record-fetch block on C3); `evidence/G5/d07-candidate-v2/report.md` (10/10 host-interface regression, 5/5 integrated address bounds, SPI overflow/preservation, etc.). So for a D07-v2 baseline the **directed-simulation fallback is already done** (not a new Path B cost); the only item not re-derived is the **formal proof**, which is **inconclusive and not a mandatory requirement** (erratum, correction 3 — rederive affected obligations or rely on the accepted fallback, not a full proof as a given). D07-v2 directed results are candidate-only and do not replace B17.

> **G5.02 qualification (2026-12-05, append-only; supersedes the "directed-simulation fallback is already done for a D07-v2 baseline / only proof remains" framing in the note above; advisor-reviewed, citing `7d950dc` + five-family map):** the `7d950dc` receipt (`g502-formal-2026-11-19/review-2026-11-21/owner-fallback-acceptance.md`, owner "yes i accept" 2026-11-23) accepts the REQ-022 (Should) method **only for the documented property/configuration/sequence/observation**. It cites the D07-v2 digital cases (`ffe5f64` + `797df2b`) and the historical C3 fetch-block test (`189bcbe`) — **those exact observations are reusable** for a D07-v2 baseline (same candidate). It does **not** say the entire fallback is done for a hypothetical D07-v2 baseline, nor that only non-mandatory formal remains. The five-family map (`g504-sensitivity-2026-11-21/traceability-2026-11-21/fallback-evidence-addendum.md`) retains **unproved** P-VALID / P-BOUNDS / P-OE / P-STATE / P-STOP scope (e.g. bounds/entry/other validity guards and async session invalidation, arbitrary runtime fetch-span / RX-expected-prefix, always-safe OE / open-drain-at-every-edge / platform isolation, wider priority combinations, full integrated watchdog / first-sampled-edge physical STOP); C3 supplied revoke **externally**, not integrated FAULT, external SPI, or pad validation. Live G5.02 is **Backlog** (formal inconclusive) and the G5.01 dependency is **held**.
>
> So for Path B (move to D07-v2), three things are separated: **(1) reusable exact candidate observations** — the D07-v2 digital cases + C3 fetch-block test — **carry forward** (same candidate, already accepted); **(2) uncovered affected cases** — the unproved P-VALID/BOUNDS/OE/STATE/STOP scope above — **still need re-derivation or a separate REQ-022 fallback disposition**; **(3) the scope/acceptance decision** (whether to move the baseline) is an **owner** action. The **formal proof** is inconclusive and not a mandatory requirement (erratum, correction 3). This is a records-only qualification; it is **not** a run grant, a status move, or a candidate-wide fallback acceptance. No new audit was run.

## 4. Acceptance oracles (what "pass" means on D07-v2)

- **G5.01:** 149/149 PASS with the same 10 named oracle pins and 3/3 negative controls detected (named independent checker, not exit 0).
- **G5.04 Gap A:** pin-level predicate + exact raw delta on saved captures; expiry exactly 22,000 edges after controller SCL release (not fitted K/T_POST offsets).
- **G5.04 Gap B:** settled host STATUS / READ_RX per case (not just the core terminal result); a named oracle per case.
- **G4.06:** DRC 0, LVS match, 0 timing violations at 3 corners, PPA within the frozen envelope.
- **General rule:** an expected-outcome PASS or simulator exit 0 is not evidence of fault detection; attribute detection to a named independent checker/oracle.

## 5. Prerequisites (before any "must repeat" item runs)

1. Owner decision to move the baseline to D07-v2, **or** an explicit grant to re-run a specific check.
2. A fresh `evidence/G5/native.lock` envelope (20 s / 512 MiB per invocation) for each native check; one compile + one attempt per check; preserve the first outcome (no retries).
3. The D07-v2 source set re-pinned against `candidate-source-sha256.json` before each run.
4. For G4.06: chipsim/GPU access plus a re-freeze decision (NOT approved under the closed grant).
5. No duplicate job; no cap bump; no fix/retargeting; no hardware access.

## 6. Stop conditions

- No install / re-freeze without explicit owner approval.
- No waiver.
- Stop at the first mismatch; preserve the first failure (do not overwrite or rerun to "fix").
- If D07-v2 regresses any G5.01 case → stop, preserve, and route to the owner.
- Public disclosure NOT approved (no push, no sanitized export of this analysis).

## 7. Decision paths (for the owner)

- **Path A — keep B17:** accept the CASE 3 deadline-edge STOP-priority collision as a documented known limitation. G5.04 Gap B stays open without waiver; disposition = "B17 retained; CASE 3 collision documented as a known defect (D07-v2 would resolve it)." G5 sign-off then proceeds on B17 with the CASE 3 failure carried as a qualified known issue. Cost: minimal (records-only). **Advisor refinement (2026-12-05, append-only; recorded in Notion G5.04): the preceding "sign-off then proceeds" wording is NOT a sign-off route.** Retaining B17 and documenting the CASE 3 STOP-priority failure leaves **Gap B open without waiver** (it is a real defect, not merely a documented known limitation) and **G5.01 acceptance remains held independently** (the 14 original first-sweep failure waveforms + per-run verdicts are unrecovered; the reviewer REJECT stands). So Path A is a valid owner decision (retain B17 with known open gaps) but it keeps the project blocked on G5 sign-off; it does not clear it.
- **Path B — move to D07-v2:** execute the full requalification checklist in section 3 (G5.01 149-case, G5.02 formal re-derivation, G5.03, G5.04 all gaps, G4.05 budgets, G4.06 PPA). Cost: large (multiple native runs + a G4.06 physical re-run + a re-freeze). Requires a new bounded grant per native check, a re-freeze decision, and G4.06 GPU access.

## 8. What carries forward unchanged (safe to reuse)

- The 4 unchanged files (`g2_ac_pins.sv`, `g2_ac_scalar_decode.sv`, `g2_ac_serial_payload.sv`) + the wrapper (`d205a9e0…`): pin-level electrical characteristics are unchanged.
- The bench (`watchdog_tb.sv` `e677c211…`) and all fixture images/programs: reuse as-is (they are inputs, not the DUT).
- The B17 freeze manifest and all G0/G1 evidence: unchanged.
- Records-only artifacts (crosswalks, coverage classifications, exclusion notes): reusable as context — they describe B17; the underlying native checks in section 3 must be re-run on D07-v2.
