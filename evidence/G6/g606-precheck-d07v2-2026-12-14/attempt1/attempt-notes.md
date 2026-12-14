# Attempt 1 — FAILED (blocked before any check) — 2026-12-14

Command: `bash attempt1/run-attempt1.sh` (see script; logs: attempt1/precheck.log).

Result: **FAIL / blocked**, exit code 1, NO results.xml produced. The run crashed in
`yaml.safe_load(open(info.yaml))` (precheck.py line 448) with:

    yaml.scanner.ScannerError: mapping values are not allowed here
      in ".../attempt1/submission/info.yaml", line 2, column 25

Diagnosis: the project `info.yaml` (sha256 `b836b13e...`, the frozen pinned flow file,
byte-identical copy of `/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/info.yaml`)
contains unquoted `": "` sequences in the `project.title` (line 2) and `project.description`
(line 5) values, which is invalid strict YAML for PyYAML (used by the official Tiny-Tapeout
precheck). No GDS/pin/boundary/DRC check was reached.

Finding: this is a real REQ-001 submission-readiness defect — the submission `info.yaml`
would fail the official precheck's YAML load before any layout check. LibreLane itself
tolerated this file during `phys-d07v2-01` (tool behavior difference; not re-investigated).

Follow-up: attempt2 re-runs with a minimally quoted copy of the same info.yaml (only the
two inert text values quoted; original untouched; all other inputs byte-identical).
