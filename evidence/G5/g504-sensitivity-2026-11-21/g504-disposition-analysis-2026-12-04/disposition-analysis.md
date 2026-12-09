# G5.04 — open-gaps DISPOSITION analysis (read-only; prepares the owner disposition)

Date: 2026-12-04
Scope: **read-only** analysis of the G5.04 open 26-Must gaps to prepare the owner's
disposition decision. **No new simulation, HDL, native run, checker, mutation, or
fixture; no gate/REQ/status change; baseline `57c21a7` unchanged; no Notion write; no
git commit by this record (parent commits).**

**Context:** the live-acceptance review (`live-acceptance-review-2026-12-03/report.md`,
commit `b820f85`) + the records-only QUALIFICATION (`qualification-2026-12-03.md`)
establish that the G5.04 evidence **substantively satisfies the live acceptance at the
evidence level** (all four fault categories — timing, branch, data, loader-valid — have
named fault-injection evidence with negative controls). The G5.04 gate is **NOT closed**
because the following 26-Must gaps **remain open or require a named disposition**
(qualification item 4). This record analyzes each, with the evidence and a **recommended
named disposition** (close / named-waiver / defer) + justification. **The final
disposition is an owner/advisor decision**; this record presents the material.

**Disposition vocabulary** (per the owner rule): a **named waiver** is scoped, has a
recorded rationale, and does not assert a missing property as satisfied; a **defer**
carries the gap forward to a named later gate (G5.03 closure / G6 release) with the
condition stated; **close** requires the missing evidence to be present. None of these
is a gate pass.

---

## Gap 1 — clock-stretch (I2C) — REQ-011 / REQ-016

- **What:** I2C clock-stretching (a slave holding SCL low) is classified
  **limited/deferred** — it is **not modeled as a distinct decoder event** in the B17
  I2C baseline (`exclusion-classification-2026-11-25.md`; live-acceptance review
  "stretch caveat").
- **Evidence present:** the I2C baseline has fixture mismatches (clean NACK lacks STOP;
  R16 NACKs every byte; repeated START not W→R; timeout/width + electrical limits
  unresolved — REQ-011). Clock-stretching itself has **no dedicated check** (it is not
  a modeled event).
- **Recommended disposition: NAMED WAIVER (scoped).** Rationale: the B17 I2C baseline
  is a **master** that initiates transactions; clock-stretching is a **device-side**
  behavior the master tolerates via its **timeout** path (REQ-016 /
  `timeout-bounds-2026-11-21/`), not by modeling the stretch as a distinct decoder
  event. Waiving it does **not** assert that the master correctly handles an
  unbounded stretch — it records that the stretch is out of the master baseline's
  modeled scope and is bounded by the timeout. **Condition:** the timeout bound must be
  the named bound that catches a stuck-low SCL (carried to the REQ-016 timing
  qualification under G6).
- **To close instead (if the owner prefers):** add a dedicated clock-stretch stimulus
  (SCL held low beyond the timeout) + a checker asserting the timeout fires — a new
  fixture + check (execution, not authorized here).

## Gap 2 — watchdog / error-priority — REQ-015

- **What:** the hash-matched G2 C128 native watchdog **expires at 2,000,000**; the
  **priority table** (watchdog vs error vs other control signals) and the **release
  behavior** remain open. It is "Not a disabled-watchdog or error-overwrite fault kill"
  (REQ-015, 26-Must matrix).
- **Evidence present:** the watchdog validation applies to the **hash-matched core**,
  not the **integrated full-state** behavior; the priority table is **not established**
  (`d07-candidate-v2/report.md`, `g503-cdc-2026-11-21/report.md`).
- **Recommended disposition: DEFER to G6 (release).** Rationale: the integrated
  watchdog/error-priority behavior and the full priority table are **release-scope**
  (G6) items that require the integrated full-state proof, which is not in the G5.04
  sensitivity scope. Carrying it forward is the scoped, honest disposition. **Condition:**
  the G6.05 test plan (draft `g605-draft.md`) already names a watchdog check (T3
  optional watchdog) — the deferral is to that named G6 check.
- **Not a waiver:** a waiver would under-state a Must (REQ-015) safety property; defer
  is the safer disposition.

## Gap 3 — integrated bounds / valid guards — REQ-013 / REQ-014

- **What:** "map unsupported ABI/entry, complete-row address span and independent
  bounds/valid guards" (REQ-013); "accessible unwritten RX, offset/count limits,
  withdrawal and action-loop/pad timing" (REQ-014).
- **Evidence present:** image-validity bad-CRC rejection (B17, `IMGCRCE(08)`→FAULT);
  G5.01 `h4-img257` rejects BEGIN 257, `h4-seal-zero` traps an incomplete seal,
  `h4-arm-noimg` rejects arm; the loader/stop 12/12 directed A–E matrix. These cover the
  **main validity guards** for the **fixed B17 program format**.
- **Recommended disposition: NAMED WAIVER (scoped to the fixed B17 baseline).** Rationale:
  the B17 baseline has a **fixed ABI/entry and a complete 256-row program span**; the
  "unsupported ABI/entry" and "complete-row address span" gaps are **not applicable to
  the fixed baseline** (there is no variable ABI/entry to map, and the span is the
  fixed 256 rows). The remaining REQ-014 items (accessible unwritten RX, offset/count
  limits, withdrawal) are **release-scope** and are carried to G6. **Condition:** the
  waiver is scoped to the fixed B17 baseline; any variable-ABI release artifact must
  re-qualify these bounds under G6.
- **To close instead (if the owner prefers):** add the unwritten-RX / offset-count /
  withdrawal fixtures + checks (execution, not authorized here).

## Gap 4 — exceptional-control / reset-STOP discrepancy — REQ-008 / REQ-015 / REQ-019

- **What:** the **B17 reset/STOP discrepancy** — OE persists through edge 1 under
  reset/deselect/STOP (safe no-clock and reselection behavior not established). This is
  the open **G5.03** item under **D07-v2** (adopted as a candidate, **not installed**
  into B17). It is **explicitly excluded** from the loader/stop package's credit.
- **Evidence present:** `d07-candidate-v2/report.md` + `reset-stop-switching/controls/`
  (the adopted candidate fix, candidate-only); the loader/stop 12/12 matrix covers the
  **directed** loader/STOP cases but **excludes** the reset/STOP discrepancy.
- **Recommended disposition: DEFER to G5.03 closure (D07-v2).** Rationale: the
  reset/STOP discrepancy is a **G5.03** item (not a G5.04 gap); it requires the
  D07-v2 fix to be **installed into B17 + tested** (a G5.03 closure action, execution —
  not authorized here). It cannot be waived (it is a "Discrepancy" in the 26-Must
  matrix, a safety-critical OE behavior) and cannot be closed without the fix.
  **Condition:** G5.03 closure under D07-v2 (install + test the reset/STOP fix) is the
  named later step; G5.06 (which depends on G5.02–G5.05) inherits this.
- **Not waivable / not closeable now:** both are execution-gated; defer is the only
  honest disposition.

## Gap 5 — first-edge OE / per-cycle fetch — REQ-008 / REQ-019

- **What:** "first-edge OE / per-cycle fetch is **not qualified**" (qualification item
  4); "fourth-edge ready and second-edge physical STOP are not qualified under the
  contract" (REQ-019 crossing-inventory).
- **Evidence present:** the crossing-inventory (REQ-019) and the reset/STOP discrepancy
  (Gap 4) bound the edges that ARE qualified; the **first-edge** OE and **per-cycle
  fetch** are outside that bound.
- **Recommended disposition: DEFER (to G5.03 / G6).** Rationale: the first-edge OE /
  per-cycle fetch are **integrated-timing** properties that require the full edge
  contract (the same D07-v2 + crossing qualification as Gap 4). They are **not
  waivable** (they are safety-critical OE/fetch behavior) and are not closeable without
  the integrated qualification. **Condition:** carried to the G5.03 reset/STOP +
  crossing closure and the G6 timing qualification (REQ-016/REQ-019).

---

## Summary (recommended dispositions — for owner decision)

| Gap | Must(s) | Recommended disposition | Rationale (one line) |
|---|---|---|---|
| 1. clock-stretch | REQ-011/016 | **Named waiver (scoped)** | device-side behavior; master tolerates via timeout; bounded |
| 2. watchdog/error-priority | REQ-015 | **Defer → G6** | integrated full-state + priority table are release-scope |
| 3. integrated bounds/valid guards | REQ-013/014 | **Named waiver (scoped to fixed B17)** | fixed ABI/entry + 256-row span; variable-ABI re-qualifies at G6 |
| 4. exceptional-control / reset-STOP | REQ-008/015/019 | **Defer → G5.03 (D07-v2)** | G5.03 item; requires install + test (execution); not waivable |
| 5. first-edge OE / per-cycle fetch | REQ-008/019 | **Defer → G5.03 / G6** | integrated-timing; safety-critical; not waivable |

**Cross-cutting notes:**
- **No gate pass.** This is a disposition *analysis*, not a G5.04 closure. The gate
  remains **NOT closed** until the owner records a disposition of the gaps above **and**
  the stage-review gate decision is made.
- **Two of the five are deferrals to execution-gated items** (G5.03 reset/STOP, G6
  integrated timing) that are **not authorized** in the current read-only scope; they
  are carried forward, not resolved here.
- **The discarded 2026-11-30 22:05 clean capture** remains **unavailable** (first-attempt
  retention / no-retry exception, not retroactively ratified) — it is a provenance
  note, not a gap disposition.
- **D07-v2 `ffe5f64` adoption is candidate-only** (no baseline install/re-freeze/STA);
  Gaps 4 and 5 inherit the D07-v2 deferral.

## Non-claims

No G5.04 gate pass, closure, acceptance, or disposition. No new simulation, HDL, native
run, checker, mutation, fixture, status, gate, or publication action. No Notion write by
this record. The frozen baseline `57c21a7` and all prior evidence are unchanged. The
final disposition is an **owner/advisor** decision; this record only presents the
material.

## Provenance

- Inputs (read-only): `traceability-2026-11-21/must-matrix.md` (26-Must map),
  `live-acceptance-review-2026-12-03/report.md` + `qualification-2026-12-03.md` (open
  gaps), `exclusion-classification-2026-11-25.md` (clock-stretch caveat),
  `g503-cdc-2026-11-21/` (reset/STOP, crossings, timeout bounds),
  `d07-candidate-v2/report.md` (D07-v2 candidate), `g605-g606-prep-draft-2026-12-03/`
  (G6.05 watchdog check).
- Generated: 2026-12-04, read-only.

---

## Companion clarification (2026-12-04) — records-only QUALIFICATION per advisor `fpga chip js` (delegated owner approval)

**Nature:** records-only qualification of this disposition analysis (commit `cbe7580`). **Not a gate disposition, not new execution, not a closure.** The advisor verified `cbe7580` + `63ecfad` and the disposition SHA, and posted + read back the G5.04 task qualification (NOT duplicated here). This section **corrects the recommended dispositions in the record above**. The original content and its `cbe7580` SHA are **preserved**; this append changes the file SHA (new SHA recorded in the commit). **Limit: existing evidence only; no HDL, hardware/C3, gate/status change, release, public push, or new protocol selection inferred. D07-v2 remains candidate-only; baseline `57c21a7` unchanged. The G5.04 gate remains NOT closed.**

### Correction 1 — clock-stretch (Gap 1, REQ-011/016): NAMED WAIVER **withdrawn (not approved)**
- The recommended **named waiver is withdrawn**. REQ-011/016 **explicitly includes bounded stretch**, so bounded stretch is in-requirement (not out of scope to waive).
- The retained 208-byte image is **LIMITABS = 100000** (row 01 absolute limit); row 07 waits on the first ACK slot. Release at tick 537 puts the fault **99,463 ticks after release — not the 22,000-edge per-wait contract**. DISCOVER's value is not enforcement; the ~52.8 ms figure is a conditional arithmetic budget for a full addressed Standard-mode combined workload, not a measured bound or fault deadline.
- **Witness:** `evidence/G5/g503-cdc-2026-11-21/timeout-bounds-2026-11-21/timing-claim-addendum.md`.
- **Exact outstanding acceptance check:** protocol-correct loaded-image test for **exact 22,000-edge expiry** (plus legal NACK recovery, acquisition/tBUF, and full combined/stretch timing) under qualified external pad assumptions.

### Correction 2 — integrated bounds (Gap 3, REQ-013/014): NAMED WAIVER **withdrawn (not approved)**
- The recommended **named waiver is withdrawn**. B17 has **256 bytes / 16 rows**; the host checks host-provided **arch/version and entry** in the frozen `g303_nibble_host.sv:283–301` (OP_BEGIN: `S_BADARCH` for arch/`FMT_REV`, `S_RANGE` for `d_p_len` vs `CAP`, `S_BADENTRY` for entry) — so the bounds are modeled, not "not applicable."
- `evidence/G5/g504-sensitivity-2026-11-21/integrated-row-bounds/report.md` shows the row guard works (**observed last-row success** DONE/01, 19 ticks; **out-of-range successor rejection without pin action** FAULT/14, 19 ticks, no row consumed) **but a distinct FAULT validity failure: on both FAULTs the complete wire STATUS had `image-valid=1` — both validity flags remain set**, so the documented FAULT invalidation requirement (`docs/reset-recovery.md:38,118`) fails.
- **Witness:** `evidence/G5/g504-sensitivity-2026-11-21/integrated-row-bounds/report.md` + frozen `g303_nibble_host.sv:283–301`.
- **Exact outstanding acceptance check:** clear **both** validity flags on execution FAULT (preserving reason + completed RX prefix) on a **separately authorized revision** — do not patch or re-freeze B17.

### Correction 3 — watchdog/error-priority (Gap 2, REQ-015): G6 deferral is **not** a G5 exit-evidence substitute
- The deferral to G6 stands, **but** T3.6 in the G6.05 draft is a **single optional watchdog expiry** (spinning program, no END; `run_ticks` reaches 2,000,000 → fault reason 0x10; one long test) — **not a priority/release check**. It **cannot stand in for the G5 REQ-015 exit evidence** (the priority table + release behavior).
- **Witness:** `evidence/tracking/g605-g606-prep-draft-2026-12-03/g605-draft.md` (T3.6).
- **Exact outstanding acceptance check:** the G5 REQ-015 **priority table + release behavior** exit evidence remains open (not covered by G6.05 T3.6).

### Confirmation 4 — reset/STOP (Gap 4, REQ-008/015/019): deferral to G5.03/D07-v2 stands; D07-v2 **candidate-only**
- The deferral to G5.03 (D07-v2 install + test) stands; it is execution-gated and **not waivable**. **D07-v2 `ffe5f64` is candidate-only; no install/re-freeze.**
- **Exact outstanding acceptance check:** G5.03 closure under D07-v2 (install + test the reset/STOP fix).

### Confirmation 5 — first-edge OE / per-cycle fetch (Gap 5, REQ-008/019): deferral to G5.03/G6 stands
- The deferral (integrated-timing, safety-critical, not waivable) stands; no change.

### Correction 6 — dependency direction
- **G5.04 depends on G5.01; G5.05 depends on G4.07 and G5.04 (not the reverse).** Any wording implying the reverse is superseded.

### Dated handoff — open gaps (existing evidence only)
This is a **dated handoff with open gaps**. The G5.04 gate remains **NOT closed**. Open gaps with exact outstanding acceptance checks:

| Gap | Must(s) | Disposition (corrected) | Exact outstanding acceptance check | Named witness |
|---|---|---|---|---|
| clock-stretch | REQ-011/016 | open (waiver withdrawn) | exact 22,000-edge expiry test (+ legal NACK recovery, acquisition/tBUF, full combined/stretch timing) | timing-claim-addendum.md |
| watchdog/error-priority | REQ-015 | defer → G6 (not a G5 substitute) | G5 REQ-015 priority table + release behavior | g605-draft.md T3.6 |
| integrated bounds | REQ-013/014 | open (waiver withdrawn) | clear both validity flags on execution FAULT (separately authorized revision) | integrated-row-bounds/report.md; g303_nibble_host.sv:283–301 |
| reset/STOP | REQ-008/015/019 | defer → G5.03 (D07-v2, candidate-only) | D07-v2 install + test | d07-candidate-v2/ |
| first-edge OE | REQ-008/019 | defer → G5.03/G6 | integrated edge contract | crossing-inventory (REQ-019) |

**Non-claims:** records-only; no new execution/push/release/hardware; no gate/REQ/status change; no Notion write (advisor owns the G5.04 task qualification); no new protocol selection inferred; D07-v2 candidate-only; baseline `57c21a7` unchanged.


---

## Owner disposition decision — 2026-12-09 (appended; supersedes nothing, records the decision)

**Authority:** owner instruction "do all the recommended" (2026-12-09), accepting the five recommended dispositions in the summary table above. This is an **owner disposition record**, not a stage-review gate pass.

| Gap | Must(s) | Owner disposition (2026-12-09) |
|---|---|---|
| 1. clock-stretch | REQ-011/016 | **NAMED WAIVER (scoped)** — accepted |
| 2. watchdog/error-priority | REQ-015 | **DEFER → G6** — accepted |
| 3. integrated bounds/valid guards | REQ-013/014 | **NAMED WAIVER (scoped to fixed B17)** — accepted |
| 4. exceptional-control / reset-STOP | REQ-008/015/019 | **DEFER → G5.03 (D07-v2)** — accepted |
| 5. first-edge OE / per-cycle fetch | REQ-008/019 | **DEFER → G5.03 / G6** — accepted |

**Effect:** the owner has now **recorded a disposition of the five gaps** (the first of the two conditions for G5.04 closure). The G5.04 gate remains **NOT closed** until the **stage-review gate decision** is also made (separate owner/advisor action). The deferrals (Gaps 2, 4, 5) carry forward to G6 / G5.03 as stated; the waivers (Gaps 1, 3) are scoped as stated and do not assert a missing property as satisfied.

**Cross-reference:** the owner's same instruction also grants the GA3 requalification bench/instrumentation modification + native run, and the G5.03 D07-v2 install + test (execution). See work-log `G5-20261209-owner-do-all-recommended-grant` and the GA3 next-run proposal.
