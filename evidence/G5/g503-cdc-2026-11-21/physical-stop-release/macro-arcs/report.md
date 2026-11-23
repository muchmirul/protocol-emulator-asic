# Physical STOP to host-ready at the B17 macro boundary

When physical STOP falls and the host is otherwise ready, the model gives **1.54102–5.02006 ns** from the input crossing to the rising H_READY crossing across the tabulated corners and loads. The [archived RTL recovery test](../report.md) checked H_READY 1 ns after it drove STOP low. The check establishes the logical value before the next clock edge; it does not measure this delay or establish a 1 ns deadline.

| Corner | STOP falls → H_READY rises (ns) | STOP rises → H_READY falls (ns) |
|---|---:|---:|
| fast | 1.54102–2.07571 | 1.46746–1.91818 |
| typ | 2.30494–3.14236 | 2.19998–2.87156 |
| slow | 3.71136–5.02006 | 3.48703–4.60306 |

These are direct **combinational** arcs from `ui_in[6]` to `uo_out[4]`, not clock-to-output delays. STOP is active high, hence the opposite input and output directions. The two ends of each range correspond to 1 and 300 fF. The [tables](tables.json) retain all seven loads. Each model also lists STOP arcs for response data and R_VALID (`uo_out[0:3]` and `[5]`); none lists a direct STOP arc for RUNNING or ALERT (`[6:7]`). That absence does not rule out later clocked changes. An arc describes a possible transition, not a promise that an output changes on every STOP event. In particular, the recovery bench had no active reply to expose.

All 252 entries (three corners × six outputs × two directions × seven loads) are 50%-to-50% modeled gate delays across the **macro**, with load as the table axis. They do not include a selector, installed pads, package, board, or a host receiver threshold. They do not time protocol `uio_oe`, guarantee parser acceptance on the first low edge, or qualify the host setup/hold contract. The 15 ns output budget from a *generating rising clock edge* is not a STOP-to-ready deadline.

**Reproduce:** from this directory, `python3 -B extract.py | cmp - tables.json`. The extractor checks the three [model identities](../../host-output-budget/inputs.json), units, thresholds, timing sense and load grid. The [original extractor error](extractor-first-failure.txt) was a whitespace assumption in parsing the Liberty time unit, not a design failure. The corrected extractor preserves that unit check. No new simulation, STA or hardware run; no change to B17, constants or constraints. G5.03 remains open.
