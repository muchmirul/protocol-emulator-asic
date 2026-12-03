# G7.03 draft — clean-checkout reproducibility recipe (2026-12-03)

**Scope: DRAFT ONLY.** Paper-only reproduction recipe. **Not executed** — no
checkout was performed, no command in this document was run, no hash was
recomputed for this draft (all hashes below are copied read-only from the
cited records). G7.03 remains Backlog; G7 stays Planned. Local working draft
in the local repository (artifact authority); the "publication scrub flags"
section marks what would need scrubbing before any part of it could ever be
public.

**Task card (live-fetched 2026-12-03):** G7.03 — "Reproduce a clean release
checkout"
(https://app.notion.com/p/3f8c71b6-0183-813b-8b69-e5dc-6974-8333), P0 Baseline,
gate-critical YES, Status Backlog, dependency G7.02, requirements REQ-004 —
Programming tools and examples (3f8c71b6018381e3a89dea837c47b97b), REQ-025 —
Configuration and change control (3f8c71b6018381f989fcf9a1df1b1928), and a
third requirement link (3f8c71b601838182a613efd92c749c2b) **unreachable** at
fetch time (Notion validation_error, 2026-12-03). Requirement card text not
re-fetched for this draft. Acceptance: "Generate images, run examples/tests
and invoke physical build from documented inputs; artifact versions match
manifest; missing dependencies or manual edits resolved." Output:
"Clean-checkout reproduction log and corrected release instructions." Card
body: "Use a clean environment or a reviewer checkout where available. Record
the exact commands and any limitations instead of assuming a successful local
development run is reproducible."

The recipe below is what an independent party would follow from a clean
environment against the G6.06 release commit. Steps are ordered and each has
an expected result; the reproduction log (step 8) is the evidence artifact the
card asks for.

## 1. Identity inputs (fixed before any step runs)

| item | value of record | source |
|---|---|---|
| release identity | one commit + tag of the public submission repo, identified at G6.06 (not yet identified — placeholder `RELEASE_REPO` / `RELEASE_COMMIT` / `RELEASE_TAG`) | crosswalk `evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md` §3.1 |
| frozen baseline | `baseline-hw-v0.1`, B17, local repo commit `57c21a7cb1eef068f5973191520fc33b270c0293` (unchanged) | freeze record `evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md` |
| RTL set (7 files) | `tt_um_g3_c128_256.v` `d205a9e07b…`, `g303_nibble_host.sv` B17 `5d9b29037c…`, `g2_c128.sv` `1ff81bd5…`, `g2_record_fetch.sv` `197b805d…`, `g2_ac_scalar_decode.sv` `a7c3c951…`, `g2_ac_serial_payload.sv` `647f631c…`, `g2_ac_pins.sv` `00c2aee1…` (full 64-char hashes in `evidence/G4/g406-hardening-2026-11-18/input-manifest.json`) | G4.06 input manifest |
| flow inputs | `config.json`, `user_config.json` (DESIGN_NAME `tt_um_g3_c128_256`, DIE_AREA `0 0 1724.16 710.64`, `tt_block_8x4_pgvdd.def`, RT_MAX_LAYER Metal4), `constraints/screening.sdc` | g3-physical flow project `g406-hardening-20261118/c128/` (frozen; hashes in freeze-manifest `sets.flow_synth_params_constraints`) |
| tt deck | 21-file hash inventory; submodule `tt` → TinyTapeout/tt-support-tools branch `ihp-sg13cmos5l` | freeze-manifest `tt_deck_full_hash_inventory` |
| LibreLane | 3.1.0.dev3, image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` | G4.06 input manifest `tools` |
| PDK | IHP-Open-PDK `ihp-sg13cmos5l` @ `2bbec755dc67ca3db0261c3d6163e15735d66710` (PDK revision string pending in freeze-manifest; deck hash-pinned) | `scripts/install-pdk.sh` |
| reference physical run | `phys-01` (G4.06): 72/72 steps, 0 flow errors, DRC/LVS/antenna pass, 0 setup/hold violations at 3 corners, core utilization 69.2233%, ~11 h 45 m wall | G4.06 checkpoint report + `run-artifacts.json` |

## 2. Environment (record, do not assume)

Clean user account or VM (fresh environment per the card). Install and record:

| tool | pin / note |
|---|---|
| git | any recent; record `git --version` |
| Docker (engine + CLI) | required for the physical build; record `docker --version` + server version |
| Python 3 | devcontainer base ubuntu-24.04 → CPython 3.12; record exact version |
| Icarus Verilog | record `iverilog -V`; harness compiles with `-g2012` |
| LibreLane | 3.1.0.dev3 (pip) or via the pinned Docker image; record `python -m librelane --version` |
| IHP PDK | only needed for step 7 (physical build); see step 6 |
| network | needed for image pull, PDK fetch (blobless clone), and no other remote state |

Step 0 command (already in the repo; run it and save output):

    scripts/inventory.sh > reproduction-log/00-environment.txt

This captures OS, CPU/RAM, git/python/docker/iverilog/librelane versions,
template/support-tools/PDK revisions and the local group context.

## 3. Ordered recipe

### Step 1 — checkout and tree verification

    git clone <RELEASE_REPO> repro && cd repro
    git checkout <RELEASE_TAG>            # == RELEASE_COMMIT (record both)
    git rev-parse HEAD                    # must equal RELEASE_COMMIT

    sha256sum -c <release>/manifest.sha256   # G6.06 single-commit manifest

Expected: HEAD == RELEASE_COMMIT; every manifest row verifies. Any mismatch
stops the run (record it; do not continue).

### Step 2 — frozen-input verification

Verify the 7 RTL files, the 21 tt-deck files, `config.json`,
`user_config.json` and `constraints/screening.sdc` against the hashes carried
in the release (freeze-manifest copy per the G7.01/G7.02 document set):

    sha256sum -c <release>/frozen-inputs.sha256   # derived from freeze-manifest at G6.06

Expected: all match. This is the "artifact versions match manifest" acceptance
item for design inputs.

### Step 3 — image generation (assembler)

Assembler is stdlib-only Python (argparse/hashlib/json/pathlib/sys).

    cd examples/g2-connected-model/candidate-c
    python3 -m pytest test_assemble.py        # assembler self-test; expected: all pass
    python3 assemble.py <case>.json --capacity 256 --output-prefix out/<case>

`assemble.py` writes `<prefix>.bin`, `.hex`, `.rows.hex`, `.lst`,
`.meta.json` and refuses to overwrite existing outputs (clean dir required).
For each of the 15 baseline cases (uart-tx, uart-rx, spi-m0…m3,
i2c-w100/w400/r100/r400/repeated-start/stretch-ok/stretch-timeout/ack/nack):

    sha256sum out/<case>.bin out/<case>.meta.json

Expected: regenerated `.bin` sha256 equals the frozen golden image hash and
`.meta.json` equals the frozen `program.json` hash, per case, from
freeze-manifest `sets.baseline_loaded_programs` (e.g. uart-tx image
`a86b709c74422c3c041453b736fc5d8f12a6f9ed6f2f6030c5ed8d78ad5041a5`,
program.json `22be12418cfff1210a05b34694c02494c023284f7e8ecd2a5c1131521857548d`).
Shared-image cases compare against the shared group's hash (freeze-manifest
`shared_image_byte_groups`), not 15 unique binaries.

### Step 4 — run the test harnesses (examples/tests)

Each WP harness is self-contained (relative paths from its own directory):
spec → generated TB → `iverilog -g2012` → `vvp` → checker → `verdict.json`;
exit 0 = PASS.

    cd evidence/G4/g401-uart-2026-11-16
    python3 tb/run_g401.py scenarios/g1-base-tx.json   # then each matrix scenario
    # equivalent runners in the G4.02/G4.03/G4.04/G5.04 WP dirs per the release

Run the full per-WP matrix (the `run_matrix.sh` loops; note the manual-edit
flag in §5 if the shipped copy still contains an absolute `cd` path).

Expected per case: exit 0, `verdict.json` PASS, and terminal fields equal to
the B17 reference in freeze-manifest `sets.baseline_loaded_programs`
`reference_terminal_B17_s3` (e.g. uart-tx: segment `run_uart_tx`,
terminal_ticks 29113, done=1, fault=0, tx=16, rx=0, reason `01`).

### Step 5 — gate-level test (optional, needs PDK reference models)

The root `test/Makefile` supports `GATES=yes` with the PDK
`libs.ref` Verilog models and a gate-level netlist. The root `src/`/`test/`
are the G0 counter scaffold (excluded from the release allowlist — G7.02
draft A.2); if a gate-level test of the frozen design is in scope at G7.03,
it must use the 7-file RTL set + the flow's netlist, and that harness must be
added to the release allowlist first. Mark as limitation if not present.

### Step 6 — install the PDK (physical build prerequisite)

    scripts/install-pdk.sh
    # PDK_ROOT default: $HOME/opt/asic-tools/pdk (override: ASIC_PDK_ROOT)
    # fetches IHP-Open-PDK @ 2bbec755… (blobless), sparse-checkout ihp-sg13cmos5l + ihp-sg13g2

Expected: `PDK_ROOT/ihp-sg13cmos5l/libs.tech/librelane/config.tcl` present;
script prints the revision. A party without network access to the public
IHP-Open-PDK repository (or unwilling to accept its terms) cannot complete
step 7 — record that limitation, do not work around it with a different PDK.

### Step 7 — invoke the physical build (documented inputs)

    # venv with the pinned flow deps (see §5 for the exact creation commands)
    scripts/run-tool.sh python -m librelane --docker-no-tty --dockerized \
      --manual-pdk -p ihp-sg13cmos5l --run-tag <repro-tag> --overwrite \
      <flow-project>/config.json <flow-project>/user_config.json

`run-tool.sh` activates the project venv, exports `PDK=ihp-sg13cmos5l`,
`PDK_ROOT`, `LIBRELANE_TAG=3.1.0.dev3` and the pinned image sha
(`d109140b…`), then execs the command; it self-heals the docker group with
`sg docker`. This is the exact launch identity recorded in the G4.06 input
manifest (`tools.launch`).

Expected (reference: `phys-01`): 72/72 steps, 0 flow errors;
`manufacturability.rpt` Antenna/LVS/DRC pass; `error.log` empty; 0 setup and
0 hold violations at all 3 corners (nom_fast_1p32V_m40C /
nom_typ_1p20V_25C / nom_slow_1p08V_125C); period 49.995 ns; core utilization
≈69.2233%.

Record the fresh run's `final/` artifact hashes (metrics.json, metrics.csv,
manufacturability.rpt, netgen-lvs.log, magic-drc.log, final .def/.odb/.nl.v,
GDS) and compare against the G4.06 `run-artifacts.json` reference values
(e.g. metrics.json `a7510840…`, error.log `e3b0c442…` = empty). Bit-identical
outputs across hosts are NOT promised; the acceptance check is tool/flow
version identity (LibreLane image sha, PDK revision, config hashes) plus
passing checks, with actual hashes recorded.

### Step 8 — write the clean-checkout reproduction log (the card's output)

`reproduction-log/` containing: `00-environment.txt` (step 0), checkout +
`git rev-parse HEAD` + manifest verify output (step 1), frozen-input verify
(step 2), per-case assembly hashes (step 3), per-scenario exit codes +
`verdict.json` diffs vs B17 reference (step 4), the physical run's identity
block + `final/` hash list + manufacturability summary (step 7), and a
limitations section (anything skipped, e.g. step 5/7 without PDK; host
differences; wall time). This log + any corrected release instructions are
the G7.03 deliverables.

## 4. Expected outputs / hashes (reference table)

| artifact | reference sha256 (G4.06 phys-01 / freeze records) |
|---|---|
| `final/metrics.json` | `a7510840a7b3537400f941401dc3a9be2cf4694e349050a6ed122af9b1be7af2` |
| `final/metrics.csv` | `28192c1daf22096548e6963062bd0025d28fc92179e1baa2672e4a0e0dcdd14` |
| `manufacturability.rpt` | `038bd8e28c459644f9838180d7a82ccd04cac768605e2348af10b43fa259cf29` |
| `netgen-lvs.log` | `cdb092546d0e389cca71af6ab5ce5cb425aaedd571989fb282174776738ef037` |
| `magic-drc.log` | `83c370e437f20ebba0d58429aeade48f47ebc5a13e396a75c6a244e17e32dbf3` |
| final `.def` | `28731cea35924e3b02a46f142fe36cfd87463c41653c6d7b545b36098f33a23c` |
| final `.odb` | `a1d39e3fb96a3afee47994ec83fcb62f552baccbea74909de41d483511db2299` |
| final `.nl.v` | `72c3b2c5defcbc6c21e5994455c8b8683538922e1251cc75994248bc37fb056a` |
| `error.log` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Per-case image/program hashes: see freeze-manifest
`sets.baseline_loaded_programs` (15 cases; two rows shown in step 3).
RTL/flow-input hashes: see §1 and G4.06 input manifest.

## 5. Dependencies and manual-edit resolution (acceptance item)

Known gaps a clean environment will hit, and the fix to carry into the
corrected release instructions:

1. **Project venv.** `scripts/run-tool.sh` sources `.venv/bin/activate`; the
   release must document: `python3 -m venv .venv && . .venv/bin/activate &&
   python -m pip install -r requirements-dev.lock` (or install
   `librelane==3.1.0.dev3` alone for step 7 only). Record the interpreter
   version.
2. **Docker group.** `run-tool.sh` re-execs via `sg docker` when the user is
   not in the `docker` group; record which path was taken.
3. **`PDK_ROOT`.** defaults to `$HOME/opt/asic-tools/pdk`; override with
   `ASIC_PDK_ROOT`. Document the value used.
4. **Absolute path in WP matrix scripts.** `evidence/G4/g401-uart-2026-11-16/run_matrix.sh`
   (and siblings) `cd` to an absolute local path. The release copy must be
   made path-relative (or the reviewer records the manual edit made). This is
   exactly the "unrecorded local state" the card warns about — flag at G7.03
   execution, fix in the release instructions, record the delta.
5. **Assembler output dir.** `assemble.py` refuses to overwrite; run into a
   fresh dir per case (clean-checkout property, not a gap).
6. **Gate-level test.** no frozen-design gate-level harness is in the current
   allowlist (see step 5); record as a limitation rather than inventing one.

## 6. Assumptions

- The release tree layout follows the G7.02 draft allowlist A1.1–A1.18
  (WP harness dirs ship inside the release); paths in this recipe are
  release-tree-relative. If G6.06 reorganizes the tree, renumber paths only.
- The G6.06 single-commit manifest and release commit/tag do not exist yet;
  `RELEASE_REPO`/`RELEASE_COMMIT`/`RELEASE_TAG` are placeholders filled at
  G6.06/G7.05. The public repo is the separate submission repo, not this
  local repo (local repo = artifact authority for the inputs).
- `frozen-inputs.sha256` (step 2) is a G6.06 artifact derived from the
  freeze-manifest; it does not exist yet.
- Physical re-run determinism: tool/flow identity is pinned (image sha, PDK
  revision, config hashes); bit-identical GDS across hosts is not asserted.
- The 7 RTL files, config/user_config/constraints are byte-frozen; no
  re-freeze between this draft and G7.03 execution (crosswalk §3.4).
- Host resources for step 7: the reference run used a throttled
  (~0.9–1.0 GHz) 8-logical-CPU host for ~11 h 45 m; a faster host reduces
  wall time and does not change the checks.

## 7. Non-claims

- **Not executed.** No step of this recipe was run at draft time; no clean
  checkout was performed; no image was regenerated; no test was executed; no
  physical build was invoked; no hash in §4 was recomputed here.
- No board access, no FPGA/silicon use (Glasgow C3 is owner-reserved and
  irrelevant to this recipe). No gate/REQ/status change (G7.03 remains
  Backlog, G7 stays Planned). No publication; the public repo URL is a
  placeholder. No new simulation, HDL, checker, fixture or mutation was
  produced by this draft.

## 8. Publication scrub flags (for any future public use of this recipe)

- Notion card/requirement URLs and IDs; local absolute paths
  (`/home/dev/…`, g3-physical flow-project path); private commit refs
  (`57c21a7…`, `d205a9e0…`, `d109140b…`, `2bbec755…` etc.) unless they become
  public release-identity fields; internal gate/REQ labels and statuses;
  the G4.06 interrupted-run/runtime-diagnosis directory names; host identity
  details from `inventory.sh` output.
