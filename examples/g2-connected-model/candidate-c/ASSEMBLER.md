# Experimental C128 v0 offline assembler

This is assembly support for the C configurable timer/shifter+sequencer branch,
not a Python hardware behavior model. SystemVerilog remains the executable
behavior authority. The format is the existing experimental C128 v0 proposal in
`evidence/G2/g201-connected-model-2026-10-30/search-report-support/candidate-ac-control-formats.md`
(§§1–3; SHA-256 `016d570e746d416ef801b7881506062e9d6162cda97da694508665a132e5497e`).
Read it with `examples/g2-evaluation-harness/bounded-definitions-review.md` and
the current owner option2 decision. G2.01 stays open until A/B/C are executable
and tested. No architecture/member/ISA winner or final capacity is selected here.

## API and CLI

```python
image, metadata = assemble(document, capacity)
```

`assemble.py` exports `assemble` and `AssemblyError` (a `ValueError`). Capacity
must be the integer `128` or `256`, not a boolean. It selects a finite image
variant. The image has exactly the source row count times16 bytes: no fill rows,
implicit fallthrough, assumed protocol ROM, inserted waits, reordering, schedule
repair or hidden timing compensation. Empty or overflowing images reject;
128B permits1..8 rows,256B permits1..16. Targets address rows, not bytes, and
must lie inside the actual image, even for terminal/unused successors. No wrap.

From the repository root, using the project environment:

```text
.venv/bin/python examples/g2-connected-model/candidate-c/assemble.py SOURCE.json --capacity 128 --output-prefix /private/path/program
.venv/bin/python -m unittest discover -s examples/g2-connected-model/candidate-c -p test_assemble.py -v
```

`--capacity 128` and `--capacity 256` are the only capacity choices. The CLI
creates these files, refusing to overwrite any existing destination (including
symlinks). The parent directory must exist. Files use exclusive creation;
an I/O failure can leave partial outputs for inspection, never overwrite them.

- `.bin`: exact image bytes, little-endian within each128bit row.
- `.hex`: two hexadecimal digits per line, in image-byte address order; suitable
  for a byte-wide `$readmemh` image, not a128bit-row memory.
- `.rows.hex`: one32-digit numeric128bit word per line, high bit first.
- `.lst`: row index, byte offset, numeric word, kind, resolved targets and label.
- `.meta.json`: format/capacity, exact size/row count, image SHA-256, exact CLI
  source-file SHA-256/path, canonical source SHA-256 and row listing. Canonical
  source is UTF-8 `json.dumps(document, sort_keys=True, separators=(",", ":"),
  ensure_ascii=False)`; the API has only this source hash because it has no
  original file bytes. The CLI rejects duplicate JSON object keys.

## Source contract

The top-level JSON object has **only** `rows`, a list of row objects. Every row
requires `kind`, `next`, `alt`, and its complete kind-specific fields. The only
optional row field is `label`, a unique nonempty string. Kind/op names are exact,
uppercase strings. Numeric fields must be integers, never booleans, floats,
numeric strings or null. Selectors/reasons use numeric codes from the format.
Unknown and missing fields reject, including raw `arg`, `target`, `padding`,
reserved-bit setters and fields belonging to another kind.

`next` and `alt` are an integer row index or an exact label string; both are
required and resolved even when unused. BYTE requires equal resolved targets.
There are **no behavioral defaults**. Disabled phase events require explicit255;
unused BYTE fields require explicit0. Reserved/padding bits and the removed
SCALAR embedded branch-target bits are structural zeros, not source operands.
No field can write those bits.

A minimal source is:

```json
{"rows":[{"kind":"SCALAR","label":"finish","next":"finish","alt":"finish","op":"END","stamp":0,"reason":1}]}
```

### SCALAR

Header: KIND0 `[127:124]`, NEXT `[123:120]`, ALT `[119:116]`.
OP `[115:111]`, STAMP `[110]`, ARG20 `[109:90]`, low90 bits zero.
All rows require `op` and `stamp` (0/1). The table lists **all** additional
required fields, their ranges and ARG placements. No other operands are accepted.

| op (hex) | fields and ARG bits |
|---|---|
| NOP00 | none |
| GPIO01 | `pin`0..7[2:0], `value`0/1[3], `oe`0/1[4] |
| ROUTE02 | `pin`0..7[2:0], `mode`0..2[4:3], `active`0/1[5]; active requires nonzero mode |
| LIT_LOAD03 | `literal`0..255[7:0], `collect`0/1[8] |
| TX_REQ04 | none |
| TX_LOAD05 | `collect`0/1[0] |
| DRIVE06 | `dir`0/1[0] |
| SHIFT07 | `src`0..10[3:0], `dir`0/1[4] |
| RX_PUSH08 / DROP09 | none |
| CMP0A | `cond`0..18[4:0], `invert`0/1[5] |
| CMASK0B | `mask`0..255[7:0], `value`0..255[15:8]; value outside mask must be zero |
| LSET0C | `which`0/1[0], `value`1..16[5:1] |
| LOOP0D | `which`0/1[0]; embedded target[6:1] zero, header ALT supplies taken target |
| BRANCH0E | `cond`0..18[4:0], `invert`0/1[5]; embedded target[11:6] zero, ALT supplies taken target |
| TABS0F / LIMITABS11 | `tick`0..1048575[19:0] |
| TEVT10 / LIMITEVT12 | `offset`0..1048575[19:0] |
| TCLEAR13 | `clear_due`0/1[0], `clear_limit`0/1[1]; at least one must be1 |
| WAIT14 | `cond`0..18[4:0], `invert`0/1[5], `stable_ticks`0..16383[19:6] |
| END15 | `reason`1 or2[7:0] |
| FAULT16 | `reason`17,18,19 or24 (hex11/12/13/18)[7:0] |
| WCFG17 | `busy_reason`0/1[0], `gate_wait_limit`1..524287[19:1] |

All unlisted ARG bits are zero. Timer operations TABS/TEVT/LIMITABS/LIMITEVT/
TCLEAR and WCFG require `stamp=0`. Conditions0..18 and shift sources0..10 use
exact definitions in the authority; higher encodable selectors are reserved.
There is no redundant `target:0` field in LOOP/BRANCH source.

### PHASE

KIND1. All descriptor fields are required:
`repeat_minus_one`0..15[115:112], `dir`0/1[111], `input_src`0..10[110:107],
`tail_cond`0..18[106:102], `tail_invert`0/1[101], `exit_pin`0..7[100:98],
`exit_cmd`0..3[97:96], plus `phase0`[95:48] and `phase1`[47:0].
Each phase is a complete object with these required fields:

| field | range | local bits |
|---|---|---|
| duration |1..65535 |47:32 |
| drive_at |0..254 event offset,255 disabled |31:24 |
| sample_at |0..254 event offset,255 disabled |23:16 |
| pin |0..7 |15:13 |
| pin_cmd |0..3 |12:11 |
| gate |0..4 |10:8 |
| origin |0/1; gate0 requires origin0 |7 |
| sample_mode |0..3; sample_at255 requires mode0 |6:5 |
| stamp_gate |0/1 |4 |
| route_cmd |0..2;3 reserved |3:2 |

Local bits1:0 are structural zero. Every enabled offset must be **less than**
duration. Disabled255 is not compared to duration. All selectors are checked even
when an event is disabled. Pin commands0/1/2/3 mean hold/low+OE1/high+OE1/low+OE0;
route commands0/1/2 mean hold/attach saved profile/detach. These are encodings,
not an assembler-created pin policy or route profile. Whether a route attach
conflicts with a simultaneous command depends on the saved runtime RoutePin;
the assembler does not guess it.

### BYTE

KIND2. Required fields: `push_rx`0/1[115], `load_kind`0..2[114:113],
`collect`0/1[112], `drive_after`0/1[111], `dir`0/1[110],
`literal`0..255[109:102]. Low102 bits zero; ALT must equal NEXT.
Load kinds0/1/2 mean none/TX/literal;3 is reserved. At least one of push/load
must be requested. No load requires collect0 and drive_after0. No literal load
requires literal0. No drive_after requires dir0. All these zeros are explicit in
source. No load/drive action is inserted by the assembler.

## What the checks establish

The unittest suite checks independent complete128bit representative words,
little-endian bytes, every scalar opcode/operand position, header/structural
padding, labels, both image capacities, allowlists, ranges, reserved codes,
constant mask/route/phase/BYTE constraints, hashes and non-overwriting CLI output.
It is an assembler check, **not native-DUT execution** or protocol evidence.

No dynamic timing/state is simulated or proved: exact-target availability,
Now/E arithmetic and watchdog/limit priority, fault-edge/clock semantics, legal
phase activation/expiry, RX completeness, TX extent, condition lifetimes,
serial-valid/count/pending state, pin policy, route conflicts, host loading and
safety stay with the separately reviewed SystemVerilog model and independent
checks. Assembly can encode a program that will fault; absolute0 and relative0
values are representable and not silently shifted to a later legal edge. There
is no claim that assembly proves a runnable schedule, waveform, G1 timing/resource
fit, full baseline mapping, reset/physical capability or completion of G2.01.
Workload-specific checks such as I2C combined payload sum<=16 belong to an
independent program/check profile, not guessed from generic LSET counters here.
No approved constant or existing artifact was changed by adding this assembler.
