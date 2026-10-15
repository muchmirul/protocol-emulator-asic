# Scaffold provenance and license

Project: js-challenge. RTL top: tt_um_muchmirul_js_challenge.
Local repository: /home/dev/protocol-emulator-asic.
An earlier revision was pushed on 2026-10-15. The user subsequently deleted
the GitHub repository and requested LOCAL-ONLY development first. The stale
origin configuration is historical, not permission to push or recreate it.
The existing `template` remote remains upstream, not a publication destination.
Historical manifests reflect their original state. Local GDS snapshots,
PDK/tools and generated workspaces remain outside the tracked source set.

## Origin

Based on the official TinyTapeout/ttihp-verilog-template cmos5l branch,
commit b86a2a781484bcab7ba522dc5de540086695a430. Existing Git history and official
src/, test/, docs/, info.yaml and workflow paths are preserved.
The project's Apache-2.0 LICENSE is retained unchanged from that template.
The template RTL copyright comment still says "2024 Your Name"; it is an
upstream placeholder, not a claimed project author. The upstream test's
Tiny Tapeout SPDX attribution is retained. No third-party license is replaced
or new personal copyright owner asserted in this setup.

## Local changes and limits

Changes so far: project name/top-module name, CMOS5L 6x4 allocation, pinned
flow/dependencies, local wrappers, metadata, fixture documentation and saved
evidence. G0.03 replaces the upstream adder with a locally authored 8-bit
synchronous-reset counter smoke-test fixture. Author metadata stays
"dev (local development baseline)" pending release identity confirmation.
Pin labels describe count outputs, not future protocol pins.
No instruction set, programming interface or protocol implementation is chosen.

Tool/template/PDK pins are recorded in evidence/G0/toolchain-manifest.json;
that original manifest is an immutable G0.01 snapshot, not a current source
manifest. The G0.02 scaffold manifest is also a historical renamed-adder
snapshot. Current counter input hashes are in
evidence/G0/completion-2026-10-15/counter-physical/run-inputs.json; the final
completion report links their actual results. Do not rewrite historical hashes.
PDK files live outside the repository and have their own upstream licensing;
they are not relicensed or published by this project. The support-tools Git
submodule and Docker image are separately pinned dependencies.

Full CI dependency pinning and final release attribution remain release work.
A passing fixture build is not ASIC protocol correctness, electrical
characterization or independent signoff. A reviewed G0 stage is still required.

## Python banner clarification

A same-process simulator probe confirms current Python runtime 3.11.16 through
sys.version, Py_GetVersion and the loaded libpython path. Cocotb 2.0.1's banner
prints compile-time PY_VERSION from its wheel build (3.11.9), not the runtime
version. No dependency change is needed for this discrepancy. Old logs alone
cannot establish the runtime at their original timestamp. Exact probe commands
and output are in evidence/G0/scaffold-2026-10-14/python-provenance.md.
