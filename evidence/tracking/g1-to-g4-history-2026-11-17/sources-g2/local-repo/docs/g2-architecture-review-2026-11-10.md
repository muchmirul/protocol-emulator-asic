# G2.07 — Architecture review record (2026-11-10)

Task: G2.07 — Review and baseline the architecture (release track, P0, gate
critical). Output: this review record, the architecture specification
(docs/architecture-spec-v1.0-draft.md) and the versioned operation/configuration
contract (docs/operation-config-contract-v1.0-draft.md).

## 1. Reviewer and limitation (REQ-026)

- Reviewer: dev agent (Prime Agent), acting as the project's self-review.
- **Explicit self-review limitation:** this review is an agent self-review with
  separately authored checkers and independent physical-flow evidence; it is
  NOT independent human approval/certification. G0 used the same recorded
  limitation (D07, "Prime Agent self-review ... not independent human
  approval/certification"). Owner acceptance of the G2 gate is a separate
  decision in Notion (Notion = decision authority); this record provides the
  evidence and disposition that decision is based on.
- No gate is passed from task counts alone: the disposition below is tied to
  the named evidence in section 3, and every unresolved issue is listed in
  section 4.

## 2. Disposition

**Baseline established provisionally** on the selected architecture (C128
descriptor engine), clock (20 MHz provisional, 49.995 ns screening constraint)
and memory (256B FF image store + 16B/16B FF data buffers, no SRAM), as
specified in docs/architecture-spec-v1.0-draft.md and
docs/operation-config-contract-v1.0-draft.md, and decided in draft ADR-001
(docs/adr/ADR-001.md).

Basis for disposition (G2.07 acceptance: "selected architecture and
memory/clock assumptions explicit; blockers resolved or gate remains blocked"):

1. Capability: C128 has 6/6 baseline protocol mappings PASS (UART TX/RX
   115200, SPI0/SPI3 1 MHz, I2C 100/400 kHz) plus the three extended I2C
   behavior probes (repeated START, clock stretching, conditional NACK/ACK),
   each at simulated + chipsim + independent-checker evidence level (G2.04).
2. Feasibility: all three candidates synthesized at 8x4 (0 unmapped, 0
   latches, 0 lint errors); C128 full PnR: zero OpenROAD DRC, clean post-route
   setup/hold/cap/slew on all corners, 34.6% core utilization (G2.05).
3. Comparison: REQ-023 measured comparison with one common workload and
   total-cost definition; rejected alternatives (A32: SPI 714,286 baud below
   contract; B64: UART RX incomplete, 11 slow-corner setup violations)
   recorded with justifications (G2.06).
4. Assumptions explicit: memory (FF store, no SRAM — "SRAM checks if used":
   not used), clock (20 MHz provisional, corner policy, 0.5 ns uncertainty),
   I/O (4 protocol pins, external pull-ups assumed for open-drain), pad-level
   limitations (REQ-020: no pad/silicon speed claims; CMOS5L pad data
   unavailable).

## 3. Evidence index (all hashes in evidence/G2/g207-baseline-2026-11-10/input-manifest.json)

- G2.06: evidence/G2/g206-comparison-2026-11-10/{comparison.md,
  clock-memory-selection.md, input-manifest.json}; docs/adr/ADR-001.md.
- G2.05: protocol-emulator-asic-g2-physical/g205-candidates-20261110/
  {report-synthesis.md, synthesis-comparison-staprePNR.csv,
  artifact-hashes-synthesis.json, input-manifest.json}; per-candidate
  runs/synth-01/final/metrics.csv; c128/runs/physical-01
  (47-checker-trdrc state_out.json, 55-openroad-stapostpnr/summary.rpt).
- G2.04: evidence/G2/g204-candidate-c-2026-11-09/ (cycle-budget.md + 9 protocol evidence directories, each with native + chipsim + checker runs; the NACK probe carries ACK and NACK variant runs).
- G2.02/G2.03: evidence/G2/g202-mapping-2026-11-09/,
  evidence/G2/g203-mapping-2026-11-09/ (A32/B64 baseline evidence incl. the
  A32 SPI rate negative result and the B64 UART RX open issue).
- G2.01: evidence/G2/g201-completion-2026-11-09/ (semantics/harness basis).
- RTL: work repo commit 6293e0c (examples/g2-connected-model/...; the RTL is unchanged through HEAD b8b6c00).

## 4. Unresolved issues (recorded; none block the provisional baseline)

1. **B64 UART RX 115200** (G2.03 open issue): inter-byte sampling drift,
   12-14 of 16 bytes received. Does not affect the selected C128 (C128 UART RX
   PASS); remains the reason B64 is not selected.
2. **C128 Magic DRC cross-check** (step 62 of physical-01): still executing at
   review time; OpenROAD-stage evidence (DRC, post-route STA) is complete.
   Precedent: record-fetch-20261030 full PnR also stopped at this step.
   Disposition: non-blocking; the Magic DRC report will be appended to the
   G2.05 evidence if the run completes.
3. **info.yaml tiles field** (work repo): still "6x4" after the 2026-11-09
   recheck of the official rules (8x4 confirmed). Owner decision needed to
   change the project record; all G2.05 physical evidence already uses 8x4.
4. **B64 slow-corner setup violations** (11, WNS -3.024 ns at 49.995 ns):
   recorded robustness gap for the rejected candidate; not waived, not present
   in C128 (post-route clean on all corners).
5. **Obsolete repo references**: the local cmos5l branch / template remote
   tracking the template cmos5l branch are obsolete (template main = CMOS5L);
   owner decision to delete.
6. **Pending ADRs**: ADR-001 now drafted (this baseline); the project plan's
   remaining ADRs (002/003) follow subsequent G2/G3 decisions and remain
   pending.

## 5. Gate status

This review recommends the G2 gate be presented to the owner for acceptance
with the provisional baseline above. The gate remains **Blocked** in Notion
until the owner decides (governance: Notion = decision authority; the
self-review limitation in section 1 is recorded). No flow violations are
waived silently: the pre-route hold violations (all candidates) and the B64
slow-corner setup violations are recorded, not waived; the Magic DRC step is
in flight, not skipped.

## 6. Addendum (2026-11-10, post-close)

Unresolved issue 2 is closed: the C128 Magic DRC cross-check (step 62 of
physical-01) completed with **"No errors found." (COUNT: 0)**; report at
protocol-emulator-asic-g2-physical/g205-candidates-20261110/c128/runs/physical-01/62-magic-drc/reports/drc.magic.rpt,
appended to the G2.05 report (report-synthesis.md section 8) with hashes in
artifact-hashes-synthesis.json. The provisional baseline is unchanged by this
addendum; the remaining open items are the owner decisions (info.yaml tiles
field, cmos5l branch) and the recorded gaps of the rejected candidates.
