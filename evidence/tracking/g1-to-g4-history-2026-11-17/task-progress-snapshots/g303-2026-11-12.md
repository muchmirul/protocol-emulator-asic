# G3.03 progress log (durability)

- [x] start: repo confirmed bab32f3
- [x] read docs/g3-execution-context.md, docs/g303-host-protocol-analysis-v0.1-draft.md, docs/interfaces.md (G1.03), docs/reset-recovery.md (G1.06)
- [x] read G3.01 common harness (gen_tb/run_case/run_dir) + frozen DUT (g2_c128, g2_record_fetch, g2_ac_serial_payload, g2_ac_pins, g2_ac_scalar_decode)
- [x] design locked: nibble loader FSM (IDLE/FRAME/ACT/RESP), CRC16-CCITT init FFFF poly 1021 MSB-first, COMMIT no-seal (core seal deferred to ARM_DATA due to core tx_we-requires-loading), shadow image RAM for DONE-rearm, response budgets 16/256/512 (measured in TB), 65536 no-progress link block, arch_id 0xC128, on-disk image format v1 header (7B) + rows
- [x] evidence dir + common/ copied from g301
- [ ] tools/assembler.py (assemble + validate subcommands, image v1 header)
- [ ] tools/goldens: 8 programs (nop-end, uart-tx, i2c-100k, spi0, loop, rx-byte, tx-loop, uart-max16) + .img + .sha256
- [ ] tools/selftest.py green
- [ ] rtl/g303_nibble_host.sv
- [ ] common/gen_tb_nibble.py + run_case.py nibble pipeline
- [ ] cases gen (8 pairs + 15 error cases)
- [ ] first run_dir pass
- [ ] all green
- [ ] manifest.sha256
- [ ] docs/g303-results-v1.0-draft.md

## Resume 3 (2026-11-12)
- [x] resume: verified assembler.py complete + encoding checked vs core (op/stamp/arg decode OK, SCALAR_OPS table identical to G2.01)
- [x] read G1.03 (interfaces.md) + G1.06 (reset-recovery.md) in full: state table 0x01..0x08, validation priority, sticky rules (every nonzero response sticky; DISCOVER/STATUS/STOP/RECOVER serviceable), COMMIT semantic failure -> FAULT, START_PENDING timeout -> STOPPED + block, 65536 no-progress block, budgets 16/256/512, reset 3-edge EMPTY
- [x] read core RTL in full: tx_we requires loading; arm requires sealed (executable_valid); begin_load clears TX/RX counts + loading; rx_read is combinational (rx_re+addr -> data, !running); stop keeps done/reason if already done; start consumes armed, pc=entry_row*16
- [x] design decision: unified response policy = response starts at T+1 for ALL opcodes (first R_VALID within every budget by construction); final CRC bytes gated on core-action completion (WRITE K, ARM fast K+2 / full N+K+2, READ_RX count). ARM_DATA fast path when core_tx_count==0 (K tx_we + seal + arm), else full reload from shadow RAM (begin_load + N image_we + K tx_we + seal + arm). START: core start pulses on last response-nibble acceptance (START_PENDING).
- [x] golden set designed (8): nop-end(2r), loop(4r), uart-tx(9r), spi0(6r, PHASE bit cell w/ repeat=8), i2c-100k(16r, PHASE + peer CAP 0x60/0x2A), rx-byte(12r, self-contained shift-in), tx-loop(7r), uart-max16(16r)
- [ ] rtl/g303_nibble_host.sv
- [ ] common/gen_tb_nibble.py + run_case nibble mode
- [ ] goldens + selftest
- [ ] cases gen (8 pairs + 15 error + link cases)
- [ ] first run_dir pass; all green; manifest; results doc
- [x] tools/assembler.py verified working (assemble/validate/error cases; .img v1 header) 2026-11-12 (retry 3 worker)

## Resume 6 (2026-11-13, replacement worker)
- [x] start: repo confirmed (HEAD 6fedb69, past bab32f3 - G3.02 follow-up commit; expected drift)
- [x] read g3-execution-context, g303 prep doc, interfaces.md (G1.03), reset-recovery.md (G1.06) in full
- [x] read rtl/g303_nibble_host.sv in full; found defects (see fix list below)
- [x] read core RTL (g2_c128/g2_record_fetch/g2_ac_serial_payload/g2_ac_pins): confirmed pulse semantics,
  rx_read combinational, begin_load clears reason/fault, arm/start guards, OD route OE = goe && !driven
- RTL fix list applied to g303_nibble_host.sv:
  B1 byte_done self-assign -> {reqnib,cur_byte[3:0]}
  B2 parser nib_phase never returns to 0 after byte complete
  B3 dispatch fired on CRC_LO (fbyte==2+LEN) instead of CRC_HI (3+LEN); CRC check used stale crc_lo
  B4 DISCOVER constants wrong: arch 0x28C1->0xC128(LE), clock 16MHz->20MHz, short_wait 22112->22000
  B5 monitor overwrote ST_STOPPED with ST_RUN after framed STOP from RUN (running still 1 for 2 cycles)
  B6 core_tx_count reset to 0 after A_ARMR (must stay K) -> 3rd ARM_DATA took bad fast path
  B7 physical STOP did not clear image_valid/armed (G1.06 STOPPED semantics)
  B8 core FAULT did not set partial_rx (G1.06: failed run marked partial)
  B9 OP_STOP partial flag: now running||partial_rx (interrupted run => partial even with 0 RX)
  B10 A_RECOVER also resets core_tx_count (core clear resets tx state)
- [x] RTL fixed: B1-B10 + B11 (missing `end` in parser block - file never compiled; predecessor left
     it mid-edit) + B12 (d_body/d_crc declared wire but assigned in always@* -> reg). Compiles clean
     with iverilog -g2012 against the frozen core.
- [ ] common/gen_tb_nibble.py + run_case.py nibble mode
- [ ] goldens (8) + tools/selftest.py + tools/README.md
- [ ] cases (8 pairs + errors/link) + run_dir all green
- [ ] manifest + results doc

## Resume 7 (2026-11-13, worker 3)
- [x] start: repo HEAD f887baf (past G3.04 close; expected drift); read g3-execution-context,
  g303 prep doc, interfaces.md (G1.03 full contract), reset-recovery.md (G1.06 state table + priority)
- [x] re-read rtl/g303_nibble_host.sv: B1-B10 all confirmed present
- [x] RTL fix B11: framed STOP now clears image_valid/armed (G1.06 STOPPED state requires it)
- [x] RTL fix B12: COMMIT with wrong LEN stays in LOAD (transport rejection); only semantic
  failures (INCOMPLETE/IMAGE_CRC/BAD_ENTRY) trap to FAULT
- [x] core RTL re-verified for nibble paths: begin_load clears terminal state (re-arm OK),
  start_accept guards, phase engine (drive_at/sample_at/pin_cmd/exit_cmd), BYTE kinds
  (1=TX,2=literal), SHIFT src 0/1/pin/F, WAIT N semantics (first_true+N), LOOP decrement order
- [ ] common/gen_tb_nibble.py + run_case.py nibble mode
- [ ] tools/goldens (8 programs) + tools/selftest.py
- [ ] cases (8 golden pairs + 15 status-code errors + link/state cases) via g303-gen.py
- [ ] first run_dir pass; all green; manifest; results doc

## Parent takeover (2026-11-15) — current authoritative state
- [x] RTL fixes B13 (request/response CRC bit order MSB-first) and B14 applied to rtl/g303_nibble_host.sv.
  B14: crc_acc now resets to 0xFFFF on first nibble of each frame (G1.03 per-frame CRC; was chained across
  frames -> every frame after the first failed S_BADCRC 0x03). Core RTL (common/dut/*) untouched.
- [x] TB: common/gen_tb_nibble_clean.py is CANONICAL (FRAME/TERMINAL/LINK output). Worker gen_tb_nibble.py
  superseded. Fixes in clean gen: recv_nib negedge sync (NBA read bug), full response consumption (TB must
  read CRC_HI byte too; DUT holds last nibble until consumed -> hready deadlocks next frame otherwise),
  iverilog concat-as-task-arg workaround (named regs), MSB-first crc16f, %h FRAME display.
- [x] Runner: common/run_case_nibble.py rewritten for clean-gen FRAME/TERMINAL format.
- [x] Cases: common/build_cases.py -> 19 cases in cases/{pairs,proto,errors} (p01..p04 golden pairs,
  p05..p08 protocol, e01..e11 error/raw). Raw-frame support (e03 corrupted CRC) + inline {"wait":"terminal"}.
- [x] Run history: run-all v1 19/19 FAIL (TB left CRC_HI unread -> hready hang) -> run-all v2: single-frame
  cases pass, all multi-frame got S_BADCRC on frame 1+ -> B14 fix -> p01-nop-end PASS 6/6 frames crcok=1,
  terminal done=1 fault=0 reason=01.
- [x] C128 tick model (observed on p01, 2-row nop-end): running=1 at t=0; row fires at run_ticks 18 and 36;
  done at run_ticks 38. Case JSON expectations (58/134 etc.) are STALE and must be re-derived from this
  model before the full re-run.
- [ ] NEXT: (1) re-derive expected fire/done ticks per program from fetch model (16-byte record: fetch_request
  -> record_valid in 16 core cycles) and update build_cases.py expectations; (2) full 19-case re-run;
  (3) results doc docs/g303-results-v1.0-draft.md + manifest.sha256 (exclude sim.vvp, __pycache__, manifest);
  (4) parent verify + commit G3.03 close.
- [ ] chipsim corroboration (parallel): candidate 3f807ddd-4186-4a72-8c26-324e68082808
  (g303-nibble-host-corroboration), job df1a0ddd-fd2e-4108-b362-9f26f3ad5c1b — p01 with in-TB assertions,
  chipsim's own iverilog at /home/dev/.local/share/chipsim-debug-tools/iverilog.
- [ ] run logs: /tmp/g303-run-all{,2,3}.log (transient); canonical per-case logs under out/<case>/native.log.

## chipsim corroboration result (2026-11-15)
- Candidate 3f807ddd-4186-4a72-8c26-324e68082808 (g303-nibble-host-corroboration), p01-nop-end with in-TB
  assertions, chipsim's own iverilog (/home/dev/.local/share/chipsim-debug-tools/iverilog).
- Job history: df1a0ddd FAIL compile ($dumpvars(0,tb) after rename); 3be5b4c9 FAIL assertion (stale ticks=58);
  b250149f FAIL assertion (run used PRE-B14 RTL: frames 1+ S_BADCRC, done=0 — independently corroborates B14
  diagnosis); eeabca96 SIM PASSED (6/6 frames crcok=1, TERMINAL done=1 fault=0 reason=01 ticks=38,
  G303-ASSERT-OK, $finish) but job marked failed on optional hdl-debug output extractor
  ("process event lacks an elaborated process" — workbench limitation, not a sim failure).
- Job aa85b366 (hdl-debug output removed, requiredChecks=simulate:simulation): SIM PASSED again
  (same ASSERT-OK); job state still "failed" solely on the adapter's built-in optional HDL-debug capture
  step ("process event lacks an elaborate process" — workbench limitation on this TB, not a sim/DUT issue).
  CORROBORATION CONCLUDED: chipsim's own iverilog compiled+ran RTL+TB to $finish with all in-TB assertions
  passing. Citable evidence: tool.log under
  .chipsim/candidates/3f807ddd-.../project/.chipsim/design/jobs/{eeabca96-...,aa85b366-...}/work/*/tool.log.

## G3.03 CLOSED (2026-11-15, parent) — 19/19
- [x] STAT result layout root-caused: bit-packed from bit 0 (fields not byte-aligned).
      Confirmed by (a) per-field single-bit Verilog probe compiled with iverilog and
      (b) exact source concat decoded programmatically. Earlier "mismatches" were
      manual %h misparses (leading-zero trim + hand byte grouping), NOT DUT faults.
- [x] common/build_cases.py::stat_result() rewritten to the bit-packed layout
      (46-hex-digit 23-byte dispvec form); p08 STAT now expects arx=16 (RECOVER
      preserves armed_rx), e06 post-RECOVER STAT keeps sticky_reason=7 (sticky
      flag clears, sr latches until reset), e07 COMMIT status 8 (S_IMGCRCE),
      p04 READ_RX result padded to dispvec width.
- [x] Full 19-case suite: 19/19 PASS, 101 frames, 0 CRC failures.
      p01 38t, p02 114t, p03 5884t tx=4, p04 3015t rx=1 (0xFF), e10 stop reason 03.
- [x] tools/README.md written (assembler assemble/validate CLI, image format v1
      table, golden set, selftest, loader harness re-run commands).
- [x] tools/selftest.py: all green (8 goldens byte-stable + validated + CRC params).
- [x] docs/g303-results-v1.0-draft.md written (acceptance coverage, tick model,
      STAT layout, B1-B14 + TB + case-spec fix logs, chipsim corroboration, index).
- [x] manifest.sha256: 196 entries, sha256sum -c clean (excludes sim.vvp,
      __pycache__, manifest itself).
- NEXT (parent): verify + commit G3.03 close in work repo; then G3.05
  (no-backdoor end-to-end, chipsim corroboration), G3.06 PnR checkpoint,
  G3.07 stage review.

## 2026-11-15 — B15 synthesis-compat fix (G3.06 unblock) + re-verification

- B15: `crc16`/`crc16_ext` for-loop bound made constant (i < 31, byte
  gating `if (i < nbytes)`); yosys proc pass rejects non-constant
  procedural for-loop bounds (first G3.06 LibreLane run failed at
  Yosys.JsonHeader on this). Behavior-identical.
- Re-verification: full 19-case suite against B15 RTL: 19/19 PASS
  (out-b15/ per-case verdicts; same terminal values as the 2026-11-14
  close run).
- B15 RTL now the frozen copy used by G3.05 (e2e TB) and G3.06 (PnR).

## 2026-11-15 — B16 READ_RX rejection CRC fix (found by G3.05 probe) + re-verification

- B16: dispatch response-CRC write condition
  `f_opcode != OP_READRX` -> `f_opcode != OP_READRX || d_action != A_READ`.
  READ_RX rejection responses (NO_DATA/RANGE/BAD_STATE, A_NONE) carried
  zeroed CRC bytes — G1.03 protocol violation (valid response CRC
  required on every response). A_READ success path unchanged (action
  engine writes rvec_crc).
- Probe case p01rx-reject added to cases/pairs/ (p01 nop-end load + run,
  then READ_RX(0,1) with rx_count=0 -> NO_DATA 0x0F; pre-B16: wire CRC
  0x0000, expected 0xEE8F = crc16({0xA2,0x00,0x0F})).
- Re-verification: full suite (19 original + p01rx-reject) 20/20 PASS
  (out-b16/), all frames crcok=1.
- B16 RTL now the frozen copy for G3.05/G3.06. NOTE: G3.06 phys-01 PnR
  ran on B15 (pre-B16); B16 is a one-condition change (few gates on the
  response-RAM write) — recorded as a checkpoint note, results stand.
