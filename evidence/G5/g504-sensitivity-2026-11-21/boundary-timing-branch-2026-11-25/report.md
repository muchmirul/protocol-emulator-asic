# G5.04 boundary-timing / branch-path sensitivity — package report

Date: 2026-11-30 (analysis completed 2026-12-01). Scope: **analysis + HDL
simulation on the frozen B17 baseline only**. No gate status change; no new
engineering; no FPGA/Glasgow; no synthesis/STA. Per owner advisor
("fpga chip js") directives of 2026-11-30: work from the five saved captures,
no HDL rerun, preserve failed checker outputs, no new native runs.

## 1. Purpose

Close the G5.04 "raw timing and branch paths" gap with two controlled
fault-injection simulations on frozen B17 (`57c21a7`, 7/7 SHA-256 verified
against `evidence/G4/g407-freeze-20261118/freeze-manifest.json`):

* **BT (boundary-timing)**: peer-driven UART RX phase shift on byte 15,
  transition at the DUT sample/shift edge (PSH=88, zero margin) and one edge
  late (PSH=89), plus a clean baseline (PSH=0).
* **BP (branch-outcome/path)**: one-line DUT core mutant —
  `g2_c128.sv:309` `serial_dir = held_record[111]` → `~held_record[111]`
  (flip the shift direction of the UART RX bit accumulator) in an isolated
  copy (`mutants/g2_c128_bp.sv`), plus a clean twin.

Each case is asserted by an **independent oracle** decoded from the raw pin
trace (`trace.vcd`, `tb.raw_pins[0]`) on a fixed schedule grid, not from DUT
self-report. Every case also carries a negative control (tampered capture →
checker must detect, §7).

## 2. Scenarios (five saved captures, `out/<case>/`)

| case | DUT | peer (pin 0, bit=174, gap=0, sdel=300) | shift_byte | PSH |
|---|---|---|---|---|
| bt-clean | B17 | TXPAT16 | – | 0 |
| bt-at-sample | B17 | TXPAT16 | 15 | **88** |
| bt-one-off | B17 | TXPAT16 | 15 | **89** |
| bp-clean | B17 | TXPAT16 | – | 0 |
| bp-mut | B17 + serial_dir mutant | TXPAT16 | – | 0 |

TXPAT16 = `[00 FF A5 5A 0F F0 81 7E 3C C3 55 AA 01 FE 2D D2]` (16 bytes).
30 scenario items (25 frames incl. one READRX, op 0x22, len 16), UART RX
program (row 4 = PHASE: kind=1, 8 shifts, halves 174/174, dir=0).
All 5 runs: vvp exit 0, lock `evidence/G5/native.lock` held across
compile+run, 0 five-second waits, ≤20 s / ≤512 MiB per invocation.
`run-receipt.json` per case: sources unchanged before/after, mutant flag as
above.

## 3. Independent oracle (grid + committed-value model)

Clock: tick *e* → negedge at `50000·e` ps, posedge at `50000·e+25000` ps
(VCD timestamps are ps).

Fixed schedule (derived from the stimulus/phase grid, not from probes):

* `S_0 = RUNSTART + 300 = 1547`; byte *n* start edge `S_n = 1547 + 1740·n`;
  `S_15 = 27647`. Start edges verified as raw-pin0 falls in the VCD (V3a).
* Peer bit-*k* edge of byte *n*: negedge `S_n + 174 + PSH_n + 174·k`
  (k=0..7; start bit first); stop edge `S_n + 1566 + PSH_n`.
* DUT shift/commit edge for byte *n* bit *k*: `e = S_n + 262 + 174·k`
  (offset 262 calibrated once, §8; cross-checked 128/128 per case, V6).
* **Committed value = pin level at posedge `e−1`** (drive-domain negedge
  `S_n + 261 + 174·k`). Basis — advisor VCD finding, 2026-11-30:
  `observed_pins_g <= raw_pins` is an NBA register, so the DUT shift at
  posedge *e* consumes the pre-NBA value set at the **preceding** posedge
  *e*−1. Advisor verified: preceding-posedge raw matches **all 128 PROBE
  SHIFT samples** in bt-clean/at-sample/one-off; same-posedge raw disagrees
  in six bits of byte 15 at PSH=88 (0xD2 vs 0x69). This checker re-verified
  the same 128/128 in all five cases (V6).
* Capture rule: a peer bit edge at negedge *M* is captured iff
  `M ≤ S_n + 261 + 174·k`, i.e. for byte 15 iff **PSH ≤ 87**.
* Grid discipline (advisor): the probe is a cross-check witness only (V6),
  never the per-sample oracle source; the oracle grid is the fixed schedule.

Oracle decode of byte *n*: bits k=0..7 = level at posedge
`S_n+261+174k`, MSB first. Row assertion: READRX rows == decoded bytes
(identity) or their bit-reversal (mutant diagnostic).

## 4. The 11-tick delta — row-80 (wait_stop) schedule derivation

**Claim (REV-1 oracle, superseded):** PSH-case terminals = 28084 + (PSH−8)
= 28164 / 28165. **Measured (logs):** 28153 / 28154. **Delta: 11 ticks.**

Derivation, anchored at the fixed grid (advisor chain, 2026-11-30, saved
captures; every edge below is grid- or VCD-derived — no probe in the oracle
path):

| step | formula | clean | PSH=88 | PSH=89 |
|---|---|---|---|---|
| last SHIFT edge (byte15 bit7) | `S_15+262+174·7` | 29127 | 29127 | 29127 |
| PHASE retire | `+87` (half-phase tail) | 29214 | 29214 | 29214 |
| first PC-80 probe (cross-check only) | `retire+1` | 29215 | 29215 | 29215 |
| wait_stop record held | `retire+19` (record fetch) | 29233 | 29233 | 29233 |
| stop rise (stimulus grid; VCD last pin0 change) | `S_15+1566+PSH` | 29213 | 29301 | 29302 |
| DUT reads High | `rise+1` | 29214 | 29302 | 29303 |
| WAIT commit | `max(held, read)+2` | **29235** | **29304** | **29305** |
| END (5 rows × 19: push,pad,lit,loop,end) | `+95` | 29330 | 29399 | 29400 |
| **ticks** | `END − (RUNSTART−1)` = `END−1246` | **28084** | **28153** | **28154** |

Matches all three logs (28084 / 28153 / 28154). Cross-checks (measured):
PC-80→PC-96 gap = 21 clean vs 90 / 91 shifted — the +69/+70 localizes
**entirely** to the wait_stop row (PC 80→96); all five downstream row gaps
are exactly 19. PC-96 latches at 29235 / 29304 / 29305 (observed 29236 /
29305 / 29306). VCD stop edges 29213 / 29301 / 29302 = last raw-pin0 change.

**Why REV-1 was 11 high:** REV-1 assumed the clean wait_stop record held at
`PHASE retire + 8 = 29222`, commit `29224` (⟺ delta PSH−8). The record-fetch
pipeline is 19 edges (§8), so held = 29233 and, since the clean stop is read
(29214) *before* the record is held, the hold edge dominates: commit =
29233+2 = 29235. **11 = 29235 − 29224 = 19 − 8**: REV-1 under-anchored the
clean-side fetch delay by 11 ticks. The PSH-side anchor (read+2) was correct
in both revisions. The REV-2 checker derives the terminal from the grid chain
above (V7 `chain:` detail) and asserts consistency with the table constant.

## 5. Boundary witness (V4, BT cases)

V4 gates on **actual raw-pin0 transition timestamps** in the VCD vs the
**expected** bit-edge ticks from the stimulus grid (not a derived margin):
for byte 15, expected edge `S_15+174+PSH+174·k`; each of the 6 bit cells
whose stream value changes (0xD2 = 11010010: k=0,2,3,4,6,7) must transition
at exactly that tick; each of the 2 no-change cells (k=1,5) must be constant;
plus the stop-edge witness (last pin0 change = `S_15+1566+PSH`).

* **bt-at-sample (PSH=88):** expected edges 27909, 28083, **28257**, 28431,
  28605, 28779, 28953, 29127 — all 6 transitions at exactly those ticks, both
  no-change cells constant, stop at 29301 → **8/8 cells OK**. The bit edges
  coincide with the DUT shift edges (`174+88 = 262`, margin 0): each
  transition lands *on* the commit edge, whose value comes from posedge
  e−1 → the DUT latches the **previous** stream position → byte 15 commits
  `[0,1,1,0,1,0,0,1]` = **0x69** = `(0xD2>>1)&0x7F`. Boundary result:
  transition at the sample edge is **lost** (captured ⟺ PSH ≤ 87).
* **bt-one-off (PSH=89):** bit edges one tick past the shift edges (margin
  −1), same lost-bit outcome: byte 15 = **0x69**; stop at 29302.
* bt-clean / bp-clean / bp-mut: V4 not applicable (no shift).

## 6. Verdicts (REV-2 checker, `out/<case>/verdict.json`)

| case | checks | V3 row oracle | byte15 (rows) | ticks (grid-derived) | verdict |
|---|---|---|---|---|---|
| bt-clean | 11/11 PASS | rows == decode | 0xD2 | 28084 | **PASS** |
| bt-at-sample | 11/11 PASS | rows == decode (PSH=88, lost bit) | 0x69 | 28153 | **PASS** |
| bt-one-off | 11/11 PASS | rows == decode (PSH=89, lost bit) | 0x69 | 28154 | **PASS** |
| bp-clean | 11/11 PASS | rows == decode | 0xD2 | 28084 | **PASS** |
| bp-mut | 12/12 PASS | see below | 0x4B | 28084 | **PASS** |

Check set: V0 sources (receipt, unchanged) · V1 vvp exit 0 · V2 frames
(25/25, order, crcok=1, status=0) · V3a start-edge + grid stimulus
(bytes 0..14 == peer data) · V3b row oracle · V4 boundary witness · V5a/V5b
(bp-mut) · V6 calibration (128/128 probe edges on grid, probe bits ==
committed values, PC row order 115 entries, STARTEDGE grid) · V7 terminal
(done=1 fault=0 reason=01 rx=16, grid-derived ticks).

**bp-mut — two separate results (advisor requirement):**
* (a) **Branch rejection** (V3b1): mutant READRX rows vs the clean identity
  oracle — **differ on 8/16 bytes** (0F/F0, F0/0F, 55/AA, AA/55, 01/80,
  FE/7F, 2D/B4, D2/4B; the other 8 are bit-reversal palindromes). Mutant is
  **rejected** by the clean oracle, as expected.
* (b) **Bit-reversal diagnostic** (V3b2): rows == bitreverse(clean oracle)
  **16/16** — the mutation is fully characterized as a pure bit reversal of
  the RX payload (early bytes are palindromes under bit reversal; the 8
  differing bytes are the non-palindromic ones).
* V5a stimulus identity: raw_pins / peer_oe / peer_val / observed_pins_g
  timelines **identical** to bp-clean (expected to match — same stimulus).
* V5b reply payload: READRX payload **differs** from the clean twin in the
  same 8 bytes (expected to differ after altered RX data); both frames
  crcok=1 (the CRC covers the payload; the CRC value itself is not
  separately printed by the TB).

## 7. Negative controls (tampered saved captures, `out/negative/`)

Each control copies one capture into a fresh dir, applies exactly one tamper,
and re-runs the checker. Detection = nonzero exit **and** the expected
targeted assertions fail; recorded per control in `detection.json` +
`verdict.json`. Original run dirs never modified.

| control | source | tamper | targeted failures (recorded) | detected |
|---|---|---|---|---|
| nc-bt-vcd | bt-at-sample | flip raw pin0 at byte15 bit edge k=2 (= shift edge, tick 28257) | V4-boundary, V3b-rows, V6-calibration | **YES** |
| nc-bt-log | bt-one-off | flip READRX result byte 15 in native.log (0x69→0x68) | V3b-rows | **YES** |
| nc-bp-vcd | bp-mut | flip raw pin0 at byte8 bit edge k=2 (tick S8+522) | V3b2-bitrev-diagnostic, V6-calibration, V5a-stimulus-identity (+V3a-stimulus-grid) | **YES** |
| nc-bp-log | bp-mut | flip READRX result byte 15 in native.log (0x4B→0x4A) | V3b2-bitrev-diagnostic | **YES** |
| nc-bp-cross | bp-mut | no tamper; checked with clean identity expectations (`--as-case bt-clean`) | V3b-rows | **YES** |

bp-clean reference staged at `out/negative/bp-clean/` for the V5 lookups.
`ALL CONTROLS DETECTED: True`.

## 8. Calibrated constants (fixed once, cross-checked per case)

| constant | value | basis |
|---|---|---|
| shift/commit offset | 262 | calibrated from PROBE SHIFT on clean baseline; 128/128 in all 5 cases |
| committed-value offset | 261 (=262−1) | NBA `observed_pins_g <= raw_pins` (advisor VCD finding); 128/128 per case |
| half-phase tail | 87 | phase spec: half 174, sample at +87 |
| record fetch | 19 edges | 5 downstream PC gaps per case (96→112→128→144→240) |
| commit latency | 2 edges | PSH WAIT commit = stop read+2; clean = hold+2 |
| rows after wait_stop | 5 × 19 | push, pad, LIT_LOAD, LOOP, END |
| start-accept | RUNSTART−1 = 1246 | ticks counted from accept edge (RUNSTART printed at 1247) |

## 9. Assumptions and limitations

* PSH=87 (the captured side of the boundary; the byte would decode clean) is
  PREDICTED, not observed — it is not among the existing captures; the boundary
  is therefore pinned on the lost-bit side (PSH=88/89) only. No rerun per
  advisor directive — disclosed, not claimed.
* The VCD continues after the last raw pin0 transition (the peer stop edge);
  the stop-edge witness uses that transition (last raw pin0 change), not
  end-of-file.
* The CRC value is not printed by the TB (only crcok); V5b asserts payload
  difference + crcok=1 on both twins.
* `run_ticks` (V7) is a DUT self-reported terminal — kept as a secondary
  assertion; the grid-derived expectation is the primary one, and the row
  oracle (V3b) is independent of both.
* REV-1 (pre-revision) outputs preserved: `tools/check-attempt-1.py`,
  `out/bt-at-sample/verdict-attempt-1.json` (the failing verdict, verbatim).
* Advisor run-21 blockers all fixed in `tools/negative.py`: ps timestamps
  (`50000·tick`), `--transform` removed (replaced by `--as-case`), bp-clean
  reference staged, detection = targeted assertion failures + recorded
  verdicts.
* No change to any gate status; this package is analysis + simulation evidence
  on the frozen baseline.

## 10. Blockers

None.

## 11. Key files

```
tools/check.py                 REV-2 independent checker (grid-derived V7)
tools/check-attempt-1.py       archived pre-revision checker
tools/negative.py              negative-control harness (ps-correct, --as-case)
tools/run.py, gen_tb.py, make_scenarios.py
mutants/g2_c128_bp.sv (+.diff) one-line serial_dir mutant (isolated copy)
sources/                       7 B17 files, SHA-256 verified vs G4.07 freeze
out/<case>/{scenario.json, native.log, trace.vcd, run-receipt.json,
             run.exit, verdict.json, boundary-witness.json (BT)}
out/bt-at-sample/verdict-attempt-1.json   archived failing verdict
out/negative/<control>/{negative-control.json, detection.json, verdict.json}
out/negative/bp-clean/         staged reference
```
