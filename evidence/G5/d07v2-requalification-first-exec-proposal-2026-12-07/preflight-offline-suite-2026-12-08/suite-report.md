# Preflight offline suite — definition and FIRST-ATTEMPT result (2026-12-08, offline-only, advisor-delegated)

**Grant:** one bounded offline-only implementation/checkpoint at a quiet sole-writer handoff from clean `9d15368` with all pins unchanged; stop on guard/pin drift, parser crash, or unintended result, **no retry/fix under this grant**.

## Fixed offline suite (8 cases, each run exactly once)

Inputs: tool `preflight_capture.py` (SHA-256 `1b5305f93adfe0c327df92ce9a96eb7401de114bf95a40dbd099abeb54835d49`); scenario = pinned capture `scenario.json` (`d91c33d8…`) for all cases; trace/log per case:

| # | case | trace input | log input | required outcome |
|---|---|---|---|---|
| 1 | pos | pinned capture `trace.vcd` (`246e9e90…`) | pinned capture `native.log` (`1ba2ea61…`) | **ACCEPT** (rc 0) |
| 2 | neg-timescale | scratch `neg-timescale/trace.vcd` (`c69bc1ac…`) | pinned log | REJECT (non-1ps timescale) |
| 3 | neg-n1 | **archived** malformed N1 `derived-trace-malformed-v1.txt` (`bf803902…`, r1 qualification, commit 519f9aa) | pinned log | REJECT (backward time) |
| 4 | neg-xz-interrupt | scratch `neg-xz-interrupt/trace.vcd` (`d75ee7f6…`) | pinned log | REJECT (X/Z interruption) |
| 5 | neg-missing-init | scratch `neg-missing-init/trace.vcd` (`b28aa745…`) | pinned log | REJECT (never-known required bit) |
| 6 | neg-missing-signal | scratch `neg-missing-signal/trace.vcd` (`e997a1f4…`) | pinned log | REJECT (missing signal identity) |
| 7 | neg-log-misordered-stop | pinned trace | scratch `neg-log-misordered-stop/native.log` (`87a60ff6…`) | REJECT (misordered STOP landmark) |
| 8 | neg-log-missing-status | pinned trace | scratch `neg-log-missing-status/native.log` (`a3730e43…`) | REJECT (missing STATUS landmark) |

Negative transforms: bounded, distinctly named scratch copies under `scratch/`, each exact and recorded in `scratch/<case>/transform.json` (input/output paths + SHAs + exact operation); built by `make_negatives.py` (SHA-256 `84825b73be2c1736bcf9b1360e26d5dd42b9217f5ecf3c2ce5b8babf42938ce1`), which guards on the pinned input SHAs before transforming. No HDL/testbench/trace generation; the archived N1 is used directly (pinned, read-only).

## First-attempt result (single pass, first outputs preserved)

- **Case 1 (pos): PARSER CRASH — rc 1, no verdict.** First stdout empty; first stderr (verbatim): `ERROR: scenario unreadable: int() can't convert non-string with explicit base`. Preserved at `cases/pos/{stdout.txt, stderr.txt, rc.txt, invocation.json}`.
- **Cases 2–8: NOT RUN.** Per the grant's stop rule (parser crash → stop; no retry/fix under this grant).
- **Diagnosis (report only, no fix applied):** tool code defect in the scenario-parsing preamble (lines 234 and 240 of `preflight_capture.py` as delivered): `int(items[i]["op"], 16 if isinstance(items[i]["op"], str) else 0)` — the scenario JSON stores `op` values as JSON integers, so the expression calls `int(<int>, 0)`, which raises `TypeError` (`int() can't convert non-string with explicit base`). The crash occurs before any VCD or log check executes and is deterministic for all 8 cases (the scenario preamble runs in every case). It is a tool-code defect, **not an evidence defect**: all input pins verified unchanged; the crash did not touch the VCD/log paths.
- **Minimal fix PROPOSED (not applied; requires a new grant):** replace both occurrences with a helper `def opv(op): return int(op, 16) if isinstance(op, str) else int(op)` (two call sites: the STOP-frame and STATUS-frame checks in the scenario preamble).

## Pins (re-verified 2026-12-08 at handoff and before the suite)

HEAD `9d153687170f4eed40dbab08bfd4f7534d5bb2f2` (clean tracked tree, sole writer); capture: trace `246e9e90…`, native.log `1ba2ea61…`, scenario.json `d91c33d8…`, B17 tb.sv `87174acf…`; D07-v2 6 sources + wrapper (7/7 per `d07v2-requalification-prep-2026-12-07/pin-verification.json`); generator `bfac9365…a9d3`; scenario source `68ca51c5…70a7c57`; image `2779f088…62b402`; r2 `79c14f98…`; archived N1 `bf803902…`.

## Status

**Preflight delivered, UNVERIFIED.** The fixed offline suite is incomplete (1 of 8 cases attempted; parser crash; stopped per grant). The preflight's evidence-validity verdicts (ACCEPT/REJECT semantics) are not yet demonstrated. **Awaiting the advisor's disposition** (e.g., a new grant covering the one-helper scenario-preamble fix and the re-run of the identical fixed suite). No native action of any kind was taken; nothing in this round alters v3's no-execution boundary.
