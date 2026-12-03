# G5.04 coverage/acceptance crosswalk (read-only)

**G504-20261203-crosswalk · 2026-12-03 · DETERMINATION/ANALYSIS only.**
Read-only cross-reference of the existing G5.04 evidence against the G5.04
gap/closure structure. **No new simulation, HDL, native run, checker,
mutation, or fixture was performed; no gate, REQ, or status was changed;
baseline `57c21a7` (B17, `baseline-hw-v0.1`) is unchanged.** This worker
recomputed SHA-256 hashes and read file metadata only. No Notion writes, no
git commit. The only writes are this report and its `report.md.sha256`
sidecar. Append-only: no existing report is rewritten here.

## 1. Canonical gap structure (what is being cross-referenced)

Four gaps, from `report.md` ("Remaining coverage and closure boundary",
2026-11-21T03:23:40Z, frozen), with the disposition recorded in
`checker-scope-status-2026-11-25.md` (2026-11-25T08:36:00Z, evidence level,
NOT gate acceptance):

| # | Gap (report wording, abridged) | 2026-11-25 disposition |
|---|---|---|
| 1 | **Data** — exact READ_RX length/contents, capture counts, independent CRC from raw bytes | Closed (checker scope) via `read-data-endtoend-2026-11-24/` |
| 2 | **Coverage misclassification** — SPI CS / arbitrary PHASE as limited/deferred, not unreachable; assert START/STOP(/stretch) order/count | Closed (checker scope) via `start-stop-order-2026-11-25/` + `exclusion-classification-2026-11-25.md` |
| 3 | **Raw timing and branch path** — a real boundary-timing injection AND a branch-outcome/path injection with an independent pin/row assertion; preserve clean and mutant identities; restore the qualified source | **Carried** (needs new-simulation scope) |
| 4 | **Loader / stop safety** — clean/invalid image controls across invalidation, reset/deselect, illegal start; G5.03 reset/STOP discrepancy remains open | **Carried** (needs new-simulation scope) |

The status note also records: G5.03 reset/STOP stays open separately; G5.05
held-out selection is downstream of G5.04 closure. After that note, the owner
gave a **blanket authorization on 2026-11-25T14:36:08Z (`c09a6a0`, "i
authorize all")** covering, verbatim, "(4a) G5.04 raw boundary-timing/
branch-path injection, new HDL simulation; (4b) G5.04 loader/stop-safety
clean/invalid image fixtures, new HDL simulation" (docs/work-log.md). Two
subdirectories dated 2026-11-25 were then added under that grant:
`boundary-timing-branch-2026-11-25/` and `loader-stop-safety-2026-11-25/`.
This crosswalk assesses them against Gaps 3 and 4.

## 2. Four-gap crosswalk (current status)

Status labels are evidence-level determinations, **not** gate acceptance.

| Gap | Status (2026-12-03) | Evidence | Method | Remaining requirement |
|---|---|---|---|---|
| 1 Data | **Closed (evidence level, checker scope)** — unchanged since 2026-11-25 | `read-data-endtoend-2026-11-24/report.md`: DUT READ_RX compared to independently decoded wire read payload, 5/5 PASS; reply-frame CRC16 independently recomputed over raw bytes; 2 isolated log mutations detected (data `c369`→`0069`; count 2→3) | Checker-only over retained `i2c-program-fit` captures (no RTL, no simulation) | None for the gap text. (Boundary: confirms retained read data end-to-end consistency; does not close REQ-011.) |
| 2 Coverage misclassification | **Closed (evidence level, checker scope)** — unchanged since 2026-11-25 | `start-stop-order-2026-11-25/report.md`: START/STOP/Sr order-and-count invariants, fresh re-decode of the seven retained B16 traces, 7/7 PASS, 8 isolated mutations detected; `exclusion-classification-2026-11-25.md`: SPI CS / PHASE (and D05 carry-forwards) classified tested / limited-deferred / provably-unreachable with justification | Checker/analysis-only (no RTL, no simulation, no fixtures) | None for the gap text. Caveat carried in both documents: clock-**stretch** is not modeled as a distinct decoder event, so it is classified limited/deferred, not asserted by a check. |
| 3 Raw timing and branch path | **Partial (evidence level)** — new-scope package exists and its content meets the gap text, but the capture provenance is unresolved in the record and no owner disposition is recorded | `boundary-timing-branch-2026-11-25/report.md` + `tracking-receipt.json`: BT cases peer-driven UART RX phase shift PSH=88 (transition at the DUT sample/shift edge, margin 0, bit LOST, byte15 0xD2→0x69) and PSH=89 (margin −1) vs clean PSH=0; BP case one-line DUT core mutant `g2_c128.sv:309` `serial_dir=held_record[111]`→`~held_record[111]` in isolated copy vs clean twin. REV-2 checker verdicts 5/5 PASS (11/11, 11/11, 11/11, 11/11, 12/12); 5/5 negative controls detected; independent oracle decodes raw VCD pin0 on a fixed schedule grid (row oracle V3b, boundary witness V4 on actual VCD transition ticks); stimulus identity V5a; 7/7 sources SHA-256 vs G4.07 freeze manifest; failing REV-1 verdict preserved | **Contested in the record.** The package's per-case `run-receipt.json` files record local `iverilog` compile + `vvp` run per case (exit 0; source hashes before/after; artifact SHA-256 — all re-verified matching the files on disk by this worker), and file mtimes place the run artifacts in this directory 2026-11-30 22:35 (bt-clean) and 2026-12-01 01:57 (other four), before the checker work. But the package report's own scope line cites an advisor directive "work from the five saved captures, no HDL rerun … no new native runs", and the 2026-12-01 work-log entry and the current `PROGRESS.md` both describe the package as **"saved-capture replay … not a fresh HDL run"**. See §4. | (a) Resolve the method provenance: owner/advisor confirmation that the recorded local runs are the source of the five captures (or a fresh authorized rerun) — if the "saved-capture replay, not a fresh HDL run" characterization stands, the "new HDL simulation" component of grant item (4a) is not established in this repository's record. (b) Owner disposition of the package (accept/reject/modify). Minor recorded limitations: PSH=87 (captured side of the boundary) PREDICTED, not observed — boundary pinned on the lost-bit side only; CRC value not printed by TB (crcok only). |
| 4 Loader / stop safety | **Closed (evidence level, new-simulation scope)** — gap text satisfied by the record; gate disposition pending | `loader-stop-safety-2026-11-25/report.md` + `attempt-20261126T082434Z/summary.json`: directed matrix A–E on frozen B17 (bench-only, no RTL change): A-clean valid 256 B image → DONE(01) run_ticks=29113, RECOVER→EMPTY (monitor positive witness); B-incomplete (128/256) → INCOMPLETE(07)→FAULT, sticky 07, ARM/START=BADSTATE; C-badcrc (byte[100] flip, CRC 0x248A≠0x03D6) → IMGCRCE(08)→FAULT; D1/D2 reset/deselect mid-RUN and D5 physical STOP mid-RUN → OE released on 2nd sampled posedge (t 61900→61976), safe EMPTY/STOPPED, START rejected; D3/D4 reset/deselect after DONE → safe EMPTY; E1–E4 START/ARM from EMPTY, START after FAULT, START after RECOVER → BADSTATE(04). **12/12 PASS**, per-case vvp exit 0; first-failure attempt `attempt-20261126T045849Z/` (A-clean S_RANGE bench defect) retained unmodified; 7/7 B17 source hashes vs freeze manifest pre- and post-run | **Fresh HDL simulation** of frozen B17 (`iverilog -g2012` + `vvp +CASE=0..11` per invocation), under the owner's 2026-11-25 blanket authorization `c09a6a0` item (4b); orchestrator + advisor hash verification recorded in docs/work-log.md (2026-11-26 entry) | (a) Owner disposition of the package (no G5.04 closure is recorded; PROGRESS.md: "Neither closes G5.04"). (b) The G5.03 reset/STOP discrepancy (OE held through the 1st sampled edge of reset/deselect/STOP, released on the 2nd) is recorded as a directed observation, **not fixed** and **not counted as first-edge conformance**; it stays open under D07-v2 (adopted 2026-11-25, not installed into B17). Residual scope limits, stated in the package: matrix directed not exhaustive (other invalid-image vectors — multi-byte corruption, other truncation points, misaligned offsets — out of scope); monitor samples `core_start`/core `running` per posedge over rejection windows but not `fetch_accept` or OE per cycle (OE at checkpoints). |

### Context: 2026-11-21 scratch-mutant HDL evidence (adjacent, not credited as closure)

The same tree contains newer-than-the-initial-report 2026-11-21 scratch-RTL
mutant HDL simulations — `native-faults-2026-11-21/` (I²C ACK/NACK
successor-inversion branch faults with committed-PC + digital peer
observations; UART READ_RX XOR-bit-0 data fault), `spi-sample-edge-2026-11-21/`,
`spi-timing-2026-11-21/`, `uart-sample-shift-2026-11-21/` (+86-tick receive
shift), `image-validity-2026-11-21/`, `open-drain-policy-2026-11-21/`,
`fetch-span-2026-11-21/` — each clean/mutant/restored on selected cases
(`spi-timing-2026-11-21/coverage-addendum.md`: "All four fault categories now
have a named native detection for a selected case. This is not full coverage").
The frozen `report.md` header ("No fresh DUT mutation, HDL simulation…")
predates those runs (03:23:40Z vs 03:55Z+); the addendum explicitly
supplements without overriding. No disposition document credits these
selected-case runs as closure of Gaps 3 or 4; they remain prior partial
coverage of adjacent areas only.

Supporting directories confirmed by skim: `i2c-program-fit/` (5 retained
capture sets = inputs of Gap 1 check), `i2c-bus-transcript/` (7 retained B16
traces = inputs of Gap 2 check), `i2c-addressed-peer/`, `i2c-phase-fit/`,
`i2c-read-position/`, `i2c-standard-retiming/` (REQ-011 functional/timing
context, REQ-011 stays open), `single-byte-rx-prefix/` and
`integrated-row-bounds/` (directed digital observations),
`traceability-2026-11-21/` (26-Must matrix; owner-approved reconciliation
2026-11-22: "G5.04 is OPEN, not passed and not signed off").

## 3. Overall closure boundary

**Done (evidence level):**
- Gap 1 (Data) and Gap 2 (Coverage misclassification) were closed in
  checker scope on 2026-11-24/25 and remain closed; no further
  checker-only gap in the table was left unaddressed by the 2026-11-25
  status note, and this crosswalk finds no change.
- Gap 4 (Loader/stop safety) gap text is satisfied by the 2026-11-26
  12/12 directed matrix — a fresh HDL simulation of frozen B17 under the
  owner's 2026-11-25 grant, with orchestrator/advisor hash verification,
  retained first failure, and a recorded (not fixed) B17 two-edge OE
  observation.
- Gap 3 (Raw timing/branch) has a new-scope package whose content
  (boundary-timing PSH=88/89 injections; one-line branch-outcome mutant;
  independent pin/row oracle; clean and mutant twins; freeze-verified
  sources) matches the gap text — subject to the provenance finding in §4.

**Carried / still open:**
- Gap 3 method provenance: the record does not unambiguously establish that
  the five captures were generated by a fresh HDL simulation under grant
  item (4a). Until the owner/advisor resolves this (or a fresh authorized
  rerun is made), Gap 3 remains Partial.
- G5.03 reset/STOP discrepancy: open separately (D07). B17 releases
  protocol OE on the 2nd sampled edge of reset/deselect/STOP; D07-v2 is
  adopted (2026-11-25) but **not installed into B17**; no G5.03 closure.
  The Gap 4 package explicitly excludes this from its credit.
- G5.05: downstream of G5.04 closure per the 2026-11-25 status note. Note
  that G5.05 analysis-only selection work has proceeded under the same
  2026-11-25 blanket authorization (DS18B20 qualified negative 2026-12-02;
  JTAG stopped 2026-12-03; PS/2 fallback under qualified review; committed
  stop at `6e7b7a1`, no qualified held-out image) — an owner-directed
  post-freeze analysis track; the G5.05 gate itself remains downstream of
  G5.04 closure.
- Owner grant already given: the 2026-11-25 blanket authorization covered
  new-simulation scope for both carried gaps. No further *scope* grant is
  recorded as needed for the gap content; what remains is **disposition**
  (accept/reject/modify of the two packages), resolution of the Gap 3
  provenance question, and the stage-review gate decision.

**Evidence level vs gate acceptance:** every gap requirement in the table is
now addressed by named in-repository evidence (Gap 3 conditionally, pending
provenance). **G5.04 as a gate is NOT closed, NOT passed, and NOT accepted**
by anything in this record; the current `PROGRESS.md` states "Neither closes
G5.04" of the two new packages, and no owner disposition of either package
is recorded.

## 4. What is and is not established (saved-capture replay vs fresh HDL)

**What a saved-capture replay establishes:** re-running checkers/oracles over
already-saved VCD/log artifacts establishes (i) the checker's own soundness
(positive verdicts plus tamper-detection negative controls) and (ii) the
internal consistency of the saved captures (grid/row/CRC/structure
assertions). It does **not** establish that the captures were generated by a
DUT run on the current frozen baseline, under the current authorization,
with the recorded sources. Capture provenance must come from a run record
(receipts with source hashes, exit codes, timing) or from a fresh run; a
replay alone cannot supply it.

**What this crosswalk verified read-only (recomputed, not re-run):**
- 7/7 B17 source files in both `boundary-timing-branch-2026-11-25/sources/`
  and `loader-stop-safety-2026-11-25/sources/` match the SHA-256 values in
  `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (recomputed; all
  match). The freeze manifest's own SHA-256 matches the value recorded in
  the loader-stop summary.
- `mutants/g2_c128_bp.sv` differs from frozen `g2_c128.sv` by exactly one
  semantic line (`serial_dir=held_record[111]` → `~held_record[111]`, plus a
  comment line); its SHA-256 matches the tracking receipt.
- All 5× `run-receipt.json` artifact SHA-256 claims in
  `boundary-timing-branch-2026-11-25/out/` match the files on disk
  (recomputed; zero mismatches); the clean receipts compile
  `sources/g2_c128.sv`, the mutant receipt compiles
  `mutants/g2_c128_bp.sv` (`dut_mutant` true/false as claimed).
- All 12 `run.log` SHA-256 values in
  `loader-stop-safety-2026-11-25/attempt-20261126T082434Z/summary.json`
  match the on-disk logs (recomputed); each of the 12 logs contains its
  `PASS` line and `$finish` timestamp; `run.exit` = 0 for all 12.
- `image/image.bin` SHA-256 matches `image/image.meta.json` (retained
  G5.01 `h1-uart-midrun` UART-TX16 image, CRC16 0x03D6 per meta).
- Boundary package verdicts: 5/5 `verdict.json` PASS (11/11 checks ×4;
  12/12 ×1); 5/5 `out/negative/*/detection.json` show exit 1 with the
  targeted FAIL assertions as tabulated in the report.

**What is not established (cannot be established read-only, or not in the
record):**
- That the five boundary captures are fresh outputs of local
  `iverilog`/`vvp`. The per-case receipts claim exactly that (argv with
  in-directory paths, exit 0, wall times, artifact hashes — the hashes
  verified above), and mtimes place the artifacts in this directory
  2026-11-30 22:35 / 2026-12-01 01:57. But the package report's scope line
  cites an advisor directive of 2026-11-30 "work from the five saved
  captures, no HDL rerun … no new native runs"; the 2026-12-01
  docs/work-log.md entry titles the package "(REV-2, saved captures only)"
  and records advisor sign-off as a replay of the checker with "no HDL
  rerun"; and the current `PROGRESS.md` row for G5.04 states "boundary/
  branch: saved-capture replay (`0847336`), not a fresh HDL run". The record
  is internally inconsistent on method; this worker did not re-run any HDL
  and therefore did not adjudicate it.
- The recorded `iverilog` compile wall times — 0.03 s in all five boundary
  receipts and 0.033 s in the loader-stop summary — are implausibly short
  for a real `iverilog -g2012` invocation over ~66 KB of SystemVerilog and
  appear in both packages; flag for owner/advisor confirmation of the
  timing measurement (or of the receipts). The vvp run wall times (0.03–2.3
  s) and `$finish` timestamps are plausible as recorded.
- PSH=87 behavior (predicted, not observed); the reply CRC value (crcok
  only); sub-edge/asynchronous reset isolation (the loader-stop OE
  measurement counts sampled clock edges); per-cycle `fetch_accept`/OE
  monitoring (not in that bench); any physical/package/board claim; and any
  gate acceptance.

## 5. Discrepancies found (this crosswalk)

1. **Method provenance, boundary-timing-branch-2026-11-25 (material):**
   the package's own run receipts record in-directory `iverilog`/`vvp` runs
   (verified hashes), while the package report's cited advisor directive,
   the 2026-12-01 work-log entry, and current `PROGRESS.md` all describe
   the package as saved-capture replay, not a fresh HDL run. Unresolved in
   the record; see §2 Gap 3 and §4.
2. **Implausibly fast recorded compiles (0.03 s / 0.033 s)** in both new
   packages' receipts (see §4); no conclusion drawn — read-only.
3. **Pass counts: no discrepancy.** Claimed 12/12 (loader-stop), 5/5 + 5/5
   negative controls (boundary), 7/7 (start-stop-order), 5/5 (read-data
   end-to-end) all match the underlying verdict/summary/log records read by
   this worker. The first-failure loader attempt (1 case failed, 11 not
   run, stop-at-first-failure) is retained and consistent with the report.
4. **Directory naming vs content dates (cosmetic):** the 2026-11-25-named
   subdirectories contain content dated 2026-11-30/12-01 (boundary) and
   2026-11-26 (loader) — consistent with the 2026-11-25 authorization and
   the recorded backend-outage recovery timeline; noted for provenance only.
5. **Frozen initial-report scope line:** `report.md` (2026-11-21T03:23:40Z)
   states "No fresh DUT mutation, HDL simulation", while later 2026-11-21
   subdirectories in the same tree contain scratch-mutant HDL simulations;
   the addendum explicitly supplements the initial report. Not a
   contradiction (append-only culture), but the initial header must not be
   read as the total scope of G5.04 work.

## 6. Provenance (files read, pass counts as read)

All paths relative to `/home/dev/protocol-emulator-asic-qwen/`.

- `evidence/G5/g504-sensitivity-2026-11-21/report.md` — four gaps;
  2/2 clean controls, 8/8 single-record observation changes rejected (3 old
  checker misses), 149/149 G5.01 log sets / 42,720 budget records / 0
  violations (`out/retained-budgets.json` re-checked: cases=149,
  frames=42720, cases_with_errors=0), 3/3 retained clean/negative-control
  pairs under named checks.
- `evidence/G5/g504-sensitivity-2026-11-21/checker-scope-status-2026-11-25.md` —
  disposition table (Gap1/2 Closed checker scope; Gap3/4 Carried); G5.03
  separate; G5.05 downstream.
- `evidence/G5/g504-sensitivity-2026-11-21/independent-review.md` — 4
  observation-level controls; P0 `must_detect` verdict defect (reproduced);
  budget/CRC trust blind spots; timing/branch and wire/data/load coverage
  blind spots.
- `evidence/G5/g504-sensitivity-2026-11-21/exclusion-classification-2026-11-25.md` —
  per-item dispositions (tested / limited-deferred / provably-unreachable),
  incl. stretch as limited/deferred.
- `evidence/G5/g504-sensitivity-2026-11-21/read-data-endtoend-2026-11-24/report.md` —
  **5/5 PASS**, 2 mutations detected.
- `evidence/G5/g504-sensitivity-2026-11-21/start-stop-order-2026-11-25/report.md` —
  **7/7 PASS**, 8 mutations detected.
- `evidence/G5/g504-sensitivity-2026-11-21/boundary-timing-branch-2026-11-25/` —
  `report.md` (Date 2026-11-30, analysis 2026-12-01; five saved captures;
  advisor directive quoted), `tracking-receipt.json`, `tools/check.py`
  (REV-2), `tools/check-attempt-1.py`, `mutants/g2_c128_bp.sv`(+`.diff`),
  `sources/` (7 files + manifest), `scenarios/`, `out/{bt-clean,bt-at-sample,
  bt-one-off,bp-clean,bp-mut}/` (scenario.json, native.log, trace.vcd,
  run-receipt.json, run.exit, verdict.json), `out/bt-at-sample/
  verdict-attempt-1.json` (preserved failing), `out/negative/{nc-bt-vcd,
  nc-bt-log, nc-bp-vcd, nc-bp-log, nc-bp-cross}/`. Pass counts as read:
  verdicts **5/5 PASS** (11/11, 11/11, 11/11, 11/11, 12/12 checks); negative
  controls **5/5 detected** (exit 1 with targeted FAILs); boundary result
  byte15 0xD2→0x69 at PSH=88/89 (captured ⟺ PSH ≤ 87); ticks 28084/28153/
  28154 (grid-derived); 11-tick REV-1 delta derivation; PSH=87 predicted.
- `evidence/G5/g504-sensitivity-2026-11-21/loader-stop-safety-2026-11-25/` —
  `report.md` (2026-11-26), `tracking-receipt.json`, `tb_loader_stop.sv`,
  `run.py`, `image/{image.bin,image.meta.json}`, `fixtures/{A-clean,
  B-incomplete,C-badcrc,D-reset-deselect,E-illegal-start}/expected.json`,
  `attempt-20261126T045849Z/` (retained first failure: A-clean S_RANGE
  bench defect), `attempt-20261126T082434Z/` (`summary.json`,
  `runs/<12 cases>/{run.log,run.exit,run.wall}`, `sources/`, `test.vvp`).
  Pass counts as read: **12/12 PASS**, per-case vvp exit 0; D1/D2/D5 OE
  released on 2nd sampled posedge (t 61900→61976); run_ticks=29113
  re-observed.
- `evidence/G4/g407-freeze-20261118/freeze-manifest.json` — 7 RTL SHA-256
  (all matched the two packages' `sources/`, recomputed).
- `evidence/G5/g503-cdc-2026-11-21/d07-reset-stop-2026-11-21/{proposal.md,
  independent-review.md}` — G5.03 reset/STOP discrepancy (OE held through
  1st sampled edge, released on 2nd); D07-v2 proposed; options A/B/C.
- `PROGRESS.md` (G5.04 row: "Loader/STOP: 12/12 directed fixtures
  (`c4e6119`); boundary/branch: saved-capture replay (`0847336`), not a
  fresh HDL run. Neither closes G5.04."; G5.03 and G5.05 rows).
- `docs/work-log.md` — 2026-11-25 owner blanket authorization `c09a6a0`
  (items 4a/4b); 2026-11-26 loader-stop 12/12 entry with orchestrator
  verification; 2026-11-26 outage/recovery entries; 2026-12-01
  boundary-timing/branch entry ("saved captures only", advisor replay,
  "no HDL rerun", 31/31 receipt SHA claims re-computed).
- Supporting skims (headers/results only): `native-faults-2026-11-21/`,
  `open-drain-policy-2026-11-21/`, `image-validity-2026-11-21/`,
  `integrated-row-bounds/`, `uart-sample-shift-2026-11-21/`,
  `spi-sample-edge-2026-11-21/`, `spi-timing-2026-11-21/` (+
  `coverage-addendum.md`), `i2c-addressed-peer/`, `i2c-bus-transcript/`,
  `i2c-phase-fit/`, `i2c-program-fit/`, `i2c-read-position/`,
  `i2c-standard-retiming/`, `single-byte-rx-prefix/`, `fetch-span-2026-11-21/`,
  `traceability-2026-11-21/` (`approved-reconciliation-2026-11-22.md`:
  "G5.04 is OPEN, not passed and not signed off").

**Non-claims.** This crosswalk claims none of the following: no G5.04 gate
pass, closure, or acceptance; no new simulation, HDL, native run, checker,
mutation, or fixture was performed by this worker (no tool was launched);
the frozen baseline `57c21a7` and all G0/G1 evidence are unchanged; no gate,
REQ, status, Notion entry, or git commit was created or modified by this
worker; no determination that the five boundary-timing-branch captures are
fresh HDL outputs (that question is unresolved in the record, §4); no
claim that the G5.03 reset/STOP discrepancy is closed; no claim that any
exclusion-classification "limited/deferred" item is closed by the new
packages (no such update is recorded).

**Generated:** 2026-12-03, read-only determination. Hashes recomputed
read-only by the crosswalk worker; no tool (iverilog/vvp/chipsim/checkers)
was launched by this worker.
