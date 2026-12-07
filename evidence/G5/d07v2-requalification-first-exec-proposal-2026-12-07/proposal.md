# First-execution proposal — G5.04 Gap A 22,000-edge directed per-wait expiry on D07-v2 (2026-12-07, read-only proposal)

**Status: PROPOSAL ONLY. Not a grant. No native execution, no compile, no test, no rerun, no cap change, no RTL or baseline change, no C3, no waiver, no push/disclosure, no release.** Per advisor "fpga chip js" recommendation (2026-12-07) for the first execution of the Path B requalification program. Returned before any grant. Companion pinned oracle: [`check_gapA_d07v2.py`](check_gapA_d07v2.py) (SHA-256 `0751a9986d82824fb99d58f7597724503f7b862253890ea06109ca3c25ba5951`, written but NOT executed against any capture).

## 1. What this run is and is not

- **Is:** one bounded native execution of the existing **GA3 `ga3-gate22k-out-of-bound`** scenario (peer stretches SCL 40000t > the 22,000 per-wait bound → directed limit expiry, fault reason 0x11), with the **D07-v2 candidate RTL** as DUT. First attempt per phase is the record.
- **Is not:** the unspent Gap A **combined-transfer bounded grant** (that grant stays unspent; its fit/oracle/negative-control blockers are unchanged and this proposal does not touch them). Not the GA4 in-bound control (separate, optional, own grant — the B17 GA4 capture is NOT a substitute for a D07-v2 control). Not Gap B, not G5.01, not G4.06 (which is separate per the 2026-12-07 erratum), no baseline change (D07-v2 stays uninstalled; candidate-only evidence).

## 2. Pinned inputs (all verified read-only 2026-12-07)

| input | identity | verification |
|---|---|---|
| DUT compile set (6 files, `candidates/d07-v2/src/`) | `g303_nibble_host.sv` `5a3ece45a9954836…`; `g2_c128.sv` `c36a5bef01152c15…`; `g2_record_fetch.sv` `b06f115ea22895b3…`; `g2_ac_serial_payload.sv` `647f631c7a39e278…`; `g2_ac_pins.sv` `00c2aee19a1d8e23…`; `g2_ac_scalar_decode.sv` `a7c3c95166c83d1d…` (full SHAs in `../d07v2-requalification-prep-2026-12-07/pin-verification.json`) | 6/6 MATCH vs `candidate-source-sha256.json`; re-verify at run time (checklist §5.3) |
| DUT wrapper (not compiled in this flow; tb instantiates the host directly) | `tt_um_g3_c128_256.v` `d205a9e07bcdcb10…` | MATCH |
| Image | `clock-stretch-2026-12-05/images/ga3-gate22k-v2-224B.bin`, 224 B, CRC-16/CCITT `0x805F`, SHA-256 `2779f0883cd7e4c2dc3d3e28bcd3cd88f60c9f5f1cf9da22c46d561eac62b402` | MATCH vs `capture-manifest.json` |
| Scenario | `clock-stretch-2026-12-05/scenarios/ga3-gate22k-out-of-bound.json`, 5087 B, SHA-256 `68ca51c57a34aab756efea17444374687f3f17ad3682f40648484007870a7c57`; 14-row variant image: row 1 LIMITABS→NOP, row 6 stamp bit (E=Now at the SCL-release write), row 7 LIMITEVT 22000 (L=E+22000), row 8 WAIT cond=2, rows 9–13 re-pointed (END reason=1); peer `i2c_st` stretch 40000t | MATCH vs manifest; design per batch-2 report |
| TB generator | `g501 tb/gen_tb_g501.py`, SHA-256 `bfac93652d7464a11fe099caf94f26d1011e18dad4e9dfd75747b6c84611a9d3` | pinned in batch-2 provenance |
| **TB compatibility (new, verified 2026-12-07)** | `g303_nibble_host` module declaration (parameters + full port list) is **byte-identical** between the B17 host and the D07-v2 host | read-only comparison; the pinned TB generator output is therefore compatible with the D07-v2 host without modification |
| Oracle | `check_gapA_d07v2.py` (this directory), SHA-256 `0751a9986d82824fb99d58f7597724503f7b862253890ea06109ca3c25ba5951` | written, parse-verified (CPython `ast.parse`), NOT executed against any capture |
| Envelope (required run-time guard, erratum §5.2 — not established by hashing) | `( flock -n 9 \|\| exit 75; ulimit -v 524288; timeout -k 5 20 <cmd> ) 9>evidence/G5/native.lock`, per native invocation | project envelope, unchanged |

## 3. Execution plan (as granted; 2 native invocations)

Output dir: `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/attempt-d07v2-ga3/<phase>/` (new; the B17 `measurement/` captures are untouched).

1. **Phase A (pure python):** `gen_tb_g501.build(scenario, outdir/tb.sv)` — VCD path injected; scenario written as `outdir/scenario.json`.
2. **Phase B (native):** `iverilog -g2012 -s tb -o sim.vvp <6 D07-v2 sources, §2 order> tb.sv` under the envelope.
3. **Phase C (native):** `vvp sim.vvp` under the envelope → `native.log`, `trace.vcd`.
4. **Phase D (pure python, after capture):** `check_gapA_d07v2.py outdir outdir/verdict.json` — the pinned single-capture oracle (§4). If the oracle has a bug, it may be iterated **against the saved capture only** (model level); the capture and native artifacts are never regenerated for a parser/checker fix.
5. **Phase E (pure python):** run-record + provenance (all SHAs of sources, tb, vvp, logs, VCD, scenario, oracle) + report.

VCD contract (from the batch-2 bench, unchanged): timescale 1 ps, 50 ns clock grid, first posedge 25 ns; dumped signals `pin_oe`, `peer_oe`, `peer_val`, `observed_pins_g`, `alert`.

## 4. Oracle — single candidate capture, relative form (no B17 absolute times)

Why the saved B17 checker (`check_gapA.py`, `a591d3ce…`) cannot be used as-is: its `main()` **requires two capture dirs (GA3 + GA4)** and it **pins B17 absolute timestamps** (C2: T* = 83,075 ns; C4: run-rel grid 536; G4: WAITEND.ticks = 22537; G7: E = 537 rel = T*+1). D07-v2 changes core internals; its absolute times are **not assumed**, and the B17 GA4 control is **not substituted**. The D07-v2 oracle (`check_gapA_d07v2.py`) therefore operates on **one** capture and asserts only DUT-independent invariants + raw deltas on the capture's own grid:

| id | predicate | form |
|---|---|---|
| C0 | RUNSTART present | from `native.log` |
| C3 | image bytes exact: 224 B, CRC `0x805F`, SHA-256 `2779f088…` | self-identifying capture (scenario frames) |
| C1 | **exactly one** SCL OE[0] 1→0 with the peer **actively driving low** (pre-edge `peer_oe[0]=1`, `peer_val[0]=0`) → **measures T*** | T* is observed, not assumed |
| C2 | T* recorded (B17's 83,075 ns NOT asserted) | record |
| C4 | T* on the 50 ns grid; run-relative offset recorded (B17: 536, NOT asserted) | record |
| G1 | ALERT rises **exactly once**; **ALERT − T* = 1,100,000 ns = 22,000 × 50 ns exactly** (raw delta) | the 22,000-edge per-wait interval, release-relative |
| G2 | pre-edge at ALERT: sampled SCL low and peer holds low | expiry was limit-driven, not a release |
| G3 | post-edge at ALERT: peer released at the same timestamp (TB PEERABORT on DUT fault) | side-effect consistency |
| G6 | 0 STRETCHEND, 1 PEERABORT in `native.log` | stretch held to fault |
| G4 | WAITEND fields `running=0 done=0 fault=1 tx=1 rx=0 reason=11`; **ticks recorded, NOT asserted against B17's 22537** | terminal reason |
| G5 | WAITEND.ticks == ALERT tick + 1 | relation, not absolute |
| G7 | [inferred, record-only] E = WAITEND.ticks − 22000; L = WAITEND.ticks; E_rel vs T*_rel (B17: E = T*+1) | internal, not directly observed, labeled |

**How the actual SCL release is observed while the peer holds low:** `T*` is defined on `trace.vcd` as the unique `pin_oe[0]` 1→0 transition whose **pre-edge** values show `peer_oe[0]=1` and `peer_val[0]=0` — the DUT drops its SCL drive exactly while the peer is actively holding the bus low (the stretch). Uniqueness across the run window (C1) rules out a spurious drop; G2 then shows the sampled bus SCL stayed low from T* to ALERT, so the WAIT (SCL-high) condition was never satisfied and the expiry is the limit, not a release. The **raw 22,000-edge interval** is G1's exact delta on the capture's 1 ps/50 ns grid; the **terminal reason** is G4 (`reason=11`, WAITEND timeout fault) with G5 tying WAITEND to the ALERT tick.

**Single-capture capability (design demonstration):** every predicate in §4 reads exactly one capture directory (`scenario.json`, `native.log`, `trace.vcd`); no second capture is an input; the image pin (C3) makes the capture self-identifying; T* is measured within the capture. The identical predicate family was already exercised end-to-end on the B17 GA3 capture in batch 2 (all PASS, `oracle-verdict.json`, advisor-verified) — the D07-v2 variant differs only by removing the two-capture requirement and the B17 absolute-time assertions. The new oracle itself has **not** been executed against any capture in this proposal (no test); its first execution is against the D07-v2 capture under the grant.

## 5. First-failure stop rules

- One native attempt per phase (B, C). First predicate FAIL, non-zero compile/sim rc, or envelope exit (75 = lock busy, 124 = timeout) → **stop immediately**.
- Preserve all artifacts (tb.sv, sim.vvp, compile.log/stderr, native.log/stderr, trace.vcd, scenario.json, verdict.json, run-record).
- **No retries, no cap bumps, no fixes, no retargeting, no checker adjustment to force a pass.** A G1 deviation (ALERT − T* ≠ exactly 22,000 periods) is a D07-v2 timing finding to be reported with the raw VCD evidence — not a checker bug to be "corrected" with B17 assumptions.
- Failure → records + advisor/owner before any further action.

## 6. Missing inputs (identified, not run)

1. **The D07-v2 GA3 capture directory** (trace.vcd, native.log, scenario.json, sim.vvp, tb.sv) — exists only after the granted run.
2. **D07-v2 T*** (absolute ns and run-relative grid offset) — measured from input 1; not assumed from B17's 83,075 ns / grid 536.
3. **D07-v2 WAITEND.ticks and the E-vs-T* alignment** — recorded from input 1; G1's raw delta is the deciding check (B17 had E = T*+1; D07-v2 may differ — that is the point of the requalification).
4. **D07-v2 GA4 in-bound control capture** — out of scope of this proposal; separate optional check with its own grant (B17 GA4 capture never substituted).
5. No other missing inputs: all §2 pins are verified on disk; TB compatibility verified (§2).

## 7. Side effects

New files only under the attempt dir of §3 + records (work-log, session-events, this directory). No modification of B17 evidence, batch-2 captures, the unspent combined+stretch artifacts, navigation docs, or AGENTS.md. No publication.

## 8. Boundary

B17 `57c21a7` frozen; D07-v2 uninstalled (this run produces candidate-only digital evidence, per the erratum: screening/release validation and baseline re-freeze remain separate); no G4.06 content; local-only, no push; no `goal.complete()`.
