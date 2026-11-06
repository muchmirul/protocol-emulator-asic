# B64 bounded G2 search result

Date: 2026-10-30. Search stopped at the requested reporting boundary. No architecture selected; G2 is not claimed complete/passed. No requirement or active ASIC/config change.

## What exists

Fixed connected SystemVerilog model and assembler under
`/home/dev/protocol-emulator-asic/examples/g2-connected-model/candidate-b/`.
Core SHA-256: `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af`.
It loads real image bytes through public ports and executes finite64-bit controls;
one active row plus one lookahead, single byte image port, distinct finite TX/RX
ports, actual observed-pin predicates, timing/waits, loops and generic serial/GPIO
updates. Testbench supplies a causal peer, not execution controls or state injection.

Actual assembled images: SPI modes0/2 single-byte88B, modes1/3 single-byte72B;
UART TX single-byte64B. Already authored multi-byte SPI0/2 images136B and1/3
images128B remain **assembly-only at this handoff**, unless separate later checker
evidence says otherwise. No UART RX or I2C loaded mapping was completed.

## Evidence and failures

- Self-authored first SPI0 native run consumed TX A6, received3D, DONE at219ticks;
  source, logs and VCD retained. This is not the independent checker.
- Independent sibling reports final-hash20 positive single-byte cases (16 SPI,
  four UART TX), three intended negative checker failures and28,892 assertions.
  Consult checker-owned `candidate-b-independent-check/results-final-pin-checks.json`;
  it is the result authority, not this summary. Scope is ideal digital fixture,
  bounded bytes/patterns and declared peer delay, not complete G1 compliance.
- Parent review found a same-edge final-fill/retirement bypass. Retained old model
  executes a due1 pin action at28 after tie retirement27; corrected model requires
  old-valid promotion28 and faults before that pin write at29.
- Parent review found unvalidated encoded LOOP target when final iteration chose
  valid fallthrough. A raw loaded target31/L0=1 image causes the old model to write
  then DONE; corrected model faults ADDRESS_BOUNDS before action at19.
- Both old sources, loaded images, logs and VCDs are retained. The first latefill
  test used due18 and did not hit the tie; it is explicitly not counted as a
  distinguishing check. Exact tie uses due17.
- Synthetic33-row overflow is retained as assembler capacity rejection, **not**
  evidence that a baseline protocol is impossible. No image capacity was expanded.

## Search finding and limits

A shared8-bit Shift plus held Driven preserves TX/RX lifetimes for these SPI
examples. Direct Driven→selected-pin composition avoids an extra copy action.
The fixed byte fetch can sustain the tested10-tick alternating I/O rows when the
single successor is prefetched, but branch misses and fill/retirement boundaries
are real constraints, not zero-cost scheduling. Compact baseline SPI/UART-TX
images exist; this does not establish all-baseline suitability or smallest area.

Unsolved: all UART-RX/I2C mappings, worst-case full fault/lifecycle suite, total
state/area accounting, physical memory/clock feasibility, conditioning/pad min/max
latency, full G1 framed host, asynchronous safety/reset-release and selection
isolation. Experimental synchronous clear does not implement those obligations.
Earlier projected I2C image pressure remains a hypothesis, not an assembled
lower bound or impossibility proof. No further design is needed to report that gap.

## Reproducible paths

- `candidate-b/README.md`: exact ports, finite memory/update semantics and commands.
- `candidate-b/artifact-identities.json`: source/image identity and actual sizes.
- `candidate-b/runs/parent-review-regressions.json`: before/after defect evidence.
- `candidate-b/images/mapping-summary.md`: actual-size/assumption summary; per-image
  metadata/listings remain authoritative counts. `images/assembler-checks.json`
  records assembler checks. `images/rejected128-spi-mode0-multibyte.failed.json`
  retains the actual136-byte image rejection at128-byte capacity.
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/candidate-b-control-format.md`: reviewed experimental bit allocation.
- `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/candidate-b-implementation-handoff.json`: bounded result inventory.

Constants added only to experiments:64-bit row format; fixed128/256B variants;
20MHz nominal fixture; SPI10-tick halves/11-tick CS lead-lag; UART174-tick bit;
210-tick extra multibyte gap in unexecuted images. Existing G1 targets unchanged.
No source/encoding is owner-adopted hardware; no held-out protocol chosen.
