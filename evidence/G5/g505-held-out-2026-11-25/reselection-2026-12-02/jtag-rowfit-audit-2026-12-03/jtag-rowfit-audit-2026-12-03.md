# G5.05 JTAG B17 row-fit audit — NEGATIVE (stopped per delegated review) — 2026-12-03

Scope: bounded, paper-only row-fit audit of the standard JTAG IDCODE workload against the
frozen B17 (C128) core, per delegated review from `fpga chip js` (acting for the owner),
2026-12-03. Paper-only: no assembled image, no HDL, no board, no gate, no freeze, no
protocol switch, no public push. Prior artifacts preserved unchanged; this record appends
the measured correction and the paper result.

**Result: the audit vector does NOT establish a pass.** The audit's new 16-state oracle
deviated from the pinned reference table (section 3); under the pinned table the vector
ends in Capture-DR with zero DR shift clocks (section 2), and the six-run mapping is not a
single <=16-row B17 mapping (section 4). Stop maintained per the delegated review.

---

## 1. Correction to commit `791b6ed` (measured, pinned reference)

Replayed the literal 52-bit "sanity" string

    1110110000001110000000000000000000000000000000000110

against the pinned OpenOCD v0.10.0 `tap_state_transition()` table (verbatim in section 3):

- final state = Run-Test/Idle; **5 IR / 33 DR shift clocks** (pre-edge convention,
  including the exit edge); Update-IR and Update-DR both reached.
- This is exactly the published trace (`sanity-path-52clock-PASS-standard-table.txt`)
  regenerated: the published trace was produced by an oracle consistent with the pinned
  table. Under the internal (TMS=0-only) counting convention it is the 4 IR / 32 DR
  shift clocks of the canonical IDCODE path. The `791b6ed` "4/32" headline was
  therefore the internal count, not the exact pre-edge count; the exact count is 5/33.
- The 3-leading-highs prefix does **not** reset all 16 initial states (from Capture-DR,
  Capture-IR, Shift-DR, Shift-IR the TAP is not in Test-Logic-Reset after 3 highs).
  The 5-high prefix does reset all 16 states — under the pinned table (section 5).
- Consequence: the `791b6ed` SAN "PASS" label was over-strong (it was a valid IDCODE
  path, not proof of the B17 row fit). Vectors A and B remain FAIL (section 5).

## 2. The audit's replacement vector — measured against the pinned table (FAIL)

The audit derived a 56-bit vector under its (deviating) 16-state table (section 3):

    VEC = 11111101100000111010000000000000000000000000000000001110
    runs: 1^6 0 1^2 0^5 1^3 0 1 0^33 1^3 0   (10 TMS runs; 6 leading highs >= 5)

Intended path (deviating table): TLR at c6; IR load 0010 at c18; 32 DR shifts c22-c53;
final Run-Test/Idle. Modeled IDCODE 0xC0000001 as RX bytes [0xC0,0x00,0x00,0x01]
(declared peer: 4-bit IR, IDCODE opcode 0010, 32-bit read-only IDCODE register,
TDI/TDO MSB first, power-up state Test-Logic-Reset).

**Replayed against the pinned table (section 3) from Test-Logic-Reset:**

- final state = **Capture-DR** (not Run-Test/Idle)
- **4 IR shift clocks** (c12-c15; the IDCODE instruction 0010 is loaded at c17),
  **0 DR shift clocks** — the TAP never (re-)enters Shift-DR after c15; c20-c52 park in
  Pause-DR (33 clocks) because TMS=0 at c20 takes Exit1-DR to Pause-DR under the pinned
  table.
- The IDCODE is never shifted out; the modeled RX result and the six-run fit do not
  establish a pass. (Per delegated review; the advisor's count of 4 IR / zero DR shifts
  is confirmed exactly by this remeasurement.)

Per-edge trace: `traces/pinned-table-remeasure-2026-12-03.txt`.

## 3. The transition-table conflict and its resolution

The audit's `tap-oracle-16state.py` changed the pinned table on two edges (per side, xR in DR/IR):

    pinned OpenOCD v0.10.0:      Exit1-xR + TMS=1 -> Update-xR
    audit-16state.py (deviating): Exit1-xR + TMS=1 -> Exit2-xR

The pinned source was re-read verbatim (SHA-256 `0dd8b7f5...`, `sources/` in
`jtag-corrected-review-2026-12-03/`). From `tap_state_transition()`:

    if (tms) { ...
      case TAP_DRCAPTURE:  case TAP_DRSHIFT:   new_state = TAP_DREXIT1;  break;
      case TAP_DREXIT1:    case TAP_DREXIT2:   new_state = TAP_DRUPDATE; break;
      case TAP_DRPAUSE:                        new_state = TAP_DREXIT2;  break;
      case TAP_IRCAPTURE:  case TAP_IRSHIFT:   new_state = TAP_IREXIT1;  break;
      case TAP_IREXIT1:    case TAP_IREXIT2:   new_state = TAP_IRUPDATE; break;
      case TAP_IRPAUSE:                        new_state = TAP_IREXIT2;  break; ... }
    else { ...
      case TAP_DRCAPTURE:  case TAP_DRSHIFT:   case TAP_DREXIT2: new_state = TAP_DRSHIFT; break;
      case TAP_DREXIT1:    case TAP_DRPAUSE:   new_state = TAP_DRPAUSE; break;
      case TAP_IRCAPTURE:  case TAP_IRSHIFT:   case TAP_IREXIT2: new_state = TAP_IRSHIFT; break;
      case TAP_IREXIT1:    case TAP_IRPAUSE:   new_state = TAP_IRPAUSE; break; ... }

i.e. `Exit1-xR + TMS=1 -> Update-xR` and `Exit2-xR + TMS=0 -> Shift-xR`, exactly as the
`791b6ed` table and as the delegated review states. **The advisor's extraction is
correct; the audit's table deviates from the pinned reference and is retracted as a
reference.** `tap-oracle-16state.py` and `b17-rowfit-model.py` are retained unmodified
as drafts of the attempt.

Supporting evidence in the same pinned file: OpenOCD's hardware-validated TMS path tables
(`short_tms_seqs` / `old_tms_seqs`, comment: "the table submitted by Jeff Williams on
3/30/2009 ... it works OK for me on MC1322x") — all 36 entries of each table are exactly
reproduced by the pinned switch table and not by the deviating table (28/36). Example:
`DRSHIFT -> IDLE = B8(011, 3)` = TMS 1,1,0: under the pinned table
Shift-DR -> Exit1-DR -> Update-DR -> Run-Test/Idle; under the deviating table it ends in
Shift-DR.

Recorded discrepancy (not resolved within this bounded scope): the pinned urJTAG SVF
runner (`urj_svf_goto_state()`, `sources/urjtag-src-svf-svf.c`) models
`Exit1-xR + TMS=1 -> Exit2-xR` (its comment: "bypass PAUSE_DR"), i.e. the deviating
edge. The two pinned sources disagree on exactly these two edges. Per the `791b6ed`
review, the pinned OpenOCD table is the primary reference for this project, and its
path-table self-consistency (36/36) plus the 5-high-reset property (section 5) support
that choice. The urJTAG deviation is recorded here for the owner/advisor.

## 4. The six-run mapping — not a single <=16-row B17 mapping

The audit's six-run decomposition (A1: 13 rows, A2: 7, B: 7, C: 6, D: 6, E: 11; 56 TCK
cycles; 4 distinct images with image BCD reused across runs B/C/D) relied on run-level
loop reuse (G4.02 all256 precedent: repeated host runstarts of a <=16-row image) with a
host RX readout between runs. Per the delegated review:

- six separate RUN payloads are **not** a single <=16-row B17 mapping;
- any multi-run variant would need proof of pin continuity across run boundaries and of
  no host offload — that proof was **not** provided, and the loop-reuse precedent was an
  implicit assumption, not a waiver.

The mapping is therefore invalid in scope, independently of the vector result in
section 2 (under the pinned table its state/TDO sequence is also wrong: the TAP parks in
Pause-DR through c20-c52 and ends in Capture-DR after the last run).

## 5. Vectors A, B, SAN and the reset property — pinned-table remeasurement

| vector | final | IR shifts | DR shifts | Update-IR | Update-DR | verdict |
|---|---|---|---|---|---|---|
| SAN (52-bit, 791b6ed) | Run-Test/Idle | 5 | 33 | yes | yes | valid IDCODE path (not a row-fit proof) |
| A (50-bit published) | Exit1-IR | 37 | 0 | no | no | **FAIL** (unchanged from 791b6ed) |
| B (54-bit "corrected") | Capture-IR | 0 | 0 | no | yes (mid-path) | **FAIL** (unchanged from 791b6ed) |
| VEC (56-bit, this audit) | Capture-DR | 4 | 0 | yes | yes (mid-path) | **FAIL** (no IDCODE read) |

5-high reset (TMS=1 x5 from every initial state -> Test-Logic-Reset): holds for all 16
states under the pinned table; fails from Shift-DR/Shift-IR under the deviating table.
The IEEE 5-high reset requirement is consistent only with the pinned table.

## 6. Stop, scope, and status

- **JTAG remains qualified-negative**: both published vectors fail; the audit's
  replacement vector also fails under the pinned reference; no valid IDCODE vector is
  established, and no B17 row fit is justified.
- Per delegated review: no further vector/mapping iteration in this bounded scope; no
  protocol switch; no assembly, HDL, hardware, gate move, freeze, or push.
- G5.05 status unchanged (held-out protocol selection open; JTAG candidate
  qualified-negative). The Notion G5.05 result note is owned by the advisor.
- The 23-row disqualification remains void (computed on the invalid 54-bit vector);
  nothing in this audit establishes or removes a row-count bound for a valid JTAG vector.

## 7. Lesson recorded

The audit re-derived the transition table from memory and "corrected" two edges without
re-reading the pinned source first — regressing the exact discipline that `791b6ed`
applied (pin the source; verify path-table self-consistency). The pinned source is
authoritative; memory is not. Future oracle changes must re-derive from the pinned
source and re-run the path-table consistency check before use.

## Artifacts (this directory)

- `jtag-rowfit-audit-2026-12-03.md` — this record.
- `tap-oracle-16state.py` — draft oracle (deviating table; retained unmodified; see section 3).
- `b17-rowfit-model.py` — draft paper model + six-run mapping (retained unmodified; see section 4).
- `traces/pinned-table-remeasure-2026-12-03.txt` — SAN/A/B/VEC under the pinned table, per-edge VEC trace, reset property.
- `traces/san-16state-results.txt`, `traces/vec-16state-results.txt`,
  `traces/abc-verdicts-16state.txt`, `traces/b17-run-tables.txt` — draft outputs computed
  under the deviating table (retained unmodified as drafts; superseded by
  `traces/pinned-table-remeasure-2026-12-03.txt` for any claim about the pinned reference).
