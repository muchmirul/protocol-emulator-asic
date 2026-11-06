# A32 v0 offline assembler result

Date: 2026-11-04. **Static encoder only; no native-DUT or G2 acceptance claim.**

## Deliverables and identities

Only these three new repository files were created by this worker:

| Repository path | SHA-256 |
|---|---|
|`examples/g2-connected-model/candidate-a/assemble.py`|`8eda83f2fa538a10907c2c7dbd8a76ab84eb5fce9e6d9d8c5a0172be8732a56e`|
|`examples/g2-connected-model/candidate-a/test_assemble.py`|`a6ad43efa18e7d2dbc978fe726e2bc122f5c70947e09db194107e3fe87a19c3a`|
|`examples/g2-connected-model/candidate-a/ASSEMBLER.md`|`83c67ac07e2a19644b3dedd1bbca6910c3c33673bf972c5a17bdf6f5e5b69df0`|

No existing repository file was edited. The directory did not exist on entry.
The CLI requires `SOURCE --capacity 128|256 --output-prefix PATH` (parent clarified
option typography; no `--capacity128` aliases). `assemble(document, capacity)`
returns `(bytes, metadata)`; invalid source raises `ValueError`. CLI rejects
invalid source or existing output with exit2. API/source schema and return fields
are documented in ASSEMBLER.md.

## Exact encoding/check scope

Derived only from AC §2 (`candidate-ac-control-formats.md`, SHA-256
`016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`), read with AC §1 and
`bounded-definitions-review.md`. Source is exactly `{"rows":[...]}`. All24
legal OPs, exact named operand bits, explicit NEXT, optional boolean STAMP and
optional unique string labels are implemented. Unused ARG bits are constructed
zero. Unknown/raw/reserved fields and missing required fields reject; operand
booleans reject as integers. Reserved OP/source/condition/mode/reason values,
active mode0, CMASK bits outside mask, empty TCLEAR, timer/WCFG STAMP and all
per-field bounds reject. Label resolution applies only explicit NEXT/target.

Every NEXT and LOOP/BRANCH target is checked against committed row count,
including terminals and potentially untaken branches/loops. Nonempty images have
at most32rows/128B or64rows/256B, no filler/padding/fallthrough/wrap. The CLI
produces little-endian `.bin`, byte `.hex`, review-only word `.rows.hex`, `.lst`
and `.meta.json`; all outputs are exclusive-create and existing outputs are
preflighted before any write. Listing/metadata bind exact raw source SHA/size,
image identity/size and encoded rows.

## Frozen test evidence

Private evidence root: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/a-assembler`.
`run-01/manifest-before-tests.json` binds implementation, tests, documentation,
CLI input fixtures and authority inputs **before the first test command**.
Tests ran the frozen snapshot, not unbound current sources. `repo-vs-frozen.json`
confirms the new repository files match the executed snapshot. Exact commands,
exit codes, durations and complete logs are adjacent, never overwritten.

| Evidence prefix | Command purpose | Actual result |
|---|---|---|
|`run-01/01-unittest`|Project `.venv/bin/python -B -m unittest discover` on frozen sources|exit0; **16 methods pass**|
|`run-01/02-cli-valid`|Project interpreter invokes frozen CLI, explicit128B variant|exit0;2rows/8B; image words182000a6,a8200001|
|`run-01/03-cli-invalid-bool`|Native CLI with boolean NEXT|exit2; rejected integer type, no invalid outputs|
|`run-01/04-cli-no-overwrite`|Repeat valid command onto existing output prefix|exit2; refusal; original outputs retained|
|`run-01/05-diff-check`|`git diff --check`|exit0 (does not cover untracked files)|

Unittest checks independently calculated full words for all24OPs and independent
NEXT/STAMP/LOOP/BRANCH/little-endian examples. It checks field type/range/missing
operand failures, legal boundary operands, all condition/source/reason codes,
STAMP restrictions, exact field allowlists, both full image capacities and
capacity overflow, terminal/untaken target range, labels/no mutation, raw CLI
source identity/artifacts, invalid/duplicate JSON and per-output overwrite refusal.
These are semantic encoder checks, not magic-string source checks or DUT tests.
Expected native CLI rejection logs are preserved, not counted as extra passing
hardware runs. No unexpected run failure occurred.

`run-01/inputs-after-tests.json` confirms frozen inputs stayed byte-identical.
`run-01/outputs-after-tests.json` hashes all five retained valid outputs.
`protected-after.json` compares the parent's before-work manifest: **all13
protected files match**. Read authority/format/review inputs also match their
initial identities. Pre-existing dirty/untracked work and all historical failures
remain untouched; no archive, B source or historical evidence was modified.

## Assumptions, exclusions and unresolved work

- Current supplied Notion snapshots authorize continued separate A/B/C execution
  work under owner option2, not an ISA, architecture winner or G2.01 closure.
  This assembler supplies only static program encoding support.
- Exact opcode field names use AC §2. Operand bits are integers0/1; STAMP alone is
  boolean. Required capacity has no default. Label strings have no implicit
  numeric parsing. These source-syntax choices are documented, not hardware
  changes. **No approved numerical constant or format field was changed.**
- No protocol metadata/ROM/dispatch is inferred. Parent explicitly agreed that
  combined-I2C total≤16 belongs a separate workload/program checker; arbitrary
  LSET literals cannot identify that workload. No new metadata contract added.
- No instruction reorder, inserted wait, target rounding, filler or timing repair.
  Static encoding does not establish termination, timing/rate/tolerance, legal
  source lifetimes, pins/OD policy, TX/RX availability or armed-timer legality.
  Zero timer operands are encodable even if runtime arming must reject them.
- No fault-edge/clock semantics were decided. SystemVerilog remains authoritative
  for execution, pre-edge veto, old-state handoffs, STOP/watchdog, Now/E arithmetic
  and run-start behavior. Material runtime questions remain separately audited.
- **No native DUT, simulation, HDL compile, ChipSim, reset, physical, area/cost,
  loader/framing/CRC/COMMIT or G1 protocol verification was attempted.** No Notion
  edit, active ASIC/config change, dependency installation, archive reuse or push.
  Known A32 SPI timing conflict and full-workload fit remain unestablished; G2.01
  stays In progress. Unit checks are AI-authored, not human certification.
