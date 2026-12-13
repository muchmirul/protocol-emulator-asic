# G6 D07-v2 official-flow run — run card (DRAFT, 2026-12-12)

**Status: AUTHORIZED — 2026-12-13.** Gate conditions satisfied and recorded; see §7. The DRAFT/authorization-held history below is preserved.
Grant: D-20261211 ("G6 execution granted; D07-v2 install folded into G6"). This card is
records-only; nothing here has been launched. Do not launch until the gate is open and a
per-run go is given (owner in-channel). No gate/status change by this card.

## 1. Purpose

Run the official flow (LibreLane on the pinned image, PDK `ihp-sg13cmos5l`) on the D07-v2
candidate RTL to produce the D07-v2 physical closure evidence required by G6 (timing at the
three corners, DRC/LVS/antenna, utilization, mapped netlist/DEF). The D07-v2 core differs
from the frozen B17 baseline in 3 of 7 RTL files (`framed_stop` core paths, LEN + clock host
fixes — see [G6.01 constraint delta](../../g601-d07v2-constraint-delta-2026-12-12/delta.md)),
so the G4.06 B17 checkpoint **cannot** be reused as D07-v2 evidence (result sets cannot be
combined, 2026-12-03 audit §4).

## 2. Flow identity (pinned, unchanged from G4.06)

| item | value |
|---|---|
| flow | LibreLane 3.1.0.dev3 |
| image | `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` (verified present on this host 2026-12-12) |
| PDK | `ihp-sg13cmos5l`, root `/home/dev/opt/asic-tools/pdk` |
| top | `tt_um_g3_c128_256`, 8x4 tiles, die `0 0 1724.16 710.64` |
| corners | nom_fast_1p32V_m40C, nom_typ_1p20V_25C, nom_slow_1p08V_125C |
| run tag | `phys-d07v2-01` (new; G4.06 used `phys-01`) |
| launch | owner wrapper `/home/dev/protocol-emulator-asic/scripts/run-tool.sh` (pinned digest + venv + PDK env) -> `python -m librelane --docker-no-tty --dockerized --manual-pdk -p ihp-sg13cmos5l --run-tag phys-d07v2-01 --overwrite <abs>/config.json <abs>/user_config.json`. **Turnkey script: [`launch.sh`](launch.sh)** (same directory) — preflight (image/owner-wrapper/venv/librelane/PDK/repo-clean/**installed image + install receipt present**), re-verifies all 11 file shas + `tt/` (21 files) against drift since install, writes a launch receipt into `evidence/G6/g6-d07v2-launch-<date>/`, then execs the command with `OPENROAD_THREADS=8` (explicit, G4.06 follow-up; = nproc = G4.06 successful-run effective default). **Inert unless invoked `launch.sh --go "<owner go reference>"`** (refuses otherwise, exit 3). **Consumes the installed image created by [`install.sh`](install.sh) (§4b)** — the two-step sequence install → launch is the post-acceptance path. Launch-mechanism verified read-only 2026-12-12: `python -m librelane --version` rc=0 through the owner wrapper; nproc=8. |
| threads | single-core routing bug (LibreLane `openroad.py:519` `str(None)`); `OPENROAD_THREADS` workaround as in G4.06 report |
| walltime ref | 11h45 (G4.06 attempt 2, host ~0.9–1.0 GHz powersave) |

## 3. Project layout (created at execution, in the physical repo)

New directory `/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-<YYYYMMDD>/c128/`
(the G4.06 project directory is never touched). Contents:

| file | source | sha256 (first 16) |
|---|---|---|
| config.json | byte-identical to G4.06 | `75cee057a2d21d68` |
| user_config.json | byte-identical to G4.06 | `e59b3e2a16766d8b` |
| info.yaml | byte-identical to G4.06 | `b836b13ee19c215d` |
| constraints/screening.sdc | byte-identical to G4.06 (frozen) | `78ac1cd6570f25a6` |
| tt/ | byte-identical DEF template tree | per G4.07 freeze manifest |
| src/tt_um_g3_c128_256.v | D07-v2 (= B17, identical) | `d205a9e07bcdcb10` |
| src/g303_nibble_host.sv | **D07-v2 (LEN + clock fixes)** | `89adb9de0a4b0620` |
| src/g2_c128.sv | **D07-v2 (framed_stop paths)** | `c36a5bef01152c15` |
| src/g2_record_fetch.sv | **D07-v2 (invalidate/revoke)** | `b06f115ea22895b3` |
| src/g2_ac_scalar_decode.sv | D07-v2 (= B17, identical) | `a7c3c95166c83d1d` |
| src/g2_ac_serial_payload.sv | D07-v2 (= B17, identical) | `647f631c7a39e278` |
| src/g2_ac_pins.sv | D07-v2 (= B17, identical) | `00c2aee19a1d8e23` |

Pre-launch check (read-only, in the run script): sha256-verify every file above against this
table before `run-tool.sh`; abort on any mismatch. Also record the qwen-repo commit SHA at
launch (evidence must match one commit, G6 exit criterion 4).

## 4. Success criteria (from G6 stage card + G4.06 reference)

1. 72/72 flow steps complete; `error.log` empty; no flow errors.
2. `manufacturability.rpt`: Antenna Passed, LVS Passed, DRC Passed.
3. Setup/hold pass at all three corners (no unreviewed required timing failures).
4. Utilization <= 100% (G4.06 B17 reference: 69.2233%).
5. Mapped netlist/DEF/ODB + timing reports + metrics retained.
6. Known open items (not failures of this run, must be disclosed in the report): STOP
   macro-boundary setup overrun (28/42; worst 36.19862 ns vs 10 ns offered) is a
   host-macro-boundary modeling issue carried from G5.03; the flow STA covers internal
   timing, not pad/board qualification.

## 4b. Install step (granted; precedes the launch; materializes REQ-020 installed evidence)

**[install.sh](install.sh)** (same directory; inert unless `install.sh --go "<owner go reference>"`):
1. preflight (read-only): candidate + G4.06 flow-file presence, repo clean, target absent, `iverilog` on PATH;
2. **PRE pin table** — currently-installed set = frozen B17, read live from the G4.06 flow project's `src/` (7 shas);
3. stages the **installed image** = NEW project dir (see §3) — G4.06 project dir untouched;
4. verifies all 11 staged shas + `tt/` count; **POST pin table** = the 7 installed D07-v2 shas (83c29e6 pre/post pin pattern);
5. **compile check** — `iverilog -g2012` of the 7 installed files (compile only, no simulation; tool identity + version + rc recorded; on failure the staged image + logs are retained and the install fails loud);
6. writes `evidence/G6/g6-d07v2-run-<date>/install-receipt-<date>.json` (pre/post pin tables, compile rc + tool, repo tip, installed-image dir).

Structural note (verified 2026-12-12): the qwen repo has **no separate in-repo "installed design" tree** for C128 — B17 exists as the frozen baseline (`57c21a7`) + the G4.06 flow project files, D07-v2 as `candidates/d07-v2/src/`. The installed image is therefore materialized as the release flow project dir (the physical release candidate's design set); the in-repo artifact of the install is the receipt with the pre/post pin tables. Module graph is closed: `tt_um_g3_c128_256 → g303_nibble_host → g2_c128 → {g2_record_fetch, g2_ac_scalar_decode}` (+ `g2_ac_pins`, `g2_ac_serial_payload`); the 7-file set equals G4.06's `VERILOG_FILES`. **Re-freeze (new baseline tag) is owner-only** and is not part of this step.

## 5. Post-run (success or failure — failed runs are preserved and flagged)

**[collect.sh](collect.sh)** (same directory; inert unless `collect.sh --go "<reference>"`;
functionally dry-run tested 2026-12-12 against a fake run tree, success and failure paths):
- run status read (72-step count, `error.log` bytes, `run_completed` flag);
- selected reports copied to `evidence/G6/g6-d07v2-run-<date>/reports/` (metrics,
  manufacturability, magic-drc, netgen-lvs, DRT end summary, error/warning logs,
  resolved.json, flow.log, per-stage STA `.rpt`/metrics from the five STA stages 12/31/36/38/43 —
  never the multi-MB STA logs);
- `run-artifacts.json` = sha256+size of the large/identity-critical outputs (G4.06's 9-set +
  `final/` def/nl/odb + 3 corner SDFs); `manifest.sha256` over the copied set;
  `collection-receipt-<date>.json` (status + collected set);
- the full 2.8 GB-class run tree stays in the physical repo; nothing is deleted.

Follow-on (manual, records): append the run report (results vs G4.06 B17 deltas: timing
corners, utilization, DRC/LVS, antenna) + paired work-log/Progression entry; G6.01 constraint
review then proceeds against these actual outputs (draft + delta are the inputs, not the
closure). Re-freeze of D07-v2 (if the release uses it) is a separate owner action after this
run. The full lifecycle is now turnkey: **install.sh → launch.sh → collect.sh**, each inert
without its `--go` reference.

## 5b. Integration audit of the three-script lifecycle (2026-12-12, records-only)

Handoff contracts verified end-to-end (read-only review + sandboxed functional tests of the
install failure/success paths with a stub iverilog; no real execution, no real side effects):

- **install → launch**: project dir `g6-d07v2-<date>/c128` (install creates; launch globs
  `g6-d07v2-*/c128` latest); install receipt `evidence/G6/g6-d07v2-run-<date>/install-receipt-<date>.json`
  (launch globs `g6-d07v2-run-*/install-receipt-*.json` latest); launch re-verifies the same
  11-file WANT table + tt/ count of 21 that install verified. ✓
- **launch → collect**: flow run dir `<project>/runs/phys-d07v2-01` (G4.06 run-tag-directory
  precedent); collect reads the same `NEW/runs/phys-d07v2-01`. ✓
- **launch exec route**: `cd "$OWN"` precedes the relative `exec scripts/run-tool.sh` — the
  owner wrapper path is correct. ✓
- **Cross-date evidence split (by design)**: install writes under `g6-d07v2-run-<D1>/`, collect
  under `g6-d07v2-run-<D2>/` when the run finishes on a later day; the launch receipt carries
  the full `install_receipt` path, so the chain is traceable. No change made.
- **Defects found and fixed in this audit** (all three scripts were DRAFT and had never
  executed; the sandbox tests were the first functional exercise of these paths):
  1. `install.sh` compile-failure path was **unreachable**: the `(cd … && iverilog …)`
     subshell runs under `set -e`, so a non-zero iverilog rc terminated the script (raw rc
     pass-through) before `CCRC=$?` — no failure receipt, no `exit 4`, no message. Fixed with
     `set +e` / `set -e` around the subshell.
  2. `install.sh` failure receipt was written **before it could exist** (a `sed` update of
     `$RECEIPT` ran before the receipt's `cat >`), so even if the path had been reached, no
     failure record would have landed in evidence/. Replaced with a `write_receipt` function
     used by both paths: failure path now writes a complete receipt (`status: "FAILED at
     compile check"`, `compile_rc`, both pin tables, log path) and exits 4.
  3. The receipt's pin-table builder (`echo -e "$PRE_PINS" | sed '$ s/,$//'`) produced
     **invalid JSON**: the variable ends with a literal `\n`, so `echo -e` emitted a phantom
     empty last line that defeated the trailing-comma strip (verified: JSONDecodeError on the
     sandbox receipt). Replaced with direct ANSI-C-quoted building (real newlines,
     comma-separated, no trailing comma) + `printf '%s\n'`; unit-tested to valid JSON.
  4. `launch.sh` did not gate on the install receipt's content (existence only): a failed
     install (exit 4) could be ignored and `launch.sh --go` would still launch the flow.
     Added a preflight check: `compile_rc` must be `0` in the install receipt, else refuse.
- **Sandbox verification (stub iverilog, path-rewritten copies in /tmp, removed after)**:
  failure path rc=4 with valid failure receipt (`compile_rc: 9`, 7+7 pin tables, tt 21);
  success path rc=0 with `status: "complete"`, `compile_rc: 0`; launch gate unit-tested to
  refuse the failed receipt and accept the successful one.

## 6. Boundaries

- DRAFT only; no launch, no Notion write, no gate move. D07-v2 remains uninstalled.
- Frozen B17 `57c21a7` and the G4.06 project/artifacts are untouched.
- A failed run is preserved and reported; no silent retry without a per-run go.


## 7. Authorization — recorded 2026-12-13 (owner decisions, in-channel)

The DRAFT gate conditions are satisfied and recorded:

- **G5.07 acceptance (gate):** owner, 2026-12-13: "I accept the G5.07 closure record." Recorded in work-log `G6-20261213-owner-decisions`; Notion G5.07 card set to Done with readback.
- **Per-run go:** owner, 2026-12-13: "I authorize one D07-v2 install and one official G6 physical-flow run, including monitoring and evidence collection, through a fresh regular pi-durateam MCP job under the existing G6 run card."
- **Not authorized:** retries, constraint changes, a push, G7 release or submission.
- **Execution:** one fresh regular pi-durateam job (requestId `g6-d07v2-phys-01`), lifecycle `install.sh --go` → verify receipt `compile_rc == 0` → `launch.sh --go` → monitor → `collect.sh --go`, go reference "owner in-channel 2026-12-13 (G5.07 acceptance + G6 per-run go)". The worker commits the script-generated evidence under `evidence/G6/` in the qwen repo between lifecycle steps (required by launch.sh's repo-clean preflight); no other repo writes; no push.
- This section records the owner decisions; it does not broaden them. The DRAFT text above is retained as history.
