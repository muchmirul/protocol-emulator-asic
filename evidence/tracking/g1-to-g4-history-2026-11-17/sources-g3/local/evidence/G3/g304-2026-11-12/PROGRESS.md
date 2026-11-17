# G3.04 worker progress (durability log)

- 2026-11-12 start: repo bab32f3 confirmed; read docs/g3-execution-context.md + docs/g304-pin-timer-buffer-crossing-analysis-v0.1-draft.md (full).
- 2026-11-12: studied G3.01 harness (common/gen_tb.py, run_case.py, run_dir.py), f2/f3 case patterns, DUT RTL (g2_c128.sv, g2_ac_pins.sv, g2_ac_serial_payload.sv, g2_record_fetch.sv).
- 2026-11-12: common/ copied into evidence dir; f2lib.py copied. Case set designed: 38 cases (9 pin, 13 timer, 3 gate, 13 buffer).

- 2026-11-12: harness extended (gen_tb.py: set_config step, at/at_rt probes with pin_value/pin_oe/raw, PINSTATE pre/term/term2; run_case.py: PINSTATE + per-probe pin expect).
- 2026-11-12: 40-case set designed & generated (g304-gen.py): pins 9, timer 15, gate 3, buffer 13.
- 2026-11-12: tick model pinned via G3.01 calibrations (row i @ Now=19+19i; due expiry D+1; limit L; gate B+limit; missed B+dur+1; tb_event t=X visible from Now=X+2) — verified by t05=66, g01=63 exact.
- 2026-11-12: iterations: TABS/TEVT base fix (t03/t04), WAIT arg-max -> 0x13 (cond code 31=x), limit-stays-armed semantics (t10 0x11@58, t14/t15 added), LSET cap 16 (b04/b11 restructure), b13 RX pointer + bit-serial 0x5A.
- 2026-11-12: FIRST-PASS (post-fix): pins 9/9, timer 15/15, gate 3/3, buffer 13/13 = 40/40 GREEN.
- 2026-11-12 (retry 3, new worker): resumed. Confirmed harness working (_x/xA f3-gpio-all-high pass with probes + PINSTATE). Read g3-execution-context.md + g304 prep doc in full; read DUT RTL (g2_c128, g2_ac_pins, g2_ac_serial_payload, g2_ac_scalar_decode), assembler, G3.01/G3.02 case patterns. Key pins: fault -> ALL pins released (requested_oe=running?goe:0), route regs held; WAIT N is 14-bit (max 16383, not 65535); limit is run-wide deadline until TCLEAR (residual limit faults after WAIT success); TABS tick<=Now -> 0x13 at fire; due expiry Now>D -> 0x13; calibration: row i fault -> ticks=19*(i+1).
- 2026-11-12: final case set 36 (f-pin 9, f-timer 11, f-gate 3, f-buffer 13). Extended gen_tb.py with set_entry host step. Writing builder now.
- 2026-11-13 (close-out worker): RESUME. Read context + prep docs; verified state: round-2 harness (gen_tb 18:41 set_entry, run_case 20:04 embedded-probe check) broke pins (5/9) & f-pin (2/9); gate 3/3 (07:55), timer 15/15 (11:16), buffer 13/13 (17:32) predate round-2. Preserved incident evidence in harness-incident-2026-11-13/ (round-2 files + diff + 20:56 pin verdicts). REVERTED common/ to g301 clean copies (byte-verified, dut/ untouched); deleted f-pin f-timer f-gate f-buffer _x __pycache__ (f-* set DISCARDED per parent). STOP-FLAG TRIGGERED: pins/p01 + pins/p09 use host op set_config (absent in clean harness); p02/p03/p05-p08 use at_rt probes + embedded pin expects (clean harness: wt== probes only, no PINSTATE). Running families now; will flag to parent before pin fix.
- 2026-11-13 (close-out worker): families re-run on reverted (g301-clean) harness: timer 15/15 PASS, gate 3/3 PASS, buffer 13/13 PASS, pins 1/9 (p04 pass; p01/p09 gen_tb KeyError 'set_config', p02/p03/p05/p06/p07/p08 gen_tb KeyError 'at' on at_rt probes; p04 pin_term expect silently unenforced by clean checker). Crossing inventory greps re-verified: none internally (single 50ns domain), section 5 appended to crossing-inventory.md. FLAG SENT to parent: pins family cannot run on clean harness (round-1 features required); options A (restore round-1 harness, backup in harness-incident-2026-11-13/) / B (spec rewrite) / C.
- 2026-11-14 (close-out worker): PARENT DECISION = Option A (restore round-1). Restored round-1 into active common/ (gen_tb 11207B sha cde5dac7a1af4447, run_case 9836B sha b9c8f342bd44d64e; dropped ONLY round-2: set_entry branch + embedded-probe check; kept set_config/at_rt/PINSTATE/pin_* expects). Delta documented: harness-incident-2026-11-13/diff-round2-vs-round1-restored.txt (2361B) + diff-g301-clean-vs-round1-restored.txt (7282B) + incident README section 'Round-1 / round-2 delta'. Re-running all 4 families on restored harness; then p08 anomaly verification (VCD + stimulus + pinned semantics).

- 2026-11-14 (parent inline close-out): Option A executed — common/ verified
  byte-identical to round1-reconstructed (round-2 set_entry + embedded-probe
  check absent). All 4 families re-run on round-1 harness: pins 9/9, timer
  15/15, gate 3/3, buffer 13/13 = 40/40 GREEN.
- 2026-11-14: p08 case-spec bug fixed (probe-1 pin_oe 0x0F->0xFF, raw 0xFF->
  0x0F per decoded image + verified DUT state); g304-gen.py fixed, regenerated
  (only p08 changed), pins re-run 9/9.
- 2026-11-14: docs/g304-results-v1.0-draft.md + manifest.sha256 (330 entries,
  sha256sum -c 330/330 OK) written. G3.04 ready for parent commit + v1.0
  promotion at stage close.
- 2026-11-14 (close-out worker, final): independent p08 verification closed (stimulus decode via frozen RTL gpio_pin=arg[2:0]/value=arg[3]/oe=arg[4] -> gvalue=0x0f, goe=0xff; probe@rt=170 observed 0x0f/0xff/0x0f; VCD raw_pins 0xFF->0xEF->0xCF->0x8F->0x0F->release all consistent; DUT correct, case expect was the bug). p08 spec fix + g304-gen.py fix + pins re-run (9/9) + results doc + manifest were applied by parent inline (05:17-06:46). Re-generated manifest.sha256 to cover parent's 07:00 PROGRESS append (330 entries, sha256sum -c verified). G3.04 close-out complete.
