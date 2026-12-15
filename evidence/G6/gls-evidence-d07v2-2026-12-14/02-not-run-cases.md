# Cases NOT RUN — gate-level GLS attempt1 (2026-12-14)

Follows the actual run records (not paraphrase): `verdicts.json`, `out/results.xml`,
`out/gls_accept-run.log` under `runs/gls-d07v2-20261214/attempt1/`.

## What the run record says (verbatim verdict keys from `verdicts.json`)

| record key | verdict | record detail (verbatim) |
|---|---|---|
| `T1_reset_idle_contract_gls` | FAIL | "RUNNING/ALERT pins X instead of 0 (2 check errors)" |
| `T2_T3_T4_remaining_gls` | NOT-RUN | "run auto-aborted by X-escape monitor at t=1.55us per plan evidence contract" |
| `T6_family_gls` | NOT-RUN | "blocked by the same X determinism failure" |
| `SDF_subset` | NOT-RUN | "iverilog v12 cannot annotate SDF; timing closure separately covered by STA at 3 corners (G6.03)" |

## The executed acceptance testbench and its cases

The gate-level run used the 6-case acceptance tb (source
`/home/dev/chipsim-projects/js-challenge-d07v2/test/tb.sv`, one disclosed edit =
xmon instantiation, `tb_gls.diff`). The actual case names (from
`rtl_control/results.xml` and the RTL-control log) are:

1. `reset_idle_contract` — RAN at gate level: FAIL (2 errors), aborted the run.
2. `framed_crc_reject` — NOT RUN at gate level.
3. `load_arm_run_tx` — NOT RUN at gate level.
4. `stop_returns_ready` — NOT RUN at gate level.
5. `limit_expiry_fault` — NOT RUN at gate level.
6. `reinit_after_reset` — NOT RUN at gate level.

Evidence: `out/gls_accept-run.log` contains exactly one `CASE-END` line
(`reset_idle_contract errs=2`) and then the X-monitor abort at t=1.55 µs;
`out/results.xml` contains only the `reset_idle_contract` failure testcase.
No log line or results entry exists for any other gate-level case.

## Naming note (mapping to the plan's T-matrix)

The task framing labels the five non-run acceptance cases T2 `framed_crc_reject`,
T3 `load_arm_run_tx`, T4 `stop_returns_ready`, T5 `limit_expiry_fault`,
T6 `reinit_after_reset`. The run record instead groups them as
`T2_T3_T4_remaining_gls` (NOT-RUN) plus `T6_family_gls` (NOT-RUN), and the
approved plan's T-matrix (`evidence/tracking/g605-d07v2-gls-plan-2026-12-12/plan.md`,
sha256 `393c3f7d...`) is broader than the 6-case tb: T1 reset (5 checks), T2 load
(4), T3 run (15 baseline cases + RUNNING/ALERT discipline + STOP + SDF subset +
optional watchdog), T4 pin (4), T5 equivalence/annotation dispositions, T6 family
(T6.1–T6.4). NONE of that broader matrix was executed at gate level; only the
6-case acceptance tb was attempted, and it stopped after case 1. This directory
follows the record's grouping above and lists both namings so no reader infers
a T-matrix pass.

## Also NOT RUN / NOT CLAIMED

- SDF-annotated simulation of any corner (toolchain lacks SDF support —
  see `05-model-limitations.md`).
- Any gate-level CASE-3 (Gap-2 collision) verdict: no such verdict exists from
  this run (see `09-decision-context.md`).
