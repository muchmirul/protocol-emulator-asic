# G7.02 Packet C — dependencies and licenses (FINAL-STATE UPDATE, 2026-12-15)

**Scope: DRAFT ONLY — drafts-for-review.** Update to the 2026-12-03 draft
packet (`evidence/tracking/g702-g703-g704-prep-draft-2026-12-03/
g702-draft.md`, section 4 "Packet C"). Facts refreshed to 2026-12-15 against
the final evidence. Verify-items are NOT cleared here.

## 1. User-facing runtime dependencies (what a judge needs to run the release)

| dependency | version / identity of record | license | ships in release? |
|---|---|---|---|
| assembler (`assemble.py`) | sha256 `2a4aa29d7991dff221676094aa6576c0438672f1b42213aa481fa21d7ff41c4e` (11,666 B) — **matches the freeze-pinned hash; stdlib-only claim RE-VERIFIED 2026-12-15** by direct import scan: argparse, hashlib, json, pathlib, sys (no third-party imports) | Apache-2.0 (project) | yes (Packet A row A1.12) |
| assembler self-test (`test_assemble.py`) | sha256 `bfefc3dd381ef55822fc545a950c784a810363c20d953d6513f12b9ab1cd3fa2` (15,365 B); imports: assemble, contextlib, copy, hashlib, io, json, pathlib, tempfile, unittest — **stdlib `unittest`, not pytest-dependent**. UPDATE vs the 2026-12-03 recipe, which said `python3 -m pytest test_assemble.py`: run `python3 -m unittest test_assemble` (or `python3 test_assemble.py`); pytest works only if installed | Apache-2.0 (project) | yes |
| Python interpreter | 3.x — record the reviewer's exact version at execution. Recorded reference points: precheck environment Python 3.12.3 (attempt environment snapshots); G0-era scaffold runtime probe 3.11.16 (`docs/scaffold-provenance.md` Python banner clarification — historical G0 scaffold context, not the release runtime) | PSF | no |
| Icarus Verilog | 12.0 (stable) — per release-manifest `artifact_sets.H_toolchain` (install-receipt compile_tool; GLS simulator). License per the `-V` output recorded in `evidence/G6/gls-evidence-d07v2-2026-12-14/08-third-party-terms.md`: **GPL-2.0-or-later**. CORRECTION vs the 2026-12-03 draft, which said GPL-3.0 — the recorded tool output is the source. Tool, not shipped; only version strings are referenced | GPL-2.0-or-later (tool) | no |
| cocotb | 2.0.1 (`requirements-dev.lock`) | BSD-3-Clause | no (test dep; G0 scaffold harness only) |
| pytest | 8.4.2 (`requirements-dev.lock`) | MIT | no (test dep) |

## 2. Physical-build dependencies (to re-invoke the flow; recipe-release.md step 7)

| dependency | pin | license / terms | note |
|---|---|---|---|
| LibreLane | 3.1.0.dev3, image `ghcr.io/librelane/librelane@sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a` (Image Id == digest verified 2026-12-14, manifest `flow_identity`) | verify from upstream at review time | Docker required; reference run phys-d07v2-01 took ~12 h wall (owner-side estimate from the run record); the competition's custom-GDS action route exists for flows over the 6-hour GitHub Actions limit |
| IHP PDK `ihp-sg13cmos5l` | manual install (`scripts/install-pdk.sh`); pinned revision `2bbec755dc67ca3db0261c3d6163e15735d66710` per the SOURCES pin recorded in `08-third-party-terms.md`; `PDK_ROOT` overridable | **Apache-2.0 per the pinned PDK LICENSE file** (Packet B row B2.4; CORRECTION vs the 2026-12-03 draft's "not redistributable; foundry terms" wording) | a party without PDK access cannot complete a full physical re-run (limitation, recorded) |
| tt tech deck | 21-file hash inventory (Packet A row A1.17) | verify (Packet B row B2.1) | hash-pinned; submodule uninitialized in the current working tree — initialize or vendor at packaging time |
| Docker | record version at execution | Apache-2.0 (tool) | `--dockerized --docker-no-tty` |

## 3. Dev-environment pins (`requirements-dev.lock`)

- The lock carries **77 pinned packages** (re-counted 2026-12-15; the
  2026-12-03 draft said "78" — counting error, and the draft's `mremote==
  1.27.0` is a typo for `mpremote==1.27.0`). The lock is UNCHANGED since the
  G0.01 baseline commit (`git log -- requirements-dev.lock` shows a single
  entry), so the draft's package list carries with that one correction; the
  license column stays best-effort from package metadata at draft time —
  reviewer confirms every "verify" row against PyPI/upstream at review time.
- `requirements-dev.in` references `-r tt/requirements.txt`, but the `tt/`
  submodule directory is EMPTY/uninitialized in the current working tree —
  a clean environment must initialize the submodule (or the lock installed
  directly) before `pip install -r requirements-dev.in`. Recorded as a
  recipe gap (recipe-release.md §5).
- None of the 77 packages ship with the release; the release ships the
  requirements files, not wheels. No GPL/AGPL package is bundled into shipped
  artifacts (dev-only).

Key pins (re-verified 2026-12-15 against the lock):

    librelane==3.1.0.dev3 · yowasp-runtime==1.78 ·
    yowasp-yosys==0.55.0.0.post944 · klayout==0.29.12 ·
    cocotb==2.0.1 · pytest==8.4.2 · gdstk==0.9.60 ·
    wasmtime==35.0.0 · pyyaml==6.0.2

**Version-drift note (two environments, do not conflate):** the PROJECT dev
lock pins `yowasp-yosys==0.55.0.0.post944` and `klayout==0.29.12`, while the
OFFICIAL PRECHECK ran in a SEPARATE venv with `yowasp-yosys
0.63.0.0.post1107` (wasmtime 42.0.0), klayout python module 0.30.13, and
KLayout 0.30.9 CLI inside the pinned LibreLane image (attempt environment
snapshots: `evidence/G6/g606-precheck-d07v2-2026-12-14/attempt*/
environment.txt`). The precheck result of record (attempt2 PASS 10/10) is
bound to the precheck venv versions, not the dev lock.

Full 77-package list: see the 2026-12-03 draft section 4.3 (carries verbatim
with the `mpremote` correction) and the lock file itself
(`requirements-dev.lock`, unchanged since G0.01).

## 4. Reviewer checks

1. Stdlib-only assembler claim re-verified (done 2026-12-15; reviewer
   re-runs the import scan at review time).
2. Verify-items in §2/§3 cleared or waived with owner justification.
3. No GPL/AGPL package bundled into shipped artifacts.
4. The two-environment version-drift note (§3) understood — precheck evidence
   is bound to the precheck venv.

## 5. Non-claims

Draft only: no dependency installed, no license cleared, no tool run for this
update. The 2026-12-03 draft is preserved unchanged as history; corrections
(count 78->77, mpmremote typo, iverilog license per recorded -V output,
unittest vs pytest) are documented here. No gate/status change.
