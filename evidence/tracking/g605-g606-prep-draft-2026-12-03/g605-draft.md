# G6.05 draft — independent reset/load/run and pin tests on the mapped netlist (test plan/spec, 2026-12-03)

**Draft for G6.05 ("Validate the mapped netlist", card
<https://app.notion.com/p/3f8c71b6018381618e4bce3402cd63c8>, P0 Baseline, gate-critical,
Track Verification, Status Backlog, dependency G6.04, estimate 4 h).** Paper-only
preparation per the G6/G7 readiness sequence
(`evidence/tracking/g6-g7-readiness-audit-2026-12-03/report.md`, sequence step 2);
**not** a G6.05 closure, not a review record, no execution of any simulation, and no
gate/status change. This is a concrete, checkable spec (inputs, expected observations,
pass/fail criteria) that could be executed later under a fresh owner grant.

Card acceptance (live, fetched 2026-12-03): *"Reset-load-run and baseline pin checks
pass on the mapped netlist; specify whether timing annotation/equivalence checking was
used and supported; unsupported checks are disclosed."* Card output: *"Supported
gate-level tests and an explicit RTL/netlist equivalence verification disposition."*
Card body: *"Use the official template's gate-level route. Do not claim formal
equivalence or timing-annotated simulation unless it was actually performed. Preserve
memory-model and initialization assumptions."*

Linked requirements (live cards, fetched 2026-12-03):
- REQ-021 Independent verification and traceability — "checkers derive from contracts,
  not duplicated RTL; directed and seeded random tests cover all required cases;
  exclusions reviewed."
- REQ-008 Reset and loss-of-state recovery — "Reset tests cover loader, idle and active
  execution; program-valid clears; outputs assume defined states; reselect-reset-load-run
  works."
- REQ-013 Program-load validity and execution bounds — "Loader length/range checks,
  commit/start rule, interrupted load and invalid entry address tests pass; integrity
  mechanism is specified and tested."

## 1. Scope and DUT

DUT under test (the "mapped netlist" of record):

| item | value | source / verification |
|---|---|---|
| netlist of record | `runs/phys-01/final/nl/tt_um_g3_c128_256.nl.v` (flow project `g406-hardening-20261118/c128`) | sha256 `7b0a1e8134a6d5d5ea3140a61bb31f7535aaaf725cd32afe68a0c27b0cbd9439`, 7,731,635 bytes, 264,617 lines, single top module `tt_um_g3_c128_256`; hash recomputed read-only 2026-12-03 (was a pending inventory item — `final/` files were outside the G4.07 draft read scope) |
| top ports | `clk, ena, rst_n, ui_in[7:0], uio_in[7:0], uio_oe[7:0], uio_out[7:0], uo_out[7:0]` | netlist header (read-only) |
| related netlist variants (NOT the DUT; disclosed for identity) | step-06 synth netlist sha256 `1305f60f55e11f738f59eb4b6365db190d39f0e2eecfaa16dc26313d30181f98`; step-44 post-detailed-route netlist sha256 `72c3b2c5defcbc6c21e5994455c8b8683538922e1251cc75994248bc37fb056a` (matches the crosswalk value `72c3b2c5…`) | recomputed read-only 2026-12-03 |
| cell models | PDK `ihp-sg13cmos5l` corner libs under `runs/phys-01/final/lib/<corner>/` | flow output; deck hash-pinned per freeze-manifest `tt_deck_full_hash_inventory` |
| SDF (timing annotation) | `runs/phys-01/final/sdf/<corner>/tt_um_g3_c128_256__<corner>.sdf`, one per corner (fast/typ/slow), ~26.4 MB each; recomputed read-only 2026-12-03: fast `56875feb…da73a`, typ `fde42964…103a`, slow `347cd9ff…2c3f` (full 64-char values in the execution record) | flow output (54-rcx/55-stapostpnr) |
| clock | `clk`, period **49.9950005 ns** (20,002,000 Hz), 0.5 ns uncertainty, propagated | frozen `config.json` `75cee057…` + `constraints/screening.sdc` `78ac1cd6…` (G6.01 draft §1) |
| corners (for SDF selection) | `nom_fast_1p32V_m40C`, `nom_typ_1p20V_25C`, `nom_slow_1p08V_125C` | freeze-manifest `identities.corners` |

Frozen stimulus and reference (all from the G4.07 freeze manifest,
`evidence/G4/g407-freeze-20261118/freeze-manifest.json`, read-only):
- **15 baseline workload cases** (`sets.baseline_loaded_programs`): uart-tx, uart-rx,
  spi-m0..m3, i2c-w100/w400/r100/r400/repeated-start/stretch-ok/stretch-timeout/ACK/NACK.
  Per case: frozen `image.bin`/`img.img`, `program.json`, envelope `scenarios/*.json`,
  and the B17 s3-full-baseline reference terminal (done/fault/ticks/tx/rx/reason),
  re-verified 15/15 exact in G4.05 (`recon-*.json` verdict EXACT).
- **s3 reference terminal table** (B17, fresh runs 2026-11-17,
  `evidence/G4/g404-switching-2026-11-17/work-report-b17.md` §3): 15 segments, 332 frames,
  14 done + 1 designed fault (`run_i2c_sto`: fault=1, reason=0x11, ticks=100000),
  24/24 STOPPED wire cross-checks.
- **RTL behavior baseline**: G4.01 10/10, G4.02 8/8, G4.03 10/10, G4.04 6/6 (620 frames,
  25 terminals) PASS on B17; G5.01 verification closure 149/149 PASS, zero DUT defects.
- **Harness pattern** (reused, DUT swapped): G4.01 runner
  `evidence/G4/g401-uart-2026-11-16/tb/run_g401.py` (scenario JSON -> generated TB ->
  iverilog 12.0 `-g2012` -> vvp -> independent checker `check_g401.py` re-parsing
  `native.log` + VCD from scratch), pin model `raw_pins[g] = oe[g] ? value[g] : (peer_oe[g] ? peer_val[g] : 1'b1)`
  (released pad reads pulled-up 1), per-protocol peers, G3.05 nibble host master.
- **Contracts**: `docs/interfaces.md` (G1.03 wire rev 1, owner-approved 2026-10-16
  provisional baseline), `docs/reset-recovery.md` (G1.06 reset/STOP/recovery contract),
  `docs/operation-config-contract-v1.0` (promoted at the G4.07 freeze).

## 2. Global test-environment spec (all tests)

1. **DUT**: the section-1 netlist of record, unmodified; compiled with PDK corner cell
   models. No RTL of any kind in the DUT compilation unit (gate-level only).
2. **Simulator**: 4-state, SDF-capable where the annotation runs require it. Candidate
   tools: Icarus Verilog 12.0 (functional matrix) and/or Verilator (functional + SDF
   where supported). Final choice recorded in the execution record; the spec is tool
   agnostic. Time precision 1 ps; 1 harness tick ≡ 1 DUT rising edge.
3. **Clock**: `clk` period exactly **49.9950005 ns** in all runs (the frozen nominal).
   Reference terminal tick counts are DUT-clock-tick based (`run_ticks`, 21-bit,
   `d_result[100:80]`), so they remain directly comparable to the frozen B17 s3
   references. (The G4 RTL harness used 50 ns ticks; that is an RTL-level reference
   convention, not a G6.05 requirement.)
4. **`ena`**: held 1 except in T1.4. `ui_in[7]` (reserved) held 0 throughout.
5. **Pin model**: released `uio` pad reads pulled-up 1; peer drivers as in G4.01–G4.03
   (ideal; no pad/board electrical characterization — screening-level only, REQ-020).
6. **Memory initialization**: netlist SRAMs (image 256 B, TX/RX staging 16 B each, host
   staging 24 B) are **left uninitialized (X)** in the testbench — no `initial` blocks,
   no forced memory fills. This mirrors silicon power-up and tests the contract rule
   "Do not require image/TX/RX RAM contents to be zero" (reset-recovery.md §2.3) plus
   the initialized-range read guards. This is the card's "Preserve memory-model and
   initialization assumptions" item made concrete.
7. **X-escape monitor**: on every clock edge, the checker samples all 8 output groups
   (`ui`-side outputs `uo_out`, `uio_out`, `uio_oe`) and asserts **zero X/Z** outside
   the defined reset window of each test. Any X escape is an automatic FAIL (unmapped
   behavior / uninitialized data escaping).
8. **Evidence per test**: generated/used TB, `native.log`, `trace.vcd`, `verdict.json`
   (checker verdict with pass/fail + reason), tool + versions, netlist/cell/SDF hashes.
   Results table + SHA-256 manifest in `evidence/G6/g605-gate-level-<date>/`;
   work-log + Notion entry per the owner rule (at execution time, under grant).

## 3. Test families, inputs, expected observations, pass/fail

### T1 — Reset (REQ-008; contract: reset-recovery.md §2 "Reset and selection sequence")

| # | Inputs | Expected observations | Pass/fail |
|---|---|---|---|
| T1.1 cold reset (initial) | `clk` running (49.9950005 ns), `ena=1`, `rst_n=0` held **10 rising edges** (499.950005 ns — exceeds both contract minima: ≥200 ns and ≥4 edges), `ui_in=8'h00` (H_VALID=0, R_READY=0, STOP=0), `uio_in=0`, memories X | While `rst_n=0` (every edge and at deassertion, sampled before the next edge): `uio_oe=8'h00`, internal `uio_out=8'h00`, `uo_out=8'h00` (H_READY=0, R_VALID=0, RUNNING=0, ALERT=0); no X. Deassert `rst_n` at T0 with `clk` running: outputs remain released/ready/valid low through the first **two** rising edges; on the **third** rising edge H_READY=1 (request-ready), state EMPTY (0x01) per STATUS; counters/lengths/reasons read 0 | All observations exact; 0 X-escapes |
| T1.2 reset during RUN | Load + start the `uart-tx` baseline case (T3.1 stimulus); while RUNNING=1 (≈ tick 1000, well inside the 29113-tick run) assert `rst_n=0` for 10 edges, then deassert | During reset: `uio_oe=8'h00`, `uo_out=8'h00`, RUNNING=0; execution does not advance (no nibble transfer on reset edges). After deassertion: EMPTY, request-ready after 3rd edge; STATUS: state 0x01, image-valid=0, counters=0; a subsequent BEGIN requires a full fresh load (no retained image) | All observations exact; no execution resumed from retained state |
| T1.3 reset during LOAD (interrupted load, REQ-013) | BEGIN_LOAD, 3+ `image_we` frames accepted (state LOAD, 0x02), then `rst_n=0` for 10 edges, deassert | After deassertion: EMPTY (0x01); image-valid=0; accepted/declared lengths=0 (program-valid cleared); no partial image executable (a fresh BEGIN+full load+COMMIT is required) | All observations exact; no stale-image execution |
| T1.4 `ena` deselection (loss-of-state) | Reach READY (state 0x03, committed image) in `uart-tx` load; drive `ena=0` for 2 edges; then `ena=1` without reset | On the `ena` falling edge (same edge, safety masking priority 1): `uio_oe=8'h00` and `uo_out=8'h00` masked immediately; session invalidated. After `ena` re-1: H_READY stays 0; no resume from retained registers; reselect requires reset + discovery/load/commit/arm/start (REQ-008 "reselect-reset-load-run works") | All observations exact |
| T1.5 X/init independence | T1.1 and T3.1 with all netlist memories X (global spec item 6) | Identical outputs to the initialized-memory reference; 0 X-escapes in every test of this spec (global monitor, item 7) | 0 X-escapes across the whole matrix |

### T2 — Load (REQ-013; contract: interfaces.md frames, operation-config-contract v1.0)

Stimulus comes from the frozen per-case `scenarios/*.json` + `program.json` (the host
nibble master replays them verbatim); the netlist DUT replaces the RTL DUT.

| # | Inputs | Expected observations | Pass/fail |
|---|---|---|---|
| T2.1 full load sequence (per case, all 15) | Host sequence per frozen scenario: CLEAR → STATUS/DISCOVER → BEGIN_LOAD → N `image_we` frames (frozen image bytes) → K `tx_we` frames → COMMIT (CRC-valid) → ARM_DATA → STATUS | Every frame CRC ok; state path EMPTY(0x01) → LOAD(0x02) → READY(0x03) with armed after ARM_DATA; STATUS fields (accepted/declared lengths, image-valid, armed) match the frozen scenario expectations; ALERT=0 | 15/15 exact |
| T2.2 malformed COMMIT (bad CRC) | As T2.1 but with the COMMIT frame's payload CRC corrupted (transport-level reject, not a semantic fault) | Transport rejection per contract ("A malformed COMMIT follows ordinary transport rejection without image/data mutation"): state stays LOAD, image-valid=0, no data mutation (STATUS lengths unchanged); a following good COMMIT proceeds to READY; no FAULT state from this event alone | Rejection observed, zero mutation |
| T2.3 out-of-range / interrupted load | (a) `image_we` beyond declared bounds; (b) interrupted load = T1.3 pattern re-verified as a load-path test (s5-interrupted-loads precedent, RESETMID ticks=8 in the RTL reference) | (a) rejected without mutation (execution bounds: "out-of-range accesses … stop execution before a bad memory write"); (b) after reset, EMPTY with zeroed lengths; no partial image readout | Rejection + no mutation |
| T2.4 commit/start while RUN (busy-run) | During a live run, send COMMIT (and ARM_DATA) frames | BUSY_RUN rejection per contract (RUN row: "other commands BUSY_RUN"); the run continues to its normal terminal (s6-busy-run precedent: 2 runs, 2 terminals, 0 CRC failures) | Run completes to reference terminal |

### T3 — Run and baseline pin checks (the 15 frozen baseline cases)

| # | Inputs | Expected observations | Pass/fail |
|---|---|---|---|
| T3.1 15 baseline cases (functional GLS, memories X) | Each frozen case (image + program + scenario) on the netlist, single-simulation s3-style sweep preferred (as B17 s3: 15 segments in one simulation) | Terminal state per segment **exactly** equals the B17 s3 reference table: uart-tx (done, ticks 29113, tx 16), uart-rx (28084, rx 16), spi-m0 (5049, 16/16), spi-m1 (5049, 16/16), spi-m2 (5353, 16/16), spi-m3 (5049, 16/16), i2c-w100 (27971, 16/16), i2c-w400 (8771, 16/16), i2c-rs (3499, tx 2), i2c-stretch-ok (1521, tx 2), i2c-stretch-to (**fault**, reason 0x11, ticks 100000), i2cack (676, tx 1), i2cnk (596, reason 0x02, tx 1), i2c-r100 (27654, rx 16), i2c-r400 (8454, rx 16); 0 CRC failures, 0 budget overruns; captured pin byte sequences **byte-identical** to the frozen G4.01–G4.03 goldens (e.g., uart-tx image sha `a86b709c…`, uart-rx `b7f6bbb9…`) | 15/15 terminals exact; traces byte-identical |
| T3.2 RUNNING pin discipline | All T3.1 runs | `uo_out[6]` (RUNNING) = 1 **iff** state==RUN on every edge; 0 in reset/STOP/link-blocked windows (G1.03: "0 except RUN") | 0 violations across the sweep |
| T3.3 ALERT pin discipline | All T3.1 runs | `uo_out[7]` (ALERT) = 0 on reset and during all 14 clean runs; =1 from the designed fault terminal of `run_i2c_sto` onward until RECOVER (sticky); no spurious ALERT | 0 spurious; fault ALERT correct |
| T3.4 physical STOP mid-RUN | On ≥2 cases (spec: `uart-tx` and `i2c-w100`): drive `ui_in[6]` (STOP) high for **2 full edges** (10 ns setup / 5 ns hold per edge) mid-RUN; release, then send STATUS | While STOP high: all protocol OEs clear (`uio_oe=8'h00`), H_READY=R_VALID=0, no nibble transfer accepted on a STOP edge; state STOPPED (0x07) with the interrupted-run tick count (B17 STOPPED wire-check pattern: 24/24 in the RTL reference); after STOP sampled low: parser byte-aligned, request-ready after that edge; RECOVER returns to EMPTY | All observations exact; STOPPED STATUS decodes state=0x07 with exact ticks |
| T3.5 SDF-annotated run (typ corner) | T3.1 stimulus with `final/sdf/nom_typ_1p20V_25C/…sdf` (26.4 MB, sha `fde42964…`) and the exact 49.9950005 ns clock; minimum subset: one TX, one RX, one I2C-100k, one I2C-400k case (spec: `uart-tx`, `uart-rx`, `i2c-w100`, `i2c-r400`); all 15 preferred | Identical terminals and pin traces to T3.1; record the simulator's SDF support level (full/partial), SDF depth, warnings; **if the chosen tool cannot honor SDF**, run the subset un-annotated instead and record "timing annotation NOT supported by <tool> — disclosed" (card: do not claim it unless performed) | Annotated runs PASS, or non-support disclosed with the un-annotated fallback PASS |
| T3.6 watchdog (extended, optional) | Spinning program (no END) per the G3.01 matrix §3 watchdog row | `run_ticks` reaches 2,000,000 → fault reason 0x10 (one long test; ticks recorded) | Fault terminal exact |

### T4 — Pin (baseline pin checks; G1.03 pin map + G1.06 OE/OD rules)

| # | Inputs | Expected observations | Pass/fail |
|---|---|---|---|
| T4.1 OE mask integrity | All T1–T3 waveforms | For every pin g and every edge: `uio_oe[g]=0` ⇒ netlist `uio_out[g]` is released (z; pin model reads pulled-up 1); no pin is driven while its OE bit is 0 (G1.03: "OE=0, internal output value=0"; "uio_oe=0 means all eight protocol pins released") | 0 violations |
| T4.2 open-drain behavior | I2C and SPI OD-configured pins (route mode 2) during their runs | DUT never drives High on OD pins (drive-Low or release only; "OD only low/release" per G1.06 state table RUN row); released lines read 1 only via the pin-model pull-up | 0 driven-High events on OD pins |
| T4.3 host/reserved discipline | All runs | Host model never drives `uo_out` (host input only, G1.03); nibble transfers occur only on edges with H_VALID & H_READY high (data stable 10 ns setup / 5 ns hold); `ui_in[7]` held 0 and ignored | 0 violations |
| T4.4 uio_in sampling | RX cases (`uart-rx`, `i2c-r100/r400`, SPI) | DUT samples `uio_in` (observed pins) per the pin model on the rising edge; RX readback (READ_RX) byte-identical to frozen goldens (covered by T3.1) | 0 mismatches |

### T5 — Equivalence and annotation disposition (card acceptance items 2–3)

| # | Action | Expected record | Pass/fail |
|---|---|---|---|
| T5.1 RTL↔netlist formal equivalence | If a formal equivalence tool is available in the official environment (e.g., a Yosys-based equiv flow over the frozen 7-file RTL set, freeze-manifest hashes, vs the section-1 netlist): run it, record tool, version, setup, verdict | Either a PASS/FAIL equivalence verdict with evidence, or the explicit disposition **"formal equivalence NOT performed — tool unavailable in the official environment; basis: behavioral parity (T3.1 exact terminals + T3.5 SDF subset) plus the RTL-level closure (G4.01–G4.04 all PASS on B17, G5.01 149/149, zero DUT defects)"**. A "not performed" disposition with this basis is acceptable per the card; a claimed equivalence without execution is a gate failure | Disposition recorded, truthful |
| T5.2 timing-annotation support record | From T3.5: simulator, SDF file + corner, support level, depth, warnings | One-paragraph supported/unsupported statement | Recorded |
| T5.3 unsupported-checks disclosure | Enumerate every check NOT performed in this matrix and why: pad/board timing (screening I/O assumptions only, REQ-020), silicon (hardware not received), multi-corner GLS (typ corner specified; fast/slow optional), FPGA bring-up (Glasgow C3 owner-reserved — no project FPGA access), any other exclusion | Disclosure list in the G6.05 evidence report, reviewed per REQ-021 "exclusions reviewed" | List complete |

## 4. Overall pass/fail criteria for G6.05 evidence

1. T1: 5/5 PASS; T2: 4/4 PASS; T3: 15/15 terminals exact + T3.4 2/2 + T3.5 PASS-or-disclosed (+ T3.6 if run); T4: 4/4 PASS.
2. 0 X-escapes on any output group in any test (global monitor).
3. T5 disposition recorded truthfully (equivalence performed-or-not; annotation supported-or-not; unsupported checks listed).
4. All evidence per spec §2 item 8 (verdicts, logs, traces, hashes, tool versions) archived with SHA-256 manifest.
5. Any deviation from the frozen references (ticks, traces, states) is a FAIL and preserved (failed results retained; no silent re-runs overwriting evidence).

## 5. Assumptions

1. The 15 frozen baseline cases (G4.07 manifest `baseline_loaded_programs`, B17 s3
   references re-verified 15/15 in G4.05) constitute the "baseline pin checks" set; the
   s3 terminal table of `work-report-b17.md` §3 is the expected-observation reference.
2. `final/nl/tt_um_g3_c128_256.nl.v` is the "mapped netlist" of record (the flow's final
   streamed-out netlist matching the layout); step-06/step-44 netlists are intermediate
   variants and are disclosed, not substituted. If G6.02 produces a new release-candidate
   run (e.g., changed constraints), this spec re-runs against the new run's `final/nl`
   netlist with updated hashes (change rule, no result-set combination).
3. The G4.01–G4.04 harness pattern (generated TB, per-protocol peers, G3.05 nibble host
   master, independently authored checker, Icarus Verilog 12.0) is reusable with the DUT
   swapped to the netlist; the SDF-capable tool (Verilator or an SDF-enabled flow) is
   selected at execution time and recorded.
4. All GLS runs use the exact 49.9950005 ns period; reference tick counts remain directly
   comparable because they are DUT-clock-tick based.
5. Netlist memories are left X (silicon-like power-up); the design's initialized-range
   guards must prevent X escape (contract: RAM contents need not be zeroed at reset).
6. Reset/STOP durations follow `reset-recovery.md` (≥200 ns and ≥4 edges; STOP ≥2 edges
   with 10/5 ns setup/hold), with the 10-edge reset margin used in T1.
7. Screening-level pin model (ideal pull-ups) only; no pad/board electrical claims
   (REQ-020; G6.01 draft §2 qualification).
8. This spec tests B17 (`baseline-hw-v0.1` / `57c21a7…`); D07-v2 `ffe5f64` is a disclosed
   candidate only and is out of scope unless the owner promotes it with re-freeze.

## 6. Non-claims

- **Draft only.** No gate-level simulation, no HDL work, no native run, no checker, no
  fixture has been executed for this task; nothing in this document is a test result.
- No formal-equivalence or timing-annotation claim is made (neither has been performed).
- No gate or status change: G6.05 remains Backlog, G6 remains Planned; G6.04 (the
  dependency) has not been closed.
- No board, no FPGA (Glasgow C3 is owner-reserved; no project FPGA access), no silicon,
  no publication.
- Facts are copied read-only from the frozen records cited (freeze manifest, crosswalk,
  work reports, contracts) and from read-only hash recomputations of run outputs on
  2026-12-03; no frozen artifact was modified.
