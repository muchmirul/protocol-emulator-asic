# G6.06 draft — one-commit release-manifest skeleton (2026-12-03)

**Draft for G6.06 ("Assemble signoff reports and release manifest", card
<https://app.notion.com/p/3f8c71b6018381158110db7a3827c246>, P0 Baseline, gate-critical,
Track Release, Status Backlog, dependency G6.05, estimate 3 h).** Paper-only
preparation per the G6/G7 readiness sequence (sequence step 2); **the commit does not
exist and no commit is made by this task** (the parent commits; publication stays an
owner action). This is the structure/fields of the single commit that will carry the
release, ready to be filled when G6.01–G6.05 evidence exists.

Card acceptance (live, fetched 2026-12-03): *"Hashes match all release artifacts;
required reports located; estimated/simulated/post-route/measured quantities
distinguished; unresolved limitations explicit."* Card output: *"Matched
RTL/program/tool/configuration manifest, performance table and physical signoff
package."* Card body: *"Record actual cell/macro area, clock, supported corners,
timing slack and precheck status. Leave silicon measurements unavailable until
hardware is received and tested."*

Linked requirements (live cards, fetched 2026-12-03):
- REQ-020 Qualified external-speed claims — performance table labels modeled/simulated/
  post-route/measured values separately; unavailable CMOS5L pad data is an explicit
  limitation.
- REQ-025 Configuration and change control — release manifest resolves hashes; change
  record identifies affected requirements/tests/gates; no report reused after an
  invalidating change.
- REQ-026 Evidence-based review and release — review disposition, evidence, unresolved
  issues and reviewer identity (or explicit self-review limitation) recorded.

Governing exit criterion (G6 stage page, live): *"release evidence matches one
commit."* Identity rules adopted from
`evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md` §3: one commit; one
physical input set (B17 / `baseline-hw-v0.1` / `57c21a7…` only); no combined result
sets; change rule (post-freeze hardware/flow change invalidates affected evidence —
preserve, re-freeze, re-decide).

## 1. What the single commit is (and is not)

- **Is**: one Git commit on `main` of `/home/dev/protocol-emulator-asic-qwen` that
  carries the complete release evidence set for the G6 release candidate, including this
  manifest. Every release artifact is either (a) present in the commit at the recorded
  path, or (b) referenced by a binding identifier (run dir + `run-artifacts.json` for
  run outputs under the flow project) whose hash is recorded here.
- **Is not**: a tag (tags are owner-authorized separately), a freeze (the B17 freeze at
  `baseline-hw-v0.1` already exists and is unchanged), an acceptance, a G6 gate closure
  (G6.07 is the review), or a publication (G7.06, owner-authorized).
- **Self-reference rule**: the commit cannot contain its own hash. The manifest records
  the release commit's **parent commit hash + branch + date + message** and the
  commit's own full SHA is recorded in the subsequent checkpoint entry
  (`docs/work-log.md` / Notion receipt) — the established "chicken-and-egg patch"
  pattern used in this repository's history. All release *content* (files + hashes) is
  complete inside the release commit itself.

## 2. Manifest header (metadata block)

| field | type | value / source | status at draft time |
|---|---|---|---|
| `manifest_id` | string | `release-manifest-g6-<release-date>` | template |
| `manifest_version` | string | `1.0` (bump on any change; append-only history) | template |
| `created` | ISO-8601 UTC | creation time of the manifest | pending |
| `created_by` | string | agent session id + role (documentation worker) — never impersonating the owner | pending |
| `task` | string | G6.06 (card URL above) | fixed |
| `status` | enum | `DRAFT` → `ACTIVE` (at G6.07 review) → `SUPERSEDED` (only by a newer version, with reason) | DRAFT |
| `release_commit` | object | see §3 | placeholder |
| `baseline_identity` | object | see §4 | fixed (frozen) |
| `flow_identity` | object | see §5 | fixed (frozen) |
| `artifact_sets` | objects A–H | see §6 | mixed: frozen hashes known; G6.02–G6.05 hashes pending |
| `performance_table` | object | see §7 | pending (G6.03/G6.05 outputs) |
| `quantity_classification` | object | see §8 | template + known entries |
| `limitations_disclosures` | list | see §9 | fixed list (append-only) |
| `provenance_review` | object | see §10 | pending |
| `verification_procedure` | object | see §11 | template |

## 3. Release commit block (placeholder — the commit does not exist)

```json
"release_commit": {
  "sha256_of_commit": "<RELEASE_COMMIT_SHA — filled by the chicken-and-egg checkpoint entry; NOT claimed here>",
  "parent_sha": "<PARENT_COMMIT_SHA of the release commit>",
  "branch": "main",
  "date": "<ISO-8601 UTC, pending>",
  "message": "G6.06: release candidate manifest + G6.01-G6.05 evidence (one-commit release set)",
  "must_contain": [
    "release-manifest.json (this document, final) + release-manifest.json.sha256",
    "evidence/G6/g601-* (constraint/exception audit: final constraint set, exception log, resolved flow values)",
    "evidence/G6/g602-* (release-candidate P&R run: run identity, run-artifacts.json binding ref, or statement that phys-01 is the release run)",
    "evidence/G6/g603-* (setup/hold closure: per-corner STA reports, slack summary, exception dispositions)",
    "evidence/G6/g604-* (physical checks + precheck: DRC/LVS/antenna/IR-drop/disconnected-pins reports, required-checks audit)",
    "evidence/G6/g605-* (gate-level: harness, netlist DUT id, 15-case verdicts + traces, SDF/equivalence disposition)",
    "evidence/G4/g407-freeze-20261118/ (unchanged freeze of record — referenced, not modified)",
    "PROGRESS.md + PROJECT_CONTEXT.md updated (navigation summaries; do not replace history)"
  ],
  "must_not_contain": [
    "any artifact from a different baseline (no D07-v2 ffe5f64 results combined — REQ-025/no-combined-result-sets)",
    "any unreviewed report (every report listed here has a recorded disposition)",
    "private/credential material (owner review boundary, G7 entry rule)"
  ]
}
```

## 4. Baseline identity block (frozen — unchanged)

| field | value | source |
|---|---|---|
| `baseline_tag` | `baseline-hw-v0.1` | freeze-decision-20261119.md (owner acceptance) |
| `baseline_commit` | `57c21a7cb1eef068f5973191520fc33b270c0293` | tag resolution + 140/140 hash re-verification at freeze (2026-11-20) |
| `baseline_status` | FROZEN; append-only evidence only; any post-freeze hardware/flow change triggers the change rule (§9 D5) | freeze-decision + crosswalk §3.4 |
| `rtl_set` | 7 files with full sha256 (freeze-manifest `rtl_and_reviewed_semantics`): `tt_um_g3_c128_256.v d205a9e0…`, `g303_nibble_host.sv 5d9b2903…` (B17), `g2_c128.sv 1ff81bd5…`, `g2_record_fetch.sv 197b805d…`, `g2_ac_scalar_decode.sv a7c3c951…`, `g2_ac_serial_payload.sv 647f631c…`, `g2_ac_pins.sv 00c2aee1…` | freeze-manifest.json |
| `contracts` | `docs/interfaces.md fce995ad…` (G1.03 wire rev 1); `docs/operation-config-contract 501a9b6e…` (promoted v1.0 at freeze); assembler reference `ASSEMBLER.md e5caf894…` + `assemble.py 2a4aa29d…` | freeze-manifest + freeze-decision |

## 5. Flow identity block (frozen)

| field | value | source |
|---|---|---|
| `flow` | LibreLane `3.1.0.dev3`, image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` | freeze-manifest `identities` |
| `pdk` | `ihp-sg13cmos5l`, pdk_root `/home/dev/opt/asic-tools/pdk`; **revision string PENDING — deck hash-pinned instead** (21-file `tt_deck_full_hash_inventory`) | freeze-manifest (pending item carried into §9) |
| `tile` / `die` | 8x4; `0 0 1724.16 710.64` um | freeze-manifest |
| `clock` | `clk` 49.9950005 ns (20,002,000 Hz), 0.5 ns uncertainty | freeze-manifest |
| `corners` | `nom_fast_1p32V_m40C`, `nom_typ_1p20V_25C`, `nom_slow_1p08V_125C` | freeze-manifest |
| `config` | `config.json 75cee057…`, `user_config.json e59b3e2a…`, `info.yaml b836b13e…`, `constraints/screening.sdc 78ac1cd6…` (or the G6.01 release constraint file, if it replaces screening.sdc — then the new file's hash + the change record, REQ-025) | freeze-manifest + G6.01 output |
| `launch_command` | `run-tool.sh` → `python -m librelane --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l --run-tag <run> --overwrite <abs>/config.json <abs>/user_config.json` | freeze-manifest |
| `release_run` | **`<RUN_TAG>` — placeholder.** If G6.02 concludes the phys-01 run (72/72, 0 flow errors) is the release-candidate run with unchanged constraints, `release_run = phys-01` and its `run-artifacts.json` (recorded 2026-11-19T05:45Z) is the binding identifier for all run outputs. Otherwise a new run tag + new run-artifacts.json, with the change chain recorded. | pending G6.02 |

## 6. Artifact sets (every entry: `path`, full 64-char `sha256`, `size`, `provenance`, `classification`)

**Set A — RTL (frozen baseline input; classification "baseline"):** the 7 files of §4 with full hashes from the freeze manifest (already fixed; copied verbatim at fill time).

**Set B — Flow project (classification "configuration"):** `config.json`, `user_config.json`, `info.yaml`, constraint file(s), `tt/` deck 21 files (freeze-manifest `flow_synth_params_constraints`), `src/` 7 files (same as Set A, cross-checked identical), `run-tool.sh` invocation script.

**Set C — Release run outputs (classification "post-route"; binding id = run dir + `run-artifacts.json`):**

| artifact | path (release run) | status at draft time |
|---|---|---|
| mapped netlist of record | `final/nl/tt_um_g3_c128_256.nl.v` | phys-01 copy sha256 `7b0a1e8134a6d5d5ea3140a61bb31f7535aaaf725cd32afe68a0c27b0cbd9439` (recomputed read-only 2026-12-03); re-verify against the release run's run-artifacts.json |
| final SDC | `final/sdc/tt_um_g3_c128_256.sdc` | phys-01 copy `a4bf1483…19c1c` (recomputed read-only 2026-12-03) |
| DEF | `final/def/tt_um_g3_c128_256.def` | phys-01 copy `6baa7ed5…4939e` (recomputed read-only 2026-12-03) |
| GDS | `final/gds/tt_um_g3_c128_256.gds` | phys-01 copy `0ae2b9a3…3f25bb` (recomputed read-only 2026-12-03) |
| LEF | `final/lef/tt_um_g3_c128_256.lef` | phys-01 copy `a33dbf19…ade01` (recomputed read-only 2026-12-03) |
| ODB | `final/odb/tt_um_g3_c128_256.odb` | phys-01 copy `d3921b0e…1010ee` (recomputed read-only 2026-12-03) |
| Verilog header | `final/vh/tt_um_g3_c128_256.vh` | phys-01 copy `d1eddcea…2567f` (recomputed read-only 2026-12-03) |
| SDF per corner (3) | `final/sdf/<corner>/tt_um_g3_c128_256__<corner>.sdf` | phys-01 copies `56875feb…` / `fde42964…` / `347cd9ff…` (recomputed read-only 2026-12-03) |
| metrics | `final/metrics.json a7510840…`, `final/metrics.csv 28192c1d…` | freeze-manifest (hash source: run-artifacts.json; local evidence copies verified identical) |
| manufacturability | `72-misc-reportmanufacturability/manufacturability.rpt 038bd8e2…` | freeze-manifest |

These `final/` per-file hashes close the G4.07 pending inventory items flagged in the
crosswalk §1.3 (the draft recomputed them read-only on 2026-12-03 for the phys-01 run;
at fill time they must be re-verified against the release run's `run-artifacts.json`
and any re-run).

**Set D — Required reports (classification "post-route" / "simulated"; each with recorded disposition):**

| report | run path | content / disposition |
|---|---|---|
| STA per corner | `55-openroad-stapostpnr/<corner>/{summary.rpt,clock.rpt,max.rpt,min.rpt}` | setup/hold closure evidence (G6.03); 0 setup/hold violations at 3 corners in the phys-01 baseline (D1: +3.112 ns slow setup margin — accepted characteristic) |
| DRC | `62-magic-drc/magic-drc.log 83c370e4…` + `reports/` | 0 violations (phys-01 baseline) |
| LVS | `66-netgen-lvs/netgen-lvs.log cdb09254…` + `reports/` | 0 mismatches (phys-01 baseline) |
| antenna | `40/42/46/61-*` check + repair steps | 0 violations after repair (phys-01 baseline; D2: 18 slow-corner max-slew flags within checker tolerance — accepted) |
| IR drop | `56-openroad-irdropreport/{irdrop.rpt,net-VGND.csv,net-VPWR.csv}` | simulated |
| disconnected pins | `48-odb-reportdisconnectedpins/{full_disconnected_pins_table.txt,tt_um_g3_c128_256.def}` + checker | 0 required-pin disconnects |
| wire length | `50-odb-reportwirelength/wire_lengths.csv` | post-route |
| violation checkers | `68..71-checker-{setup,hold,maxslew,maxcap}violations` | 0 setup/hold; max-slew per D2; max-cap 0 |
| required-checks audit | G6.04 output | which checks the official TT flow mandates for release; any missing mandatory check = gate failure, not waiver (G6.01 draft §6.4) |

**Set E — Gate-level verification (classification "simulated"; G6.05 output):** harness
files + hashes, netlist DUT id (Set C netlist hash), cell/SDF ids, 15-case verdict table
(+ traces), STOP/reset/load/run results, SDF support record, equivalence disposition,
unsupported-checks disclosure (per the G6.05 draft spec).

**Set F — Constraint audit (classification "configuration"; G6.01 output):** final
constraint inventory (clock/I/O/corner/crossing/exception), resolved flow-default values
(`resolved.json` pending item closed), exception log (zero-exception baseline + any
added with written justification).

**Set G — Programs (classification "baseline"; frozen at G4.07):** the 15 baseline cases
— per case: image, `program.json`, scenario, `image.meta.json`, reference terminal
(freeze-manifest `baseline_loaded_programs`, full hashes already fixed); shared
image-byte groups (spi-m0/m3, i2c-stretch-ok/timeout, i2c-ack/nack) noted.

**Set H — Toolchain identity (classification "matched tools"; card output "matched
RTL/program/tool/configuration manifest"):** iverilog version (G4 harness: 12.0),
chipsim version (where used), Yosys 0.66 (per netlist header), OpenROAD/magic/netgen/
klayout versions (from the release run step logs), LibreLane image digest (§5), GLS
simulator + version + SDF support level (G6.05). Each tool: exact version string +
provenance (step log path).

## 7. Performance table (card output; REQ-020)

Fields per row: `quantity | value | corner/case | source (report + hash) |
classification ∈ {modeled, simulated, post-route, measured} | limitation`.

Known/expected rows (fill at execution):
- Per-case run performance: 15 rows — segment, kind, done/fault, ticks, tx, rx, reason;
  two source columns: RTL reference (B17 s3, `work-report-b17.md` §3, hashes) and
  gate-level re-measurement (G6.05, Set E); classification **simulated** for both;
  agreement check (exact-match) recorded.
- PPA: utilization **69.2233%** (frozen PPA baseline, D3 — **post-route**), wire length
  (**post-route**, Set D), area (**post-route**, metrics.json), per-corner setup/hold
  slack (**simulated**, Set D; D1 characteristic).
- Protocol speeds (e.g., UART 115200-equivalent 8N1, SPI 16 B, I2C 100/400 kHz):
  **simulated** at the 49.9950005 ns internal clock; explicitly **not** pad/board or
  silicon results (REQ-020; screening I/O delays 5.0/0.0 ns qualified per G6.01 draft §2).
- **Measured: none.** Row states "silicon measurements unavailable until hardware is
  received and tested" (card body) — no measured quantity exists in the release.

## 8. Quantity classification rules (acceptance: "estimated/simulated/post-route/measured distinguished")

| class | definition | examples in this release |
|---|---|---|
| modeled | from the reviewed connected model / contract assumptions, not executed | wire-rev-1 pin map semantics, watchdog/short-wait constants (frozen, recorded not new) |
| simulated | RTL or gate-level simulation, or STA at corner libraries | all per-case tick terminals, per-corner slack, IR drop, GLS verdicts |
| post-route | derived from the post-route netlist/DEF/GDS and flow checkers | utilization, wire length, area, DRC/LVS/antenna status, final netlist/GDS identity |
| estimated | engineering estimate, flagged as such | (none planned; any estimate must be labeled and limited) |
| measured | on silicon or on a physical board | **none — explicitly absent** (hardware not received; Glasgow C3 owner-reserved, no project FPGA access) |

Every row of §7 carries exactly one class; a quantity without a class is a manifest
defect (verification procedure §11).

## 9. Limitations and disclosures (acceptance: "unresolved limitations explicit"; append-only)

Fixed list (from crosswalk §3.5 + readiness audit §4; entries may be appended, never
silently removed; each with evidence link):

1. **D1** B17 slow-corner setup margin +3.112 ns — accepted recorded characteristic
   (0 violations at 3 corners).
2. **D2** max-slew slow corner 18 vs 7 — accepted within checker tolerance.
3. **D3** utilization 69.2233% is the frozen PPA baseline (provisional 40% objective
   retired).
4. **B17 screening scope**: the phys-01 result is a checkpoint, not a release sign-off —
   no pad timing, no gate-level mapped-behavior check (until G6.05 executes), not the
   full mandatory submission evidence set.
5. **Change rule**: any post-freeze hardware/flow change invalidates affected held-out
   evidence (preserve the attempt, re-freeze, new post-freeze case decision; scoped
   waivers only with evidence/risk/expiry + owner approval; never for mandatory checks).
   D07-v2 `ffe5f64` is candidate-only; if a release used it instead of B17, the change
   would be recorded with re-freeze + revalidation (not the case in this skeleton).
6. **G5.05 held-out qualified-negative** (DS18B20/JTAG attempts retained; no qualified
   held-out image) — primary release gap, must be disclosed, not omitted.
7. **TX16 deferral** (image-specific 16-row structural blocker; deferral, not
   impossibility).
8. **G3 owner acceptance + CD-1/CD-2 sign-off not evidenced locally** (owner-only item).
9. **PDK revision string pending** (deck hash-pinned instead).
10. **Pad/board uncharacterized**: screening I/O delays (5.0/0.0 ns) and PDK-driver/6 fF
    assumptions are screening assumptions, not pad/board qualification (REQ-020).
11. **No silicon/FPGA**: silicon measurements unavailable until hardware received;
    Glasgow C3 is owner-reserved (no project FPGA access); bring-up plan is
    documentation only.
12. **G5.07 review** (actual recorded reviewer/disposition per REQ-026) is required
    before actual G6 runs/closures — this skeleton does not satisfy it.

## 10. Provenance and review block (REQ-026)

| field | value / source |
|---|---|
| `freeze_of_record` | `evidence/G4/g407-freeze-20261118/`: freeze-manifest.json, manifest.sha256, freeze-decision-20261119.md (owner "i accept all recommendation"), owner-decision-packet-20261119.md, review-record.md |
| `stage_evidence` | G6.01–G6.05 evidence dirs (Set A–F) with their sha256 manifests; G5.01–G5.05 closure records as upstream verification |
| `reviewer` | **placeholder** — actual recorded reviewer identity + disposition (REQ-026: preferably independent; if unavailable, self-review label + limits; AI must not impersonate a human); filled by the G6.07 review |
| `unresolved_issues` | = §9 list at review time (re-checked against live Notion) |
| `review_date` | pending (G6.07) |

## 11. Verification procedure (how the acceptance is checked)

1. **Hashes match all release artifacts**: `sha256sum -c release-manifest.json.sha256`
   (or per-set `.sha256` sidecars) over every Set A–H entry present in the commit; for
   run outputs, re-verify the recorded hashes against the release run's
   `run-artifacts.json`; any mismatch = manifest FAIL.
2. **Required reports located**: every Set D report path resolves inside the release run
   (or its retained evidence copy) and has a recorded disposition (pass/fail/waived-with-scope); the G6.04 required-checks audit lists the official-flow mandatory set and marks each present/absent.
3. **Quantities distinguished**: every §7 row carries exactly one §8 class; "measured"
   rows must be empty (or explain a received-hardware measurement with evidence).
4. **Limitations explicit**: §9 list is complete vs the crosswalk disclosure list; no
   entry removed since the last version (append-only diff).
5. **One commit**: exactly one release commit is referenced; every referenced evidence
   path exists in it (or is a binding run-artifacts.json reference); no result set from
   another baseline is present; the chicken-and-egg checkpoint entry records the release
   commit SHA.
6. **No report reused after an invalidating change** (REQ-025): any change between the
   report's generation and the manifest's `created` triggers re-validation or exclusion.

## 12. Assumptions

1. The release commit is a local-repository commit on `main` (owner clarification:
   "repo" means this local repository; no remote push is required or made).
2. If G6.02 reuses the phys-01 run unchanged, its artifacts ARE the release artifacts
   (no new run); the manifest then records `release_run = phys-01`. If G6.01/G6.02 change
   constraints, a new run is the release run and all Set C hashes are re-filled from its
   run-artifacts.json (no combination with phys-01 results).
3. The `final/` per-file hashes recomputed read-only 2026-12-03 (Set C) are draft-time
   values for the phys-01 run; they are re-verified, not re-claimed, at fill time.
4. The manifest lives at `evidence/G6/g606-release-manifest-<date>/release-manifest.json`
   (JSON) with a `release-manifest.json.sha256` sidecar in `<hex>  <file>` format; this
   markdown draft is the skeleton, not the manifest of record.
5. The G6.05 gate-level evidence (Set E) is produced per the companion G6.05 draft spec
   (`g605-draft.md` in this directory) under a fresh owner grant.

## 13. Non-claims

- **The release commit does not exist.** No commit was made by this task; no hash of a
  release commit is claimed (placeholders only).
- Draft only: no simulation, no flow run, no checker, no mutation of any frozen or
  existing evidence file (read-only hash recomputations of run outputs only,
  2026-12-03, disclosed above).
- No gate/status change: G6.06 remains Backlog, G6 remains Planned; no review record.
- No publication, no tag creation, no remote push (owner-authorized separately;
  repository stays private; no automatic workflow runs).
- No Notion writes by this task (paired Notion entry is appended by the parent at
  checkpoint time per the owner rule).
