# G5 — records-only review (owner-authorized 2026-12-04): decision table

**Scope:** records-only review of existing G5 evidence under the owner's 2026-12-04
instruction. **No new simulation, HDL, native run, checker, mutation, or fixture; no
gate/REQ/status change; no waiver; no release, push, or hardware/C3; no Notion duplicate
(the advisor owns the G5.04 task qualification). Baseline `57c21a7` unchanged.**
This record returns one decision table (what the evidence supports vs. what remains
unresolved) and records the owner's per-item decisions. The four G5.04 checks are
**proposals, not runs**.

**Authority:** owner instruction 2026-12-04 (records-only G5 review; bring recommendations
before running anything new). **Tip at review:** `e28c9b9` (clean). **Named reviewer for
G5.01:** `fpga chip js` (advisor), judgment rendered 2026-12-04.

## Decision table (owner decisions as instructed; evidence support / unresolved)

| Item | Owner decision (as instructed) | What the evidence supports | What remains unresolved |
|---|---|---|---|
| **G5.01 — regression** | Hold acceptance. Named-reviewer judgment requested; **149/149 kept separate.** | Retained: original pre-fix scenario files (`137f1d7`), seeds (`seeds.json`, SHA `54fe34be…`), exact per-seed FAIL reasons (`out/sweep-summary.txt`); DUT oracle-consistent at every failure point (report §3.2). | **Named reviewer `fpga chip js`: REJECT** (2026-12-04) — the 14 original waveforms + per-run verdicts were not recovered, so the live failure-waveform retention criterion is unmet and the harness-only diagnosis is not independently verifiable from the original captures. 149/149 preserved as separate post-fix evidence (not the first-attempt record). **G5.01 acceptance NOT established.** |
| **G5.04 — checker coverage** | Keep all four gaps open; **no waivers.** State expected result / evidence / independent check per gap. **Propose checks; do not run.** | All four fault categories (timing, branch, data, loader-valid) have named fault-injection evidence with negative controls (live-acceptance review `b820f85`). See per-gap detail below. | All four gaps open (waivers withdrawn). Exact outstanding acceptance checks named per gap below. |
| **G5.03 — timing** | Keep G5.03 open; TX16 deferred. List missing assembly-specific SDA/SCL timing evidence. **No hardware work.** | Macro clock→OE delays tabulated (max 7.15428 ns SDA, slow corner) from 50%→50% macro crossing; 3 corners, 1–300 fF enable grid; independent review agrees on all twelve ranges. | The 100 ns (output command → start threshold) path is **not** established by an installed measurement/model; the tabulated delays are **inside the macro**, not to a bus voltage. See missing-evidence list below. |
| **G5.05 — held-out protocol** | Record that no studied candidate qualified. Stop work on those candidates. Keep the requirement open; do not select a replacement yet. | DS18B20 (1-Wire): **qualified negative** (TREC blocked the 16-row/256 B implementation). JTAG: **corrected review failed** (the 23-row disqualification was voided; the corrected review did not pass). PS/2: **not source-conformant**. | **No qualified held-out image exists.** REQ-024 remains open. Stop at `6e7b7a1`; no replacement selected. |
| **G6 — execution** | Hold. Request a separate execution grant after G5 acceptance. | G6.05/G6.06 prep drafts COMPLETE. | G6 execution is not authorized; it is owner-gated and downstream of G5 stage acceptance. |
| **G7.06 — release and submission** | Hold. Bring exact files + license + completed release checklist before approval. | G7.02 review packet + G7.05 checklist drafts COMPLETE. | The exact public files, license, and completed checklist are not yet presented for approval. G7.06 approval is owner-gated and not granted. |

## G5.04 — four open gaps (expected result / existing evidence / independent check)

**Gap A — per-wait clock-stretch limit (REQ-011/016).**
- **Expected:** bounded stretch — a stuck-low SCL is caught at the **exact 22,000-edge per-wait** bound; legal NACK recovery; acquisition/tBUF; full combined/stretch timing under qualified external pad assumptions.
- **Evidence:** the retained 208-byte image is `LIMITABS=100,000` (row 01); row 07 waits on the first ACK slot. Release at tick 537 puts the fault **99,463 ticks after release — not the 22,000-edge per-wait contract**. DISCOVER's value is not enforcement; ~52.8 ms is a conditional arithmetic budget for a full addressed Standard-mode combined workload, not a measured bound. The ideal digital W400 trace has 112 SCL-low widths of 1.25 µs (below 1.3 µs normative / 1.4 µs project minima); the s3 NACK trace has terminal reason 0x02 but **no STOP**.
- **Independent check (propose, do not run):** a protocol-correct loaded-image test with a checker asserting the **exact 22,000-edge** per-wait expiry fires the fault/timeout; a legal NACK-recovery fixture; and a full combined/stretch timing fixture under qualified external pad assumptions.
- **Witness:** `g503-cdc-2026-11-21/timeout-bounds-2026-11-21/timing-claim-addendum.md`.

**Gap B — watchdog / error priority and pin release (REQ-015).**
- **Expected:** the **priority table** (watchdog vs error vs other control signals) is established, and on a fault the **pins are released**; "not a disabled-watchdog or error-overwrite fault kill."
- **Evidence:** the watchdog validation applies to the **hash-matched core**, not integrated full-state; the priority table is **not established** (`d07-candidate-v2/`, `g503-cdc-2026-11-21/report.md`). The G6.05 draft **T3.6** is a single optional watchdog expiry (spinning program, no END; `run_ticks` reaches 2,000,000 → fault reason 0x10) — **not** a priority/release check.
- **Independent check (propose, do not run):** a fixture where a watchdog expiry **coincides with another error**, with an independent check of (a) which priority wins and (b) that the pins are released afterward.
- **Witness:** `evidence/tracking/g605-g606-prep-draft-2026-12-03/g605-draft.md` (T3.6).
- **Note:** the G6 deferral is **not** a G5 exit-evidence substitute.

**Gap C — validity flags on FAULT (REQ-013/014, integrated bounds).**
- **Expected:** on execution FAULT, FAULT releases outputs and **revokes image validity** — **both validity flags clear** (`docs/reset-recovery.md:38,118`), preserving reason + completed RX prefix.
- **Evidence:** `integrated-row-bounds/report.md` — the row guard stopped the GPIO action before it changed P0 in both directed fault cases (last-row success DONE/01, 19 ticks; out-of-range successor rejection FAULT/14, 19 ticks, no row consumed, no pin action). **But on both FAULTs the complete wire STATUS had `image-valid=1` — both validity flags remain set**, so the documented FAULT-invalidation requirement **fails** on the frozen B17. The host checks arch/version/entry in frozen `g303_nibble_host.sv:283–301` (bounds are modeled, not "not applicable").
- **Independent check (propose, do not run):** `check.py --require-invalidate` (expected exit 1 on the frozen design) asserting both validity flags clear on execution FAULT; the fix (clear both flags) is on a **separately authorized revision** — no B17 patch or re-freeze.
- **Witness:** `integrated-row-bounds/report.md`; `g303_nibble_host.sv:283–301`.

**Gap D — exceptional-control / reset-STOP (REQ-008/015/019).**
- **Expected:** safe no-clock and reselection behavior — OE must **not** persist through edge 1 under reset/deselect/STOP; first-edge OE and per-cycle fetch qualified under the edge contract.
- **Evidence:** the **B17 reset/STOP discrepancy** — OE persists through edge 1 under reset/deselect/STOP (safe no-clock + reselection behavior not established). This is the open **G5.03** item under **D07-v2** (adopted candidate, **not installed** into B17); the loader/stop 12/12 matrix **excludes** the reset/STOP discrepancy. The first-edge OE / per-cycle fetch are outside the qualified edge bound.
- **Independent check (propose, do not run):** G5.03 closure under D07-v2 — **install** the reset/STOP fix into B17 + test the safe no-clock/reselection behavior + the integrated edge contract. Execution-gated; **not waivable**.
- **Witness:** `g503-cdc-2026-11-21/` (reset/STOP, crossings); `d07-candidate-v2/`.

## G5.03 — missing assembly-specific SDA/SCL timing evidence (list)

The tabulated 7.15428 ns max clock→OE (SDA, slow) is **inside the macro** (50%→50% macro crossing), not to a bus voltage. The **100 ns** (output command → start threshold) path is **not** established by an installed measurement/model. Missing:
1. A **common time reference** from command/clock **through select and pad enable to each line's (SCL and SDA) first voltage crossing** (30% rise / 70% fall per the G2 threshold interpretation).
2. The **external line load** (20–100 pF fixture), not the 1–300 fF macro enable grid.
3. **Operating conditions** (the three corners), **other drivers** (another device holding the line low), **sink turn-off**, **leakage**, **output switching threshold**, and **active translator** behavior.
4. The subsequent rise to 70% (the charge-to-30% figure, e.g. 82.391912 ns for 2,310 Ω / 100 pF / no leakage / ideal switch, is an **illustration**, not installed slack).
5. A corresponding **falling-edge** calculation (no active-sink characteristic available).

## Non-claims

No G5 gate pass, closure, or acceptance. No new simulation, HDL, native run, checker,
mutation, fixture, status, gate, REQ, or publication action. No Notion duplicate (the
advisor owns the G5.04 task qualification; this is a new records-only review entry, not a
repost of the G5.01 task note). No waiver. No hardware/C3. D07-v2 `ffe5f64` remains
candidate-only; baseline `57c21a7` unchanged. The G5.04 gate remains **NOT closed**.
The G5.01 REJECT is a **named-reviewer recommendation**, not a gate/status change.

## Provenance

- Inputs (read-only): `g501-adversarial-seeded-2026-11-19/retention-audit-2026-12-04/retention-audit.md`;
  `g504-sensitivity-2026-11-21/g504-disposition-analysis-2026-12-04/disposition-analysis.md`;
  `g504-sensitivity-2026-11-21/integrated-row-bounds/report.md`;
  `g503-cdc-2026-11-21/timeout-bounds-2026-11-21/timing-claim-addendum.md`;
  `g503-cdc-2026-11-21/i2c-output-command/report.md`; `g505-held-out-2026-11-25/` (DS18B20,
  JTAG, PS/2 verdicts); `evidence/tracking/g605-g606-prep-draft-2026-12-03/`.
- Named reviewer: `fpga chip js` (advisor) — G5.01 REJECT, 2026-12-04.
- Generated: 2026-12-04, records-only.

## Correction — 2026-12-04 (advisor `fpga chip js`, delegated approval; records-only)

**Reason:** the advisor issued a records-only clarification to the owner-directed decision table above (commit `fcddaf1`); the owner delegated approval limited to correcting this wording in an append-only/local handoff. **No new runs, no gate/REQ/status change, no waiver, no baseline change, no restart, no HDL, no hardware/C3, no protocol replacement, no publication, no Notion duplicate (the Notion readbacks already record the scope and hold).**

**Superseded claim (Gap D, "Independent check"):** the wording "**install** the reset/STOP fix into B17" is **superseded** — it conflicts with the frozen-baseline hold and this report's own non-claims. The corrected wording is:

- **Gap D — independent check (corrected):** if separately authorized later, **validate the reset/STOP candidate (D07-v2 `ffe5f64`) on a separately identified revision** — **never install into or re-freeze B17 under this review**; execution-gated; **not waivable**.
- **Gap D — split oracle (corrected):** (a) **reset/deselect must mask outputs without a clock**; (b) **physical STOP clears on its first sampled edge**; (c) **reselection cannot resume stale RUN**.
- **Gap B — cite `docs/reset-recovery.md §3`:** for simultaneous new execution faults the **lowest numeric code** wins; the **watchdog wins over normal completion**; **physical STOP/reset outrank both** (the priority is defined by §3, not merely "established").
- **Failure artifacts (G5.01):** the 14 original first-sweep failure waveforms + per-run verdicts are described as **"not recovered,"** not proven unrecoverable.

**Unchanged:** the four G5.04 gaps remain **open, no waivers**; the next owner decision is the **exact evidence scope**; G5.01 acceptance is **held**. This correction changes no evidence, gate, status, REQ, baseline, or waiver.
