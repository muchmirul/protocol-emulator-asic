# G2.01 completion — resumed November 9, 2026

Status: **G2.01 complete within the agreed finite scope; G2 Blocked/unpassed.**
Owner explicitly requested “finish the g2.01 then”.
This is fresh work; the old stopped campaign and its failed results are preserved.

Start with the [completion report](completion-report.md),
[requirement dispositions](requirement-disposition.json) and
[final evidence audit](completion-evidence-audit-v1.json).
The [reusable package](../../../examples/g2-evaluation-harness/validated-g201/README.md)
contains276 hash-verified source/data files. Full protocol mapping, complete-chip
integration/physical qualification and architecture selection remain later work.

## Required completion evidence

- [x] Explicit A/B/C semantics and bounded parameters, shared assumptions and observable costs/unknowns.
- [x] Corrected checker validated by positive and deliberate-corruption tests.
- [x] Direct accepted-consumption observation and independent checks, including cancellation.
- [x] Remaining selected finite A/C scalar, timer/WAIT, synchronous startup/fault and C PHASE/BYTE native coverage.
- [x] Actual 2,000,000-tick A/C watchdogs and validated watchdog checking.
- [x] Valid combined ChipSim source/signal/waveform evidence.
- [x] Final coverage/results/limits and requirement-by-requirement acceptance review.

Reuse applicable exact-source B evidence. Preserve negative outcomes. Full
baseline protocol mappings, architecture selection and complete-chip physical
signoff retain their separate work packages. No G1 numerical target is changed.

## Historical progress entries

Entries below describe their recording time; the completion report above is current.

Reviewed four-case checker validation completed: **32/32 synthetic methods passed**,
exit0, source hashes unchanged. This is checker evidence, not native DUT coverage.
Current step: integrate direct accepted-consumption checks and prepare fresh native attempts. See [project context](../../../PROJECT_CONTEXT.md) and
[work log](../../../docs/work-log.md).

## A32 finite native coverage completed — 2026-11-09T02:09:35.027713+00:00

All10 prepared finite A cases now have successful fresh producer, independent
behavioral-checker and direct consumption/VCD results: 2032 paired edges,
143 accepted-consumption pulses. This covers input-prefix variants,
timing controls, programmed fault, early static rejection, bounds rejection,
128/256-byte image boundaries and RX-prefix read/STOP cancellation. It does
not include the actual2M watchdog or full protocol mappings. Candidate/shared
RTL hashes remain unchanged. Checker/fixture integration failures are preserved;
corrections affect dependency layout, synthetic fixture completeness, initial
parameter-only VCD parsing and producer host pulses matching frozen cases.

Evidence: [A finite results](A-finite-results.json). Current step: C29 native
completion cases with the validated checker editions, then watchdog/ChipSim
and final acceptance audit. G2.01 remains In progress.

## C128 finite native coverage completed — 2026-11-09T02:21:37.820360+00:00

All29 prepared C cases have successful fresh native, independent behavioral and
direct consumption/VCD checks: 7014 paired edges and 130 accepted pulses.
Coverage includes SCALAR, resident PHASE/BYTE, origins/gates/deadlines, repeated
capture, routes/open-drain/old-state behavior, committed RX-prefix cancellation,
static/bounds rejection and capacity boundaries. The one failed resident-helper
import attempt is retained; preserving the complete sibling checker layout
resolved it. Resident checker9/9 and watchdog checker31/31 synthetic tests passed.
No candidate/shared RTL or G1 numeric change. A10 and C29 finite results are
complete; actual2M watchdogs, valid linked ChipSim evidence and final audit remain.
Evidence: `evidence/G2/g201-completion-2026-11-09/C-finite-results.json`.

## 2026-11-09T02:32:39.093154+00:00 — Linked ChipSim witness passed; actual2M native assertions complete

Fresh corrected-fixture native/debug capture passed the unchanged linked validator:
511 observed signals,4124 events, all36 DUT ports match; raw/portable correspondence,
source/process identities, UI snapshots and portable-session roundtrip validated.
Evidence: `evidence/G2/g201-completion-2026-11-09/chipsim-linked-result.json`.
Only testbench EOF/whitespace handling changed after6/6 actual native fixture
format tests; candidate/program/timing/tool caps unchanged. Original failure retained.

Both A/C actual2M native runs completed2000000 oldRUN edges with zero failures
in all5 assertion groups. Original independent checker outcomes remain FAILED
because their parser rejected the initial declared-parameter VCD block. New
streaming checker validation is being prepared; native success is not yet full
independent watchdog acceptance. No simulation is rerun or old result relabeled.
