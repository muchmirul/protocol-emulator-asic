# G5.02 white-box checkpoint and publication audit

Recorded 2026-11-20T14:24:33Z. Reference: `G502-20261120-white-box-checkpoint`. **G5.02 OPEN; no silicon sign-off.**

## Local Git and Notion audit

- G1–G4 historical bundle: 478/478 manifest files verified from its directory. The Notion index and all four linked stage reports were fetched. The wrong-directory first invocation was corrected; it did not identify missing evidence.
- G4.04/G4.05/G4.06: live Notion card text confirms the local closure evidence in `fa3534c`, `201b308`, and `b4ec5b0`. G4.07: tag resolves to `57c21a7`; owner decision `06c1de4` read back on its card. G5.01: 149/149 in `8d8c519` and in its card; alternate-tool 2/2 (`1bd82f8`) and search best 14/16 (`57c21a7`) read back in the event history.
- Freeze audit scope: 118 unique explicit path/SHA-256 pairs in the freeze JSON matched, including the five original DUT sources as separately cross-checked against the earlier checkpoint hashes. This is not a rerun of the historical 140-item methodology. A separate 3-entry draft-document sidecar is 2/3 against HEAD: its `review-record.md` digest matches the draft at `2ba661c` and `8d8c519`, not the tag or HEAD, which retain the subsequent append-only review entries. No hashes, tag, or historical documents were rewritten.
- Prior G5.02 checkpoint `a101725`: all 7 manifested artifacts checked against Git at that commit; both existing Notion appendices read back. G4.07, G5.01 and G5.02 cards still have administrative Status `Backlog`; this audit does not change owner-controlled fields. No remote configured or requested. No new ChipSim MCP operation was used for this checkpoint.

## Engineering checkpoint

- Yosys 0.33 leaves undriven artifacts for the old `dut.<name>` wrapper references. The candidate exposes 13 read-only taps on an instrumented copy of the C128 RTL; `properties_fml.sv` connects the taps explicitly. Four companion RTL copies match the frozen inputs byte-for-byte. A directed Icarus comparison of 13 original outputs and 13 taps reported zero mismatches. This is not formal equivalence.
- Candidate BTOR contains 4,062 states, 4,062 next rows, 2,708 init rows, 18 bad rows, 23 named and 266 anonymous inputs, and **zero cover rows** for the eight source covers. Both old and new files contain `eq`, `concat` and `add`; the earlier apparent operator-set difference was a counting-filter artifact. Anonymous-input semantics/dependencies, clocking, init assumptions, property mapping and cover export remain unvalidated. The engine currently zero-initializes states with no init row. No hardware assumption is accepted by this checkpoint.
- Z3 5.4.1 candidate smoke now reaches the solver: 3 model frames, `as4` SAT at frame 2. The directed Icarus control for coincident clear and stop reproduced the stop-predicate failure; it is not a complete replay of the new SAT trace. Treat this as a property-priority question, not a confirmed DUT defect. Four tiny solver controls gave the expected SAT, bounded UNSAT, failed induction and successful induction outcomes. No DUT proof, full bounded sweep, induction verdict on the DUT, or cover result is accepted. No frozen RTL or design constant changed.

## Reproduction

Run from the outer G5.02 evidence directory with the project Icarus/Yosys tools and the G5.02 Z3 virtual environment:

```sh
DUT=../g501-adversarial-seeded-2026-11-19/rtl/dut
TMP=$(mktemp -d)
iverilog -g2012 -s tb -o "$TMP/identity.vvp" "$DUT"/*.sv rtl-identity/g2_c128_ext.sv rtl-identity/tb_identity2.sv
(cd rtl-identity && vvp "$TMP/identity.vvp")
iverilog -g2012 -s replay_as4 -o "$TMP/replay.vvp" "$DUT"/*.sv white-box-checkpoint/replay_as4.sv
vvp "$TMP/replay.vvp"
(cd white-box-checkpoint && yosys -Q -s repro/r.ys)
~/.local/share/g502-formal/venv/bin/python -B flow/formal_engine.py flow/design_fml.btor properties_fml.sv "$TMP/smoke" 3 1 5000 bmc
```

The archived BTOR was emitted by `yosys -Q -s flow/elaborate_fml.ys` before header-comment cleanup. That draft script uses absolute workspace paths and writes to `flow/design_fml.btor`; use a scratch copy before rerunning. The older netlist and engine are retained at `a101725`. The two compiled simulator work files were moved out of the Git worktree; source and logs are retained here.

**Next:** account for anonymous or undefined inputs, validate clock/init and property binding, export/check the eight covers, and disposition/replay `as4` before the complete sweep. G5.03–G7 were not advanced by this audit.
