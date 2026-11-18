# G4.03 I2C 100/400 kHz — progress

## 2026-11-17 — started
- Evidence dir scaffolded: B16 host + C128 core copied; 6 G2.04 reference I2C programs
  (i2c100/i2c400/i2crs/i2cstretch/i2cnk/i2cack) reassembled + round-trip validated.
- Harness: gen_tb_g403.py (open-drain wired-AND pin model + I2C target peer, write/read/
  stretch modes), build/run/check_g403.py.
- Read programs (i2c100r/i2c400r) authored: 16 rows, byte_init RX arm + PHASE
  sample_mode=0 + phase0 drive_at=255 (keeps SDA released = NACK).

## 2026-11-17 — G4.03 CLOSED (evidence level)
- Full matrix: 10/10 PASS. s1 100k w16 (ticks 27971 = G2.04 reference-exact), s2 400k w16,
  s3 NACK branch, s4 ACK branch, s5 repeated start (ticks 3499 = reference-exact, clean
  S,S,P wire), s6 bounded stretch 500t, s7 stretch timeout (fault 0x11 @ exactly 100000,
  alert sticky), s8 100k r16 (READRX = TXPAT16 exact), s9 400k r16, s10 recovery
  (run1 0x11 @100000 -> RECOVER -> run2 ticks 27971 = reference-exact).
- 234 frames, 0 CRC failures, 0 non-zero statuses.
- Independent VCD wire decode: per-byte SCL High window durations (7x dw + 1x (dw+19) per
  ACK-slotted byte; tail window for the final un-slotted byte), START/STOP counts,
  post-STOP pin release — all match on all 10 scenarios.
- DUT disposition: no DUT bugs; B16 unchanged as the G4 baseline. Development findings
  (RX arm BYTE row, PHASE drive_at=255 for reads, peer off-by-ones, one-shot stretch)
  documented in report.md §7.
- report.md v1.0 + manifest.sha256 (verified). Parent commit + Notion G4.03 page next; G4.04 follows.

## 2026-11-18 — VCD regeneration (G4.05 side effect, append-only)

During G4.05 (budget reconciliation) the scenario VCDs listed above were
overwritten in place: G4.05 instrumented re-runs (per-row fire timeline
extraction) and one chipsim 0.3.0 managed cross-check job both execute TBs
whose generated `$dumpfile` path points at this WP's `out/` directory, and
vvp VCD bytes are not run-to-run deterministic. All tracked artifacts
(native.log, tb.sv, scenario.json, verdict.json) are byte-identical to the
committed versions (verified with git); every scenario re-ran PASS on
2026-11-18 with the WP's own runner. The `trace.vcd` entries in
manifest.sha256 are superseded for these files by
`vcd-regeneration-2026-11-18.sha256` (content-equivalent: same design,
stimulus and terminal events; original bytes unrecoverable). No program,
RTL, tick count or verdict changed.
