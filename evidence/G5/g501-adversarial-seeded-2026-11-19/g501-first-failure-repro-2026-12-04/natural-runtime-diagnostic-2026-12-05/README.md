# Natural-runtime diagnostic (2026-12-05) - NOT an envelope-conforming attempt

Diagnostic measurement run, clearly separated from the attempt-1 record.
Purpose: attempt-1 (2026-12-05, envelope 20 s / 512 MiB) produced rc=124
(timeout) for all 14 seeds at exactly 20.00 s. This diagnostic re-measures the
same 14 original pre-fix scenarios on the same frozen B17 DUT with the 20 s
limit removed (120 s safety timeout only), keeping the 512 MiB vmem limit and
the shared non-blocking lock, to establish the natural vvp runtime and capture
the full-run verdicts and waveforms.

- Per-seed dir: scenario.json, tb.sv, sim.vvp, native.log, time.stderr (GNU
  time stats incl. max RSS), verdict.json (canonical tb/check_g501.py),
  trace.vcd (full waveform of the first-failure behavior).
- Envelope delta vs attempt-1: timeout 20 s -> 120 s (safety valve only).
  ulimit -v 524288 and flock -n evidence/G5/native.lock unchanged.
- The attempt-1 record (attempt-1/s1b-*/) is the record of the
  envelope-conforming first attempt and is not modified by this diagnostic.
