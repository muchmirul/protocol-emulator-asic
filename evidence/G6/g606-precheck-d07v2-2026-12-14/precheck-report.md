# Official Tiny-Tapeout Precheck — D07-v2 final GDS (G6.06, Task 1)

Date: 2026-12-14 (UTC). Worker: session `01a26d68-7fec-7253-89af-6d6fb471d2b8` G6.06 documentation worker.
Status of this file: FINAL — attempt 1 COMPLETE (FAIL/blocked — finding preserved),
attempt 2 COMPLETE (PASS, all 10 checks; exit 0). Verdict filled below after attempt-2
completion (2026-12-14 ~21:06 UTC+8 / 13:06 UTC).

## 1. What was run and why

The G6 release card lists an official **Tiny-Tapeout precheck** as a REQ-001 submission
prerequisite. No precheck artifact existed anywhere for D07-v2 (verified by the coordinator;
the markdown manifest's earlier §5.3 called the in-run `Checker.*`/manufacturability set
"equivalent" — that framing overstated and is corrected in the manifest revision).

The official precheck tooling is the Tiny Tapeout `precheck.py` (chipsim support tree,
cache `0bb747d5…`), invoked the same way chipsim itself invokes it
(`chipsim/scripts/tinytapeout_precheck.py::run_precheck`): native `precheck.py` from the
pinned support tree + `klayout` CLI routed into the pinned LibreLane image
(`ghcr.io/librelane/librelane@sha256:d109140b…`, KLayout 0.30.9) via a docker shim;
verilog syntax check via `yowasp-yosys` from the pinned precheck venv.
Expected evidence artifact: `tt/precheck/reports/results.xml` (chipsim
`src/design/tinytapeout.js` precheck stage).

## 2. Inputs (read-only sources; byte-verified copies; full hashes in attempt*/input-manifest.json)

| input | source (read-only) | sha256 | note |
|---|---|---|---|
| final GDS | `…/g6-d07v2-20261213/c128/runs/phys-d07v2-01/final/gds/tt_um_g3_c128_256.gds` | `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36` | 40,411,592 B; NOT pinned by run-artifacts.json — assembly-time record |
| final LEF | `…/final/lef/tt_um_g3_c128_256.lef` | `04d2fec3f9f31d327e86f719fc3be4da0967670a51bf9fd915deef78ac2abd94` | 19,739 B; not pinned — assembly-time record |
| mapped netlist (as `<top>.v`) | `…/final/nl/tt_um_g3_c128_256.nl.v` | `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` | MATCHES run-artifacts.json pin |
| info.yaml | `…/g6-d07v2-20261213/c128/info.yaml` | `b836b13ee19c215d24ba6da8fc4e95096da4052d58a59a2b89a02c4b902869fc` | MATCHES frozen flow-file pin; **not strict YAML** (see attempt 1) |
| tech deck (templates) | `…/c128/tt/tech/` (21 files) | see input-manifest | tt_block_8x4_pgvdd.def `64b52f21…` = G4.07-frozen value |
| PDK | cache `0bb747d5…/pdk` (ihp-sg13cmos5l) | DRC deck `12b03e30…`, lyp `eca546db…` | read-only mount |
| precheck tool | cache `…/support/precheck` | per-file hashes in input-manifest.json | copied into attempt dirs (tool writes reports/ next to itself) |

The physical run tree was NOT modified. Submission-style layout used because the tool
requires it: `info.yaml` walk-up from the GDS dir + `<top>.gds`/`<top>.lef`/`<top>.v`
siblings (same layout chipsim's release archive uses).

## 3. Environment

- Ubuntu 24.04.4 LTS, kernel 7.0.0-44-generic; Docker 29.1.3.
- precheck venv: Python 3.12.3, gdstk 0.9.52, klayout (python) 0.30.13, PyYAML 6.0.1,
  yowasp-yosys 0.63.0.0.post1107 (wasmtime 42.0.0).
- klayout CLI: KLayout 0.30.9 inside the pinned LibreLane image (digest re-verified via
  `docker image inspect`: Id == `sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`).
- Full snapshot: `attempt*/environment.txt`; input+tool hashes: `attempt*/input-manifest.json`.

## 4. Command line (attempt 2; attempt 1 identical except info.yaml)

```
PDK=ihp-sg13cmos5l PDK_ROOT=<cache>/pdk \
PATH=<attempt2>/out/bin:<cache>/precheck-venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 \
cd <attempt2>/tt/precheck && <cache>/precheck-venv/bin/python precheck.py \
  --gds <attempt2>/submission/tt_um_g3_c128_256.gds --tech ihp-sg13cmos5l
```

Exact scripts: `attempt1/run-attempt1.sh`, `attempt2/run-attempt2.sh` (self-contained, re-runnable).
Checks selected for tech `ihp-sg13cmos5l` by precheck.py: pin-label-overlap DRC,
SG13CMOS5L full DRC (PDK deck), zero-area, KLayout checks (top name/forbidden layers/prBoundary),
pin check (vs tt_block_8x4_pgvdd.def + LEF), boundary check, layer check, cell-name check,
analog pin check (no-op: analog_pins=0), verilog syntax check (yowasp-yosys).

## 5. Attempt 1 — FAIL (blocked before any check) — FINDING

- Result: exit 1; crash in `yaml.safe_load(info.yaml)` at precheck.py:448; **no results.xml produced**.
- `yaml.scanner.ScannerError: mapping values are not allowed here … line 2, column 25`.
- Cause: the project `info.yaml` (the frozen, hash-pinned flow file `b836b13e…`) contains
  unquoted `": "` sequences in `project.title` (line 2) and `project.description` (line 5) —
  invalid strict YAML for PyYAML. LibreLane tolerated this file during `phys-d07v2-01`
  (tool behavior difference; not re-investigated).
- **Significance:** real REQ-001 submission-readiness defect — the submission `info.yaml`
  as it stands cannot pass the official precheck's YAML load. Fix = quote the two values
  (inner text preserved); because the file is hash-pinned, updating it is a flow change
  under the change rule (owner/coordinator decision). Logged as unresolved issue U9.
- Evidence: `attempt1/precheck.log` (full traceback), `attempt1/attempt-notes.md`.

## 6. Attempt 2 — minimal-fix re-run — RESULT

## 6. Attempt 2 — minimal-fix re-run — RESULT

- Result: **PASS — all 10 checks PASS, exit code 0** (`EXIT_CODE=0` in `attempt2/precheck.log`;
  final log line: `Precheck passed for .../submission/tt_um_g3_c128_256.gds!`).
- Artifacts: `attempt2/tt/precheck/reports/results.xml` + `results.md`, plus per-check DRC
  reports `drc_sg13cmos5l.xml`, `drc_pin_label_purposes_overlapping_drawing.xml`,
  `drc_zero_area.xml`.

| # | check | result | time (s) |
|---|---|---|---|
| 1 | KLayout pin label overlapping drawing | PASS | 2.37 |
| 2 | KLayout SG13CMOS5L DRC (full PDK deck) | PASS | 4982.02 (~83 min) |
| 3 | KLayout zero area | PASS | 4.35 |
| 4 | KLayout Checks (top name / forbidden layers / prBoundary) | PASS | 0.24 |
| 5 | Pin check (vs `tt_block_8x4_pgvdd.def` + LEF) | PASS | 0.48 |
| 6 | Boundary check | PASS | 0.47 |
| 7 | Layer check | PASS | 0.37 |
| 8 | Cell name check | PASS | 0.19 |
| 9 | Analog pin check (no-op: analog_pins=0) | PASS | 0.0 |
| 10 | Verilog syntax check (yowasp-yosys 0.63 frontend) | PASS | 5.43 |

- Full SG13CMOS5L DRC detail: 332 rule categories executed on `tt_um_g3_c128_256`;
  **0 violations** (`drc_sg13cmos5l.xml` `<items>` empty). Design area 1,225,257 um²,
  1724.16 x 710.64 um (log).
- Verilog syntax check: mapped netlist parsed clean by yowasp-yosys 0.63
  (`read_verilog -sv` frontend success).
- **info.yaml context (U9):** attempt 2 ran with the **minimally-quoted COPY** of the
  project `info.yaml` (`9bf43572...`; only the two inert text values `title`/`description`
  double-quoted, inner text byte-preserved — diff vs frozen original = 2 lines). The frozen
  original (`b836b13e...`) was **NOT modified**; the physical run tree stayed read-only.
  This run is therefore a **diagnostic of what a REQ-001 submission would do after adopting
  the U9 fix** — precheck.py reads only `top_module`/`tiles`/`analog_pins`/`uses_vapwr`/
  `pinout` from this file, all unchanged. All other inputs byte-identical to attempt 1
  (`attempt2/input-manifest.json`).

## 7. Overall verdict

## 7. Overall verdict

**Official Tiny-Tapeout precheck: PASS (attempt 2, all 10 checks, 0 DRC violations) —
with one open submission-readiness condition (U9).**

- Attempt 1: FAIL/blocked before any check — the frozen `info.yaml`
  (`b836b13e...`) is not strict YAML and crashes the official precheck's `yaml.safe_load`.
  Preserved as a finding (`attempt1/`, §5); it is a real REQ-001 submission defect.
- Attempt 2: PASS on the identical final GDS/LEF/netlist with only the two inert text
  values quoted (U9 fix candidate applied to a copy). Evidence: `attempt2/` (§6).
- Condition: adopting the fixed `info.yaml` for an actual REQ-001 submission is a
  **flow change** to a hash-pinned file — an owner-delegated decision (unresolved issue
  U9). Until that decision, the submission-blocking defect remains open even though the
  layout itself passes every precheck.
- No check failed; nothing is hidden. The FAIL of attempt 1 and the PASS of attempt 2 are
  both recorded with full evidence.
