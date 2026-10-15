# G0.04 — local syntax, lint and smoke checks

From the repository root, run:

```sh
scripts/check.sh
```

This uses `scripts/run-tool.sh` and the existing project environment. It creates
one new `evidence/G0/g004-check-<UTC timestamp>/` directory per invocation.
An explicit **new** directory can be selected with `--out PATH`. Existing output
directories are rejected to prevent stale results or overwritten evidence.
Nothing is pushed. No dependency installation, image pull or physical build runs.

## What must pass

1. Resolve and hash the declared cocotb inputs into an isolated project snapshot.
2. Icarus 12.0 syntax/elaboration: `-g2012 -Wall -t null` on the RTL wrapper.
3. Verilator 5.046 lint in the already installed, pinned LibreLane container:
   `--lint-only --Wall -Wno-DECLFILENAME`. Other warnings remain fatal.
   The sole waiver covers Tiny Tapeout's `project.v` filename differing from
   `tt_um_muchmirul_js_challenge`. The container has a read-only source mount,
   `--network none` and `--pull never`. No generated C++ build is requested.
4. Real installed ChipSim cocotb adapter runs target `simulation` with
   `--no-reuse --wait --timeout-ms 30000`. Its job must be terminal, completed
   and `ready: true`; the command and required-check command must exit zero.
5. A fresh xUnit XML must contain testcases, no failures/errors and no skips.
   Export and verify the ChipSim evidence bundle. Missing evidence is failure.

Job acceptance is not test success. A 30-second wait deadline is not a pass and
can leave a job running; the wrapper reports failure and retains its identity.
Use `chipsim job status JOB_ID --project OUTPUT/project` to inspect it, or
`chipsim job cancel JOB_ID --project OUTPUT/project` to stop it explicitly.
No polling or acceptance-only success shortcut is used.

The command assumes the current G0.03 wrapper and named `regression` cocotb task;
it is intentionally not a general-purpose RTL build system. No manifest changes
were needed. The 30-second wait is a local smoke-check choice, not a design
constant. No RTL/constants/PDK/pins/allocation changes were made.

## Recorded real runs — 2026-10-15

| Check | Positive | Isolated +2 mutant |
| --- | --- | --- |
| Command exit | **0** | **1** (required deliberate failure) |
| Icarus syntax / Verilator lint | pass / pass | pass / pass |
| Native cocotb make exit | 0 | 2 |
| ChipSim terminal state / readiness | completed / true | failed / false |
| XML | 2 passed, 0 failures/errors/skips | 2 failed, 0 skips |
| Whole local check time | 3.15 s | 3.17 s |

Commands actually run:

```sh
scripts/check.sh --out evidence/G0/g004-positive-2026-10-15
scripts/check.sh --source-root evidence/G0/g004-mutant-source-2026-10-15 --out evidence/G0/g004-negative-2026-10-15
```

For a repeat, use new `--out` directories. The retained mutant is a copied input
project with only `count <= count + 8'd1;` changed to `count <= count + 8'd2;`.
Normal RTL was never edited. Tests, testbench, Makefile, manifest and lock are
byte-identical between runs. Both mutant assertions say:
`after rising edge: expected output 1, got 2`. This is real test detection,
not a missing tool or compile failure. `g004-mutation-check.json` records the
cross-run hash comparison and exit statuses.

Each positive/negative directory retains:

- `summary.json`: exact argument arrays, per-command statuses, input/check/tool
  hashes, resolved paths/environment, timing, terminal job/run IDs and verdict.
- `check-command.log`, `check-exit-code.txt`, `syntax.log`, `lint.log`,
  `smoke.log`, `tool.log`, `execution.json`, `results.xml`, `tb.vcd`.
- `chipsim-doctor.log`, version logs and `container-image.log`: actual probes.
- `bundle/`: verified content-addressed run, native artifacts, checks and inputs.
  This includes the waveform even though Git ignores `*.vcd` and `.chipsim/`.
  Keep this export; the hidden live workspace is not required for archival review.
- `project/`: readable source snapshot and local retained ChipSim workspace.

Additional provenance: `g004-native-tool-provenance.json` records the actual
Icarus executables/plugins behind the installed wrapper scripts and their hashes.
`g004-script-validation.log` records shell/Python syntax checks. Existing pinned
requirements and image digest were reused without installation or changes.

## Scope and review

Evidence assessment: G0.04 local automation acceptance is satisfied for labelled
self-review under D07. This alone does not approve the G0 gate. Tests cover the counter teaching
fixture only, not protocol behavior, independent project verification, physical
signoff or silicon. The preferred combined ChipSim RTL/source and waveform
review remains documented in [G0.03](g003-smoke-test.md); these cocotb waveforms
alone are replay, not source-event debug evidence.

## Review follow-up — 2026-10-15

The read-only evidence audit found one small fail-closed gap: an absent terminal
job run ID could skip evidence export/verification. The wrapper now fails in that
case and otherwise always exports/verifies. No RTL/test/tool/physical inputs changed.
Real positive/isolated +2 runs were repeated with the reviewed script:
`g004-reviewed-positive-2026-10-15` exit0,2/2 pass; reviewed-negative exit1,
2/2 real expected1/got2 assertions. Both exported bundles verified again.
Earlier records preserve the original script hashes; reviewed records contain
new hashes. D07 permits explicitly labelled self-review; independent human
certification is not claimed or required to complete this scoped local check.
