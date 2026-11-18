# G4.01 progress log

## 2026-11-16 18:05Z — G4.01 harness proven, matrix running

- B16-stack UART harness (tb/gen_tb_g401.py + build_g401.py + run_g401.py + check_g401.py) complete.
- g1-base-tx PASS: 16/16 TX bytes exact, 23/23 frames CRC, terminal done=1 ticks=29113 tx=16 (matches G2.04).
- g2-adjacent-rx PASS: 16/16 RX bytes (1740-tick adjacent frames, no gap), READRX readback 16/16, done=1 rx=16.
- Key harness fixes (recorded in global memory verilog-toolchain-quirks-local v7):
  * DUT output->TB reg: never assign procedurally (elaboration fails);
  * tri-vector + generate + pullup => X in Icarus 12: model released pad as plain wire 1'b1;
  * DUT outs X at t=0: peer guards use `!== 1'b1` before edge detection;
  * DUT TX drive grid decoded from VCD (start low 155t, data k at S+155+174k, stop S+1547+19, byte0 stop S+1642, byte0->byte1 1873t then 1816t period); peer samples data at S+242+174k, stop at S+1759.
- New golden: tools/goldens/uart_rx_fastlimit (G2.04 uart_rx with row0 LIMITEVT 1048574->200000, assembler round-trip verified) for the framing-error scenario.
- Acceptance matrix (10 scenarios) in scenarios/: g1 base-tx, g2 adjacent-rx, g3/g4 all-256 tx/rx (16 reprogram runs), g5a-d clock mismatch (175/173 grid both signs, both directions), g6 framing-error (fault 0x13 on bounded limit, partial rx=2, RECOVER + fresh run), g7 reset-interruption (S7 pattern).
- run_matrix.sh launched over g1,g5a-d,g7,g6,g3,g4; verdicts land in out/<scenario>/verdict.json.

### Resume point
- Check run_matrix.sh output; every verdict must be PASS.
- Then: report.md + manifest.sha256, parent commit, Notion G4.01 page update.

## 2026-11-16 18:55Z — G4.01 CLOSED (evidence level)

- Full matrix re-run with the final harness: 10/10 PASS (886 frames, 0 CRC failures).
- report.md v1.0 + manifest.sha256 (100 entries, verified) written.
- Independent VCD decode: g1 16/16, g2 16/16 (gaps 1740), g3 256/256, g5a/g5c 16/16, g6 break+limit boundary.
- Parent commit + Notion G4.01 page update next; G4.02 follows.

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
