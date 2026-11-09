# G2 connected chip model exploration

## Current checkpoint — November9,2026

G2.01 is **Done within its agreed finite scope**. A10/C29 short native cases,
actual2M watchdogs for both, qualified A scalar reuse, retained B evidence,
selected PHASE/BYTE and accepted-consumption checks and a new valid linked
ChipSim witness are complete. Use the [completion report](../../evidence/G2/g201-completion-2026-11-09/completion-report.md)
and [current project progress](../../docs/project-progress.md). G2 remains
Blocked/unpassed; full mappings, feasibility and architecture selection remain
unfinished. Older checkpoints below retain their original source/capture cutoffs;
the new witness does not repair or relabel the old invalid capture.

Status: modeling in progress; no architecture or circuit implementation accepted.
Authority: [owner-adopted model-first rules](https://www.notion.so/3fdc71b601838188b94dd4a0235247f6), G2.01 and approved G1 contracts.

The completed UART/SPI/I2C similarity study is an input, not repeated here.
Proposed connected paths are reviewed before executable modeling. SystemVerilog
is authoritative; supported connected views are derived with the new ChipSim
HDL importer. Full native HDL is required for unsupported memory, asynchronous
reset/isolation and resolved bus behavior. Connected rule coverage is not
protocol proof, physical timing or whole-design equivalence.

Use the explicit local feature implementation, not the older PATH installation:
`node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs`.
Feature source revision at work start: `35ba254382ed9fa579efc2ee11fe087fcfe8a8c9`.
No branch switch, tool installation or public release was performed.

This directory is separate from active `src/project.v`, which remains the G0
counter fixture. No archived CPU code/ISA is an input. Experimental widths,
latencies and controls are labeled model choices, not approved ASIC resources.

Current evidence/artifacts:
`/home/dev/.prime/agent/session-artifacts/01a14fa4-df3d-76d3-a671-04fdb3acd10e/g2-execution-2026-10-30/`.

## All-three execution progress checkpoint — 2026-11-04

Owner selected option 2: G2.01 remains open until A, B and C are each executable
and tested. B64 now has 25 focused loaded-image native cases, including two
actual 2,000,000-tick watchdog runs. A/C offline assemblers, isolated serial
payload, pins and scalar decode have bounded passing evidence; those components
are **not loaded A/C execution**. Separate finite A/C consumers now each pass an
independently checked six-row loaded scalar smoke: A93 paired edges/21,562 checks,
C237 paired edges/54,205 checks. These are six scalar OPs and128-byte images only;
all24-OP/composition and C PHASE/BYTE evidence remain open. A read-only source review found two real
A/C defects outside those old-source smokes: RUN RX-read veto and invalid FAULT
reason arbitration. Narrow supervisor fixes are authored but untested. Freeze
independent regressions and rerun the initial smoke on each corrected revision;
never aggregate different hardware revisions as one tested image. Read the
[initial scalar review](../../evidence/G2/g201-option2-execution-2026-11-04/reports/initial-scalar-smoke-review.md).
Earlier failures remain. A19 expanded diagnostic attempts ran without the required
independent freeze/root go and receive no acceptance credit. Expanded DUT
execution is held until independent readiness and exact new-run authorization.
The whole-B audit found missing advertised DATA/BRANCH/WAIT_ORIGIN/terminal/raw
legality execution; a compact supplement is being prepared, not yet executed.
Both owner runtime decisions are now recorded: C ORIGIN0 faults on the first edge after a
missed event/end even while gated; known static-invalid A/C resident rows reject
immediately, including before armed D. Dynamic guards remain eligible-edge.
Fault guards/global veto precede commit; observe the resulting state afterward
without removing paired pre/post evidence or immediate pin callbacks. See the
[owner decision record](../../evidence/G2/g201-option2-execution-2026-11-04/owner-C-origin0-decision.md).
No final member, winner or G1 change.

Discoverable report copies, original-run pointers, retained failures and hashes:
[`g201-option2-execution-2026-11-04`](../../evidence/G2/g201-option2-execution-2026-11-04/README.md).
Component fixture clocks and storage counts are not whole-system timing/area.
Native evidence does not repair the invalid ChipSim combined capture.

## First bounded model: `g2_serial_slice.sv`

Experimental state: one 8-bit Shift and one 1-bit held Driven. These are proposed
sharing resources, not approved ASIC allocations. Same-edge drive reads the old
Shift endpoint; no payload/new-shift bypass exists. Load+shift conflicts hold
both state elements; a full candidate must route that conflict through safety
before any external side effect. Synchronous clear is not chip reset release.

New ChipSim imported actual Yosys connections from this authoritative HDL.
`serial-import-01` retained its inconclusive original correspondence (23-bit
domain, above automatic enumeration limit). `serial-import-02` used 2,432
explicit cases and passed original-HDL correspondence, labeled simulation-only.
BDD complete-scoped-proof covers rule completeness, not protocol correctness.

A separate native recording (`serial-lifetime-01`) sends A6 while accumulating
3D in reused positions; output holds while the shared byte shifts. Independent
observation checks passed. This short schedule is a component lifetime check,
not a qualified SPI waveform. Independently authored checks passed 557,056 one-edge cases and 4,352
multi-edge sequences (1,917,185 assertions); two deliberately wrong new-value
expectations fail as intended. Arbitrary-state injection is restricted to unit
checks; the multi-edge sequences use only public component ports. No complete baseline, timing or area claim follows.

Review connected original-HDL correspondence:

```sh
node /home/dev/chipsim-sync-20261027/scripts/chipsim.mjs --circuit \
  /home/dev/protocol-emulator-asic/evidence/G2/g201-connected-model-2026-10-30/serial-import-02/connected/circuit.json
```

`O` selects connected inspection, `t/e/o` select static/probe/native modes,
`s` shows authoritative source, `1` shows waves. Correspondence recordings use
explicit arbitrary-state injection **only in their verification harness**; they
are not normal protocol executions. `serial-lifetime-01` has no state injection.

## Loaded-image fetch primitive

`g2_record_fetch.sv` is the next bounded SystemVerilog model: actual ordered
byte writes, finite 128/256-byte image, one synchronous byte-read response,
next-edge assembly into one held 4/8/16-byte record. It is not a complete candidate,
G1 host/COMMIT, reset-release or safety implementation. Invalid array/record data
is intentionally uninitialized; it cannot be imported by connected-v1. Use native
HDL for this boundary rather than fake initialization.

All six independent native variants passed 24,126 edges / 847,062 comparisons.
Six deliberately wrong latency expectations failed at the intended edge. The
contract, independent checker/results, source review and retained failures are in
`../../evidence/G2/g201-connected-model-2026-10-30/`. Same-edge consumer effects
must use `reject_now`; a registered error alone is too late. No protocol/physical
or G2 acceptance follows. Candidate loaded execution and official mapped cost
experiments are the next composition steps.
