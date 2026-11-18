# ChipSim MCP feedback

Issues, limitations and workarounds observed while using the chipsim MCP server,
append-only. Each entry is dated; superseded claims are corrected in place with a
new dated note, never rewritten.

## 2026-11-17 — Server available at G4.04 closure start

- `rlm.mcp.list_tools("chipsim")` returns 25 tools (project, candidates, validate,
  plan, job_start/status/logs/cancel/retry, artifacts, evidence, checks, compare,
  differences, export, hardware, trace, source, snapshot).
- No tool errors observed at discovery. Functional behavior (job durations,
  sampling limits, waveform limits) will be recorded here when jobs run.
- Known from earlier sessions (carried, not re-verified yet): debug mode is
  waveform-only, 512-signal cap, sample limits; adapter results are corroboration,
  not physical validation.

## 2026-11-18 — chipsim 0.3.0 (updated 2026-11-16): C128 G4.05 cross-check observations

Setup: project `/home/dev/chipsim-projects/g405-c128-crosscheck` (C128 DUT 5 files +
g303_nibble_host + G4.03 s5-i2c-rs generated TB with embedded image),
`chipsim-design` with `targets.simulation` -> `simulate` (hdl adapter,
sim.project.json), `chipsim.lock.json` required. CLI: `chipsim workbench TOOL --project DIR --input JSON`.

- **Result (positive):** validate/plan/job_start/job_status/job_logs all worked.
  The managed simulation RAN the full C128 + host-stack TB and the native log in
  `job_logs` reproduces the G4.03 s5 terminal exactly: `WAITEND ... ticks=3499 tx=2 rx=0 reason=01`
  (independent confirmation using chipsim's bundled Icarus 12.0 at
  `~/.local/share/chipsim-debug-tools/iverilog/`).
- **Issue 1 (job state misleading):** after `$finish` the hdl-debug capture stage
  fails with `HDL debug: process event lacks an elaborated process.` and the job is
  reported `state: failed` although the simulation completed and the full stdout
  (all FRAME/BUDGET/PIN/WAITEND lines) is present in `job_logs`. Workaround: treat
  job_logs as the result source; check for `$finish` + terminal lines before
  trusting the state. (Repro: any design with TB initial/always blocks that the
  debug elaborator does not map — could not isolate the exact trigger in this window.)
- **Issue 2 (no write sandbox — important):** the managed job executes the TB in
  place; the generated TB's absolute `$dumpfile` path wrote `trace.vcd` into the
  *repo evidence directory* (`evidence/G4/g403-i2c-2026-11-17/out/s5-i2c-rs/`),
  outside the chipsim project. The G4.05 instrumented re-runs (local iverilog) had
  the same effect for 15 scenario VCDs across G4.01/G4.02/G4.03. All were
  regenerated with the WP runners (PASS) and documented per-WP (see
  `vcd-regeneration-2026-11-18.sha256` addenda). Recommendation: keep VCD paths
  relative/inside the project dir for chipsim-managed runs.
- **CLI notes:** `job_status` arg is `{"job": id, "waitMs": <=10000}` (not `id`,
  max wait 10 s); design needs a `targets` object (`"targets must be an object"`
  otherwise) and a `chipsim.lock.json`; `--project DIRECTORY` is mandatory (cwd
  not honored). 25 MCP tools unchanged in name/schema vs 2026-11-17.
- Toolchain note: chipsim 0.3.0 probes/uses its own iverilog under
  `chipsim-debug-tools` (new path vs the stock `chipsim-hdl-tools` wrappers);
  version 12.0 (stable) matches the local stock build.
