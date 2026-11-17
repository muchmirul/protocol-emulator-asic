# G4.04 protocol switching & exceptional integration — progress

## 2026-11-17 — started
- Evidence dir scaffolded: B16 host + C128 core copied (identical to G4.03);
  G4.01/G4.02/G4.03 goldens copied to tools/goldens/ for reference cross-checks.
- Harness: tb/gen_tb_g404.py — per-pin OD/PP switching pin model (generate block of
  per-pin assigns; function-in-assign replaced due to iverilog X bug), three gated
  peer families (UART tx_capture/rx_drive, SPI mode-slave 0-3, I2C target), item
  vocabulary frame/wait_terminal/wait_running/delay/pin_probe/reset_mid/set_flag/
  peer_on/peer_off/pinmode, corrupt_crc frame option.
- tb/build_g404.py (6 scenarios), tb/run_g404.py, tb/check_g404.py (independent
  log checker with verified decode_status()).

## 2026-11-17 — G4.04 CLOSED (evidence level)
- Full matrix: 6/6 PASS. s1 forward sweep UART->SPI0->I2C (29113/5049/27971 ticks,
  all reference-exact), s2 reverse sweep I2C->SPI0->UART, s3 full baseline = all 13
  baseline segments in one simulation incl. stretch-TO FAULT 0x11 -> RECOVER
  mid-sweep, s4 invalid requests (BAD_CRC 0x03 via corrupt_crc, BAD_OP 0x01, 3x
  BAD_STATE 0x04, RECOVER clears sticky, bad-key START 0x0D traps without running,
  clean re-load + valid run to DONE on same DUT), s5 interrupted loads (partial+STOP
  -> STOPPED replace; partial+COMMIT -> INCOMPLETE 0x07 -> FAULT (B12) -> RECOVER;
  then full valid I2C run passes), s6 busy-run (mid-run ARM -> BUSYRUN 0x0B sticky,
  DISC/STAT accepted during RUN, run completes at 27971, READRX after STOP, second
  SPI run + READRX on same DUT).
- 574 frames, 0 CRC failures, 23 run terminals (22 DONE + 1 designed FAULT).
  22/22 completed runs reference-exact vs G4.01/02/03 tick counts.
- Pin-state probes at all 11 transition points: oe=00, raw=11111111, run=0, hrdy=1;
  alert matches sticky context.
- DUT disposition: no DUT bugs; B16 unchanged. All development failures were
  harness/program-design bugs (iverilog function-in-assign X, peer enable ordering,
  rx gap default, sticky semantics, bad-CRC frame construction) — report.md §7.
- report.md v1.0 + manifest.sha256 + this PROGRESS.md. Parent commit + Notion G4.04
  page next; G4.05 follows.

## 2026-11-17T10:02:29+00:00 — Append-only reporting preference and G4.04 audit checkpoint

- Owner requires progress to be appended in both the local repository and Notion so the full progression stays visible. Preserve prior progress reports, failures and decisions; explain corrections in new dated entries rather than replacing history.
- Original G4.04 six-scenario run: 574 frames, zero response CRC failures, 23 terminal runs (22 DONE and one designed stretch fault). This is the pre-audit result, not proof of the strengthened suite.
- Closure audit found that the draft report overstated reset coverage and pin checks, and the builder did not reproduce the tested scenario files. Those claims are superseded by this entry: reset coverage is being added, all declared pin probes are now checked, and missing READRX results no longer silently skip. No DUT RTL or timing constants changed.
- Authoritative B16 STATUS packing is nibble-aligned, not byte-aligned. STATUS transmits three sparse 5-bit tick slices, not the whole 21-bit counter. Full reference timing checks use WAITEND signals.
- Independent audit and builder synchronization are in progress. Next: complete fixes, re-run all scenarios, append actual audited results, create manifest and local commit, then append the commit/report to Notion.
- Publication: no Git remote is configured in `/home/dev/protocol-emulator-asic-qwen`. Push remains blocked pending an authorized private remote URL; no remote success is claimed.
- Notion tracker: https://www.notion.so/3f8c71b601838120a7ebc80f2a478f50 . G5–G7 remain unfinished.

## 2026-11-17T10:08:37+00:00 — Strengthened G4.04 rerun passes; acceptance remains reopened

- Fresh native rerun of all six corrected specs: 6/6 PASS; 578 host response frames, zero CRC failures, 23 run starts/terminals, 31 asserted pin probes, one actual partial-load reset (s5). Added four frames to original s5; native tests and 4 checker-mutation tests pass. Builder reproduces all six tested JSONs semantically.
- Audit found additional acceptance gaps: the 13-segment selection omits G4.03 `i2cnk` and `i2cack`, so it is not yet an all-baseline-program switching proof. B16 STATUS transmits only tick slices [4:0], [12:8], [20:16], not the full counter; no hardware fix was made. Full WAITEND timing evidence is distinct from the wire interface.
- Therefore G4.04 is **not closed** despite the selected matrix passing. Earlier draft “CLOSED/no defects/all baseline” claims are superseded by this dated entry. Manifest and any extension/review remain pending. No DUT or timing constants changed.
- Current owner request prioritizes full G1-through-current progress reporting and harness-event history in local repo and Notion; no G4.05 engineering starts during this reporting work.

## 2026-11-17T16:29+00:00 — B17 OP_STAT full-counter fix + i2cack/i2cnk coverage; full strengthened matrix re-run

- Closes the two acceptance gaps from the 10:08 entry. Host B17 replaces the B16 OP_STAT sparse 5-bit tick slices with the full contiguous 21-bit run_ticks at d_result[100:80] (G1 interfaces.md STATUS [13:16] = elapsed_RUN_cycles; G3.03 results v1.0 sec.5). Entire host diff = that one concat + a 2-line comment; B16 preserved at history/pre-b17/g303_nibble_host-B16.sv (sha256 08699ef5...). B17 host sha256 5d9b2903...
- s3 full baseline now 15 segments: added G4.03 i2cack (slave ACK, ticks 676, reason 01) and i2cnk (slave NACK, ticks 596, reason 02) after the stretch-to FAULT/RECOVER block and before the I2C read segments, via the standard seg pattern; i2cnackack goldens (8 files) copied byte-identical from G4.03 (image sha256 814b35f4...).
- Checker: decode_status now recovers the full 21-bit counter from the STATUS wire; new per-segment cross-check requires the STATUS-after-STOP (state=0x7) ticks to equal the KIND_TERM reference ticks (end-to-end B17 validation). Note: the task-prompt decode expression for this revision was internally inconsistent with the [100:80] layout (e.g. decodes 676 as 10756); the byte-aligned expression was used instead — see work-report-b17.md §5.
- Selftest: synthetic B17-packed STATUS decode test added (the pre-change selftest had none); structure kept 3 valid + 4 rejected, ends "PASS: 3 valid inputs and 4 rejected mutations".
- Fresh full matrix on B17: 6/6 PASS. 620 frames, 0 CRC failures, 25 run starts/terminals (24 DONE + 1 designed stretch-to FAULT 0x11), 33 pin probes all released/alert-correct, 1 RESETMID (s5 load_reset ticks=8), 0 budget overruns. s3: 332 frames, 15 terminals all reference-exact; run_i2cack=676, run_i2cnk=596 on both WAITEND and the STATUS wire. Wire cross-check: 24/24 STOPPED terminals decode exact reference ticks.
- C128 core files unchanged (5/5 sha256 verified). No timing constants changed. All evidence in work-report-b17.md (hashes, per-scenario table, diff). G4.04 acceptance gaps 1+2 are closed at evidence level; final closure call, manifest update and commit remain with the parent.
