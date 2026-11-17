# G3.05 progress log (durability) — end-to-end acceptance suite

Task: scenarios S1-S10 for the integrated G3 design (g303_nibble_host +
frozen C128 core), per docs/g305-end-to-end-test-plan-v0.1-draft.md and the
parent task of 2026-11-15. No-backdoor acceptance: image only via
BEGIN/WRITE frames, TX bytes only via ARM_DATA; checker verifies UART
framing/timing from the pin-level VCD.

## Resume 1 (2026-11-15)
- [x] read G3.05 plan, g3-execution-context, interfaces.md (G1.03), G3.03
      PROGRESS (B1-B15, STAT bit-packed layout, tick model),
      gen_tb_nibble_clean.py, build_cases.py, G2.02 check_uart.py,
      G2.04 C128 uart-tx (program + checker + image)
- [x] evidence dir created; rtl/ + rtl/dut/ frozen copies, sha256-identical
      to evidence/G3/g303-2026-11-12/ (recorded below)
- [x] key findings (see report): (a) G3.03 golden uart-max16 has EMPTY tx
      list and its 13-row literal program does NOT produce a valid 16-byte
      UART stream -> S2 uses the G2.04-verified C128 16-byte TX-buffer
      program (image sha a86b709c...); (b) C128 UART wire order is
      MSB-first (G2.04 verified checker), A32 (G2.02) is LSB-first; (c)
      START in LOAD state returns 0x04 BAD_STATE per G1.03 (0x07 is the
      COMMIT-incomplete status) — S4 covers both paths
- [x] framework: tb/gen_tb_e2e.py (scenario-driven TB), tb/build_scenarios.py
      (10 specs), tb/run_scenario.py (iverilog+vvp per scenario),
      tb/check_e2e.py (independent checker: log + VCD pin decode)
- [x] S1..S10 first runs (all 10 PASS; see "Run 2" below)
- [x] no-backdoor grep (clean) + report.md + manifest.sha256 (92 files)
- [x] reply to parent

## Run 1 (B15 host, pre-B16) — 10/10, then DUT swap
- First full run on the B15 host (e54ec537..., the pre-B16 copy used for
  G3.06 phys-01 PnR): 10/10 PASS, but S2's READ_RX NO_DATA frame had
  crcok=0 (B15 omits the response CRC on ALL READ_RX, incl. rejections —
  G1.03 requires a valid CRC on every response). TB worked around it by
  skipping the CRC check on READ_RX frames.
- G3.03 PROGRESS (2026-11-15): B16 found by G3.05 probe; "B16 RTL now the
  frozen copy for G3.05/G3.06". Frozen host in this dir updated to B16
  (08699ef5..., identical to evidence/G3/g303-2026-11-12/rtl/), TB CRC
  check extended to READ_RX rejections (B16 supplies the CRC there).

## Run 2 (B16 host) — FINAL, 10/10 PASS
- All 10 scenarios PASS on B16 with every frame CRC-checked (crcok=1 on
  all 171 frames total (2+24+11+12+15+25+44+10+23+5), incl. S2 READ_RX NO_DATA).
- Calibrated (pinned) constants: rt_uart16=29113 (S2/S6/S7 DONE),
  rt_txempty=19 (S8 fault), S10 LINKBLOCK wt=65536 exact (G1.03 contract).
- UART: 16/16 bytes + framing on pin0 VCD for S2 (anchor RUNSTART 1238),
  S6 (same), S7 (anchor 2nd RUNSTART 2532); S8: pin0 never Low after run
  start (no partial byte).
- No-backdoor scan over 16 files (DUT + core + 10 generated TBs): clean
  (only "release" comment hits in the DUT).
- Suite wall time ~12 s (each sim <4 s, budget <2 min). No chipsim.
- Artifacts: report.md (per-scenario expected-vs-actual + evidence),
  manifest.sha256 (92 files), out/<scenario>/{log,trace,verdict,tb}.

## RTL provenance (frozen, sha256) — updated Run 2
- rtl/g303_nibble_host.sv: 08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535
  (B16 = B15 + READ_RX-rejection CRC fix; Run-1 copy was e54ec5370eb3bbd0a41658266a5a4b3be4809922df8de0f848666033907a8c46)
- rtl/dut/g2_ac_pins.sv: 00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4
- rtl/dut/g2_ac_scalar_decode.sv: a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4
- rtl/dut/g2_ac_serial_payload.sv: 647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84
- rtl/dut/g2_c128.sv: 1ff81bd578b7334f0573c4c83f8de8d17367d7932b4acc80924ac247ee89a253
- rtl/dut/g2_record_fetch.sv: 197b805d23d834724d05fde53a02679e79c5635fc63e7b20d31e87be57815150
(all identical to evidence/G3/g303-2026-11-12/rtl + common/dut)

## S2 image provenance
- G2.04 C128 16-byte UART TX program image: 256 B, 16 rows, entry 0
  sha256(image bytes) = a86b709c74422c3c041453b736fc5d8f12a6f9ed6f2f6030c5ed8d78ad5041a5
  (evidence/G2/g204-candidate-c-2026-11-09/uart-tx/image.hex; G2.04 verified:
  16/16 bytes, 174-tick bit grid, period 1816, MSB-first 8N1)
- S2/S6/S7 TX pattern (16 B, via ARM_DATA only):
  00 ff a5 5a 0f f0 81 7e 3c c3 55 aa 01 fe 2d d2
## Resume 2 (2026-11-16, worker g305-e2e-r3)
- [x] B16 host re-copied from evidence/G3/g303-2026-11-12/rtl/ into this
      dir's rtl/; sha256 verified =
      08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535
      (5 core dut files unchanged, hashes as listed above).
- [x] P3 READ_RX-rejection CRC workaround fully removed from
      tb/gen_tb_e2e.py: response CRC now computed and verified for EVERY
      frame (the dead `crc` parameter + stale docstring deleted; generated
      TBs byte-identical to the pre-cleanup run, sha256 of out/s02 tb.sv
      fdbe9dc0... unchanged) — S2 READ_RX(0,1) -> status 0x0F with real
      crcok=1 (B16 supplies the CRC).
- [x] Final full re-run of all 10 scenarios on B16 (2026-11-16 21:18):
      10/10 PASS, 171 frames, every frame crcok=1, all budgets met,
      UART 16/16 on S2/S6/S7, S8 uart_none (no partial byte), S10
      LINKBLOCK wt=65536.
- [x] report.md: P1 (uart-max16) and P2 (BEGIN-envelope pin policy) probe
      findings documented in §7 (items 1 and 9); title dated 2026-11-15/16.
- [x] manifest.sha256 regenerated after the final run (quoted
      __pycache__ exclusion; sha256sum -c clean).
- Note: the S01 "frame count actual=0 expected=2" failure reported at
      resume start was a transient mid-iteration state of the previous
      worker; S01 (and all 10) pass stably on the on-disk framework
      (verified by repeated runs), so no TB/checker bug remained to fix
      beyond the P3 workaround removal above.
- [x] no-backdoor grep re-run 2026-11-16 over final 16 files: clean (command + output recorded in report.md §6); manifest.sha256 re-verified (sha256sum -c clean).
