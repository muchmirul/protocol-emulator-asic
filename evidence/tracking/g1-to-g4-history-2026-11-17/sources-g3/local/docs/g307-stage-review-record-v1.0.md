# G3.07 — Stage review record: programmable implementation (v1.0, 2026-11-16)

Task: G3.07 — Review the programmable implementation (release track, P0,
gate critical). Dependencies: G3.05, G3.06 (both closed/recorded at this
review time).
WP acceptance (Notion, G3.07): "Stage checklist reviewed; hardware,
software, verification and physical status reported separately; known
limitations and required changes recorded."
Outputs (Notion): "G3 review record, implementation revision and interface
compatibility record" — this document is the review record; section 7 is
the implementation revision + interface compatibility record.

Baselined from docs/g307-stage-review-checklist-v0.1-draft.md (2026-11-10,
commit c4e2930) — all checklist sections executed below.

## 1. Reviewer and limitation

- Reviewer: dev agent (Prime Agent), acting as the project self-review.
- **Explicit self-review limitation (recorded, G0 D07 precedent, same
  pattern as the G2.07 review record):** this is an agent self-review with
  separately authored checkers, independent re-runs, and independent
  physical/simulation toolchain evidence (native iverilog + chipsim-managed
  Icarus + LibreLane/OpenROAD/Magic); it is NOT independent human
  approval/certification. Owner acceptance of the G3 gate is a separate
  decision in Notion (Notion = decision authority); this record provides
  the evidence and disposition that decision is based on.
- Every claim below traces to a committed artifact (commit + path); every
  acceptance criterion in section 2 is answered; no orphan claims.

## 2. Stage checklist (per WP)

Status legend: **met** / **met with note** / **met with corrective
decision (recorded)** / not met.

| WP | Acceptance (Notion, abridged) | Evidence (committed path, commit) | Status |
|----|-------------------------------|-----------------------------------|--------|
| G3.01 | Operation test suite: matrix executed — legal/boundary/invalid rows, host-interface only | `evidence/G3/g301-2026-11-10/` (176/176 F1/F2/F3 family cases, results v1.0 + 894-file SHA-256 manifest), `ed4ccc5`, `d378741` | **met** |
| G3.02 | Reset-safe storage + loader hardware: external-interface load, length/address/entry limits, incomplete-image start rejection, reset clears validity, pin contract | `evidence/G3/g302-2026-11-12/` (36/36, 5 families, results v1.0 + manifest), `6194a09`, `6fedb69` | **met** (0x15→0x13 context-doc correction recorded) |
| G3.03 | G1.03 loader: golden encodings + error cases through the real loader model, explicit format version/byte order, command documentation | `evidence/G3/g303-2026-11-12/` (19/19 at close `c7d2609`; 20/20 after B16 incl. p01rx-reject `ba572ee`; assembler + goldens + tools + selftest), results doc + manifest (196 entries) | **met with note** — B16 (READ_RX rejection CRC) fixed post-close after the G3.05 probe; one-condition change, suite re-verified 20/20 |
| G3.04 | Pin/timer/buffer/crossing: reset & fault pin states, timer boundaries, buffer empty/full, async paths + sync latency documented, GAP-5 ena gating resolved | `evidence/G3/g304-2026-11-12/` (40/40 round-1 harness, crossing inventory, manifest 330/330 clean), `f887baf`, `8796188` | **met** |
| G3.05 | End-to-end: reset→load→commit→start→execute→status via external interface; framing/timing checkers; NO backdoor memory init | `evidence/G3/g305-end-to-end-2026-11-15/` (S1–S10 all PASS, 171 frames, all CRC-checked, budgets met; no-backdoor grep record report §6; report §10 chipsim corroboration; manifest 100 entries clean), `eb3e4fc` | **met** |
| G3.06 | Integrated checkpoint per g306 plan pass criteria or corrective decision | `evidence/G3/g306-integrated-checkpoint-2026-11-15/` (72/72 flow steps; DRC 0, LVS 0, STA closed all corners; 69.1% utilization; delta vs G2.05; checkpoint-report.md pass table + CD-1/CD-2; manifest clean), `a02d917`; run dir 2.8 GB local-only | **met with corrective decision (recorded)** — CD-1 (retire provisional 40% objective; 8x4 allocation fit is the binding criterion and is met), CD-2 (7 nom_slow slew violations accepted with note; G4 optimization target; no constraint relaxation) |

Not met with no corrective record: **none**. Stage checklist reviewed:
**pass** (two recorded corrective decisions, both within the WP acceptance
"or a documented corrective decision" clause).

## 3. Hardware status (separate report)

- **Integrated RTL completeness (B16 revision, frozen):** C128 core
  (`g2_c128.sv` + record fetch + AC serial payload + AC pins + scalar
  decode, G2) + G3.02 reset-safe storage/loader (256B FF image store,
  16B/16B FF data buffers, no SRAM) + G3.03 G1.03 nibble-host loader
  (`g303_nibble_host.sv`, 9 opcodes, 16 status codes, 16/256/512-cycle
  per-frame budgets, per-frame CRC16-CCITT) + G3.04 pin/timer/gate paths.
  All six files hash-identical across G3.03 frozen copy, G3.05 rtl/ and the
  G3.06 flow project (verified 2026-11-16; host `08699ef5ec52b919…`).
- **Reset-safe storage behavior:** 36/36 (G3.02) — reset clears image/data
  validity and all loader state; incomplete-image start rejected
  (0x04 in LOAD, 0x07 on commit-trap); S7 (reset mid-run) and S9 (ena
  deassert) re-confirm at system level.
- **Pin contract:** G1.03 ui_in/uo_out 8-bit nibble bus + uio pin map
  (G1.06 pin policy), verified end-to-end (G3.05 S1/S2: released state
  OE=0, pullup High, ALERT=0, H_READY=1 after reset; UART TX on pin0;
  fault → ALERT + release).
- **GAP-1..5 state:** GAP-5 (ena gating) resolved and case-covered
  (G3.04, S9); GAP-1..4 resolved in the G3.02/G3.03/G3.04 analyses
  (start-without-seal/arm = 0x13 correction, per-frame CRC, WAIT cost
  models, fault-code minimum) — all reflected in the frozen B16 RTL and
  the G3 execution context doc.

## 4. Software status (separate report)

- **Assembler/configuration tool:** `tools/assembler.py` (G3.03) — image
  format v1, 16-row cap, entry_row/tx_count/rx_capacity metadata,
  .img/.bin/.hex/.lst/.meta.json/.rows.hex outputs + sha256; selftest
  green; used by all G3.05 scenarios.
- **G1.03 programming tool:** the nibble-host frame builder in the G3.03
  clean-gen TB (`common/gen_tb_nibble_clean.py`, canonical) + G3.05
  `tb/build_scenarios.py`/`run_scenario.py` — BEGIN envelope with the G1.03
  §5 baseline pin policy (allow=01, od=00, oe=01, val=01; G3.03 envelope
  used 0/0/0/0 — documented in G3.05 report §7, item P2).
- **Golden encodings:** 8 G3.03 programs + G3.05 goldens
  (`tools/goldens/{nop-end,uart-max16,uart16-arm}`; uart16-arm = the
  G2.04-verified 16-byte UART TX program, sha `a86b709c…`; P1:
  uart-max16.json has an EMPTY tx list and is NOT a 16-byte UART program —
  documented, S2 uses uart16-arm).
- **Command documentation:** G3 execution context doc
  (`docs/g3-execution-context.md`, frame formats, host sequence
  begin_load→image_we→tx_we→seal→arm→start with TX-before-SEAL, status
  codes, fault model, LOOP semantics) + operation/configuration contract
  (G2.07, v1.0-draft) + per-WP results docs.

## 5. Verification status (separate report)

- **G3.01 matrix execution:** 176/176 (F1 ops / F2 boundary / F3
  invalid), host-interface loading only (no-backdoor rule), TERMINAL2
  event probes, results v1.0 committed.
- **G3.04 unit suites:** 40/40 (pin states, timer boundaries, buffer
  empty/full, gate/crossing inventory; round-1 harness after the recorded
  harness incident; manifest 330/330).
- **G3.05 S1..S10:** 10/10 PASS, 171 frames, every frame CRC-checked
  (request + response), all response budgets met (cyc=0). Error paths
  covered: 0x03/0x04/0x07/0x0D/0x0B/0x16, link timeout at exactly 65536
  ticks, ena deassert, reset mid-run, TX-empty with no partial UART byte.
- **Checker independence:** separately authored checkers per WP
  (G3.03 clean-gen TB + parent re-derivation; G3.05 `check_e2e.py`
  independent of the TB log; parent wrote an additional independent VCD
  UART decoder used for the S2 pin0 waveform: 16/16 expected bytes on the
  native VCD and on the chipsim VCD). **chipsim corroboration:** G3.03
  (candidate `3f807ddd…`, sim+assertions pass) and G3.05 S2 (candidate
  `4a8c10a0…`, job `1310fdd1…` completed clean on chipsim-managed Icarus
  12.0, 24/24 frames crcok=1, terminal state identical, VCD decode
  16/16). Workbench limit sequence documented
  (`chipsim-corroboration/notes.md`).
- **No-backdoor evidence:** static grep records per WP (G3.05 report §6:
  exact commands + output, clean; parent independent re-scan clean;
  TBs touch the DUT only through ports; host stimulus lives in TB regs).
- **Parent verification (G3.05 close):** manifest 100/100
  `sha256sum -c`, full-suite re-run green, frozen-RTL hash identity,
  independent no-backdoor scan, independent VCD decode — all recorded in
  the work log 2026-11-16 entry.

## 6. Physical status (separate report)

- **G3.06 integrated checkpoint** (LibreLane 3.1.0.dev3, pinned image
  `d109140b…`, ihp-sg13cmos5l, 8x4, DIE_AREA 0 0 1724.16 710.64,
  20,002,000 Hz screening — same flow identity as G2.05 physical-01):
  72/72 steps, 0 flow errors.
  - DRC: 0 (OpenROAD route 204→0; Magic 0). LVS: 0. Antenna: 0.
    Power-grid: 0 (IR drop 74.8 uV).
  - STA: setup WNS +27.76/+18.90/+3.62 ns (fast/typ/slow), hold WNS
    +0.145/+0.457/+1.022 ns, 0 setup/hold/cap violations.
  - Slew: 7 violations, nom_slow corner only (CD-2).
  - Area: 54,534 stdcells / 835,306 um² = **69.1%** of core
    (G2.05 C128-only baseline: 34.6%; delta: logic +7,250 cells [nibble
    host], buffers +19,325 [flow timing/hold repair]). Power 8.42 mW;
    wirelength 1,969,575 um.
  - **Corrective decisions (recorded in checkpoint-report.md §3,
    Notion G3.06 page 2026-11-16):** CD-1 — the provisional 40%
    utilization objective is retired for the integrated design; the
    binding criterion (8x4 allocation fit: DRC-clean, routing converged)
    is MET; no architecture/allocation change, ADR-001/ADR-003 not
    reopened; 69.1% recorded as the integrated G3 baseline. CD-2 — the 7
    nom_slow slew violations are accepted with note (setup/hold closed
    all corners; screening-level evidence, no silicon claim); slew
    reduction is a G4 physical-optimization target; no constraint
    relaxation (flow constraints identical to G2.05).
  - **Evidence level:** Synthesized/Routed (Simulated at the design level
    via G3.01–G3.05). No silicon-validated claims anywhere in the stage.
  - Note: the checkpoint run executed on B15 RTL; B16 (one-condition
    change, parent-verified 20/20) post-dates the run — recorded as a
    checkpoint note, results stand (no area/timing impact expected;
    re-run is a G4 hygiene item, not a stage blocker).

## 7. Implementation revision and interface compatibility record

- **Implementation revision (frozen for G3 close): B16.**
  - `g303_nibble_host.sv` sha256 `08699ef5ec52b9192d9b3da9f13fe00f08bf3d60eacb3bcf41b2b0d986cf2535` (B1–B16 fix log in the G3.03 results doc; B15 constant CRC loop bound for the yosys proc pass; B16 valid CRC on READ_RX rejection responses).
  - `g2_c128.sv` `1ff81bd5…`, `g2_record_fetch.sv` `197b805d…`,
    `g2_ac_serial_payload.sv` `647f631c…`, `g2_ac_pins.sv` `00c2aee1…`,
    `g2_ac_scalar_decode.sv` `a7c3c951…` (unchanged since G2/G3.02).
  - Top wrapper for physical: `tt_um_g3_c128_256` (G1.03 ui/uo/uio map;
    G3.06 flow project).
- **Interface compatibility:**
  - **Host interface (G1.03 nibble):** request/response framing, 9
    opcodes, 16 status codes, per-frame CRC16-CCITT (init 0xFFFF, not
    chained), 16/256/512-cycle budgets — implemented and exercised
    end-to-end (G3.03 20/20, G3.05 171 frames). Response CRC is now valid
    on all paths including rejections (B16).
  - **Pin interface (G1.03/G1.06):** uio pin map + pin policy baseline
    verified at the pad in G3.05 (released state, UART TX 8N1 MSB-first
    115200-equivalent grid, ALERT on fault, no partial byte on TX-empty).
  - **Image format (v1):** assembler output accepted by the real loader
    model (G3.03 golden acceptance); 16-row cap; byte order/endianness
    explicit in the format doc.
  - **Physical constraints:** identical to the G2.05 qualified run
    (20002000 Hz, 8x4, DIE_AREA 0 0 1724.16 710.64, ihp-sg13cmos5l) —
    no constraint drift between the G2.05 baseline and the G3.06
    checkpoint (CD-2 explicitly declines relaxation).
  - **Toolchain identity:** iverilog 12.0 + vvp (simulation, native and
    chipsim-managed), LibreLane 3.1.0.dev3 pinned image d109140b
    (physical), PDK ihp-sg13cmos5l — recorded in the G3.06
    input-manifest.json.

## 8. Review method (recorded)

- Agent self-review with the section-1 limitation; cross-check rule:
  every claim traced to a committed artifact (commit + path above), every
  section-2 row answered, no orphan claims. Physical and simulation
  evidence were produced by independent toolchains (LibreLane/OpenROAD/
  Magic; iverilog native vs chipsim-managed); the parent independently
  re-ran and re-decoded the G3.05 close evidence.

## 9. Known limitations register (standing at this review)

1. **REQ-020 / RSK-004:** all speeds simulated at the internal 20 MHz
   clock; no on-pad / board / silicon claims (screening-level evidence;
   no silicon-validated maturity anywhere in G3).
2. **Self-review limitation** (section 1; no independent human
   certification — RSK-009 remains open).
3. **49.995 ns screening vs 50 ns release** claim split (ADR-003,
   Proposed).
4. **A32/B64 not carried through full PnR** (G2.05 scope decision; C128
   is the selected baseline per ADR-001, Proposed).
5. **G3.06 utilization 69.1%** (vs the retired 40% provisional objective)
   — recorded as the integrated G3 baseline under CD-1.
6. **7 nom_slow slew violations** (CD-2) — G4 physical-optimization
   target.
7. **G3.06 checkpoint ran on B15 RTL** (B16 post-dates; one-condition
   change; re-run is G4 hygiene).
8. **SRAM and pad characterization deferred** (architecture: FF store;
   RSK-003) — no SRAM macro in the G3 baseline.
9. **G3.03 envelope pin policy 0/0/0/0** (loader cases checked taps, not
   pads) — superseded by the G1.03 §5 baseline in G3.05 (documented,
   G3.05 report §7 P2).

## 10. Required changes record (owner action / future stages)

- **Corrective decisions pending owner sign-off:** CD-1, CD-2 (G3.06
  checkpoint; Notion G3.06 page updated 2026-11-16 with the full result
  and routing).
- **Open register items at review time (Notion "Risks Decisions and
  Changes", 15 records):** RSK-001..RSK-012 all Open (incl. RSK-012 G2
  gate-delay schedule compression — the G2 gate was accepted 2026-11-10,
  closing its trigger; status update is an owner UI action); ADR-001,
  ADR-002, ADR-003 all Proposed (G3 evidence — this record — supports
  the owner decision to accept them; no agent-side record-property
  changes possible).
- **WP Status sync (owner UI):** G3.01–G3.05 → Done, G3.06 → Done per
  the CD-1/CD-2 verdict, G3.07 → Done upon review acceptance; G2-era WP
  statuses still pending the same sync.
- **G4 entry prerequisites:** (a) owner sign-off on CD-1/CD-2; (b)
  slew-violation reduction pass (G4 physical optimization, target: 0);
  (c) optional B16 re-run of the G3.06 checkpoint (hygiene, not
  blocking); (d) SRAM/pad characterization scoping (RSK-003/RSK-004);
  (e) no architecture change — the B16 revision + 8x4 allocation +
  20002000 Hz screening constraint carry into G4.
- **Deferred work:** SRAM macro integration, pad/board characterization,
  release-constraint (50 ns) physical pass — all outside G3 scope per
  the G3.06 plan and CD-1.

## 11. Disposition

**G3 stage review: PASS (with recorded limitations §9 and corrective
decisions CD-1/CD-2 §6).** All six WP acceptances met (four met, one met
with note [B16], one met with recorded corrective decisions).
Recommendation to the owner: accept the G3 gate and the B16
implementation revision as the G4 baseline (Notion = decision authority;
gate state change is an owner action).
