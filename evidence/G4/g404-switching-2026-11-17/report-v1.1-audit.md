# G4.04 results v1.1 — audited selected matrix; acceptance OPEN

This dated report supersedes the closure claims in report.md and its v1.0 draft,
which are retained for progression history. It does not modify historical runs.

## Actual result

Native Icarus six-scenario rerun: **6/6 PASS**. 578 response frames, 0 CRC failures,
23 run starts/terminals (22 DONE + one designed stretch timeout), 31 asserted pin
probes and one 8-tick reset during an incomplete load. B16 + five C128 RTL files
are unchanged from G4.01–03. No hardware or timing constant was changed.

Builder regeneration to a separate output directory reproduces all six tested
JSON specs semantically. Checker now verifies every declared pin probe with
explicit sticky-alert overrides, missing READRX, run counts, reset witnesses and
frame index/response budget records; runner fails on nonzero simulator exit.
`python3 tb/selftest_check_g404.py` passes 3 valid inputs and rejects 4 mutations
(missing read, corrupted pin OE, extra run, missing reset witness).

## Changes from the original selected matrix

- Original 574-frame run used an earlier checker and had no mid-load reset.
- s5 adds partial BEGIN + 2 WRITE frames, reset, released-pin probe and an EMPTY
  STATUS response; total 41 frames instead of 37, +4 matrix frames.
- s3 RX gap is explicitly 0 (reference); s4 true corrupt_crc, sticky recovery and
  UART peer ordering; s6 sticky RUN flags=05 and I2C READRX after STOP all now
  reproduce from builder source. All declared pins are asserted (31, not 11).
- `corrupt_crc` flips the final frame byte, CRC_HI (wire is CRC_LO then CRC_HI).

## Why the work package remains open

1. The selected 13-segment sweep omits G4.03 i2cnk and i2cack programs. It cannot
   yet establish the card's across-all-baseline-programs output.
2. B16 wire STATUS packs a 4-bit state followed by 8-bit flags/reasons, 16-bit
   lengths, four 5-bit buffer counts, then only run_ticks[4:0], [12:8], [20:16].
   Bits [7:5] and [15:13] never reach the wire. decode_status reconstructs only
   this sparse witness, not a full 21-bit counter. Full WAITEND/debug timing
   checks remain separate evidence; no wire monotonicity proof is claimed.
3. STATUS assertions compare state/flags; decoding other fields does not itself
   verify their values. The unchanged hardware's sparse field needs interface
   contract disposition before a clean freeze claim.

The independent disk audit is retained in
`evidence/tracking/g1-to-g4-history-2026-11-17/g404-closure-audit.md`.
Next engineering steps: add omitted switching programs, review STATUS against
its approved contract, rerun and review the whole acceptance package. G4.05–07
have not started. These are open requirements, not silent waivers.

## Reproduction and evidence

From the project root:
- `python3 evidence/G4/g404-switching-2026-11-17/tb/build_g404.py /tmp/g404-builder-check/`
- `python3 evidence/G4/g404-switching-2026-11-17/tb/run_g404.py SCENARIO_JSON OUTPUT_DIR`
- `python3 evidence/G4/g404-switching-2026-11-17/tb/selftest_check_g404.py`

`scenarios/`, `out/`, `history/`, `PROGRESS.md` and `manifest.sha256` contain the
actual inputs, current outputs and retained historical claims. VCDs and compiled
simulators are local artifacts; the manifest excludes rebuildable .vvp files.
This is simulation evidence, not routed/silicon validation or owner acceptance.
