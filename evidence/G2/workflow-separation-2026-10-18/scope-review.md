# Experimental CPU repository split — read-only scope review

Date: 2026-10-18. Reviewed main HEAD `8c6c4b8af6b7873207b591cd9059d3e01b3618d6`, the complete five-file unstaged diff, CPU sources/spec/tool, current G1/G2 documents, ignored runtime metadata and output inventory. No main file edits, Git changes, tests/builds or Notion calls.

## Recommended source scope

- All changes in `src/project.v`, `test/Makefile`, `test/test.py`, `chipsim.design.json`, `info.yaml` belong to the old CPU experiment. **No mixed G1/G2 hunks found.** Restoring these five paths to the inspected HEAD is appropriate after byte/hash-checked preservation.
- CPU-only untracked inputs: `docs/architecture.md`, `src/pe_core.v`, `src/pe_boot.v`, `src/pe_pmem.v`, `tools/assembler.py`. `tools/__pycache__/assembler.cpython-311.pyc` is experiment-derived runtime, not source. No other file exists in root `tools/`.
- Preserve `docs/g2-evaluation-plan.md`, all `evidence/G2/`, all tracked G1 documents/evidence, and **every tracked/untracked file under `evidence/G0/`**. Do not use blanket clean/reset or directory deletion for the split. In particular retain untracked physical layouts, precheck setup/reference trees, and the `reference-work/tech` symlink.

## Ignored runtime: mixed ownership, not blanket CPU output

- Root `.chipsim/`: 258 files, 36,841,141 bytes. It mixes three G0 jobs with three failed CPU jobs and content-addressed shared records/objects. All six saved states are terminal. Preserve the whole store as an inert historical archive before removing any root cache; do not selectively delete shared objects without dependency analysis.
- CPU jobs: `07b9693c-26ab-4452-968c-1cee048fa1ad` (14:45Z), `607ed8de-dbf9-41e0-8bed-323a5feae823` (14:47Z), `2cd0947b-2892-44db-9608-21bd85214d1e` (14:48Z), all 2026-10-15. Last run `49f439965d5081d511c7c86b5c13fa8ce665417a130b6de270419a27aa5a5d92` has **12 tests, 8 failures**. Failed XML, logs, waveform, source snapshots and earlier failed attempts must not be lost.
- `.chipsim/design/latest/simulation.json` still points at older G0 run `3aa6ad960e3cbf300b345f1cf3f17d933bf69ff8974f7a089cd90cf746074510`; debugging points at G0 `9638cb1221d4e170b56928e433e05b10a721e2fe496721a313e66c1cba8aa669`. These are not CPU readiness. An inert `archive/runtime/chipsim-workbench` is safer than installing this store as the experiment clone's active `.chipsim`.
- **G0/scaffold, not CPU:** `test/results.xml` (Oct 13, one template test), `test/sim_build/` (10 files across rtl/g001/g002/js-challenge/g003 directories, latest 08:08Z Oct 15), `test/tb.fst` and root `test/__pycache__/` (08:08Z). These predate CPU work. Leaving them in main is the narrowest separation; moving them to an exact/hash-checked inert archive is not data loss, but label them G0/historical, not CPU, and record relocation.
- **Preserve in main:** `runs/wokwi/` (856 files, 232,761,137 bytes, completed 10:00Z Oct 15) is G0 counter physical work, not CPU synthesis. `src/user_config.json` and `src/config_merged.json` are G0-generated at 09:32Z and list only `project.v`; they become consistent again when main is restored. `.venv/` is shared environment, not CPU output. Nested `.chipsim/` trees under `evidence/G0/*/project/` are G0 evidence and must not move.

## Stale references / archive caveats

- In main, current `docs/g2-evaluation-plan.md` says CPU files are currently uncommitted and refers directly to `docs/architecture.md`; update its current-state wording to the archive location and provenance after the split. Retained dated G1 wording in `docs/change-record.md`, `docs/resource-budgets.md`, `docs/g1-review.md` and `docs/g1-decisions.md` is historical: use a new separation addendum, not retrospective evidence edits. `evidence/G2` status/hash/Notion snapshots deliberately describe the pre-split state and must stay unchanged.
- The experiment inherits a counter README, `counter-debug.project.json` and `test/counter_debug_tb.v`; that debug target only compiles `project.v` and asserts counter behavior. `scripts/check.py` syntax/lint commands also assume a single `project.v`. These are inherited stale checks for CPU, not CPU success evidence. Do not fix them as part of exact archival; document them.
- Never call the old CPU the approved G2 A candidate. Its 50MHz ISA/loader/pins/defaults conflict with the approved provisional G1 comparison baseline. Existing failed runs and no physical CPU result remain the factual status.
- Keep absolute old-project paths in archived logs/records unchanged as provenance; they are not portable live paths. Do not symlink the clone's `.venv`: its activation script embeds `/home/dev/protocol-emulator-asic/.venv`. The pinned `tt` gitlink is `d66cf179e7bc4d296362ab7e2e3b344dc3c4f665`; a plain Git archive omits submodule contents, so preserve/document the pin and do not claim a ready independent tool environment from a source archive alone.

## Verdict

The proposed exact source archive plus five-path restoration is well-scoped. Moving the whole root ChipSim store to a verified inert archive is safe for historical preservation and removes misleading current checks. Moving the old root test runtime is optional additional scope, not required CPU separation. Keep all G0 physical inputs/runs and all G0/G1/G2 evidence in main unchanged. No numeric constants or files were changed by this audit.
