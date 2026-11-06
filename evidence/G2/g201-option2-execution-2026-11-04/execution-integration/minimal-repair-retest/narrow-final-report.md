# Minimal narrow checker repair — synthetic-only readiness

- Freeze: `/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g201-option2-20261104T021537384989Z/ac-execution-20261104T054832451649Z/minimal-repair-retest-20261104T084138113376Z/narrow/checker-freeze-20261104T084949784112Z`.
- Only live `check_defects.py` and `test_check_defects.py` changed. Checker SHA `84bcbdf904d9543942a1697036f790797363992815b3abf02ee88cd15c040696`; tests SHA `d7bfddf45158f60c9033d678bb06023aaeba5914ecb6f033258b156f80ff7703`.
- Both project-venv invocations passed all13 methods, including all10 fabricated complete positive manifests. Original9 methods remain unchanged; four focused methods added. Exact argv, cwd, stdout/stderr and exit0 receipts are included. **These are not HDL/native results.**

## Narrow expectation repair

First synchronous-clear edge may have PRE `clear=1,RUNx`; only that uninitialized PRE is exempt. First POST must be known RUN0. PRE1/Z and later off-state PRE1/X are rejected.

Immediate callbacks are retained, including time0 and four-state values. A callback may show an intermediate delta tuple; the last tuple at every timestamp must resolve and independently join end-of-timestamp native VCD. Paired settled PRE/POST resolved-wire checks, OLD raw sampling, complete callback/clock joins and width-exact X/Z preservation are unchanged. No callback is deleted or debounced. Exact simulator event-region causality is not inferred from sequence order.

Focused fabricated tests reject actual offRUN overruns, bad first-clear POST, unresolved final wires, deleted resolving successor callbacks, bad settled PRE/POST wires, wrong native VCD final tuples and missing time0 capture. The fabricated clear/drive/release callback sequence is not loaded or copied from failed DUT evidence.

## Protected evidence and authority

Exactly2 of76 prior source files change; other74 copied bytes are identical, including all cases, programs/manual images, schema, controls, profile, hardware and historical authority. Two separate current authority snapshots are added, not substituted for old bytes. The current parent Notion readback is included as metadata. All44 nonedited live files, all84 old freeze files and all38 reviewed C fault00 attempt files rehash unchanged. The failed `accepted:false` result is preserved; it was not rerun or converted to PASS.

Current root HOLD SHA `32cc2877bcbd122cf9fc32de8c1c25ac9c5b2e514539e3456aee523fb958ac3b` has empty A/C allowed cases. This readiness authorizes nothing. No DUT, preparation, assembly, HDL compile/native, tool-version or checker-on-DUT command ran. A/C need separate fresh exact reviewed grants.

Assumptions: synchronous clear, immediate four-state callback capture, unchanged ideal pull-up model and unchanged finite fixture/hardware. Constants changed: none.

No exhaustive/protocol/physical/CDC/asynchronous-reset/silicon, corrected-source native acceptance or task-completion claim. The A RX_PUSH q+1 RUN-read after earlier committed RX prefix remains outside readiness.
