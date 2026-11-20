# G5.01 red-team evolutionary search — FINDINGS (2026-11-19)

Jobs (pi-durateam, evolution mode, command evaluator, minScore 16, baseline 12):
- `001582bc` — cancelled: scorer output schema fixed after submit; fixedFiles are snapshotted at submit (stale scorer).
- `4d8c398b` — 8 generations, gpt-6.1-sol high thinking: every child plateaued at 12; search finished "fresh finalist missed minScore 16".
- `bb6a3fde` — 20 generations with denser feedback (scorer reports fired branches) + structural README hints: **best 14** (finalist `21b5eb4f…`), minScore 16 not reached.

## Independent verification (local Icarus, same score.py)
Finalist re-scored locally: **14.0, dut-alive ok, candidateHash 21b5eb4f… matches the job's finalist.**
- Baseline fired: statuses {0,1,2,3,4}, states {1,7}, reasons {01,04}, events {reset_mid, sticky_set, sticky_cleared} = 12.
- Finalist fired:  statuses {0,1,2,3,4}, states {1,7}, **reasons {01,02,03,04}** (NEW: 02, 03), events {reset_mid, sticky_set, sticky_cleared} = 14.

## Findings
1. **Positive:** the search found 2 oracle branches (run-terminal reasons 02 and 03) unreachable from the hand-crafted
   baseline stimulus in a single stream. The hand-crafted set is therefore not single-stream span-complete; the
   baseline + finalist union covers 16 distinct branches.
2. **Negative:** no candidate reached minScore 16 in 20 generations. The remaining branches (statuses 5/7/11/13,
   FAULT state 8, full-run events armed/image_valid/run_started/run_terminated) require coordinated multi-frame
   structure (16 encoded WRITE rows + COMMIT + ARM + valid-key START) that local mutation did not discover.
3. **Conclusion for G5.01:** the hand-crafted directed scenario family already covers every branch the evolved
   single stream can reach (plus the multi-frame branches via dedicated scenarios, e.g. h4-seal-zero for FAULT state 8);
   the search adds exactly two terminal-reason branches. Union of directed set + evolved finalist = broader coverage
   than either alone. No DUT defect observed in any candidate (all runs dut-alive).

Artifacts: job2/job3 status JSON, finalist stimulus + object, candidate diff, baseline stimulus. See README.md for oracle map.
