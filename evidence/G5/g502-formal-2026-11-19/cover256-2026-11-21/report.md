# G5.02 — 256-byte core diagnostic cover witnesses

**G502-20261121-core256-covers · 2026-11-21T04:40:10Z · OPEN.** Frozen `baseline-hw-v0.1` at `57c21a7`. New observation-only derivative, no edit to the archived formal sources or frozen hardware. No formal solve or safety proof was run.

## Configuration, export and reproduction

The new [wrapper](properties_256.sv) sets `IMAGE_BYTES=256`; resolved Yosys parameters confirm `STORE_BYTES=256` in fetch and scalar decode and `RECORD_BYTES=16`. This matches B17's **core capacity**, not its host, loader, clock/selection logic or pads. All five frozen source identities are checked; the tapped variant hash is pinned and its four companions exactly match frozen sources. [Result receipt](results.json) binds source, fixture, bench and BTOR export hashes. The export has eight one-bit cover outputs, 18 `bad` records (the duplicate assertion adds no independent property), 23 named and 266 anonymous inputs, 7,134 states, 4,756 explicit initializations and 2,378 states without them. The previously mapped 128-byte operand IDs and initialization assumptions cannot be copied to this variant. The BTOR file is reproduced in scratch and is not started as a solver job. In particular, do not add constraints and assume the current custom engine enforces them.

From the repository root, `python3 -B evidence/G5/g502-formal-2026-11-19/cover256-2026-11-21/run_cover_256.py /tmp/<new-empty-directory>` runs the pinned assembler, Icarus 12.0 and Yosys 0.33 with 512 MiB address limits. Final simulation 0.11 s, 8,872 KiB peak RSS; elaboration 4.50 s, 102,312 KiB peak RSS. See [attempts](attempts.log) and [native log](native.log). Asserts are disabled in Icarus; these are explicit witness checks, not runs of the legacy assertion set.

## Directed witness results

Drive synchronous clear before each independent scenario; load and seal all 256 bytes via core input ports, initialize the TX prefix, arm, and start at row 7. Rows 8–15 exercise addresses unavailable in the old 128-byte instance. Scenario 0 transmits/receives a byte, holds in a bounded WAIT, then completes at row 15. Separate scenarios 1 and 2 check sampled core STOP and a sampled RUN reject. Two instances (wrapper + frozen reference core, renamed for linking) share the same stimulus and match across 13 outputs at the sampled points, with RX payload compared only when valid. Explicit terminal, drive-low, byte and load checks guard against both instances merely agreeing on an unintended result. This is directed identity corroboration only.

| Exact historical cover output | Scenario | Completed clock edges, sample phase | RUN ticks | What this witness means |
|---|---:|---|---:|---|
| `cv_valid_o` | 0 | 261 pre | 0 | START accepted on ensuing edge; RUN and configured drive-low observed. |
| `cv_oe_o` | 0 | 262 post | 0 | Same-bit OD drive-low on pin 1 witnessed by the bench; predicate itself need not require the same bit. |
| `cv_bounds_o` | 0 | 643 post | 381 | TX consumed and RX count committed in the same run; checked counts 1/1, not every storage path. |
| `cv_watch_o` | 0 | 1263 post | 1001 | RUN with count 1,001; not watchdog expiry. |
| `cv_state2_o` | 0 | 1382 post | 1120 | New DONE with reason 01 after release of the WAIT and execution at row 15. |
| `cv_state3_o` | 1 | 1645 pre | 0 | Core STOP is sampled in RUN; ensuing !RUN/OE=0, reason 03. |
| `cv_stop_o` | 2 | 1908 pre | 0 | Core reject level before the edge sampling a deliberately conflicting BEGIN in RUN; no competing clear or STOP. |
| `cv_state_o` | 2 | 1909 post | 1 | New FAULT one edge after that reject witness; reason 13 and OE=0. |

A `pre` row counts edges completed before the impending positive edge; a `post` row is sampled after that edge's updates. These are **not BTOR model frames**. The original 128-byte covers and recorded bound-10 results remain intact. In particular, their only hit was an idle fault and they do not provide these witnesses.

## What remains open

The [independent review](independent-cover-review.md) explains which old properties these levels do and do not exercise. Comparisons at reset-qualified sample points do not prove all paths, legal masking of lowered undefined values, power-up state, causality for untested conflicts, or equivalence to the BTOR transition relation. `cv_watch_o` is not the 2,000,000-edge watchdog; actual watchdog and first-edge physical STOP must remain separate. `ab2` RX epoch and `as4` clear/STOP priority mismatches remain archived; `ab5` needs explicit span checks and `sp3` a corrected watchdog boundary. The wrapper leaves all original expressions intact for traceability. No changes to design constants, programs in the freeze, Notion Status, or owner decisions. The G5.02 fallback remains a proposal; G5.03 D07 and subsequent owner gates remain open.
