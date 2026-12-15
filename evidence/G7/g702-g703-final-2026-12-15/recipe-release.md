# G7.03 — clean-checkout reproduction recipe + release procedure (FINAL-STATE UPDATE, 2026-12-15)

**Scope: DRAFT ONLY — drafts-for-review.** Update to the 2026-12-03 draft
(`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/g703-draft.md`).
The draft's structure carries (ordered steps with expected results, honest
limitations); stale facts are refreshed to the 2026-12-15 final state. The
`<RELEASE_COMMIT>` placeholder is now resolvable FOR THE LOCAL ARTIFACT
LINEAGE (§1), but the PUBLIC release commit still does not exist — publication
steps remain owner-gated placeholders (§6). Nothing in this recipe was
executed by this update beyond the read-only verifications cited with their
evidence paths. No commit, push, publication, or submission.

Design of record: `tt_um_g3_c128_256` (D07-v2) — Jane Street Protocol
Emulator ASIC Challenge via Tiny Tapeout; shuttle ttihp27a (March 2027);
IHP 130 nm CMOS5L; 8x4 tiles (die `0 0 1724.16 710.64 um` = official tile
boundary exactly); deadline 2027-01-18 11:59 pm AoE (live-checked 2026-12-15;
work-log entry for commit `40769b83`).

## 1. Identity inputs (fixed before any step; refreshed 2026-12-15)

### 1.1 Local repository lineage (the artifact authority)

| commit | role |
|---|---|
| `f70f42e575cf814060fbe9b96b69e26fc8f6d9a7` | G6.06 release commit (manifest v1.2; parent `840b596329dbc5280d3b1379eed9a8680b91d661`) |
| `927c47a6778dff1f972e103c8fa524f5d3b693d1` | manifest v1.3 fix package (precheck reports force-tracked; sidecar/external split; U9/U11 resolved) |
| `6d9054857f74aef916332063d6f989a1eb3f6b55` | v1.3 clean-checkout validation checkpoint (320/320 OK from 927c47a6) |
| `bd018eb096a98df8631bf8579422b3c431245fc5` | manifest v1.4 re-review documentation corrections — **the validated release-tree commit** |
| `e0bcd62cae4625759bea77bcdf4a4db7d791cdb8` | v1.4 validation checkpoint (320/320 OK from bd018eb0 alone; output preserved) |
| `40769b8345187ab988027e272868fa1c07d460d3` | work-log: direct live recheck of the competition pages |
| `56ebc896686674efaa231ef34c3a231e84b80044` | work-log: G7 documentation production started |
| `b322b3a1020648fdde2138e0e22c3a3cb4566808` | owner-side consolidated ask preserved |
| `8d9d5a7a5fc9d4f151eb3967b908a73a94f057a8` | G7.04 board bring-up plan committed |
| `d227cd0ede0acf3f99d7c27e1b2ca789f6b8ddee` | G7.01 release documentation set committed (5 docs + combined manifest) |
| `69949b8ab121bb082d4069c76b5d4eb24399d9bf` | owner ask delivered; v1.4 sidecar re-verified 320/320 at d227cd0e |
| `c9d4799f8acbaaa4c06a2fa37ac4aedf3535787c` | advisor 4-item disposition recorded (tip at this recipe's scan time; the tip advances as work lands) |

### 1.2 Release identity of record

| item | value | source |
|---|---|---|
| manifest of record | `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` v1.4 (sha256 `18904c0e1ab0a62e031ccaa6ef485f0abed40f0a2a9f26d7e34966cb6baa5958`) | manifest |
| clean-checkout sidecar | `evidence/G6/g606-release-manifest-2026-12-14/release-manifest-v1.4-clean-checkout.sha256` (320 paths; sha256 `a6188cc5f158da1544a75347d01dd343008914a00f811564c7ee380e9cc8bdf7`) | sidecar |
| frozen baseline | `baseline-hw-v0.1`, B17, local commit `57c21a7cb1eef068f5973191520fc33b270c0293` (behavioral baseline reference; the release RTL is the D07-v2 Set A — Packet A row A1.11) | manifest `baseline_identity` |
| final GDS | `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36` (40,411,592 B) — external artifact, §4.1 | external-artifacts.md §1 |
| mapped netlist | `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` (7,741,254 B) | run-artifacts.json; GLS input-manifest |
| flow | LibreLane 3.1.0.dev3, image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` | manifest `flow_identity` |
| release run | `phys-d07v2-01`: 72/72 steps, error.log 0 bytes, 3 corners 0 violations (worst slow 4.3313 ns), KLayout DRC 0 errors, LVS unique match, manufacturability Passed, antenna clean | `evidence/G6/g6-d07v2-run-20261213/` (collection receipt + run-artifacts.json) |
| official precheck | attempt1 FAIL (U9 finding, preserved); attempt2 PASS 10/10 exit 0 with the adopted quoted info.yaml | `evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md` |
| submission info.yaml | adopted quoted variant `9bf435727314260a1072255a44c894f3fa1e938d823aec9c18c2c801c049f521`; historical pin `b836b13e…` retained | `evidence/tracking/u9-infoyaml-adoption-2026-12-14/provenance.md` |
| `<RELEASE_REPO>` / `<RELEASE_TAG>` / public `<RELEASE_COMMIT>` | **STILL PLACEHOLDERS** — the public release repository/commit does not exist; creation + publication are owner-gated (§6) | advisor recommendation (clean-history separate repo): `c9d4799f` disposition |

## 2. Clean-checkout validation (the procedure, now EXECUTED and recorded)

This is the "artifact versions match manifest" acceptance item. The
procedure was run twice as recorded evidence:

    # from the commit under test (v1.4: bd018eb0…):
    git archive <COMMIT> | tar -x -C <fresh-dir>
    cd <fresh-dir>
    sha256sum -c evidence/G6/g606-release-manifest-2026-12-14/release-manifest-v1.4-clean-checkout.sha256

Recorded results:

| validated commit | result | evidence |
|---|---|---|
| `927c47a6` (v1.3) | 320/320 OK | `evidence/G6/g606-release-manifest-2026-12-14/clean-checkout-validation-v1.3-output.txt` (checkpoint `6d905485`) |
| `bd018eb0` (v1.4) | 320/320 OK, rc=0; GDS paths confirmed absent | `clean-checkout-validation-v1.4-output.txt` (checkpoint `e0bcd62c`) |
| `d227cd0e` (HEAD at the time) | 320/320 OK (subsequent commits touched no sidecar-covered file) | work-log entry for `69949b8a` |

Notes: the sidecar does not cover itself; the two submission-GDS paths are
external (size policy) — their absence from a clean checkout is EXPECTED and
verified; the historical v1.2 working-tree sidecar (273 entries,
`sidecar-check-output.txt`) is a scoped receipt at the f70f42e tree and is
NOT expected to pass against the v1.4 tree (manifest hash changed).

For the PUBLIC package, the same procedure applies to the package's own
MANIFEST.sha256 (Packet A §3 step 5) once it exists.

## 3. Reproduction steps (what an independent party follows)

### Step 0 — environment (record, do not assume)

Clean user account or VM. Record: `git --version`, `docker --version` +
server version, Python version, `iverilog -V` (reference: v12.0), and the
LibreLane identity (pinned image digest). The reference physical run used a
throttled (~0.9–1.0 GHz) 8-logical-CPU host, ~12 h wall (owner-side estimate
from the run record); a faster host reduces wall time and does not change the
checks. The official competition route for flows exceeding the 6-hour GitHub
Actions limit is Tiny Tapeout's custom GDS action (latest ttihp27a release);
the design must still pass precheck (live recheck, work-log `40769b83`).

### Step 1 — checkout + tree verification

    git clone <RELEASE_REPO> repro && cd repro   # OWNER-GATED: repo does not exist yet
    sha256sum -c MANIFEST.sha256                  # package manifest (once it exists)

Interim (local lineage): `git clone` the local repository at `bd018eb0`… or
later, then §2 validation (320/320).

### Step 2 — frozen-input verification

Verify the Set A RTL (7 files, Packet A row A1.11), the 21 tt-deck files,
`config.json` / `user_config.json` / `constraints/screening.sdc` (manifest
Set B) against the sidecar + freeze-manifest hashes. Expected: all match.
(The 2026-12-03 draft's `frozen-inputs.sha256` idea is superseded by the
release-manifest sidecar, which IS the clean-checkout hash inventory.)

### Step 3 — image generation (assembler)

Assembler is stdlib-only Python — **re-verified 2026-12-15** (imports:
argparse, hashlib, json, pathlib, sys; sha256 `2a4aa29d…` matches the
freeze-pinned hash). Self-test is stdlib `unittest` (UPDATE: the 2026-12-03
draft said pytest):

    cd examples/g2-connected-model/candidate-c
    python3 -m unittest test_assemble        # expected: all pass
    python3 assemble.py <case>.json --capacity 256 --output-prefix out/<case>

`assemble.py` writes `<prefix>.bin`, `.hex`, `.rows.hex`, `.lst`,
`.meta.json` and refuses to overwrite existing outputs (fresh dir per case).
For each of the 15 baseline cases (uart-tx, uart-rx, spi-m0…m3,
i2c-w100/w400/r100/r400/repeated-start/stretch-ok/stretch-timeout/ack/nack):

    sha256sum out/<case>.bin out/<case>.meta.json

Expected: regenerated `.bin` sha256 equals the frozen golden image hash and
`.meta.json` equals the frozen `program.json` hash (e.g. uart-tx image
`a86b709c74422c3c041453b736fc5d8f12a6f9ed6f2f6030c5ed8d78ad5041a5`), per
freeze-manifest `sets.baseline_loaded_programs`; shared-image cases compare
against the shared group, not 15 unique binaries. The 45-file program set
re-checked present 2026-12-14 (manifest `artifact_sets.G_programs`).

### Step 4 — run the test harnesses (examples/tests)

Per-WP harnesses are self-contained (relative paths from their own dir):
spec -> generated TB -> `iverilog -g2012` -> `vvp` -> checker ->
`verdict.json`; exit 0 = PASS. Run the per-WP matrices (G4.01–G4.04, G5.01,
G5.04). Expected per case: exit 0, `verdict.json` PASS, terminal fields
equal to the B17 reference (e.g. uart-tx: segment `run_uart_tx`,
terminal_ticks 29113, done=1, fault=0, tx=16, rx=0, reason `01`).

KNOWN GAP (carried, still open): the WP matrix scripts (e.g.
`evidence/G4/g401-uart-2026-11-16/run_matrix.sh` and siblings) `cd` to an
absolute local path; release copies must be made path-relative or the manual
edit recorded. Also exclude the two Notion-linked internal files flagged in
Packet E §3 item 4 when packaging the harness dirs.

### Step 5 — gate-level simulation (honest status; official guidance is a recommendation)

Official competition guidance (live-checked 2026-12-15): "gate-level
simulation is strongly recommended" — a recommendation, not a pass
requirement. Current evidence class (decision D-20261214-g605-gls-evidence-
class): functional zero-delay GLS + 3-corner STA; SDF-annotated GLS is
impossible locally (no SDF-capable simulator; disclosed).

- attempt1 (`evidence/G6/gls-evidence-d07v2-2026-12-14/`, Set E): T1
  `reset_idle_contract` FAIL — X-escape at ~1.55 us; root cause: 129
  genuinely-un-reset datapath FF bits (record_data 104 + core.arg 20 +
  alt_row 4 + data_unit.running 1) — don't-care-until-written posture
  disclosed; RTL control 6/6 PASS. Bulky originals local-only
  (`external-artifacts.md` §2).
- CASE-3 bounded diagnostic (`evidence/tracking/g607-case3-gls-runcard-
  2026-12-14/`): adjudicated D-20261215-case3-verdict-adjudication —
  authorized attempt INCONCLUSIVE/not exercised (first scored run aborted on
  a harness LEN assertion before the collision; grant spent); run6 is
  outside-grant corroborating evidence only (overflow INFERRED from a
  preregistered named-state proxy; no signoff).
- T2–T6: HOLD / NOT RUN.

### Step 6 — install the PDK (physical build prerequisite)

    scripts/install-pdk.sh
    # PDK_ROOT overridable; fetches the IHP Open PDK (Apache-2.0 per the
    # pinned LICENSE file — Packet B row B2.4), blobless, sparse checkout
    # for the sg13cmos5l tech.

Expected: `PDK_ROOT/ihp-sg13cmos5l/libs.tech/librelane/config.tcl` present;
the script prints the revision. The PDK revision string in the release
manifest remains PENDING (the deck is hash-pinned instead — 21/21 files
re-verified vs the G4.07 freeze inventory, manifest `flow_identity.pdk_
revision`). A party without network access to the public IHP-Open-PDK
repository cannot complete step 7 — record that limitation; do not work
around it with a different PDK.

### Step 7 — invoke the physical build (documented inputs)

Launch identity of record (manifest `flow_identity.launch_command`):

    python -m librelane --docker-no-tty --dockerized --manual-pdk       -p ihp-sg13cmos5l --run-tag <repro-tag> --overwrite       <flow-project>/config.json <flow-project>/user_config.json

with the pinned image (digest `d109140b…`) and `OPENROAD_THREADS=8` (the
reference run's setting). Expected (reference `phys-d07v2-01`): 72/72 steps,
error.log empty; manufacturability report Antenna/LVS/DRC pass; 0 setup and
0 hold violations at all 3 corners (nom_fast_1p32V_m40C / nom_typ_1p20V_25C /
nom_slow_1p08V_125C; worst setup slow corner 4.3313 ns per metrics); clock
period 49.995 ns (20,002,000 Hz); die `0 0 1724.16 710.64`; core utilization
68.716%, instance area 1,208,170 um² (~1.21M um²), macros 0
(`evidence/G6/g6-d07v2-run-20261213/reports/metrics.json`). Bit-identical outputs across hosts are NOT promised;
the acceptance check is tool/flow version identity (image digest, PDK
revision, config hashes) plus passing checks, with actual hashes recorded.
Wall time: ~12 h reference (owner-side estimate); for the official route,
use Tiny Tapeout's custom GDS action if the flow exceeds the 6-hour GitHub
Actions limit (§step 0).

### Step 8 — write the clean-checkout reproduction log (the card's output)

`reproduction-log/` containing: environment snapshot (step 0), checkout +
manifest verify output (steps 1–2), per-case assembly hashes (step 3),
per-scenario exit codes + verdict diffs vs the B17 reference (step 4), the
physical run's identity block + artifact hash list + manufacturability
summary (step 7), and a limitations section (anything skipped, e.g. steps 5–7
without PDK; host differences; wall time; the GLS honest status). This log +
any corrected release instructions are the G7.03 deliverables. NOT produced
by this update — the recipe is prepared for execution after the public
package exists.

## 4. External-artifact retrieval (the parts a clean checkout cannot contain)

Per `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md`:

### 4.1 Canonical GDS (the ONE canonical layout)

- Local physical-tree path (NOT in git); retrieval by owner/local storage.
- Verification: `sha256sum tt_um_g3_c128_256.gds` ==
  `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36` and
  size == 40,411,592 bytes. The two precheck `submission/*.gds` byte-copies
  (untracked, size policy) are the same file.

### 4.2 Bulky local-only data (pointers; digests where recorded)

- GLS attempt1 originals (57 files, gitignored): tracked subset Set E
  (`evidence/G6/gls-evidence-d07v2-2026-12-14/`, MANIFEST 29/29) +
  `07-local-only-pointers.md`; full snapshot with hashes in
  `evidence/tracking/g607-case3-gls-runcard-2026-12-14/attempt1-presnapshot.json`.
- CASE-3 diagnostic compiled simulators (~93 MB) + large compile logs: 10
  small run logs + `final-hashes.json` tracked at
  `evidence/tracking/g607-case3-gls-runcard-2026-12-14/logs/`; note
  final-hashes.json is a SELECTIVE record (11 key files), NOT a digest
  inventory of the whole dir (v1.4 correction).
- SDF corners (3): physical tree; identities pinned in run-artifacts.json,
  re-verified 2026-12-15 (Set E `06-netlist-sdf-identities.md`).
- Watchdog rebuildable build dirs: untracked per the repo build-artifact
  policy.

## 5. Dependencies and manual-edit resolution (acceptance item; refreshed)

Known gaps a clean environment will hit, and the fix to carry into the
corrected release instructions:

1. **Project venv.** Create one and install the pinned deps; NOTE the
   `requirements-dev.in` references `-r tt/requirements.txt` while the `tt/`
   submodule is EMPTY/uninitialized in the working tree — initialize the
   submodule first, or install from the lock directly. Record the interpreter
   version. (New vs the 2026-12-03 draft.)
2. **Docker group.** The flow wrapper re-execs via `sg docker` when the user
   is not in the `docker` group; record which path was taken.
3. **`PDK_ROOT`.** Default location; override variable per `install-pdk.sh`.
   Document the value used.
4. **Absolute path in WP matrix scripts.** Still open (step 4): release copies
   must be path-relative or the manual edit recorded.
5. **Assembler output dir.** `assemble.py` refuses to overwrite; run into a
   fresh dir per case (clean-checkout property, not a gap).
6. **Assembler self-test runner.** Use stdlib `unittest`, not pytest
   (UPDATE vs the draft; Packet C §1).
7. **Gate-level test.** The frozen-design GLS harness exists (Set E) but its
   status is the honest one in step 5 (T1 FAIL disclosed; T2–T6 HOLD; SDF
   limitation); a party without an SDF-capable simulator can only reproduce
   the functional zero-delay mode + 3-corner STA. Record as limitation.
8. **Two precheck environments.** The dev lock (yowasp-yosys 0.55…) and the
   precheck venv (yowasp-yosys 0.63…, KLayout 0.30.9 in the pinned image) are
   DIFFERENT toolchains; precheck evidence is bound to the precheck venv
   (Packet C §3 version-drift note).

## 6. Publication steps (OWNER-GATED placeholders — nothing executed)

The following are recorded as placeholders only; no instruction here was
executed, and each requires an explicit owner action:

1. Create the public release repository — STANDING DECISION under the owner
   delegation of human decisions to the advisor (D-20261215-owner-delegation-
   to-advisor, recorded `4cb1a8ff`; the earlier recommendation is at
   `c9d4799f`): a SEPARATE clean-history repository (not the dev repo made
   public, not a branch with private ancestors), used if/when publication is
   authorized; the development repo stays private. Execution of the creation
   remains a gated act — the delegation is NOT a go (see LIMITS below).
2. Assemble the sanitized package in a separate local directory per Packet A
   §3 (allowlist copy, NOTICE production, scrubbed variants per Packet E §3,
   GDS verified against `8bcce75f…dbc36`, MANIFEST + scan).
3. Human release review (REQ-026/027): reviewer named by the owner; review
   of the packet + package; sign-off (Packet A §5). PENDING — release NOT
   approved.
4. Create the release commit/tag in the public repo; record
   `<RELEASE_COMMIT>`/`<RELEASE_TAG>`; re-run the clean-checkout validation
   (§2 procedure) on the package manifest.
5. Official submission (when the final submission form is posted — it is NOT
   yet posted; G7.05 recheck stands): public repo link with RTL + tests +
   passing GDS + precheck from the Tiny Tapeout flow; architecture + ISA
   docs; assembler/toolchain with example programs; verification write-up;
   video OPTIONAL. Deadline 2027-01-18 11:59 pm AoE. The sign-up/interest
   form is for UPDATES ONLY, not entry.
6. Any remote creation, visibility change, push, publication, or hosted
   action: OWNER-GATED. Not done by this recipe. Per the delegation record's
   LIMITS (D-20261215-owner-delegation-to-advisor): "NO push, publication, or
   submission now. The handoff of decision authority is NOT a go for those
   acts." The optional interest signup is SKIPPED (standing decision; it is
   updates-only anyway). The human examination gate remains OPEN — reviewer
   UNASSIGNED; no review performed by the delegation.

## 7. Expected outputs / hashes (reference table; refreshed)

| artifact | reference sha256 | source |
|---|---|---|
| final GDS | `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36` (40,411,592 B) | external-artifacts.md §1 |
| mapped netlist `final/nl/*.nl.v` | `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` (7,741,254 B) | run-artifacts.json |
| `final/metrics.json` | `a16ffd872011cb5a906b115bc76337188fdc41ba9610d26e569f7a3b32c11402` | run-artifacts.json |
| `final/metrics.csv` | `120f48028f005c343418242cf35566d79531100ecdc1ddba567616c3ed98d380` | run-artifacts.json |
| `manufacturability.rpt` | `038bd8e28c459644f9838180d7a82ccd04cac768605e2348af10b43fa259cf29` | run-artifacts.json |
| `netgen-lvs.log` | `5bd1e4252f09188f23ebeb9a1580419ed0e5275d5ab011ceceecf4560e17d7b0` | run-artifacts.json |
| `magic-drc.log` | `4e79fc42e7453763f2b859da40901c9e2269751d803f7ac3b3a716301021f950` | run-artifacts.json |
| `error.log` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0-byte empty-file sha256 |

CORRECTION vs the 2026-12-03 draft §4: that table carried the G4.06
`phys-01` (B17 baseline screening) hashes. The D07-v2 release run is
`phys-d07v2-01`; the hashes above are from
`evidence/G6/g6-d07v2-run-20261213/run-artifacts.json` (generated
2026-12-13T14:06:23Z). Per-case image/program hashes: freeze-manifest
`sets.baseline_loaded_programs`; RTL/flow-input hashes: Packet A rows
A1.11/A1.16 + the clean-checkout sidecar.

## 8. Assumptions

- The public package is assembled from the local repository (artifact
  authority) into a separate clean-history directory (advisor recommendation;
  owner decides). The sanitized public progress channel of the 2026-12-03
  draft is superseded.
- The clean-checkout sidecar is the hash inventory of record for repo-tracked
  release files; `frozen-inputs.sha256` (draft step 2) is superseded by it.
- Physical re-run determinism: tool/flow identity is pinned (image digest,
  PDK revision, config hashes); bit-identical GDS across hosts is not
  asserted.
- The 7 Set A RTL files, config/user_config/constraints are byte-frozen; no
  re-freeze between this recipe and its execution (manifest
  `change_control.standing_change_rule`).
- Wall-time figures (~12 h) are owner-side estimates from the run record,
  labeled as such.

## 9. Non-claims

- This recipe was NOT executed as a reproduction run: no clean checkout was
  performed by this update, no image regenerated, no test executed, no
  physical build invoked. The only executions cited are the recorded
  clean-checkout validations (320/320) with their preserved outputs.
- No publication step was executed; `<RELEASE_REPO>`/`<RELEASE_TAG>`/public
  `<RELEASE_COMMIT>` remain placeholders; no remote created, no visibility
  changed, nothing pushed or submitted.
- No board access, no FPGA/silicon use (no CMOS5L silicon exists; pad
  round-trip ~10 ns and ~66 MHz figures are organizer estimates, labeled as
  such in the board plan).
- No gate/REQ/status change. G6.07 human release review remains PENDING;
  release NOT approved. The 2026-12-03 draft is preserved unchanged as
  history; corrections (phys-d07v2-01 hashes, unittest runner, sidecar
  supersession, submodule gap) are documented here.

## 10. Publication scrub flags (for any future public use of this recipe)

- Notion card/requirement URLs and ids (none in this update's bodies).
- Session/agent ids and `agentmsg_*` ids (decision ids used instead).
- Local absolute paths (none in this update's bodies; external artifacts are
  referenced via `external-artifacts.md` retrieval steps).
- The physical-tree workspace name is referred to as "the local physical-tree
  workspace"; the private repo name appears only inside cited evidence files,
  not in this recipe's bodies.
- Internal gate/REQ labels: this recipe deliberately names the pending human
  review and owner-gated state; it must not be published as-is.
