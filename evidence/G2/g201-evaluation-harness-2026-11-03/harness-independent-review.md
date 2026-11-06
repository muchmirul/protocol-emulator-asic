# Independent integration review — existing B64 observation harness

Date: 2026-11-03. **Read-only AI review; not G2.01 acceptance or human certification.**

## Result

The supplied native artifacts show a working, passive observation path for the **fixed B64 witness**, not a common executable evaluator for three candidates. I found no observed DUT-source correctness defect. The three exercised action/terminal sequences agree with the stated witness. Three evidence-integrity gaps need narrow fixes before claiming that the CLI verifies source provenance and complete trace capture: build-source binding, end-of-capture checking, and output-intent pin-event checking. A timeout claim also needs precise wording: this witness establishes **high at expiry**, not simultaneous successful-WAIT versus expiry priority.

**G2.01 cannot close literally:** owner disposition on candidate count/families, bounded members and the completion boundary remains unanswered. No A/C/reset implementation or architecture choice follows from this review. Full protocols, reset implementation and physical qualification are deliberately outside this harness check, not defects to repair here.

## Scope and method

Read `AGENTS.md`, `docs/g1-approval.md`, `docs/workflow-separation.md`, the supplied `notion-theses-harness-start.json` and `notion-task-harness-start.json`, `harness-gap-review.md`, and `acceptance-gap-audit.md`. Reviewed current workspace sources/contracts/docs by reading files, and read the supplied native compile/assembly/run logs, command records, source snapshots and raw JSONL records. Existing root results were inspected, not rerun. No tests, project imports, shell commands, simulation, physical job, Notion changes, archive access, or source edits were performed by this review. Only this new private report was written.

Paths below are repository-relative unless stated. `H` means `examples/g2-evaluation-harness`; `N` means the supplied private `harness-validation/native-20261103T085539941646Z` directory in this report's parent. Line references describe the versions read during this review; source hashes at the end make that boundary explicit. The root is actively fixing findings; those later changes need their own readback and fresh results.

## Observed native results and sound design choices

- `N/{happy,timeout,stop}/command-records.json` records assembler, compile and native simulation exit0. `N/unittest.log` records **12 tests passed** in the root's existing invocation. This review did not execute them. Root later reported three CLI passes, but source/evidence binding is separately qualified below.
- Each raw trace has139 edge observations. Happy has11 pin records, timeout7 and stop3. Public RUN entry is edge39, at1925000ps, with post `run_ticks=0`; execution tick1 is edge40. The last settled edge is139 at6925001ps. Logs finish at6927000ps.
- Happy: DATA tick12/PC0 loads A6; ACT tick30/PC1 stores Shift4D and Driven1 from old A6; WAIT tick48/PC2; TERM tick49/PC3, done1/fault0/reason01. Timeout: DATA12 and ACT30 only, then fault reason11 at attempted tick80, stored tick79. STOP: DATA12 only; public STOP suppresses ACT30, leaves ShiftA6/Driven0, reason03, stored tick29. These are directly visible in raw records and the native log, not inferred from prose.
- **Python is analysis only.** `check_trace.py:37–41` extracts labels/fields from recorded rows; `:104–247` checks/join observations and counts readiness categories; `make_manifest.py` hashes artifacts. Neither schedules candidate operations, creates pin behavior, or substitutes a hardware cycle model. The existing assembler only encodes loaded controls. `b64_harness_tb.sv:33–47,76–118` uses public loader/start/STOP and resolved-wire inputs; peer delays are fixed from the public START edge. `b64_observer.sv` contains hierarchical reads only, no DUT writes/control drivers.
- **Old fire/PC and timestamps are correctly separated.** `b64_observer.sv:50–87` snapshots old combinational fire, active row/PC, response and readiness signals before nonblocking commit. `:88–112` emits settled post-state1ps later. `OBSERVER.md:39–44` and `trace-contract.json:87` correctly disclose that event `time_ps` is the post sample timestamp. Integer ps conversion is valid for this short1ps-grid fixture. No unqualified long-run real-time precision is claimed.
- **Pin path preserves actual emitted callbacks, X/Z and subclock pulse.** `b64_observer.sv:22–48` has no clock sample, #0 wait, merge, or binary coercion. Happy raw records contain distinct same-timestamp peer-change and resolved-wire snapshots at3682000,3692000 and4182000ps, preserving the10ns P2 pulse. P7 remains Z and P6 X. A peer-release callback can still show old raw low before resolution; this is honestly documented at `OBSERVER.md:46–55`. It is not a promise that every simulator-internal delta transition can be reconstructed. No actual lost subclock pulse was found in the supplied capture.
- **B64 memory phases are observable, not free memory.** Byte requests ticks1–8 produce registered post responses on those edges, followed by old-response assembly on ticks2–9. Initial active visibility is post9; first TX request10, response-valid post11 and old-response DATA consume12. `check_trace.py:177–222` checks these phase joins. The metrics explicitly distinguish pre/post phases even when request and response share an edge number. This is the fixed B64 pipeline, not the separate `g2_record_fetch` component or a physical RAM timing result.
- **Old lookahead validity is not confused with new fill.** Adapter `:18–20` derives promotion from old `look_valid`; checker `:158–167` requires old validity and prohibits non-TERM retirement with old-invalid lookahead from yielding active-valid immediately. Native happy shows cold fill, a partial successor fetch at DATA12, old-valid handoffs at ACT30 and WAIT48. It does **not** exercise final-lane fill coincident with retirement; the unit test `test_old_lookahead_source_required` is a smaller old-valid mutation, not a native regression of that exact tie. Retain the existing B late-fill regression as separate evidence; do not claim the new witness reran it.
- **Stall counting is intentionally overlapping.** `check_trace.py:223–246` counts readiness/occupancy labels on nonfiring RUN edges. `lookahead_unavailable` can coexist with scheduled hold or input wait without being the causal blocker. The output explicitly says overlap and “not attributed lost cycles.” This is honest observability, not additive stall attribution and not a hidden timing repair. No defect is inferred from overlapping counts.
- **Cost omissions remain unknown.** Current `cost-b64.json` has all eight categories, itemizes actual arrays and duplicated control/response state, and keeps missing support null. `COST.md:31–87` distinguishes267 declared/262 favorable optimized execution bits,107 existing support bits, and absent whole-chip cost. The provisional256 mismatch is reported without rejection or changed limits. This review did not revalidate the historical synthesis arithmetic or manufacturing sources. The cost worker owns that separate documentary validation.

## Findings needing a small fix or corrected claim

### 1. Build producer sources are not actually bound by the original manifest generator

**Evidence-integrity defect, not an observed source mismatch.** In the reviewed initial `make_manifest.py:38–52` (the later basename option shifted this to `:41–55`), observer/TB/program/assembler/model roles are hashed from live `HERE`/`ROOT` files after the build. The generator does not consume `N/source-identity.json` or its frozen snapshots. `check_trace.py:310–336` verifies each declared file hash, not that those bytes produced `simulation.vvp` and the trace. A source changed after compilation could therefore be honestly hashed as its new bytes but falsely associated with the older native result.

The supplied N snapshots and live B64/serial/observer/TB/program hashes **do match** on readback; this is not an allegation of a current mismatch. It is an unenforced producer-chain invariant. Rebuilding under unchanged source does not by itself fix the generator.

**Smallest fix:** record/freeze producer inputs before commands; compile/assemble those exact snapshot paths; bind the immutable source identity and command records; have the checker require model/observer/TB/program identities to agree with that build identity. Keep checker/analysis-time and cost-document identities separate from producer inputs. Preserve the old attempts with this gap stated.

**Root disposition received:** root agreed and plans a fresh build from pre-recorded snapshots including assembler/program, then a generator/checker change that enforces those identities. At report write, this disposition is a plan, not independently validated by this reviewer.

### 2. Complete fixed-window capture is not checked

**Trace completeness gap.** `check_envelope:55–101` checks consecutive edge IDs and adjacent50ns periods but no expected last edge/end marker. `check_witness:275–302` requires the named terminal edge and pulses, not the declared100-tick observation window. A trace ending just after the scenario's terminal can satisfy all these checks after its manifest hash is refreshed, even though `b64_harness_tb.sv:113–116` and `OBSERVER.md:138–140` declare capture through100 ticks. The actual supplied traces are complete through edge139; no current truncation was found.

**Smallest fix:** for this fixed witness require the last expected settled edge at RUN entry+100 periods (and its off-RUN terminal state), or record and check a native end marker. Do not introduce a general capture service. Add a truncated-tail negative to the existing checker tests when making that claim.

### 3. DUT output-intent pin callbacks are not independently required

**Capture sensitivity gap.** The checker validates P2 peer pulse events (`check_witness:287–301`) and old/post ACT effects, but does not join async `pin_value`/`pin_oe` events to the post-edge intent transitions. In actual happy trace seq71 at3425000ps records ACT30 P0 value/OE becoming1; seq97 at4375000ps records terminal release. Deleting the ACT30 pin record and resequencing does not affect any currently checked P2 timestamp or post-edge expectation. Therefore a missing DUT-intent pin event could go undetected even though edge snapshots remain correct.

**Smallest fix:** require fixed-witness ACT and terminal-release intent callbacks at their native edge timestamps, or join the last emitted intent at each settled edge to post-state. Preserve callback order limits: do not assert artificial delta causality or require raw resolution in the first driver-change callback. Add one dropped-output-event negative. No change to HDL behavior is needed.

### 4. High-at-expiry is not a successful-WAIT/expiry tie

**Claim limitation, not a DUT bug.** Raw timeout edge119 (attempted tick80) has `observed=zx111111`, `wait_predicate=1`, `wait_expired=1`, **`wait_success=0`**, `fire=0`, `reject=1`. The release1ps before tick80 (`b64_harness_tb.sv:105–106`) makes input high old at the edge, but the witness needs stable-span2 and has just begun that match. `check_trace.py:285–286` requires predicate/expiry/reject, not success. The test name `test_stop_forbidden_effect_and_timeout_tie` (`test_check_trace.py:233–243`) must not be quoted as native successful-condition-versus-expiry proof.

**Smallest fix now:** call this high-at-expiry rejection and explicitly leave successful-WAIT/expiry tie untested. No need to add a new native scenario during this scope. STOP does exercise suppression of due shift/drive/GPIO at tick30, but no RX byte is pending and no live OE has yet asserted; do not claim STOP-on-RX-commit, complete-prefix, general pending-memory cancellation, watchdog expiry, asynchronous release, or clock-loss qualification.

## Scope restrictions, not present-fixture bugs

- `check_trace.py:219–220` requires TX consume exactly one edge after response-valid. That is correct for the untimed DATA witness, but a legal future timed DATA may hold its response for more cycles. The code/CLI is explicitly fixed-witness, so do not advertise it as an arbitrary-B64-program checker. If that scope expands, join the outstanding response until consumed rather than demand next-edge consumption.
- The memory join's linear lane progression and response cancellation assumptions (`:172–176,184–200`) fit this fixed linear witness. Taken branch/call/loop, stale-fetch cancellation, RX publication and partial-result lifetime are not exercised. The later checker scope note explicitly lists these as not established. They are not reasons to implement A/C, a new reset controller, or all protocols now.
- Binary readiness/control unknowns are not all rejected generically; valid witness effects/rows are independently checked and unused inputs preserve X/Z. This is not a generic X-propagation/formal checker or an electrical contention qualification.
- `check_manifest:346–353` rejects a missing category and numeric zero for missing cost. It does not independently recount all source storage or qualify missing hardware. The separately identified documentary cost validation supplies stronger accounting; do not promote the simple per-run check into whole-system cost certification.

## Reproduction documentation

`README.md:34–65` gives correct assembler argument order, explicit wrapper compile/run paths, lower-case plusargs and checker/unittest commands. BUILD/NEW are explained placeholders for fresh directories; command logs and exit capture are deliberately required separately, not fabricated by the manifest tool. No native source edits are necessary for reproduction.

Two small documentary issues existed at read time:

1. `OBSERVER.md:18` writes `<NEW>/pins.vcd`; maker expects `<run>/trace.vcd`. Its standalone waveform entrypoint is usable, but a reader following it then invoking the maker gets a missing file. Align the example filename or state that the maker uses README's separate BUILD/run layout.
2. `README.md:14` references `bounded-definitions-review.md`, which was not present in H during this review. The root may be preparing it; do not leave a dangling authoritative-definition link in a final package.

## Completion judgment

The bounded trace adapter advances the literal observations: emitted pin changes, old operations, overlapping readiness/stall labels, actual B64 memory phases, and itemized present/missing cost. It does not settle the literal three-candidate Output. The task is still **In progress** until owner answers scope/member/completion-boundary questions and the applicable bounded definitions/evaluator review is complete. This need not become full G2.02–.04 protocol mappings, G2.05 physical closure, or architecture selection.

## Identity at review boundary

Native N source identity, snapshots and live source hashes match:

| Source | SHA-256 |
|---|---|
| `examples/g2-connected-model/candidate-b/g2_b64.sv` | `fc9e90d4717e9437d1753fec85fd23cc405ac95f131355300d7a0ebff5b5a6af` |
| `examples/g2-connected-model/g2_serial_slice.sv` | `1d51a3d3ff154882e80fc77fd682ff99ae617122d9d66facdb94ef70aa5cc1f4` |
| `H/b64_observer.sv` | `746ceb64150dcedf7199604866851352f3ad869c1b6a42724dc525fc4b1cf1aa` |
| `H/b64_harness_tb.sv` | `1af220656c0c047e5ffed7fd6d39a19c3cbc420601f7a3d878f904a20b27d2f2` |
| `H/programs/observer-witness.json` | `63dd7b1b59fbabf760b46b18d459a81e66f469ccabcc378f2563302f1e50c73f` |

Initial inspected analysis/document hashes (before root's in-flight fixes):

| File under H | SHA-256 |
|---|---|
| `check_trace.py` | `ad4a1024296dee2425347431357b0644cfde9f90d320acebdf8dbaec7fc9776a` |
| `test_check_trace.py` | `ebee32157af616744675988a246f518237f4b982e20208a4cc84373419bbbc1e` |
| `make_manifest.py` | `732df2b00977856d39193f3f58c4b0454f35118cc7c360cdeb40a4409bbd5665` |
| `trace-contract.json` | `fc635f6fa277a40d4b335a082daa2e581537c83674ce3226913239cd4584a64e` |
| `common-assumptions.json` | `93f99da08be95a45d96d5abb92a11f25a2203084ef4fae1f51b8b70893f6f5f8` |
| `cost-b64.json` | `f3720c37c94fe3e6e09043113804c059d6f7601614dd53b442028ee8491ece63` |

No assumptions or constants were changed by this review. Simplified digital/fixture constants are reported as already declared, never adopted as G1 changes. Final fixed sources, native attempts and disposition must be bound by the root's subsequent evidence, not by this initial-version review.


## Post-fix static readback before handoff

The root asked for a final maker-contract readback, then stop. This subsection records **code/document inspection only**; no new test or native result was executed or certified here.

- `freeze_build.py:9–35` now creates a new build directory, snapshots both authoritative models, observer, TB, program, assembler and wrapper, and writes their source/role/hash identity before native commands. This preserves existing model bytes; it does not introduce a second hardware implementation.
- `make_manifest.py:35–62` now reads that build identity, rejects changed snapshots and missing producer roles, and binds the exact snapshot artifacts rather than mutable live model/observer/TB/program files. It includes the build identity, compile/assembly logs and executable. `check_trace.py:341–380,414–418` now cross-checks source snapshot hash/role with manifest artifacts and requires both models plus observer/TB/program/assembler. This addresses finding1's specific live-source-labeling defect on static inspection. The root's new command records must still show actual assembly/compile of these snapshot paths; this is evidence provenance, not cryptographic proof that a compiler executed honestly.
- `check_trace.py:270–278` now requires139 paired edges, first settled timestamp25001ps, RUN entry1925001ps and last6925001ps. This addresses finding2's fixed-window truncation gap on static inspection.
- `check_trace.py:250–267` now requires an event-driven callback at the native edge timestamp for each known output-intent transition and compares timestamp-final intent to post-edge intent. It retains all raw callback records and does not infer delta ordering. This addresses finding3's missing ACT/terminal output-event sensitivity on static inspection.
- README reproduction now freezes first and assembles/compiles exact snapshot paths. It explicitly limits timeout to high-at-expiry, not successful-WAIT-versus-expiry. `OBSERVER.md` now uses `trace.vcd`, matching the maker; `bounded-definitions-review.md` now exists. The two documentary issues noted above are therefore resolved by readback.

Current code hashes at this readback:

| File under H | SHA-256 |
|---|---|
| `freeze_build.py` | `746b99b664509dba6b8f1e924c67cbb33d0ab46f55ae6de5b38be7b3291ee09d` |
| `make_manifest.py` | `2a685ffff9c4acca330384ac0b66e751d503df5ee184e075c2c17a1ed1cd8830` |
| `check_trace.py` | `f37324c4bad43bb1bb32c8f0d55a7770db8fe0b5761b8bb7dbe7db4b66ce7f00` |
| `test_check_trace.py` | `0aa4a4659b01e258f0703e1d9a14df2c8ad59bbbb4fb4280dd7207784c9bd184` |

The root subsequently supplied final fresh evidence at `/home/dev/protocol-emulator-asic/evidence/G2/g201-evaluation-harness-2026-11-03/`. I read, but did not execute, `native-01/{happy,timeout,stop}/{command-records.json,manifest.json,checks.json}`, frozen `source-identity.json` and snapshots, `unittest.log`, and `negative-summary.json`. Commands explicitly assemble the frozen assembler/program and compile the frozen model/observer/TB paths. All seven frozen input hashes match their records; manifest producer roles point to those snapshots. Authoritative B64/serial and native observer/TB/program retain the unchanged hashes above.

Final result-file readback: native freeze/assemble/compile and all three simulations record exit0; final CLI `ok=true` with happy11920, timeout11929, stop11660 checks and no errors; unittest log records14 passed. All12 retained mutations report `ok=false`, exit1. The new findings are specifically sensitive: source-snapshot-edit fails snapshot SHA256 and artifact join; tail-truncated fails139-edge/last-time checks; act-pin-lost and terminal-pin-lost fail missing output callback at edges69/88. Other negatives cover old fire, image response, pulse loss, X coercion, STOP effect, timeout reason, native failure and zero unknown cost. This is readback of root-run evidence, not a new reviewer execution or human certification.

**Final reviewer result:** all three narrow integrity defects are fixed in the read-back code and supported by the fresh positive/negative artifact results. No remaining observed native HDL defect is asserted by this audit. The fixed witness is supportable within its stated limits. G2.01 remains owner-scope/member/completion-boundary blocked; no acceptance or architecture approval is claimed. No assumptions or constants changed by this reviewer.
