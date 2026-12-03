# G6.01 draft — clock, I/O, corner, crossing and exception inventory (2026-12-03)

**Draft for G6.01 ("Audit final implementation constraints", card
<https://app.notion.com/p/3f8c71b60183810cb74ade99d74a2221>, P0, gate-critical, Status
Backlog, dependency G5.07).** Paper-only preparation per the G6/G7 readiness sequence;
**not** a G6.01 closure, not a review record, and no gate/status change. The card's
acceptance ("All intended paths constrained; clock uncertainty and I/O assumptions
explicit; false/multicycle exceptions justified; unsupported pad assumptions remain
qualified") and its reference to D06 ("Review the actual selected flow and libraries. Do
not transplant generic process constraints or hide real paths to improve slack") frame
this draft.

All constraint facts below are read from the frozen inputs of
`baseline-hw-v0.1` / `57c21a7…` (read-only; hashes verified against the freeze manifest
where noted). Nothing is re-derived from memory.

## 1. Clock inventory (actual, from the frozen constraint set)

Source: `constraints/screening.sdc` (sha256 `78ac1cd6…`, verified 2026-12-03 against the
freeze-manifest value) + `config.json` (sha256 `75cee057…`) + `user_config.json`
(`e59b3e2a…`) in the flow project `g406-hardening-20261118/c128`.

| item | frozen value | source |
|---|---|---|
| clock port | `clk` (top wrapper `tt_um_g3_c128_256` port list verified: ui_in, uo_out, uio_in, uio_out, uio_oe, ena, clk, rst_n) | SDC default `__VIRTUAL_CLK__` overridden by `CLOCK_PORT=clk` (config.json) |
| period | 49.9950005 ns = 20,002,000 Hz (nominal 20 MHz) | config.json `CLOCK_PERIOD`; freeze manifest identities |
| clock uncertainty | 0.5 ns | config.json `CLOCK_UNCERTAINTY_CONSTRAINT` |
| clock transition | 0.15 ns | SDC header comment ("Inherit PDK driver, 6fF output load, 0.15ns clock transition, 5% derate"); flow default |
| propagated clock | yes — `set_propagated_clock [all_clocks]` (the `OPENLANE_SDC_IDEAL_CLOCKS` branch is not set in the frozen config.json) | SDC else-branch + config.json absence |
| clock driving cell | `SYNTH_CLK_DRIVING_CELL` (falls back to `SYNTH_DRIVING_CELL`) — flow default (PDK driver per SDC header); **resolved value not in the frozen config — see section 6** | SDC |
| count | 1 clock, single clock domain | port list |

## 2. I/O inventory (screening assumptions — NOT pad/board qualification)

All from `screening.sdc`; the SDC header states "Internal storage/fetch cost-screening
only; not pad/board qualification."

| item | frozen value | applies to |
|---|---|---|
| set_input_delay | max 5.0 ns / min 0.0 ns, `-clock clk` | all inputs except `clk` (i.e. ena, rst_n, ui_in[7:0], uio_in[7:0]); the SDC's `resetn` exclusion is **commented out**, so `rst_n` is constrained as an ordinary input |
| set_output_delay | max 5.0 ns / min 0.0 ns, `-clock clk` | all outputs (uo_out[7:0], uio_out[7:0], uio_oe[7:0]) |
| driving cell (inputs) | `SYNTH_DRIVING_CELL` flow default (PDK driver per SDC header) | all non-clock inputs |
| output load | 6 fF (`OUTPUT_CAP_LOAD` flow default → `set_load 0.006`) | all outputs |
| set_max_fanout | `MAX_FANOUT_CONSTRAINT` flow default (not in frozen config.json) | whole design |
| set_max_transition / set_max_capacitance | **not set** (env vars absent from frozen config.json) | — |
| timing derate | ±5% (`TIME_DERATING_CONSTRAINT` flow default per SDC header) | early/late |

Qualified (per card acceptance): the 5.0/0.0 ns I/O delays and the PDK-driver/6 fF
assumptions are screening assumptions, not pad/board characterization. The G6 exit
review item "Separate internal timing closure from uncharacterized pad/board
performance" and REQ-020 (no pad/silicon claims) keep these qualified in the release.

## 3. Corner inventory

Three nominal corners, from the frozen run identities (freeze-manifest
`flow_synth_params_constraints.identities`): `nom_fast_1p32V_m40C`,
`nom_typ_1p20V_25C`, `nom_slow_1p08V_125C`. Corner results of record (G4.06 phys-01
screening, 72/72): 0 setup/hold violations at all three corners; B17 slow-corner setup
margin +3.112 ns (D1, accepted characteristic); 18 slow-corner max-slew flags within
checker tolerance (D2, accepted); 69.2233% utilization (frozen PPA baseline, D3).

## 4. Crossing inventory

Single clock domain; **no clock crossings** in the frozen design (one `clk` input; no
secondary clock ports in the top wrapper). Nothing to constrain as a crossing; the
release inventory should state this explicitly.

## 5. Exception inventory (false paths / multicycle / max-delay)

**Zero exception commands in the frozen `screening.sdc`** (no `set_false_path`,
`set_multicycle_path`, `set_max_delay`, `set_min_delay`; verified by reading the full
3,373-byte file). Consequences to justify in the G6.01 review:

1. No false paths are declared. Justification candidates (to confirm against the frozen
   RTL in the G6.01 audit): the design is a single-clock state machine; `rst_n` is
   constrained as an ordinary input (the commented-out reset exclusion means the reset
   path is fully timed, not waived); `ena` gates the core but is an ordinary timed
   input. If the audit finds any path that should be false/multicycle (e.g. a
   configuration-only register or a reset assertion path), it must be added with a
   written justification — the card forbids hiding real paths to improve slack.
2. No multicycle paths are declared. The 20 MHz single-cycle design has no recorded
   multicycle intent; the "fewer execution cycles can create longer combinational
   paths" key concept (G6 stage) is covered by the cycle-budget checks in the
   verification evidence (G4.05 budget closure), not by timing exceptions.
3. `set_max_transition` is not set in the frozen SDC; the 18 slow-corner max-slew flags
   (D2) were judged within the flow checker tolerance. A final release constraint file
   should decide whether to add an explicit `set_max_transition` (see section 6).

## 6. Gaps and decision items before the G6.02 release-candidate run

1. **PNR_SDC_FILE == SIGNOFF_SDC_FILE == `constraints/screening.sdc`** (config.json).
   For the release candidate, the G6.01 outcome should define the final constraint file:
   keep the screening I/O assumptions explicitly labeled as qualified, or add the
   official TT pad/IO constraints if the flow provides them. This is the primary
   "unsupported pad assumptions remain qualified" acceptance item.
2. **Flow-default env values** (`SYNTH_DRIVING_CELL`, `SYNTH_CLK_DRIVING_CELL`,
   `MAX_FANOUT_CONSTRAINT`, `OUTPUT_CAP_LOAD`, `CLOCK_TRANSITION_CONSTRAINT`,
   `TIME_DERATING_CONSTRAINT`) are not in the frozen config.json; their resolved values
   live in the run's `resolved.json` — a pending inventory item from the G4.07 freeze
   manifest (runs/phys-01/). The G6.01 audit should record the resolved values (or the
   flow default documentation) so the inventory is complete.
3. **Release clock target**: 49.995 ns screening (20.002 MHz) is the frozen baseline.
   If G6.03 changes the clock target, cycle budgets and all protocol checks re-run
   (largest rework path in G6, per the scope plan).
4. **RUN_KLAYOUT_XOR/DRC = 0**: klayout checks are off in the frozen config; the
   official flow's DRC/LVS ran via magic (step 62) and netgen (step 66) and passed
   (G4.06). The G6.04 "required physical checks" audit must confirm which checks the
   official TT flow mandates for the release; a missing mandatory check is a gate
   failure, not a waiver.
5. **Holding margin settings** (PL_RESIZER_HOLD_SLACK_MARGIN 0.1,
   GRT_RESIZER_HOLD_SLACK_MARGIN 0.05, GRT_ALLOW_CONGESTION 1, margins L/R x6, T/B x1,
   FP_SIZING absolute, RUN_CTS 1) are frozen config values — carry into the G6.02
   plan unchanged unless a documented change is made (change rule).

## 7. Non-claims

- Draft inventory for preparation; the G6.01 card remains Backlog; no review record, no
  gate change, no execution, no board, no publication.
- Facts are copied read-only from the frozen records cited; no constraint was modified;
  no flow run was performed.
