# D07-v2 adoption record — validation-plan completion (2026-11-25 adoption, recorded 2026-11-30)

**Adoption note: D07-v2 adopted by owner 2026-11-25 (blanket authorization). B17 frozen baseline unchanged. Gate status subject to stage review; not changed by this work.**

Owner blanket authorization of the held decisions is recorded at commit `c09a6a010b406cc5ae06cdeea78f978e03c16ba2` (2026-11-25). The D07-v2 candidate is commit `ffe5f64e50abe89df5508f5fe8ece600c89cee1c`. B17 (`57c21a7cb1eef068f5973191520fc33b270c0293`) remains the frozen historical baseline and was not modified.

## What this record is

Completion and adoption record for the [validation plan](../validation-plan.md). Every plan item was first checked against existing run directories; **all five plan sections were already covered by pre-existing captures compiled against the hash-verified D07-v2 sources** (`candidates/d07-v2/src`, 7/7 matching [candidate-source-sha256.json](../candidate-source-sha256.json)). This record therefore (a) re-verifies those captures hash-by-hash against their manifests (173/173 inventory/consistency checks — a hash/manifest inventory audit, not simulation tests — in `hash-verification.json`, re-verified read-only via `verify-ro.py`; the as-authored `verify.py` is retained but is not a command gate — see Advisor qualifications), and (b) runs the one check whose original exit code was not persisted: a fresh `B/check.py --require-invalidate` on a byte-identical copy of the address-bounds captures (`check-rerun/`, exit 0). **No new HDL simulation was needed or run; no RTL, bench, constant, or existing file was modified.**

Baseline re-verification (done before any use, per task): the seven B17 baseline files match `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (`sets.rtl_and_reviewed_semantics.files`) 7/7, and the seven candidate files match `candidate-source-sha256.json` 7/7.

## Verdict table — plan item 1: whole rows and entry span (all pre-existing v2 captures)

| Case | argv | Exit | Capture path | Verdict | Limitation |
|---|---|---|---|---|---|
| wire case 0 (17-byte BEGIN entry 0) | `vvp wire.vvp +CASE=0` | 0 | [wire-regression/whole-row-entry0.log](../wire-regression/whole-row-entry0.log) | PASS — immediate RANGE/05 at BEGIN; state EMPTY, sticky=05, accepted=0, no execution reason | directed, 50 ns clock |
| wire case 1 (17-byte BEGIN entry 16) | `vvp wire.vvp +CASE=1` | 0 | [wire-regression/truncated-entry16.log](../wire-regression/truncated-entry16.log) | PASS — immediate RANGE/05 at BEGIN; same clean-EMPTY negative | directed |
| strict 0 (len=0 entry=0) | `vvp strict_image_tb.vvp +CASE=0` | 0 | [load-reload/results/strict_image_tb-0.log](../broader-replays/load-reload/results/strict_image_tb-0.log) | PASS — immediate 05; 94 guarded edges: no loader/RAM write, seal, fetch, OE; metadata unchanged, sticky matches rejection | directed |
| strict 1 (len=17 entry=0) | `vvp strict_image_tb.vvp +CASE=1` | 0 | [strict_image_tb-1.log](../broader-replays/load-reload/results/strict_image_tb-1.log) | PASS — immediate RANGE/05, same clean-EMPTY negative | directed |
| strict 2 (len=17 entry=16) | `vvp strict_image_tb.vvp +CASE=2` | 0 | [strict_image_tb-2.log](../broader-replays/load-reload/results/strict_image_tb-2.log) | PASS — immediate RANGE/05, same clean-EMPTY negative | directed |
| strict 3 (len=257 entry=0; endpoint 257) | `vvp strict_image_tb.vvp +CASE=3` | 0 | [strict_image_tb-3.log](../broader-replays/load-reload/results/strict_image_tb-3.log) | PASS — immediate RANGE/05; "zero and 257" endpoint case | directed |
| image_tb 0 (len=1 entry=256 endpoint 257; aligned 32 entry 32; aligned 32 entry 15) | `vvp image_tb.vvp +CASE=0` | 0 | [load-reload/results/image_tb-0.log](../broader-replays/load-reload/results/image_tb-0.log) | PASS — 05, 09, 09 as planned | directed |
| strict 4 (len=32 entry=32) | `vvp strict_image_tb.vvp +CASE=4` | 0 | [strict_image_tb-4.log](../broader-replays/load-reload/results/strict_image_tb-4.log) | PASS — immediate BAD_ENTRY/09 | directed |
| strict 5 (len=32 entry=15) | `vvp strict_image_tb.vvp +CASE=5` | 0 | [strict_image_tb-5.log](../broader-replays/load-reload/results/strict_image_tb-5.log) | PASS — immediate BAD_ENTRY/09 | directed |
| strict 6 (len=16 entry=0, positive) | `vvp strict_image_tb.vvp +CASE=6` | 0 | [strict_image_tb-6.log](../broader-replays/load-reload/results/strict_image_tb-6.log) | PASS — fetches last complete row (reads 0..15 ordered), RUN, DONE/END=01 | directed |
| strict 7 (len=32 entry=16, positive) | `vvp strict_image_tb.vvp +CASE=7` | 0 | [strict_image_tb-7.log](../broader-replays/load-reload/results/strict_image_tb-7.log) | PASS — reads 16..31 ordered, END/01 | directed |
| strict 8 (len=256 entry=240, positive) | `vvp strict_image_tb.vvp +CASE=8` | 0 | [strict_image_tb-8.log](../broader-replays/load-reload/results/strict_image_tb-8.log) | PASS — reads 240..255 ordered, END/01; exclusive endpoint 256 legal | directed |
| image_tb 1/2/3 (span/entry outcomes) | `vvp image_tb.vvp +CASE=1..3` | 0 | [image_tb-1.log](../broader-replays/load-reload/results/image_tb-1.log) etc. | PASS — END/01, FAULT/14, legal GPIO control on v2 | directed |
| write_tb one-past | `vvp write_tb.vvp` | 0 | [write_tb-one-past.log](../broader-replays/load-reload/results/write_tb-one-past.log) | PASS — exact 256-byte image; offset 256+1 RANGE, no core WE, no wrap | directed |

## Verdict table — plan item 2: runtime FAULT with passive core-permission monitor

| Case | argv | Exit | Capture path | Verdict | Limitation |
|---|---|---|---|---|---|
| bounds compile (v2 bench incl. `fault_monitor.svh`, against v2 sources) | `iverilog -g2012 … bounds_tb.sv <v2 src×7>` | 0 | [address-bounds/captures/compile.log](../address-bounds/captures/compile.log) | PASS — compiles clean; bench is B/bounds_tb.sv + passive monitor (diff in provenance) | directed |
| bounds 0 (256/entry 240 legal) | `vvp tb.vvp +CASE=0` | 0 | [captures/0/run.log](../address-bounds/captures/0/run.log) | PASS — GRANT→RUN→16 ordered reads, DONE reason=01, exec_valid retained while valid | directed |
| bounds 1 (240/entry 224 legal) | `vvp tb.vvp +CASE=1` | 0 | [captures/1/run.log](../address-bounds/captures/1/run.log) | PASS — same, final row ending at 240 | directed |
| bounds 3 (chosen successor, address FAULT) | `vvp tb.vvp +CASE=3` | 0 | [captures/3/run.log](../address-bounds/captures/3/run.log) | PASS — FIRST_FAULT permissions=000000 (executable_valid, image_valid, host arm, core arm, RUN, OE all 0; X fails), effects=00000000, reason=14, partial=1; 230 FAULT samples; stale ARM → BAD_STATE/04; no new read/fetch-accept/action-commit while faulted | directed; monitor is passive observation |
| bounds 4 (legal GPIO control) | `vvp tb.vvp +CASE=4` | 0 | [captures/4/run.log](../address-bounds/captures/4/run.log) | PASS — P0 driven 19 cycles, no fault | directed |
| bounds 5 (unchosen successor, address FAULT) | `vvp tb.vvp +CASE=5` | 0 | [captures/5/run.log](../address-bounds/captures/5/run.log) | PASS — same monitor result as case 3; stale keyed START → BAD_STATE/04 | directed |
| B/check.py on the five captures `--require-invalidate` (original) | via [address-bounds/run.py](../address-bounds/run.py) | 0 (inferred: results.json written, all asserts passed) | [captures/results.json](../address-bounds/captures/results.json) | PASS — `fault_revokes_permissions` true for 3/5 | original exit not persisted |
| B/check.py rerun on byte-identical copy (**run now**) | `python3 -B …/integrated-row-bounds/check.py <adoption copy> --require-invalidate` | **0** | [check-rerun/check-rerun.log](check-rerun/check-rerun.log) | PASS — "5 directed observations match; FAULT invalidation {'3': True, '5': True}"; regenerated results.json byte-identical (sha `7ad690f1…`) | python-only hash/consistency checker on stored VCDs/logs; no independent HDL rerun (advisor-confirmed: independently regenerated results/log hashes match) |
| prefix cap15 mode1 trial0 (SPI overflow, monitor) | `vvp prefix.vvp +CAP=15 +MODE=1 +TRIAL=0` | 0 | [prefix-verification/replay/cap15-mode1-trial0.log](../prefix-verification/replay/cap15-mode1-trial0.log) | PASS — GRANT (exec_valid=1, host/core arm=1) → RUN → FIRST_FAULT cycle=6278 permissions=000000, effects=00000000, reason=17, partial=1; 199 FAULT samples; exactly 15 ordered commits, no 16th/wrap; READ_RX(0,15)=sent prefix byte-for-byte, (14,1) repeats last byte, (15,1) RANGE with no payload/read strobe; RX read strobes allowed while instruction reads idle | directed |
| prefix cap15 mode1 trial1 (stale ARM after FAULT) | `vvp prefix.vvp +CAP=15 +MODE=1 +TRIAL=1` | 0 | [cap15-mode1-trial1.log](../prefix-verification/replay/cap15-mode1-trial1.log) | PASS — DENIED stale=ARM status=04 (BAD_STATE), CRC-checked wire valid=arm=0 | directed |
| prefix cap15 mode1 trial2 (keyed START after FAULT) | `vvp prefix.vvp +CAP=15 +MODE=1 +TRIAL=2` | 0 | [cap15-mode1-trial2.log](../prefix-verification/replay/cap15-mode1-trial2.log) | PASS — DENIED stale=START status=04 | directed |
| prefix cap0 mode1/mode2 | `vvp prefix.vvp +CAP=0 +MODE=1/2 +TRIAL=0` | 0 | [cap0-mode1-trial0.log](../prefix-verification/replay/cap0-mode1-trial0.log) etc. | PASS — FAULT/17 at first excess byte, NO_DATA (0f) with no reads, RECOVER→EMPTY, stale READ_RX→04 | directed |
| prefix cap1 mode1/mode2 | `vvp prefix.vvp +CAP=1 +MODE=1/2 +TRIAL=0` | 0 | [cap1-mode1-trial0.log](../prefix-verification/replay/cap1-mode1-trial0.log) etc. | PASS — 1 commit, repeatable, offset 1 RANGE | directed |
| prefix cap15 mode2 (after prior sticky) | `vvp prefix.vvp +CAP=15 +MODE=2 +TRIAL=0` | 0 | [cap15-mode2-trial0.log](../prefix-verification/replay/cap15-mode2-trial0.log) | PASS — same monitor result + EMPTY-count verification | directed |
| prefix cap16 mode1/mode2 | `vvp prefix.vvp +CAP=16 +MODE=1/2 +TRIAL=0` | 0 | [cap16-mode1-trial0.log](../prefix-verification/replay/cap16-mode1-trial0.log) etc. | PASS — DONE/01, valid image, all 16 bytes readable, offset 16 RANGE, no overflow, RECOVER→EMPTY | directed |

## Verdict table — plan item 3: semantic COMMIT only (all pre-existing v2 captures)

| Case | argv | Exit | Capture path | Verdict (stated expectation) | Limitation |
|---|---|---|---|---|---|
| commit 0 (frame CRC) | `vvp commit_tb.vvp +CASE=0` | 0 | [load-reload/results/commit_tb-0.log](../broader-replays/load-reload/results/commit_tb-0.log) | PASS — resp=03, state=LOADING, sticky=03, no new 19, exec=arm=0, no work/command edges, RECOVER restores EMPTY | directed |
| commit 1 (length) | `vvp commit_tb.vvp +CASE=1` | 0 | [commit_tb-1.log](../broader-replays/load-reload/results/commit_tb-1.log) | PASS — resp=02, prior sticky priority kept, no new 19 | directed |
| commit 2 (state) | `vvp commit_tb.vvp +CASE=2` | 0 | [commit_tb-2.log](../broader-replays/load-reload/results/commit_tb-2.log) | PASS — resp=04 (BAD_STATE on EMPTY), accepted=0, no 19 | directed |
| commit 3 (incomplete + wrong image CRC) | `vvp commit_tb.vvp +CASE=3` | 0 | [commit_tb-3.log](../broader-replays/load-reload/results/commit_tb-3.log) | PASS — resp=07, FAULT/19 LOAD_INVALID, sticky=07, invalid/unarmed, no core commands/side effects | directed |
| commit 4 (complete + wrong image CRC) | `vvp commit_tb.vvp +CASE=4` | 0 | [commit_tb-4.log](../broader-replays/load-reload/results/commit_tb-4.log) | PASS — resp=08, FAULT/19 LOAD_INVALID, sticky=08, same invariants | directed |
| commit 5 (valid ARM/START) | `vvp commit_tb.vvp +CASE=5` | 0 | [commit_tb-5.log](../broader-replays/load-reload/results/commit_tb-5.log) | PASS — resp=00, fresh ARM/START ran entry row to END/01 | directed |
| commit 6 (prior sticky priority) | `vvp commit_tb.vvp +CASE=6` | 0 | [commit_tb-6.log](../broader-replays/load-reload/results/commit_tb-6.log) | PASS — resp=04, sticky=02 retained, reason=00 (no new 19) | directed |

## Verdict table — plan item 4: RECOVER starts EMPTY

| Case | argv | Exit | Capture path | Verdict | Limitation |
|---|---|---|---|---|---|
| clean-recovery cap15 mode2 | `vvp clean_recovery_tb.vvp +MODE=2 +CAP=15` | 0 | [load-reload/results/clean_recovery_tb-15.log](../broader-replays/load-reload/results/clean_recovery_tb-15.log) | PASS — FAULT/17 partial=1, TX init/consumed 16/16, RX cap/count 15/15, 15 ordered commits; READ_RX(0,15) ok, (14,1) repeats last; after RECOVER packed STATUS EMPTY, all flags/counters zero, no core permission/OE; stale READ_RX → BAD_STATE/04 with no bytes/RAM read | directed |
| clean-recovery cap16 mode2 | `vvp clean_recovery_tb.vvp +MODE=2 +CAP=16` | 0 | [clean_recovery_tb-16.log](../broader-replays/load-reload/results/clean_recovery_tb-16.log) | PASS — DONE/01, all 16 readable; same post-RECOVER EMPTY + stale READ_RX 04 invariants | directed |
| overflow mode2 cap0 after prior sticky | `vvp prefix.vvp +CAP=0 +MODE=2 +TRIAL=0` | 0 | [prefix-verification/replay/cap0-mode2-trial0.log](../prefix-verification/replay/cap0-mode2-trial0.log) | PASS — FAULT→RECOVER EMPTY, zero counts | directed |
| overflow mode2 cap16 after prior sticky | `vvp prefix.vvp +CAP=16 +MODE=2 +TRIAL=0` | 0 | [cap16-mode2-trial0.log](../prefix-verification/replay/cap16-mode2-trial0.log) | PASS — DONE→RECOVER EMPTY, zero counts | directed |
| wire case 5 (SPI cap16, RECOVER, stale READ_RX) | `vvp wire.vvp +CASE=5` | 0 | [wire-regression/recover-counts.log](../wire-regression/recover-counts.log) | PASS — RECOVER EMPTY with zero valid data; stale READ_RX → 04; zero counts on wire | directed |
| wire case 9 (reload after RECOVER) | `vvp wire.vvp +CASE=9` | 0 | [wire-regression/recover-fresh-reload.log](../wire-regression/recover-fresh-reload.log) | PASS — SPI cap16 run, RECOVER, then a fresh 32-byte image loads and ends END/01 | directed |
| fresh-TX after RECOVER, prior cap15 (no reset) | `vvp fresh_tx_tb.vvp +CAP=15` | 0 | [fresh_tx_tb-15.log](../broader-replays/load-reload/results/fresh_tx_tb-15.log) | PASS — epoch 0 overflow FAULT → RECOVER (EMPTY, core counts/grants/OE=0, **no further reset**) → epoch 1 cap-16 SPI image with NEW DISTINCT TX bytes `60`–`6f`; all 16 verified on the wire (wire_RX=606162636465666768696a6b6c6d6e6f) | directed |
| fresh-TX after RECOVER, prior cap16 (no reset) | `vvp fresh_tx_tb.vvp +CAP=16` | 0 | [fresh_tx_tb-16.log](../broader-replays/load-reload/results/fresh_tx_tb-16.log) | PASS — epoch 0 DONE → RECOVER → epoch 1 distinct bytes verified | directed |

## Verdict table — plan item 5: regression fence (replay against v2 sources)

| Case | argv | Exit | Capture path | Verdict | Limitation |
|---|---|---|---|---|---|
| reset_tb (v2) | `iverilog -g2012 -s reset_tb … <v1 bench> <v2 src×7>`; `vvp reset_tb.vvp` | 0,0 | [controls/captures/reset_tb-run.log](../reset-stop-switching/controls/captures/reset_tb-run.log) | PASS — transcript byte-identical to v1 reference `reset-final-run.log` (after host-path normalization) | directed |
| edge_tb (v2) | same pattern | 0,0 | [controls/captures/edge_tb-run.log](../reset-stop-switching/controls/captures/edge_tb-run.log) | PASS — transcript identical to `edge-final-run.log` | directed |
| stop_tb (v2) | same pattern | 0,0 | [controls/captures/stop_tb-run.log](../reset-stop-switching/controls/captures/stop_tb-run.log) | PASS — all eight groups, transcript identical to `stop_tb-run.log` reference | directed |
| switch s1 (v2) | per [switch/results/s1-forward-sweep/native.log](../broader-replays/switch/results/s1-forward-sweep/native.log) | 0 (verdict PASS) | [switch/results/summary.json](../broader-replays/switch/results/summary.json) | PASS — 70/70 reply CRCs valid, 3 terminals END/01, zero deltas vs v1, released-pin probes clean | directed |
| (additional) switch s2–s6 (v2) | per [switch/results/summary.json](../broader-replays/switch/results/summary.json) | 0 each (PASS) | s2–s6 dirs | PASS — 620/620 reply CRCs across s1–s6; only three STATUS replies differ from v1, all intended (RECOVER clears armed TX; LOAD_INVALID/19 reported with sticky 07) | directed |
| (additional) g501 fixtures ×5 + post-START (v2) | per [interrupted/results/summary.json](../broader-replays/interrupted/results/summary.json) | 0 each (overall_pass=true) | [interrupted/report.md](../broader-replays/interrupted/report.md) | PASS — 234/234 request/reply CRC pairs independent-check clean; resets mid-run allowed fresh completions; STOP-after-START suppressed drive/fetch/RUN | directed |

## Already covered by prior evidence vs run now

**Already covered by prior v2 evidence (re-verified, not re-run):** all HDL cases in the five tables above — 10 wire, 25 load/reload, 12 prefix, 5+1 address-bounds, 3 reset/edge/stop, 6 switch, 6 interrupted/post-start — were compiled against the hash-verified D07-v2 sources (`ffe5f64`) with 20 s / 512 MiB per invocation under the shared lock at run time; every bench hash, source hash, and stored-log SHA-256 in their manifests was re-verified by this record (173/173 inventory/consistency checks — hash/inventory audit, not simulation tests).

**Run now (this record, 2026-11-30):**
1. `B/check.py <copy> --require-invalidate` on a byte-identical copy of the five address-bounds captures — exit 0, regenerated `results.json` byte-identical to the original ([check-rerun/](check-rerun/)). python-only hash/consistency checker (B/check.py on stored VCDs/logs); no HDL rerun, no iverilog/vvp, so the native HDL lock did not apply.
2. `verify.py` audit (as authored, retained) — 173/173 inventory/consistency checks ([hash-verification.json](hash-verification.json)); re-verified read-only by `verify-ro.py` (fresh output, nonzero exit on failure) — 173/173, no drift ([verify-ro/](verify-ro/)).

No other run was missing; nothing was re-run that already had a persisted, hash-verified capture.

## Limitations

- Directed digital validation only: Icarus/VVP 12.0 at the retained 50 ns wrapper clock. Not exhaustive protocol verification, not timing sign-off, and no physical, pad, or FPGA claim (Glasgow C3 remains owner-reserved; no board was programmed or driven).
- The core-permission monitor is passive (hierarchical observation only, `fault_monitor.svh`); no fault injection, no forced internal state, no RTL mutation.
- The check.py rerun validates the stored captures, not a fresh simulation; the fresh-simulation evidence is the pre-existing v2 captures listed above.
- `prefix-verification/results/` and `replay/` logs differ only in the `$finish` path line; `replay/` is authoritative per the manifest.
- V1 `image_tb` case 4 (17-byte entry-16 BEGIN OK) is historical v1 behavior, not a v2 oracle, and was not re-run against v2.
- No synthesis/STA, no gate status change, no re-freeze, no promotion of D07-v2 into the baseline.

## Advisor qualifications (2026-11-30, applied)

From the owner advisor 'fpga chip js' (read-only review of this in-flight record; applied before completion):

1. **verify.py reproducibility — not a command gate (fixed).** As authored, `verify.py` (a) always rewrote the retained `hash-verification.json` and (b) exited 0 even when recorded checks failed. It is retained unmodified for provenance but is not used as a gate. Added `verify-ro.py` (distinct name, fresh outputs): re-runs the same 173 inventory/consistency checks read-only, inspects the retained `hash-verification.json` and reports any drift, writes only to fresh destinations (`verify-ro/hash-verification-ro-20261130.json`, `verify-ro/verify-ro-run-20261130.log`), and exits nonzero when any check fails or drifts. Run 2026-11-30: 173/173 pass, retained summary and checks match (no drift), exit 0; retained file SHA-256 unchanged (`e1a4c3a5…`). The nonzero-exit path was demonstrated non-destructively on a `/tmp` copy (exit 1).
2. **Wording precision (applied).** The saved audit is 173/173 inventory/consistency checks — a hash/manifest inventory audit — not "173 tests". Wording corrected throughout this report and in `tracking-receipt.json` (superseded phrasing: the earlier unqualified "checks" wording).
3. **Independent checker scope (stated).** The independent five-capture checker (`B/check.py --require-invalidate` on the copy) is a **python-only hash/consistency checker — no independent HDL rerun**. The advisor independently regenerated the results/log hashes; they match the retained values.

No HDL rerun, no RTL changes, no gate closure; original outputs are retained unmodified alongside the fixes.

## Key files in this record

- `verify.py` — audit script as authored (retained unmodified; rewrites the retained JSON and always exits 0, so not used as a command gate — see Advisor qualifications).
- `verify-ro.py` + `verify-ro/` — read-only gate per advisor qualification: inspects the retained summary, writes only fresh output (`verify-ro/hash-verification-ro-20261130.json`, `verify-ro/verify-ro-run-20261130.log`), exits nonzero on any failed check or drift.
- `hash-verification.json` — 173 inventory/consistency check results (hash/manifest inventory, not simulation tests; B17 baseline 7/7 vs freeze manifest, candidate 7/7, all manifest bench/source/log hashes, monitor-line evidence, verdicts).
- `check-rerun/captures-copy/` — byte-identical copy of the address-bounds captures; `check-rerun.log`, `check-rerun-result.json` (argv, exit 0, stdout, log sha).
- `tracking-receipt.json` — source/bench/tool hashes, per-case exit codes, log SHAs, assumptions.
