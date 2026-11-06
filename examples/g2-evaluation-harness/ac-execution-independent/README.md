# Independent A/C scalar loaded-smoke checks

This separate Python checker observes native JSONL/VCD; it does not execute or
schedule hardware. Only the six-row scalar-smoke is supported in this revision.
Read `coverage-plan.md` for required distinguishing cases that remain untested.
No G2.01 completion, architecture/ISA choice or protocol/physical pass is implied.

Frozen independent inputs are `trace-schema.json`, `smoke-config.json`,
`smoke-expectations.json` and `programs/{a,c}-scalar-smoke.json`. Words are manually
re-encoded from the exact A/C fields, not produced by importing the DUT assembler.
A32 request1/actions7,14,21,28,35,42; C128 request1/actions19,38,57,76,95,114.
All terminal RUN edges retain decisionNow under the explicit common new-consumer
contract. That safety-bookkeeping choice is not copied from historical B64.

Workers own the passive SV emitters. The trace captures all clocks from public
clear/load/seal/arm/start through RUN,4terminal-tail clocks and16empty RX reads.
Whole capture93edges A /237edges C. Edge timestamps are settled(+1ps) so immediate
callbacks can precede the edge record without decreasing emitted time. Exact-width
four-state strings retain x/z; A record is passively zero-extended32to128. Actual
raw wires are registered for old-observation input; own release is never high by
assumption. Native VCD independently joins public clock/pin snapshots and callbacks.
Same-time delta/source-statement causality is explicitly not inferred.

Each attempt uses schema `g201-ac-execution-attempt-v1`. Required manifest fields
are explicit in `check_manifest`; source and artifact paths may be absolute or
relative to the manifest. Commands include exact argv, UTC interval, actual exit,
and hashed stdout/stderr logs. Frozen inputs precede commands. Output hash joins
are added after execution, never misrepresented as known before execution.
Cost JSON has all8categories each with a scope, all stated system unknowns null,
and `mapped_area_claim:false`; generic bits are not technology area.

Run only the project interpreter, using a frozen copy of this entire directory:

```
.venv/bin/python -m unittest discover -s FROZEN -p test_check_trace.py -v
.venv/bin/python FROZEN/check_trace.py ATTEMPT/manifest.json --output NEW/result.json
```

Unit inputs are explicitly synthetic checker-sensitivity fixtures, not additional
HDL runs. They reject wrong old endpoint, image/metadata mismatch, source/hash
mismatch, native failure, missing cost-null, removed callback and missing native
clock-tail records. A passing unit suite does not prove a native candidate.
No independent DUT rerun is authorized by this README.
