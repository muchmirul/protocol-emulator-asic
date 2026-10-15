# G0.03 counter evidence — 2026-10-15

Contract and run instructions: docs/g003-smoke-test.md.
Positive ChipSim job `842623ed-3c41-4d8d-af29-f93d0e4958ad`: 2 tests PASS, no failures.
Negative ChipSim job `9d2802db-72aa-4f4c-91e8-44a4ac5e3cae`: 2 expected failures,
`after rising edge: expected output 1, got 2`; simulator make exit 2.
Only the isolated counter increment changed +1 to +2; tests are byte-identical.
Normal src/project.v remains +1. Negative source/config/tests saved in negative/input/.
Positive/negative VCDs, xUnit XML, process logs and graph records are saved.
ChipSim loaded positive VCD; waveform-snapshot.txt is the initial time view,
not a visual demonstration of every transition. Actual assertions inspect pins.
Standalone template test command and CMOS5L 6x4 config regeneration also pass.
No tool versions or tile allocation changed. info.yaml clock_hz changes 0 ->
100000 for the 10us clocked fixture; this is not measured silicon timing.

Reproduce positive from repository root using the docs' ChipSim command.
Reproduce negative using the same command with
`--project evidence/G0/g003-counter-2026-10-15/negative/input`.
That folder is deliberately faulty: a failed job is the expected outcome.
Do not promote its RTL into src/ or submit it to the physical flow.
No CLI acceptance/status success is taken as proof of test execution: XML,
assertion messages and attempt process exit codes establish the actual result.

This is local-only work; no push. Earlier adder physical results do not cover
the counter. Only G0.03 fixture obligations are tested, not full REQ-008 or
REQ-021, program loading, protocols, electrical timing or silicon. AI static
review is assistance, not independent certification. Human task/gate review
and G0.02 acceptance remain open.
