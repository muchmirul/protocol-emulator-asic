## How it works

js-challenge currently contains the G0.03 8-bit counter smoke-test fixture,
not a protocol emulator. On each rising clock edge, active-low rst_n resets
count to zero; otherwise count increments modulo 256. uo_out exposes count.
Reset is synchronous; no initial value is guaranteed before a sampled reset.
Bidirectional output data/enables are zero. ui_in, uio_in and ena are unused.

## How to test

Use ChipSim's simulation target as described in [G0.03](g003-smoke-test.md).
Tests cover reset/hold/restart, counting, wraparound and unused output enables.
Run `scripts/run-tool.sh make -C test` for the standalone template test path.
info.yaml records a 100 kHz fixture clock, not measured silicon timing.

## External hardware

No board or silicon measurement is part of this result. The current counter
passed the official CMOS5L6x4 hardening flow and9/9pinned prechecks; see the
[G0 completion report](g0-completion-report.md) for exact inputs, hashes and limits.
Earlier adder reports remain historical only.
Loading, reprogrammability, electrical behavior and full reset recovery are
outside this fixture's scope.
