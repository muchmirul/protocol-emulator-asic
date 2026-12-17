# C128 benchmark harness

Implements [`benchmark.md`](../benchmark.md) for `tt_um_g3_c128_256` (D07-v2) and evaluates the result
against the Jane Street ASIC competition judging criteria (re-confirmed 2026-12-17 from the official
competition pages). ChipSim-side infrastructure is described by `bridge.md` (owner-implemented,
chipsim 1.0.1-bridge); this harness consumes it.

## Layout

- `cases.json` - case registry: criterion mapping (J1-J7), evidence level, MCP route,
  status (`runnable` / `blocked` / `archived` / `na`), authorization text, expected digests.
- `run_benchmarks.py` - the runner. Subcommands below.
- `../evidence/benchmark-<date>/results.json` - machine-readable results (merged across runs).
- `../evidence/benchmark-<date>/REPORT.md` - evaluation report (Jane Street scorecard).

## Usage

```
python3 benchmark/run_benchmarks.py list        # every case: status, route, authorization
python3 benchmark/run_benchmarks.py static      # S1-S4: hash pins, netlist digest, image budget, acceptance set
python3 benchmark/run_benchmarks.py evidence    # E1-E3: bridge-verified archived evidence (read-only)
python3 benchmark/run_benchmarks.py evaluate    # write REPORT.md from results.json
python3 benchmark/run_benchmarks.py run ID      # one case; blocked cases print the exact authorization
```

## Transport

All ChipSim calls go through the managed workbench interface:
`chipsim workbench <tool> --project <project_root> --input <json>` (CLI), which exposes the same tool
inventory as the chipsim MCP connection (`chipsim_<tool>`). No raw simulator invocations, no manual
conversions. Binding IDs are parsed at runtime from the ChipSim bridge qualification record.

## Authorization model

Simulation cases (R1, P1, P2, G1, G2, G3) are **defined but blocked**. Each carries the exact
authorization it needs. The harness refuses to run them and prints the requirement. Static and
evidence checks are read-only and authorization-free by design.

## Status vocabulary

- `PASS` / `FAIL` - a check executed in this run.
- `ARCHIVED` - historical result cited from repo evidence, not re-executed.
- `BLOCKED` - defined, requires the stated authorization.
- `N/A` - not applicable (e.g. no silicon exists).

## Relation to benchmark.md and bridge.md

`benchmark.md` defines what must be proven and to what standard; this harness makes those definitions
executable and pre-registered. `bridge.md` (ChipSim) routes every operation through digest-bound,
managed evidence; the `evidence` subcommand verifies archived verdicts, GDS and precheck results
byte-for-byte through it. Together they make the scorecard reproducible: any evaluator can re-run the
commands above and obtain the same verdicts from the same digests.
