# G3.02 — Reset-safe storage and loader: results (v1.0-draft, 2026-11-12)

Status: **CLOSED — all 36 family cases pass (4/4 + 12/12 + 8/8 + 6/6 + 6/6)**. v1.0 promoted by parent 2026-11-12 after independent re-verification (36/36 verdicts, per-family summary.json cross-check).
Closes G3.02 against the acceptance criteria of Notion G3.02. Evidence:
`evidence/G3/g302-2026-11-12/` (case specs, generated TBs, images, VCD
traces, native logs, verdicts, per-family summaries, SHA-256 manifest).
Prep/analysis: `docs/g302-reset-analysis-v0.1-draft.md` (verified RTL
analysis of clear_execution, store control, loader paths, adapter gaps).

Acceptance (Notion G3.02): "Load through external interface;
length/address/entry limits checked; incomplete images cannot start; reset
clears validity; pin usage matches the contract."

## 1. Result summary

| family | scope (acceptance clause) | cases | pass | evidence |
|---|---|---|---|---|
| f1-legal-load | clause 1: legal full load via host interface, N = 16/64/256 bytes | 4 | 4 | evidence/G3/g302-2026-11-12/f1-legal-load/ |
| f2-length-limits | clause 2: loaded_count / image address / entry_row / TX / arm limits | 12 | 12 | .../f2-length-limits/ |
| f3-incomplete-start | clause 3: incomplete images cannot start; post-seal write rejection; begin_load invalidation + recovery | 8 | 8 | .../f3-incomplete-start/ |
| f4-reset-validity | clause 4: clear_execution clears execution + store-control validity; probes after reset; abort semantics | 6 | 6 | .../f4-reset-validity/ |
| f5-pin-policy | clause 5: pre-RUN pin policy (0x15) and atomic CFG application on RUN entry (full pin coverage is G3.04) | 6 | 6 | .../f5-pin-policy/ |

DUT: `g2_c128 #(.IMAGE_BYTES(256))` with shared scalar decode, serial
payload, and pin model — the G2.04 candidate-C RTL, unchanged (frozen copies
in evidence/G3/g302-2026-11-12/common/dut/, SHA-256 in manifest.sha256;
identical to the G3.01 set). Environment: iverilog -g2012 + vvp, shared
harness (common/gen_tb.py, run_case.py, run_dir.py), extended in place
(section 5). Host-interface loading only across the entire suite (no
backdoor memory init; G3 rule).

Case set: 36 focused cases (target 25-40). Case builder:
`evidence/G3/g302-2026-11-12/g302_build_cases.py` (deterministic; regenerates
all 36 case.json files). Re-run: `python3 common/run_dir.py <family-dir>`.

## 2. Coverage table (acceptance clause -> cases)

All case names live in the family directories; each case dir contains
case.json (spec), image.hex, tb.sv, trace.vcd, native.log, verdict.json.
"expected/actual" below are the terminal state (done/fault/reason) with the
pinned reason code; all 36 actuals match expectations exactly (see
verdict.json per case and the per-family summary.md for tick counts).

### Clause 1 — load through external interface (f1-legal-load, 4/4)

Normative host sequence: clear -> begin_load -> image_we[N] -> tx_we[K]
(TX writes while loading=1, before seal) -> seal -> arm -> start -> done.
All images are legal NOP/END scalar chains assembled by examples/g2-connected-model/candidate-c/assemble.py.

| case | stimulus | expected | actual |
|---|---|---|---|
| g302-legal-1row | full load, N = 16 B (1 row), end-of-image | done=1 0x01 | done=1 0x01, ticks=19 |
| g302-legal-4row | full load, N = 64 B (4 rows) | done=1 0x01 | done=1 0x01, ticks=76 |
| g302-legal-16row | full load, N = 256 B (16 rows = IMAGE_BYTES, capacity limit) | done=1 0x01 | done=1 0x01, ticks=304 |
| g302-legal-4row-tx | full load, N = 64 B + 1 TX byte (tx_we before seal); TX_REQ/TX_LOAD in image | done=1 0x01, tx=1 | done=1 0x01, tx=1, ticks=76 |

### Clause 2 — length/address/entry limits (f2-length-limits, 12/12)

| case | stimulus | expected | actual |
|---|---|---|---|
| g302-len-257th-byte | 257th image_we (count = 256 = IMAGE_BYTES) | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-write-after-full | image_we at addr 0 after a full 256-byte load | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-imagewe-no-load | image_we without begin_load (loading=0) | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-nonseq-addr | image_we at addr 5 after 2 sequential bytes (address != loaded_count) | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-seal-empty | seal with loaded_count = 0 | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-seal-nonboundary | seal at 40 bytes (count % 16 != 0) | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-entry-beyond | 4-row image, entry_row = 4 (entry*16+16 > loaded_count) | fault 0x14 | fault 0x14, ticks=0 |
| g302-len-entry-last-legal | 4-row image, entry_row = 3 (last row, boundary-legal) | done=1 0x01 | done=1 0x01, ticks=19 |
| g302-len-entry-last15-legal | 16-row image, entry_row = 15 (last row at capacity) | done=1 0x01 | done=1 0x01, ticks=19 |
| g302-len-txwe-17th | 17th tx_we (TX FIFO limit 16) | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-arm-count-mismatch | arm with arm_tx_count != initialized_tx_count | fault 0x13 | fault 0x13, ticks=0 |
| g302-len-arm-rxcap-17 | arm with arm_rx_capacity = 17 (> 16) | fault 0x13 | fault 0x13, ticks=0 |

### Clause 3 — incomplete images cannot start (f3-incomplete-start, 8/8)

| case | stimulus | expected | actual |
|---|---|---|---|
| g302-inc-start-before-seal | 2-row image loaded (loading=1), start without seal | fault 0x13 (host_illegal: start && !executable_valid) | fault 0x13, ticks=0 |
| g302-inc-start-before-arm | image sealed, start without arm | fault 0x13 (host_illegal: start && !armed) | fault 0x13, ticks=0 |
| g302-inc-arm-before-seal | 2-row image loaded, arm without seal | fault 0x13 (host_illegal: arm && !executable_valid) | fault 0x13, ticks=0 |
| g302-inc-partial-seal-start | 6-row program, only 4 rows (64 B) committed and sealed; start | fault 0x14 (static_bounds: successor row 4 beyond committed image) | fault 0x14, ticks=76 |
| g302-inc-imagewe-after-seal | image_we after seal (loading=0) | fault 0x13 | fault 0x13, ticks=0 |
| g302-inc-txwe-after-seal | tx_we after seal (loading=0) | fault 0x13 | fault 0x13, ticks=0 |
| g302-inc-start-after-fault | illegal arm latches fault 0x13, then start | fault 0x13 (host_illegal: (start\|arm) && fault) | fault 0x13, ticks=0 |
| g302-inc-beginload-recovery | 4-row program, 2 rows committed; start faults 0x14 at ticks=38 (static_bounds); then begin_load (clears armed/done/fault/reason per RTL), full reload of 4 rows, seal, arm, start | done=1 0x01 (second run) | run 1: fault 0x14 ticks=38; run 2: done=1 0x01 ticks=76 (native.log: TERMINAL / TERMINAL2) |

### Clause 4 — reset clears validity (f4-reset-validity, 6/6)

Reset primitive: `clear_execution` (host CMD_CLEAR; the physical-reset/adapter
path is the G3.02-integration gap, section 4). All cases: 4-row NOP/END
image, loaded/sealed/armed, start, then a host event mid-run at tick 50
(probe samples core state after the event), then a post-termination script.

| case | stimulus (event at tick 50) | probe after event | expected | actual |
|---|---|---|---|---|
| g302-rst-clear-midrun | clear_execution; then start without reload | done=0 fault=0 running=0 reason=0x00 | start rejected: fault 0x13 (executable_valid/loading/loaded_count cleared) | fault 0x13, ticks=0 |
| g302-rst-clear-midrun-reload | clear_execution; then begin_load + 64 B reload + seal + arm + start | done=0 fault=0 running=0 reason=0x00 | fresh load completes: done=1 0x01 (a new begin_load must reload; store RAM preserved but validity cleared) | done=1 0x01, ticks=76 |
| g302-rst-clear-midrun-partial | clear_execution; then begin_load + 16 B of 64 B + seal + arm + start | done=0 fault=0 running=0 reason=0x00 | partial reload cannot complete: fault 0x14 (static_bounds) | fault 0x14, ticks=19 |
| g302-rst-beginload-midrun | begin_load mid-run; then start | done=0 fault=1 running=0 reason=0x13 | begin_load mid-run aborts the run and latches fault 0x13 (host_illegal: command && running); partial load invalidated, start stays rejected | fault 0x13, ticks=51 |
| g302-rst-beginload-midrun-clear-reload | begin_load mid-run (0x13 fault); then clear + begin_load + 64 B reload + seal + arm + start | — | recovery: clear removes the partial-load state (loading/loaded_count/executable_valid), full reload completes | done=1 0x01, ticks=76 |
| g302-rst-stop-midrun-0x03 | host STOP mid-run | done=0 fault=0 running=0 reason=0x03 | abort, no fault: reason 0x03, done=0 | reason 0x03, ticks=51 |

Pinned note: mid-run begin_load faults 0x13 (host_illegal), matching G3.01
f3-config-beginload-midrun (ticks=51, 0x13); 0x03 is the host-STOP abort
code only.

### Clause 5 — pin usage matches the contract (f5-pin-policy, 6/6)

Pre-RUN policy: `start_policy_bad = ((initial_value|initial_oe|open_drain) &
~drive_allow) != 0 || (initial_value & open_drain) != 0` -> 0x15, checked at
start. CFG application: initial_value/initial_oe/drive_allow/open_drain are
latched in one always_ff block on the run_start edge (atomic on RUN entry);
released pins read High in the harness (pull-up model). Full pin coverage is
G3.04; this family pins the CFG policy + application path.

| case | stimulus (initial_value/oe/drive_allow/open_drain) | expected | actual |
|---|---|---|---|
| g302-pin-oe-beyond-allow | 0x00 / 0x01 / 0x00 / 0x00 (OE beyond drive_allow) | start rejected: fault 0x15 | fault 0x15, ticks=0 |
| g302-pin-value-beyond-allow | 0x80 / 0x80 / 0x7F / 0x00 (value bit beyond allow) | fault 0x15 | fault 0x15, ticks=0 |
| g302-pin-od-value-high | 0x01 / 0x01 / 0xFF / 0x01 (High value on open-drain pin, iv & od) | fault 0x15 | fault 0x15, ticks=0 |
| g302-pin-cfg-apply-runentry | 0x02 / 0x03 / 0xFF / 0x00; image WAITs on observed[0]==Low then observed[1]==High under LIMITABS 500 | CFG applied atomically on RUN entry (pin1 driven High, pin0 driven Low): done=1 0x01 | done=1 0x01, ticks=76 |
| g302-pin-cfg-released-runentry | 0x02 / 0x00 / 0xFF / 0x00; same image (first WAIT needs observed[0]==Low) | OE=0 applied: pin0 released, reads High via pull-up, WAIT never true, LIMITABS expires: fault 0x11 | fault 0x11, ticks=500 |
| g302-pin-od-apply-runentry | 0x00 / 0x01 / 0xFF / 0x01; image WAITs on observed[0]==Low under LIMITABS 500 | open-drain CFG applied: pin0 actively driven Low, WAIT passes: done=1 0x01 | done=1 0x01, ticks=57 |

## 3. Pinned fault codes (verified against the RTL, g2_c128.sv)

| code | condition (RTL) | pinned by |
|---|---|---|
| 0x01 | END row, legal completion | all legal runs |
| 0x03 | host STOP abort (done=0, fault=0) | g302-rst-stop-midrun-0x03 |
| 0x11 | WAIT/limit expiry (LIMITABS 500 while WAIT cannot become true) | g302-pin-cfg-released-runentry |
| 0x13 | host_illegal family: `image_we/seal && !loading`; `tx_we && (!loading \| armed \| count>=16 \| addr!=count)`; `arm && (!executable_valid \| count mismatch \| count>16 \| rxcap>16)`; `start && (!executable_valid \| !armed)`; `(start\|arm) && (fault \| reason==0x03)`; any host command while running | f2 (9 cases), f3 (6 cases), f4 (2 cases) |
| 0x14 | start_bounds (`entry_row*16+16 > loaded_count`); static_bounds (row target beyond committed image) | g302-len-entry-beyond, g302-inc-partial-seal-start, g302-rst-clear-midrun-partial |
| 0x15 | start_policy_bad (pin policy only, section 2 clause 5) | f5 (3 cases) |

**Code pinning correction (report to parent).** The WP brief annotated
"start before seal/arm (0x15)". The RTL pins **0x13** (host_illegal:
`start && (!executable_valid || !armed)`); 0x15 is start_policy_bad and
fires only on the pin-policy check. This matches the G3.01 evidence exactly
(f3-config-start-no-arm 0x13, f3-config-start-before-seal 0x13,
f3-config-arm-before-seal 0x13, f3-config-start-policy-bad 0x15) and the
fresh G3.02 simulations. The g3-execution-context.md one-liner "start
without seal/arm -> 0x15" is imprecise in the same way (its own fault-model
table orders 0x13 < 0x15). The exact codes are pinned in the table above.

## 4. Hardware gap record (from docs/g302-reset-analysis-v0.1-draft.md; NOT built in this WP)

1. **G2.05 byte-strobe adapter is an experiment artifact.** The G2.05 host
   loader (byte-strobe commands 0x01..0x0D over uio[4:7]) is not a G1.03-
   compliant loader (prep doc GAP-4, 2026-11-10 correction: G1.06 "0x00
   RESET/UNSELECTED" is a link-state code, not a host opcode). This WP's
   campaign runs the C128 core's host interface directly (the G3.02 core-side
   scope). **The G1.03-compliant nibble loader is G3.03's deliverable**
   (analysis: docs/g303-host-protocol-analysis-v0.1-draft.md;
   docs/interfaces.md rev 0.1 is the normative contract). Not built
   here, per the WP scope.
2. **G1.06 adapter-side gaps (prep doc section 2), carried to G3.02
   integration / G3.03 / G3.04, not implemented in this WP:**
   - GAP-1: asynchronous OE release (C128 pin clear is synchronous; G1.06
     requires OE=0 asynchronously — adapter-level combinational OE mask
     recommended).
   - GAP-2: physical reset does not clear the core (rst_n reaches only the
     adapter FSM; core needs clear_execution — adapter assertion of
     clear_execution across reset recommended).
   - GAP-3: reset-release sequencing (no 2-stage synchronizer /
     outputs-held-released window in the G2.05 adapter).
   - GAP-5: `ena` (platform selection) not implemented in the G2.05 adapter.
3. **Core side is satisfied** (prep doc section 1, re-verified here):
   clear_execution clears image validity (executable_valid), lengths
   (loaded_count, TX/RX counts), indices (pc), arm state, and releases all
   pin OEs (goe=0) in one cycle; the byte-store array itself is preserved
   (explicit store design, "neither the array nor either data register is
   reset"), matching G1.06's "reset validity/control, not every RAM word".
   The f4 family evidences each of these through the host interface.

## 5. Harness changes (common/ copied from G3.01, extended in place)

- `common/gen_tb.py`: (a) `image_we{n}` now reads at most n bytes from the
  case image (bounded writes, enabling partial-load scripts); (b) new host
  step `image_we_at{addr,data}` (single image write at an explicit address,
  enabling address-limit cases).
- No DUT changes: common/dut/ is the frozen G3.01 set (SHA-256 in
  manifest.sha256, identical hashes).
- Reused G3.01 harness features: `host_events` (mid-run host commands with
  post-event state probes) and the legacy `f3tb` block (ticks_bound +
  post_script + post_bound) for post-termination recovery flows.
- `evidence/G3/g302-2026-11-12/g302_build_cases.py`: deterministic builder
  for all 36 case specs.

## 6. Evidence index

```
evidence/G3/g302-2026-11-12/
  PROGRESS.md            append-only durability log
  g302_build_cases.py    case-set builder (36 cases, 5 families)
  common/                shared harness (G3.01 set + section-5 extensions)
    dut/                 frozen DUT (5 files)
    gen_tb.py  run_case.py  run_dir.py  README.md
  f1-legal-load/         4 cases + summary.json + summary.md
  f2-length-limits/      12 cases + summary.json + summary.md
  f3-incomplete-start/   8 cases + summary.json + summary.md
  f4-reset-validity/     6 cases + summary.json + summary.md
  f5-pin-policy/         6 cases + summary.json + summary.md
  manifest.sha256        SHA-256 manifest (see below)
```

Per case dir: case.json (spec), image.hex, tb.sv, trace.vcd, native.log,
verdict.json; row-based cases add image.bin/image.lst/image.meta.json/
image.rows.hex and program.json (derived by run_case.py).
Manifest: `manifest.sha256`, SHA-256 over the same file set as the G3.01
manifest — DUT + harness (common/), all 36 case specs + per-case
case.json/verdict.json/image.hex/trace.vcd, all 5 family summary.json, plus
the WP prep doc (../../../docs/g302-reset-analysis-v0.1-draft.md) — sorted
lexicographically, two-space sha256sum format. Excluded, as in G3.01:
sim.vvp, generated tb.sv, native.log, derived image.*/program.json, builder
scripts, summary.md, PROGRESS.md.

Reproduce: `python3 common/run_case.py <case>.json` per case, or
`python3 common/run_dir.py <family-dir>` per family (exit 0 iff all pass;
verdicts are in each case dir, aggregates in summary.json).

## 7. Anomalies and deviations

- **No simulation anomalies.** 36/36 pass in the original runs and in the
  2026-11-12 close-out re-run of all five families (regenerated
  summary.json: pass == total per family). No expect/RTL/harness drift found;
  no case required an expect or harness fix.
- **Brief annotation corrected** (section 3): start-before-seal/arm pins
  0x13, not 0x15; 0x15 is pin-policy only.
- Case count 36 is inside the 25-40 target.
- Gaps recorded in section 4 are deferred by design (G3.03 loader, G3.04
  pin coverage, G3.02-integration reset path per the prep doc delta list).
