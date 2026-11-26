> **SUPERSEDED VERDICT (2026-11-25).** The overall feasibility verdict in this file (`structurally feasible and contract-conformant on paper … adopt`) is **not adopted**. The canonical result is [verdict-qualified-2026-11-25.md](verdict-qualified-2026-11-25.md): (1) LEN>24 immediate-blocking failure per docs/interfaces.md:79 (study.md §2.6/§3.8 accepts one extra nibble after an invalid LEN; discarding is not equivalent to never accepting); (2) the §3.5 STOP/final-ACK host rule has no governing contract citation. The study stands as a **negative/qualified paper result**: unmeasured analysis, no timing closure, no implementation authority, no gate change. This file is preserved unedited as the worker's record (banner added by the orchestrator).

# Report — G503-D07 host receiver study (paper-only)

**Date:** 2026-11-25 · **Worker:** host receiver study (work package 1 of the 2026-11-25 blanket authorization) · **Baseline:** frozen B17 `57c21a7cb1eef068f5973191520fc33b270c0293`.
**Scope:** paper analysis against the existing B17 source and prior reports only. **No RTL, no synthesis, no STA, no simulation (no iverilog/vvp), no board test, no timing exception.** No files outside `evidence/G5/g503-cdc-2026-11-21/host-receiver-study-2026-11-25/` were modified; no git actions taken by this worker.

## Verdict table (checks actually performed)

| Check | Command / argv | Exit | Evidence path | Verdict | Limitation |
|---|---|---:|---|---|---|
| B17 seven-file set vs freeze manifest (re-verified before use) | Python `hashlib.sha256` over each file, compared to `evidence/G4/g407-freeze-20261118/freeze-manifest.json` `sets.rtl_and_reviewed_semantics.files` | 0 | `tracking-receipt.json` (per-file sha256, all `match: true`) | verified: all 7 match | byte-level only; no functional re-derivation |
| `g303_nibble_host.sv` vs task-expected hash `5d9b2903…1e10` | Python `hashlib.sha256` | 0 | `tracking-receipt.json` | verified: match | — |
| Decision brief read; four deliverables enumerated | file read of `host-timing-decision/proposal.md` | 0 | `study.md` §0 | verified: 4/4 deliverables present in `study.md` (§2–§5) | paper only |
| Cited reports read (host-input-budget, host-input-clock-shift, host-write-crc-path, host-output-budget, clock-pulse-width, slot-identity; plus lifetime/D07/mapped-reset for epoch and defect references) | file reads | 0 | `study.md` §0.1/§0.3; hashes in `tracking-receipt.json` | verified: numbers cited verbatim, not re-derived | reports' own limitations carry over (macro boundary, truncated path lists, installed paths unqualified) |
| Cycle-level edge schedules (valid frame, invalid frame, stalled response, final-nibble no-gap/gap, LEN>24, STOP cases) | paper derivation from frozen RTL source lines + contract | n/a | `study.md` §2.5–§2.6, §3 | verified against source (paper); **not simulated** | no waveforms; no measurement |
| 10 ns setup fit of the new 7-bit input boundary | not performed (no STA authority) | n/a | `study.md` §4.7, §5 check 1 | **unmeasured** — neither pass nor fail claimed | decided by the later go/no-go check under separate implementation authority |

## One-line verdict per deliverable

1. **Acceptance boundary** (§2): drawn — host sees H_READY (stable, from registered state) before each rising edge; one nibble per edge on pre-edge H_VALID&&H_READY; nibble+decision latched in `nib_r`/`accept_r`, control in `stop_r`/`frame_pending`; H_READY deasserts at the final-nibble edge (lookahead) until the response drains; valid/invalid/stalled schedules tabled; only the 7 register/control input paths remain — no input→output combinational path, no per-bit synchronizers, no host guard cycle.
2. **In-flight work** (§3): accounted — accept T, verdict/commit T+1, first R_VALID T+2, response T+2…T_R+1, final ACK held until action_done, earliest next request T_R+1; no irreversible write before verified CRC; single outstanding and backpressure stability preserved; START after full success response; immediate/late/timeout cases give no stale commit, no loss, no double apply; STOP stays a synchronous first-sampled-edge veto and is not turned into a delayed request; B17's separate mapped reset defect (D07) is not claimed fixed.
3. **Cost and time** (§4): bounded on paper — +7 storage bits; the 112-arc input-started chain (39.141719 ns pin-to-D) moves register-to-register one edge later; worst added edges +1 (dispatch/first R_VALID/response) with the 65,536 block and STOP-abort epoch unchanged; first R_VALID = 2 cycles from T, within the 16/256/512 first-offer bounds (max WRITE, ARM reload 256/16, READ_RX, timeout priority, final-nibble hold/release all accounted); legacy vs contract epochs itemized; the 10 ns input-boundary fit, output-budget re-check, and all installed claims are **missing proofs**, explicitly deferred to §5.
4. **Go/no-go check** (§5): defined — separate implementation authority; all 7 used host inputs × both polarities × 3 corners vs 10/5 ns (strict), 15 ns output budget re-check, cycle-level first-R_VALID and K-bound measurement, full handshake/error-priority/reset/STOP (incl. the coincidence case)/CRC-oracle/action regressions, installed clock-width/pad/skew qualification for installed claims, D07 re-evaluation; go/no-go criteria and no-waiver rule stated.

**Overall feasibility verdict (§7):** structurally feasible and contract-conformant on paper; timing fit **unproven** (unmeasured by design of the study scope); adopt as the basis for the §5 go/no-go, or hold B17 with the 10 ns claim unqualified.

## Advisor review (recorded)

Two corner cases raised in review of the in-progress design, both resolved in the study as **unmeasured analysis, not timing closure**: (1) final-position predicate missed the final nibble in back-to-back transfer — replaced by the lookahead predicate (§1.3) with edge tables with and without a gap (§2.6), including the delayed LEN>24 block edge; (2) raw STOP coincident with the final response handshake leaves `stop_r` stale so the host completes the handshake while the abort fires — reconciled with the contract (§3.5) with an explicit host rule, disclosed as a one-edge host-visible difference, and added to the §5 regression.

## Assumptions / interpretations introduced

- Integer-edge (cycle) abstraction; 50 ns nominal period (49.9950005 ns in the retained model).
- Well-behaved synchronous adapter host per interfaces.md §3.
- RTL-level minimal-diff specification against the frozen B17 host module only (core, pin map, formats, constants unchanged).
- The §3.5 host rule (after asserting STOP, do not assume a same-edge START executed) is a stated requirement implied by, but not verbatim in, the contract.

## Blockers

None for the paper study. The open question is not a blocker but a deferred measurement: the 10 ns fit of the new 7-bit input boundary (go/no-go, §5, check 1), under separate implementation authority.
