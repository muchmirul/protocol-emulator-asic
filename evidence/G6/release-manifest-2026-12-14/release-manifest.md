# G6.06 Release Manifest — D07-v2 G6 Release Candidate

| field | value |
|---|---|
| `manifest_id` | `release-manifest-g6-2026-12-14` |
| `manifest_version` | `1.1` (bump on any change; append-only history — see revision note at end) |
| `created` | 2026-12-14T12:25:24+00:00 |
| `created_by` | session `01a26d68-7fec-7253-89af-6d6fb471d2b8` documentation worker (G6.06; **not** the owner — no owner identity is claimed anywhere in this manifest) |
| `task` | G6.06 "Assemble signoff reports and release manifest" (card <https://app.notion.com/p/3f8c71b6018381158110db7a3827c246>) |
| `status` | `PREPARED` — DRAFT until G6.07 review; this file is **not committed** (the coordinator commits after review) |
| `structure_source` | draft skeleton `evidence/tracking/g605-g606-prep-draft-2026-12-03/g606-draft.md` (2026-12-03); identity rules `evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md` §3 |

Card acceptance addressed by this manifest: *"Hashes match all release artifacts; required
reports located; estimated/simulated/post-route/measured quantities distinguished;
unresolved limitations explicit."* Card output: *"Matched RTL/program/tool/configuration
manifest, performance table and physical signoff package."*

## 0. Reconciliation — D07-v2 is the G6 release candidate (draft predates this)

The 2026-12-03 draft and crosswalk were written when **B17 / `baseline-hw-v0.1` / `57c21a7`**
was the only physical input set and D07-v2 `ffe5f64` was candidate-only. That has changed by
recorded owner decision:

- **D-20261213-gap2-disposition-A (owner, in-channel 2026-12-13, "ok i approve both"):**
  release target = the **D07-v2 installed image**. B17 negatives (CASE-3 FAIL at the raw core
  assertion; `image-valid=1` in FAULT controls) are dispositioned historical/superseded with
  disclosure. Evidence: `docs/work-log.md` entry `D-20261213-owner-decisions-gap2-g607`;
  gap-2 watchdog handoff `evidence/G5/g504-sensitivity-2026-11-21/gap2-g605-watchdog-handoff-2026-12-09.md`.
- **This manifest's release input set = the frozen D07-v2 sources (7 files, `post_pins_d07v2`
  hashes, §4) + the physical run `phys-d07v2-01` (§5–§6).** Install 2026-12-13
  (`evidence/G6/g6-d07v2-run-20261213/install-receipt-20261213.json`), launch 2026-12-13
  (`evidence/G6/g6-d07v2-launch-20261213/launch-receipt-20261213.json`).
- **B17 (`baseline-hw-v0.1` / `57c21a7cb1eef068f5973191520fc33b270c0293`) remains the frozen
  baseline reference, unchanged** — its freeze (G4.07) and its `phys-01` screening results are
  retained as reference only and are **not combined** with D07-v2 results (crosswalk §3 rule 3).
  The G4.07 freeze of record is referenced, not modified.
- **D07-v2 re-freeze (new baseline tag) is a separate owner action after G6.07 review**
  (recorded in the same owner decision). Until then the D07-v2 set is a frozen *candidate*
  input, hash-pinned by the install receipt, not a new baseline tag.
- Constraint delta D07-v2 vs B17: `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md`
  (3 of 7 RTL files differ: `g303_nibble_host.sv`, `g2_c128.sv`, `g2_record_fetch.sv`; the flow
  constraint file `screening.sdc` is byte-identical to G4.06/B17).

## 1. Release commit block (one-commit rule)

Per crosswalk §3.1 and the draft §1 self-reference rule:

```json
"release_commit": {
  "sha256_of_commit": "<RELEASE_COMMIT_SHA — NOT claimed here; recorded by the
      chicken-and-egg checkpoint entry in docs/work-log.md / Notion after the commit>",
  "parent_sha": "840b596329dbc5280d3b1379eed9a8680b91d661",
  "branch": "main",
  "parent_note": "main tip at manifest assembly time (git rev-parse main,
      2026-12-14T12:25:24+00:00); the coordinator must re-check `git rev-parse main` immediately
      before committing — any commit landing in between changes the parent. RESOLVED (U12): coordinator re-checked immediately before the release commit — git rev-parse main = 840b596329dbc5280d3b1379eed9a8680b91d661 — parent_sha updated to that value.",
  "date": "<ISO-8601 UTC at commit — pending>",
  "message": "G6.06: release candidate manifest + G6 evidence (one-commit release set)",
  "self_reference_pattern": "The commit cannot contain its own hash. The manifest records
      the release commit's parent commit hash + branch + date + message; the commit's own
      full SHA is recorded in the subsequent checkpoint entry (docs/work-log.md / Notion
      receipt) — the established chicken-and-egg patch pattern of this repository. All
      release *content* (files + hashes) is complete inside the release commit itself."
}
```

The release commit **must contain** this manifest (`release-manifest.md` + `fill-report.md`
under `evidence/G6/release-manifest-2026-12-14/`) plus the G6 evidence referenced below that
lives in this repository. Run outputs under
`/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/`
are referenced by binding identifier: run dir + `run-artifacts.json`
(`evidence/G6/g6-d07v2-run-20261213/run-artifacts.json`, generated 2026-12-13T14:06:23Z),
whose hashes were all re-verified read-only for this manifest (§11).

The release commit **must not contain**: results of any other baseline combined with these
(no B17 `phys-01` result merging — REQ-025); unreviewed reports; private/credential material.
It is not a tag, not a freeze, not an acceptance, not a gate closure (G6.07 is the review),
not a publication (G7.06, owner-authorized).

Repo commit at physical-run launch (run card §3 requirement): qwen repo tip
`f7d0413a4b673276d5421fbd4785b9e08bf18f80` (from `launch-receipt-20261213.json`).

## 2. Baseline / release-candidate identity

### 2.1 Frozen baseline reference (unchanged)

| field | value | source |
|---|---|---|
| `baseline_tag` | `baseline-hw-v0.1` | `evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md` (owner "i accept all recommendation") |
| `baseline_commit` | `57c21a7cb1eef068f5973191520fc33b270c0293` | crosswalk §1 (140/140 hashes verified at freeze) |
| `baseline_status` | FROZEN; reference only; append-only evidence; **not** the release input set (§0) | freeze decision + owner D-20261213 |

### 2.2 Release-candidate RTL — D07-v2 frozen sources (hash-verified 2026-12-14)

Source of truth: `/home/dev/protocol-emulator-asic-qwen/candidates/d07-v2/src` (7 files);
every hash below recomputed read-only for this manifest and matched against
`post_pins_d07v2` in `install-receipt-20261213.json` — **7/7 MATCH**. The installed image
`/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/src` also re-verified
7/7 identical.

| file | sha256 (full, verified) | vs B17 frozen |
|---|---|---|
| `tt_um_g3_c128_256.v` | `d205a9e07bcdcb10cbcb5b8ca8a1858bf57e0c98105be934d1c06a2e6b26a751` | identical |
| `g303_nibble_host.sv` | `89adb9de0a4b06205a419a6d18447e4efdb6a177172aeb5e2734e851bc2335cf` | DIFFERS (LEN + clock fixes) |
| `g2_c128.sv` | `c36a5bef01152c15c50bd116f77ddfa8391d310d7489f4782758a610006d7d79` | DIFFERS (framed_stop paths) |
| `g2_record_fetch.sv` | `b06f115ea22895b3866c1ac9104e7158f7fcb5a288d924b05df04a94c5512cc7` | DIFFERS (invalidate/revoke) |
| `g2_ac_scalar_decode.sv` | `a7c3c95166c83d1dea9d067e2cadf1fdf7cc4369b8b5f895196ae9c62394b7e4` | identical |
| `g2_ac_serial_payload.sv` | `647f631c7a39e278e787f81fd95ab49093946767b72924be250293c6135acf84` | identical |
| `g2_ac_pins.sv` | `00c2aee19a1d8e23af1893825e36dc217cda977d7ff1d99c5d750587029d19f4` | identical |

Diff characterization: `evidence/tracking/g601-d07v2-constraint-delta-2026-12-12/delta.md`.

Contracts (frozen at G4.07, carried unchanged): `docs/interfaces.md` `fce995ad…` (G1.03 wire
rev 1); `docs/operation-config-contract-v1.0-draft.md` `501a9b6e…` (v1.0); assembler reference
`examples/g2-connected-model/candidate-c/ASSEMBLER.md` `e5caf894…` + `assemble.py` `2a4aa29d…`
(full hashes: `evidence/G4/g407-freeze-20261118/freeze-manifest.json`).

## 3. Flow / tool / configuration identity (hash-verified 2026-12-14)

| field | value | verification |
|---|---|---|
| flow | LibreLane `3.1.0.dev3` | run card §2; launch receipt |
| image | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` | launch receipt + run card (image presence verified on host 2026-12-12) |
| PDK | `ihp-sg13cmos5l`, root `/home/dev/opt/asic-tools/pdk`; **revision string PENDING — deck hash-pinned instead** | freeze manifest pending item (§9.10) |
| tile / die | 8x4; `0 0 1724.16 710.64` um | freeze manifest; resolved.json |
| clock | `clk` period **49.9950005 ns** (20,002,000 Hz), uncertainty 0.5 ns, transition 0.15 ns | hash-verified via `resolved.json` `CLOCK_PERIOD = 49.9950005` in the run |
| corners | `nom_fast_1p32V_m40C`, `nom_typ_1p20V_25C`, `nom_slow_1p08V_125C` | run STA dirs + SDF dirs |
| `config.json` | `75cee057a2d21d685098463d1f8b252b6b48b940f9b719ab372d5228795ebd2d` | full sha256 re-verified vs freeze manifest AND installed image — MATCH |
| `user_config.json` | `e59b3e2a16766d8be7e9a7086722a4985bb858de1554d6d8d61aeaec09bb0fca` | full sha256 re-verified — MATCH |
| `info.yaml` | `b836b13ee19c215d24ba6da8fc4e95096da4052d58a59a2b89a02c4b902869fc` | full sha256 re-verified — MATCH |
| constraints | `constraints/screening.sdc` `78ac1cd6570f25a6a90a6d97252b3c4a06675e87a93baecbc56ac7778d0e0dae` (byte-identical to G4.06/B17; G6.01 delta = 0 constraint-file change, §0) | full sha256 re-verified — MATCH |
| `tt/` deck | 21 files, byte-identical to G4.07 freeze inventory | **21/21 full sha256 re-verified against freeze manifest — MATCH** |
| launch | owner wrapper `run-tool.sh` → `python -m librelane --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l --run-tag phys-d07v2-01 --overwrite <abs>/config.json <abs>/user_config.json`, `OPENROAD_THREADS=8` | launch receipt `launch-receipt-20261213.json` |
| release run | **`phys-d07v2-01`** (`run_completed: true`, 72/72 steps, `error.log` 0 bytes — collection receipt `collection-receipt-20261213.json`) | §5 |

Toolchain versions (verified from the run's own step logs):

| tool | version | provenance |
|---|---|---|
| Yosys | `0.66 (git sha1 86f2ddebce7e98ce7cacc27e8a5c14cb53b51b51, clang++ 21.1.8)` | `06-yosys-synthesis/yosys-synthesis.log` banner — verified |
| Magic | `8.3 revision 674` | `62-magic-drc/magic-drc.log` — verified |
| Netgen | `1.5.320` | `66-netgen-lvs/netgen-lvs.log` — verified |
| Icarus Verilog | `12.0 (stable)` (compile check; GLS simulator) | install receipt `compile_tool`; GLS report §2 |
| OpenROAD / KLayout | version banners not present at step-log heads; identity = pinned LibreLane image digest above | **partially verified — see fill-report** |
| GLS simulator | iverilog v12.0, **no SDF back-annotation support** (disclosure §9.2) | GLS report §2 |

## 4. (Set mapping) Program / workload identity

Baseline programs (15 cases) were frozen at G4.07 for B17
(`freeze-manifest.json` `sets.baseline_loaded_programs`). For the D07-v2 candidate the
workload evidence of record is: Step 0 corpus (34 scenarios at corpus-native 50 ns;
33/34 PASS + 1 disclosed deviation, §9.1) and the 6-case independent acceptance tb
(chipsim track + GLS RTL control, §9.4). No new frozen program set was created for
D07-v2; re-freeze of a program set is an owner action with the re-freeze (§0).

## 5. Physical signoff package — run `phys-d07v2-01`

Binding identifier: run dir
`/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/`
+ `evidence/G6/g6-d07v2-run-20261213/run-artifacts.json` (generated 2026-12-13T14:06:23Z).
**All 15 pinned artifacts were hash- and size-verified read-only on 2026-12-14 against the
actual run files — 15/15 MATCH.** Collected copies under
`evidence/G6/g6-d07v2-run-20261213/reports/` were spot-verified identical to the run-dir
originals (metrics.json/csv, magic-drc.log, netgen-lvs.log, manufacturability.rpt, error.log).

| artifact (run-relative path) | sha256 | size (bytes) | class |
|---|---|---|---|
| `final/nl/tt_um_g3_c128_256.nl.v` (mapped netlist of record) | `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` | 7,741,254 | post-route |
| `final/def/tt_um_g3_c128_256.def` | `a2a5a560c15373500b3718ad07a734df91f7bc1a4e1a774b492bc75739e91a7b` | 49,026,206 | post-route |
| `final/odb/tt_um_g3_c128_256.odb` | `9b8e488f24640efc5dac0fa8440c4b2dd91075b186fe8d7e648bedb7a0b3efbd` | 73,871,388 | post-route |
| `final/sdf/nom_fast_1p32V_m40C/tt_um_g3_c128_256__nom_fast_1p32V_m40C.sdf` | `805f46190aa68ea5d215b4dfa2517dfbdcc3852687e502f0d8acab0c13e2407b` | 26,735,866 | post-route |
| `final/sdf/nom_typ_1p20V_25C/tt_um_g3_c128_256__nom_typ_1p20V_25C.sdf` | `f9d3d2b3ee0497cbb80bed4b0d758b3ec9111172e97e1f48ce391f50512a028d` | 26,735,864 | post-route |
| `final/sdf/nom_slow_1p08V_125C/tt_um_g3_c128_256__nom_slow_1p08V_125C.sdf` | `afb54b906915d5cdad70693f46bd9c0ba078ed05c8ea7d3c2e6d751f1aeb3606` | 26,735,866 | post-route |
| `final/metrics.json` | `a16ffd872011cb5a906b115bc76337188fdc41ba9610d26e569f7a3b32c11402` | 10,059 | post-route |
| `final/metrics.csv` | `120f48028f005c343418242cf35566d79531100ecdc1ddba567616c3ed98d380` | 8,929 | post-route |
| `62-magic-drc/magic-drc.log` | `4e79fc42e7453763f2b859da40901c9e2269751d803f7ac3b3a716301021f950` | 4,430 | post-route |
| `66-netgen-lvs/netgen-lvs.log` | `5bd1e4252f09188f23ebeb9a1580419ed0e5275d5ab011ceceecf4560e17d7b0` | 54,781 | post-route |
| `72-misc-reportmanufacturability/manufacturability.rpt` | `038bd8e28c459644f9838180d7a82ccd04cac768605e2348af10b43fa259cf29` | 58 | post-route |
| `44-openroad-detailedrouting/tt_um_g3_c128_256.def` | `a2855bcbd287dead272b716410dc1018073e25423e82a40482101ce39c5e9d1d` | 44,545,453 | post-route |
| `44-openroad-detailedrouting/tt_um_g3_c128_256.nl.v` | `02845ea9dc574133ff59ff8496203602758846db31feadf95211bbdbd5cabb79` | 5,712,773 | post-route |
| `44-openroad-detailedrouting/tt_um_g3_c128_256.odb` | `5bb87970015550e16795d5ff29511e3282ca8b75bfd7370a149df26ecfc6d44e` | 62,283,421 | post-route |
| `error.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 (empty) | post-route |

Additional `final/` outputs present but NOT pinned by `run-artifacts.json` (paths recorded,
hashes not pinned — closing note in §11): `final/gds/tt_um_g3_c128_256.gds` (40,411,592 B),
`final/lef/tt_um_g3_c128_256.lef` (19,739 B), `final/sdc/tt_um_g3_c128_256.sdc` (12,317 B),
`final/vh/tt_um_g3_c128_256.vh` (275 B), `final/mag/`, `final/spef/`, `final/spice/`,
`final/lib/` (3 corners), `final/pnl/`, `final/render/tt_um_g3_c128_256.png`.

### 5.1 Physical checks — actual report contents (read 2026-12-14, not summaries)

| check | result | verified from |
|---|---|---|
| flow completion | 72/72 steps, `error.log` 0 bytes | collection receipt |
| DRC (magic, full) | **0 errors** ("No errors found. COUNT: 0"; `magic__drc_error__count = 0`) | `62-magic-drc/magic-drc.log` tail + metrics.json |
| LVS (netgen) | **"Circuits match uniquely."** (54,277 devices / 54,185 nets both sides; `design__lvs_unmatched_pin__count = 0`) | `66-netgen-lvs/netgen-lvs.log` tail + metrics.json |
| manufacturability | Antenna Passed ✅, LVS Passed ✅, DRC Passed ✅ | `72-misc-reportmanufacturability/manufacturability.rpt` (read verbatim) |
| antenna | post-repair checks clean at flow level; 1 recorded flow warning ORD-0039 (1 input pin without antenna-gate information; `flow__warnings__count = 1`) | `46-openroad-checkantennas-1`, `61-odb-checkdesignantennaproperties` step outputs + metrics.json |
| disconnected pins | `design__critical_disconnected_pin__count = 0` | `49-checker-disconnectedpins` state + metrics.json |
| illegal overlap | 0 | `65-checker-illegaloverlap` state |
| setup/hold/maxslew/maxcap violations | **0 at all 3 corners** (summary table below) | `55-openroad-stapostpnr/summary.rpt` + metrics.json |
| lint | 0 lint errors; 0 inferred latches | metrics.json |
| power grid | 0 violations; worst IR drop 9.731e-05 V (VGND), 7.76e-05 V (VPWR) | metrics.json, `56-openroad-irdropreport` |

### 5.2 Post-route STA summary (from `55-openroad-stapostpnr/summary.rpt`, read verbatim)

| corner | setup worst slack (ns) | hold worst slack (ns) | setup/hold TNS | violations | max cap | max slew |
|---|---|---|---|---|---|---|
| Overall | **4.3313** | 0.1057 | 0.0000 | 0 | 0 | 0 |
| `nom_fast_1p32V_m40C` | 28.4020 | 0.1057 | 0 | 0 | 0 | 0 |
| `nom_slow_1p08V_125C` | **4.3313** | 0.9663 | 0 | 0 | 0 | 0 |
| `nom_typ_1p20V_25C` | 19.9879 | 0.4131 | 0 | 0 | 0 | 0 |

Worst-case slack = **4.331 ns setup at the slow corner** (matches the work-log figure
4.3313; verified from the actual report, not the summary). Per-stage STA reports retained
under `evidence/G6/g6-d07v2-run-20261213/reports/sta/` (stages 12/31/36/38/43).

### 5.3 Precheck status

An **official Tiny-Tapeout precheck was run on 2026-12-14** on the D07-v2 final GDS
(evidence: `evidence/G6/g606-precheck-d07v2-2026-12-14/`, report `precheck-report.md`;
tool: Tiny Tapeout `precheck.py` from the pinned chipsim support tree + KLayout in the
pinned LibreLane image, same invocation chipsim itself uses).

- **Attempt 1 — FAIL (blocked before any check).** The project `info.yaml`
  (`b836b13e...`, the frozen hash-pinned flow file) is not strict YAML (unquoted `": "` in
  `title`/`description`); the official precheck crashes in `yaml.safe_load` and produces no
  results. This is a real REQ-001 submission-readiness defect — logged as unresolved issue
  **U9**. Evidence: `attempt1/` (log traceback, notes).
- **Attempt 2 — PASS, all 10 checks, exit 0.** Same final GDS/LEF/netlist with only the two
  inert text values of `info.yaml` quoted (minimal-fix copy; frozen original untouched).
  Full SG13CMOS5L KLayout DRC: **0 violations** (KLayout summary verbatim: `0 total error(s) among 0 error type(s), 33 checks`; 4979 s); pin/boundary/layer/
  cell-name/zero-area/KLayout checks and yowasp-yosys Verilog syntax check all PASS.
  Evidence: `attempt2/tt/precheck/reports/results.xml` + `results.md`.
- **U9 context:** attempt 2 is a diagnostic of what a submission would do after adopting
  the fixed `info.yaml`. Adopting that fix changes a hash-pinned flow file — a flow change
  requiring owner/coordinator approval; it is **not** adopted here. The frozen original and
  the read-only physical run tree were not modified.
- The earlier version of this section called the in-run `Checker.*`/`manufacturability.rpt`
  set "equivalent" to a precheck; that framing was incorrect (no official precheck artifact
  existed) and is superseded by this section. The in-run Checker set still PASSes (§5.1).

## 6. Performance table (REQ-020 — every row carries exactly one class)

Classification rules per draft §8: modeled / simulated / post-route / estimated / measured.
**Measured: none — no row may be classified measured (hardware not received).**

| quantity | value | corner/scope | source | class | limitation |
|---|---|---|---|---|---|
| cell area (stdcell instances) | 830,208 um² (54,273 stdcell of 106,883 total instances incl. fill/tie/decap) | D07-v2 final | metrics.json (hash §5) | post-route | — |
| macro area | **0** (no macros; no pad cells) | D07-v2 final | metrics.json | post-route | — |
| sequential cells | 5,613 x `sg13cmos5l_dfrbpq_1` (274,974 um²) | D07-v2 final | netgen-lvs.log + metrics.json | post-route | — |
| fill cell area | 377,965 um² | D07-v2 final | metrics.json | post-route | — |
| die area | 1,225,260 um² (core/instance area 1,208,170 um²) | D07-v2 final | metrics.json | post-route | — |
| utilization | **68.716%** (B17 reference 69.2233%) | D07-v2 final | metrics.json | post-route | — |
| routed wire length | 1,949,438 um (route); 2,696,716 um (global route estimate) | D07-v2 final | metrics.json | post-route | — |
| total power | 8.30 mW (internal 6.90 mW, switching 1.37 mW, leakage 0.031 mW) | D07-v2 final, STA | metrics.json | simulated | corner-library based |
| clock period | 49.9950005 ns (20,002,000 Hz) ± 0.5 ns uncertainty | constraint | resolved.json | modeled (constraint) | internal clock only |
| setup slack | 28.4020 / 19.9879 / **4.3313** ns (fast/typ/slow) | 3 corners | `55-openroad-stapostpnr/summary.rpt` | simulated | internal timing; not pad/board |
| hold slack | 0.1057 / 0.4131 / 0.9663 ns (fast/typ/slow) | 3 corners | same | simulated | — |
| IR drop worst | 9.731e-05 V (VGND) | typ corner | metrics.json / `56-openroad-irdropreport` | simulated | — |
| Step 0 corpus (RTL) | 33/34 PASS + 0 unattributed deltas + 1 disclosed deviation (s7 ALERT) | 50 ns corpus-native | work-log `D-20261214-step0-s7-accept-disclose` (commits `06e4f67`, `d99899f`) | simulated | §9.1 |
| GLS acceptance tb (RTL control) | 6/6 PASS | 50 ns, D07-v2 RTL | GLS report §4, `rtl_control/rtl_accept-run.log` | simulated | — |
| GLS gate-level | T1 FAIL (X on RUNNING/ALERT); T2–T6 NOT RUN; no SDF verdict | 50 ns, functional zero-delay | GLS verdicts.json + decision record | simulated | §9.2–9.4 |
| protocol speeds (UART 8N1-equivalent, SPI 16 B, I2C 100/400 kHz) | functional at internal clock | simulated scope | Step 0 / acceptance tb | simulated | **explicitly not pad/board or silicon results**; screening I/O delays 5.0/0.0 ns are screening assumptions (§9.11); **CMOS5L pad data unavailable — explicit limitation** |
| **measured** | **NONE — silicon measurements unavailable until hardware is received and tested** | — | card body | measured | explicit limitation (§9.12) |

No "estimated" rows exist; any future estimate must be labeled and limited.

## 7. Change control (REQ-025)

- **Hashes resolved:** every release artifact is listed with a full sha256 (§2, §3, §5);
  all cited hashes were recomputed read-only on 2026-12-14 (verification tally in
  `fill-report.md`). No placeholder hashes remain except the release-commit SHA itself
  (chicken-and-egg pattern, §1).
- **Change record for this release:** the release input set changed from B17 to D07-v2 by
  owner decision D-20261213-gap2-disposition-A (2026-12-13). Affected requirements/tests/
  gates: G6.02 (physical run — rerun as `phys-d07v2-01`, complete), G6.03 (3-corner STA —
  rerun, PASS §5.2), G6.04 (physical checks + precheck-equivalents — rerun, PASS §5.1),
  G6.05 (GLS — executed on the D07-v2 netlist, closed with disclosed limitations, §9.2–9.4).
  B17 `phys-01` results are preserved but **not reused** as D07-v2 evidence (result sets
  not combined, crosswalk §3.3).
- **No report reused after an invalidating change:** no B17 screening report is cited as
  D07-v2 signoff anywhere in this manifest.
- **Change rule (standing):** any post-freeze hardware/flow change invalidates affected
  held-out evidence: preserve the attempt, re-freeze, obtain a new post-freeze case
  decision; scoped waivers need evidence/risk/expiry + owner approval and cannot replace
  mandatory checks. A D07-v2 RTL change would invalidate `phys-d07v2-01` evidence and
  require re-run before G7.
- **Re-freeze status:** D07-v2 is NOT a new baseline tag; re-freeze is a separate owner
  action after G6.07 (§0).

## 8. Review disposition (REQ-026) — PENDING-G6.07

| field | value |
|---|---|
| `reviewer` | **PENDING** — to be filled by the G6.07 human release review |
| `disposition` | **PENDING-G6.07** |
| `review_date` | pending |
| `unresolved_issues` | = §9 list at review time (re-check against live Notion) |
| reviewer-identity / self-review limitation | This manifest was assembled by an **AI documentation worker** (session `01a26d68…`, G6.06). It is a preparation, not a review. G6.07 must record an actual human reviewer identity and disposition; if no independent reviewer is available, the self-review label and its limits must be recorded explicitly (REQ-026). AI must not be recorded as, or impersonate, a human reviewer. |

## 9. Disclosures and limitations (append-only; never silently removed)

Carried from crosswalk §3.5 + draft §9, updated to the D07-v2 release set:

1. **s7 ALERT disclosed deviation (Step 0).** The single genuine D07-v2-vs-B17 difference:
   post-stop ALERT pin `uo_out[7]` (D07-v2=0 vs B17=1) fails at both clock bases.
   Disposition `D-20261214-step0-s7-accept-disclose` (coordinator, delegated authority;
   owner may override): disclosed, attributed, **non-functional** deviation — D07-v2 clears/
   revokes the core fault between run-end and the post-stop sample (intentional
   session-control rework: direct `wire_stop`, `framed_stop`, `revoke_execution`,
   `invalidate_session`); core timeout policy correct (fault 0x11 @ tick 100000; all WAITEND
   terminals match B17). Step 0 = 33/34 PASS + 0 unattributed deltas at corpus-native 50 ns.
   Evidence: work-log entries `G6-20261214-step0-s7-mechanism-refined` (commit `06e4f67`)
   and `step0-s7-disposition + Step 0 closure` (commit `d99899f`).
2. **GLS evidence class (accepted with disclosure).** G6.05 gate-level simulation is a
   **functional zero-delay GLS** (iverilog v12.0 + IHP sg13cmos5l PDK cell models); the
   toolchain has **no SDF back-annotation support** (verified in-tool), and no SDF-capable
   simulator exists on this machine. **No SDF-annotated verdict is claimed anywhere.**
   Timing closure basis = 3-corner STA (G6.03 PASS, worst slow 4.331 ns). Decision:
   `D-20261214-g605-gls-evidence-class` — evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md.
3. **GLS X-finding (accepted + disclosed; no RTL change).** 129 core datapath FF bits are
   un-reset by design (record_data 104, arg 20, alt_row 4, data_unit.running 1); X at t=0
   in gate-level sim; RTL `if(X)` fall-through masks them (RTL control 6/6 PASS). Gate-level
   T1 `reset_idle_contract` FAIL per the plan's X-escape contract; T2–T6 + SDF subset NOT
   RUN. Attempt1 FAIL preserved as evidence. Decision: `D-20261214-g605-x-finding-disposition`.
4. **Board bring-up note (silicon-facing, carried into G7 submission docs).** For
   approximately the first **1–2 us after reset release**, and until the first host
   configuration overwrites the datapath, `uo_out[6:7]` (ALERT/RUNNING) and `uio_oe`/`uio_out`
   may be driven to undefined (random) values; the host must keep bidirectional pins
   tri-state and ignore status outputs during that window. No functional impact on
   post-configuration operation is claimed or implied beyond existing evidence.
5. **GLS harness deviations (disclosed; stock inputs untouched).** Functional cell-model
   variant `sg13cmos5l_stdcell_func.v` (16 cells; specify-only `delayed_*` wires
   direct-connected; FF unit test PASS; netlist specify delays all (0.0,0.0)); one tb edit
   (X-escape monitor instantiation, `tb_gls.diff`). Evidence:
   `runs/gls-d07v2-20261214/attempt1/` (report.md, verdicts.json, harness/, out/).
6. **Chipsim optional track (NOT official evidence; clearly separated).** Bootstrap +
   independent acceptance tests: chipsim job `7f0a4d5a-d1de-46d2-82ea-5611868f554f`
   (target simulation) completed, rtl:tests pass 6/6. Release job
   `e4d40d31-e592-4a0c-a0f9-ce516548ad1a` (target release, LibreLane **3.1.0.dev4**
   image b4f7c1e0…) **FAILED at physical**: OpenROAD `ResizerTimingPostCTS` →
   `[DPL-0036] Detailed placement failed` (warnings: generic fallback SDC —
   PNR_SDC_FILE/SIGNOFF_SDC_FILE undefined; target density 0.60 "too low for available free
   area"; clk fanout 5613). Disposition `D-20261214-chipsim-physical-stop` = RECORD-AND-STOP
   (no retry; not authorized). Failure preserved in the job workspace. **The official G6
   physical evidence (`phys-d07v2-01`, LibreLane 3.1.0.dev3 pinned image) remains the
   submission basis**; the chipsim track was an optional redundant independence track.
   Evidence: work-log entries (2026-12-14) + decision record §chipsim-physical-stop.
7. **STOP macro-boundary setup overrun (carried, not a run failure).** 28/42 paths; worst
   36.19862 ns vs 10 ns offered — host-macro-boundary modeling issue from G5.03. Flow STA
   covers internal timing, **not pad/board qualification** (run card §4.6; work-log
   `G6-20261213-g603-g604-evaluation` §6).
8. **G5.05 held-out qualified-negative (primary release gap, carried).** DS18B20/JTAG
   attempts retained; **no qualified held-out image exists** (crosswalk §2). Must be
   disclosed at G7, not omitted.
9. **TX16 deferral (carried).** 16-row image not executable within budget; deferral is
   image-specific, not an impossibility proof (crosswalk §2).
10. **PDK revision string pending (carried).** PDK `ihp-sg13cmos5l` deck is hash-pinned
    instead (21/21 files re-verified against the G4.07 freeze inventory for this manifest).
11. **Pad/board uncharacterized (REQ-020).** Screening I/O delays (5.0/0.0 ns) and PDK-
    driver/6 fF assumptions are screening assumptions, not pad/board qualification.
    **CMOS5L pad data unavailable — explicit limitation.** All protocol-speed rows are
    simulated at the internal clock only.
12. **No silicon / no FPGA.** Silicon measurements unavailable until hardware is received
    and tested; Glasgow C3 is owner-reserved (no project FPGA access); bring-up plan is
    documentation only.
13. **G3 owner acceptance + CD-1/CD-2 sign-off not evidenced locally** (owner-only item;
    carried from crosswalk §2).
14. **B17 screening scope (reference-only).** The B17 `phys-01` result was a checkpoint,
    not a release sign-off (no pad timing, no gate-level mapped behavior, not the full
    mandatory submission evidence set) — and is now reference-only (§0).
15. **One recorded flow warning in `phys-d07v2-01`:** ORD-0039 (1 input pin without
    antenna-gate information; `flow__warnings__count = 1`). No check failed; disclosed for
    completeness.
16. **Tool-version capture gap:** OpenROAD and KLayout version banners were not found at
    step-log heads; their identity is bound to the pinned LibreLane image digest (§3).
    Yosys/Magic/Netgen/iverilog versions verified from logs (§3).

## 10. Verification procedure (how the card acceptance is checked)

1. **Hashes match all release artifacts:** every §2/§3/§5 entry was recomputed read-only
   on 2026-12-14 (tally in `fill-report.md`): 7/7 release-candidate sources vs
   `post_pins_d07v2`; 15/15 run artifacts vs `run-artifacts.json`; 5/5 flow files vs the
   G4.07 freeze manifest; 21/21 `tt/` deck files vs the freeze inventory; 7/7 installed
   image sources vs `post_pins_d07v2`. Any mismatch would be a manifest FAIL — **none found**.
2. **Required reports located:** every §5.1 report resolves in the run dir and/or the
   collected copies under `evidence/G6/g6-d07v2-run-20261213/reports/`; contents were read
   from the actual files (not summaries) for DRC/LVS/antenna/STA/checkers.
3. **Quantities distinguished:** every §6 row carries exactly one class; the measured set
   is empty and states why.
4. **Limitations explicit:** §9 is complete vs the crosswalk disclosure list plus the
   2026-12-13/14 decisions; append-only.
5. **One commit:** §1 references exactly one release commit (parent + chicken-and-egg
   pattern); every referenced in-repo path exists; run outputs are bound by
   run-dir + `run-artifacts.json`.
6. **No report reused after an invalidating change:** §7.

## 11. Non-claims and open items

- **This file is PREPARED, not committed and not active.** No commit, no tag, no gate or
  status change, no publication, no push. G6.06 remains pending coordinator commit +
  G6.07 review.
- The draft's assumption §12.4 proposed a JSON manifest + `.sha256` sidecar at
  `evidence/G6/g606-release-manifest-<date>/`; the coordinator's task for this run
  specified markdown deliverables under `evidence/G6/release-manifest-2026-12-14/` only.
  Whether a JSON/sidecar companion is also required is a coordinator/owner decision.
- Unpinned `final/` outputs (§5 list) and per-step log trees are not hash-pinned by
  `run-artifacts.json`; they are bound by the run dir. Extending `run-artifacts.json` or
  adding sidecar hashes is a coordinator decision (G4.07 pending-inventory closure was
  scoped to the pinned set).
- **U9 — submission `info.yaml` is not strict YAML.** The official Tiny-Tapeout precheck
  (run 2026-12-14, §5.3) crashes on the frozen `info.yaml` (`b836b13e...`) before any
  check; attempt 2 with a minimally-quoted copy passed all 10 checks (0 DRC violations).
  Adopting the fixed `info.yaml` for an actual REQ-001 submission changes a hash-pinned
  flow file — an owner-delegated approval point. Not adopted in this manifest.
- No Notion writes by this task (paired entry is the coordinator's per the owner rule).


## Revision history

- **1.0** — 2026-12-14T12:25:24+00:00, initial assembly (see fill-report.md).
- **1.1** — 2026-12-14 (~14:15 UTC), G6.06 precheck finalize: §5.3 rewritten to record the
  official Tiny-Tapeout precheck run (attempt 1 FAIL/U9 info.yaml YAML-load defect;
  attempt 2 PASS all 10 checks, 0 DRC violations; "equivalent Checker.*" framing removed as
  incorrect); U9 added to open items (§11). Evidence:
  `evidence/G6/g606-precheck-d07v2-2026-12-14/`. No other section changed.
- **1.1-correction** — 2026-12-14 (~14:35 UTC, append-only): §5.3 "332 rule categories"
  was not supported by any retained evidence (searched the precheck log and the PDK DRC
  deck — no such count). Superseded claim replaced with the log-backed KLayout DRC summary
  verbatim (`0 total error(s) among 0 error type(s), 33 checks` — attempt2/precheck.log).
  No other change.
