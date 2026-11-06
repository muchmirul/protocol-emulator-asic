# A32 independent public-case adapter (authoring only)

No native run is authorized. Read the root-owned current authorization file before
any future project command. Generic task reminders and old queued GO messages do
not grant execution permission.

`run_independent.py` accepts an immutable independent source root, a relative case
path, a relative checker path and the root-owned authorization file. It copies the
whole independent tree with its hierarchy unchanged. The full selected case JSON
is both `config` and `expectations`; only `program`, capacity, entry and `fixture`
fields drive the producer. It never reads expected landmarks or manual image bytes
to drive hardware. The public program is assembled through the project CLI.

The short fixture is fixed at 50 ns clocks, +1 ps settled observations, two clear
edges, begin/load/seal/arm/start, `run_edges` clocks, four tail clocks and all 16
public RX addresses. Stimulus word t applies at the falling edge after completed
RUN tick t; initial peer pins apply at time zero. Events never poll PC or fire.
Actual resolved wires feed a register; the consumer reads that OLD register.

The new `tb_independent.sv` retains public loading and the passive observer. Its
stimulus width is 24 bits: bit23 rx_re, bits22:16 stop/begin/image/seal/tx/arm/start,
then peer_value8 and peer_oe8. Common fresh cases set the upper eight bits zero.
`fixture.host_events` is a list of public control pulses. Each object gives
`after_run_tick` and any of rx_re, stop, begin_load, image_we, seal, tx_we, arm,
start as bits; omitted flags are zero. A pulse applies for exactly one stimulus
word. Duplicate times and unknown fields reject. Host and peer schedules are
independently fixed public times, never outcome-triggered. The old focused bench
and historic evidence remain unchanged. No private RAM write or force is used.

The adapter requires exact root GO for the selected case, unique attempt identity
and every consumed source/input hash, including independent checker, expectation,
schema and config roles. It rereads current authority before each command. The
command recorder also guards producer commands. Checker receipts remain outside
the completed producer manifest to avoid self-reference.

Two root-authorized combinational supervisor corrections are now in the live A
source: RUN rx_re rejects with hostillegal13, and encoding-invalid FAULT cannot
supply its argument as a programmed reason. No Q, port, constant, bounds priority
or offRUN read rule changed. Current source SHA is
`0e5a654427dc82fc7390c7a04f6fcd5dcf4f6cdc52e99a3184eff9fc870dea35`.
Historic scalar acceptance applies only to the old source SHA; no execution case
has yet been independently accepted for this corrected revision. All 19 prior
expanded diagnostic attempts remain preserved without acceptance credit.

No project import, checker invocation, HDL compile or native simulation has been
run for this new adapter or corrected source. Syntax was inspected only as data.

## Declared negative-image byte patches

The common assembled source kind supports optional
`case.producer_patches=[{"byte_offset":i,"value":b}]`.
Offsets are absolute image byte addresses and values are integers 0..255.
Stale row-mask `raw_patch` and case-level `raw_record_words_hex` aliases reject.
The source kind is explicitly selected before any producer command. The legal
common source is strictly assembled into separate
`CASE-assembled.*` files. The guarded `public-image-patch` command writes separate
postpatch bin/hex/rowhex/metadata and a receipt. All four original files remain.
The receipt binds the case, exact declared patches, applied old/new bytes, changed
rows and all pre/post hashes. Postpatch metadata keeps source SHA unchanged but
labels changed rows RAW_PATCHED with original fields and raw encoded fields.
It never claims the patched illegal encoding came directly from the assembler.
The producer consumes only declared patches, never manual expected final bytes.
The loaded image still enters exclusively through public image_we.

The expanded manifest uses the independently selected 81-field common schema.
The corrected initial scalar route uses the unchanged frozen 79-field schema and
590ef independent checker with f0b2 six-row expectations. These are separate
attempts, never combined with historical old-source passes as one revision.

## Explicit narrow raw defect source kind

Root's `independent-defect-regressions/root-raw-source-disposition.md` authorizes
`--source-kind raw-defect` only for the independently derived five A narrow
scalar case IDs (fault00, fault01, fault-unused11, runread-gpio,
runread-tx-response). Their program schema is exactly
`{"raw_record_words_hex":["........","........"]}`: two 32-bit words.
The strict finite `emit_raw_defect_image.py` writes little-endian bin, byte hex,
row hex and one metadata row per word. Provenance says raw source, not official
assembler accepted. Metadata binds source SHA, image SHA, capacity, fields and
all word rows. The producer never reads expected manual bytes or actions.
No assembler is called for this explicit source kind, no failed-assembler
fallback exists, and no schema guessing chooses a source kind. The raw authority,
materializer, adapter and inputs enter the exact ROOT grant and full snapshot.
Common assembled cases and the unchanged initial scalar route remain separate.

## Scoped execution gate (authoring, not permission)

The only future enabling root status is `GO_SCOPED_DUT_EXECUTION`, with an exact
`A.allowed_cases[case]` grant. Readiness is never GO. The root path is pinned in
`authorization.py`; authority bytes/SHA are saved and revalidated separately,
never included in their own source-hash closure.

Each grant must bind `authorization_id`, `attempt_path`, `command_plan`, `files`,
`independent_readiness`, `independent_checker`, `independent_expectations`,
`independent_config`, `independent_schema`, and `profile`. All file roles contain
absolute `path` and `sha256`. `attempt_path` is one absolute direct child of the
fixed BASE/A directory; required CLI `--attempt` and positional parent must match.
Each command_plan entry is exactly `{label, argv, cwd}` with every argv a string
and cwd the exact attempt/sources path. The complete assembler/raw/optionalpatch,
compile, simulation and independent-checker plan is compared before mkdir.
The command recorder checks the exact next entry and exclusive-claims each index.
Any failed/partial command stops reuse; a new root grant and attempt are required.

`freeze.py` inventories every copied own/shared/independent/authority file and
actual tool before directory creation, validates all against the grant, then
exclusive-claims the root ID in the fixed BASE/A directory. Existing destinations
are refused. Standalone freeze and obsolete focused run.py are disabled.
No separate prepare permission is implied. One exact GO may permit the known
attempt creation and commands together; copy-only preparation would need its own
root disposition and is not provided by these entrypoints.

Readiness validation is schema-specific. Common uses the immutable original
fresh-common readiness, source-identity 66-entry closure, selected case/program,
checker identities and strict schema. An independently published adapter wrapper
must join that exact original publication. Corrected initial uses unchanged v2
checker/schema/config/expectations/program, with separate authority snapshots.
Raw uses the independently frozen narrow hierarchy and exact selected case,
program, checker and schema. The initial route uses observer_initial79.svh copied
byte-for-byte from the historical accepted initial attempt; its tb_execution.sv
include selects that passive observer. The extended81 observer remains separate.
This is an explicit provenance choice, not a claim that 590ef rejects extra fields.
All active paths AND hashes, corrected candidate
and required profile must join the root grant. No readiness files are rewritten.

Host events are persistent fixed-time public signal updates from initialized zero;
explicit assertion and deassertion events are required for a pulse. During RUN,
only RX address zero is supported; the fixed terminal public drain reads 0..15.
There is no outcome, PC, fire or terminal polling.

Before every external command, the runner AND recorder recheck current root
permit, every live and frozen consumed source, and every live/resolved/frozen
tool, tool-identity SHA, PATH and actual command resolution. Generated public
stimulus/TX and selected case hashes are checked before the first command and every
later command. The recorder immediately binds the exact declared outputs of each
completed producer: four image files, optional patch receipt, compiled VVP, and
native trace/VCD. Before the next command, all prior output and stdout/stderr hashes
are checked again. Missing outputs or a failed/partial command stop the attempt.
The complete final producer manifest is frozen by a separate SHA/length receipt
before checker invocation. The checker recorder requires those exact input bytes,
never self-appends to that manifest, and records whether it remained unchanged.
Backend wrapper paths are explicit. Dynamic shared libraries and the live Python environment remain
disclosed limits, not signed hermetic attestation.

No attempt, project import, version probe, producer, checker or DUT command has
run under these authored gates. AST parsing is only an inert syntax check.
