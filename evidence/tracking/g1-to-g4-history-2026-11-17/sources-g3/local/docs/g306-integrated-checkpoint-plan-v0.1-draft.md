# G3.06 — Integrated implementation checkpoint plan (v0.1 pre-gate draft)

Status: **Pre-gate planning draft** (2026-11-10). To be baselined when G3.06
starts (dependency: G3.05). WP acceptance (Notion, G3.06): "Complete design
remains within the qualified allocation and clock assumptions, or a
documented corrective decision reopens architecture; no unsupported
area/clock claim."

## 1. Scope under checkpoint

The complete G3.05 integrated design, synthesized as one unit:

- C128 core (G2.05 baseline: 418,112 um^2 post-route, 34.6% core
  utilization, zero DRC, clean STA all corners).
- G3.02 reset-safe storage and loader hardware (image store reset behavior,
  seal/arm/start validity, loader paths).
- G3.03 G1.03 nibble host loader (frame parser, CRC16, host state machine,
  response formatter, DISCOVER constants, START_PENDING, host-gap timeout).
- G3.04 paths: pin conditioner, reset distribution, host/serial
  synchronization, GAP-5 ena gating.

## 2. Flow and constraints (unchanged from G2.05 unless a corrective decision says otherwise)

- LibreLane, 8x4 tiles (official, confirmed 2026-11-09),
  DIE_AREA "0 0 1724.16 710.64", FP_DEF_TEMPLATE tt_block_8x4_pgvdd.def.
- PDK: ihp-sg13cmos5l.
- Clock: `clk` 49.995 ns (20,002,000 Hz) screening constraint, 50 ns release
  claim; 0.5 ns uncertainty, 50% duty (ADR-003).
- Corner policy: nom_typ primary; nom_slow for setup; nom_fast for hold.
- Scope: `--to OpenROAD.STAPrePNR` (same as G2.05), `--force-run-dir` on a
  pre-created directory.

## 3. Pass criteria (acceptance mapping)

1. **Qualified allocation**: zero OpenROAD DRC (47-checker-trdrc), zero
   Magic DRC; post-route core utilization within the provisional 40%
   objective (G2.05 C128-only baseline: 34.6%; headroom ~5.4 points for the
   G3.02/03/04 additions).
2. **Clock assumptions**: post-route setup WNS >= 0 and hold WNS >= 0 on
   nom_slow/nom_typ/nom_fast; zero setup/hold/cap/slew violations.
3. **No unsupported area/clock claim**: every reported figure traced to a
   run artifact (metrics.csv, summary.rpt, DRC logs); no on-pad or
   silicon-speed claims (REQ-020); area/clock claims labeled at their
   evidence level (Synthesized per the maturity ladder).
4. **Delta accounting**: report the integrated design vs the G2.05 C128-only
   baseline (instances, area, utilization, WNS per corner, power) so the
   cost of G3.02/03/04 additions is explicit.

## 4. Corrective decision path (alternative acceptance)

Per the WP acceptance, failure of any pass criterion is acceptable **only**
with a documented corrective decision:

- Record the failure with artifacts (which criterion, which corner, margin).
- File the corrective decision (change record + ADR-003 reopen trigger, or a
  new ADR) that reopens the affected scope (memory/clock/tile per ADR-003,
  or architecture per ADR-001).
- Re-run the affected flows and re-close the checkpoint under the corrected
  assumptions.
- No silent waiver, no "close enough" without the record.

## 5. Evidence layout (G2.05 pattern)

`evidence/G3/g306-integrated-checkpoint-<date>/`: run directory (synth +
PnR reports), metrics summary, input manifest (exact RTL set + hashes),
checkpoint report (pass criteria table, delta table, corrective decision if
any). Committed with hashes per the G2.05 artifact-hashes pattern.

## 6. Non-goals

No new architecture choices here (corrective decisions route to ADR-001/003
reopening); no pad-level characterization (RSK-004, REQ-020); no timing
signoff beyond the screening/release claim split of ADR-003.
