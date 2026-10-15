# G0.03 independent read-only review — 2026-10-15

## Scope and result

No blocking findings for the supplied G0.03 contract and Notion acceptance:
“Reset and expected pin sequence pass; an intentional pin-sequence error causes
the test to fail.” This is AI review assistance, not certification, human
acceptance, REQ-021 completion, or G0 gate approval.

Reviewed current src/project.v, test/test.py, info.yaml, chipsim.design.json,
docs/g003-smoke-test.md, supporting test/tb.v and test/Makefile, and saved
positive/negative evidence under evidence/G0/g003-counter-2026-10-15.
Read-only review; no repository edits, simulation jobs, pushes or remote actions.

## Implementation and test checks

- Same wrapper/top; 8-bit register increments modulo 256 on rising clk edges.
  Synchronous active-low reset takes priority. No initializer promises pre-reset
  count. uo_out is count; uio_out/uio_oe are constant zero.
- ui_in, uio_in and ena do not control the fixture. Tests vary them during counting.
- Test expectations derive from edge number, not internal RTL state. Assertions
  read only wrapper outputs. No count/register/internal-net introspection.
- Clock is driven by one coroutine. Each output observation follows a 5 us Timer,
  allowing RTL nonblocking assignments to settle; no same-edge sampling race found.
- Initial sampled reset/hold, falling-edge hold, full 1..255 -> 0 -> 1 sequence,
  mid-count reset before a rising edge, reset sampling/hold and restart are checked.
- uio data and enables are checked alongside every count observation.
- Metadata clock_hz=100000 matches the 10 us nominal clock period. The extra
  stopped-clock reset interval is intentional; this is not silicon timing proof.
- ChipSim requires both regression tests and declared outputs. Documents provide
  concrete commands and distinguish functional counter testing from prior physical
  adder results, protocol implementation and gate approval.

## Saved evidence verified

Positive job: 842623ed-3c41-4d8d-af29-f93d0e4958ad.
Saved status says completed/ready; attempt exit code 0; results.xml has both
named tests without failures; logs show TESTS=2 PASS=2 FAIL=0 SKIP=0.
Positive job work-copy RTL/test/tb/Makefile match current repository bytes.
Saved run record reports regression:tests and regression:outputs pass.

Negative job: 9d2802db-72aa-4f4c-91e8-44a4ac5e3cae.
Saved status says failed/not ready; attempt exit code 2. Both named tests have
AssertionError in results.xml: “after rising edge: expected output 1, got 2”.
Logs show successful compile and simulator startup, then actual pin assertion
failures (TESTS=2 PASS=0 FAIL=2 SKIP=0), not missing-tool/setup failure.

The isolated saved mutant differs from normal src/project.v only by increment
8'd1 -> 8'd2. Saved mutant test/test.py, test/tb.v, test/Makefile and
chipsim.design.json are byte-identical to current normal copies.
Normal source still increments by 1. Both saved VCD files are present.

SHA-256:
- Normal RTL: 3be1b6e0dbebd27bb550249f50e9344d2b538f16de46737bb0d5f3861467a22e
- Mutant RTL: fe325412e361e8b62a9cecf3b6960fa223366d068de8e8e59999f8ee52769584
- Identical normal/mutant tests: 3f99f93b90d1cac658d62eca1f095cee55ff7a1ddb489b16ad9160fa1538cebe

## Specific issues and limits

No blocking issues found. Previously reported stale README adder/remote wording
is now corrected to the counter fixture and local-only policy.
One inherited inline comment on ena in src/project.v says “always 1 when the
design is powered”; this is imprecise wrapper guidance, not circuit behavior.
The contract/docs and test deliberately ignore and vary ena, so it does not
invalidate this scoped result. Clarifying the comment is optional.

Developer-selected assumptions remain 8-bit counter, synchronous reset and
ignored ena. This is not protocol/loading/validity/reselect/power-loss testing,
formal verification, a physical rerun, timing closure or gate approval. Passing
ChipSim ready status is readiness under this narrow test policy only.
