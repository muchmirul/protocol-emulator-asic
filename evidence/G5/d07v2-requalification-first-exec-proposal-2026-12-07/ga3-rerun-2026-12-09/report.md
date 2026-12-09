# D07-v2 GA3 requalification — single native run (attempt bundle) — 2026-12-09

**Attempt:** `ga3-rerun-2026-12-09` — one immutable, uniquely identified attempt bundle.
**Run card:** `../ga3-next-run-proposal-2026-12-09.md` (owner grant 2026-12-09 "do all the recommended").
**Governing contract:** `../advisor-evidence-contract-review-2026-12-09.md` §3 (attempt bundle) + T5 record requirements + §4 (named bench gap).
**Single guarded native run — executed once, no retry, no push, no C3, no combined-attempt spend.**

## 1. What changed in the bench (Phase A)

Copied frozen `tb.sv` (SHA `87174acf...`) into this bundle and modified the COPY only
(frozen measurement dir untouched). The modified bench SHA is
`f358bf7e2c3092b7d46f06f75f4d96b1dbd7ffca7d387a713365685132c7477e`. Changes (additions only;
all original `$display` lines, stimulus, and timing are byte-unchanged):

1. **$dumpfile/$dumpvars** — path repointed to this bundle's `trace.vcd`; the dump list is
   extended with `tb.running tb.done tb.fault tb.clk tb.run_ticks tb.consumed_tx tb.rx_count`
   (all 16 original dumped signals kept, same order first). VCD is now complete for T5.
2. **Sequenced event ledger** (`ledger.log`) — one `always @(sig)` monitor per dumped signal
   (23 signals), each writing `EVT <ev_seq> ps=<time*1000> tick=<time/50> <sig>=<value>` to a
   `$fopen`'d fd. `ev_seq` is a global monotonically increasing sequence (1..191785).
   X/Z values are explicit in the `%b` fields. This is the independent record reconciled
   against the VCD (continuity/coverage proof).
3. **Clock facts** (`t5-facts.log`, T5 START/END) — timescale `1ns/1ps`, clock origin 0 ns,
   period 50 ns (`reg clk=0; always #25 clk=~clk;`), observed first/last clock edge (ps),
   edge count.
4. **T5 key events** (`t5-facts.log`, ps-timestamped, same-attempt) — RUNNING rise, RUNSTART
   (negedge-observed, co-located with the original log line), ALERT rise (source `uo[7]`),
   terminal done/fault rise (which + reason), WAITEND (wt guard separate from run_ticks core
   ticks; tx; rx; reason; exit cause), T5 END before `$finish`. No new stdout lines: all new
   records go to `ledger.log` / `t5-facts.log` (r1's log parser requires the original stdout
   line set to be exact).
5. `$fclose` of both fds immediately before `$finish` (writer completion).

## 2. Compile + run (Phase B)

| step | command (cwd = this dir) | rc |
|---|---|---|
| compile | `/home/dev/.local/bin/iverilog -g2012 -o sim.vvp tb.sv g303_nibble_host.sv g2_c128.sv g2_record_fetch.sv g2_ac_pins.sv g2_ac_scalar_decode.sv g2_ac_serial_payload.sv` | **0** (stderr empty; `compile.log`/`compile.stderr` recorded) |
| run (once) | `/home/dev/.local/bin/vvp sim.vvp > run.stdout 2> run.stderr` | **0** (`run.stderr` empty) |

**Deviations from the run-card compile command (recorded, source not modified):**
- `-g2012` added: the pinned D07-v2 DUT uses SystemVerilog size casts
  (`16'(...)`, `10'(...)`) which iverilog 12.0 only accepts in SV mode. Without it the pinned
  source does not elaborate (9 errors, rc=9). This is a compile-mode flag, not a source change.
- The DUT elaborates to a 6-file module set: `g303_nibble_host` instantiates `g2_c128`, which
  instantiates `g2_record_fetch`, `g2_ac_pins`, `g2_ac_scalar_decode`, `g2_ac_serial_payload`.
  All five core files are copied from `candidates/d07-v2/src/` and SHA-pinned in
  `run-manifest.json source.dut_sources`. `tt_um_g3_c128_256.v` (the candidate's own testbench)
  is not part of the DUT and was not used.
- `native.log` is a byte-identical copy of `run.stdout` (vvp stdout IS the bench log stream);
  the two SHAs are equal and both are recorded in the manifest.

## 3. Run manifest

`run-manifest.json`: run_id `ga3-rerun-2026-12-09`, acquired_at `2026-12-09T07:19:10Z`,
completed_at `2026-12-09T07:19:14Z`, **writer_complete: true** (last VCD timestamp marker
4186600000 ps == `$finish` time in native.log), full source/bench/scenario/tool pins,
compile+run argv, cwd, and all raw artifact SHAs + rc=0.

## 4. Ledger/VCD reconciliation (continuity/coverage proof)

`reconcile_bundle.py` (SHA `1256ff7d...`, pinned in the manifest) → `reconciliation.json`:

- **191,733 signal/timestamp pairs match** across the 23 dumped signals; **0 value mismatches,
  0 VCD-only (ledger gap), 0 ledger-only (VCD drop)**. Verdict: RECONCILED.
- **46 same-tick conflicts** (explicitly counted, contract §3.5): 45 on `uo` + 1 on
  `raw_pins` — the monitor sees two bit-changes in one timestep (e.g. `uo` 00000000→00100000
  at ps=975000, ledger EVT 69/71) while the VCD records the final value only; in every case
  the VCD value equals the last ledger value at that ps. Not failures.
- **X/Z explicit:** the #0 initial state is recorded per signal (running/done/fault/run_ticks
  LSB/consumed_tx LSB/rx_count LSB = x; all DUT combinational pads defined: uo=0, pin_oe=0,
  raw_pins=11111111). 6 ps=0 ledger init events (pin_value/uo/pin_oe/rnib/alert/raw_pins)
  match the VCD #0 state exactly; no transition values are x/z after initialization.
- **$finish-timestep ordering nuance (documented, not hidden):** in the $finish timestep the
  main initial (T5 END + `$finish`) and the clock-facts always block are woken by the same
  negedge; the observed order was ledger clk monitor (final edge EVT 191785 present) → main
  initial writes T5 END (facts block not yet run, so T5 END carries the previous edge,
  4186575000 ps) → `$finish`. **Both VCD and ledger are complete through the final edge**
  (`streams_complete_through_finish: true`); only the T5 END facts observation lags by one
  edge. This is an observation-ordering nuance of one monitor, not a dump gap.
- seq integrity: 191,785 EVT lines, ev_seq 1..191785 strictly increasing, 0 unparsed lines.

## 5. Tick alignment

`tick-align.json` — model: timescale 1ns/1ps, origin 0 ns, period 50 ns; negedge ps =
tick*50000, posedge ps = tick*50000+25000. **All key events align (all_align: true):**

| event | tick | ps | anchor | check |
|---|---|---|---|---|
| RUNNING_rise | 1124 | 56225000 | posedge | ps == 1124*50000+25000 ✓ |
| RUNSTART (log) | 1125 | 56250000 | negedge | ps == 1125*50000 ✓ (matches ledger running=1, clk=0) |
| ALERT_rise | 23661 | 1183075000 | posedge | ✓ |
| TERMINAL_fault_rise | 23661 | 1183075000 | posedge | ✓ |
| WAITEND (log) | 23662 | 1183100000 | negedge | ✓ (wt_guard=22539 separate from run_ticks=22537) |
| $finish | 83732 | 4186600000 | negedge | ✓ (bench waits @(negedge clk) before $finish) |
| clock first edge | — | 25000 | posedge | ✓ (25 ns) |
| clock last edge (ledger+VCD) | 83732 | 4186600000 | negedge | ✓ (== $finish ps) |
| clock last edge (T5 END facts observation) | 83731 | 4186575000 | posedge | ✓ (one-edge lag, §4 nuance) |

## 6. T5 facts (same-attempt, timestamped)

From `t5-facts.log` (corroborated by the independent ledger):

- timescale 1ns/1ps; clock origin 0 ns; period 50 ns; first edge 25000 ps.
- **RUNNING rise** ps=56225000 (single 0→1; single 1→0 at 1183075000 → uninterrupted RUN,
  unique fresh RUN interval [56225000, 1183075000] ps).
- **RUNSTART** log tick=1125 = ps 56250000 (negedge observation of the running rise).
- **Release/enable state:** ena constant 1 (0 transitions; "stable up"); rst_n single 0→1 at
  400000 ps (reset release); pin_od_mode single 0→3 at 6375000 ps (I2C open-drain enable).
- **Terminal transition:** fault 0→1 at ps=1183075000 (reason=0x11 WAIT-limit expiry; the
  fault value at rise time reads 00 — reason settles on the same cycle); **done never rises**
  (only x→0) → no competing terminal cause; fault 1→0 at 1183475000 is the post-STOP clear.
- **ALERT rise** ps=1183075000, source `uo[7]` (= up ? (fault||sticky||link_blocked) : 0);
  same ps as the fault rise; alert falls 1→0 at 1183475000 (post-STOP clear).
- **WAITEND** ps=1183100000 (tick 23662): wt_guard=22539 (guard only), running=0, done=0,
  fault=1, run_ticks=22537 (core ticks, kept separate), tx=1, rx=0, reason=0x11, exit=fault.
- **T5 END** ps=4186600000 (tick 83732): 167,463 clock edges observed by the facts block
  (167,464 including the final edge recorded by the ledger/VCD — §4 nuance).

## 7. Checker outcomes (pinned tools, first results)

Tools (SHAs): r1 `preflight_capture_r1.py` = `ef803601...` (pinned), r2 `check_gapA_d07v2_r2.py`
= `79c14f98...` (pinned). Interpreter `/usr/bin/python3` (as in psaw_checker).

1. **r1** (pinned invocation `--trace trace.vcd --log native.log --scenario scenario.json
   --out r1-verdict.json`): **rc=0, PREFLIGHT ACCEPT, 0 reasons.** RUN window from the VCD
   uo[6] waveform = [56225000, 1183075000] ps; signal identity, timescale, markers, fixture
   landmarks (n=22, STOP=frame 20, STATUS=frame 21) all OK.
2. **r2 --mode control** (pinned invocation `check_gapA_d07v2_r2.py <bundle> r2-verdict.json
   --mode control`): **rc=1, 27/29.** All pre-STOP predicates pass (W1–W7: unique peer-driven
   SCL OE release T*=83075000 ps, ALERT−T* = 1,100,000,000 ps = **22,000×50 ns exactly**,
   continuity over (T*,ALERT), peer released at ALERT, stretch held to fault (0 STRETCHEND,
   1 PEERABORT); BD1/BD2 WAITEND bench-debug; T5 WAITEND.ticks = ALERT tick rel + 1; T2 STOP
   accepted; P1–P3 post-STOP STATUS STOPPED; T6a pin released; I1 E_rel=537=T*+1). The 2
   failures are **the control-mode B17-observed post-STOP value assertions**:
   - C1: expects execution_reason 0x11 retained through STOP (B17) → **observed 0x03
     (HOST_STOP)** — the D07-v2 source-based prediction (g2_c128.sv:383-385: accepted
     off-run framed STOP clears fault, sets reason 0x03).
   - C5: expects pin-probe alert=1 (B17 sticky) → **observed alert=0** — the D07-v2
     source-based prediction (alert = fault||sticky||link_blocked; fault cleared by STOP).
   These are mode-specific assertions encoding the B17 baseline, not DUT failures: r2's own
   documentation designates `--mode candidate` for D07-v2 captures (post-STOP values
   recorded, not asserted).
3. **r2 --mode control replay vs the frozen B17 capture** (tool qualification per r2's header;
   read-only on the frozen dir, outputs in `r2-replay-b17-control/`): **rc=0, 29/29 PASS** —
   the pinned r2 reproduces its qualified behavior on the saved B17 GA3 capture.
4. **r2 --mode candidate vs this bundle** (supplemental, clearly not the pinned invocation;
   outputs in `r2-candidate-supplemental/`): **rc=0, 29/29 PASS.** Post-STOP values recorded:
   reason=03, sreason=00, flags=08, elapsed_RUN_cycles=22537 (= WAITEND.ticks), pin probe
   alert=0 — all matching the D07-v2 source-based predictions.

## 8. Contract satisfaction (attempt bundle + continuity + alignment + T5 facts)

Per the advisor's contract §3 + T5 requirements:

1. **Exact pins + argv/cwd + raw + manifest pairing to one acquisition/completion** — SATISFIED
   (run-manifest.json; all SHAs in §9).
2. **Complete raw dump through the independently logged finish** — SATISFIED (writer_complete:
   last VCD marker == $finish ps; final clk edge in both VCD and ledger).
3. **Intact dump scope + writer completion + enable/disable/reset history + strictly earlier
   seeds** — SATISFIED (rst_n/ena/pin_od_mode transition history in the ledger; #0 initial
   state incl. X recorded; monitor is change-sensitive incl. X→defined).
4. **Continuity/coverage proof, independently checkable, reconciled with the VCD** — SATISFIED
   (191,733/191,733 matches; 0 gaps both directions; clock-only sentinel not relied upon).
5. **X/Z, ordering, same-tick conflicts, gaps explicit** — SATISFIED (X initial states
   recorded; 46 same-tick conflicts counted and resolved; $finish-timestep ordering nuance
   documented; no unexplained gaps).
6. **Missing/ambiguous => NOT ADJUDICATED** — the only nuance (§4) is documented and does not
   touch any T5 fact (all T5 key events precede WAITEND; the lag concerns the last
   clock-edge observation at the simulation boundary).
7. **T5 record requirements** — SATISFIED (§6): timescale/origin/period + observed edges;
   same-attempt timestamped RUNNING rise, RUNSTART, release/enable state, terminal + ALERT
   source, WAITEND sample time/exit cause/core ticks; tick indices labeled as such;
   WAITEND.wt (22539, guard) kept separate from WAITEND.ticks (run_ticks=22537).

**Assessment: the bundle satisfies the advisor's evidence contract (attempt bundle +
continuity + alignment + T5 facts).** With the contract's adjudication rule applied —
uninterrupted RUN (single fresh running 0→1 / 1→0 interval), stable up (ena constant, single
reset release), unique fresh expiry (exactly one ALERT rise, ALERT−T* = 22,000×50 ns exact,
WAITEND fault=1 reason=0x11, WAITEND.ticks = ALERT tick rel + 1), and no competing terminal
cause (done never rises; the only other terminal-shaped transition is the post-STOP fault
clear) — all established from independently checkable same-attempt evidence, then exact
modulo/quotient timing applied: **candidate T5 (pre-STOP per-wait expiry) is established on
the D07-v2 run** (T*=536 rel, E=537=T*+1, L=22537; exact 22,000-edge bound). Post-STOP
observations (reason 0x03, alert 0) match the D07-v2 source-based predictions and are
recorded (candidate mode), not asserted. G5.03 closure (D07-v2 install + test) can reuse
this bundle per the run-card.

## 9. SHAs (all in this bundle unless noted)

| artifact | SHA256 |
|---|---|
| tb.sv (instrumented bench) | `f358bf7e2c3092b7d46f06f75f4d96b1dbd7ffca7d387a713365685132c7477e` |
| tb.sv (frozen original) | `87174acfd9a097733714470e618422464c659bca81e119b167fcb5b52923d053` |
| g303_nibble_host.sv (D07-v2 DUT, primary) | `5a3ece45a9954836cceaf5a3e72e8682db4b9483aa0121d9c33fe9b76351a2c6` |
| g2_c128.sv | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` |
| g2_record_fetch.sv | `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7` |
| g2_ac_pins.sv | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` |
| g2_ac_scalar_decode.sv | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` |
| g2_ac_serial_payload.sv | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| scenario.json (pinned stimulus) | `d91c33d830edfe84a5903c70d18d7574431ec7d264b228d45315854cc405a63a` |
| preflight_capture_r1.py (r1) | `ef80360100a7d859ce05acea587fb243c51774d49d87928f1345c13f207e298a` |
| check_gapA_d07v2_r2.py (r2) | `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776` |
| reconcile_bundle.py (reconciler) | `1256ff7dbfb081053a22144c0ef5b82a6841ec21b060814a2ce6aa9de5679128` |
| sim.vvp (compiled) | `95b7d241b375c012f299e73f37ec183cb289381ee4fe3e51c4cdc69639cc252a` |
| trace.vcd | `372190e2812c40645593e9b0238a5b98769f61a46aa1ad05457b8763a2c3ac81` |
| native.log (= run.stdout) | `514a1f9f3a47cf585247b833573ed83cc0d42c820d4aa8bcd7e0d6ddbfec1285` |
| ledger.log | `07ddb35320db9e29faa9ae46cd332652008289beb8de5049fa91eb43216efdd4` |
| run.stdout | `514a1f9f3a47cf585247b833573ed83cc0d42c820d4aa8bcd7e0d6ddbfec1285` |
| run.stderr | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| t5-facts.log | `f7df51ea33c99a20106b064a821dab7f39b1e114e70789fedd110c7e4c5eeb4b` |
| reconciliation.json | `2da2cc6abe4de489d272c4cc94c049fb1adb9c31b148aa87b87c797ae0448b52` |
| tick-align.json | `a1129fac8d93526844d1b2dd37a2baf7d59fa3515cbb57e24c3742766f5f9cee` |
| r1-verdict.json | `69a2c96a66f03c41e69a05e2d8ac954372f0dbf01861c8f71801f685f37a5577` |
| r2-verdict.json (control) | `000ee0432f86d5843cf98a9405ba089e83af2b0986629a8401899c465f2a76d3` |
| r2-replay-b17-control/r2-verdict.json | `819d16398cba87dba7a56afa1f85468703ad540f8adb78e4decaa255f476de08` |
| r2-candidate-supplemental/r2-verdict.json | `5c225462cb79412e1c718741fa301be8de9c2ab102826bc8c102abb643cb35c4` |
| r1-rc.txt / r2-rc.txt | `0` / `1` (verdict JSONs above; stdout/stderr verbatim in `*-stdout.txt`/`*-stderr.txt`) |

## 10. Missing/ambiguous

- None blocking for the contract items above. The only documented nuance is the
  $finish-timestep observation ordering of the clock-facts block (§4), which does not affect
  any T5 fact or the reconciliation verdict.
- Not performed (out of scope per run-card): push, C3 access, combined-attempt spend, G5.03
  install/test (separate step reusing this bundle), gate move.
