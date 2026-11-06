# Fresh A/C: bounded read-only review

**Qualified evidence only. Full narrow-case acceptance is withheld.**

- Scope: 2 scalar + 10 narrow completed cases; exact corrected A32 `0e5a6544…` / C128 `1ff81bd5…`.
- Recorded checker results: 12 accepted, 247,441 checks. These are preserved results, not new runs or a coverage measure.
- Scalar review: A 21,746 checks / 93 paired edges / 17 callbacks; C 54,767 / 237 / 15. Ordinary assembler images manually join the unchanged independent oracle (24/96 bytes, six rows). Sources, completed manifests, external prechecker bindings and public VCD/clock evidence join without mismatch.
- Narrow review: A 60,779 recorded checks / 207 paired edges / 61 callbacks; C 110,149 / 387 / 61. Fault13 priority, concrete accepted/commit cancellation, public release, tail and drain observations are supported. No checker was rerun.
- All 12 completed manifests rehash unchanged. Reviewed historical growing/prepared manifest hashes remain separate from final checker inputs. Current authority `ea08140e…` is HOLD with empty A/C grants; archived `697cfb97…` is completed-run provenance only.

## Required qualification: unused metadata versus actual raw intent

All ten frozen cases contain unqualified `expected.fault_landmark.fetch_consume:false` and `ordinary_writes:false`. Actual checker `84bcbdf904d9543942a1697036f790797363992815b3abf02ee88cd15c040696` contains **zero** occurrences of `fetch_consume`, `consume_accepted`, `ordinary_writes` or `fault_landmark`. Its real execution call is line277; concrete priority/commit/cancel assertions are lines193–232.

A literal raw-wire-low reading conflicts with **five** observations:

| Case | Fault tick | Raw consume intent | Settled accepted consume |
|---|---:|---:|---:|
| a32-runread-gpio | 7 | 1 | 0 |
| c128-fault00 | 19 | 1 | 0 |
| c128-fault01 | 19 | 1 | 0 |
| c128-fault-unused11 | 19 | 1 | 0 |
| c128-runread-gpio | 19 | 1 | 0 |

A raw expression is `g2_a32.sv:97 fetch_consume=retire_candidate&&!is_end`; cancel is independently asserted at95 and fire gated at99. C `g2_c128.sv:100 consume_record=running&&retire_intent`, with independent cancel96/veto97/fire103. Fetch cancel priority `g2_record_fetch.sv:115` precedes consume151; the registered receipt defaults0 at97 and sets1 at153.

TX terminal A tick8 / C tick20 has **PRE consume_accepted1 from the prior accepted TX_REQ**, then **POST0** under current-fault cancellation. It is not a new terminal accepted consume. No blanket PRE-low claim is made.

Independent parsing separately checks actual fire/reject/veto/reason, subordinate action_fire, payload/pin/timer state suppression, pending/fetch cancellation, terminal-inclusive elapsed, OE release, actual raw pullup/OLD observation, four-edge tail and sixteen empty off-RUN reads. It does not turn unused metadata into a tested assertion or prove every unobserved write enable absent. Exact frozen case lines, source identities/lines and per-case native/VCD observations are in the JSON.

**No silent effective-consume reinterpretation is adopted.** Reported checkerPASS stays reported. The unqualified frozen wording mismatch remains, and parent explicitly withholds full narrow-case acceptance.

## Limits and preserved history

No imports, commands, tests, checkers, assemblers or native execution were run for this review. No DUT, checker, receipt, manifest, case, constant, Q, capacity or reset policy changed. Earlier A failures/19 ineligible diagnostics, old C fault00 rejection and old C scalar missing prechecker-length limitation remain unchanged. Fresh receipts do not repair old evidence. A fresh finished command reference contains path+SHA; its separate exclusive prechecker binds exact path+SHA+bytes. C fresh prechecker and finished receipts bind all three.

Four-state/time0 callbacks are preserved. Same-time VCD joins establish only the final tuple, not intermediate delta causality. Hashes establish as-read byte consistency, not a simultaneous locked snapshot. No broader protocol/resident/residual/2M/physical/all-address qualification, winner or G2 pass is claimed. Physical/host/conditioning/asynchronous-safety unknowns remain null. HOLD remains in force.

## Immutable files

- JSON: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/fresh-AC-two-scalar-ten-narrow-qualified-readonly-review-20261104T100336390046Z.json`
- JSON SHA256: `d56b4a11874e3621c6c98e926a3e3666ebebfc6038e2daa7babeaf0cdb7c638f`
- A narrow input: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/fresh-A-five-narrow-readonly-review-20261104T095430704718Z.json` — `95af59c7bd760828200ae4baaef8f541a23048542cf62abbac1b4bd2e99663d9`
- C narrow input: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/independent/fresh-C-five-narrow-readonly-review-20261104T095826370039Z.json` — `8fe1ef35db0117522e69c9c1d3ab2bdac50306c7745c7217c5c61fedada12c7d`
