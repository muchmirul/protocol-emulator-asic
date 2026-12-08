# PSAW matrix supplement — correction (2026-12-08)

**STATUS: RECORDS-ONLY CORRECTION ADDENDUM (PAPER ONLY — append-only; the supplement's
bytes are preserved; nothing implemented, nothing invoked, nothing constructed, no
fixture on disk, no per-case run directory created).** Delivered per the advisor's
disposition on the supplement at `55b26ad` (2026-12-08): the paper is verified; the
supplement is **not ready to execute** because it (1) omits retention of the first r2
stderr, (2) omits explicit recording of a missing JSON output after an invocation, and
(3) leaves the exact interpreter and arguments unresolved; and because (4) the saved
trace establishes its **recorded extent**, not uninterrupted dump coverage or
candidate timing. This correction supersedes exactly those four passages (narrow,
named — §1) with corrected text (§2); everything else in the supplement stands as
written. **No new work is authorized by this correction**: checker implementation and
all qualification runs remain on hold; no implementation authority is implied.

## 1. Supersessions (narrow, exact; all other supplement bytes preserved)

- **(a) r2 first-stderr retention** — superseded: the supplement §1 r2 first-outcome
  line ("first stdout = raw predicate rows …, rc …, verdict JSON … — or NOT RUN /
  NOT EVALUATED"). Corrected: see §2(a).
- **(b) Explicit recording of a missing verdict JSON after an invocation** —
  superseded: the supplement §1 r1 and r2 verdict-JSON field phrasing (the
  "or explicit 'absent'" / "NOT RUN / NOT EVALUATED" options), which conflated
  "invoked but no JSON written" with "not invoked". Corrected: the three distinct
  states of §2(b) apply to every tool invocation (r1 and r2) in every case.
- **(c) Exact interpreter and arguments** — superseded: the supplement §1 invocation
  lines as written with the bare `python3` (S1 invocations 1–2, and the S2/S4
  "two invocations of S1" references). Corrected: the exact command lines of §2(c),
  with the absolute interpreter path, exact cwd, and exact argument strings; the
  interpreter pin `/usr/bin/python3` (Python 3.12.3) is verified present at this
  correction.
- **(d) Saved-trace extent characterization** — superseded: the supplement §2.2(b)
  S1 disposition sentence ("full counted tail **covered — recorded as verified** …").
  Corrected: §2(d). The S1 expected outcome (PASS on the merits, T5-NA) is
  **unchanged** — the bar is not lowered and no outcome is silently changed.

## 2. Corrected text (controlling)

### 2(a) r2 first-outcome record fields (supersedes the supplement §1 r2 line)
- r2 (where run): first stdout = raw predicate rows (verbatim, retained
  `runs/<case>/r2-stdout.txt` + SHA); **first stderr (verbatim, retained
  `runs/<case>/r2-stderr.txt` + SHA — retained even when empty; an empty stderr is
  recorded as an explicit empty file with its SHA, not omitted)**; rc
  (`runs/<case>/r2-rc.txt`); verdict JSON — see the three states in §2(b) — or
  **NOT RUN** (the invocation did not happen, by design — S3, Check B; recorded as
  NOT RUN, not executed).

### 2(b) Verdict-JSON states (supersedes the supplement §1 JSON field phrasing; applies
to every tool invocation, r1 and r2, in every case)
Three distinct states, each recorded verbatim in the case's first-outcome row:
1. **WRITTEN** — the invocation wrote the verdict JSON: retained
   (`runs/<case>/r1-verdict.json` or `runs/<case>/r2-verdict.json`) + SHA.
2. **INVOKED, NO JSON** — the invocation ran (rc and stdout/stderr retained as above)
   but **no verdict JSON was written**: the absence is **explicitly recorded** in the
   case row as `verdict JSON: ABSENT (invocation rc=<rc>, no JSON written)` — a
   distinct recorded state, never inferred and never conflated with NOT RUN.
   (Expected for Check B: r1 rc1 usage/internal error writes no verdict JSON.)
3. **NOT RUN** — the invocation did not happen (by design: S3 r2; Check B r2; Check C
   both): recorded as NOT RUN; no output of any kind exists for that invocation.

### 2(c) Exact interpreter, cwd, and command lines (supersede the supplement §1
invocation lines; under an execution grant only)
- Interpreter (exact, absolute): `/usr/bin/python3` — Python 3.12.3 (verified present
  at this correction: `--version` → Python 3.12.3; `sys.executable` →
  `/usr/bin/python3`). No bare `python3`, no PATH lookup, no other interpreter.
- cwd (exact, all invocations): `/home/dev/protocol-emulator-asic-qwen`.
- Exact argument strings: `<case>` ∈ {s1, s2, s3, s4, check-b}; the case directory
  carries the case's inputs (base copies for s1; the constructed T2/T3/T4/T6 inputs
  for s2/s3/s4/check-b, each with its guard-manifest SHA) and receives the first
  outcomes. Check C has **no invocation** (guard fires before any tool — unchanged).

  r1 (where run — s1, s2, s3, s4, check-b):
  `/usr/bin/python3 evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/preflight_capture_r1.py --trace evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/trace.vcd --log evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/native.log --scenario evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/scenario.json --out evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/r1-verdict.json`
  r2 (where run — s1, s2, s4):
  `/usr/bin/python3 evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/check_gapA_d07v2_r2.py evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case> evidence/G5/d07v2-requalification-first-exec-proposal-2026-12-07/runs/<case>/r2-verdict.json --mode control`

  All other supplement content (input identities, expected first outcomes, field
  (i)/(ii)/(iii), stop semantics) is unchanged by this correction.

### 2(d) Saved-trace extent characterization (supersedes the supplement §2.2(b) S1
sentence)
- The saved B17 trace establishes its **recorded extent**: the enumerated events are
  present as recorded (9/9 drops, 2 alert events, tail 0/0/0/0/1, 1,007 markers,
  x/z extent — supplement §2.1, re-verified). It does **not** by itself establish
  **uninterrupted dump coverage** (the tool-level dump-integrity guarantee remains
  the named residual, supplement §2.2(b)) and does **not** establish **candidate
  timing** (the capture is the frozen saved control; candidate T5 C-1…C-7 remain
  NOT ADJUDICATED in every case — unchanged).
- S1 at any approved execution: the worksheet re-enumerates the recorded extent from
  the pinned files (read-only); if any required enumeration cannot be reproduced
  (observed ≠ recorded) → the affected assertion is NOT ADJUDICATED and S1 is
  flagged not execution-ready. The uninterrupted-coverage residual is either
  resolved by a retained artifact or the assertions depending on it are recorded NOT
  ADJUDICATED — S1's execution-readiness flag in supplement §6 stands (not
  execution-ready), and the S1 expected outcome (PASS on the merits, T5-NA) is
  **unchanged** — the bar is not lowered and no expected outcome is silently changed.

## 3. What stands unchanged
- Everything in the supplement not named in §1 stands as written (worksheet rows,
  evidence bindings §2.1/§2.2 except the one superseded sentence, stop boundaries
  and first-outcome retention, T4 recipe reference, pinned-tool distinction,
  execution-readiness flags, boundary/stop conditions, pins).
- The handoff record (blob `7ed858ca…` @ `1974b291`, preserved byte-for-byte), the
  erratum (`fd7d374`), the suite plan (`2791b90c`), and the correction note
  (`412cdf03`) all stand as written; the supplement's own narrow supersessions of
  handoff §5 S1 (W2 only) and correction §3 (W2 only) remain in force.
- B17 frozen at `57c21a7`; D07-v2 not installed; C3 owner-reserved; the framed STOP
  distinct; candidate T5 NOT ADJUDICATED; bounded run UNSPENT.

## 4. Boundary and stop (this correction)
- Records-only; PAPER ONLY. No checker implementation, no generated controls, no
  parser/checker invocations, no offline qualification, no simulation, no
  native/candidate runs, no hardware, no gate move, no push. No fixture, run-card,
  RTL, baseline, or tool change. `goal.complete()` not called.
- Stop on any revision/pin/writer/authority drift, or if records-only work is
  insufficient for the directed scope — in either case: no further action, report
  once.
- **Checker implementation and all qualification runs remain on hold** (advisor
  disposition); nothing in this correction is a grant.

## 5. Start state (verified before writing)
HEAD `55b26adc560a16f57602b5377cf560c03ab9fa54` (the supplement), tracked-clean;
supplement blob `7ec9925c1570d667809ec0a8c4317f418e3cab2def2feaf30e0a9340f59517b4`
unchanged; pins re-verified unchanged (trace.vcd `246e9e90f6a4…`, native.log
`1ba2ea61…`, scenario.json `d91c33d8…`, r1 `ef803601…`, r2 `79c14f98…`, tb.sv
`87174acf…` — full values in the supplement §8); interpreter pin verified
(§2(c)). Quiet sole writer; no drift.
