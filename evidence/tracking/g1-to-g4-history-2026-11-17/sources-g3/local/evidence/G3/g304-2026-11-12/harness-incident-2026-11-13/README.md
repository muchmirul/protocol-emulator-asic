# Harness incident record (G3.04 close-out worker, 2026-11-13)

## What this directory is
Byte-exact preservation of the g304 `common/` harness as found at
2026-11-13 (post-breakage, "round-2" state), plus the diff against the
pristine G3.01 harness, and the last (broken) pins family results.
Kept for the incident section of docs/g304-results-v1.0.md. The active
harness was then reverted per the G3.04 close-out brief (parent decision).

## Files
- round2-gen_tb.py, round2-run_case.py, round2-run_dir.py, round2-README.md
  : the g304 common/ files exactly as found (round-2 state).
- diff-g301-clean-vs-round2.txt
  : `diff -u` of evidence/G3/g301-2026-11-10/common/{gen_tb.py,run_case.py}
    vs the round-2 files (run_dir.py / README.md were already identical).
- pins-round2-run-2026-11-13T2056/
  : pins/summary.json + summary.md + per-case verdict.json from the
    2026-11-13 20:56 pins re-run (5/9; probe/pin_term failures caused by
    the round-2 "embedded probe" check).

## Timeline (from file mtimes; PROGRESS.md date labels are unreliable)
- 11-12 13:24  g304 common/ created as exact copy of g301 common/
  (README.md + run_dir.py mtimes still 11-12 13:24 = copy time; g301 files
  are git-tracked and match HEAD exactly).
- before 11-13 07:55  "round-1" extension already in gen_tb.py:
  host op `set_config`, `at`/`at_rt` probes with pin_value/pin_oe/raw in
  PROBE lines, PINSTATE pre/term/term2 $display lines; run_case.py parses
  PINSTATE + pinstates in verdict (present in the 11:16 timer verdicts).
  The OLD 40-case set's first-pass 40/40 green was achieved under THIS
  harness (PROGRESS.md: "harness extended ... 40-case set designed &
  generated ... FIRST-PASS (post-fix): ... 40/40 GREEN").
- 11-13 07:55 / 11:16 / 17:32  gate (3/3), timer (15/15), buffer (13/13)
  family runs — round-1 harness (their tb.sv contain PINSTATE lines;
  their specs use only clean-harness features).
- 11-13 18:41  gen_tb.py "round-2" edit: added host op `set_entry`.
- 11-13 20:04  run_case.py "round-2" edit: added the EMBEDDED PROBE check
  (treats the spec's top-level `probe` list as EXPECTED values) +
  pin_pre/pin_term/pin_term2 expect checks.
- 11-13 20:56  pins family regenerated with g304-gen.py (as modified
  20:29) and re-run under round-2 harness -> 5/9 (probe: want 2 got 1 on
  p05-p08; the wait loop exits before the probe at the terminal tick can
  fire, so a probe entry whose expected instant coincides with the fault
  tick can never be observed; p08 additionally mismatches pin_oe/raw on
  the probe that did fire).
- 11-13 21:09  f-pin (new-generation, DISCARDED per parent decision) 2/9.
- worker died; this close-out session resumed.

## Consequence for the revert
The parent brief assumed g304 common/ was identical to the g301 copies
"before the breakage". That is true only for run_dir.py / README.md: the
round-1 extension predates the breakage and is REQUIRED by the old pin
cases (p01/p09 host op `set_config`; p02/p03/p05/p06/p07/p08 `at_rt`
probes with embedded pin expects). The g301 clean harness cannot run those
cases: `set_config` renders as a literal "None" SV line (iverilog error),
`at_rt`-only probes raise KeyError 'at' in gen_tb.py, and PINSTATE-based
pin expectations (pin_pre/pin_term) are silently unenforced.
See the flag sent to the parent 2026-11-13 for the options.

## Round-1 / round-2 delta (exact, per parent decision 2026-11-14)

Parent decision: Option A — restore the round-1 harness state. Dropped
round-2 additions (diff-round2-vs-round1-restored.txt, 2361 bytes):

- gen_tb.py: the `set_entry` host-op branch in render_step (2 lines).
- run_case.py: the "embedded probe" check block (22 lines) that treated
  the spec's top-level `probe` list as EXPECTED values (the breakage that
  produced the 5/9 pins result at 20:56).

Kept round-1 additions (diff-g301-clean-vs-round1-restored.txt, 7282 bytes
of diff): host op `set_config`; `at`/`at_rt` probes; pin_value/pin_oe/raw
appended to PROBE $display lines (emitted, NOT checked); PINSTATE
pre/term/term2 $display lines; run_case PINSTATE parse + pinstates in
verdict; pin_pre/pin_term/pin_term2 expect checks; pin_value/pin_oe/raw
checks inside expect.probe entries.

Active common/ after restore: gen_tb.py 11207 bytes (sha256
cde5dac7a1af4447...), run_case.py 9836 bytes (sha256
b9c8f342bd44d64e...), run_dir.py/README.md byte-identical to g301,
dut/ byte-identical to g301 (frozen, untouched).
Staged copy used for the restore: harness-incident-2026-11-13/
round1-reconstructed/common/ (smoke-verified 9/9 on the pin cases in a
scratch tree before activation).
