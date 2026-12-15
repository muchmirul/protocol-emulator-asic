# External / local-only artifacts — G6 release file set (manifest v1.3)

Companion to `release-manifest-v1.4-clean-checkout.sha256` (successor to the v1.3 sidecar; identical 320-path scope, hashes updated for the re-review documentation corrections). Per
`D-20261214-g607-request-changes` item 1, the clean-checkout sidecar is
SEPARATED from artifacts that do not exist in a clean checkout of the repo.
This file lists those artifacts, their pinned identities, and retrieval +
verification instructions. The historical working-tree sidecar
`release-manifest.json.sha256` (273 entries, output preserved in
`sidecar-check-output.txt`) is kept unchanged as scoped history. Its
273/273 result is the HISTORICAL v1.2 working-tree receipt as of the
f70f42e tree — it is NOT a pass of the old sidecar against the current
tree: `release-manifest.json` itself has since changed hash (v1.3/v1.4).

## 1. Canonical GDS (the ONE canonical layout)

- Path (local physical tree, NOT in git):
  `/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/final/gds/tt_um_g3_c128_256.gds`
- sha256 `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36`
- size 40,411,592 bytes
- The two `submission/tt_um_g3_c128_256.gds` entries of the v1.2 sidecar
  (under `evidence/G6/g606-precheck-d07v2-2026-12-14/attempt1/` and
  `attempt2/`) are byte-copies of this canonical file (same sha256/size;
  recorded at the f70f42e working tree). They were deliberately excluded
  from repo commits (size policy) and are the two sidecar entries moved to
  this external list in v1.3.
- Retrieval: byte-copy from the physical-tree path above (owner/local
  storage). Verification:
  `sha256sum tt_um_g3_c128_256.gds` must equal the pin, and
  `stat -c %s` must equal 40411592.

## 2. Bulky local-only run data (pointers; digests where recorded)

- `runs/gls-d07v2-20261214/attempt1/` (gitignored; 57 files) — GLS attempt1
  originals. Tracked subset: `evidence/G6/gls-evidence-d07v2-2026-12-14/`
  (Set E; MANIFEST.sha256 29/29) + local-only pointers/digests in that
  subset's `07-local-only-pointers.md`. Full 57-file snapshot with hashes:
  `evidence/tracking/g607-case3-gls-runcard-2026-12-14/attempt1-presnapshot.json`.
- `runs/gls-d07v2-case3-20261214/out/` (gitignored) — CASE-3 diagnostic
  compiled simulators (case3.vvp/probe.vvp/cell.vvp ~93 MB) and large
  compile logs. The 10 small run logs + `final-hashes.json` (which pins
  every file in that dir) are tracked at
  `evidence/tracking/g607-case3-gls-runcard-2026-12-14/logs/`.
- SDF corners (3): local physical tree
  `/home/dev/protocol-emulator-asic-g3-physical/g6-d07v2-20261213/c128/runs/phys-d07v2-01/final/sdf/`
  — identities pinned in run-artifacts.json and re-verified 2026-12-15
  (Set E `06-netlist-sdf-identities.md`).
- `evidence/G5/g504-sensitivity-2026-11-21/watchdog-*/attempt-1/build/` —
  rebuildable compiled simulators (watchdog.vvp), left untracked per the
  repo's existing build-artifact policy.

## 3. Clean-checkout sidecar scope

`release-manifest-v1.4-clean-checkout.sha256` (successor to the v1.3 sidecar; identical 320-path scope, hashes updated for the re-review documentation corrections) covers every repo-tracked
release-evidence file verifiable from a clean checkout of the fix commit:
the 271 carried v1.2 entries (273 minus the two submission GDS entries),
the five previously gitignore-skipped precheck reports (now force-tracked),
the U9 info.yaml adoption trio, the Set E curated subset (30 files), the
CASE-3 run-card/verdicts/snapshot + 10 tracked logs (14 files), this
external-artifacts file, and `decision-record.md`. The sidecar does not
cover itself. Validation procedure: `git archive <fix-commit> | tar -x -C
<dir>` then `sha256sum -c` the sidecar in the extracted tree — every entry
must be OK from the new commit alone.
