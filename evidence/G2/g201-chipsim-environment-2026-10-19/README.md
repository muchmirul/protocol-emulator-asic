# Native ChipSim digital environment experiment

Owner-requested local/private tool implementation, not G2 acceptance.

ChipSim `/home/dev/chipsim` now generates actual HDL external stimulus from an
inline SystemVerilog project `environment`. The testbench explicitly wires
`disturbed` into a consumer and retains `nominal` for comparison. Supported:
fixed causal delay, signed delay trim, seeded bounded integer jitter, and
half-open XOR glitches. No arbitrary internal live-net wrapping, analog noise,
metastability, clock drift, PVT/measured profile or automatic calibration.

## Actual runs

Same 20 MHz consumer, target150 ns; level check151 ns; sample175 ns:

| case | source rise | actual arrival | target check | sampled175 |
|---|---:|---:|---:|---:|
| baseline |150|150|1|1|
| delay80 |150|230|0|0|
| manually compensated80 |70|150|1|1|
| jitter65+/-15,seed12345 |85|160 (+10)|0|1|
| glitch165..185 |150|150|1|0|

Strict missed-target variant fails honestly at151 ns with partial traces,
source/profile/report/diagnostics retained. Reported fall330 ns in delay runs
is beyond simulation end276 ns, not executed evidence.

Known command at70 is a declared fixture choice, not a compensation compiler or
prediction of an unknown input. One level observation is not a transition-time,
setup/hold or protocol timing proof. Native HDL races remain for coincident
clock/data, including time-zero initialization. G1/ASIC sources are unchanged.

## Evidence and reproduction

Guide: `/home/dev/chipsim/docs/HDL_ENVIRONMENT.md`.
Six manifests/testbench: `/home/dev/chipsim/examples/hdl/environment/`.
Results/report/source/observer recordings and playback sessions are retained at
/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/chipsim-environment/runs-verified and /home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/chipsim-environment/*.session.json.
Run into a NEW folder:

```
chipsim hdl run /home/dev/chipsim/examples/hdl/environment/compensated.project.json --out /tmp/new-environment-run
chipsim --hdl-debug /tmp/new-environment-run/debug.json
```

Generator/backend focused tests exercise actual changed DUT capture and source
mapping, strict schemas/limits, seeded draws, XOR/base interactions, preserved
failure artifacts and no-overwrite. Full default, stock/observer HDL+PTY,
terminal, offline install, licensing inventory and verification runs are recorded
separately. Tool-gated default skips are not passes. Inventory success is not
publication clearance. One added invalid waveform test expected a later error;
existing early .vcd validation was correct, and the bad test was removed; failed
and corrected logs retained.

G2.01 stays In progress, acceptance/output unchanged. Common candidate evaluator,
memory visual approval, fresh A/B/C and official-flow physical evidence remain
open. No commit, public push or release was performed for this feature.
