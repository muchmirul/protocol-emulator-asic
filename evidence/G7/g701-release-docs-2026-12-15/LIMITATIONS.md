# Limitations — tt_um_g3_c128_256

> **Status: DRAFT for review (G7.01).** Consolidated limitations for the
> release verification write-up
> ([VERIFICATION.md](VERIFICATION.md)). Every item carries a repo-relative
> evidence path; estimates are labeled ESTIMATE. Scope rule: no silicon has
> been received; nothing here is a measured hardware result. A passing target
> establishes only its tested scope.

## Summary table

| id | limitation | kind |
|---|---|---|
| L1 | TX16 program deferral | image-specific structural blocker (not an impossibility proof) |
| L2 | Held-out protocol negative record (C10) | disclosure, not a claim |
| L3 | G3 sign-off gap (C11) | provenance disclosure |
| L4 | Physical screening scope | what screening does/does not cover |
| L5 | Pad/board uncharacterized; estimates only | ESTIMATE items + disclosed modeling issue |
| L6 | Recorded characteristics D1/D2 (+ s7 ALERT deviation) | accepted-with-record disclosures |
| L7 | Gate-level simulation limitations | disclosed negative + evidence-class limits |
| L8 | Internal gate-level criterion (b) unsatisfied | pending human disposition |
| L9 | Deselected-design state loss | organizer guidance; reload required |
| L10 | rst_n known-state requirement; 129 don't-care-until-written datapath bits | disclosed design position + bring-up note |

## L1 — TX16 program deferral

A separate 16-byte UART TX program (TX16) on the frozen baseline was
**deferred**, not achieved. The deferral is **image-specific**: the 16-row
image structure could not satisfy the independent receiver's strict static
preflight (first counterexample: byte 0 misdecoded under the detected-start
nominal receiver model), and re-engagement would need a different image
structure or an official-scorer run. This is **not an impossibility proof** —
the standard 16-byte TX path itself passes (C1: 16/16 TX bytes exact in the
G4.01 suite). Evidence:
`evidence/G5/g503-cdc-2026-11-21/uart-tx16-decision.md`,
`evidence/G5/g503-cdc-2026-11-21/uart-tx16-image-2026-11-25/design-f-2026-12-02/strict-static-verdict-2026-12-02.md`,
carried in
`evidence/tracking/release-input-crosswalk-2026-12-03/crosswalk.md`.

## L2 — Held-out protocol execution: qualified-negative record (C10)

No qualified held-out protocol image exists. Four candidates were studied and
all fell short: DS18B20 (qualified-negative — structural timing-budget issue),
Microwire (excluded — not sufficiently distinct from SPI), JTAG
(qualified-negative — published vector FAIL, corrected vector PASS), PS/2
(qualified but not approved — three concrete gaps). The release must disclose
this record, not omit it. Evidence:
`evidence/G5/g505-held-out-2026-11-25/status-consolidation-and-ps2-gap-triage-2026-12-09.md`
and the per-candidate records cited there. Consequence for the reprogrammability
claim (C9): it is stated with this disclosure attached and is not a demonstrated
held-out result.

## L3 — G3 provenance chain gap (C11)

G3 carries an engineering self-review PASS and recorded corrective
dispositions (CD-1/CD-2), but **owner gate acceptance and the historical
CD-1/CD-2 sign-off are not evidenced in this repository**. The receipt review
is explicit that this is not a claim that a receipt could not exist elsewhere.
The release discloses the gap. Evidence:
`evidence/tracking/g3-owner-receipt-review-2026-11-21/report.md`.
## L4 — Physical screening scope (C6): what it does and does not cover

The physical results (run `phys-d07v2-01`) are **post-route screening on the
final layout** against pinned PDK decks and static timing. They do not and
cannot establish silicon behavior.

**Covered by screening (evidence
`evidence/G6/g6-d07v2-run-20261213/reports/` +
`evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md`):**

- Static timing closure at 3 corners (fast/typical/slow): 0 setup/hold
  violations; worst setup slack 4.3313 ns (slow corner).
- Design-rule cleanliness: in-run DRC 0 errors; official precheck full
  SG13CMOS5L KLayout DRC — 332 rule categories, 0 violations.
- Layout-to-netlist connectivity: LVS "circuits match uniquely".
- Antenna rules: clean; manufacturability checks: Passed.
- Pin/boundary/layer/cell-name checks vs the official 8x4 tile definition:
  PASS (official precheck).
- Verilog syntax of the mapped netlist: clean (yowasp-yosys 0.63).

**Not covered by screening:**

- Pad and board behavior: screening I/O delays (5.0/0.0 ns) and PDK-driver /
  6 fF load assumptions are **screening assumptions, not pad/board
  qualification** (CMOS5L pad data unavailable — recorded limitation
  `D11-pad-board` in
  `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`).
- Dynamic power, silicon timing under real conditions, temperature/voltage
  excursions beyond the three STA corners, aging, and manufacturing variation
  beyond the PDK corner models.
- Board-level signal integrity, level shifting, and peer-device interaction —
  these are bring-up tasks (board plan is a separate G7 document).
- Any functional claim at gate level with timing annotation: the local
  toolchain cannot do SDF-annotated GLS (see L7).

## L5 — Pad/board uncharacterized; numbers here are estimates only

No CMOS5L silicon exists yet, so every pad/board figure is an **estimate**:

- Pad round trip **~10 ns** — ESTIMATE, from the organizers' public guidance
  (no measured silicon; recorded in `docs/work-log.md`, 2026-12-14/15 live
  page rechecks).
- Output ceiling **~66 MHz** — ESTIMATE, same source. The design's 20 MHz
  nominal clock has wide margin against both estimates, but the margin is
  against estimates, not measurements.
- Demo-board context from the same public guidance: RP2350 board clock (60 MHz
  OK), 3.3 V I/O via Pmod level shifting, 24 digital pins, no analog pads.
- Disclosed modeling issue (carried, not a run failure): the STOP
  macro-boundary setup check shows 28/42 paths over the 10 ns input budget
  offered by the adapter contract (worst 36.19862 ns). This is a
  host-macro-boundary modeling issue from the G5.03 study; the flow STA covers
  internal timing, not pad/board qualification. Evidence: limitation `D7-stop-macro-boundary`
  in `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` and
  the G5.03 records under `evidence/G5/g503-cdc-2026-11-21/`.

## L6 — Recorded characteristics from the freeze (D1/D2) and one disclosed deviation

Accepted-and-recorded characteristics of the frozen baseline
(`evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md`):

- **D1**: B17 slow-corner setup margin +3.112 ns — accepted as a recorded
  characteristic; 0 violations at 3 corners.
- **D2**: max-slew slow-corner flags 18 vs 7 expected — accepted within
  checker tolerance; no DRC violation.
- **D3**: the provisional 40% utilization objective was retired at the freeze
  (a screening objective, not a challenge pass criterion); 69.2233% recorded
  as the frozen PPA baseline (final D07-v2: 68.7%).

One disclosed deviation from the D07-v2 requalification corpus: Step 0 is
33/34 PASS with 1 disclosed deviation (s7 ALERT pin differs post-stop vs the
B17 reference; non-functional session-control difference; disposition
`D-20261214-step0-s7-accept-disclose`). Evidence: limitation `D1-s7` in
`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` and the
work-log entries cited there.
## L7 — Gate-level simulation limitations

All items below are disclosed decisions of record; evidence
`evidence/G6/gls-evidence-d07v2-2026-12-14/` (Set E) and
`evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`.

- **X-escape finding and disposition.** Gate-level attempt 1: T1
  `reset_idle_contract` FAIL with the X-monitor auto-abort at t = 1.55 us.
  Root cause: 129 datapath FF bits un-reset **by design** (record_data 104,
  arg 20, alt_row 4, data_unit.running 1); RTL control passes 6/6 on the same
  programs. Disposition `D-20261214-g605-x-finding-disposition`: **accept +
  disclose, no RTL change** — the X propagation is a simulation-semantics
  artifact, not observed silicon behavior. The negative result is preserved,
  not overwritten.
- **Evidence class: functional zero-delay GLS.** The local toolchain
  (Icarus Verilog v12.0) has no SDF back-annotation support, so **no
  SDF-annotated gate-level verdict exists or is claimed**; timing closure
  rests on 3-corner STA (worst slow 4.3313 ns) per
  `D-20261214-g605-gls-evidence-class`. An SDF subset would need an
  SDF-capable simulator.
- **Harness deviations (disclosed).** A functional cell-model variant
  (stock IHP FF models do not simulate under iverilog) and one testbench
  X-monitor edit; stock inputs untouched; full diffs and a cell unit test in
  `04-harness/` of the Set E directory. The X-monitor covers DUT pins only,
  not internal nodes.
- **CASE-3 status.** Authorized attempt: **INCONCLUSIVE / not exercised**
  (first scored run aborted on a harness assertion before the collision; the
  one-attempt grant was spent — the worker's PASS claim was not accepted).
  Run6: **outside-grant corroborating evidence only** — clean on all mappable
  observations and cycle-exact vs the RTL reference, but overflow was INFERRED
  from a preregistered proxy (original nets unmappable at the flattened
  netlist); no unconditional CASE-3/real-overflow signoff. T2-T6: **HOLD /
  NOT RUN**. Evidence:
  `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`
  (`D-20261215-case3-verdict-adjudication`) and
  `evidence/tracking/g607-case3-gls-runcard-2026-12-14/verdicts.md`.

## L8 — Internal gate-level criterion (b): unsatisfied on record

The project's own release-review protocol adopted a conditional-approval
criterion (b): "GLS passes including gate-level CASE-3". On the record as of
2026-12-15 this criterion is **not satisfied**: the attempt-1 T1 FAIL stands,
the authorized CASE-3 verdict is INCONCLUSIVE, run6 is outside-grant
corroboration, and T2-T6 were not run. The criterion awaits an **explicit
human disposition**; no decision waives it, and the release is not approved
pending that review. For context, the competition's official guidance treats
gate-level simulation as "strongly recommended", not as a pass requirement
(`docs/work-log.md`, 2026-12-14/15 organizer-page rechecks) — but the internal
criterion is held to its own standard until a human rules on it. Evidence:
`evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`
(`D-20261214-g607-request-changes` item 3; `D-20261215-case3-verdict-adjudication`
Q2) and
`evidence/G6/gls-evidence-d07v2-2026-12-14/09-decision-context.md`.

## L9 — Deselected-design state loss (organizer guidance)

Per the organizers' public Tiny Tapeout guidance (recorded in
`docs/work-log.md`): when a design is de-selected on the shuttle, it powers
down and **loses its state**; the host must reload the program image after
re-selection or reset. The design contract therefore treats every run as
following a load, and the verification suites exercise load-then-run paths
(C4/C5). This is an operational requirement for users and board software, not
a design defect.

## L10 — rst_n known-state requirement; the 129 don't-care-until-written bits

The organizers' guidance states that flops do not start at 0 on an ASIC, so
designs need `rst_n` to reach a known state. The design's disclosed position:

- **Control logic is reset by `rst_n`** and reaches a defined state; the
  reset-observation protocol and mapped-reset checks are recorded in the G5/G6
  evidence (`evidence/G6/g6-d07v2-run-20261213/` run records;
  `evidence/G6/gls-evidence-d07v2-2026-12-14/05-model-limitations.md`).
- **129 datapath FF bits are don't-care-until-written by design** (cone
  analysis of record). They are never read before the program writes them in
  normal operation; the gate-level X-escape finding (L7) is the simulation
  artifact of exactly this property. The disclosed position is unchanged: no
  RTL change; disclosure + bring-up note instead.
- **Board bring-up note (silicon-facing, limitation `D4-bringup` in
  `evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`):** for
  ~1-2 us after reset release and until the first host configuration,
  `uo_out[6:7]` (ALERT/RUNNING) and `uio_oe`/`uio_out` may be undefined; host
  software must keep bidirectional pins tri-state and ignore status outputs
  during that window.

---

*End of draft. This file and VERIFICATION.md are G7.01 drafts for review;
publication requires the pending human release review.*
