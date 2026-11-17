# G4.04 disk-only evidence audit

Audited the pre-fix evidence snapshot at `/home/dev/protocol-emulator-asic-qwen/evidence/G4/g404-switching-2026-11-17` by reading files from disk after task admission. No git, simulations, checker execution, builder execution, or edits to existing evidence files. Compared RTL bytes with the three neighboring G4 baseline evidence trees. Findings below distinguish actual log evidence from claims and stale source. Parent later confirmed the checker was strengthened after this audit was spawned, explaining the stale verdict mismatch; a builder/reset/pin-expectation repair and rerun are pending. These findings describe the observed pre-fix files, not the moving repair state. Parent confirmed the sparse STATUS layout is real and is not a full 21-bit tick encoding.

## Closure blockers

### 1. Reset coverage is absent (report §1 is false)

`report.md:18` claims “one mid-run RESET (s5)” and the acceptance text requires reset transitions. None of the six stored `scenarios/*.json` has a `reset_mid` item; none of the six `out/*/native.log` files has a `RESETMID` witness. `tb/build_g404.py` also constructs no reset_mid item. s5 tests partial load + STOP and partial load + failed COMMIT + RECOVER, not reset. The TB has only its initial startup reset (`gen_tb_g404.py:525`) and no pin probe during/after that reset. The checker reset comparison (`check_g404.py:140–145`) compares two empty lists and passes, so it does not enforce reset coverage. Add and verify a genuine reset interruption/reload case, or explicitly reopen/de-scope the acceptance claim.

### 2. Stored PASS verdicts contradict the current checker and stored scenarios

Every stored scenario lacks `expect.pins`. Checker line 206 defaults every pin probe to `alert=0`. Logs contain `alert=1` at:

- s3: `p_sto_fault`;
- s4: `p_badcrc`, `p_ooo`;
- s5: `p_ep2`.

Those values are correctly explained by sticky context, but current `check()` necessarily appends errors for them. All three stored `verdict.json` files nevertheless say `pass: true, errors: []`. Therefore the recorded 6/6 PASS is not the output of the current checker + current specs + current logs. Add explicit scenario expectations (do not suppress checks) and regenerate verdicts with a recorded invocation before closure.

### 3. Builder cannot reproduce accepted scenarios

`tb/build_g404.py` is stale relative to the accepted JSONs and logged tests:

- s3 builder omits RX peer `gap=0` (stored spec explicitly sets it, along with bit=174/start_delay=300). Generator default gap=76 recreates the documented +1140 tick mismatch.
- s4 builder line 330 mutates `payload[-1]` of BEGIN and never sets `corrupt_crc`. That is the envelope `val` byte, not a frame CRC byte. Stored accepted spec instead leaves payload valid and sets `corrupt_crc: true`. The builder recreates the documented BAD_PIN_POLICY case, not BAD_CRC.
- s4 builder sends bad-key START `[0,0]`, expects subsequent READY flags=3, then immediately sends a valid START without RECOVER/reload. Actual accepted spec sends `[195,61]`, expects sticky flags=7, RECOVERs, fully reloads/rearms, then enables UART and starts cleanly. Source RTL rejects START while sticky (`g303_nibble_host.sv:351`), so the builder's supposed successful run is impossible as written.
- s6 builder expects RUN flags=3, while accepted spec expects 5; source and log show BUSYRUN sticky + image-valid and armed cleared. Builder omits the I2C READRX after STOP that is present in accepted spec. Its checker would then associate the SPI READRX with the I2C segment and run out of read frames.

Stored source specs and per-output scenario copies agree except for the runner-added `vcd` path. The stale layer is builder source, not those copies. Update builder and demonstrate exact spec reproduction before trusting it as a regression entry point.

### 4. “21-bit run_ticks” STATUS verification claim is false; shipped RTL loses six bits

Actual host `OP_STAT` construction (`rtl/g303_nibble_host.sv:263–269`) packs:

- state(4) at bit 0; flags(8) at 4; reason(8) at 12; sticky_reason(8) at 20;
- dlen(16) at 28; accepted(16) at 44;
- armed_tx(5) at 60; consumed_tx(5) at 65; armed_rx(5) at 70; rx_count(5) at 75;
- run_ticks[4:0] at 80; run_ticks[12:8] at 85; run_ticks[20:16] at 90; zero byte at 95; remaining high result bits zero.

`state` is four bits, causing the nibble shift; this is not a normal byte-aligned STATUS payload. The checker reconstructs those selected tick groups but run_ticks[7:5] and [15:13] are never transmitted. This is a lossy 15-bit selection, NOT a full 21-bit run_ticks field. Concrete disk witness: s1 STATUS frame23 decodes sparse ticks=4377 while adjacent RESPEND and WAITEND show true ticks=29113. s6 frame27 similarly yields 3331 rather than 27971.

Checker decodes fields but compares only state and flags (`check_g404.py:151–160`); reason, sticky_reason, lengths, counters and ticks are not verified. Terminals compare separate DUT debug taps from WAITEND, not wire STATUS ticks. Report §3/§5's “independently verified” 21-bit STATUS and “no B16 defects found” need correction/disposition. This defect is in unchanged baseline RTL; do not silently change hardware and still claim identical revision. Also s6 has one in-run STATUS sample; “run_ticks advancing” is not an external-interface monotonicity check.

### 5. “Across all baseline programs” omits two G4.03 programs

G4.03 `report.md` §2 lists eight I2C programs: i2c100/i2c400/i2crs/i2cstretch/i2cnk/i2cack/i2c100r/i2c400r. G4.04 goldens, builder, and s3 segments omit **i2cnk** (NACK branch) and **i2cack** (single-byte ACK). Its 13 configurations are only 12 distinct image programs (stretch-ok and stretch-TO share an image), whereas prior baselines supply 14 distinct images: 2 UART + 4 SPI + 8 I2C. Add missing programs or make selection and rationale explicit; do not describe the selected sweep as all baseline programs.

### 6. Claimed full artifact manifest is missing

`report.md:154` and PROGRESS claim `manifest.sha256` exists; there is no such file. Hash prefixes printed in report do match the six RTL files, and those RTL files are byte-identical to G4.01/G4.02/G4.03. Full artifact integrity manifest remains absent.

## Other factual corrections

- Frame counts are correct: 70 + 70 + 290 + 56 + 37 + 51 = **574**, all logged response `crcok=1`.
- Run counts are correct: 3 + 3 + 13 + 1 + 1 + 2 = **23** starts and terminals; **22 DONE + 1 designed stretch timeout FAULT**. Run tick values match the constants shown in report/reference builder.
- Pin probe count is **30**, not “11”: 3 + 3 + 14 + 4 + 4 + 2. Pin values in the log are released/high with expected sticky alerts. There are no reset or LOAD/READY transition pin probes.
- s3 table's “+ RECOVER, 11 more runs” is false. Ten runs precede the timeout, then timeout, RECOVER, then **two** read runs.
- STOP/RECOVER clear sticky flag but do not clear sticky_reason: e.g. s4 frame9 still reports sreason=03 with flags=0, frame32 sreason=0d. Report wording that just says sticky flag clears is okay; do not infer all error metadata clears.

## Silent/unverified paths worth making explicit

- Checker parses I2C peer starts/stops, stretch ends, peer aborts and peer completions but does not check their expected counts/content. The comment promising PEERSTART/STOP segment checks has no implementation. Stretch loop only rejects labels not in the segment list; missing/incorrect stretch duration passes that check. CAP for stretch-timeout is not asserted at all.
- UART `stop`/framing-error fields are emitted but not checked; only CAP bytes are compared.
- Generated TB waits up to 60000 ticks for each `peerd_*` then silently moves on; no failure if timeout. Timeout I2C peer can intentionally never set peerd, so the harness should distinguish expected abort from silent missing completion.
- Runner records nonzero vvp stderr but does not force verdict failure on nonzero simulator exit. Checker has no simulator-success/end-of-run marker. Current logs do contain full expected frame/run sets, but a late simulation failure can be hidden by this arrangement.
- Checker exact frame/run count checks are present and useful. Pin `rval`/`val` fields are parsed but not tested, so report should not imply every logged field is independently verified.

## Recommended minimum honest closure

Fix builder/spec/checker consistency; add reset coverage and the two missing baseline images (or explicitly obtain narrower scope); disposition the lossy STATUS layout without claiming an unmodified hardware fix; rerun the corrected acceptance matrix; derive report counts from artifacts; generate the full manifest last. Current logs support substantial successful protocol switching, but not the current unconditional closure claims.
