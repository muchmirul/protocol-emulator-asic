# Proposed T2-T6 gate-level acceptance checks — DRAFT (2026-12-15)

> **Successor revision (2026-12-15, ROUND 2):** round-2 successor of
> ba1db30b, corrected per D-20261215-advisor-rereview-criterion-b-round2
> (recorded at commit d43d9b81; same decision record,
> evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md)
> plus the T2-T6 source-check addendum. The round-1 successor (ba1db30b)
> corrected the d01c/d0a1b69b draft per
> D-20261215-advisor-rereview-criterion-b; the original is preserved in git
> history at d0a1b69b. This revision is DOCUMENTS ONLY: no simulation, no
> implementation, no execution approval.

**STATUS: DRAFT FOR HUMAN REVIEW. NOT AN AUTHORIZATION. NOT EXECUTED.**
These five cases are ELIGIBLE ONLY after a qualifying CASE-3 PASS under a
future prospective one-shot authorization (companion document:
runcard-v2-draft.md in this directory). On record: T2-T6 are NOT RUN / HOLD
(D-20261215-case3-verdict-adjudication Q2; D-20261214-g607-request-changes
item 3 — both in
evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md).
No binary was built, ported, or run for this document.

## 1. Case names and the T2-T6 labeling reconciliation

The five proposed cases use the acceptance-tb case names exactly as recorded
in the RTL-control results.xml
(evidence/G6/gls-evidence-d07v2-2026-12-14/03-rtl-control/results.xml, which
lists all six testcase names). DISCLOSED source correction: the attempt1
gate-level XML (01-verdicts/gls-results.xml) contains ONLY T1
(reset_idle_contract, failure) — it is NOT the source of the five names:

| label | acceptance-tb case name | one-line scope (from the tb header) |
|---|---|---|
| T2 | framed_crc_reject | CRC-protected frame reject + sticky ALERT + RECOVER |
| T3 | load_arm_run_tx | load image, arm, run, 8N1 TX bytes captured on P0 |
| T4 | stop_returns_ready | framed STOP -> STOPPED, host ready again, pins safe |
| T5 | limit_expiry_fault | run limit expiry -> FAULT, ALERT, reason 0x11 |
| T6 | reinit_after_reset | reset after fault, full reload + rerun works |

Naming reconciliation (from
evidence/G6/gls-evidence-d07v2-2026-12-14/02-not-run-cases.md, which follows
the run record):
- The attempt1 run record GROUPS the unrun cases as `T2_T3_T4_remaining_gls`
  (NOT-RUN) and `T6_family_gls` (NOT-RUN); this document lists both namings
  so no reader infers a pass.
- The approved GLS plan's T-matrix
  (evidence/tracking/g605-d07v2-gls-plan-2026-12-12/plan.md) is BROADER than
  the 6-case acceptance tb (T1 reset 5 checks; T2 load 4; T3 run 15 baseline
  cases + discipline + SDF subset + optional watchdog; T4 pin 4; T5
  equivalence/annotation dispositions; T6 family T6.1-T6.4). NONE of that
  broader matrix was executed at gate level. This proposal covers ONLY the
  five acceptance-tb cases; claiming more would be a T-matrix overclaim.
- T1 (reset_idle_contract) is EXCLUDED from any future run: its attempt1 FAIL
  verdict is preserved and separate
  (evidence/G6/gls-evidence-d07v2-2026-12-14/01-verdicts/).

## 2. D07-v2 framing baseline (applies to every case)

- LEN convention (corrected oracle): response LEN byte = result_bytes + 1
  (STATUS counted); wire frame = OPCODE|0x80, LEN, LEN bytes, 2 CRC bytes
  (total LEN + 4). Checkers written for the pre-fix convention mis-frame by
  one byte. Source of the convention: owner-approved G5.03 Option B
  (2026-12-09, commit b2f15f0); restated in
  evidence/G7/g701-release-docs-2026-12-15/ARCHITECTURE-OPERATION.md. The
  acceptance tb itself already encodes the corrected convention: its
  response receiver reads the LEN byte, then LEN-1 result bytes, then 2 CRC
  bytes (total LEN + 4), with the CRC spanning opcode+LEN+LEN bytes —
  verified against the tracked tb copy in Set E 04-harness/tb_gls.sv.
- RTL-control baseline 6/6 PASS (Set E): the SAME acceptance tb, unedited
  (source sha256 a8ffa3ccb8508c376aba0318eeeef8a99b4659dd997e263f2ae2bb94ac6e935a),
  passed 6/6 cases (errs=0) against the D07-v2 RTL at 50 ns clock, $finish at
  13,101,475,000 ps (13.1 ms sim). DISCLOSED scope of this baseline: the 6/6
  is useful evidence that the tb encodes the corrected convention and passes
  at RTL level; it is NOT proof that a later gate-level failure cannot be a
  bench/model problem — any gate-level failure must be root-caused, not
  auto-attributed to the gates. Evidence:
  evidence/G6/gls-evidence-d07v2-2026-12-14/03-rtl-control/ (result + full
  log + results.xml + manifest with the 7 RTL file pins, re-verified
  2026-12-15). An RTL-level PASS is NOT a gate-level pass.
- The gate-level run used the tb plus one disclosed edit (xmon instantiation;
  edited tb sha256
  e7fa0d04893304044ef0d1390fa7734efdd1ea2c0dec34b14e6a1b87665854fd; the diff
  is the 3 added lines in tb_gls.diff — tracked in Set E 04-harness/).

## 3. Harness requirements (acceptance-tb conventions; separate binary)

The prior executor flagged that T2-T6 require a SEPARATE binary ported from
the acceptance tb with the acceptance-tb conventions — not the CASE-3 tb
(which uses the watchdog-bench pad framing). Requirements for that future
binary (specification only; implementation deferred to post-approval and
hash-pinned before any launch):

1. Base: the acceptance tb (pristine source pin a8ffa3cc... above) with the
   one disclosed xmon edit; gate-level DUT = the pinned mapped netlist
   (164f1be2...dd3b). No RTL in the sim.
2. Conventions verified against the pinned tb source, with the round-2
   source-check corrections below: 20 MHz clock (50 ns period); status
   sampled at negedge; every wait bounded; registered pull-up pad model
   (uio_in <= pad; pad = oe ? out : 1); global watchdog $fatal at 30 ms sim.
   SOURCE-CHECK CORRECTIONS (this revision REPLACES the earlier blanket
   claims, per D-20261215-advisor-rereview-criterion-b-round2): (i) "stimulus
   driven on negedge" is NOT universally true of the stock tb — in send_nib
   (tb_gls.sv:90-103) the next nibble samples H_READY when called and, if
   ready is already high, drives H_VALID/data immediately on the preceding
   nibble's posedge; the negedge wait (tb_gls.sv:90-93) occurs only while
   H_READY is low. (ii) "X tolerated ONLY during reset" is REMOVED as a
   blanket claim: the X-escape monitor (xmon_gls.sv:14-21) sets `released`
   only when settle > 2, so the first monitored negedge follows the THIRD
   consecutive rst_n-high posedge (:16) — that monitor is NOT evidence about
   the earlier settle window, and no general X-tolerance claim about the
   stock tb is made here. These are HISTORICAL timings of the pinned stock
   tb, NOT a prescription for any future driver: any future stimulus-timing
   or X-policy requirement for the new binary is separately specified and
   hash-pinned in the pre-launch addendum; the PROPOSED REQUIREMENTS below
   govern the new binary independently of the stock tb's timing.
   DISCLOSED existing-bench behavior: the stock tb's waits are X-sensitive
   (`while (!hready)` / `while (!rvalid)` loops do not fire when the signal
   is X — they skip), and some handshake signals deassert at posedge (hvalid
   tb_gls.sv:95; rready tb_gls.sv:133,140). PROPOSED REQUIREMENT: the new
   binary explicitly checks the KNOWN values of LEN, frame CRC, handshake
   (H_READY/R_VALID) and RUNNING with !== comparisons, rather than relying on
   those waits/comparisons; the waits remain bounded timeouts only.
3. Pin-level X-escape monitor instantiated (xmon_gls.sv, sha256
   af1fa1d4f6041b4774de72f5211c994b427eaefd007a584e1c90b5ee9393bec6).
   DISCLOSED existing behavior (xmon_gls.sv:14-25, source-checked): sampling
   is on negedge clk once `released` is set — `released` is set only when
   settle > 2, i.e. the first monitored negedge follows the THIRD consecutive
   rst_n-high posedge (:14-18); the monitor is therefore NOT evidence about
   the earlier settle window (the header comment's "+2-cycle settle"
   wording describes this same condition); each X observation PRINTS
   XMON-FAIL but the monitor aborts only above 20 events (:24) and does not
   increment the tb error counter; internal-node X is not covered (header
   lines 3-7). EXACT X sampling window for the proposed binary: negedge clk,
   after reset release with the same settle condition (first monitored
   negedge follows the third consecutive rst_n-high posedge), pins
   uo_out/uio_out/uio_oe/pad only. PROPOSED REQUIREMENT: a separately pinned
   fail-fast wrapper/edit treats the FIRST XMON-FAIL as an immediate case
   failure.
3a. Fail-fast vs stock accumulation (disclosed existing behavior): the stock
   acceptance tb ACCUMULATES opcode/CRC/check errors (cur_errs;
   tb_gls.sv:164-195) and reports at case end; it does NOT stop on first
   failure. PROPOSED REQUIREMENT: the new binary uses a separately pinned
   fail-fast edit/wrapper (pinned separately from the pristine a8ffa3cc...
   source) that aborts on the first failed check; the stock accumulating
   behavior is documented as existing bench behavior, NOT as the proposed
   requirement.
3b. No scored T1 replay in the new binary: the startup reset/release/settle
   sequence (tb_gls.sv:585-586) is kept, but the reset_idle_contract checks
   and its case_report are NOT scored (:587-592 excluded) — T1's attempt1
   FAIL verdict is preserved and T1 remains excluded.
4. X policy: every check compares with !== against KNOWN expected values.
   X-on-a-checked-net = FAIL. X is never treated as a match. No check is ever
   skipped to let the run continue.
5. The 129 genuinely-un-reset datapath FF bits (enumeration:
   cone_ff_leaves.json 85f4ff32...; record_data 104 + core.arg 20 +
   alt_row 4 + data_unit.running 1) carry the SAME preregistered time-zero
   0-fill as the CASE-3 card (runcard-v2-draft.md section 5) — these cases
   exercise control/pin behavior where RTL relies on if(X)-fallthrough that
   the gate-level cones do not reproduce. Any X seen outside that disclosed
   set is a finding, recorded, not patched.
6. Stop rule: identical to runcard-v2-draft.md section 9 (stop on ANY
   mismatch including a suspected harness defect; post-launch abort ends the
   attempt; no retry, no seed search). Per-case verdicts PASS/FAIL/
   INCONCLUSIVE/NOT RUN.
7. Launcher: identical requirements to runcard-v2-draft.md section 10
   (fresh compile; refuse stale output on compile failure; single scored run
   per authorization; new output directory; full ledger).
8. Image stimulus data: the two Step-0 G2.04 goldens used by the acceptance
   tb (uart_tx image for T3/T6; uart_rx_fastlimit image for T5) — stimulus
   data only; ALL expectations come from the G1.03/G3.03 wire contract, as in
   the tb header.

## 4. The five proposed cases — stimulus, expected observations, preregistration

Each case below lists the checks as encoded in the pinned acceptance tb
(verified against the tracked copy in Set E 04-harness/tb_gls.sv). Expected
values are known values; any X on a checked net fails the case.

### T2 framed_crc_reject
- Stimulus: (a) a valid-format frame with a deliberately CORRUPTED CRC;
  (b) RECOVER; (c) an illegal opcode (0x3F) with valid CRC; (d) RECOVER again.
- Expected observations (known-value checks):
  - (a) response status == 0x03 (S_BADCRC); sticky ALERT pin == 1; RUNNING == 0.
  - (b) RECOVER status == 0x00; ALERT == 0.
  - (c) response status == 0x01 (S_BADOPEC); ALERT == 1.
  - (d) RECOVER status == 0x00; ALERT == 0; uio_oe == 0x00 sampled at the end
    of the case (tb_gls.sv:617 — a single end-of-case sample; DISCLOSED: this
    is NOT a continuous "throughout" assertion).
- Gate-level note: pure host-path behavior; no core datapath X exposure
  expected; this case is also the earliest detector of any residual pin X.

### T3 load_arm_run_tx
- Stimulus: load the uart_tx image (img_oe = 0x01), ARM with tx_count 16,
  START; bounded wait for run end; capture 16 UART 8N1 bytes on P0.
  Bound scoping (tb_gls.sv:198-210, called with 80000 at :626): the 80,000-
  cycle bound applies SEPARATELY to the RUNNING rise wait and the RUNNING
  fall wait; the post-run capture-done wait is separately bounded at 60,000
  negedges (tb_gls.sv:628).
- Expected observations:
  - UART capture: NO framing errors, checked PER STOP BIT with first-bad-stop
    failure — the first bad stop bit fails the case immediately. DISCLOSED
    false-pass path in the stock tb: `cap_fe` is 1 bit (tb_gls.sv:548) and
    increments per bad stop (:567-570), so exactly two bad stops wrap the
    count to zero and the `cap_fe == 0` check (:629) would PASS; the proposed
    binary must NOT equate cap_fe == 0 with all 16 stops good. Per-command
    success/framing checks are preserved.
  - All 16 captured bytes === the TX pattern (known-value checks).
  - STAT state == ST_DONE (4'h6); uio_oe == 0x00 after the run.
- Gate-level note: exercises the core datapath end-to-end (program fetch,
  serial TX). The 129-bit 0-fill applies; any X escaping to pins fails.

### T4 stop_returns_ready
- Stimulus: framed STOP (opcode 0x7F) issued FROM DONE — the run has already
  completed (ST_DONE in the T3 flow); DISCLOSED: this is NOT preemption of a
  running program. Bounded settle.
- Expected observations:
  - STOP response status == 0x00; H_READY returns to 1; RUNNING == 0;
    ALERT == 0; uio_oe == 0x00; STAT state == ST_STOPPED (4'h7).
- Gate-level note: STOP-priority path at the host level (distinct from the
  CASE-3 collision scenario, which is the deadline-collision witness).

### T5 limit_expiry_fault
- Stimulus: load the uart_rx_fastlimit image (img_oe = 0x00), ARM with
  tx_count 0, START; bounded wait for the global run limit to expire with an
  idle line. Bound scoping (tb_gls.sv:198-210, called with 400000 at :654):
  the 400,000-cycle bound applies SEPARATELY to the RUNNING rise wait and
  the RUNNING fall wait (up to 20 ms sim each phase worst case, inside the
  30 ms suite watchdog).
- Expected observations:
  - ALERT == 1; RUNNING == 0; uio_oe == 0x00; STAT state == ST_FAULT (4'h8).
  - STATUS frame: fault reason {resb[2][3:0], resb[1][7:4]} == 0x11 as an
    explicit known-value check (tb_gls.sv:663; limit expiry; the reason field
    straddles the STATUS result byte boundary per G3.03 sec.5) — not inferred
    from X-sensitive waits.
- Gate-level note: the watchdog/limit path (2,000,000-cycle internal counter;
  the image's own limit fires first). Budget note: this is the longest case —
  up to 20 ms sim per wait phase at gate level (the 400,000-cycle bound
  applies to the RUNNING-rise and RUNNING-fall waits SEPARATELY; 20 ms is a
  per-phase worst case, NOT an overall T5 cap), inside the 30 ms SUITE cap —
  see runcard-v2-draft.md section 11 estimates.

### T6 reinit_after_reset
- Stimulus: rst_n pulse (4 negedges low) after the T5 fault; then a full
  reload + ARM + START of the uart_tx image.
- Expected observations:
  - after re-reset idle contract: H_READY == 1, R_VALID == 0, RUNNING == 0,
    ALERT == 0, uio_oe == 0x00;
  - after the rerun: STAT state == ST_DONE (4'h6) again.
- Gate-level note: verifies reset re-establishes host control after a fault;
  it does NOT re-run the scored T1 reset/idle contract (excluded; attempt1
  T1 FAIL preserved).

## 5. Preregistration fields (required per case before any authorized launch)

For each case, the future run card addendum must record: case name; tb source
+ edit pins; DUT netlist pin; image/stimulus data identity; every bounded-wait
limit; every expected value (as known-value checks, per section 4); the X
policy statement; the per-case and total budget; the stop-rule citation; and
the verdict mapping (PASS requires ALL checks with known values and no X on
any checked/sampled net; a mismatch or prohibited X at a REACHED check =>
FAIL; a harness abort BEFORE the case's checks are reached => INCONCLUSIVE /
not exercised; earlier per-case results preserved; anything unmappable =>
INCONCLUSIVE, not PASS — per runcard-v2-draft.md section 9 item 5 (the sole
verdict rule) as corrected by D-20261215-advisor-rereview-criterion-b and
-20261215-advisor-rereview-criterion-b-round2).

## 6. Eligibility and conditions

1. Eligibility: T2-T6 run ONLY after a qualifying CASE-3 PASS under a future
   authorization (CASE-3 first; stop-on-first-failure across the whole run).
   DISCLOSED: the T2-T6 acceptance binary is a SEPARATE invocation from the
   single CASE-3 invocation — it is held until explicitly enabled by its own
   authorization; a proxy-based CASE-3 result pending adjudication does not
   unlock it (runcard-v2-draft.md sections 8, 9.7).
2. Even a full T2-T6 PASS at gate level would NOT erase the attempt1 T1 FAIL,
   would not prove reset safety, timing, silicon behavior, or full GLS
   closure, and would not by itself satisfy criterion (b) without explicit
   human disposition. Functional zero-delay GLS with the disclosed cell-model
   variant: no SDF, no timing, no pad/electrical behavior, no silicon claim.
3. This proposal changes no gate, status, or decision. G6.07 stays REQUEST
   CHANGES; release is not approved; human review (REQ-026/027) is pending.
