# G0.03 read-only review

Reviewed src/project.v, test/test.py, info.yaml, chipsim.design.json,
test/tb.v, test/Makefile, docs/g003-smoke-test.md, docs/info.md and README.md.

Acceptance supplied by parent from current Notion: “Reset and expected pin
sequence pass; an intentional pin-sequence error causes the test to fail.”
Outputs: minimal pin-output RTL, external-pin smoke test, reproducible sim command.

## Result

No blocking source or test findings for this scoped smoke-test contract.
RTL and metadata agree: 8-bit modulo-256 rising-edge count, synchronous active-low
reset, count on dedicated outputs, released bidirectional outputs, ignored inputs
and ena. Tests check settled wrapper pins, reset hold/restart, synchronous reset
behavior before an edge, all 256 count values and wrap, falling-edge hold,
input/ena variation, and zero bidirectional output data/enables.
The 10 us test period matches info.yaml clock_hz=100000.

The counter fixture and synchronous-reset choice are developer-selected assumptions,
not an implementation of REQ-008 loader/validity/reselect/recovery requirements.
Documentation accurately distinguishes these limits, simulation frequency versus
silicon timing, and prior adder physical results versus changed counter RTL.

Parent owns actual positive and mutation-negative ChipSim execution and evidence.
Static review does not establish those run outcomes. Successful acceptance requires
real assertion detection of the intentional output-sequence mutation, not tool failure.

A low-severity stale README link to the deleted GitHub tracking repository was
reported; parent confirmed it is being corrected. README counter description was
already corrected during review. No repository files edited by reviewer.
