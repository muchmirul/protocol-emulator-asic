# G2.01 minimal HDL model review evidence — 2026-10-20

Owner request: implement it and let me review. This is isolated model/interface
proposal progress, not a full candidate, common protocol evaluator or G2 pass.

- Model/interface/independent TB: `examples/g2-control-model/`.
- Final runs: its `runs/review-03`, stock `runs/case-00-03` through `case-14-03`.
- Intentional deadline counterexample: `runs/missed-target-03` (failed atedge3).
- checks.json: hashes, actual scoped results, assumptions, omissions/preservation.
- semantics-review.md: independent static AI review, not executable proof.
- state-inventory.md:253 RTL stored bits, not mapped total cost or area.
- notion-task-readback.txt: current task progress/properties checked unchanged.

Earlier `*-01` failed VCD captures and intermediate `*-02` snapshots remain.
Final -03 sources are identical to authored model/TB. Duplicate fixture dump
addition during concurrent handoff removed; no model/check relaxation.
Review is pending. No formal/synthesis/physical or protocol qualification.
No active ASIC/G1 numeric change, archived CPU import, candidate/scope decision,
public commit/push/release or ChipSim implementation change.
