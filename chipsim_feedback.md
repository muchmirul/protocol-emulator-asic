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
