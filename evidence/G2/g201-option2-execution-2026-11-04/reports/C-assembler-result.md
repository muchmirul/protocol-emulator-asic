# C128 v0 assembler result — 2026-11-04

## Scope and authority

Added only these three repository files; no existing repository file was edited:

| Path | SHA-256 |
|---|---|
| `examples/g2-connected-model/candidate-c/assemble.py` | `2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e` |
| `examples/g2-connected-model/candidate-c/test_assemble.py` | `bfefc3dd381ef55822fc545a950c784a810363c20d953d6513f12b9ab1cd3fa2` |
| `examples/g2-connected-model/candidate-c/ASSEMBLER.md` | `e5caf894596d4a94ad001ec548869882d4bb27fc1b28a5b9dc2ecb00cca904f7` |

Read `AGENTS.md`, G1 approval/workflow separation, fresh owner-theses and G2.01
authority snapshots, the C branch before snapshot, exact A/C format, and bounded
definitions review. Exact format SHA-256:
`016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`.
The current owner option2 decision supersedes historical pending wording:
G2.01 stays open until A/B/C are executable and tested; no winner is selected.

The new files encode experimental C128 v0, standalone from A and B. Python is
assembly support only. No hardware behavior model, scheduler, protocol ROM,
inserted wait, reordered action, inferred fallthrough or timing compensation.
No fault-edge/clock/phase-runtime ambiguity was decided by assembly.
No approved constants changed; no archive read/reuse, Notion operation, active
ASIC/config/reset edit, ChipSim/native-DUT/physical run, dependency install,
commit, push or release occurred.

## Implemented boundary

`assemble(document, capacity) -> (bytes, metadata)` accepts exactly `{"rows": [...]}`.
Every row has explicit kind/NEXT/ALT plus all kind operands; optional unique label.
All unused/reserved bits are structural zero; no raw ARG/padding/embedded target
fields. LOOP/BRANCH have only ALT as taken target. All targets, including unused
and terminal ones, are inside committed row count. BYTE requires ALT=NEXT.
128B permits1..8 rows;256B1..16, never implicit fill rows.

All SCALAR opcodes, two48bit PHASE settings, and exact BYTE bits are implemented.
Field allowlists reject unknown/missing operands, bool-as-int, out-of-range and
reserved values. Static checks include mask/value consistency, reserved route
modes, stamp restrictions, reasons/counts, enabled phase offsets<duration,
gate/origin, disabled-sample mode, BYTE unused-zero/required-load constraints.
All source values are explicit: disabled255 offsets and unused0 fields are never
behavioral defaults. Dynamic route conflicts, source availability and state,
limits/Now/E, phase expiry and fault priority are deliberately not simulated.
Workload-specific I2C combined-length checks remain outside this generic encoder.

CLI: `SOURCE --capacity 128|256 --output-prefix PATH` (value-style capacity,
no concatenated flag aliases). Produces little-endian `.bin`, byte-addressed
`.hex`,128bit `.rows.hex`, `.lst`, `.meta.json`. Metadata binds exact source-file
hash, canonical API source hash, image hash, rows and size. Existing destinations
are refused before creation; exclusive writes also prevent race overwrites.
An I/O failure can retain partial new outputs, as documented.

## Frozen execution evidence

Evidence directory: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/C-assembler-evidence`.
Every test/CLI command had inputs hashed/frozen before launch. Commands, full
outputs and exit results are separate files; earlier failures were not overwritten.
Project runs used the repository `.venv/bin/python` via bash and disabled bytecode.

- `unittest-01-20261104T023548446983Z`: unittest exit1;8/9 methods passed. One independently written
  expected BRANCH word accidentally had34 hex digits/17bytes. Corrected that
  expected literal to32digits/16bytes using exact edit; production encoder unchanged.
  Original source snapshot and failure are retained.
- `unittest-02-20261104T023643570007Z`: unittest exit0; **9/9 methods passed**. Checks all three kinds,
  independent complete128bit representative words/little-endian packing, every
  SCALAR op/operand position, structural padding, explicit header/ALT/labels,
  both image capacities and target limits, schemas/types/ranges/reserved fields,
  phase/BYTE/constant constraints, CLI output/hash and non-overwrite behavior.
- `cli-01`: standalone frozen CLI exit0,3 rows/48B, all5 output files. Image SHA-256
  `8698d5fe2c4751de8f9ebff4c3f793d68f565c1dd2139eab2ae3f51f81c3569f`.
- `cli-overwrite-refusal-01`: same frozen CLI command exits1 as expected; all5
  output hashes unchanged. Refusal log is retained.
- Current three repository files exactly match final frozen passing inputs.
- `execution-summary.json` provides paths/hashes/results. Exact commands appear
  in each run's `command.txt`; exits/durations in `result.json`, output in `output.log`.

## Preservation and limits

All13 supplied protected-file hashes match before-work identities. Additionally,
1967 preexisting G0/G1/G2 evidence and candidate-B file identities were
hashed before execution and still match (`preserved-before.json` and
`preservation-after.json`). Existing dirty work was preserved. Static new-file
trailing-whitespace check found zero lines. Only the three permitted new repository
files and private evidence files were written by this worker.

These are **offline assembler checks only, no native-DUT claims**. No protocol
waveform, runnable timing schedule, RX/TX completeness, safety, host loading,
SystemVerilog correspondence, all-workload image fit, physical timing/area/reset
qualification or G2.01 acceptance is established. Runtime semantics remain with
separately reviewed authoritative SystemVerilog and independent hardware tests.
AI-assisted review is not human certification.

## Independent read-only review

Read-only independent review completed: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/C-assembler-evidence/independent-review.md`.
SHA-256 `196046e2a63e304d4b81362ff7191988d91ec2eae590abff6ff43fbc56eda67d`.
No blocking encoding defect found. Review confirms exact C128/scalar fields,
allowlists/structural zeros, explicit ALT, finite images, packing and CLI against
the cited format. No tests/DUT commands or runtime-semantics decisions were made
by the reviewer. Nonblocking coverage gaps: canonical_source_sha256 is generated
but not separately asserted; symlink/dangling-symlink overwrite refusal is
implemented but lacks a regression case. These limits are retained, not claimed
covered by the9 passing methods.
