# Candidate-B loaded-program mappings

Experimental, not a selected ISA or approved architecture. Encoding authority:
`candidate-b-control-format.md` in the 2026-10-30 G2 execution artifacts.
G1 `docs/workloads.md`, `docs/interfaces.md`, and `docs/reset-recovery.md` were read.
No CPU archive, RTL, testbench, G1 constants or host/reset implementation was changed
by this assembler/program work.

## Actual assembled images

| Source/image stem | Rows | Bytes | CRC16 | Capacity result |
|---|---:|---:|---|---|
| spi-mode0-byte | 11 | 88 | 7099 | Fits128/256 |
| spi-mode1-byte | 9 | 72 | 1c8b | Fits128/256 |
| spi-mode2-byte | 11 | 88 | de69 | Fits128/256 |
| spi-mode3-byte | 9 | 72 | 3121 | Fits128/256 |
| spi-mode0-multibyte | 17 | 136 | 05f9 | Fits256; fails128 |
| spi-mode1-multibyte | 16 | 128 | 1b51 | Fits128/256 |
| spi-mode2-multibyte | 17 | 136 | 5971 | Fits256; fails128 |
| spi-mode3-multibyte | 16 | 128 | 3347 | Fits128/256 |
| uart-tx-byte | 8 | 64 | d946 | Fits128/256 |

Each stem has source `../programs/STEM.json` and actual `.bin`, `.hex`, `.rows.hex`,
`.lst`, `.meta.json` files here. `.bin` is the exact image; `.hex` has one byte per
line in physical-address order for the byte-wide image port. `.rows.hex` displays
one64-bit word per line and is NOT the byte-wide RAM input. Each row is8 bytes,
little-endian, with no padding, macros, hidden protocol ROM, or implicit table.
Listings and metadata give exact row/byte addresses, labels, fields, CRC and SHA256.
G1 transport architecture/revision identifiers remain unassigned, not invented.

Rebuild from repository root, for example:

```
.venv/bin/python examples/g2-connected-model/candidate-b/assemble.py examples/g2-connected-model/candidate-b/programs/spi-mode0-byte.json
```

The assembler uses only Python stdlib; `--capacity 128` selects the smaller variant.
All images use entry row0. SPI pin policy is allow/OE=0B, OD=00, initial value=08
(modes0/1) or09 (modes2/3). UART TX uses allow/OE=01, OD=00, initial value=01.
Policy is metadata for the loader; it does not consume additional image rows.

## Row behavior and finite resources

SPI single-byte mode0/2: setup; real registered TX read; CPHA0 first-MOSI preload;
CS assertion/phase reset; first capture; alternating change/capture bit loop;
final return edge; CS deassertion; complete RX publication; TERM.
Mode1/3 instead changes first and samples trailing edges, including the last edge.
All captures use old Observed[p2], MSB first. Captures shift while Driven holds;
changes drive the old Shift endpoint while changing SCLK on the same ACT row.

SPI multi-byte variants use actual initial TX remaining1..16 as outer L0. RX
capacity must cover TX count. Inner L1 counts seven samples; CPHA1 uses explicit
last-bit rows so final capture can decrement the outer counter. Every complete RX
byte is published before the next real TX read overwrites Shift. The final clock
row predicts the short direct CS-lag path or the next-byte path without a branch
or store stealing the final CS-lag interval. CS stays low and SCLK at CPOL during
the explicit byte gap. There is no16-byte unrolling or protocol engine.

UART TX is one8N1 frame, LSB first, using a real TX read. A SET routes reset-held
Driven=0 to p0 to begin start. Eight timed old-Shift[0] drives alternate with
separate untimed shift rows. A program DATA immediateFF prepares stop only after
the last bit has been driven. Stop starts174ticks after last data-bit start and
lasts a full174ticks before the no-action completion row permits TERM.

## Experimental constants, assumptions and limits

- Comparison clock remains20MHz +/-100ppm; no G1 requirement was changed.
- First image fetch starts at RUN, not preloaded READY. Startup rows are untimed;
  first phase reset anchors at the actual CS/start event after registered TX read.
- One active and one lookahead row; known loop successors may prefetch. Cold
  successor availability is10edges; no hidden third cache or same-edge fill use.
- SPI:10tick half-cycle,11tick CS lead/lag. Multi-byte next leading edge is due220
  after prior final trailing edge:10normal half-cycle+210additional idle ticks
  (nominal10.5us extra). Strict due semantics must fault rather than slip.
- UART TX:174ticks per bit is the requested fixed-bit experiment, not a baud,
  jitter, full tolerance, adjacent-frame or16-frame proof.
- Physical pad/board/output/input-path bounds are unproved. No assembly result
  claims SPI timing, UART tolerance, host/reset safety, synthesis or all-baseline
  support. Parent RTL/checker results, if any, are separate evidence.
- SPI inter-transaction CS-high gap must be enforced by host/fixture between runs;
  these programs do not qualify it. Images have no host-driven in-RUN service.
- UART RX and all I2C mappings are absent. No claim that every baseline fits256B.

## Retained rejection and assembler-only checks

`rejected128-spi-mode0-multibyte.failed.json` preserves the actual136B source
rejected by128B capacity. `rejected-oversize-33-rows.failed.json` preserves a
synthetic264B/33-row source rejected by256B capacity; it is only a capacity boundary
check, NOT a failed protocol mapping or evidence of any protocol size requirement.
No capacity was expanded to rescue either rejection.

`assembler-checks.json` records byte/bin/word agreement, independent hand-set bit
vectors for all six kinds, illegal-field/conflict/reason rejections,128/256 capacity
overruns, G1 CRC check vector, and every delivered image's exact hash/CRC/labels and
reserved-bit roundtrip. These checks ran through the repository `.venv`; they do
not execute or qualify RTL or prove the loaded protocol schedules.
