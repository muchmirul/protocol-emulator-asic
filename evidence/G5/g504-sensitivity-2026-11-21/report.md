# G5.04 — Checker sensitivity and coverage holes

**G504-20261121-checker-sensitivity · 2026-11-21T03:23:40Z · OPEN.** Live task depends on G5.01. Scope: checker-only evidence and requalification of three **retained** G5.01 fault-injection pairs, against the frozen B17 baseline `57c21a7`. No fresh DUT mutation, HDL simulation, held-out selection, or release decision. All inputs were read-only; mutated log copies and checker-generated records went to scratch directories. [Independent review](independent-review.md) is additional AI review, not certification.

## Results

- Both clean controls in [results.json](out/results.json) passed. Eight single-record observation changes were rejected by the old checker or the supplemental budget cross-check: over-budget with explicit fail flag, stale pass flag, wrong opcode limit, duplicate budget index, changed I²C terminal reason, changed I²C ACK/NACK observation, changed captured byte, and image-valid incorrectly set after a failed COMMIT. The old checker missed the stale flag, wrong limit and duplicate index; those are checker defects, not observed DUT failures. The wave fixture is an exact copy of the small retained G4.03 trace: its SHA-256 matches the existing regeneration receipt.
- The separate [review replay](out/independent-review-replay.log) rejected a B17 STATUS tick difference (676→677), wrong terminal reason, wrong CAP byte and incorrect image-valid flag. The G4.05 interior timing contrast caught a +1 row delta with the terminal unchanged; it is a synthetic contrast, not a new DUT execution or proof of branch coverage.
- [Retained budget scan](out/retained-budgets.json): 149/149 G5.01 log sets, **42,720** reported budget records, no numeric, opcode-limit, order or consistency violations. This corrects the checker blind spot for the retained data, not the measurement method or external pad timing. The counter is G4/G5's *additional edges after the initial sample*, not an absolute pin-latency measurement. The first scan included a seeds-only fixture and stopped before producing results; the corrected scan excludes just that fixture and fails if a real log is missing.
- All **3/3 retained clean/negative-control pairs** met their named diagnostic checks: F1 shifted peer changed exact terminal ticks, F2 removed COMMIT-failure trap changed FAULT state, F3 broken START dispatch changed accepted run count and completion. The old \`must_detect\` verdict alone is unreliable: a clean F2 log with only the annotation added produced \`pass: true\` alongside “NOT detected.” This evidence pack separately requires a clean run and specific deviations. Its F2 control rejects both the clean log and a synthetic unrelated error. These checks do not rewrite the historical G5.01 checker or its verdicts.

## Remaining coverage and closure boundary

| Gap | Needed evidence |
|---|---|
| Raw timing and branch path | Add a real boundary timing injection and a branch-outcome/path injection with an independent pin/row assertion, not just an edited reason or terminal. Preserve clean and mutant identities and restore the qualified source. |
| Data | A substituted CAP byte tests the comparator, not an end-to-end DUT data mutation. Check exact READ_RX length/contents and capture counts, and independently recompute CRC from raw bytes where a raw wire claim is made. |
| Loader / stop safety | F2 proves a retained trap-control pair, not all validity paths. Add clean/invalid image controls across invalidation, reset/deselect, and illegal start. G5.03 reset/STOP discrepancy remains open. |
| Coverage misclassification | Treat peer-uncontrollable SPI CS boundaries and unpinned arbitrary PHASE lengths as limited/deferred, not globally unreachable. G5.01 parses but does not fully assert START/STOP/stretch order/count and checks only selected STATUS fields. |

Historical G5.01 F1–F3 remain useful under the stricter named checks. They do not satisfy all G5.04 acceptance categories by themselves. Review the supplemental checks and finish the missing scoped DUT/peer cases before asking for G5.04 disposition. Until then G5.05 and held-out selection are not advanced.

**Reproduction** (from the repo root, Python 3.12.3; no new HDL execution):

\`\`\`sh
python3 -B evidence/G5/g504-sensitivity-2026-11-21/run_checker_sensitivity.py /tmp/g504-results
python3 -B evidence/G5/g504-sensitivity-2026-11-21/scan_g501_budgets.py
python3 -B evidence/G5/g504-sensitivity-2026-11-21/replay_independent_review.py
\`\`\`

The first script retains patches in the supplied output directory. No design/contract constants changed and no heavy runs were restarted.
