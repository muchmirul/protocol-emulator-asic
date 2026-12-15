# Verification write-up — tt_um_g3_c128_256

> **Status: DRAFT for review (G7.01).** Not published; not a gate/status change.
> This document updates the claim map drafted in
> `evidence/tracking/g701-g705-prep-draft-2026-12-03/g701-claim-map-draft.md`
> with final evidence through 2026-12-15. Every factual claim carries a
> repo-relative evidence path; anything unverifiable is marked
> VERIFICATION-PENDING; estimates are labeled ESTIMATE. Companion document:
> [LIMITATIONS.md](LIMITATIONS.md) (consolidated limitations).
>
> Scope rule used throughout: **a passing result establishes only its tested
> scope.** Each claim below states whether its evidence is simulated (RTL or
> gate-level), post-route physical screening, or an official-tool check. No
> silicon has been received; nothing in this repository is measured on
> hardware.

## 1. What is being verified

`tt_um_g3_c128_256` is an open-source general-purpose protocol emulator ASIC
(a Jane Street Protocol Emulator ASIC Challenge entry, Tiny Tapeout shuttle
ttihp27a, IHP 130 nm CMOS5L, 8x4 tiles). The design loads a program image
(256 bytes / 16 rows) through a nibble host interface and executes it as a
record stream that drives and samples the Tiny Tapeout pins, implementing
serial protocols (UART, SPI, I2C) as programmed behavior rather than fixed
function blocks. The reprogrammability of that loader/record engine is the
design's central flexibility claim.

Fixed identities (from the release manifest of record,
`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json`, v1.4,
and the precheck report
`evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md`):

| item | value |
|---|---|
| mapped netlist | `tt_um_g3_c128_256.nl.v`, sha256 `164f1be251c3836f6afb3998b87e59cf8a16250ae810f8966e216c764173dd3b` (matches the run-artifacts pin) |
| final GDS | sha256 `8bcce75fba820198cdd5666c6ea3cea9c7ccee6901e0e93a2fa6f571567dbc36`, 40,411,592 bytes (external physical-tree artifact; retrieval instructions in `evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md`) |
| die | 1724.16 x 710.64 um (8x4 tile boundary; matches the official tile size entry exactly) |
| utilization | 68.7% (`design__instance__utilization` = 0.68716, `evidence/G6/g6-d07v2-run-20261213/reports/metrics.json`) |
| placed instance area | ~1.21e6 um^2 (`design__instance__area` = 1,208,170 um^2, same metrics; includes fill/tie/decap) |
| instances | 106,883 total; 54,273 stdcell; 5,613 sequential (`sg13cmos5l_dfrbpq_1`) (same metrics + `netgen-lvs.log`) |
| frozen RTL baseline | tag `baseline-hw-v0.1` @ commit `57c21a7cb1eef068f5973191520fc33b270c0293` (`evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md`) |
| toolchain | LibreLane 3.1.0.dev3 pinned image (digest `sha256:d109140b8f17fc54f4fca998beb8124f4949404ec52e339eebd2250854a18b5a`); Icarus Verilog 12.0 for simulation; yowasp-yosys 0.63 for the precheck syntax check |
| release lineage (local repo) | `f70f42e` (release commit, manifest v1.2) -> `927c47a6` (v1.3 fix package) -> `bd018eb0` (v1.4 re-review corrections); clean-checkout sidecar 320/320 validated from its own commit |

Interface contract: nibble-based `ui_in`/`uo_out`/`uio_in`/`uio_out`/`uio_oe`
plus `ena`/`clk`/`rst_n`, documented in `docs/interfaces.md` and
`docs/operation-config-contract-v1.0-draft.md` (promoted to v1.0 at the
G4.07 freeze, content unchanged).

## 2. Verification strategy

The verification stack was built in layers, each layer checked against an
independent reference rather than against the implementation's own assumptions
(plan of record: `docs/verification-plan.md`, which requires independent pin
monitors derived from vendor/standard contracts, not copied RTL logic):

1. **RTL simulation of the core engine** (G2 connected model + golden
   programs). Execution semantics were checked against a software model and a
   measured cost model before any protocol work.
2. **Host-stack integration** (G3): the nibble host (`g303_nibble_host`)
   around the core, checked end-to-end through the pin contract.
3. **Per-protocol directed suites** (G4.01-G4.03): UART, all four SPI modes,
   and I2C at 100/400 kHz, each with an independent peripheral model and
   checker, including all-256-byte-value and framing/clock-mismatch corners.
4. **Switching and budget closure** (G4.04, G4.05): loader/STOP switching
   safety and exact cycle-budget reconciliation of every program row.
5. **Adversarial and sensitivity hardening** (G5): seeded adversarial images,
   formal checks, CDC/boundary studies, and directed loader/STOP safety on
   the frozen baseline.
6. **Physical signoff screening** (G6, run `phys-d07v2-01`): synthesis,
   place-and-route, 3-corner STA, DRC, LVS, antenna and manufacturability on
   the final layout — post-route screening, not silicon measurement.
7. **Official Tiny-Tapeout precheck** (G6.06): the organizers' own
   `precheck.py` tooling against the final GDS.
8. **Gate-level simulation** (G6.05/G6.07): functional zero-delay GLS of the
   mapped netlist with an honest negative result preserved and disclosed
   (section 4 below).

Every layer's evidence is hash-pinned per work package (a `manifest.sha256`
per evidence directory). The release-level integrity record is
`evidence/G6/g606-release-manifest-2026-12-14/release-manifest.json` (v1.4)
plus its clean-checkout sidecar and `external-artifacts.md`.

## 3. Claim map (C1-C11, updated from the 2026-12-03 draft)

Each row states the claim, the recorded verdict, the evidence of record, and
the evidence scope. The claim identities follow the draft
`evidence/tracking/g701-g705-prep-draft-2026-12-03/g701-claim-map-draft.md`
(section 2), updated with the G6 physical run, the official precheck, and the
gate-level results.

| # | claim | verdict of record | evidence scope |
|---|---|---|---|
| C1 | UART TX/RX 16-byte protocol execution | PASS 10/10 scenarios (886 frames, 0 CRC failures) | simulated (RTL) |
| C2 | SPI modes 0-3, 16 B and all-256 B | PASS 8/8 (4 modes x 16 B / 256 B) | simulated (RTL) |
| C3 | I2C 100/400 kHz write+read, NACK, repeated start, stretch, stretch-timeout, recovery | PASS 10/10 | simulated (RTL) |
| C4 | Loader/STOP switching safety | G4.04 B17 6/6 (620 CRC-valid frames, 25 terminals); G5.04 directed suite 12/12 on frozen baseline | simulated (RTL) |
| C5 | Budget closure | 3188/3188 response budgets on-time (zero delta); 15/15 programs EXACT, zero per-row delta | simulated (RTL) |
| C6 | Physical screening + official precheck | phys-d07v2-01: 72/72 steps, 0 flow errors, STA 3-corner 0 violations (worst slow 4.3313 ns), DRC 0 errors, LVS unique match, manufacturability Passed; official precheck attempt2 PASS 10/10 | post-route physical screening + official-tool check (NOT silicon) |
| C7 | PPA baseline | 68.7% utilization final (frozen B17 baseline was 69.2233% @ 20 MHz); D1/D2 recorded characteristics, D3 objective retired | post-route + freeze record |
| C8 | Image/contract constants | 256 B / 16-row image, 20 MHz nominal, wire revision 1, STAT run_ticks [100:80] | contract documents (frozen) |
| C9 | Post-fabrication reprogrammability | architecture + C1-C5 support; MUST be stated with the C10 disclosure attached | simulated (RTL); no silicon |
| C10 | Held-out protocol execution | **qualified-negative — disclosure, not a claim** | simulated (RTL) studies |
| C11 | G3 provenance chain | **owner acceptance / CD-1/CD-2 sign-off not evidenced locally — disclosure** | records review |

### C1 — UART (simulated)

10/10 acceptance scenarios PASS: base TX, adjacent-frame RX, all-256 TX/RX
(16 reprogram runs), clock-mismatch grid both directions and signs (175/173
peers), framing-error recovery (fault on bounded limit, partial RX, RECOVER +
fresh run), and reset interruption mid-TX (reload + re-run 16/16). 886 frames
total, 0 CRC failures; independent VCD decode cross-checked.
Evidence: `evidence/G4/g401-uart-2026-11-16/report.md` and
`evidence/G4/g401-uart-2026-11-16/PROGRESS.md`.

### C2 — SPI (simulated)

8/8 scenarios PASS: all four CPOL/CPHA modes as 1 MHz 8-bit full-duplex
masters, 16-byte and all-256-byte transfers, both directions independently
driven (not loopback alone).
Evidence: `evidence/G4/g402-spi-2026-11-16/report.md`.

### C3 — I2C (simulated)

10/10 scenarios PASS: 100 kHz and 400 kHz, write and read, ACK/NACK branches,
repeated start, bounded clock stretching, stretch-timeout policy (fault at
LIMITABS), and recovery. Open-drain discipline checked (pad drives Low or
releases; never drives High).
Evidence: `evidence/G4/g403-i2c-2026-11-17/report.md`.

### C4 — Loader/STOP switching safety (simulated)

Two independent bodies of evidence:

- G4.04 B17 directed suite: 6/6 switching scenarios, 620 CRC-valid replies,
  25 terminals, including interrupted loads, invalid requests, reverse sweeps
  and busy-run collisions. The B17 host revision fixed the OP_STAT
  run_ticks field to the full 21-bit counter at [100:80] per the frozen
  contract. Evidence:
  `evidence/G4/g404-switching-2026-11-17/report.md` and
  `evidence/G4/g404-switching-2026-11-17/work-report-b17.md`.
- G5.04 loader/STOP safety: 12/12 directed cases (A-E sub-cases) on the
  frozen B17 baseline, with a cycle-level no-execution monitor over every
  rejection window and a positive-witness case proving monitor sensitivity;
  all frozen source hashes re-verified before and after the run. Evidence:
  `evidence/G5/g504-sensitivity-2026-11-21/loader-stop-safety-2026-11-25/report.md`.

### C5 — Budget closure (simulated)

Every program row's execution window closes the measured tick count with zero
delta (not just at the terminal): 15/15 golden programs reconcile EXACT
against the measured cost model
(`evidence/G4/g405-budgets-2026-11-17/reconciliation.md`, per-program
`recon-*.json` files in the same directory). Response timing: 3188/3188
response frames across the G4.01-G4.04 logs are valid on the first clock edge
after the final nibble (cyc=0), 0 violations. The G2.04-vs-G4 drift audit
bounded one +1-tick case fully (peer-grid reference), all other 14 programs
identical.

### C6 — Physical screening and official precheck (post-route; not silicon)

**In-run physical signoff (run `phys-d07v2-01`)** — evidence
`evidence/G6/g6-d07v2-run-20261213/reports/`:

- Section-4 flow: 72/72 steps PASS, 0 flow errors (`error.log` empty;
  `flow.log`; run summary in the work-log checkpoint).
- STA at 3 corners (nom_fast 1.32 V/-40 C, nom_typ 1.20 V/25 C, nom_slow
  1.08 V/125 C): 0 setup and 0 hold violations at every corner; worst setup
  slack 4.3313 ns at the slow corner (`metrics.json`:
  `timing__setup__ws__corner:nom_slow_1p08V_125C` = 4.331316).
- DRC: 0 errors (in-run KLayout DRC; `error.log` empty;
  `manufacturability.rpt` DRC Passed).
- LVS: `netgen-lvs.log` final result "Circuits match uniquely"
  (54,277 devices, 54,185 nets, both circuits).
- Antenna: clean; manufacturability report: Antenna/LVS/DRC all Passed
  (`manufacturability.rpt`).
- Lint: 0 errors, 203 warnings (`warning.log`,
  `design__lint_error__count` = 0 in `metrics.json`).

Scope statement (required): this is **post-route screening on the final
layout**. It establishes design-rule, connectivity and static-timing closure
of the layout against the pinned PDK decks. It does **not** characterize
pads, boards, package parasitics, or silicon behavior, and it is not a
silicon measurement. What screening does and does not cover is itemized in
LIMITATIONS.md section L4.

**Official Tiny-Tapeout precheck** — evidence
`evidence/G6/g606-precheck-d07v2-2026-12-14/precheck-report.md`:

- Attempt 1: **FAIL, preserved as a finding.** The frozen project
  `info.yaml` (sha256 `b836b13e...`) is not strict YAML — unquoted `": "`
  sequences crash the official precheck's `yaml.safe_load` (precheck.py:448,
  ScannerError). This was a real submission-readiness defect, logged as
  unresolved issue U9 (`attempt1/attempt-notes.md`, `attempt1/precheck.log`).
- Attempt 2: **PASS, all 10 checks, exit 0**, on the identical final
  GDS/LEF/netlist with only the two inert text values quoted
  (`9bf43572...`). The binding full SG13CMOS5L KLayout DRC executed 332 rule
  categories with 0 violations; the mapped netlist parsed clean by
  yowasp-yosys 0.63 (`attempt2/`, `attempt2/attempt-notes.md`).
- U9 adoption decision `D-20261214-u9-infoyaml-adoption` (limited approval):
  the minimally-quoted variant is adopted as the versioned local
  submission-flow input; the historical pin `b836b13e...` is retained for the
  physical-run record; **the submission packet must carry this provenance**
  (`evidence/tracking/u9-infoyaml-adoption-2026-12-14/provenance.md`).
### C7 — PPA baseline (post-route + freeze record)

Final D07-v2: utilization 68.7% (`metrics.json`,
`evidence/G6/g6-d07v2-run-20261213/reports/`); stdcell instance area
830,208 um^2 of 106,883 instances (`release-manifest.json` performance
table). The frozen B17 baseline recorded 69.2233% at the 20 MHz nominal
clock (`evidence/G4/g407-freeze-20261118/freeze-decision-20261119.md`, D3).
Recorded characteristics carried into LIMITATIONS.md: D1 (B17 slow-corner
setup margin +3.112 ns — accepted as a recorded characteristic; 0 violations
at 3 corners) and D2 (18 max-slew flags at the slow corner vs 7 — accepted
within checker tolerance; no DRC violation). The provisional 40% utilization
objective (D3) was retired at the freeze: it was a screening objective, not a
challenge pass criterion.

### C8 — Image/contract constants (frozen contract documents)

256-byte / 16-row program image; 20 MHz nominal clock; wire revision 1;
STAT run_ticks at bits [100:80]. Carried by `docs/interfaces.md` and
`docs/operation-config-contract-v1.0-draft.md` (v1.0 at the G4.07 freeze) and
the freeze manifest's existing-constants record
(`evidence/G4/g407-freeze-20261118/freeze-manifest.json`).

### C9 — Post-fabrication reprogrammability (simulated; no silicon)

The challenge invariant — the design can be reprogrammed after fabrication
for protocols it was not designed around — is supported structurally by the
loader/record engine (a program image is data loaded at runtime; protocol
behavior lives in the image, not in fixed logic) and behaviorally by C1-C5:
16 reprogram runs inside the UART suite, image switching under G4.04/G5.04,
and the 15-program budget closure. **This claim must be stated with the C10
disclosure attached**: the held-out demonstration is a qualified-negative
(below), so reprogrammability is a demonstrated-in-simulation property of the
loader for the recorded program classes, not a demonstrated result on unknown
silicon. No post-fabrication reprogramming has been exercised on hardware.

### C10 — Held-out protocol execution (qualified-negative — disclosure, not a claim)

No qualified held-out protocol image exists. The record, consolidated in
`evidence/G5/g505-held-out-2026-11-25/status-consolidation-and-ps2-gap-triage-2026-12-09.md`:

- 1-Wire / DS18B20 (provisional selection): **qualified-negative 2026-12-02**
  — structural: the >=1 us recovery period between write slots needs a third
  electrical period the 2-phase PHASE pair cannot express in budget
  (`evidence/G5/g505-held-out-2026-11-25/ds18b20-preflight-2026-12-02/qualified-negative-2026-12-02.md`).
- Microwire: **excluded 2026-12-02** — its pinned reference describes it as a
  strict subset of SPI; distinctness insufficient
  (`evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/candidate-analysis.md`).
- JTAG: **qualified-negative 2026-12-03** — published vector FAIL, corrected
  vector PASS, row-fit audit preserved
  (`evidence/G5/g505-held-out-2026-11-25/reselection-2026-12-02/jtag-qualification-2026-12-02.md`).
- PS/2 (fallback): **qualified (not approved)** — three concrete gaps open;
  near-qualified static study only.

The release must disclose this negative record rather than omit it (G5.07
closure clause: "unknown/conditional results disclosed",
`evidence/G5/g507-closure-2026-12-11/g507-closure-record-2026-12-11.md`).

### C11 — G3 provenance chain (disclosure)

G3 has an engineering self-review PASS and recorded corrective dispositions
(CD-1/CD-2), **not** an evidenced owner gate acceptance or historical CD-1/CD-2
sign-off in this repository. The read-only receipt review records exactly
this, and notes it is not a claim that a receipt could not exist elsewhere
(`evidence/tracking/g3-owner-receipt-review-2026-11-21/report.md`). The
release states this gap as a disclosure.

## 4. Gate-level simulation (stated honestly)

### 4.1 Evidence class (decision `D-20261214-g605-gls-evidence-class`, accepted with disclosure)

The gate-level evidence class is **functional zero-delay GLS** (Icarus
Verilog v12.0 + IHP sg13cmos5l PDK cell models) with **3-corner STA as the
timing-closure basis** (worst slow 4.3313 ns). **SDF-annotated gate-level
simulation is not possible with the local toolchain** (no SDF-capable
simulator; `iverilog`/`vvp` have no SDF back-annotation support) — this
limitation is disclosed, and no SDF-annotated verdict is claimed anywhere.
Evidence: `evidence/G6/gls-evidence-d07v2-2026-12-14/05-model-limitations.md`
and `evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`.

Two disclosed harness deviations (stock inputs untouched): a functional
cell-model variant (`sg13cmos5l_stdcell_func.v`; the stock IHP FF models do
not simulate under iverilog because their CLK/D/RESET_B routing depends on
specify paths, which iverilog ignores) and one testbench edit adding a pin-level
X-escape monitor. Full diffs and a cell unit-test record are in
`evidence/G6/gls-evidence-d07v2-2026-12-14/04-harness/`.

### 4.2 Attempt-1 results (negative result preserved)

Tracked subset ("Set E"): `evidence/G6/gls-evidence-d07v2-2026-12-14/`
(bulky originals are local-only run outputs; pointers and hashes in
`07-local-only-pointers.md` of that directory).

- **T1 `reset_idle_contract`: FAIL.** The X-escape monitor auto-aborted at
  t = 1.55 us. Root cause: 129 core datapath flip-flop bits are un-reset **by
  design** (cone analysis: `record_data` 104, `arg` 20, `alt_row` 4,
  `data_unit.running` 1); they are X at t=0 in gate-level simulation and the
  X propagation to pins is a simulator-semantics artifact (silicon flops power
  up at random 0/1; there is no "X" in silicon). RTL `if(X)` fall-through
  masks the same registers.
- **RTL control: 6/6 PASS** on the identical programs
  (`03-rtl-control/rtl-control-result.md`), isolating the FAIL to the
  gate-level X-semantics class rather than a functional regression.
- All other gate-level cases: **NOT RUN** (explicit list in
  `02-not-run-cases.md`). **No gate-level pass is claimed anywhere.**
- Disposition `D-20261214-g605-x-finding-disposition`: **accept + disclose, no
  RTL change.** The X finding is recorded as a disclosed observation, not a
  gate failure of the official flow; a silicon-facing board bring-up note is
  carried (host keeps bidirectional pins tri-state and ignores status outputs
  for ~1-2 us after reset until first host configuration). Evidence:
  `evidence/tracking/g605-gls-disposition-2026-12-14/decision-record.md`.

### 4.3 CASE-3 bounded diagnostic and adjudication

A bounded, single-attempt gate-level CASE-3 diagnostic was authorized under
`D-20261214-case3-disposition-b` with a pre-execution run card
(`evidence/tracking/g607-case3-gls-runcard-2026-12-14/runcard.md`). The
adjudication (`D-20261215-case3-verdict-adjudication`, recorded in
`evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`
and appended to the run card's `verdicts.md`) rules:

1. **Authorized attempt: INCONCLUSIVE / not exercised.** The first scored run
   aborted on a harness LEN assertion (a stale expected-value oracle) at
   t = 1,376,000 — before the CASE-3 collision — which spent the one-attempt
   grant. The worker's "CASE-3 PASS under the authorization" was **not
   accepted**.
2. **Run6 = outside-grant corroborating evidence only.** A later diagnostic
   run passed with the LEN correction and a directed force of tick bits across
   the collision edge, then release; its STOP terminal, STATUS, RX-prefix and
   held-terminal checks matched the RTL reference cycle-exactly on all mappable
   observations (including 623 prior ticks at overflow and an identical
   $finish time). However, overflow was **INFERRED from a preregistered
   named-state proxy**, not observed directly on the original nets
   (`raw_rx_full`/`rx_push`/`reject_reason` are unmappable at the flattened
   netlist and remain UNVERIFIED at gate level). No unconditional
   real-overflow / CASE-3 signoff.
3. **T2-T6: HOLD / NOT RUN.** No rerun authorization; the T1 FAIL stands; the
   attempt-1 negative result is preserved and was not overwritten.

### 4.4 Official guidance context and overall GLS status

The competition's public guidance states that "gate-level simulation is
strongly recommended" — a recommendation, **not a pass requirement** (recorded
from the live organizer pages in `docs/work-log.md`, 2026-12-14 recheck).
Overall honest status: the package carries (a) 3-corner STA closure, (b) a
functional zero-delay GLS with one disclosed negative result (T1/X-escape),
(c) a bounded CASE-3 diagnostic whose authorized verdict is INCONCLUSIVE and
whose outside-grant corroboration is proxy-limited, and (d) disclosures for
every limitation above. The internal review-protocol criterion "GLS passes
including gate-level CASE-3" is **not satisfied on record** and awaits an
explicit human disposition (section 5).
## 5. Review method (per REQ-026) and release-review status

REQ-026 (`docs/verification-plan.md`, "Evidence-based review and release")
requires: each gate has a written accept/reject/conditional disposition
against criteria; release-critical bugs closed; no mandatory-flow waiver; and
it explicitly blocks anonymous fabricated approvals and treats AI confidence
as not-a-test-result.

Recorded review history for the release package (G6.07), stated without
impersonation:

1. **Reviewer identity is recorded, not anonymous.** The technical review of
   release commit `f70f42e` was performed by an **AI technical reviewer
   session separate from the executing coordinator**, operating under the
   owner's delegated-approval routing. It is labeled in every decision record
   as an AI reviewer — **not a human, not an independent certification**.
   Dispositions: `D-20261214-g607-request-changes` (REQUEST CHANGES with
   three items), `D-20261214-u9-infoyaml-adoption`,
   `D-20261214-case3-disposition-b`, `D-20261215-case3-verdict-adjudication`,
   `D-20261215-g607-rereview-accept` — all recorded in
   `evidence/tracking/g607-review-dispositions-2026-12-14/decision-record.md`.
2. **The REQUEST CHANGES were real and were fixed, not waived.** Item 1 found
   a clean-tree checksum defect (5 precheck reports silently skipped by nested
   .gitignore files + 2 disclosed GDS copies); fixed in `927c47a6` (manifest
   v1.3: reports force-tracked; clean-checkout sidecar split from external
   artifacts; 320/320 validated from the commit alone). Item 2 produced the
   curated Set E GLS evidence subset. Item 3 escalated the unsatisfied
   gate-level criterion to the owner instead of waiving it. The reviewer's
   three documentation corrections were applied in `bd018eb0` (manifest v1.4,
   current manifest of record).
3. **Technical re-review ACCEPTED for handoff to human review**
   (`D-20261215-g607-rereview-accept`): the reviewer re-verified the sidecar
   from Git objects alone (320/320 byte-for-byte), Set E internal checks
   29/29, the canonical GDS on disk, and the U9 pin. **The human release
   review is PENDING** (REQ-026/REQ-027); the release is **NOT approved**,
   and no gate-level criterion was waived. The G6.07 status on record is
   REQUEST CHANGES -> fixes accepted at the technical level -> awaiting human
   review.
4. Self-review is labeled wherever an independent reviewer was unavailable
   (e.g., the G3 stage review is an agent self-review; see C11). AI tooling
   never poses as a human reviewer or certifier in any recorded disposition.

## 6. AI-tool use description

The competition allows AI tools and requires entrants to describe their usage
in the write-up. Honest, specific description of this project's development:

- **Design and implementation drafting.** AI agent sessions drafted and
  iterated the RTL (core engine, nibble host, pin adapter), the SystemVerilog
  testbenches, the Python assembler
  (`examples/g2-connected-model/candidate-c/assemble.py`), and the flow
  configurations. All RTL of record is hash-pinned in the freeze manifest
  (`evidence/G4/g407-freeze-20261118/freeze-manifest.json`); AI drafting does
  not weaken the evidence chain because every verdict traces to executed,
  hash-pinned runs rather than to generated text.
- **Verification execution.** Directed suites, sensitivity studies, formal
  checks, the physical flow, the official precheck, and gate-level simulation
  were all executed by AI agents through reproducible, hash-pinned scripts
  (per-WP `manifest.sha256`; run cards with pre-execution pins). Negative
  results (precheck attempt 1, GLS attempt-1 T1 FAIL, held-out negatives)
  were preserved rather than discarded.
- **Worker/orchestrator structure.** Work was decomposed into work packages
  with separate worker agents and a coordinator; reviews were routed to a
  separate delegated AI technical reviewer (section 5). Owner decisions were
  made in-channel by the human owner and are recorded as decision records.
- **Human role.** The project owner set scope, approvals and dispositions
  (freeze acceptance, GLS dispositions, review routing); the final release
  review by a human is pending and is required before submission.
- **[OWNER-FILL: owner statement on AI-tool usage.]** The competition asks
  entrants to describe AI usage; the owner may want to add a personal
  statement (tools/models used, preferred level of detail) here before
  publication. Marked as an owner-fill item; nothing above is owner-endorsed
  until that fill-in and the pending human release review complete.

Third-party provenance: the IHP sg13cmos5l PDK is used under its Apache-2.0
terms (recorded in
`evidence/G6/gls-evidence-d07v2-2026-12-14/08-third-party-terms.md`); the
LibreLane flow and Tiny Tapeout precheck tooling are used as pinned open-source
inputs. Generated-code test review before release remains a REQ-027 obligation
tied to the pending human review.

## 7. Evidence integrity and reproduction

- Per-work-package hash manifests (`manifest.sha256`) exist for every
  evidence directory cited above; the release-level sidecar (320 entries)
  validates a clean checkout from commit `bd018eb0` alone
  (`evidence/G6/g606-release-manifest-2026-12-14/`).
- The final GDS is a single canonical external artifact with full hash and
  retrieval/verification instructions
  (`evidence/G6/g606-release-manifest-2026-12-14/external-artifacts.md`).
- Frozen evidence is append-only: the precheck attempt-1 FAIL, the GLS
  attempt-1 T1 FAIL, the held-out negatives, and the CASE-3 ledger corrections
  (addendum, not overwrite) are all preserved.
- The submission packet must carry the info.yaml provenance
  (`evidence/tracking/u9-infoyaml-adoption-2026-12-14/provenance.md`): the
  physical-run record pins the historical unquoted variant
  (`b836b13e...`); the submission flow uses the quoted variant
  (`9bf43572...`), which differs by exactly two lines of quoting with inner
  text byte-preserved.

## 8. What this write-up does not claim

- No silicon measurement exists; every hardware-adjacent number is
  post-route screening, an official-tool check, or a labeled estimate
  (see LIMITATIONS.md).
- No gate-level pass is claimed; the gate-level record is the honest mix in
  section 4.
- Reprogrammability (C9) is claimed only with the C10 held-out disclosure
  attached.
- The release is not approved; human review is pending (section 5).

Companion: [LIMITATIONS.md](LIMITATIONS.md).
