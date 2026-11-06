# A32 v0 offline assembler

This is an encoder for the **experimental A32 member of the A sequential branch**,
not an adopted ISA, behavior model or candidate selection. G2.01 remains open
until A/B/C executable models and independent tests satisfy its acceptance.
SystemVerilog is the hardware-behavior authority. This Python tool does not
simulate clocks, faults, pin policy, memory responses or instructions.

Encoding source: `evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`
(**AC**, §2, read with §1), SHA-256
`016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`.
`examples/g2-evaluation-harness/bounded-definitions-review.md` explains scope and
the analytical 7-tick A action gap; this assembler does not establish that timing.
Current owner authority is the parent-supplied 2026-11-04 Notion snapshots in the
private `g201-option2-20261104T021537384989Z` evidence directory. Those decisions
supersede earlier statements that A/C execution authorization was pending.
No archived CPU code, active ASIC configuration, reset implementation, G1
constant, capacity or hardware format was changed or adopted.

## Source and exact encoding

Input is UTF-8 JSON with exactly one top-level field, `rows`, a nonempty array.
Every row is an object containing:

- `op`: one uppercase mnemonic from the table below.
- `next`: **required**, integer row index or an explicit label string.
- `stamp`: optional boolean, default `false`; `0`/`1` are not booleans here.
- `label`: optional unique nonempty string naming this row.
- Exactly the opcode fields below; none have implicit defaults.

All operand fields except `next`/`target` labels are integers, **not booleans**.
Names and mnemonics are case-sensitive. Unknown/missing fields are errors, even
an unknown reserved field with value zero. Raw words, ARGs, extra actions and
protocol metadata are not accepted. CLI JSON duplicate object keys are errors.
Labels resolve only `next` and LOOP/BRANCH `target`; labels do not create rows.
Numeric-looking strings are labels, not parsed numbers.

Each 32-bit word is `OP<<27 | NEXT<<21 | STAMP<<20 | ARG`:
OP `[31:27]`, NEXT `[26:21]`, STAMP `[20]`, ARG `[19:0]`.
All unused ARG bits are constructed as zero; there is no raw-bit override.

| OP | Mnemonic | Required fields and ARG placement |
|---|---|---|
|00|NOP|none; ARG=0|
|01|GPIO|`pin`0..7→[2:0], `value`0..1→[3], `oe`0..1→[4]|
|02|ROUTE|`pin`0..7→[2:0], `mode`0..2→[4:3], `active`0..1→[5]; active mode0 illegal|
|03|LIT_LOAD|`literal`0..255→[7:0], `collect`0..1→[8]|
|04|TX_REQ|none; ARG=0|
|05|TX_LOAD|`collect`0..1→[0]|
|06|DRIVE|`dir`0..1→[0]|
|07|SHIFT|`src`0..10→[3:0], `dir`0..1→[4]|
|08|RX_PUSH|none; ARG=0|
|09|DROP|none; ARG=0|
|0A|CMP|`cond`0..18→[4:0], `invert`0..1→[5]|
|0B|CMASK|`mask`0..255→[7:0], `value`0..255→[15:8]; `value & ~mask` must be zero|
|0C|LSET|`which`0..1→[0], `value`1..16→[5:1]|
|0D|LOOP|`which`0..1→[0], `target`→[6:1]|
|0E|BRANCH|`cond`0..18→[4:0], `invert`0..1→[5], `target`→[11:6]|
|0F|TABS|`tick`0..1048575→[19:0]|
|10|TEVT|`offset`0..1048575→[19:0]|
|11|LIMITABS|`tick`0..1048575→[19:0]|
|12|LIMITEVT|`offset`0..1048575→[19:0]|
|13|TCLEAR|`clear_due`0..1→[0], `clear_limit`0..1→[1]; at least one must be 1|
|14|WAIT|`cond`0..18→[4:0], `invert`0..1→[5], `stable_ticks`0..16383→[19:6]|
|15|END|`reason`1 or2→[7:0]|
|16|FAULT|`reason`17,18,19 or24→[7:0] (hex11,12,13,18)|
|17|WCFG|`busy_reason`0..1→[0], `gate_wait_limit`1..524287→[19:1]|

OP18..1F, ROUTE mode3, SHIFT sources11..15 and conditions19..31 are reserved.
STAMP must be false for TABS, TEVT, LIMITABS, LIMITEVT, TCLEAR and WCFG.
STAMP for other actions is encoded, not interpreted by the assembler.

`capacity` explicitly selects the fixed 128-byte or256-byte image variant.
Records are4bytes: at most32 or64 rows respectively. Committed image length is
exactly `4*len(rows)`, **not capacity**. Every NEXT and every LOOP/BRANCH target
must be in `0..len(rows)-1`, even terminal NEXT and an untaken branch/loop target.
Address0 is legal. There is no wrap, filler, implicit terminal row or fallthrough.
The encoder never reorders actions, inserts waits, repairs timing or assumes a
protocol ROM. A syntactically valid cyclic program is not a termination proof.

Example, deliberately only a static encoding example, **not a runnable protocol**:

```json
{"rows": [
  {"label": "payload", "op": "LIT_LOAD", "next": "done", "literal": 166, "collect": 0},
  {"label": "done", "op": "END", "next": "done", "reason": 1}
]}
```

## API and CLI

Import `assemble(document, capacity)` from `assemble.py`. It returns
`(image_bytes, metadata_dict)` and raises `ValueError` for invalid input.
The input is not mutated. Metadata contains:

- `format`, `capacity_bytes`, `image_bytes`, `row_count`, `image_sha256`;
- `labels`, mapping names to indices;
- `rows`, each with numeric `index`, `byte_offset`, `next`, `arg`, `word`, plus
  `label` (string or null), mnemonic `op` and boolean `stamp`.

The in-memory API has no raw source bytes, so it does not invent a source hash.
CLI adds `source_path`, `source_sha256` (exact raw bytes) and `source_bytes`.
From the repository root:

```text
.venv/bin/python examples/g2-connected-model/candidate-a/assemble.py SOURCE.json --capacity 128 --output-prefix /existing/directory/program
```

`--capacity 128` or `--capacity 256` is required. The prefix is literal: suffixes
are appended even if it already has an extension. The destination directory must
exist. Outputs are exclusively created; **any existing output or symlink causes
refusal before writes**. A filesystem failure during writing can leave partial
new files; the tool does not delete evidence, replace files or promise an atomic
multi-file transaction. Invalid input/CLI/I/O returns nonzero with a diagnostic.

| Suffix | Contents |
|---|---|
|`.bin`|Exactly4bytes/row, little-endian per word; no padding|
|`.hex`|One2-digit image byte per line in increasing byte address, for byte-wide `$readmemh`|
|`.rows.hex`|One8-digit word per row, **review only**, not a byte-store loader image|
|`.lst`|Human row/byte offset, word, NEXT, STAMP, ARG, mnemonic and label; source hash/size and row count in header|
|`.meta.json`|Machine metadata above including exact source and image identities|

No G1 host framing, low-nibble-first transport, CRC, COMMIT, arming or loader
protocol is implemented by these files. A `.hex` output is not a loaded DUT run.

## Checks and limits

The stdlib `unittest` suite uses independent representative full words for every
opcode, label/header/little-endian examples, field/type/reserved-code boundaries,
all target classes, both capacities, exact output bytes and CLI rejection and
no-overwrite behavior. Run from the repository root (freeze/hash source and tests
in private evidence before executing):

```text
.venv/bin/python -B -m unittest discover -s examples/g2-connected-model/candidate-a -p test_assemble.py -v
```

Passing these checks establishes **offline encoding only**, not native DUT
execution, waveform/data/timing correctness or G2 acceptance. No clock/fault-edge
semantics are decided here. Runtime dependencies (Shift validity, TX/RX extents,
armed timers, Now/E arithmetic, STOP/watchdog priorities, pin masks/OD policy,
RUN start and pending handoffs) remain the SystemVerilog model's responsibility.
Zero timer operands are representable and can still fail runtime arming checks.
No schedule analysis, physical timing/tolerance qualification or cost measurement
is performed. The known A32 SPI serialization conflict remains unresolved.

Combined-I2C length≤16 is a separate workload/program-profile constraint.
LSET literals may count bits or unrelated phases; their sum cannot identify an
I2C workload. This generic encoder does not infer one or add protocol metadata.
Independent workload checks must enforce that bound. No approved constant or
hardware field layout was changed by this implementation.
