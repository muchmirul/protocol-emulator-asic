# Independent A32/C128 initial scalar smoke review

Both initial loaded scalar smokes pass the exact frozen independent v2 checker.
This is not architecture adoption, broad A/C coverage, or G2 acceptance.

| Branch | Accepted native attempt | Paired clocks | Checker exit/checks | Accepted RUN action ticks |
| --- | --- | ---: | --- | --- |
| A32 | `A-smoke-20261104T060657988500Z` | 93 | 0 / 21,562 | 7,14,21,28,35,42 |
| C128 | `smoke-20261104T061101047901Z` | 237 | 0 / 54,205 | 19,38,57,76,95,114 |

- A audit: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/audit-A32-20261104T060935970015Z`
- C audit: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/audit-C128-20261104T061202344358Z`
- Each audit retains the observed input manifest, exact independent checker command,
  actual log/exit, result, full interface join, and declared-Q inventory.
- Frozen checker: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/checker-freeze-v2-20261104T060423824439Z/sources/check_trace.py`
- Checker SHA256: `590ef2675d6bd745d76d6f641c0c8ef70e2e31990f031af17287fefb7e81ff83`
- Exact source/artifact/trace/VCD/image identities and earlier failures are linked in
  `initial-scalar-smoke-review.json`.

## What these attempts establish

Public bytewise image/TX load, seal, ARM, START; complete old held records before
execution; byte fetch response/assembly ordering; one held record; automatic TX
response while image fetch runs; OLD A6 TX_LOAD; OLD MSB DRIVE=1; independent
SHIFT_ONE to4D while Driven stays1; real routed push-pull P0 transition; ordinary
END reason01 with decisionNow A42/C114; actual output release; fixed four-edge
terminal tail and all16 public empty RX reads. Immediate callbacks join unmodified
native VCD public values at every timestamp, including actual time0 unknowns.
Registered observation samples actual old resolved wires.

All79 common trace fields match frozen widths and meanings. C has21 additional
fields whose frozen mapping and widths were checked. A has17 callback rows and C15.
PC is the actual byte-address register: A0,4,..20; C0,16,..80. No row-index state or
unknown-to-zero substitution was introduced. All consumed frozen source hashes match.

## Costs and limits

Read-only actual declared nonarray Q: A173+85+62+38=358; C226+189+62+38=515.
Both include actual fetch diagnostic Q and duplicated armed/payload RX capacity.
Image arrays are1024/2048 bits for128/256-byte variants; TX/RX arrays128 bits each.
Only128-byte variants ran here. Inventories are not synthesis/physical area.
Whole-host, conditioning, asynchronous safety, area, delay, power and qualification
remain unknown (`null`), not zero.

No WAIT/due/L/branch, static13/bounds14 priority, STOP/fault/watchdog, RX-prefix,
PHASE/BYTE, OD/XZ/subclock, protocol timing, asynchronous reset/safety or physical
coverage is claimed. Eight synthetic Python checker unit methods are sensitivity
tests, not HDL coverage. Independent worker executed no DUT compile/simulation.

## Preserved corrections and failures

v1 checker mistakenly treated actual PC as row index. A source audit caught this
before accepted native builds. v1 remains immutable; v2 clarified PC and row lookup.
Images, operation semantics, and action ticks did not change. The explicit fixture
terminal decisionNow contract supersedes the original independent brief's B-derived
premise; no G1 constant changed.

A060254 assembly-only superseded bundle, A060500 compile4 syntax failure,
A060517 provenance/capture failure, and C060957 capture/bookkeeping failure remain
unchanged. Fresh attempt bundles fixed authority basename collisions, unfinished
checker-command self-reference, and absent initial public callback. These fixes did
not change DUT behavior or expected results.

No constants were changed. No expanded cases were run by this worker. Broader
coverage remains open in the frozen coverage plan.
