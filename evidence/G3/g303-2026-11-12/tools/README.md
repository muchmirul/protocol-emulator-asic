# G3.03 tools — assembler, goldens, self-test

All paths are relative to `evidence/G3/g303-2026-11-12/`.

## Image format v1 (explicit, per Notion G3.03 acceptance)

- Byte order: **little-endian throughout** (rows are 128-bit words,
  byte 0 of each row = bits 7..0; u16 header fields LE).
- On-disk image = 7-byte header + row section:

| offset | field | type | value |
|---|---|---|---|
| 0 | format_version | u8 | 1 |
| 1 | row_count | u8 | 1..16 (16-byte rows, 256-byte store cap) |
| 2:4 | image_bytes | u16 | row_count * 16 |
| 4 | entry_row | u8 | 0..row_count-1 |
| 5 | tx_count | u8 | 0..16 |
| 6 | rx_capacity | u8 | 0..16 |
| 7: | rows | row_count x 16 B | little-endian 128-bit words |

The nibble-host loader transports the **row section only** in WRITE_IMAGE
blocks; the envelope fields (architecture id 0xC128, format revision, entry
offset, image CRC16, pin policy masks) ride in the BEGIN_IMAGE frame.

## Commands

### tools/assembler.py

```
python3 tools/assembler.py assemble SOURCE.json --capacity 128|256 --output-prefix PREFIX
  # writes PREFIX.{img,hex,bin,rows.hex,lst,meta.json,sha256}
  # (a bare "assembler.py SOURCE ..." is treated as assemble)
python3 tools/assembler.py validate IMAGE.img --capacity 128|256
  # exit 0 = legal, 1 = legality violation(s), 2 = usage/unknown format
```

SOURCE.json is the wrapper shown by any `tools/goldens/*.json`:
`{"doc": {"rows": [...], "entry_row", "tx_count", "rx_capacity"}, ...}`.
Row kinds: SCALAR (op + stamp + operands), PHASE (drive/sample sequence),
BYTE (serial payload), WAIT (poll / first-true + N). The full opcode and
operand table is in the assembler docstring.

### tools/selftest.py

```
python3 tools/selftest.py
```

Regenerates every golden from its stored source and compares byte-exactly
against the stored `.img` + `.sha256`, runs `validate()` on each, and checks
the host-loader CRC16 parameters (init 0xFFFF, poly 0x1021, MSB-first,
check vector "123456789" -> 0x29B1). Exit 0 = all green.

### Golden set (8 programs, >= 6 required)

| golden | exercises |
|---|---|
| nop-end | minimal 2-row program; END reason 0x01 |
| loop | LSET/LOOP branch control (6 retired actions) |
| uart-tx | UART TX byte stream (174-tick bit period) |
| uart-max16 | 16-byte UART TX burst |
| spi0 | SPI TX (min 28 ticks/bit) |
| i2c-100k | I2C 100 kHz transaction |
| rx-byte | RX_SHIFT + RX_PUSH collects 0xFF from pin0 |
| tx-loop | TX_REQ/TX_LOAD loop, 4 collected TX bytes |

Each golden dir entry carries `.meta.json` with format version, byte order,
size, row dump (word + byte hex), image SHA-256, and source SHA-256.

## Loader harness (host loading of the above images)

```
python3 common/build_cases.py            # regenerate all 19 case specs
python3 common/run_case_nibble.py CASE.json [OUTDIR]   # one case
```

`run_case_nibble.py` assembles the golden (or takes raw bytes), generates
`tb.sv` via `common/gen_tb_nibble_clean.py` (canonical), compiles with
`iverilog -g2012` against `rtl/g303_nibble_host.sv` + frozen core
(`common/dut/`), runs `vvp`, and writes `verdict.json` (per-frame
status/len/result/CRC + terminal taps). Loading is exclusively through the
G1.03 nibble host interface — no backdoor memory init (G3 rule).
