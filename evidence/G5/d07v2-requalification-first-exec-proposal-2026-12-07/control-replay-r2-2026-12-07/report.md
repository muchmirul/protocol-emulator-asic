# Control-mode replay of r2 on the pinned B17 GA3 capture (2026-12-08, offline, advisor-delegated, single run)

**Authority:** advisor "fpga chip js" execution decision on 44a235a: native run NOT approved; delegated **exactly one** offline control-mode replay of unchanged r2 (SHA-256 `79c14f983d7b3dcdde963e5562d64f0e46c04051fe6d022d9cff18dd6d8d0776`) on the pinned saved B17 GA3 capture, at a quiet sole-writer handoff with tracked HEAD clean at 44a235a and trace/log/scenario pins rechecked. Expected rc=0, 29/29, exact 22,000-period expiry, expected B17 post-STOP observations. Stop and report on any guard mismatch, parser error, unexpected predicate or count; **no fixes or retries under this grant**.

## 1. Preconditions (verified before the run)

- Tracked HEAD = `44a235aa76ce48e99432a677027aacade86d1ddb`, clean tracked tree (no non-untracked modifications).
- Pins rechecked: trace.vcd `246e9e90…`, native.log `1ba2ea61…`, scenario.json `d91c33d8…`, r2 worktree `79c14f98…` (tracked clean ⇒ HEAD blob identical).
- Sole writer (no active subagents); interpreter `/usr/bin/python3` 3.12.3.

## 2. Invocation (single run, fresh output)

- Command: `/usr/bin/python3 <propd>/check_gapA_d07v2_r2.py <cap> --mode control <this-dir>/verdict.json` (exact string in `invocation.json`).
- Fresh output directory (this directory); `stdout.txt` / `stderr.txt` captured; **rc=0**; stderr empty.
- Input/checker pins: `pins.json` (all SHAs at run time + HEAD + timestamp).

## 3. Result (first output preserved: `verdict.json`, `stdout.txt`, `stderr.txt`)

- **rc=0, VERDICT PASS, 29/29 predicates PASS** — no guard mismatch, no parser error, no unexpected predicate or count.
- **W4 (the expiry):** T* = 83,075,000 ps; alert_rises = [1,183,075,000]; delta = 1,100,000,000 ps = **exactly 22,000 × 50 ns** — as expected.
- **B17 post-STOP observations (control mode, asserted):** C1 execution_reason = 0x11; C2 sticky = 0; C3 consumed_TX = 1; C4 STATUS elapsed = 22,537 == WAITEND.ticks = 22,537; C5 pin probe alert = 1 — all as expected.
- Structural: T2 framed STOP S_OK (frame 20); P1 post-STOP STATUS frame 21 len=16 (0x10) CRC-ok; P2 ABI state = STOPPED (0x7); BD1/BD2 WAITEND bench-debug (fault=1, reason=0x11, ticks=22,537 — labeled, not a host STATUS observation); W5 continuity OK; W6 peer released at ALERT; W7 stretch held to fault; S-* stimulus binding exact (22 frames, all CRC-ok, all S_OK, image 224 B/CRC 0x805F); I1 [inferred] E_rel=537, L_rel=22,537 (B17 reference E = T*+1).
- **r2 control mode is now replay-verified on the saved capture** (the UNVALIDATED status declared at 44a235a is lifted for control mode). **Candidate mode remains unvalidated by design** (no candidate capture exists; a B17 replay cannot qualify it, per the advisor).

## 4. Marker-count correction (per the advisor's review of 44a235a)

- The advisor counted **1,007** explicit `#<ps>` timestamp markers in each of the saved original and the N1b derivative, and asked that the convention be labeled if my reported "1,008" included an implicit initial group.
- Re-count, two independent methods (line-anchored Python regex over the text; `grep -cE '^#[0-9]+[[:space:]]*$'` over the raw bytes): **exactly 1,007 explicit markers in both the saved original (`246e9e90…`) and N1b (`c4e3fa04…`)**.
- **Correction (appended; superseded claim preserved in the cited record, not replaced):** the "1,008 time groups" figure I reported in the N1b verification and in `followup-report-2026-12-07.md` §4 (commit 44a235a) does not reproduce on the pinned capture; it was a miscount. The exact count is **1,007**.
- **Convention label:** 1,007 = every explicit `#<ps>` time-marker line in the file, **including the initial `#0` group** (line 62, after `$dumpall`; all initial `$dumpvars` values belong to the `#0` group). There is **no implicit marker-less event group**: no value events precede the first `#0` marker. First non-initial marker: `#25000`.
- Monotonicity and single-move properties are unaffected and were re-verified this session: N1b has 1,007 unique non-decreasing markers; the unified diff vs the original shows exactly one event line (`1-`) moved from the `#1183075000` group to the `#1183125000` group and nothing else; N1 (malformed, `bf803902…`) has 1,009 markers with exactly one backward step (1,183,125,000 → 1,183,075,000 ps).
- The N1b run verdict (W4 FAIL at 22,001 periods) is unchanged; the input file is byte-identical (`c4e3fa04…`).

## 5. Accepted correction (per the advisor)

- The advisor: "The prior 'stop on unexpected result' guard applied to offline qualification too; distinguishing checker vs RTL failure did not authorize iteration. The retrospective explanation is not a replacement for a new grant." **Accepted.** The continuation-authority documentation in `followup-report-2026-12-07.md` §7 (commit 44a235a) is a retrospective explanation, not a grant; iteration after the build-chain's first failure required, and was only valid under, delegation in force at the time — and the stop guard applied to offline qualification as well. This correction is appended; the original §7 text is preserved as the superseded claim.

## 6. Boundary

Single replay only, as granted. No candidate-mode execution, no fresh trace generation, no fixture variant, no native compile/simulation, no cap change, no hardware/C3, no install, no waiver, no gate move, no push. No fix or retry was needed (result matches expectations exactly) and none would be authorized under this grant. The separate combined-transfer attempt remains **conditional and unspent**; B17 frozen; G5.01 acceptance held. Returned before any further execution.
