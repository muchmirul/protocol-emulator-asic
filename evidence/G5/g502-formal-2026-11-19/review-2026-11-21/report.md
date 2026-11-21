# G5.02 — Formal safety-invariant analysis: evidence qualification

**G502-20261121-evidence-qualification · 2026-11-21T03:04:58Z · OPEN, owner review pending.**
Baseline `baseline-hw-v0.1` → `57c21a7cb1eef068f5973191520fc33b270c0293`. The five G5.01 core RTL inputs were re-hashed against the frozen manifest; all matched. The original integrated top and B17 host are outside this formal model. No frozen RTL, parameters, tags or protocol selection changed.

## Configuration and model qualification

Yosys 0.33 (`2584903a060`), Python 3.11.16, Z3 5.4.1 and the local custom `flow/formal_engine.py`. The three exports are `design_fml.btor` (v1.0), `design_fml_as4v11.btor` (revised stop predicate) and `design_fml_covers.btor` (corrected cover outputs). See the corresponding `flow/elaborate_fml*.ys` files. The observation variant brings 13 taps out through real ports; four companion RTL copies match the frozen inputs byte-for-byte, and the directed identity run corroborates the tap change on its tested stimulus only. No formal equivalence or independent solver result was obtained.

The engine checks **model frames** 0–9 for bound 10; these are not ten positive edges. The clock is a free Boolean model input; `clk2fflogic` tracks its transitions and samples the previous frame's D. Each named DUT input is unconstrained, with no host/legal-command protocol assumption. Explicit BTOR init rows are honored; the engine **forces the 1,354 states without init rows to zero**, rather than leaving them unconstrained as standard BTOR2 does. This cannot establish actual power-on or external reset behavior.

**Correction:** the 266 anonymous inputs are not all dead. The [operand audit](anonymous-input-audit.json) independently reproduces 38 in direct bad cones, 258 in next-state expressions, 45 in direct output cones, and 259 in bad/output cones when following state dependencies. Counts overlap. Recorded paths include input 438 to `ao1`, 1977 to `rx_read_data`, and 16610 to a `next` row. Syntactic presence is not proof of a reachable influence or a DUT defect. Until origin, legal masking and initialized-state correspondence are checked, the solver outcomes below are diagnostic results for this model, **not validated bounded RTL results**. The earlier work-log and model-audit claims of a sound model are superseded.

## Safety outcomes, original wrapper

| Label | Solver result in frames 0–9 | Witness frame (not necessarily earliest possible) |
|---|---|---:|
| ab1 | UNSAT | — |
| ab2 | UNSAT | — |
| ab3 | UNSAT | — |
| ab4 | UNSAT | — |
| ab5 | UNSAT | — |
| ao1 | UNSAT | — |
| ao2 | UNSAT | — |
| ao3 | UNSAT | — |
| as1 | UNSAT | — |
| as2 | UNSAT | — |
| as3 | UNSAT | — |
| as4 | cex | 8 |
| av1 | UNSAT | — |
| av2 | UNSAT | — |
| av3 | UNSAT | — |
| sp1 | UNSAT | — |
| sp2 | UNSAT | — |
| sp3 | UNSAT | — |

The source contains another assertion (`as5`), identical to `ao3`; Yosys exported 18 labels, not 19 distinct obligations. Raw safety records: `../white-box-checkpoint/sweep2/S1-all-b10/` and `S2-*-b10/`. Model `as4` v1.0 is SAT on coincident clear and stop; the actual RTL orders clear before stop (`g2_c128.sv:367–381`). The new race-free [Icarus projection](as4-projection.log), using an explicit synchronous clear beforehand, independently confirms `reason=0`, no run/done/fault, and v1.0 false. This corroborates the priority mismatch, not every frame of the BTOR trace. The proposed observation-only v1.1 excludes concurrent clear and reported UNSAT at bound 10 for the **single revised label**. No RTL change, all-path validation or owner acceptance is inferred.

Grouped safety bound 20 and the earlier bound-50 attempt ended without a solver verdict; the host log confirms solver OOMs in these run windows (`e17896d`). Bound 15 not run. The original induction base was SAT. For the revision, recorded k = 1, 2, 3, 4, 6, 8, 10 show UNSAT base and SAT step; only k=1 is ordinary 1-step induction. The k>1 implementation assumes safety at frame zero only, not at all preceding frames, so those SAT outcomes do not decide standard k-induction. No unbounded claim. The PC predicate `ab5` does not express the full 16-byte fetch span without a separate PC/length alignment argument. The watchdog predicate `sp3` compares to 1,999,999 with strict `<`, whereas the RTL tests `Now >= 2,000,000` (`g2_c128.sv:32,361,374`); the short check does not settle this edge condition. The active-pin predicates do not establish external electrical or terminal masking behavior.

## Corrected covers and vacuity

The BTOR writer dropped the source cover cells. Historical `sweep2/C-*` verdicts are invalid: on `assert(X)`, a counterexample witnesses `!X`. The corrected variant exports eight 1-bit outputs and asks whether any modeled frame has the selected output nonzero. Results are for the same zero-completed initialization; no usable bound-20 cover result survived the reboot.

| Cover output | Result at bound 10 | Witness frame |
|---|---|---:|
| `cv_bounds_o` | not-reached | — |
| `cv_oe_o` | not-reached | — |
| `cv_state2_o` | not-reached | — |
| `cv_state3_o` | not-reached | — |
| `cv_state_o` | reachable | 7 |
| `cv_stop_o` | not-reached | — |
| `cv_valid_o` | not-reached | — |
| `cv_watch_o` | not-reached | — |

The fault witness never enters RUN. `cv_watch_o` asks for RUN with more than 1,000 ticks, not watchdog expiry. Unreached within the bound is not global unreachability. Start-dependent safety obligations have not been shown non-vacuous by this sweep; analog and CDC behavior were never modeled.

## Candidate simulation/inspection fallback for owner review

The live card permits an inconclusive formal disposition via a reviewed alternative for Should REQ-022; **Must requirements remain in force**. Existing cases below are evidence inputs, not new formal witnesses or proof of exhaustive coverage. G5.01 paths refer to `../../g501-adversarial-seeded-2026-11-19/out/` from this file's directory.

| Target | Related Must rows | Evidence to reuse | Remaining work before fallback disposition |
|---|---|---|---|
| P-VALID | REQ-013, 015 | G5.01 `h4-arm-noimg`, `h4-write-after-commit`, `h4-seal-zero`; `g2_c128.sv:85–92` and fetch seal gate | Map accepted-start and mid-run invalidation traces to the loader and pin behavior; retain clean/invalid image controls. |
| P-BOUNDS | REQ-013, 014 | G5.01 `h4-img257`, `h2-all256-tx` and frozen fetch `:58–68`; G4.05 row budgets | Independently check aligned PC plus **16-byte span**, final RX slot, full/empty TX, and out-of-span successors; retain exact oracle and counter evidence. |
| P-OE | REQ-008, 011, 015 | G5.01 H1 mid-run resets; G4.03 I2C regressions; frozen pin-policy inspection | Check release on every terminal/reset/disable path and open-drain drive intent independently; distinguish internal OE from pad behavior. |
| P-STATE | REQ-008, 015 | Race-free clear/stop projection; G5.01 `h5-afterstop`, `h4-seal-zero`, negative controls F2/F3 | Audit priority table, directed conflicting controls, and pre/post state/terminal reasons. v1.1 needs review, not a gate approval. |
| P-STOP | REQ-015, 016 | G5.01 `h5-afterstop`, `h2-i2c-stretch-90000`, core stop/watchdog branches, G4.05 budget records | Check bounded stop safe state and exact watchdog expiry plus no earlier expiry. Historical G2 C128 watchdog raw run is useful but its independent checker rejected a VCD directive; it is not an independently accepted result. Cross-reference G5.03, then a frozen/independently checked watchdog case. |

Next: review the mapping under D05/REQ-021, recover an independent bounded or directed check for open items, and record any explicit owner qualification for G5.06. G5.03 can begin in parallel: the live card depends on G5.01 only. Heavy work remains paused on this PC due to recorded OOM and SATA trouble; no need to rerun to publish this diagnostic checkpoint. No gate/card status change, physical qualification, tapeout clearance or silicon sign-off.
