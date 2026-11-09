# G2.01 evaluation harness

Current checkpoint — November 9, 2026: **G2.01 complete within its agreed finite
scope; G2 remains Blocked/unpassed.** Use the
[current reusable package](validated-g201/README.md) and
[completion report](../../evidence/G2/g201-completion-2026-11-09/completion-report.md).
All three SystemVerilog candidates have bounded actual execution evidence.
Full mappings, feasibility, complete-chip integration and architecture selection
retain their later obligations. Entries below are historical checkpoints and
retain their original fixtures/results/qualifications.

## Current completion boundary — option 2 — 2026-11-03

The owner selected **option 2**: G2.01 stays open until A, B and C are executable
and tested. The B64-only closure proposal and pending-boundary language below are
historical. See the governing Notion decision linked by the evaluation plan.
The retained B64 evidence does not establish A/C execution. Audit A/C definitions,
then implement and check them separately under the shared rules; ask before
material semantic changes. G2.01 remains In progress; no winner, exact ISA,
physical qualification, reset implementation or G1 numeric change is approved.

## Execution progress checkpoint — 2026-11-04

The unchanged B64 model now has 25 focused loaded-image native cases, including
two real 2,000,000-tick watchdog cases. A/C encoders and isolated payload, pin and
scalar-decode components have passing bounded results, **not loaded A/C
execution**. Separate A/C consumers and the all-three acceptance review remain
unfinished; two runtime choices await the owner. No G1 constant changed.

Reports, provenance/coverage limits and retained failures:
[`g201-option2-execution-2026-11-04`](../../evidence/G2/g201-option2-execution-2026-11-04/README.md).
The historical witness and its invalid ChipSim capture remain unchanged.

## Current owner decision — 2026-11-03

The owner retained A sequential/B concurrent-I/O/C configurable timer-shifter
plus sequencer workstreams. See [evaluation plan](../../docs/g2-evaluation-plan.md)
and its governing Notion decision. Earlier pending-family language in retained
reports is historical. Exact experimental members and G2.01 completion on
this definitions-plus-B64-harness boundary remain unapproved. G2.01 is still
In progress; family retention does not claim A/C execution or select a winner.


This workspace is observation/evidence tooling for existing experimental HDL.
It is not a selected architecture, completed G2.01, or three implemented candidates.
Candidate families/count and bounded members still await owner disposition.
Full protocol mappings belong to G2.02–.04, critical implementation experiments
G2.05, and architecture comparison/review G2.06–.07.

SystemVerilog is the hardware behavior source. The observer only reads signals.
Python checks and summarizes observations; it never schedules candidate actions.
`trace-contract.json` defines native edge and asynchronous pin observations.
`common-assumptions.json` identifies approved required contracts separately from
the simplified fixture; `cost-b64.json` exposes present and missing total costs.
`bounded-definitions-review.md` reconciles historical experimental definitions
without approving their family identity, resources, or implementation.

## Minimal fixture

The 32-byte image in `programs/observer-witness.json` runs on unchanged B64.
It loads TX A6, performs exact-due shift+drive/GPIO at phase age30, waits on
actual resolved P2, and terminates. SHIFT_ONE gives4D while Driven uses old A6
endpoint1. Three external scenarios exercise success, input-high at expiry,
and public STOP coincident with the due action. A short inter-clock pulse,
external held-low/release and unused X/Z lanes test observation fidelity.
These are semantic/adapter checks, not UART/SPI/I2C compliance or full safety.

All numbers here are experimental fixture constants: nominal20MHz, 256-byte
variant, 32-byte image, due30, timeout80, TX1/RXcapacity1, 1ps settled edge sample,
10ns pulse and 1ps-before-expiry release. No G1 constant or active ASIC changes.
STOP/clear/start are the existing synchronous fixture API, not the approved
asynchronous reset/selection controller or framed host. Inputs are ideal already
observed wires and output delay is ideal in this fixture, not physical capability.

## Reproduce (repository root)

Use a new `BUILD` directory for every build. Freeze sources **before** compiling:

```sh
.venv/bin/python examples/g2-evaluation-harness/freeze_build.py BUILD
```

Then set `SNAP=BUILD/sources` and create `NEW=BUILD/happy`. Assemble/compile only
these snapshots, not later-edited repository sources. Save assembly output to
`BUILD/assemble.log`, compiler output to `BUILD/compile.log`, and simulation
output to `NEW/native.log`; preserve actual exit codes even for expected faults.

```sh
.venv/bin/python BUILD/sources/examples/g2-connected-model/candidate-b/assemble.py \
  BUILD/sources/examples/g2-evaluation-harness/programs/observer-witness.json \
  --capacity 256 --output-prefix BUILD/witness
scripts/run-tool.sh iverilog -g2012 -Wall -s b64_harness_tb -o BUILD/simulation.vvp \
  BUILD/sources/examples/g2-connected-model/g2_serial_slice.sv \
  BUILD/sources/examples/g2-connected-model/candidate-b/g2_b64.sv \
  BUILD/sources/examples/g2-evaluation-harness/b64_observer.sv \
  BUILD/sources/examples/g2-evaluation-harness/b64_harness_tb.sv
scripts/run-tool.sh vvp BUILD/simulation.vvp +image=BUILD/witness.hex +length=32 \
  +scenario=happy +trace=NEW/trace.jsonl +vcd=NEW/trace.vcd
```

Save the exit code, exact command records and native output. `make_manifest.py`
binds source/image/contract/checker/native artifact hashes (expects `native.log`
and `command-records.json` in NEW; `compile.log`, `assemble.log` and
`simulation.vvp` in BUILD). Then run the checker; it must not create missing
native evidence or label absent support zero.

```sh
.venv/bin/python examples/g2-evaluation-harness/make_manifest.py NEW \
  --build-dir BUILD --scenario happy --image BUILD/witness.hex --native-exit-code 0
.venv/bin/python examples/g2-evaluation-harness/check_trace.py \
  NEW/manifest.json NEW/trace.jsonl --output NEW/checks.json
.venv/bin/python -m unittest discover -s examples/g2-evaluation-harness \
  -p test_check_trace.py -v
```

Use `timeout` and `stop` in separate directories. Exit0 is not blanket acceptance;
read evidence scope and missing coverage. Native VCD and JSONL provide different
views: edge records pair old controls with settled new state; asynchronous pin
callbacks preserve emitted observations, not simulator delta/source-statement
causality. Original sources, histories and failed runs must remain intact.
ChipSim is used for combined source/RTL/wave review, with partial capture and
unsupported signals disclosed. No connected-v1 import of unsupported memory,
resolved buses or uninitialized state is implied.

`source-identity.json` is written before native commands. `make_manifest.py`
uses these frozen source paths and hashes, not mutable current repository HDL.
The checker verifies each source snapshot and matching role/hash artifact.
It also requires the fixed139-edge observation window and the ACT/terminal
output-intent callbacks; deleting the post-terminal tail or pin callback must fail.
The timeout scenario establishes old input high at expiry; its stability guard
has not yet succeeded, so it is **not** a successful-WAIT versus expiry tie test.
A real success/expiry tie remains untested by this fixture.
