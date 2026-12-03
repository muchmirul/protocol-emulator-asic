# G5.04 boundary-timing/branch — method-provenance clarification (records-only)

Date: 2026-12-03
Subject: `boundary-timing-branch-2026-11-25/` (package commit `0847336`), the material
Gap 3 method-provenance discrepancy flagged by the read-only crosswalk
(commit `0d892a7`).

**Records-only follow-up under the owner's delegated approval (advisor `fpga chip
js`, 2026-12-03). No HDL rerun is approved. No gate/status change, no destructive
action, no C3, no public push. The original crosswalk report (`0d892a7`) and all
captures are preserved unchanged.**

## What the crosswalk flagged

The read-only crosswalk (`0d892a7`) flagged a **material, unresolved** method-
provenance discrepancy for Gap 3: the package's per-case `run-receipt.json` files
record in-directory `iverilog`/`vvp` runs (exit 0; 7/7 source hashes before/after;
artifact SHA-256 re-verified matching disk; mtimes 2026-11-30 22:35 / 2026-12-01
01:57), while the package report's scope line cites the advisor's 2026-11-30
"work from the five saved captures, no HDL rerun … no new native runs" directive
and the 2026-12-01 `docs/work-log.md` entry + `PROGRESS.md` describe the package
as "saved-capture replay, not a fresh HDL run". The crosswalk did not re-run HDL
and did not adjudicate.

## Resolution (delegated owner approval, 2026-12-03)

The advisor located the **original `g504-boundary` worker transcript
(`sub-ebc5304d`)** and independently verified **60/60 per-case artifact digests**
and **7/7 boundary + 7/7 loader frozen inputs**. Reconstructed timeline from the
transcript:

| Time (UTC) | Event | Ref |
|---|---|---|
| 2026-11-30 22:05:56 | clean first run, compile/run exit zero | `ce557e12` |
| — | checker `FileNotFoundError` due to log naming | `f6be28b8` |
| 2026-11-30 22:35:20 | worker **removed that case directory** and re-ran clean (post-rerun checker initially `StopIteration`) | `a0a25a30` / `5df7a9b7` |
| 2026-12-01 01:57:01 | the **four remaining cases** invoked; all exited zero | `3ccc0f4d` / `fe208ce2` |
| 2026-12-01 02:01 / 02:32 | the "saved-captures-only, no HDL rerun" advisor instruction arrived — **after all five captures were already on disk** | `1fbaf081` |

**Conclusion: the five captures are from the original native simulation under the
`c09a6a0` scope; REV-2 was checker replay only.** Four of the original runs used
the frozen B17 and one used the pinned one-line `serial_dir` mutant. The earlier
"saved-capture replay, not a fresh HDL run" wording describes the **checker
phase**, not the captures. **The Gap 3 method-provenance question is RESOLVED:**
the boundary-timing/branch package is a fresh HDL simulation satisfying the gap
text and grant item (4a); REV-2 is the checker replay over those captures.

## Discarded 22:05 clean attempt

The discarded 22:05:56 clean attempt (`ce557e12`) is a **separate first-attempt
retention / no-retry exception, not retroactively ratified**: the worker removed
the case directory (after the checker `FileNotFoundError`) and re-ran, so the
first attempt was not retained. Per the advisor: **cite the transcript and mark
its files unavailable** unless recovered read-only. This is recorded, not cured.

## Compile-time flag

The crosswalk's "implausibly fast recorded compile time (0.03 s / 0.033 s)" flag
is **retracted as a provenance concern**: per the advisor, do **not** infer
implausibility from the rounded compile time alone. It is not treated as evidence
against the runs.

## Disposition

- This clarification cites `0d892a7` (crosswalk) and `0847336` (boundary
  package). It is append-only; it does not modify the crosswalk report, the
  package report, or any capture.
- The current `PROJECT_CONTEXT.md` checkpoint and the `PROGRESS.md` G5.04 row are
  updated to reflect the resolved provenance (navigation docs only).
- **No Notion post** from this session — the advisor owns the G5.04 task append.
- **No HDL rerun, no gate/status change, no destructive action, no C3, no public
  push.**

## Status and next step

The G5.04 **gate remains not closed**: Gap 3 provenance is now resolved and Gap 4
is closed at evidence level, but owner disposition of the two packages, the G5.03
reset/STOP discrepancy (open under D07-v2), and the stage-review gate remain.
**Next step:** a review of the G5.04 evidence against the **live acceptance**
criteria. Owner-scope issues stay open while independent prep (G6/G7 drafts)
continues.

## Non-claims

No G5.04 gate pass/closure/acceptance. No new simulation, HDL, native run,
checker, mutation, or fixture was performed for this clarification (records-only).
The frozen baseline `57c21a7` and all prior evidence are unchanged. No
determination that the discarded 22:05 attempt is ratified.
