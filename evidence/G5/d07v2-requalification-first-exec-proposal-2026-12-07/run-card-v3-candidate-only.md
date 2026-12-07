# Run card v3 — G5.04 Gap A 22,000-edge directed per-wait expiry on D07-v2 — CANDIDATE-ONLY DECISION PACKAGE (records-only; authorizes nothing)

**Status:** v3 after advisor "fpga chip js" decision on afccc6a (2026-12-08): the one-shot replay grant is **spent**; r2 is qualified **on the saved B17 control only** (29/29, exact 22,000-period delta; commit `afccc6a`); **native GA3 and candidate-mode execution are NOT approved**. Run card v2 (`run-card-v2-candidate-only.md`) and the replay checkpoint (`control-replay-r2-2026-12-07/`) are preserved as dated evidence, unmodified. This card is the candidate-only decision package, **returned before any implementation or execution**. It authorizes no native action, no code change, no test, and no execution of any kind.

**Preconditions for this records-only round (verified 2026-12-08):** tracked HEAD `afccc6ad2d4599dce7c82feceef6ea37c0426d24`, clean tracked tree; sole writer (no running subagents); all pins unchanged — capture (trace `246e9e90…`, native.log `1ba2ea61…`, scenario `d91c33d8…`, B17 tb.sv `87174acf…`), D07-v2 6 sources (§4), generator `bfac9365…a9d3`, scenario `68ca51c5…70a7c57`, image `2779f088…62b402`, checker r2 `79c14f98…`. No drift, no conflicting authority, no missing prerequisite; nothing was filled by a replay or a rewrite.

## 1. Decision structure — two separate verdicts (the core correction)

### 1.1 Part 1 — PRE-STOP expiry verdict (the requalification target; asserted; DUT-agnostic)

Exact release-relative VCD interval, with continuously known bits:
- **T\*** = the unique SCL OE[0] 1→0 (DUT release) inside the single RUN window with the peer actively driving low — **measured from the capture**, never assumed.
- **ALERT rises exactly once**; **delta = ALERT − T\* = 22,000 × 50,000 ps EXACTLY** (raw 1 ps ticks; single subtraction; no period rounding).
- **Continuously known SCL/peer-held bits through (T\*, ALERT):** SCL (`observed_pins_g` bit0) known-low and peer-held (`peer_oe` known 1, `peer_val` known 0) at **every instant** of the interval — established by the **fail-closed preflight** (§3, P2), NOT inferred by the parser (r2 drops X/Z and assumes sorted ticks; a loss of low/hold evidence would otherwise be invisible).
- **Release edge:** peer released at the ALERT timestamp (`peer_oe[0]` 1→0 at the ALERT edge with known `peer_val`) — the expiry edge and release edge are both preflight-verified known-bit edges.
- Stretch held to fault: **0 STRETCHEND, 1 PEERABORT** in the log (single-RUN-bound, §3 P3/P4).
- **WAITEND bench debug (BD1/BD2):** terminal fault fields (fault=1, reason=0x11, ticks recorded). **WAITEND is BENCH DEBUG, not host STATUS, and is never claimed as host-observed expiry.** T5 (WAITEND.ticks == ALERT run-relative tick + 1) is a bench-debug cross-consistency check, not a host observation.
- **Expiry verdict = PASS/FAIL from this part alone. It is reported separately from Part 2.** A Part 2 contradiction does not alter the expiry verdict; a Part 1 failure is an expiry FAIL regardless of Part 2.

### 1.2 Part 2 — POST-STOP STATUS/ALERT conformity (separate verdict; structural asserts + recorded observations)

**Structural (asserted, both modes):** T2 framed STOP (op 0x7F) response S_OK; P1 post-STOP STATUS frame present, len=16, CRC-ok; P2 ABI state = STOPPED (0x7). If the structural precondition is absent (no STOPPED STATUS after a S_OK STOP), the conformity verdict is **NOT ADJUDICATED (structural precondition absent)** — not a pass, and not counted records.

**Fields actually checked (conformity, with explicit expected disposition):**
- **CHK-1 — execution_reason = 0x03 (HOST_STOP).** Source-based prediction (g2_c128.sv:383-385: an accepted off-run framed STOP clears fault and sets reason 0x03), **conditional on no sticky and no link-block** (V2 sticky=0 and no link-block evidence in the capture).
  - Observed 0x03 with sticky=0 → **CONSISTENT** (prediction confirmed by observation).
  - Observed **0x11** → **CONTRADICTORY STOP EVIDENCE** (fault not cleared by an accepted STOP) → conformity **FAIL**, recorded. **Never passed by counting records.**
  - Observed other, or sticky=1 → **NOT ADJUDICATED** (recorded with value and reason: condition not met or value outside the prediction set).
- **CHK-2 — pin-probe ALERT clear (alert=0).** Source-based prediction (g303_nibble_host.sv:666: ALERT = fault||sticky||link_blocked), **conditional on fault cleared (CHK-1 consistent), sticky=0, and no link-block**.
  - alert=0 with the conditions met → **CONSISTENT**.
  - alert=1 with fault cleared and sticky=0 → **CONTRADICTORY** (ALERT should be clear) → conformity **FAIL**, recorded.
  - alert=1 with sticky=1 or link-block → expected under those conditions → **NOT ADJUDICATED** as to STOP conformity (recorded; a separate sticky/link-block finding).

**V1–V5 are RECORDED OBSERVATIONS, not passing checks** (r2 `--mode candidate` records them; the verdict never passes or fails on a record):
- **V1** execution_reason — recorded; adjudicated by CHK-1.
- **V2** sticky + flags — recorded; a **condition** for CHK-1/CHK-2; sticky=1 is a finding, not a pass/fail on V2 itself.
- **V3** consumed_TX — recorded; **INCONCLUSIVE label by default**: not part of the STOP-conformity prediction (expected 1; any other value recorded as an observation, never a failure).
- **V4** STATUS elapsed vs WAITEND.ticks — recorded; expected equal per g2_c128.sv:375-376 (final sampled RUN edge counts toward run_ticks even on STOP); a mismatch is recorded **INCONCLUSIVE** (the core may stop sampling run_ticks at the STOP edge; source-conditional).
- **V5** pin-probe alert — recorded; adjudicated by CHK-2.

**No pass for contradictory STOP evidence:** any CHK contradiction → post-STOP conformity verdict = **FAIL (contradictory)**, recorded in the run record alongside the Part 1 expiry verdict; the package as a whole **cannot claim candidate requalification on contradictory evidence**.

**Unadjudicated / inconclusive fields are labeled separately** in the run record: field, observed value, reason, disposition (NOT ADJUDICATED / INCONCLUSIVE). They are never folded into a pass.

## 2. Fail-closed capture preflight (mandatory at execution time, before any predicate is applied)

A **new** pinned script `preflight_capture.py` (new file, hashed into the run record). **Its implementation is a code change and requires a separate grant** — this round authorizes no checker or fixture edits and no tests; the future execution grant must cover its implementation plus its single run (or a dedicated preflight grant must be issued first). The algorithm is fully specified here so the grant is checkable:
- **P0 timescale:** the VCD must contain a `$timescale` entry of `1ps` (the pinned contract, on its own line). Otherwise → **FAIL-CLOSED**.
- **P1 monotonic timestamps:** every explicit `#<ps>` time marker non-decreasing (a backward step → **FAIL-CLOSED**). This is the N1 defect class (1,009 markers, one backward step); r2's sorted-tick assumption would otherwise hide it.
- **P2 known required waveform bits through the relevant interval:** over [RUNSTART tick → $finish] at 1 ps, the variables `pin_oe` (raw bit0), `peer_oe`, `peer_val`, `observed_pins_g` (bit0 = SCL), `alert` must be **known (0/1, never X/Z) at every instant**, in particular:
  - SCL known-low across the entire (T\*, ALERT) interval;
  - the **expiry edge**: the ALERT 0→1 rise itself is a known edge (alert known before and after);
  - the **release edge**: `peer_oe[0]` 1→0 at the ALERT ts with `peer_val` known;
  - `alert` known through the interval (so the rise count is meaningful).
  Any X/Z, missing initialization, or knowledge gap → **FAIL-CLOSED**. (r2 drops X/Z events; without P2, loss of low/hold evidence is invisible downstream.)
- **P3 single-RUN binding:** exactly one `RUNSTART`, exactly one `$finish`, exactly one `WAITEND` (label `run_i2c_st`), FRAME indices exactly 0..n−1 (n = scenario frame items), BUDGET count = frame count, all on the single run label; cross-consistency RUNSTART tick < ALERT tick.
- **P4 ordering before/after STOP:** log order RUNSTART < STRETCH\* < WAITEND < STOP-frame response < PIN probe < final STATUS < $finish; VCD: ALERT rise before the STOP response; the post-STOP (final) STATUS after the STOP frame. Any violation → **FAIL-CLOSED**.
- **Fail-closed semantics:** any preflight failure → abort before the checker is applied; preserve all artifacts; record the preflight verdict; report. No predicate is applied; no retry.
- **Recorded at:** `<attempt-dir>/preflight.json` + `<attempt-dir>/preflight.stdout.txt` (see §5).

## 3. Scenario / image / transform binding (exact original GA3, bound to the generated attempt)

- **Scenario (unchanged):** `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/scenarios/ga3-gate22k-out-of-bound.json` — 5,087 B, 27 items (22 frame items; row 6 stamp, row 7 LIMITEVT 22000, row 8 WAIT cond=2), SHA-256 `68ca51c57a34aab756efea17444374687f3f17ad3682f40648484007870a7c57`. **No fixture variant in this run** — the optional pre-STOP STATUS variant stays **outside the proposed run** (proposal only).
- **Image (unchanged):** `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/images/ga3-gate22k-v2-224B.bin` — 224 B, CRC-16/CCITT `0x805F`, SHA-256 `2779f0883cd7e4c2dc3d3e28bcd3cd88f60c9f5f1cf9da22c46d561eac62b402` (carried in the op-17 frame payloads; loaded by the op-16 loader frame).
- **DUT (candidate, re-verify at run time):** the D07-v2 6-file compile set (wrapper pinned, **not compiled** — the tb instantiates the host directly):

| file | SHA-256 |
|---|---|
| `candidates/d07-v2/src/g303_nibble_host.sv` | `5a3ece45a9954836cceaf5a3e72e8682db4b9483aa0121d9c33fe9b76351a2c6` |
| `candidates/d07-v2/src/g2_c128.sv` | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` |
| `candidates/d07-v2/src/g2_record_fetch.sv` | `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7` |
| `candidates/d07-v2/src/g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` |
| `candidates/d07-v2/src/g2_ac_pins.sv` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` |
| `candidates/d07-v2/src/g2_ac_scalar_decode.sv` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` |

- **TB generation — the VCD-path-only transform (exact, from run card v1 §4, unchanged):**
  1. Load the pinned scenario (SHA above; it has **no** `vcd` field).
  2. Inject exactly one key: `spec["vcd"] = <attempt-dir>/trace.vcd` (absolute path).
  3. Write the resulting spec to `<attempt-dir>/scenario.json` (record of the exact spec used).
  4. `gen_tb_g501.build(spec, <attempt-dir>/tb.sv)` — generator `evidence/G5/g501-adversarial-seeded-2026-11-19/tb/gen_tb_g501.py`, SHA-256 `bfac93652d7464a11fe099caf94f26d1011e18dad4e9dfd75747b6c84611a9d3` (the generator emits `$dumpfile("<vcd>")` from `spec.get("vcd", "trace.vcd")`; the saved B17 tb.sv shows the same mechanism with its absolute measurement-dir path).
  5. **Binding check (before compile):** the generated candidate `tb.sv` must be byte-identical to the saved B17 `tb.sv` (SHA-256 `87174acfd9a097733714470e618422464c659bca81e119b167fcb5b52923d053`, 45,223 B) **except the single `$dumpfile(...)` line** (path argument only). Any other difference → drift → **stop and report**. This byte-diff is the binding proof of the VCD-path-only transform.
- **Binding of search and log observations:** all VCD searches (T\*, ALERT, continuity, release) are confined to the **single RUN window [RUNSTART tick, $finish]**, which P3/P4 establish as the only executing interval with sound before/after-STOP ordering; all log observations (WAITEND, STRETCH/STRETCHEND/PEERABORT, FRAME, PIN, BUDGET) are bound to the single run label (`run_i2c_st`) and the P4 ordering.

## 4. Attempt path, phases, envelope, stop rules (preserved from v1/v2; one compile / one sim)

- **Attempt dir (new; B17 `measurement/` untouched):** `evidence/G5/g504-sensitivity-2026-11-21/clock-stretch-2026-12-05/attempt-d07v2-ga3/`. Recorded there: generated `scenario.json`, `tb.sv` (+ binding-diff record), `sim.vvp`, `compile.log`/`compile.stderr`, `native.log`/`native.stderr`, `trace.vcd`, **`preflight.json` + `preflight.stdout.txt`**, **`verdict.json` (r2 `--mode candidate`)**, run-record (Part 1 expiry verdict + Part 2 conformity verdict + V1–V5 recorded observations + NOT ADJUDICATED/INCONCLUSIVE labels + all artifact SHAs).
- **Phase A (pure python):** §3 transform + binding check.
- **Phase 0 (pure python):** fail-closed preflight (§2). **Preflight FAIL-CLOSED → stop before Phase B; no native attempt spent.**
- **Phase B (native, ONE compile):** `( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 iverilog -g2012 -s tb -o <attempt-dir>/sim.vvp <6 D07-v2 sources, §3 order> <attempt-dir>/tb.sv ) 9>$LOCK 1><attempt-dir>/compile.log 2><attempt-dir>/compile.stderr` — first attempt is the record; non-zero rc → stop and preserve.
- **Phase C (native, ONE sim):** `( flock -n 9 || exit 75; ulimit -v 524288; timeout -k 5 20 vvp <attempt-dir>/sim.vvp ) 9>$LOCK 1><attempt-dir>/native.log 2><attempt-dir>/native.stderr` — first attempt is the record; non-zero rc → stop and preserve.
- **Phase D (pure python):** the preflight-gated checker: `/usr/bin/python3 <propd>/check_gapA_d07v2_r2.py <attempt-dir> --mode candidate <attempt-dir>/verdict.json` — the unchanged, replay-verified r2 as the **record layer** (29 predicates/mode; candidate mode records V1–V5 and asserts pre-STOP expiry + structure); then the §1.2 adjudication table is applied in the run record (CHK-1/CHK-2 dispositions + recorded-observation labels).
- **Phase E (pure python):** run-record + report (both verdicts separate; all artifact SHAs; labels).
- **Lock/cap:** nonblocking `flock -n` on `evidence/G5/native.lock` (exit **75** if held — recorded, not retried); `ulimit -v 524288` (512 MiB) + `timeout -k 5 20` (exit **124** on timeout) — the §5.2 required run-time guard.
- **Stop rules (preserved):** first predicate FAIL, preflight FAIL-CLOSED, non-zero compile/sim rc, or envelope exit (75/124) → **stop immediately, preserve all artifacts; no retries, no cap bumps, no fixes, no retargeting, no checker adjustment to force a pass**; drift on revision/pins/writer/scope or unexpected failure → **report rather than spend**; the first attempt per phase is the record.
- **ChipSim: NOT applicable** (unchanged assessment — managed workflow/benchmark harness; cannot host the pinned iverilog fixture bench, the envelope lock/cap, or the VCD/fixture-ABI artifacts). Native iverilog 12.0 (stable) + vvp + `/usr/bin/python3` 3.12.3 is the path.

## 5. Code / fixture changes — separate grant required (stated)

- The **fail-closed preflight** is a **new code file** → requires a separate grant (or explicit coverage inside the future execution grant). **No code is written in this round.**
- Any r2 modification, any scenario/fixture/tb change, any DUT/RTL change → **separate grant**. The baseline run of this card uses only unchanged pinned inputs plus the specified preflight.
- **No checker or fixture edits, no tests, no native compile/sim, no candidate-mode run, no RTL/baseline changes, no C3, no gate moves, no push or release in this round.**

## 6. Boundary

**No native action is authorized now.** WAITEND is bench debug, never host STATUS; the optional pre-STOP STATUS fixture variant stays **outside the proposed run** (proposal only). The separate combined-transfer attempt remains **conditional and unspent**. B17 frozen; G5.01 acceptance held; `goal.complete()` not called. **Stop and report on drift, conflicting authority, or a missing prerequisite; do not fill gaps with a replay or a rewrite.** Returned for the advisor's candidate execution decision.
