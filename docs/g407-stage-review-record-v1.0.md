# G4.07 — Stage review record: freeze the complete G4 baseline (v1.0)

> **DRAFT — pending G4.07 owner review.** This is a review-record **skeleton** prepared for the
> G4.07 freeze gate. It records evidence and dispositions; it does **not** record a decision.
> G4.06 is COMPLETE at evidence level (2026-11-19). **No freeze, no tag, and no acceptance is
> claimed anywhere in this document.** `baseline-hw-v0.1` is a *suggested* tag name only — it is
> not an existing release.

## 1. Gate, baseline, date, reviewer

- **Gate:** G4.07 — freeze the complete G4 baseline (hardware / interface / configuration tag).
  Per the freeze-prerequisite review, G4.07 entry is assessed only after the complete-flow
  physical results exist (they do, at evidence level: G4.06 checkpoint) and the freeze artifact
  inventory is bound to one identifiable revision (draft: `freeze-manifest.json`).
- **Baseline commit:** `51cd2ad1556c23d688e7c991f337586b05263290` — current HEAD of
  `/home/dev/protocol-emulator-asic-qwen` (branch `main`), read 2026-11-19 with the single
  read-only command named in the task (`git log -1 --format=%H`), cross-checked against a direct
  read of `.git/HEAD`/`.git/refs`. No other git command was executed.
- **Date:** 2026-11-19 (skeleton draft date; review date = PENDING).
- **Reviewer:** **AGENT SELF-REVIEW (qwen session) — NOT an owner acceptance; owner review pending.** No reviewer is named or invented in this draft.
- **Attendees:** `[SKELETON — fill at review time; do not invent names]`
- **Self-review limitation (label, per G0 D07 / G2.07 / G3.07 precedent):** this is an agent
  self-review with separately authored checkers, independent re-runs, and independent
  simulation/physical toolchain evidence (native iverilog 12.0 + LibreLane 3.1.0.dev3 /
  OpenROAD / Magic / Netgen). It is **not** independent human approval/certification. Owner
  acceptance of the G4 gate and authorization of the exact freeze revision/tag are separate
  owner decisions (Notion = decision authority); this record provides the evidence and
  disposition that decision is based on. Agent review is not independent human sign-off.

## 2. Entry criteria

1. All six G4 work packages (G4.01–G4.06) closed and recorded at evidence level in-repo, with
   manifests and reports (section 3).
2. The corrected B17 switching package (G4.04 `work-report-b17.md`) supersedes the historical
   13-segment draft; B17 re-verification 15/15 (G4.05).
3. Complete-baseline synthesis/physical rerun on B17 finished: G4.06 `phys-01` attempt 2,
   72/72 steps, 0 flow errors, DRC/LVS/antenna pass, 0 setup/hold violations at all three
   corners (agent-verified evidence, not owner acceptance).
4. Freeze artifact set drafted per the "Exact freeze artifact set" table in
   `evidence/G4/g406-hardening-2026-11-18/runtime-diagnosis-20261118T0743Z/freeze-prerequisite-review.md`:
   `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (DRAFT inventory, full hashes).
5. Residual bugs, qualifications and change rules recorded (section 6) without silent
   inheritance or constraint relaxation.
6. Held-out protocol selection **not** performed (owner decision, post-freeze).

## 3. Required evidence (by path)

- G4.01 UART: `evidence/G4/g401-uart-2026-11-16/` — `report.md` (PASS 10/10), `manifest.sha256`,
  `scenarios/`, `out/`, `tools/goldens/` (uart_tx, uart_rx), `vcd-regeneration-2026-11-18.sha256`
  (VCD-regeneration addendum, retained).
- G4.02 SPI: `evidence/G4/g402-spi-2026-11-16/` — `report.md` (PASS 8/8), `manifest.sha256`,
  `scenarios/`, `out/`, `tools/goldens/` (spi_mode0–3), VCD addendum.
- G4.03 I2C: `evidence/G4/g403-i2c-2026-11-17/` — `report.md` (PASS 10/10), `manifest.sha256`,
  `scenarios/` (incl. s3 NACK, s4 ACK, s5 repeated start, s6/s7 stretch ok/timeout), `out/`,
  `tools/goldens/` (i2c100w/i2c400w/i2c100r/i2c400r/i2crs/i2cstretch/i2cnackack/i2cnacknack),
  VCD addendum.
- G4.04 switching: `evidence/G4/g404-switching-2026-11-17/` — **use `work-report-b17.md`
  (corrected B17 package: 6/6, 620 frames, 25 terminals, 15-segment s3, 24/24 STOPPED
  STATUS-wire tick checks)**, not the historical `report.md` alone; retain historical
  `report.md` + `report-v1.1-audit.md` (failures/corrections) in evidence; `manifest.sha256`.
- G4.05 budgets/reconciliation: `evidence/G4/g405-budgets-2026-11-17/` — `report.md`,
  `reconciliation.md` (15/15 EXACT, 0 per-row delta), `recon-*.json` (15), `fire-timelines.json`,
  `execution-table.md/.json`, `storage-table.md/.json`, `response-budgets.md`
  (3188/3188), `b17-reverification.json` (15/15), `manifest.sha256`.
- G4.06 hardening (physical): `evidence/G4/g406-hardening-2026-11-18/` — `checkpoint-report.md`
  (corrected buffer deltas; +33% misread voided), `input-manifest.json` (7 RTL source hashes),
  `run-artifacts.json` (run output artifact hashes), `reports/` (metrics, manufacturability,
  LVS tail, DRT-end summary), `interrupted-run-20261118T1101Z/` (attempt 1, preserved),
  `runtime-diagnosis-20261118T0743Z/freeze-prerequisite-review.md` (this gate's checklist),
  `manifest.sha256`, `PROGRESS.md`.
- Flow project (outside repo, read-only): `/home/dev/protocol-emulator-asic-g3-physical/
  g406-hardening-20261118/c128/` — `src/` (7 RTL files), `config.json`, `user_config.json`,
  `constraints/screening.sdc`, `tt/` deck, `info.yaml`, launch logs; run dir
  `runs/phys-01/` (identified, **not read** by the draft).
- Freeze inventory (this draft): `evidence/G4/g407-freeze-20261118/freeze-manifest.json`,
  `review-record.md`, `manifest.sha256`; this record: `docs/g407-stage-review-record-v1.0.md`.

## 4. Six G4 exit-review items — evidence cross-reference

Evidence scope is recorded, **not** a task-count verdict. Status column = evidence level only.

| # | Exit-review item | Evidence (committed path) | Evidence-level status |
|---|---|---|---|
| 1 | Baseline UART TX/RX; SPI modes 0–3; I2C 100/400 contracts | `evidence/G4/g401-uart-2026-11-16/report.md` (PASS 10/10, G1.02 8N1 contract incl. all-256, clock mismatch, framing, reset); `evidence/G4/g402-spi-2026-11-16/report.md` (PASS 8/8, modes 0–3 × 16B/all-256B, CS/SCK wire contract per byte run); `evidence/G4/g403-i2c-2026-11-17/report.md` (PASS 10/10, 100/400 kHz write+read, open-drain SDA/SCL contract) | met at evidence level (B16 stack; protocol behavior carries to B17 per G4.05 §C2 — host-only OP_STAT change) |
| 2 | Switching without RTL/parameter changes | `evidence/G4/g404-switching-2026-11-17/work-report-b17.md` (**corrected B17 package** — 6/6 PASS, 620 frames, 25 terminals, 15-segment s3 incl. i2cack/i2cnk, 24/24 STOPPED STATUS-wire tick checks vs reference terminals; B17 diff = one OP_STAT concat; no timing constant changed). Historical `report.md` (13-segment B16 draft) + `report-v1.1-audit.md` retained as history, superseded for closure claims | met at evidence level (B17) |
| 3 | ACK/NACK/repeated start/stretch/buffers | ACK/NACK: `evidence/G4/g403-i2c-2026-11-17/scenarios/s4-i2c-ack.json`, `s3-i2c-nack.json`, goldens `i2cnackack/` + `i2cnacknack/` (shared image bytes, distinct peer responses resp=[0]/resp=[1]); B17 s3 terminals 676 (ACK, reason 01) / 596 (NACK, reason 02) per `work-report-b17.md`; repeated start: `scenarios/s5-i2c-rs.json`, golden `i2crs/` (ticks 3499); stretch: `scenarios/s6-i2c-stretch-ok.json` (1521), `s7-i2c-stretch-to.json` (100000 fault 0x11 LIMITABS), golden `i2cstretch/` (shared image bytes, distinct peer stretch behavior); buffers: `evidence/G4/g405-budgets-2026-11-17/storage-table.md/.json` (15/15 fit: image 256 B/16 rows, tx_mem 16 B, rx_mem 16 B, host staging 24 B; zero-slack caps noted) | met at evidence level |
| 4 | Cycle-to-pin reconciliation | `evidence/G4/g405-budgets-2026-11-17/reconciliation.md` (C1: 15/15 programs close per-row with 0 delta, incl. WAIT stalls 464-t SCL stretch / 99,444-t limit fault; C3: one bounded +1-tick uart-rx peer-grid case; C4: 3188/3188 response budgets), `recon-*.json` (15, verdict EXACT), `fire-timelines.json`, `response-budgets.md` | met at evidence level |
| 5 | Complete-baseline synthesis/physical rerun | `evidence/G4/g406-hardening-2026-11-18/checkpoint-report.md` (72/72 steps, 0 flow errors; manufacturability: DRC 0, LVS "Circuits match uniquely", antenna pass; **0 setup/hold violations all 3 corners**; utilization 69.2233%; power 8.480 mW; corrected buffer deltas: hold 12,332 vs 12,276 +0.46%, timing-repair 16,364 vs 16,360 +0.02%; +33% misread voided), `run-artifacts.json` (def/odb/nl.v/metrics/DRC/LVS hashes), `reports/`, `input-manifest.json` (7 source hashes) | met at evidence level — **agent-verified, NOT owner acceptance** |
| 6 | Semantics/interface/configuration freeze | `docs/interfaces.md` (G1.03 contract, wire revision 1, STAT run_ticks [100:80]); `docs/operation-config-contract-v1.0-draft.md` (v1.0-draft — owner to confirm final version); configuration: `g406-hardening-20261118/c128/{config.json,user_config.json,constraints/screening.sdc,tt/}` hashes in `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (flow set) | DRAFT — pending owner confirmation at freeze |

## 5. Status by domain (separate sections)

### 5.1 Design (RTL + semantics)

- 7-source B17 set pinned by full sha256 (freeze-manifest set 1): `tt_um_g3_c128_256.v`,
  `g303_nibble_host.sv` **B17** `5d9b29037c15…181e10`, `g2_c128.sv`, `g2_record_fetch.sv`,
  `g2_ac_scalar_decode.sv`, `g2_ac_serial_payload.sv`, `g2_ac_pins.sv`; all verified against
  `input-manifest.json` and re-hashed read-only from the flow project `src/`.
- No DUT bugs found in G4.01–G4.04 (per-WP disposition sections). B17 closed the two G4.04
  acceptance gaps (OP_STAT run_ticks under-packing; missing i2cack/i2cnk in s3).
- **Status: COMPLETE at evidence level — owner review pending.**

### 5.2 Software (host / loader / interface)

- B17 nibble host (frame protocol → image load → ARM/START → pin execution); no backdoor memory
  initialization in any acceptance run (images enter via host frame protocol, G3.05 rule).
- Interface docs: `docs/interfaces.md` (owner-approved 2026-10-16 as provisional G2 baseline);
  `docs/operation-config-contract-v1.0-draft.md` still **draft** (v1.0-draft, G2.07 output).
- Operation/assembler format reference: candidate paths hashed in freeze-manifest set 4; exact
  revision **PENDING owner selection** at freeze.
- **Status: COMPLETE at evidence level — owner review pending; contract draft promotion PENDING.**

### 5.3 DV (verification)

- Simulation evidence only (Icarus 12.0 + behavioral peers): G4.01 10/10, G4.02 8/8,
  G4.03 10/10, G4.04 6/6 (B17), G4.05 15/15 exact per-row closures + 3188/3188 budgets.
- G4.04 corrections retained: historical 13-segment draft superseded by the corrected B17
  package; checker decode-formula deviation documented in `work-report-b17.md` §5.
- G2.04↔G4 drift: one bounded +1-tick case (uart-rx, TB peer-grid reference), fully documented
  in G4.05 §C3; G4 baseline value 28084 used.
- Not silicon/firmware evidence. **G5 remains open** (adversarial/seeded regression, formal or
  disposition, worst-case/CDC/reset audit, checker-sensitivity/coverage, post-freeze held-out
  selection, Must-matrix) — not closable from baseline passes or a G4.06 success.
- **Status: COMPLETE for G4 scope at evidence level — owner review pending.**

### 5.4 Physical

- **DONE at evidence level per the G4.06 checkpoint report** (`evidence/G4/g406-hardening-2026-11-18/
  checkpoint-report.md`), run `phys-01` attempt 2:
  - 72/72 steps, 0 flow errors; `error.log` empty; `manufacturability.rpt`: Antenna / LVS / DRC all
    pass — **DRC 0 errors**, **LVS: circuits match uniquely** (0 unmatched device/net/pin).
  - **0 setup violations and 0 hold violations at all three corners**
    (nom_fast_1p32V_m40C / nom_typ_1p20V_25C / nom_slow_1p08V_125C); worst setup slack slow
    (binding) +3.112 ns; worst hold slack fast +0.118 ns.
  - Core utilization **69.2233%** (vs B15 69.1380%, +0.085 pt); 54,520 stdcells / 836,337 um²;
    power **8.480 mW** total (vs 8.422); DRT wirelength 1,963,893 um (−0.29%); DRT converged
    133→20→10→0; hold buffers 12,332 (+0.46%), timing-repair buffers 16,364 (+0.02%) — corrected
    like-for-like deltas (the "+33% hold-repair" note is void, see G4.06 Corrections).
- **Caveat: this is agent-verified evidence, not owner acceptance.** A physical checkpoint is not
  final release sign-off. G4.07 review + freeze is the next gate.
- Pending physical-side items (outside the draft's read scope of `runs/`): per-file hashes of
  GDS/LEF/final DEF and the final-run resolved.json — see freeze-manifest set 3 pending_items.
- **Status: DONE at evidence level — owner acceptance pending.**

## 6. Open defects / risk acceptance (register)

No silent inheritance; no constraint relaxation. Dispositions PENDING owner.

| ID | Item | Evidence | Disposition (PENDING owner) |
|----|------|----------|------------------------------|
| G4.07-D1 | B17 binding **slow-corner setup margin +3.112 ns vs B15 +3.622 ns** (−0.510 ns). Still positive; 0 violations all corners | G4.06 checkpoint-report metrics table | Accept reduced margin or require mitigation before freeze |
| G4.07-D2 | **Max-slew violations slow corner: 18 (B17) vs 7 (B15)**; both within flow-checker tolerance (checker passed both runs) | G4.06 checkpoint-report metrics table | Accept or treat as G4/G5 optimization target (cf. G3.06 CD-2 carried 7 slow-corner slew violations as a G4 optimization target) |
| G4.07-D3 | **Provisional 40%-utilization objective NOT MET: 69.2233% vs 40%** — carried limitation from G3.06 (G3.06 CD-1 retired the 40% objective in favor of 8x4 fit) | G4.06 checkpoint-report verdict + status line | Confirm CD-1 retirement stands or re-open; record as accepted deviation in the freeze |
| G4.07-D4 | **G3 owner acceptance + CD-1/CD-2 sign-off not evidenced locally** (existing G3 review + repo context do not evidence it; `docs/change-record.md` has no later G3/G4 acceptance entry). This draft does not assert no decision exists elsewhere | G3.07 record; freeze-prerequisite-review "Gated on owner/reviewer decisions" | Owner locates explicit acceptance/sign-off or disposes of them |
| G4.07-D5 | **Held-out protocol selection = owner decision, post-freeze** (G5.05 depends on G5.04; zero-slack storage: no growth headroom per G4.05) | G4.05 report §Limitations; freeze-prerequisite-review | Not performed here; owner selects after an actual freeze |

Change rules after freeze (per spec): hardware change after freeze invalidates affected held-out
evidence — preserve the attempt, re-freeze, and obtain a different post-freeze case decision. Any
waiver needs scoped evidence/risk/expiry and owner approval; it cannot replace mandatory checks or
cure invalid compliance. D07 change fields apply to any post-freeze change: ID/source/reason,
affected requirements, alternatives, cost/schedule, compatibility, reruns, gates reopened,
reviewer/disposition; prior baselines/failures retained.

## 7. Decision

**PENDING** — `[SKELETON]` Named reviewer records the evidence-based
pass / fail / conditional / reopened decision, limitations and risk acceptance here; the owner
authorizes the exact freeze revision/tag (suggested `baseline-hw-v0.1` — not an existing release)
and the necessary decision/status changes. **No decision is recorded in this draft.**

## 8. Actions / owner / due

| # | Action | Owner | Due |
|---|--------|-------|-----|
| A1 | Review the DRAFT freeze inventory + this record; resolve G4.07-D1…D5 dispositions | Owner + named reviewer | PENDING (TBD) |
| A2 | Pin the exact freeze revision: hash GDS/LEF/final DEF + final resolved.json under `runs/phys-01/` (out of draft read scope), or extend `run-artifacts.json` | Agent (on owner request) + owner | PENDING (TBD) |
| A3 | Promote/confirm `docs/operation-config-contract-v1.0-draft.md` to the frozen version; select operation/assembler format reference revision | Owner | PENDING (TBD) |
| A4 | Locate or disposition G3 owner acceptance + CD-1/CD-2 sign-off | Owner | PENDING (TBD) |
| A5 | Authorize freeze + tag (suggested `baseline-hw-v0.1`), actual timestamp, and this record's decision field | Owner | PENDING (TBD) |
| A6 | Post-freeze: held-out protocol selection (G5.05) on unchanged hardware; G5.06/07 evidence chain | Owner + agent | PENDING (post-freeze) |

No due dates are invented; all are set by the owner at review.

## 9. Limitations of this draft

- Agent self-review, not independent human sign-off (section 1).
- Simulation evidence is not physical validation; physical evidence is the G4.06 run (agent-verified).
- Pad/board/silicon claims remain uncharacterized/qualified.
- No Notion readback; local captured acceptance text is the planning basis.
- `runs/phys-01/` untouched by this draft; per-file hashes inside it (beyond `run-artifacts.json`)
  are pending.
- No git inspection beyond the single read-only `git log -1 --format=%H` for the baseline commit.
- No freeze, tag, or acceptance is claimed; no reviewer or hash is invented; missing fields are
  marked PENDING/missing.
