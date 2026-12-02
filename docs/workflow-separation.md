# Independent workflow and archived CPU experiment

Current routing: `bab32f3` records the owner’s switch to `/home/dev/protocol-emulator-asic-qwen`; `/home/dev/protocol-emulator-asic` is reference-only. For current architecture and stage status see [PROGRESS.md](../PROGRESS.md). The archive exclusion still applies.

Historical checkpoint — November 9, 2026: G2.01 bounded semantics/harness and finite
all-three execution review are complete. See the
[completion report](../evidence/G2/g201-completion-2026-11-09/completion-report.md)
and [current context](../PROJECT_CONTEXT.md). G2 remains Blocked/unpassed;
full mappings, feasibility and architecture selection remain unfinished. The
separation record below describes October18; its statement that an executable
evaluator is absent is historical. The archive boundary and G0 ASIC selection
remain in force.

Date: 2026-10-18. Owner requested separation of the earlier AI-generated
implementation from the independent, Notion-tracked engineering workflow.

## Active workflow as of October 18, 2026

- Repository: `/home/dev/protocol-emulator-asic`.
- Task/review tracker: Notion G2 and its work packages, starting with G2.01.
- Approved requirements: the G1 provisional baseline, read with
  `docs/g1-approval.md`. No architecture/ISA/register count is selected.
- Active RTL, tests, `info.yaml` and ChipSim design configuration restored
  byte-for-byte to commit `8c6c4b8af6b7873207b591cd9059d3e01b3618d6`.
  This is the scoped G0 counter fixture, **not** a protocol emulator.
- Candidate A/B/C must be derived and reviewed under the shared contracts.
  The earlier eight-register CPU and the recent conversational A breakdown
  are not accepted design inputs. No inherited default instruction set,
  one-cycle promise, memory port/latency, register count or loader design.
- `docs/g2-evaluation-plan.md` remains draft preparation; no executable G2
  evaluator, mappings or architecture selection is complete.

## Separate experimental repository

Location: `/home/dev/protocol-emulator-asic-experiment-qwen`.
It is a separate local Git repository with independent object storage and no
configured top-level remote. It retains the parent repository history and exact
working-tree CPU sources, tests and configuration. Its documentation labels
historical material separately; copied G1/G0 material does not qualify the CPU.

Moved out of this active workflow:

- `docs/architecture.md` (the old P1 proposal).
- `src/pe_core.v`, `src/pe_boot.v`, `src/pe_pmem.v`.
- `tools/assembler.py` and its generated cache.
- The P2 versions of `src/project.v`, `test/test.py`, `test/Makefile`,
  `chipsim.design.json` and `info.yaml` (originals preserved in the archive;
  main restored to the committed counter versions).

Provenance: earlier Prime Agent session
`01a13f74-af60-72e2-a65c-b1ddd13badf3`, provider/model alias
`llama-cpp/MTP_qwen38`, 2026-10-15. Direct successful CPU creation is recorded
at log lines80–81. This is AI/tool attribution, not human certification.
The archive records exact SHA-256 hashes and the original patch.

## Evidence boundary

Original `evidence/G0/` and `evidence/G1/`, G2 planning evidence, approved docs,
run directories and G0-generated test artifacts remain unchanged. Historical
mentions of uncommitted experiments describe the state at their recording time;
they must not be rewritten as though the experiment never existed.

The root `.chipsim/` mixed G0+P2 local job/object store is preserved in the
separate repository at `archive/runtime/chipsim-workbench/`, **not activated as
that repository's current cache**. No shared records/objects were pruned.
It includes failed CPU jobs and old counter jobs; its absolute paths and latest
pointers are historical. Main has no active run cache after separation. A fresh
run is required before claiming current readiness. Saved G0 debug recordings
remain in their original main-repository evidence paths for replay.

No CPU bugs were fixed or failures discarded. No simulation, formal, synthesis,
physical or precheck job was run as part of the split. Repository/hash/config
checks are preservation checks only, not hardware verification. No public
repository, push or release was created. No approved numerical target changed.
