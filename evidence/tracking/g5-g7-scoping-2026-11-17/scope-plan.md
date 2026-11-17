# Scope plan — G4.05 → G4.07, G5, G6, G7

**Prepared:** 2026-11-17 (read-only planning; no repo files modified except this tracking dir)
**Work repo:** `/home/dev/protocol-emulator-asic-qwen` (local; no git writes)
**Purpose:** engineering scope so the parent can execute G4.05–G4.07, then G5, G6, G7 in order after G4.04 closes.
**Sources:** Notion stage gates + all WP cards (raw responses in `sources/`), repo docs listed in §2. All Notion fetches read-only (notion-search / notion-fetch).

Status in the Notion DB for G4.05–G7 WPs: `Backlog`; stage `State: Planned`. These are owner-managed properties, not actuals (see §7 Limitations).

---

## 1. Baseline entering G4.05 (verified in repo)

- **Implementation:** C128 descriptor engine (ADR-001), 16-row × 16-byte = 256 B FF program image, 16 B TX + 16 B RX FF buffers, no SRAM, 20 MHz ±100 ppm (49.995 ns screening), 8×4 tiles (ADR-003, confirmed official 2026-11-09).
- **Host:** `g303_nibble_host` — B16 (sha256 `08699ef5ec52b919...`) is the G4.01–G4.04 baseline. **B17 is in flight** (G4.04 closure worker): OP_STAT concat fix so the full 21-bit `run_ticks` transmits contiguously at `[100:80]` of the STAT result (G3.03 results v1.0 §5), matching G1 `interfaces.md` STATUS payload `[13:16] elapsed_RUN_cycles`; B16 transmitted only sparse 5-bit slices. C128 core untouched by B17. G4.04 also gains the i2cack/i2cnk segments in the s3 full-baseline sweep (13 → 15 segments).
- **Done (B16 simulation evidence, committed):** G4.01 UART 10/10 (commit 7909dc3), G4.02 SPI 8/8 (8246329), G4.03 I2C 10/10 (aa928c5). G4.04 6/6 selected matrix PASS on B16 but **OPEN** after closure audit (`report-v1.1-audit.md`); B17 rerun pending.
- **Physical baseline:** G3.06 integrated checkpoint `tt_um_g3_c128_256` — 0 OpenROAD/Magic DRC, 0 LVS, setup/hold clean all 3 corners, **69.1% core utilization** (835,306 um² stdcell; CD-1 retired the 40% objective; binding criterion = 8×4 fit, met). Flow: LibreLane 3.1.0.dev3 pinned d109140b, ihp-sg13cmos5l. **Physical provenance is B15, not B16/B17** — G4.06 must re-run on the final host.
- **Contract constants (docs/interfaces.md §3, docs/workloads.md §3, docs/resource-budgets.md):** response budgets **16 cycles** (DISCOVER/STATUS/BEGIN/ARM/READ/RECOVER/START/STOP + ordinary rejects), **256 cycles** (WRITE_IMAGE), **512 cycles** (COMMIT); host no-progress **65,536 ticks**; RUN watchdog **2,000,000 ticks** (21-bit); I2C SCL-release/bus-acquisition wait **22,000 ticks** (16-bit); image cap 128–256 B (transport max 256); TX16/RX16; host request staging 24 B + response snapshot 24 B; max frame payload 24 B.
- **Execution cost model (docs/architecture-spec-v1.0-draft.md §6, docs/work-log.md, docs/g3-execution-context.md):** non-spin row-to-row **19 ticks** (fetch pipeline); `WAIT_N` occupies **N+19 ticks**; PHASE row entry = previous commit + 19 plus programmed phase-activity ticks; host load protocol is one-time, **outside run_ticks** (21+N+K negedges; 256 B image = 277 ticks); `run_ticks` 21-bit relative to start acceptance.

---

## 2. Repo docs consulted (reuse basis)

`docs/interfaces.md` (G1.03 host/pin contract), `docs/requirements.md` (G1.01 REQ-001…028), `docs/workloads.md` (G1.02 wire contracts), `docs/verification-plan.md` (G1.05 matrix, formal targets, V24), `docs/resource-budgets.md` (G1.04 budgets), `docs/reset-recovery.md` (G1.06 states/faults), `docs/operation-config-contract-v1.0-draft.md` (C128 signals/status), `docs/architecture-spec-v1.0-draft.md` (cost/fault model), `docs/info.md`, `docs/adr/ADR-001|002|003.md`, `PROJECT_CONTEXT.md`, and the G4.01–G4.04 evidence layouts (`evidence/G4/<wp>-<date>/{report.md, PROGRESS.md, manifest.sha256, out/, scenarios/, tb/, tools/}`) + `evidence/G3/g306-integrated-checkpoint-2026-11-15/checkpoint-report.md`.

---

## 3. G4.05 — Reconcile timing, memory and host budgets

**Card (Notion):** `wp-G4.05.json` · Task ID G4.05 · Track Architecture · P0 Baseline · est. 4 h · gate-critical.
**Dependency IDs:** `G4.04` (DB). Planned dates (properties, not actuals): start/finish 2026-12-04.

**Acceptance (verbatim):**
> Program/configuration storage fits; every critical interval accounts for branches, synchronization, memory and stalls; finite transfer/service assumptions match tests.

**Output (verbatim):**
> Per-workload execution/storage table and model-to-pin-trace reconciliation.

**Problem (verbatim):**
> Actual programs may exceed model budgets or rely on undocumented host service.

**Stage exit criteria (G4, verbatim):**
> Baseline contracts pass; program memory fits; physical checkpoint remains viable; hardware/interface revision frozen for held-out protocol test.

**Stage exit-review item this WP owns (G4, verbatim):**
> Reconcile modeled cycles with pin-event traces.

**Card body constraints (verbatim excerpts):**
> Do not infer worst-case timing from the fastest or average trace. Record the path argument and the assumptions that make it bounded.

### Deliverables → likely repo artifact paths

| Deliverable (from card Output) | Likely path |
|---|---|
| Per-workload execution table (15 baseline programs) | `evidence/G4/g405-budgets-2026-MM-DD/execution-table.md` (+ `.json`) |
| Per-workload storage table (image/TX/RX/staging vs caps) | same dir, `storage-table.md` (+ `.json`) |
| Model-to-pin-trace reconciliation (per-row decomposition vs measured run_ticks) | same dir, `reconciliation.md` + per-program `recon-<prog>.json` |
| Response-budget verification (16/256/512 per opcode from host logs) | same dir, `response-budgets.md` |
| WP report + manifest + progress | `report.md`, `manifest.sha256`, `PROGRESS.md` (G4 layout convention) |
| Work-log entry | `docs/work-log.md` (append-only) |

### The budget reconciliation table to build

Inputs (all verified above): the 15-program measured tick set, the 19-ticks/row cost model, and the contract constants. The table must, per program, decompose measured `run_ticks` into per-row fetch (19 t) + WAIT (N+19 t) + PHASE (programmed durations), show the arithmetic against the program source rows, and close to the measured value. Pre-computed anchors below; the parent must fill the per-row decomposition (program sources are in each G4.0X `tools/goldens/` + G2.04 `cycle-budget.md`).

**A. Execution (run_ticks) — measured reference vs 19-ticks/row model** (1 tick = 50 ns @ 20 MHz; B16 simulation; all values verified in repo evidence):

| # | Program | Image | Measured ticks (B16) | Terminal | Fetch-only floor (rows×19) | WAIT/PHASE share (measured − floor) | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | UART TX 115200 16B | 256 B / 16 rows | 29,113 | done reason 0x01 | 304 | 28,809 | G4.01 g1/g3 |
| 2 | UART RX 115200 16B | 256 B / 16 rows | 28,084 | done reason 0x01 | 304 | 27,780 | G4.01 g2/g4 |
| 3 | SPI m0 1 MHz 16B | 256 B / 16 rows | 5,049 | done reason 0x01 | 304 | 4,745 | G4.02 s1/s5 |
| 4 | SPI m1 1 MHz 16B | 256 B / 16 rows | 5,049 | done reason 0x01 | 304 | 4,745 | G4.02 s2/s6 |
| 5 | SPI m2 1 MHz 16B | 256 B / 16 rows | 5,353 | done reason 0x01 | 304 | 5,049 (= 4,745 + 16×19 SCK-restore rows) | G4.02 s3/s7 |
| 6 | SPI m3 1 MHz 16B | 256 B / 16 rows | 5,049 | done reason 0x01 | 304 | 4,745 | G4.02 s4/s8 |
| 7 | I2C w100 16B | 256 B / 16 rows | 27,971 | done reason 0x01 | 304 | 27,667 | G4.03 s1/s10-run2 |
| 8 | I2C w400 16B | 256 B / 16 rows | 8,771 | done reason 0x01 | 304 | 8,467 | G4.03 s2 |
| 9 | I2C repeated start | 240 B / 15 rows | 3,499 | done reason 0x01 | 285 | 3,214 | G4.03 s5 |
| 10 | I2C stretch-ok | 208 B / 13 rows | 1,521 | done reason 0x01 | 247 | 1,274 (incl. 500-t stretch window) | G4.03 s6 |
| 11 | I2C stretch-timeout | 208 B / 13 rows | 100,000 | **fault reason 0x11** (WAIT limit, by design) | 247 | 99,753 (LIMITABS expiry) | G4.03 s7/s10-run1 |
| 12 | I2C r100 16B | 256 B / 16 rows | 27,654 | done reason 0x01 | 304 | 27,350 | G4.03 s8 |
| 13 | I2C r400 16B | 256 B / 16 rows | 8,454 | done reason 0x01 | 304 | 8,150 | G4.03 s9 |
| 14 | I2C ack-branch | 240 B / 15 rows | 676 | done reason 0x01 | 285 | 391 | G4.03 s4 |
| 15 | I2C nack-branch | 240 B / 15 rows | 596 | done reason 0x02 | 285 | 311 | G4.03 s3 |

Known structural anchors to use in the decomposition (from repo docs/evidence, not new claims): UART bit = 174 ticks (G4.01 §4.2/peer grid); SPI 1 MHz = 20 ticks/bit, 312 ticks/byte incl. 172-t gap (ADR-002); I2C dw = 100 t (100 kHz) / 25 t (400 kHz) half-period (G4.03 §2); I2C read NACK slot = dw+38 (G4.03 §5); SPI m2 +19 t per restore row (G4.02 §4); host load one-time cost outside run_ticks = 21+N+K negedges, 277 t for 256 B (arch-spec §6).

**B. Headroom vs contract limits (mechanical checks the table must carry):**

| Limit (source) | Value | Worst measured | Headroom |
|---|---|---|---|
| RUN watchdog (interfaces.md §3; workloads.md §3) | 2,000,000 ticks | 100,000 (stretch-TO, by-design fault) | 20×; nominal max 29,113 → 68.7× |
| I2C short wait (SCL release/bus acquisition) | 22,000 ticks | stretch-ok run total 1,521 incl. one 500-t stretch | each individual wait must be shown < 22,000 from per-wait traces |
| Image capacity (interfaces.md §5 BEGIN envelope; ADR-003) | ≤256 B / 16 rows | 256 B / 16 rows (9 programs) | 0 slack at cap — 16-row cap is binding for the 9 256-B programs |
| TX buffer (ADR-003; DISCOVER TX_capacity) | ≤16 B | 16 B (UART/SPI/I2C-w16) | 0 slack — binding |
| RX buffer | ≤16 B | 16 B (UART-RX/SPI/I2C-r16) | 0 slack — binding |
| Host request payload staging (interfaces.md §6) | ≤24 B | WRITE_IMAGE max LEN=18 | 6 B slack |
| Host response snapshot (interfaces.md §6) | ≤24 B | DISCOVER payload 24 B | 0 slack — binding |
| Host no-progress / host-gap timeout | 65,536 ticks | n/a during RUN (no host byte service required in RUN, interfaces.md §6.5) | must be stated per program: RUN does not depend on host |
| Response budget (interfaces.md §3) | 16 / 256 / 512 cycles per opcode class | G4.01–04 host logs carry per-frame BUDGET records | every frame in the 15-segment G4.04 s3 sweep must be within its opcode budget |
| FF storage total (resource-budgets.md) | image 256 + TX 16 + RX 16 = 288 B + counters | as implemented in C128 (ADR-003) | fits; itemize control metadata/counters per G1.04 rule |

**C. What the reconciliation must additionally cover (from Acceptance + card body):**
1. Every critical interval (WAIT/PHASE/deadline) accounts for branches, synchronization, memory and stalls — i.e., the per-row decomposition includes the 19-t fetch of the *next* row where it overlaps (WAIT_N = N+19 t is the model's own accounting; show it, don't assume it).
2. Finite transfer/service assumptions match tests: ARM_DATA finite TX/RX counts (no streaming), host preload/run/drain (no host byte service in RUN) — cite the G4.04 s3 sweep as the single-run evidence all 15 programs share one DUT.
3. No undocumented host service: list every host command each program uses (BEGIN/WRITE/COMMIT/ARM/START/STOP/READ_RX/RECOVER/STATUS/DISCOVER) and confirm each is in the interfaces.md §5 command set.
4. Worst-case path argument per the card body: for each program, state the assumptions that make the measured tick count bounded (clock bounds ±100 ppm, peer envelopes from workloads.md) — do not extrapolate from the fastest trace.
5. Re-run requirement: measured ticks are B16 values; B17 is a host-only (OP_STAT) change, so C128 run_ticks are expected unchanged — the table must record this expectation and re-verify against the G4.04 B17 rerun logs before G4.07 freeze (entry/exit check below).

### Entry / exit checks
- **Entry:** G4.04 closed (B17 rerun 6/6 + i2cack/i2cnk segments in s3, report final, manifest, commit, Notion appended); G4.01–03 reports + manifests present; B17 host hash known.
- **Exit:** table A reconciles all 15 programs to measured ticks with per-row decomposition; table B headroom all green or deviation raised through D07; response budgets verified per frame; `report.md` + `manifest.sha256` + work-log entry written; Notion G4.05 updated with actuals (read-only fetch of the card after the fact for the record).

---

## 4. G4.06 — Harden the complete baseline design

**Card (Notion):** `wp-G4.06.json` · Track Physical · P0 · est. 4 h · gate-critical.
**Dependency IDs:** `G4.05`. Planned dates: 2026-12-05.

**Acceptance (verbatim):**
> All actual memories, loader and pin logic included; allocation/clock feasibility checked; deviations reopen the relevant decision rather than being omitted.

**Output (verbatim):**
> Complete-baseline official-flow checkpoint and updated physical metrics.

**Problem (verbatim):**
> The full baseline may no longer fit or meet timing after integration changes.

**Card body constraints (verbatim excerpt):**
> Retain build reports with source and configuration hashes. A checkpoint result is not final release sign-off.

### Deliverables → likely repo artifact paths

| Deliverable | Likely path |
|---|---|
| Complete-baseline physical checkpoint (B17 host + C128 core, 8×4, LibreLane 3.1.0.dev3 d109140b) | local run dir `/home/dev/protocol-emulator-asic-g3-physical/g406-hardening-<date>/c128/` (G3.06 pattern, 2.8 GB, not committed) |
| Evidence: metrics, DRC/LVS/STA/precheck reports, input manifest w/ hashes | `evidence/G4/g406-hardening-2026-MM-DD/{checkpoint-report.md, manifest.sha256, input-manifest.json, reports/}` |
| Updated physical metrics vs G3.06 (69.1% baseline, B15 provenance) | `checkpoint-report.md` delta table (G3.06 §2 pattern) |
| Deviation dispositions (any → reopen via D07, e.g., CD-1/CD-2 analogues) | `checkpoint-report.md` corrective decision record + `docs/change-record.md` |
| Work-log entry | `docs/work-log.md` |

### Major work items
1. Assemble the exact B17 design (5 C128 core files + B17 `g303_nibble_host` + G3.02 loader + G3.04 pin/timer/buffer paths + `tt_um_g3_c128_256` top) and record source/config hashes (input manifest).
2. Run the official LibreLane flow (same identity as G2.05/G3.06): synthesis → PnR → extraction → DRC/LVS → STA 3 corners → prechecks.
3. Check 8×4 allocation fit (DRC-clean, routing converged) and clock feasibility at 49.995 ns screening; record utilization, WNS/TNS, buffer growth, power, wirelength vs G3.06 (B15) and G2.05 (C128-only) baselines.
4. Any deviation (utilization, slew, hold, disconnected pins) gets a corrective decision record (CD-style) or reopens the relevant decision (ADR-003/CD-1) — never omitted.
5. Note for G6: this is a checkpoint, not sign-off (card body); G6.02 re-runs PnR as the release candidate.

### Entry / exit checks
- **Entry:** G4.05 exit checks green; B17 hash frozen for this run (no concurrent host changes); G3.06 flow inputs (LibreLane pin, PDK, deck) still valid.
- **Exit:** run complete with zero flow errors; DRC/LVS zero; setup/hold closed on supported corners or deviation dispositioned; metrics delta table written; all reports + hashes retained; `report.md`/`manifest.sha256`/work-log/Notion appended.

---

## 5. G4.07 — Review baseline and freeze hardware

**Card (Notion):** `wp-G4.07.json` · Track Release · P0 · est. 2 h · gate-critical.
**Dependency IDs:** `G4.06`. Planned dates: 2026-12-06.

**Acceptance (verbatim):**
> Baseline acceptance results reviewed; exact RTL, synthesis parameters, mapped hardware and loader/interface hashes frozen before selecting the held-out previously unimplemented protocol distinct from UART/SPI/I2C; residual bugs and change rules documented.

**Output (verbatim):**
> G4 review record and immutable hardware/interface/configuration tag.

**Problem (verbatim):**
> Flexibility testing needs a fixed hardware baseline that cannot be adjusted for the additional protocol.

**Card body constraints (verbatim excerpts):**
> Use D07 review template. Feature freeze does not prevent bug fixes, but any hardware change must be recorded and its effect on held-out evidence assessed.

### What the freeze requires (hash set)

The G4 stage page's planned output names the tag: *"a feature-freeze tag such as `baseline-hw-v0.1`"*. The freeze record must pin, by hash:

1. **Exact RTL** — 5 C128 core files (`g2_c128.sv` `1ff81bd5…`, `g2_record_fetch.sv` `197b805d…`, `g2_ac_serial_payload.sv` `647f631c…`, `g2_ac_pins.sv` `00c2aee1…`, `g2_ac_scalar_decode.sv` `a7c3c951…` per G4.01 §8) + **B17** `g303_nibble_host.sv` (hash to be taken from the closed G4.04 package) + G3.02 loader + G3.04 pin/timer/buffer paths + chip top `tt_um_g3_c128_256`.
2. **Synthesis parameters** — flow identity: LibreLane 3.1.0.dev3 pinned d109140b, ihp-sg13cmos5l PDK/deck/action versions, 8×4 die 1724.16×710.64 um, 49.995 ns screening clock, corner set (typ/slow/fast), uncertainty 0.5 ns, density/PL settings (G3.06 §1 flow identity block is the template).
3. **Mapped hardware** — G4.06 run outputs: mapped netlist, GDS, LEF, constraints, metrics, DRC/LVS/STA/precheck report hashes (the "physical checkpoint remains viable" exit-criteria element).
4. **Loader/interface** — B17 host revision, `docs/operation-config-contract-v1.0-draft.md` (v1.0-draft), `docs/interfaces.md` (G1.03) revision, DISCOVER/STATUS wire revision 1 constants (image_capacity 256, TX/RX 16, watchdog 2,000,000, short-wait 22,000, host-gap 65,536, nominal clock 20 MHz), and the STAT `[100:80]` run_ticks layout (G3.03 results v1.0 §5).
5. **Programs** — the 15 baseline program images (G2.04 goldens + G4.03 read programs) with sha256 (they are part of the baseline the held-out test contrasts against).

Deliverables → paths: `docs/g407-stage-review-record-v1.0.md` (D07 template; G3.07 pattern `docs/g307-stage-review-record-v1.0.md`), `evidence/G4/g407-freeze-2026-MM-DD/{freeze-manifest.json, review-record.md, manifest.sha256}`, git tag `baseline-hw-v0.1` (parent commits/tags; workers do not run git).

### Held-out protocol selection rules (from the docs — G4.07 acceptance, G5.05 acceptance, REQ-002/REQ-024, G5 stage exit review)

- Selection **postdates** the frozen RTL, synthesis-parameter, mapped-hardware and loader/interface hashes (G5.05 verbatim: "Protocol selection postdates frozen RTL…"; REQ-024: "no held-out protocol selected at G1").
- Must be a **previously unimplemented protocol distinct from UART/SPI/I2C** (G4.07 acceptance; REQ-024: "at least one previously unimplemented protocol distinct from UART/SPI/I2C").
- **Not sufficient:** a UART/SPI/I2C rate/mode/length variation, or host offload of the claimed timed behavior (G5.05 + REQ-024 failure checks).
- Must be mapped using **generic loaded operations through the same loader** and meet its declared finite resource/electrical/worst-case timing contract via an **independent data/pin-timing checker** on identical frozen hashes (REQ-024 pass).
- If hardware changes: **preserve the failed attempt, re-freeze, select a different unimplemented protocol** (G5.05 card body; G5 stage exit review; REQ-024).
- **Candidate protocols suggested by the docs: none.** The project docs deliberately do not name the held-out protocol (REQ-024 environment: "no held-out protocol selected at G1"). The only beyond-baseline protocols named anywhere are **USB/Ethernet, explicitly deferred stretch** (REQ-028, "Could/Deferred"; requirements.md §Deferred). They are out of scope for the baseline and the plan must not treat them as the held-out choice. **Selection is an owner decision** (per task context; the Notion Owner/Reviewer properties are owner-managed).

### Entry / exit checks
- **Entry:** G4.05 + G4.06 exit checks green; G4.01–04 reports final and committed; B17 hash and G4.06 mapped-hardware hashes available.
- **Exit:** D07 review record with accept/disposition against the G4 stage exit criteria (incl. all six exit-review checklist items); freeze manifest with the 5-part hash set; tag created; residual bugs + change rules documented (D07 change-control: any post-freeze hardware change recorded + held-out impact assessed); held-out protocol **not yet selected** (selection happens in G5.05, owner decision, postdates the freeze).

---

## 6. G5 — Verification closure and flexibility

**Stage (Notion):** `G5-stage.json` · Order 5 · State Planned · planned 2026-12-07 → 2026-12-20 (properties, not actuals).

**Stage exit criteria (verbatim):**
> Every Must requirement has passing or explicitly qualified evidence; no unresolved release-blocking bugs; extra protocol uses unchanged hardware.

**Stage entry (verbatim):**
> G4 baseline passes and hardware tag is fixed. Verification planning and checker construction began earlier; this stage performs closure.

**Stage planned outputs (verbatim):**
> `docs/verification-report.md`, requirement coverage matrix, reproducible random seeds, formal property results with assumptions, CDC/reset audit, bug log, held-out protocol program and frozen-hardware comparison.

**Stage exit review checklist (verbatim):**
- [ ] Exercise reset, host delays, full/empty buffers, boundary input phases and unsupported requests.
- [ ] Use independent protocol checkers and inject intentional implementation faults to evaluate test sensitivity.
- [ ] Distinguish bounded checking, unbounded proofs, simulation and analytical bounds.
- [ ] Select one additional protocol after freeze and implement it without RTL/parameter changes.
- [ ] If hardware changes are needed, record the failed held-out attempt; re-freeze and select a different held-out case.
- [ ] Review all Must requirements and critical bugs. Do not equate an AI review with independent human sign-off.

**Key concept (verbatim):** "A observed maximum execution time is not a guaranteed worst-case bound."

**WPs:** G5.01–G5.07 (cards in `sources/wp-G5.0x.json`). Dependencies (DB): G5.01 ← G4.07; G5.02 ← G5.01; G5.03 ← G5.01; G5.04 ← G5.01; G5.05 ← G4.07 + G5.04; G5.06 ← G5.02+03+04+05; G5.07 ← G5.06. All P0 gate-critical **except G5.02 (P1, not gate-critical)**. Planned dates: G5.01 12-07/09, G5.02 12-10, G5.03 12-11/12, G5.04 12-13/14, G5.05 12-15/17, G5.06 12-18/19, G5.07 12-20.

### G5.01 — Run adversarial and seeded regressions (P0, 6 h)
- **Acceptance (verbatim):** "Approved scope covers reset during activity, input phases, host delays, buffer boundaries and malformed requests; failures produce retained seeds and waveforms."
- **Output (verbatim):** "Directed/stress/seeded-random regression results and reproducible defect traces."
- **Card body:** reference D05; "Check expected failures and recovery, not only successful transfers. Every result identifies the hardware/program revisions."
- **Deliverables → paths:** `evidence/G5/g501-regression-2026-MM-DD/{scenarios/, out/<case>/, report.md, manifest.sha256, seeds.json}`; reuse G3.01 `run_case.py`/`run_dir.py` harness + G4.04 generator pattern; seeded random per verification-plan §Test construction: "10 reproducible seeds (0..9), 100 finite transfers per applicable case/seed; persist exact seed, case and source hashes".
- **Risks:** scope creep on "approved scope" — pin the scenario list from the stage exit-review first item + G1.05 test-construction bullets (reset sweep, host backpressure, buffer boundaries, malformed frames) before generating.

### G5.02 — Analyze critical safety invariants formally (P1, 4 h, not gate-critical)
- **Acceptance (verbatim):** "Program-valid gating, state/storage bounds and reset-safe controls assessed; bounded, unbounded, failed and unknown results distinguished; assumptions and vacuity checks reviewed."
- **Output (verbatim):** "Targeted properties, assumptions, proof/check configurations and classified results."
- **Card body (verbatim):** "Formal analysis is a Should-level assurance technique here; required functional behavior remains Must. If formal tooling is unsupported or inconclusive, record that result and use the reviewed alternative verification plan. Do not label a bounded pass a proof."
- **Deliverables → paths:** properties from verification-plan §Formal targets (P-VALID, P-BOUNDS, P-OE, P-STATE, P-STOP) → `evidence/G5/g502-formal-2026-MM-DD/{properties.sv, configs/, results/<prop>/, report.md}`.
- **Risks:** no formal tool established in this project yet ("Current ChipSim project does not establish these proofs" — verification-plan). Likely outcome: recorded unsupported/inconclusive result + alternative plan. That is an acceptable exit per the card.

### G5.03 — Audit response bounds and clock/reset crossings (P0, 5 h)
- **Acceptance (verbatim):** "Every claimed deadline has a valid bounded path under explicit environment assumptions; crossing schemes reviewed; external pad uncertainty not replaced by internal timing results."
- **Output (verbatim):** "Worst-case path arguments, crossing inventory and qualified timing-claim table."
- **Card body (verbatim):** "Review synchronization latency, pulse detection assumptions, timer granularity, reset release and buffer service. Simulation phase sweeps do not prove freedom from metastability."
- **Deliverables → paths:** `evidence/G5/g503-cdc-2026-MM-DD/{crossing-inventory.md, timing-claims.md, report.md}`; reuse `evidence/G3/g304-2026-11-12/{crossing-inventory.md, crossing-inventory pattern}`; deadlines to qualify: 16/256/512-c response budgets, 65,536 host-gap, 2,000,000 watchdog, 22,000 SCL wait, UART 12 ms RX complete-or-fault, SPI 0.35 ms, I2C 52.8 ms worst transaction (workloads.md §6.5).
- **Risks:** metastability/qualifier gap is intrinsic (simulation cannot prove it); keep claims qualified per REQ-020.

### G5.04 — Test checker sensitivity and review coverage holes (P0, 4 h)
- **Acceptance (verbatim):** "Intentional timing, branch, data or loader-valid faults cause relevant tests to fail; excluded/unreachable cases have justification; required scenarios are not silently untested."
- **Output (verbatim):** "Fault-injection results, coverage-gap review and updated independent checks."
- **Card body (verbatim):** "Restore the correct implementation after mutation tests and retain the mutant patch/result as evidence. Code coverage is supporting information, not the sole acceptance criterion."
- **Deliverables → paths:** `evidence/G5/g504-sensitivity-2026-MM-DD/{mutants/<name>.patch, out/<case>/, coverage-gaps.md, report.md}`; reuse G0.04/G4.04 mutation pattern (G4.04 `selftest_check_g404.py` rejects 4 mutations — same idiom).
- **Risks:** shared model/RTL blind spots (verification-plan approach section) — mutations must target the *independent* checkers too, not only the DUT.

### G5.05 — Implement a held-out protocol on frozen hardware (P0, 6 h)
- **Acceptance (verbatim):** "Protocol selection postdates frozen RTL, synthesis-parameter, mapped-hardware and loader/interface hashes; a generic loaded program meets its declared finite resource/electrical/worst-case timing contract using an independent data/pin-timing checker. A UART/SPI/I2C rate/mode/length variation or host offload of the claimed timed behavior is not sufficient. Preserve failed attempts; if hardware changes, re-freeze and select a different unimplemented protocol."
- **Output (verbatim):** "Post-freeze case-selection record, new program/configuration, independent checker and timing results."
- **Deliverables → paths:** `evidence/G5/g505-heldout-2026-MM-DD/{selection-record.md, programs/<name>/, checker/, out/, report.md}` (verification-plan planned artifact: `evidence/G5/<run>/heldout-selection-and-results`).
- **Risks (highest in stage):** protocol selection is an **owner decision** that postdates the G4.07 freeze; docs suggest no candidate (USB/Ethernet are deferred stretch). If the owner does not select, G5.06/G5.07 cannot close (gate-critical dependency chain). Entry check must record: freeze hashes, selection timestamp > freeze timestamp, owner decision reference.

### G5.06 — Close blocking defects and reconcile evidence (P0, 3 h)
- **Acceptance (verbatim):** "Every approved Must requirement covered by appropriate evidence; no release-blocking defects; changed hardware/programs trigger affected regressions and revalidation."
- **Output (verbatim):** "Requirement-to-result matrix, bug dispositions and verification report draft."
- **Card body (verbatim):** "An inconclusive formal result is recorded rather than hidden. A failed mandatory behavior must be fixed or the scope formally changed; an internal waiver cannot create protocol compliance."
- **Deliverables → paths:** `docs/verification-report.md` (stage planned output) + `evidence/G5/g506-closure-2026-MM-DD/{req-matrix.md, bug-log.md, report.md}`; matrix over REQ-001…028 (26 Must + 1 Should + 1 Could) mapping each to G2–G5 evidence IDs.

### G5.07 — Review verification closure (P0, 2 h)
- **Acceptance (verbatim):** "Required evidence reviewed; held-out result checked against freeze; unknown/conditional results disclosed; exact versions handed to physical closure."
- **Output (verbatim):** "G5 review record, verification baseline and list of qualified claims."
- **Card body (verbatim):** "Use D07 gate-review template. The gate may remain blocked. Do not sign off based only on the number of completed task cards."
- **Deliverables → paths:** `docs/g507-stage-review-record-v1.0.md` (G3.07 pattern) + `evidence/G5/g507-review-2026-MM-DD/`.

### G5 evidence expectations (stage level)
Every run records requirement/test IDs, source/RTL/program/config hashes, commands, tool/PDK revisions, seeds, environment assumptions, pass/fail/unknown, logs/waveforms/coverage/exclusions, reviewer (verification-plan §Evidence and release rule). Notion Evidence links must identify the exact result.

### G5 risks
1. **Held-out protocol selection (owner) blocks the stage** — P0 chain G5.05→G5.06→G5.07; no doc-suggested candidate exists.
2. **B17 host change vs G4.05 table** — budget table built on B16 ticks must be re-verified against B17 rerun logs (expectation: unchanged; must be shown).
3. **Physical provenance gap** — G3.06 checkpoint is B15; G5.07 hands "exact versions to physical closure", so G6 must build from the B17/G4.06 revision, not the 69.1% B15 number.
4. Formal tooling absent → G5.02 likely recorded-inconclusive (acceptable, P1).
5. Independent human review required before physical release (REQ-026); G5.07 card: "Do not equate an AI review with independent human sign-off."

---

## 7. G6 — Physical closure and release candidate

**Stage (Notion):** `G6-stage.json` · Order 6 · planned 2026-12-21 → 2027-01-03.

**Stage exit criteria (verbatim):**
> Required flow and precheck pass; all intended paths constrained; no unreviewed required timing failures; release evidence matches one commit.

**Stage entry (verbatim):**
> G5 release-blocking logic bugs closed. Baseline physical checkpoint already exists. Late bug fixes require regression and renewed implementation checks.

**Stage planned outputs (verbatim):**
> Pinned physical configuration; clock/input/output constraints; mapped netlist; layout; extraction/timing reports; DRC/LVS and precheck results as supported/required by the official flow; gate-level tests; exceptions log; release-candidate manifest.

**Stage exit review checklist (verbatim):**
- [ ] Verify setup and hold for all intended constrained paths in supported process corners.
- [ ] Review generated clocks, synchronizers, false paths and multicycle exceptions individually.
- [ ] Confirm memory views, power connections and the actual tile allocation.
- [ ] Run gate-level functionality; document whether timing annotation is supported and used.
- [ ] Separate internal timing closure from uncharacterized pad/board performance.
- [ ] Pass Tiny Tapeout required physical checks; a generic flow is not a substitute.

**Key concept (verbatim):** "Fewer execution cycles can create longer combinational paths. Cycle budgets and physical timing both require checks."

**WPs:** G6.01–G6.07, strictly linear: G6.01 ← G5.07; G6.02 ← G6.01; G6.03 ← G6.02; G6.04 ← G6.03; G6.05 ← G6.04; G6.06 ← G6.05; G6.07 ← G6.06. All P0 gate-critical. Planned dates: G6.01 12-21, G6.02 12-22/24, G6.03 12-25/26, G6.04 12-27/28, G6.05 12-29/30, G6.06 12-31/01-02, G6.07 01-03.

### G6.01 — Audit final implementation constraints (P0, 3 h)
- **Acceptance (verbatim):** "All intended paths constrained; clock uncertainty and I/O assumptions explicit; false/multicycle exceptions justified; unsupported pad assumptions remain qualified."
- **Output (verbatim):** "Reviewed clock, I/O, corner, crossing and exception inventory."
- **Card body (verbatim):** "Review the actual selected flow and libraries. Do not transplant generic process constraints or hide real paths to improve slack."
- **Deliverables → paths:** `evidence/G6/g601-constraints-2026-MM-DD/{constraint-inventory.md, sdc/, report.md}`; base on G3.06 constraint set + G5.03 qualified timing-claim table; REQ-020 keeps pad I/O delays qualified.

### G6.02 — Run release-candidate place and route (P0, 6 h)
- **Acceptance (verbatim):** "Correct CMOS5L/template/configuration used; complete memory/control/pin logic included; run is reproducible from recorded inputs; failures retained and resolved."
- **Output (verbatim):** "Official-flow placed/routed release candidate, extraction outputs and implementation logs."
- **Card body (verbatim):** "Hands-on estimate excludes machine runtime. Use the same official flow locally if required. Record peak memory, runtime, log hashes and source revision."
- **Deliverables → paths:** local run dir (G3.06 pattern) + `evidence/G6/g602-pnr-2026-MM-DD/{input-manifest.json, reports/, report.md}`; REQ-001 planned artifact `evidence/G6/<run>/manifest-and-official-reports`.

### G6.03 — Close setup and hold timing (P0, 4 h)
- **Acceptance (verbatim):** "Required timing checks pass in supported required corners; no unconstrained intended path; clock/rate changes propagate to protocol revalidation; pad-dependent claims remain explicit."
- **Output (verbatim):** "Post-route timing reports, repaired implementation if needed and reviewed exception list."
- **Card body (verbatim):** "A new clock target requires revised cycle budgets and protocol checks. A false-path exception must have a functional justification, not only an improved report."
- **Deliverables → paths:** within g602/g603 run dirs + `evidence/G6/g603-timing-2026-MM-DD/{sta-reports, exceptions.md}`.

### G6.04 — Complete physical checks and precheck (P0, 4 h)
- **Acceptance (verbatim):** "All official mandatory checks pass for the release layout; memory views and power connections agree; warnings and unsupported analyses are identified."
- **Output (verbatim):** "Required DRC/LVS/connectivity/precheck results and macro integration review."
- **Card body (verbatim):** "Only claim checks actually supported and executed by the selected official flow. A project waiver cannot replace a required passing Tiny Tapeout precheck."
- **Deliverables → paths:** run reports + `evidence/G6/g604-precheck-2026-MM-DD/{drc, lvs, prechecks/}` (G0 had 9/9 pinned prechecks; G3.06 had full precheck set — same idiom).

### G6.05 — Validate the mapped netlist (P0, 4 h)
- **Acceptance (verbatim):** "Reset-load-run and baseline pin checks pass on the mapped netlist; specify whether timing annotation/equivalence checking was used and supported; unsupported checks are disclosed."
- **Output (verbatim):** "Supported gate-level tests and an explicit RTL/netlist equivalence verification disposition."
- **Card body (verbatim):** "Use the official template's gate-level route. Do not claim formal equivalence or timing-annotated simulation unless it was actually performed. Preserve memory-model and initialization assumptions."
- **Deliverables → paths:** `evidence/G6/g605-gate-level-2026-MM-DD/{gate-tb/, out/, equivalence-disposition.md}`; G2.05 `a32/test/run.log` + D06 local-hardening gate-level route are the patterns.

### G6.06 — Assemble signoff reports and release manifest (P0, 3 h)
- **Acceptance (verbatim):** "Hashes match all release artifacts; required reports located; estimated/simulated/post-route/measured quantities distinguished; unresolved limitations explicit."
- **Output (verbatim):** "Matched RTL/program/tool/configuration manifest, performance table and physical signoff package."
- **Card body (verbatim):** "Record actual cell/macro area, clock, supported corners, timing slack and precheck status. Leave silicon measurements unavailable until hardware is received and tested."
- **Deliverables → paths:** `evidence/G6/g606-release-manifest-2026-MM-DD/{release-manifest.json, performance-table.md, signoff-package/}`.

### G6.07 — Review the physical release candidate (P0, 2 h)
- **Acceptance (verbatim):** "Stage checklist and mandatory implementation checks pass; reviewer/limitations recorded; exact candidate and evidence handed to G7; no manufactured-silicon claim."
- **Output (verbatim):** "G6 review record and release-candidate tag."
- **Card body (verbatim):** "Use D07 review template. Any later logic, program-semantics or physical-constraint change requires the affected verification and implementation checks again."
- **Deliverables → paths:** `docs/g607-stage-review-record-v1.0.md` + `evidence/G6/g607-review-2026-MM-DD/` + release-candidate git tag.

### G6 evidence expectations
Flow identity pinned (LibreLane 3.1.0.dev3 d109140b, ihp-sg13cmos5l, 8×4); every figure traced to run artifacts and labeled Synthesized (REQ-020: no pad/silicon claims); "release evidence matches one commit" (stage exit) — the G6.06 manifest is the single-commit proof.

### G6 risks
1. **B15→B17 provenance shift** — the 69.1% utilization / clean-DRC baseline predates B17; G6.02 is the first release PnR on the final revision. Hold/repair behavior may differ (G3.06 already needed +12,276 hold buffers).
2. **69.1% utilization headroom** — ~31% remains; any G5 late hardware fix (re-freeze path) reopens G6.02–G6.05.
3. **Clock/rate change propagation** — if G6.03 needs a new clock target, cycle budgets and all protocol checks re-run (card body) — largest rework path in G6.
4. **Precheck support scope** — only checks the official flow actually supports can be claimed (G6.04 body); a missing mandatory check is a gate failure, not a waiver.
5. Machine-runtime exclusions from estimates (G6.02 body): 2.8 GB run dirs, long PnR times — plan wall-clock slack.

---

## 8. G7 — Submission and contingency

**Stage (Notion):** `G7-stage.json` · Order 7 · planned 2027-01-04 → 2027-01-18.

**Stage exit criteria (verbatim):**
> Submission delivered and receipt stored; public artifact links work; reports and programs reference the frozen release; exceptions disclosed.

**Stage entry (verbatim):**
> G6 passing release candidate. User reviews public content and license before publishing; do not expose private email contents, credentials or unrelated project notes.

**Stage dates (verbatim):**
> Planned internal submission: 2027-01-11. Contingency: 2027-01-12 → 2027-01-18. Organizer deadline: 2027-01-18. The organizer's exact cutoff time/time zone is not stated in the retrieved FAQ; do not assume Jakarta midnight.

**Stage planned outputs (verbatim):**
> Public repository/release tag, README, pinout and external-parts list, architecture and instruction/configuration reference, tools, example programs, tests, passing GDS/precheck artifacts, verification write-up, AI-use disclosure, submission receipt and board bring-up procedure.

**Stage exit review checklist (verbatim):**
- [ ] A clean checkout reproduces the documented examples and build invocation.
- [ ] Licensing and third-party provenance reviewed.
- [ ] Rule/form/cutoff rechecked directly with current official sources.
- [ ] Submission is actually delivered; a prepared repository is not a submitted entry.
- [ ] Receipt and exact commit are recorded.
- [ ] Reserve is used for failures or non-functional flow repair, not new protocol features.

**Post-submission boundary (verbatim):**
> Fabrication, board delivery and silicon validation depend on organizer selection and shuttle timing. No dates or successful tapeout are assumed. The bring-up plan is documentation only.

**WPs:** G7.01 ← G6.07; G7.02 ← G7.01; G7.03 ← G7.02; G7.04 ← G7.01; G7.05 ← G7.03+G7.04; G7.06 ← G7.05; G7.07 (conditional, P1, not gate-critical, "G7.06 attempted; activate earlier if the internal submission fails"). All else P0 gate-critical. Planned dates: G7.01 01-04/05, G7.02 01-06, G7.03 01-07/08, G7.04 01-09, G7.05 01-10, G7.06 01-11, G7.07 01-12/18.

### G7.01 — Complete architecture and user documentation (P0, 3 h)
- **Acceptance (verbatim):** "Documented instructions match the release; all claimed modes/rates identify evidence and assumptions; architecture rationale and limitations included."
- **Output (verbatim):** "Release README, architecture/operation reference, tool/example guide and verification write-up."
- **Card body (verbatim):** "Update existing working documents rather than inventing a new specification after implementation. Include what the chip implements and what external hardware/software supplies."
- **Deliverables → paths:** `README.md` (repo root; current one describes the G0.03 counter — must be replaced), `docs/` architecture/operation reference (existing `docs/architecture-spec-v1.0-draft.md`, `docs/operation-config-contract-v1.0-draft.md` promoted to release versions), tool/example guide, verification write-up (from `docs/verification-report.md`).

### G7.02 — Review licensing, provenance, privacy and AI use (P0, 2 h)
- **Acceptance (verbatim):** "Dependencies and IP terms recorded; AI assistance accurately described; no credentials/private email content or unrelated private files in the intended public release."
- **Output (verbatim):** "Reviewed license/notices, source provenance and AI-use disclosure."
- **Card body (verbatim):** "This is a future release review, not authorization to publish now. Ask the project owner to review the actual public artifact set before changing repository visibility."
- **Deliverables → paths:** `evidence/G7/<release>/provenance-review/` (REQ-027 planned artifact); REQ-027: "generated-code tests human reviewed before release".
- **Risk:** repo history contains session/agent artifacts; a public release likely needs a clean release tree, not the full history.

### G7.03 — Reproduce a clean release checkout (P0, 3 h)
- **Acceptance (verbatim):** "Generate images, run examples/tests and invoke physical build from documented inputs; artifact versions match manifest; missing dependencies or manual edits resolved."
- **Output (verbatim):** "Clean-checkout reproduction log and corrected release instructions."
- **Card body (verbatim):** "Use a clean environment or a reviewer checkout where available. Record the exact commands and any limitations instead of assuming a successful local development run is reproducible."
- **Deliverables → paths:** `evidence/G7/<release>/clean-checkout-repro/`.

### G7.04 — Prepare board interfaces and silicon bring-up plan (P0, 2 h)
- **Acceptance (verbatim):** "Board voltage/pins/components explicit; smallest test precedes full protocols; instruments/settings and evidence fields specified; no fabrication or delivery date promised."
- **Output (verbatim):** "Pinout, external-parts list, reset/load procedure and measurement plan."
- **Card body (verbatim):** references D08; "Silicon validation occurs only if hardware is supplied; this card creates its documentation."
- **Deliverables → paths:** `docs/bringup-plan.md` + `evidence/G7/<release>/bringup/`; external parts per interfaces.md §7 (pull-ups: UART TX/SPI CS_n weak pulls, I2C 2.2 kΩ per line at 3.3 V ±5%).

### G7.05 — Review current rules and submission readiness (P0, 2 h)
- **Acceptance (verbatim):** "All required repository contents, public-release review and passing build evidence present; official deadline/time zone/form rechecked; exact release identified."
- **Output (verbatim):** "Submission-readiness review, current official form/cutoff record and approved release selection."
- **Card body (verbatim):** "The retrieved organizer FAQ states January 18, 2027 without an exact time zone/cutoff hour. Do not assume Jakarta midnight. The internal submission target remains January 11."
- **Deliverables → paths:** `evidence/G7/<release>/submission-readiness/`.

### G7.06 — Submit the approved public release (P0, 1 h)
- **Acceptance (verbatim):** "Actual submission confirmation identifies repository and release commit; public links work; receipt and timestamp retained before official cutoff."
- **Output (verbatim):** "Approved public release, completed official submission and stored receipt."
- **Card body (verbatim):** "No submission is performed by creating this task. Execute only when the project owner has approved the release and the official submission route is available."
- **Deliverables → paths:** `evidence/G7/<release>/receipt/`.
- **Risk:** **no Git remote is configured in the work repo** (G4.04 PROGRESS; PROJECT_CONTEXT); publication requires an authorized route + owner approval. Local-only rule currently applies.

### G7.07 — Reserved recovery and contingency window (P1, 0 h baseline, not gate-critical)
- **Acceptance (verbatim):** "Activate only for an actual failure or authorized non-functional repair; record effort and revalidation; no new features; if unused record Not activated rather than invented work."
- **Output (verbatim):** "Conditional recovery record and preserved final submission artifact set."
- **Card body (verbatim):** "Zero estimated baseline hours means unscheduled contingency, not a zero-cost repair estimate. If activated, create specific recovery cards, actual estimates and revised dependencies. Preserve the original submitted manifest. Recheck organizer rules before modifying a submitted entry."

### G7 evidence expectations
Submission is a deliverable, not a repo state (stage exit: "Submission delivered and receipt stored"). REQ-007 (Must): submission before organizer cutoff — 2027-01-18, exact cutoff/timezone unresolved (recheck in G7.05). REQ-005 (Must): public complete submission.

### G7 risks
1. **No submission route yet** (no remote; owner approval required) — G7.06 is owner-gated; the whole stage compresses if the route is late.
2. **Deadline ambiguity** — 2027-01-18 with unknown timezone/cutoff; internal target 2027-01-11 leaves 7 days only if the route exists by 01-10.
3. **Release-tree hygiene** — full local history includes agent/session material; privacy review (G7.02) must precede any visibility change.
4. **Documentation drift** — G7.01 must match the release exactly; docs are currently draft/v1.0-draft with historical G0 content (README).

---

## 9. Recommended execution sequence (with per-WP entry/exit checks)

Official order is fully determined by Notion DB `Dependency IDs` + stage `Order` (4→5→6→7). No reordering is possible on P0 paths; the only parallelisms are G5.02/03/04 after G5.01 (and G5.05 after G5.04) and G7.02/7.04 after G7.01.

```
G4.04 (closing: B17 + i2cack/i2cnk) 
  └─> G4.05  ─> G4.06  ─> G4.07 (freeze: baseline-hw-v0.1, held-out NOT yet selected)
                                        │
        ┌───────────────────────────────┘
        v
      G5.01  ─>─┬─> G5.02 (P1) ─┐
                ├─> G5.03      ├─> G5.06 ─> G5.07
                └─> G5.04 ─> G5.05 (owner selects held-out, postdates freeze)
                                        │
        ┌───────────────────────────────┘
        v
      G6.01 ─> G6.02 ─> G6.03 ─> G6.04 ─> G6.05 ─> G6.06 ─> G6.07 (RC tag)
                                                        │
        ┌───────────────────────────────────────────────┘
        v
      G7.01 ─>─┬─> G7.02 ─> G7.03 ─┐
               └─> G7.04          ├─> G7.05 ─> G7.06 (submit) ─> G7.07 (conditional)
```

| Step | WP | Entry checks (must be true) | Exit checks (must be true) |
|---|---|---|---|
| 0 | G4.04 (owner/worker) | B16 evidence present | B17 rerun 6/6 incl. 15-seg s3; report final; manifest; local commit; Notion appended; B17 hash recorded |
| 1 | G4.05 | step 0 exit; B17 hash known | 15-program execution table reconciled per-row; storage table vs caps (16 rows/256 B, TX16/RX16, 24/24 staging); response budgets 16/256/512 per frame; watchdog/short-wait/host-gap headroom shown; B16→B17 tick equality verified; report+manifest+work-log+Notion |
| 2 | G4.06 | step 1 exit; flow inputs valid (LibreLane pin, PDK) | official-flow run on B17 complete: 0 DRC/LVS, timing closed or deviation dispositioned (D07); metrics vs G3.06/G2.05 deltas; input manifest with hashes; "checkpoint, not sign-off" labeled |
| 3 | G4.07 | step 2 exit; G4.01–04 reports committed | D07 review record vs G4 exit criteria (6 checklist items); freeze manifest = {RTL (5 core + B17 + top), synthesis params/flow identity, G4.06 mapped-hardware hashes, loader/interface (B17 + contracts + wire rev 1 constants), 15 program hashes}; tag `baseline-hw-v0.1`; residual bugs + change rules; held-out NOT selected |
| 4 | G5.01 | tag exists | directed+stress+seeded(0..9 ×100) results; retained seeds+waveforms for failures; every result pins hardware/program revision |
| 5a | G5.02 | step 4 exit | properties P-VALID/BOUNDS/OE/STATE/STOP configured; results classified (bounded/unbounded/failed/unknown) or unsupported recorded |
| 5b | G5.03 | step 4 exit | worst-case path arguments per deadline; crossing inventory; qualified timing-claim table (pad uncertainty kept conditional) |
| 5c | G5.04 | step 4 exit | mutations (timing/branch/data/loader-valid) each caught by relevant tests; mutants restored + retained; coverage-gap justifications |
| 5d | G5.05 | step 3 freeze hashes + step 5c exit + **owner selection recorded post-freeze** | new program on frozen hashes passes independent data/pin-timing checker; selection/program/checker hashes recorded; failed attempts preserved if any |
| 5e | G5.06 | 5a–5d exits | REQ-001…028 matrix covered; no release-blocking defects; changed HW/programs re-validated; verification-report draft |
| 5f | G5.07 | step 5e exit | D07 review vs G5 exit criteria (6 items); held-out checked against freeze; qualified-claims list; exact versions handed to G6 |
| 6a | G6.01 | step 5f exit | constraint inventory: all intended paths, clock uncertainty, I/O qualified, exceptions justified |
| 6b | G6.02 | step 6a exit | release PnR complete; reproducible from inputs; peak mem/runtime/log hashes recorded |
| 6c | G6.03 | step 6b exit | setup/hold closed on supported corners; no unconstrained intended path; clock/rate changes (if any) propagated to revalidation |
| 6d | G6.04 | step 6c exit | all official mandatory checks + precheck pass; memory views/power agree; warnings identified |
| 6e | G6.05 | step 6d exit | gate-level reset-load-run + baseline pin checks pass on mapped netlist; equivalence/timing-annotation disposition explicit |
| 6f | G6.06 | step 6e exit | release manifest hashes match all artifacts; est/sim/post-route/measured distinguished; limitations explicit |
| 6g | G6.07 | step 6f exit | D07 review vs G6 exit criteria (6 items); RC tag; "no manufactured-silicon claim" stated |
| 7a | G7.01 | step 6g exit | README + references + tool guide + verification write-up match release exactly |
| 7b | G7.02 | step 7a exit | license/provenance/AI disclosure; no private material; **owner reviewed public artifact set** |
| 7c | G7.03 | step 7b exit | clean checkout reproduces examples + build; versions match manifest |
| 7d | G7.04 | step 7a exit | pinout/BOM/reset-load procedure/measurement plan per D08; no dates promised |
| 7e | G7.05 | 7c+7d exits | repo contents + public review + passing build evidence present; official form/cutoff rechecked (no timezone assumption); exact release identified |
| 7f | G7.06 | step 7e exit + **owner approval + route available** | submission delivered; receipt + commit + timestamp stored before cutoff |
| 7g | G7.07 | only on actual failure / authorized non-functional repair | recovery recorded + revalidated; or "Not activated" |

---

## 10. Limitations

1. **Held-out protocol selection is an owner decision.** It postdates the G4.07 freeze by rule (G4.07/G5.05 acceptance, REQ-024). The docs suggest no candidate: no protocol is named anywhere in the project docs as the held-out case (REQ-024: "no held-out protocol selected at G1"); USB/Ethernet appear only as deferred stretch (REQ-028) and are out of baseline scope. This plan therefore does not name a candidate and G5.05 entry must carry the owner's selection record.
2. **Owner-managed Notion status properties.** Card `Status` (all `Backlog`) and stage `State` (all `Planned`) are owner UI properties; they are planning state, not actual work state, and were not (and must not be) changed by this planning work. Reviewer/Owner fields are person properties the owner controls.
3. **Schedule dates are properties, not actuals.** All Start/Finish/Review dates (G4.05 12-04 … G7.07 01-18) are the DB description's "planning targets in Asia/Jakarta, not booked availability". The organizer deadline 2027-01-18 has no stated cutoff hour/timezone (G7 stage page; G7.05 body).
4. **Simulation-only evidence.** All tick counts and PASS results are B16/B17 iverilog simulation at 20 MHz (1 tick = 50 ns). No pad, board, or silicon measurements exist (REQ-020); all external-speed claims remain qualified.
5. **Physical provenance gap.** The only completed physical checkpoint (G3.06, 69.1% utilization) is on B15. G4.06/G6 must re-establish fit on B17; the 69.1% figure must not be quoted as the frozen-revision metric.
6. **G4.04 is not closed.** B17 rerun + i2cack/i2cnk segments + final report/commit/Notion are in flight with another worker; G4.05 entry depends on it. This plan did not touch `evidence/G4/g404-switching-2026-11-17/`.
7. **Notion content as of fetch time.** Raw responses captured 2026-11-17T12:0x–12:2x UTC (`sources/`). Card bodies contain an append-only retrospective entry (2026-11-17T10:21) that supersedes nothing in the acceptance text; if the owner edits cards after this fetch, re-fetch before execution.
8. **Toolchain gaps carried forward.** iverilog 1-bit VCD gap (G4.01 limitation §6.1), no formal tool established (G5.02), no gate-level timing-annotation claim until G6.05 actually performs it, LibreLane run dirs are local-only (2.8 GB, uncommitted).
9. **Review independence.** G3 owner acceptance and CD-1/CD-2 sign-off are not evidenced (self-review only, PROJECT_CONTEXT 2026-11-17T10:26); REQ-026 requires evidence-based review with human sign-off before the physical release (G6.07/G7 boundary).
10. **No git writes / no remote.** This plan created files only under `evidence/tracking/g5-g7-scoping-2026-11-17/`. Commit/tag/publication actions belong to the parent/owner; the work repo has no configured remote (G7.06 blocker until authorized).
