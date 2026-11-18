# G4.02 SPI modes 0-3 — progress

## 2026-11-17 — started
- Scaffold + 4 mode programs (assembler round-trip OK; mode0 == G2.04 reference rows).
- Harness: gen_tb_g402.py (per-CS-window SPI slave peer), build/run/check_g402.py.

## 2026-11-16 20:53Z — G4.02 CLOSED (evidence level)

- Full matrix: 8/8 PASS (s1-s4 modes 0-3 x 16-byte; s5-s8 modes 0-3 x all-256 both directions, 16 reprogram runs).
- 1448 frames, 0 CRC failures. Per-run ticks: 5049 (modes 0/1/3), 5353 (mode2, +16x19 restore row).
- Independent VCD wire decode (state-machine, per mode): SCK edge counts per CS window,
  SCK idle levels (end/gap), MOSI bytes at sample edges, MISO bits at sample points — all match.
- report.md v1.0 + manifest.sha256 (verified). Parent commit + Notion G4.02 page next; G4.03 follows.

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
