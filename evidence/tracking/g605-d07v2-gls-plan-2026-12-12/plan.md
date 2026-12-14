# G6.05 D07-v2 gate-level simulation plan — addendum to the 2026-12-03 spec (records only, 2026-12-12)

**Status: DRAFT addendum, authorization-held.** Built on the B17-scoped spec
[`g605-draft.md`](../../g605-g606-prep-draft-2026-12-03/g605-draft.md) (preserved, unmodified),
whose §5.8 states it tests B17 and excludes D07-v2 "unless the owner promotes it with re-freeze".
Under D-20261211 (G6 execution granted; D07-v2 install folded into the G6 grant), the G6 release
candidate is the D07-v2 installed image, so G6.05 must validate the **D07-v2 mapped netlist**.
This addendum defines that delta. No gate-level simulation has been run; G6.05 remains Backlog;
no gate/status change.

## 1. DUT identity swap (replaces draft §1 DUT rows)

| item | value |
|---|---|
| netlist of record | `<phys>/g6-d07v2-<date>/c128/runs/phys-d07v2-01/final/nl/tt_um_g3_c128_256.nl.v` (produced by the G6.02 flow run; **not yet in existence**) |
| identity checks (at G6.05 time) | sha256 + size recorded; single top module `tt_um_g3_c128_256`; port list `clk, ena, rst_n, ui_in[7:0], uio_in[7:0], uio_oe[7:0], uio_out[7:0], uo_out[7:0]` (top wrapper byte-identical to B17 — verified 2026-12-12 — so the port/interface contract applies unchanged); step-06/step-44 intermediate netlists disclosed, not substituted |
| cell models / SDF | `runs/phys-d07v2-01/final/lib/<corner>/` and `final/sdf/<corner>/tt_um_g3_c128_256__<corner>.sdf` (3 nom corners, as in the draft; SDF subset = typ per T3.5) |
| RTL reference set | D07-v2 7 files, sha-pinned (host `89adb9de0a4b0620…`, core `c36a5bef01152c15…`, record_fetch `b06f115ea22895b3…`, + 4 identical to B17) — the equivalence/parity basis, **not** the B17 set |
| clock / env | unchanged from draft §2 (49.9950005 ns exact, memories X, X-escape monitor, ideal pin model, evidence contract) |

## 2. Step 0 (NEW, mandatory): D07-v2 RTL baseline

The draft's expected-observation reference (B17 s3 terminal table, 15 segments) is **B17-specific**.
D07-v2 changes the fault/cancel/STOP-edge paths (see
[G6.01 delta](../../g601-d07v2-constraint-delta-2026-12-12/delta.md)), so the D07-v2 expected
terminals must be re-established from its own RTL:

- Run the 15 frozen baseline cases (same frozen images/programs/scenarios, same G4.01 harness
  pattern with the DUT = `candidates/d07-v2/src` RTL) **at the exact 49.9950005 ns period** (so
  DUT-clock tick counts are directly comparable to GLS), plus the directed T1–T3.4 families.
- Output: **D07-v2 RTL reference terminal table** (per case: state/done/fault/ticks/tx/rx/reason)
  + per-case delta vs the B17 s3 table. Every non-empty delta must be attributable to a named
  D07-v2 change (LEN fix, clock field, `framed_stop`/new-fault/revoke paths, STOP run_ticks edge
  counting) and disclosed; an unexplained delta is a FAIL of Step 0.
- This table is the expected-observation reference for T3.1/T3.4 on the netlist. The card's
  "explicit RTL/netlist equivalence verification disposition" = Step 0 (RTL) ↔ T3 (netlist)
  agreement check + the T5.1 formal-equivalence disposition.
- Step 0 is candidate-scoped RTL execution under the G6 grant (post-acceptance); it is not
  performed now (one-shot spent; no native execution outside grants).

## 3. New directed family T6 — D07-v2 behavior (not in the B17 draft)

| # | Test | Expected observations | Pass/fail |
|---|---|---|---|
| T6.1 FAULT with RX-prefix retention | RX case (`i2c-r100` or `uart-rx`) with a directed fault mid-run (timeout-fault class per the `run_i2c_sto` pattern) | RX prefix retained in RX staging per the D07-v2 design intent ("execution-FAULT invalidation with RX-prefix preservation"); FAULT terminal exact per Step 0 table; ALERT sticky; session-invalidated per contract | Exact vs Step 0; retention witnessed on pins/STATUS |
| T6.2 revoke_execution on fault | As T6.1, then attempt START after fault + revoke | Execution permission cleared (new `revoke_execution` behavior in `g2_record_fetch`); a fresh BEGIN/load/COMMIT/ARM/START cycle required; no resume from retained state | Exact vs Step 0; no stale execution |
| T6.3 STOP run_ticks edge semantics | T3.4 pattern (physical STOP mid-RUN on ≥2 cases) | STOPPED(0x07) terminal with the D07-v2 STOP-time tick count (changed edge counting vs B17) — exact vs Step 0; delta vs the B17 24/24 STOPPED wire pattern disclosed | Exact vs Step 0; disclosure present |
| T6.4 framed_stop/new_fault reachability | Attempt pin-level reachability of `framed_stop`/`new_fault` internals | Either a directed pin-level witness, or the disclosure "internal path not pin-reachable — covered by flow STA (G6.03), not GLS" (truthful disposition per the card) | Witness or truthful disclosure |

## 4. Precondition (owner/advisor) — release-target disposition

Per the [Gap-2 watchdog handoff](../../G5/g504-sensitivity-2026-11-21/gap2-g605-watchdog-handoff-2026-12-09.md),
the exact release-target disposition must be **recorded before GLS execution**: B17 negatives
(deadline-edge physical STOP FAIL; retained `image-valid=1` in B17 FAULT controls) vs the pre-LEN
D07-v2 CASE-3 PASS. The GLS matrix includes the Gap-2 directed collision case (CASE-3) against the
exact release target (D07-v2 installed image). This is an owner/advisor disposition, not an
engineering call.

## 5. Inherited unchanged from the draft

- Global environment spec (§2): clock, memories-X, X-escape monitor (auto-FAIL on any X/Z outside
  reset window), pin model, evidence contract (verdicts/logs/traces/hashes/tool versions,
  `evidence/G6/g605-gate-level-<date>/` + SHA-256 manifest).
- T1 (reset, 5), T2 (load, 4), T3 (run: 15 baseline + RUNNING/ALERT discipline + STOP + SDF subset
  + optional watchdog), T4 (pin: OE/OD/host/sampling) — all pin-level; the top wrapper is
  byte-identical, so the interface contract applies unchanged; **expected values swap to the
  Step 0 D07-v2 RTL reference** where they reference the B17 s3 table.
- T5 (equivalence/annotation/unsupported-checks dispositions) — same truthfulness rule: a
  "not performed" disposition with the stated basis is acceptable; a claimed check without
  execution is a gate failure.
- Overall pass/fail (§4) with the Step 0 reference substituted; failed results retained, no
  silent re-runs.

## 6. Non-claims

Draft only — no gate-level simulation, no RTL run, no native execution of any kind for this task.
G6.05 remains Backlog (G6.04 dependency unclosed). The DUT netlist does not yet exist (G6.02
pending). No board/FPGA/silicon, no publication. B17 frozen `57c21a7` unchanged; D07-v2
uninstalled until the granted install step runs.

---

## Revision addendum (2026-12-14) — status update + clock reconciliation (record; pre-execution)

This addendum updates the 2026-12-12 DRAFT to reflect work completed since. It runs **no**
gate-level simulation; G6.05 execution is the next step under the G6 execution grant
(`D-20261211`). The original DRAFT body above is preserved unchanged.

1. **Step 0 (section 2) is CLOSED.** D07-v2 RTL baseline established: **33/34 PASS + 0
   unattributed deltas + 1 disclosed deviation** (g403/s7 post-stop ALERT `uo_out[7]`) at the
   corpus-native symmetric **50 ns** clock; all 145 runs match the B17 WAITEND terminals. s7
   disposition = accept-with-disclosure (`D-20261214-step0-s7-accept-disclose`): real / narrow
   (one observability pin) / attributable to the intentional session-control rework; core
   limit-expiry timeout policy CORRECT (fault=0x11 @ tick 100000). The D07-v2 RTL reference
   terminal table for T3.1/T3.4 = the 50 ns Step 0 run
   (`runs/step0-d07v2-20261214-50ns-crosscheck/`), with the s7 deviation disclosed.

2. **Netlist of record (section 1) now EXISTS + is verified** (the "not yet in existence" note is
   superseded by the completed G6.02 flow): `final/nl/tt_um_g3_c128_256.nl.v`, 7,741,254 bytes,
   sha256 `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b`, matching
   `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json`. SDF + cell lib present for all 3
   nominal corners (nom_fast_1p32V_m40C / nom_slow_1p08V_125C / nom_typ_1p20V_25C).

3. **Clock reconciliation (section 1 "clock / env" + section 2 period) — revises the
   49.9950005 ns statement.** Step 0 established that the frozen B17 goldens and the valid
   D07-v2 reference are the corpus-native **symmetric 50 ns** clock; the asymmetric 49.995 ns
   clock (`#24.998/#24.997`) produced SCL-window / run_i2c_st artifacts (5 failures + 2 +1-tick
   deltas at 49.995 ns vs 0 at 50 ns). **Engineering judgment (flagged for owner review): run
   GLS at the 50 ns target period + SDF annotation per corner**, expected observations from the
   50 ns Step 0 reference. Basis: (a) tick/window counts must be compared against the valid
   corpus-native reference (50 ns); (b) setup/hold timing is already verified by STA at all 3
   corners (G6.03 PASS, worst slow 4.331 ns); (c) 49.995 ns is a PnR screening margin
   (20.002 MHz fmax), not the GLS simulation clock. The 49.995 ns asymmetric Step 0 run is kept
   as a clock-sensitivity data point, not the comparison basis.

4. **Interface contract (section 1) — path-A note.** The top wrapper `tt_um_g3_c128_256` is
   byte-identical to B17 (port list unchanged), so the pin/interface contract applies unchanged.
   Under owner path (A) (`D-20261214-step0-owner-path-A`) the host response LEN convention is
   spec-correct (LEN includes STATUS; result count = LEN-1, total LEN+4). GLS expected
   observations must use the D07-v2 LEN convention (the Step 0 reference), which section 5's
   "expected values swap to the Step 0 D07-v2 RTL reference" already covers.

5. **Precondition (section 4) met.** Gap-2 release-target disposition recorded
   (`D-20261213-gap2-disposition-A`, Option A = D07-v2 installed image); G6.04 dependency closed
   (run card sec.4 PASS).

6. **Status:** ready for G6.05 GLS matrix execution (T1-T4 + T6 + SDF subset) under the G6 grant.
   Not yet executed. No gate/status change from this addendum; failed results will be retained.
