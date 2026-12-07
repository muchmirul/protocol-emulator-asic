# Follow-up report — GA3 execution review response on 519f9aa (2026-12-07, offline, records-only)

**Basis:** advisor "fpga chip js" execution decision on 519f9aa: **not approved for native execution**. Decisive blocker: run-card v1 §7 and r1 T3/T6 asserted B17's post-STOP values (execution_reason 0x11, ALERT=1) into a candidate verdict; the D07-v2 source predicts STOPPED/0x03 (HOST_STOP) and ALERT clear on an accepted off-run framed STOP. Two retention/control gaps: N1/N2 derived traces untracked (gitignored `*.vcd`); original N1 transform non-monotonic (time moves backward); N3 characterised as CRC detection when it checks ABI-decode sensitivity. Delegated approval on behalf of the owner for **one bounded offline-only follow-up**. This report is that follow-up. **No native compile/simulation, no candidate result, no fixture execution, no RTL or gate changes, no C3, no push or disclosure.**

## 1. Preconditions (verified)

- Tracked HEAD = `519f9aa363495d7a5384626c5c07992a786b18bf`, clean tracked tree (only the two known untracked `build/` dirs).
- Pins all MATCH: r1 `95712e18…`; saved B17 GA3 capture (trace `246e9e90…`, native.log `1ba2ea61…`, scenario `d91c33d8…`); derived inputs (N1 `bf803902…`, N2 `46511872…`, N3 `707b8961…`); tracked blobs (r1, transforms, verdicts, capture-pins) as-is against HEAD.
- Single writer (no active subagents).

## 2. Source verification of the decisive blocker (read-only, all citations confirmed)

- `candidates/d07-v2/src/g2_c128.sv:383-385` — `framed_stop` branch: `running<=0; …; done<=0; fault<=0; reason<=8'h03;` (an accepted off-run framed STOP **clears fault and sets HOST_STOP 0x03**). The `stop` control branch (377-379) does the same. `g2_c128.sv:375-376` — `if(running) run_ticks<=Now[20:0]` (final sampled RUN edge counts toward elapsed cycles, even on STOP).
- `candidates/d07-v2/src/g303_nibble_host.sv:156` — `assign reason = load_invalid ? 8'h19 : core_reason;` (host exposes the core reason); `:158` — framed_stop definition (disp_edge && OP_STOP && len=0 && CRC ok).
- `g303_nibble_host.sv:282-294` — OP_STAT handler: **the only opcode with no S_BUSYRUN state gate** (verified against all S_BUSYRUN sites at :299/308/331/345/361/375/386), d_len=16, d_result packs `… sticky_reason, reason, {4'b0, partial_rx, sticky, armed, image_valid}, state`.
- `g303_nibble_host.sv:398-404` — OP_STOP: `d_next = (running && core_reject) ? ST_FAULT : ST_STOPPED; d_sticky_clear = 1; d_image_valid = 0; d_armed = 0;`.
- `g303_nibble_host.sv:666` — `assign uo_out[7] = up ? (fault || sticky || link_blocked) : 1'b0;` (ALERT derivation).

**Prediction (NOT an observed result):** on D07-v2, the post-STOP STATUS in the GA3 scenario (framed STOP at item 24 after `wait_terminal` item 22, final STATUS item 26 — confirmed in the pinned scenario) decodes to state=STOPPED, execution_reason=0x03, ALERT clear, assuming no sticky or link-blocked condition. This is why r1's T3 (reason 0x11) / T6 (ALERT=1) would import B17 values into a candidate verdict.

## 3. Retention/control gaps closed

- **Derived traces archived** (byte-identical, non-executable text copies, full hash pins; the working `.vcd` copies remain gitignored on disk):
  - `negative-controls/n1-changed-expiry-edge/derived-trace-malformed-v1.txt` — SHA-256 `bf8039029c13b659dfb1e03e6b2772075e040edb6e19693b17e6f4c08ffc04b7`
  - `negative-controls/n2-intervening-scl-high/derived-trace-v1.txt` — SHA-256 `4651187224402ca99ed54da2f1458d4d7e78e7640011c527025ccc3608c6698b`
  - Existing transform.json / verdict.json / stdout.txt files **unmodified** (verified against HEAD).
- **Original N1 labeled MALFORMED** (`malformed-label.json`): the v1 transform inserted `#1183125000` before the alert rise and `#1183075000` after it — timestamps move **backward** (1,183,125,000 → 1,183,075,000 ps); not a well-formed VCD timing trace. Its r1 verdict (W4 FAIL) stands as recorded sensitivity evidence but does not qualify as a well-formed timing negative.
- **N3 characterization corrected** (`characterization-correction.json`): N3 leaves crcok=1 and corrupts a decoded payload (resb[1] 0x10→0x20) — it checks **ABI-decode sensitivity** (T3 detects 0x11→0x12), **not CRC detection**. Retained as-is.

## 4. Well-formed negative control N1b (monotonic) — one pinned-checker run

`negative-controls/n1b-monotonic-alert-shift/` — separately named; derived from the saved B17 trace:
- **Transform (exact):** remove the alert-rise event line `1-` from the `#1183075000` time group; insert the same line as the last event of the **existing** `#1183125000` time group. Only the ALERT rise moves, by exactly +1 core edge (+50,000 ps). Verified: timestamps non-decreasing (1008 time groups); (time-group, event) pair multiset identical to the original after the single move; no event added/removed.
- **Run:** ONE execution of the pinned r1 (`95712e18…`, `/usr/bin/python3 3.12.3`); no retests. **Result (first outcome, recorded):** rc=1; **W4 FAIL (intended)** — `alert_rises=[1183125000] delta=1100050000ps = 22001 periods`; collateral FAILs W5 (peer release now inside (T*, ALERT); pre-edge@ALERT sees peer_oe=0), W6 (peer not released at ALERT ts), T5 (alert_tick_rel=22537 vs WAITEND.ticks=22537) — all consistent with the counterfactual; 24 predicates PASS (T6, W7, S-*, T3, T4 from the unchanged native.log).
- Derived input archive SHA-256 `c4e3fa0451d6fbc9085f490f76ab35f59821d769c93b8581260d3eaec217b820`; input/verdict/stdout/transform preserved distinctly; original capture untouched.

## 5. Corrected oracle r2 (candidate-only run card)

`check_gapA_d07v2_r2.py`, SHA-256 `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776` (parse-verified; **UNVALIDATED — not executed in this follow-up**):
- **Split:** Part 1 pre-STOP expiry (W1-W7, BD1/BD2 bench-debug WAITEND fault=1 reason=0x11, T5 bench-debug consistency) — **asserted for the candidate** (DUT-agnostic; the requalification target). Part 2 post-STOP host observation: T2/P1/P2 structural (asserted both modes); P3 decoded fields recorded; **values mode-specific**: `--mode control` asserts the saved B17 observed values (C1-C5); `--mode candidate` **records** (V1-V5) and asserts nothing on post-STOP values; the source-based candidate expectation (STOPPED/0x03/ALERT clear, citations above) is reported in the verdict, divergence = candidate-specific behavioral finding, reported not failed.
- 29 predicates per mode on a full capture (r1's 28 semantics + 1 from the T6 split into T6a structural + C5/V5 alert).
- **Candidate branch explicitly unvalidated** (no candidate capture exists; never executed as part of checker qualification). First action at the next handoff: one control-mode replay on the saved B17 capture (expected 29/29; first outcome recorded).
- **Run card v2** (`run-card-v2-candidate-only.md`): split checks; B17 control pin unchanged; **optional fixture variant (PROPOSAL ONLY)** for host-ABI-level pre-STOP STATUS confirmation — exact change (insert `{"type":"frame","op":1,"payload":[]}` at GA3 items index 23, after `wait_terminal`, before `peer_off`; 27→28 items; new STAT=frame 20, STOP=21, final STAT=22), timing limits (sent only after wait_terminal observes the terminal condition; must complete before the framed STOP; host accepts OP_STAT in any state per g303_nibble_host.sv:282-296), not part of the baseline run, does not replace the B17 control. Phases/tools/attempt path/envelope/stop rules and the ChipSim NOT-applicable assessment unchanged from run card v1.

## 6. Distinction preserved: original first outcome vs reproduction (per the review)

The r1 first-outcome rule: the **original** first outcome (at build time, 2026-12-07, pre-commit) was build `c81f2b41` FAIL at R-run — recorded in the build chain at build time. The committed `positive-control/stdout-firstbuild.txt` is a **reproduction** (re-run on 2026-12-07 after kernel restoration lost the /tmp original stdout file), with an identical outcome. The file is a reproduction, not the original captured output; the two agree.

## 7. Continuation authority documented (per the review)

Retention of a failure does not itself satisfy the stop-on-unexpected-result instruction; the actual authority is documented:
- **Build chain (r1):** continuation after build `c81f2b41`'s FAIL was under the delegation itself: "Record first checker outcome on saved trace; treat any failure as qualification finding, not B17 or candidate RTL result" + "retain separately named hashed revision" (i.e., iterate to a qualified revision). Each failure was a **checker-side qualification finding**; the delegation's native stop rule ("Stop on … unexpected failure; report rather than spend native attempt") was never triggered because **no native attempt was ever spent**.
- **This follow-up (N1b):** one run, no retests (per the new delegation's stop rule); the outcome was the intended W4 rejection + consistent collaterals — no unexpected result, no drift, no parser crash; nothing required a continuation decision.

## 8. Boundary

No native compile/simulation, no candidate result, no fixture execution, no other workloads, no HDL/baseline edits, no RTL or gate changes, no C3, no push or disclosure. r1, both B17 captures, existing verdicts and transforms preserved as-is. **The separate combined-transfer attempt stays conditional and unspent.** `goal.complete()` not called. Returned for the advisor's separate execution review of the corrected candidate-only proposal/run card.
