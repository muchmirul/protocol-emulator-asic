# G0.04 implementation result

Implemented `scripts/check.sh` + `scripts/check.py`; documented in `docs/g004-local-check.md`.
No shared-file edits, RTL edits, constants, dependency/host installations, PDK/pin/allocation changes, commits or pushes.
No physical flow. Existing pinned LibreLane image used only for installed Verilator 5.046 lint.

Acceptance evidence:
- Positive command exit **0**, 3.15 s; syntax/lint pass; real native cocotb **2/2 passed**.
- Isolated +2 mutant command exit **1**, 3.17 s; syntax/lint pass; real native cocotb **2/2 assertion failures** (`expected output 1, got 2`), make exit 2.
- All declared inputs identical except mutated `src/project.v`; normal RTL unchanged. Tests, tb, Makefile, manifest and lock identical.
- Terminal jobs/readiness checked, not async acceptance. Positive job `53036270-03f4-43a5-b6c1-1627518ecb10`, negative `3e709f05-ef5d-4f0d-aae7-e67bcbda8a67`.
- Positive run `fea8fa02e12d9532073f09c8c2228fdc6bfc0b17aafd010ac5a3b0ec6cf28f1d`, negative `ce375c0b9a6425561f62c243df7e12d612ade524f05acaeb9b8463ad0dcbf895`. Both artifact exports and integrity verification pass.

Evidence paths:
- `evidence/G0/g004-positive-2026-10-15/`
- `evidence/G0/g004-negative-2026-10-15/`
- `evidence/G0/g004-mutant-source-2026-10-15/`
- `evidence/G0/g004-mutation-check.json`
- `evidence/G0/g004-native-tool-provenance.json`
- `evidence/G0/g004-script-validation.log`

Each run has logs/XML/native execution/exit code/tool paths+hashes+versions/container identity and a complete `bundle/`. Waveforms are in the bundle even though *.vcd and hidden .chipsim are Git ignored.

No ChipSim manifest edit needed. Host has no standalone Verilator/Yosys; pinned existing container lint verified. Sole lint waiver `-Wno-DECLFILENAME` follows TT filename convention; all other --Wall diagnostics remain fatal. G0.03 wrapper/regression names assumed intentionally. Local smoke wait chosen as 30000 ms; no design constants changed. Timeout cannot pass; retained jobs can be explicitly inspected/cancelled. G0.04 is ready for review, not human approval or full G0 completion. Parent handles Notion.
