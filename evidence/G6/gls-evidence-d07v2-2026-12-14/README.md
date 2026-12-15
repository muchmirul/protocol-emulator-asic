# Set E (GLS) evidence subset — D07-v2 gate-level simulation, attempt1 (2026-12-14)

Curated, tracked, hash-pinned evidence subset per decision
**D-20261214-g607-request-changes item 2 (U11)**
(`evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`).
Curated 2026-12-15. Source run: `runs/gls-d07v2-20261214/attempt1/` (gitignored
local dir; bulky originals stay there — see `07-local-only-pointers.md`).

**This subset preserves a NEGATIVE gate-level result honestly.** The only
gate-level verdicts are: T1 `reset_idle_contract` **FAIL** and the X-escape
monitor **auto-abort at t=1.55 µs**; all other gate-level cases were NOT RUN.
**No gate-level CASE-3 pass and no gate-level pass is claimed anywhere here** —
that criterion awaits explicit human disposition
(D-20261214-g607-request-changes item 3; see `09-decision-context.md`).

## Contents

| file | what it is |
|---|---|
| `01-verdicts/log-excerpts.md` | verbatim log excerpts (marked as excerpts) of the T1 FAIL + X-monitor abort; pointers to full logs |
| `01-verdicts/gls_accept-run.log` | FULL verbatim copy of the gate-level acceptance run log (1,904 B; the original is small enough to track) |
| `01-verdicts/verdicts.json` | byte-identical copy of the run's machine-readable verdicts |
| `01-verdicts/gls-results.xml` | copy of the run's JUnit-style results (single failure testcase) |
| `01-verdicts/input-manifest.json` | copy of the run's input hash manifest (netlist/SDF/cell-model pins) |
| `01-verdicts/report-attempt1.md` | copy of the worker's full attempt1 report |
| `01-verdicts/probe-run.log` | full gate-level reset/idle probe log (secondary evidence) |
| `02-not-run-cases.md` | explicit list of cases NOT RUN, per the run record, with naming note |
| `03-rtl-control/rtl-control-result.md` | RTL control 6/6 PASS result + hashes (re-verified 2026-12-15) |
| `03-rtl-control/rtl_accept-run.log`, `results.xml`, `manifest.json` | byte-identical copies of the RTL-control evidence |
| `04-harness/toolchain-versions.txt` | captured `iverilog -V` / `vvp -V` output (v12.0 stable), 2026-12-15 |
| `04-harness/sg13cmos5l_stdcell_func.v` | functional cell-model variant used (disclosed derivative of IHP PDK models; see `08-third-party-terms.md`) |
| `04-harness/sg13cmos5l_stdcell_func.diff` | full diff vs stock (581 lines) |
| `04-harness/tb_gls.sv`, `tb_gls.diff`, `xmon_gls.sv`, `tb_cell.sv` | harness tb (one disclosed edit), the edit itself, X-monitor, cell unit-test tb |
| `04-harness/gls-run.sh` | the run's runner script (reproducibility) |
| `04-harness/ff-cell-unit-test-rerun-20261215.txt` | FF unit-test PASS record — RE-RUN of the same compiled `cell.vvp`; the original `out/cell-run.log` cited by the report is MISSING from the run dir (recorded) |
| `04-harness/run-dir-file-inventory-20261215.txt` | sha256+size of ALL 57 files in the run dir |
| `05-model-limitations.md` | limitations stated plainly (no SDF, X-semantics artifact, 129 un-reset FFs, stock-FF/specify issue) |
| `06-netlist-sdf-identities.md` + `06-netlist-sdf-hashes-20261215.txt` | netlist + SDF paths, sizes, hashes — re-verified 2026-12-15, ALL MATCH the run-artifacts pin |
| `07-local-only-pointers.md` | pointers + sha256 + sizes for all bulky local-only data under `runs/` (no VCDs exist — recorded) |
| `08-third-party-terms.md` | IHP SG13CMOS5L PDK Apache-2.0 terms: license file path + hash, no long quotes |
| `09-decision-context.md` | G6.05 closure decisions + G6.07 posture + explicit non-claim statement |
| `MANIFEST.sha256` | sha256 over every file in this directory (dir-relative paths; excludes itself) |

## Verification

From this directory: `sha256sum -c MANIFEST.sha256` (GNU coreutils format).
Provenance of every copied file: `runs/gls-d07v2-20261214/attempt1/` (byte-identical,
verified at copy time 2026-12-15). Captured outputs (`*-20261215*`) were generated
during curation and are marked as such inside. Nothing under `runs/` or any frozen
evidence was modified; nothing committed or pushed by the curation step.

Known gaps recorded honestly: (1) original FF unit-test log `out/cell-run.log`
missing from the run dir (re-run substitute provided); (2) `input-manifest.json`
pins `harness:tb_gls.sv` at the PRISTINE source tb hash `a8ffa3cc...`; the
actually-run edited `tb_gls.sv` hashes `e7fa0d04...` (the disclosed xmon edit —
diff is exactly the 3 added lines in `tb_gls.diff`); (3) `gls_accept-run.log`
has no preamble (monitor prints only on X; first line t=550 ns); (4)
`runs/gls-d07v2-case3-20261214/` referenced by the work-log does not exist as of
2026-12-15 (noted in `09-decision-context.md`, out of scope).
