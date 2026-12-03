# Release-input identity crosswalk — frozen B17/G4 inputs x G5 requirement gaps (2026-12-03)

Sequence step 1 of the G6/G7 readiness prep (`evidence/tracking/g6-g7-readiness-audit-2026-12-03/
report.md`, section 5): one manifest crosswalk from the frozen B17/G4 physical inputs to the G5
requirement gaps. Records-only. **No candidate promotion, no freeze, no gate change, no execution,
no board, no publication.** Every hash below is copied from the frozen records cited (read-only);
nothing is re-invented.

## 1. Frozen identity (the only physical input set)

- Baseline: `baseline-hw-v0.1` at commit `57c21a7cb1eef068f5973191520fc33b270c0293`
  (verified 2026-12-03: tag resolves to that commit; commit is an ancestor of current HEAD;
  140/140 file hashes verified at freeze per the decision record).
- Authority: `evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md` (owner acceptance
  "i accept all recommendation" on `owner-decision-packet-20261119.md`; G4 gate PASS; G4.07 CLOSED).
- Inventory of record: `evidence/G4/g407-freeze-20261118/freeze-manifest.json` (DRAFT inventory
  superseded as a "pending review" document by the decision record, but its hash sets are the
  binding inventory — 140/140 re-verified at `57c21a7`).
- Post-freeze rule (decision record): all work must reference `baseline-hw-v0.1` / `57c21a7…`;
  the frozen artifact set must not be mutated (append-only evidence only); hardware change after
  freeze invalidates affected held-out evidence (preserve, re-freeze, re-decide).

### 1.1 RTL (7 files — integrated set, flow project `g406-hardening-20261118/c128/src/`)

| file | sha256 (prefix) |
|---|---|
| `tt_um_g3_c128_256.v` | `d205a9e0…` (G3.06 top wrapper unchanged) |
| `g303_nibble_host.sv` | `5d9b2903…` (B17 host; B16 preserved in G4.04 history) |
| `g2_c128.sv` | `1ff81bd5…` |
| `g2_record_fetch.sv` | `197b805d…` |
| `g2_ac_scalar_decode.sv` | `a7c3c951…` |
| `g2_ac_serial_payload.sv` | `647f631c…` |
| `g2_ac_pins.sv` | `00c2aee1…` |

(Full 64-char hashes: freeze-manifest.json `sets.rtl_and_reviewed_semantics`.)

### 1.2 Flow / parameters / constraints (hashed in freeze-manifest.json `flow_synth_params_constraints`)

- `config.json` `75cee057…`, `user_config.json` `e59b3e2a…`, `info.yaml` `b836b13e…`,
  `constraints/screening.sdc` `78ac1cd6…`, `tt/tech/ihp-sg13cmos5l/def/tt_block_8x4_pgvdd.def`
  `64b52f21…`, plus the complete 21-file `tt/` deck hash inventory (same section).
- Flow identity: LibreLane `3.1.0.dev3`, image
  `ghcr.io/librelane/librelane@sha256:d109140b…` (full digest in manifest), PDK
  `ihp-sg13cmos5l` (**revision string PENDING — deck is hash-pinned instead**), 8x4 tile, die
  1724.16 x 710.64 um, clock 49.995 ns (20,002,000 Hz) + 0.5 ns uncertainty, corners
  `nom_fast_1p32V_m40C` / `nom_typ_1p20V_25C` / `nom_slow_1p08V_125C`.
- Launch: `run-tool.sh` (owner repo) -> `python -m librelane --docker-no-tty --dockerized
  --manual-pdk -p ihp-sg13cmos5l --run-tag phys-01 --overwrite <abs>/config.json <abs>/user_config.json`.

### 1.3 Mapped physical artifacts (run `phys-01`, attempt 2, 72/72, 0 flow errors)

Binding identifiers: run dir + `run-artifacts.json` (hashes recorded at run completion
2026-11-19T05:45Z; retained local copies re-hashed identical).

| artifact | sha256 (prefix) | retained local copy |
|---|---|---|
| `final/metrics.json` | `a7510840…` | `evidence/G4/g406-hardening-2026-11-18/reports/metrics.json` |
| `final/metrics.csv` | `28192c1d…` | `reports/metrics.csv` |
| `72-misc-reportmanufacturability/manufacturability.rpt` | `038bd8e2…` | `reports/manufacturability.rpt` |
| `66-netgen-lvs/netgen-lvs.log` | `cdb09254…` | `reports/netgen-lvs-tail.log` |
| `62-magic-drc/magic-drc.log` | `83c370e4…` | none (original under runs/) |
| `44-openroad-detailedrouting/tt_um_g3_c128_256.def` | `28731cea…` | none |
| `…/tt_um_g3_c128_256.odb` | `a1d39e3f…` | none |
| `…/tt_um_g3_c128_256.nl.v` | `72c3b2c5…` | none |
| `error.log` | `e3b0c442…` (empty) | none |

Pending inventory items (freeze-manifest `pending_items`): per-file hashes for
`final/` GDS/LEF/DEF (under runs/, outside the draft read scope), final-run `resolved.json`,
per-step log tree enumeration, PDK revision string. **A G6 release manifest must close these**
(hash the final/ files or extend run-artifacts.json; record the PDK revision or keep the
hash-pinned deck statement).

### 1.4 Interface / contract / format references (frozen at G4.07)

- `docs/interfaces.md` `fce995ad…` (G1.03 host/pin/external-component contract, owner-approved
  2026-10-16 provisional baseline; wire revision 1; STAT run_ticks [100:80]).
- `docs/operation-config-contract-v1.0-draft.md` `501a9b6e…` — **promoted to v1.0 at the freeze**
  (content unchanged; same hash remains valid).
- Pinned assembler format reference: `examples/g2-connected-model/candidate-c/ASSEMBLER.md`
  `e5caf894…` + `assemble.py` `2a4aa29d…`. Golden `program.json` format (per-WP
  `tools/goldens/*/program.json`) remains the de-facto program description format.

### 1.5 Baseline programs (15 cases) and constants

- 15 baseline workload cases (UART TX/RX; SPI m0-m3; I2C w100/w400/r100/r400/repeated-start/
  stretch-ok/stretch-timeout/ACK/NACK): image, program.json, envelope scenario and reference
  terminal (B17 s3-full-baseline) per case, with 3 shared image-byte groups (spi-m0/m3,
  i2c-stretch-ok/timeout, i2c-ack/nack) — full table in freeze-manifest.json
  `sets.baseline_loaded_programs`. G4.05 reconciliation: 15/15 exact (0 delta), B17
  re-verification 15/15, 3188/3188 response budgets.
- Existing constants (recorded, not new): image 256 B / 16 rows; TX/RX staging 16 B;
  request/response host staging 24 B; watchdog 2,000,000 ticks; short-wait 22,000 ticks;
  host-gap 65,536; response budgets 16/256/512; nominal clock 20 MHz.

### 1.6 Frozen PPA / defect dispositions (decision record)

- D1: B17 slow-corner setup margin +3.112 ns — ACCEPTED as a recorded characteristic (0
  violations at 3 corners).
- D2: max-slew slow corner 18 vs 7 — ACCEPTED within checker tolerance; no DRC violation.
- D3: provisional 40% utilization objective RETIRED (CD-1 retired); **69.2233% recorded as the
  frozen PPA baseline**.
- Screening result is a checkpoint, not a release sign-off: no pad timing, no mapped-behavior
  (gate-level) check, not the full mandatory submission evidence set.

## 2. G5 requirement gaps against the frozen inputs

| item | state | gap / disclosure for the release |
|---|---|---|
| G5.01 (verification closure of frozen behavior) | COMPLETE (149/149 PASS, zero DUT defects) | none — carried into G5.07 review input |
| G5.02 (loader/STOP safety) | COMPLETE (full matrix 12/12; checkers PASS) | none — but D07-v2 `ffe5f64` is **ADOPTED CANDIDATE-ONLY**: no baseline install/re-freeze/STA. If a release uses it instead of B17, the change must be recorded, affected semantics verified, the baseline re-frozen, and held-out + impacted physical checks rerun; result sets cannot be combined. This crosswalk keeps B17 as the frozen input; `ffe5f64` is listed as a candidate, **not promoted**. |
| G5.03 (host-receiver study / TX16) | study NEGATIVE/QUALIFIED; TX16 **DEFERRED** (16-row structural blocker, image-specific) | disclosure item: TX16 16-row image not executable within budget; deferral is image-specific, not an impossibility proof. Re-engagement needs a different image structure or an official-scorer run. |
| G5.04 (boundary/branch, new-HDL-simulation scope) | COMPLETE (REV-2 5/5 PASS) | none |
| G5.05 (held-out protocol) | **OPEN — qualified-negative**: DS18B20 and JTAG attempts retained (A/B/VEC FAIL under the pinned reference; 23-row disqualification VOID; SAN52 single-RUN fit NEGATIVE with modeled RX qualified per the 2026-12-03 advisor review). **No qualified held-out image exists.** | **Primary release gap.** The frozen input set contains no held-out protocol image. G5.07 acceptance requires "held-out result checked against freeze; unknown/conditional results disclosed" — the release must disclose the negative held-out record, not silently omit it. G5.06 (and therefore G5.07, and therefore G6 entry) is blocked on this item's closure decision. |
| G5.06 / G5.07 | not closable yet / Backlog (gate-critical) | G5.07 review (actual recorded reviewer/disposition per REQ-026) is required before actual G6 runs/closures. |
| G3 owner acceptance + CD-1/CD-2 sign-off | **not evidenced locally** (owner-only item outside the G4.07 acceptance) | disclosure item: the local repository does not contain the G3 owner acceptance / CD-1 / CD-2 sign-off records (`evidence/tracking/g3-owner-receipt-review-2026-11-21/report.md`). The release's provenance chain must state this gap or the records must be supplied by the owner. |

## 3. Identity rules for the future G6.06 manifest and G7 release

1. **One commit.** G6 exit criteria: "release evidence matches one commit"; G7 exit: "reports
   and programs reference the frozen release." The G6.06 single-commit manifest must list exactly
   one release commit and every artifact above by path + full sha256, with the run dir +
   run-artifacts.json as the binding identifiers for run outputs.
2. **One physical input set.** B17 / `baseline-hw-v0.1` / `57c21a7…` only. D07-v2 `ffe5f64` may
   appear only as a disclosed candidate with the re-freeze chain required by section 2.
3. **No combined result sets.** B17 screening results and any D07-v2 (or other) results are
   separate; a release must not merge them.
4. **Change rule.** Any post-freeze hardware/flow change invalidates affected held-out evidence:
   preserve the attempt, re-freeze, obtain a new post-freeze case decision; waivers need scoped
   evidence/risk/expiry + owner approval and cannot replace mandatory checks.
5. **Disclosure list (carry into G7.01 docs/claim map and G7.02 review packet):**
   - G5.05 held-out qualified-negative (no qualified held-out image) with evidence links.
   - TX16 deferral (image-specific 16-row structural blocker).
   - G3 owner acceptance + CD-1/CD-2 sign-off not evidenced locally.
   - Pending inventory items (section 1.3) until closed by the G6 release manifest.
   - PDK revision string pending (deck hash-pinned).
   - B17 screening scope limits (no pad timing, no gate-level mapped behavior, not the full
     mandatory submission evidence set).
6. **Owner-only boundary unchanged:** public content/license approval, team/entry identity,
   authorized publication route, official submission remain owner/authorized-actor actions
   (see readiness report section 4).

## 4. Non-claims

- This crosswalk is an identity record, not a freeze, tag, acceptance, gate change, or
  candidate promotion. No hash was recomputed here (all copied read-only from the cited
  records); no file outside this directory was modified.
- It does not close G5.05/G5.06/G5.07 and does not authorize G6 execution.
