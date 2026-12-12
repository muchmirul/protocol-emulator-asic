# G6.05 Step 0 — D07-v2 RTL baseline: execution package (PREPARED, NOT EXECUTED)

**Status: DRAFT preparation, authorization-held.** This package makes Step 0 of the
[G6.05 D07-v2 GLS plan](../../g605-d07v2-gls-plan-2026-12-12/plan.md) (§2) execution-ready.
Nothing here has been executed: the G5.03 one-shot is **SPENT**, and G6 execution is gated on
owner G5.07 acceptance (D-20261211). Execution = `step0-run.sh --go "<reference>"` under the
G6 grant. The GLS plan states it explicitly: "Step 0 is candidate-scoped RTL execution under
the G6 grant (post-acceptance); it is not performed now (one-shot spent; no native execution
outside grants)."

## 1. Step 0 requirement (from the GLS plan, §2)

> Run the 15 frozen baseline cases (same frozen images/programs/scenarios, same G4.01 harness
> pattern with the DUT = `candidates/d07-v2/src` RTL) at the exact 49.9950005 ns period (so
> DUT-clock tick counts are directly comparable to GLS), plus the directed T1–T3.4 families.
> Output: D07-v2 RTL reference terminal table (per case: state/done/fault/ticks/tx/rx/reason)
> + per-case delta vs the B17 s3 table. Every non-empty delta must be attributable to a named
> D07-v2 change … an unexplained delta is a FAIL of Step 0.

## 2. What this package contains

| File | Role |
|---|---|
| `b17-reference.json` | **Delta baseline**: per-scenario WAITEND terminal rows extracted read-only from the frozen G4.01–G4.04 `out/*/native.log` (34 scenarios, 145 runs; source `native.log`/`verdict.json` sha256 per scenario). The 15-run g404 `s3-full-baseline` table matches the G6.05 draft's expected values row-for-row (uart-tx 29113 … i2c-r400 8454; designed fault `run_i2c_sto` reason 0x11 ticks 100000). |
| `pins.json` | sha256 pin table: D07-v2 7-file DUT + all harness files (tb, scenarios, tools/goldens, rtl, manifest) for the four harnesses. |
| `step0-run.sh` | Inert runner (exit 3 without `--go`). Preflight (toolchain, live-sha verification) → staged work trees (`runs/step0-d07v2-<date>/g40x/`, DUT swap + clock patch) → 34-scenario run → `terminals-d07v2.json` + `delta-vs-b17.json` + receipt. `--dry-run` = preflight+staging only. `--period 50ns` = invariance cross-check. |
| `plan.md` | This spec. |

## 3. DUT identity (pinned in pins.json)

`candidates/d07-v2/src/` (7 files; the harness compiles 6 — the top wrapper is flow-only):

| File | sha256 (12) | vs B17 |
|---|---|---|
| `tt_um_g3_c128_256.v` | d205a9e07bcd | identical (flow top; not in the harness compile set) |
| `g303_nibble_host.sv` | 89adb9de0a4b | B17 + LEN fix (`d_len+5'd1`) + DISCOVER clock-field fix (20.0 MHz) |
| `g2_c128.sv` | c36a5bef0115 | framed_stop / new-fault paths |
| `g2_record_fetch.sv` | b06f115ea228 | invalidate/revoke_execution |
| `g2_ac_scalar_decode.sv` | a7c3c95166c8 | identical |
| `g2_ac_serial_payload.sv` | 647f631c7a39e2 | identical |
| `g2_ac_pins.sv` | 00c2aee19a1d | identical |

**DUT swap mechanics**: each staged harness tree overwrites its `rtl/` (B16/B17-era) with the
D07-v2 6-file set (post-copy sha-verified 6/6). The harness instantiates
`g303_nibble_host #(.IMAGE_BYTES(256))` + the five `g2_*` files directly (no top wrapper), so
the wrapper is correctly excluded.

## 4. Harness identity and host-version disclosure

Four frozen harnesses (G4.01 uart / G4.02 spi / G4.03 i2c / G4.04 switching), 34 scenarios,
145 runs. All tb/scenarios/tools/rtl files are sha-pinned (pins.json) and staged byte-for-byte
(`out/` and `__pycache__` excluded; frozen directories are never modified).

**Disclosure — host version per harness**: g401/02/03 `rtl/` carry the **B16-era host**
(`08699ef5…`); g404 carries **B17** (`5d9b2903…`, the G4.07-frozen host). The B16→B17 diff
touched only the host OP_STAT `d_result` concat (full 21-bit `run_ticks` at [100:80]); the
core RTL is B17-equivalent in all four. WAITEND terminal rows come from the TB's DUT
observations (tick counts are DUT-clock-tick based), so the reference rows are valid for the
D07-v2 (B17-descended) host. The g404 harness (B17-era checker, `decode_status` B17 layout)
is the primary reference harness (it carries the 15-case core table).

## 5. T-item → scenario map (Step 0 matrix)

| T item (G6.05 draft) | Step 0 coverage | Scenario(s) |
|---|---|---|
| T3.1 15 baseline cases (core) | 15-segment s3 sweep, D07-v2 RTL | g404 `s3-full-baseline` (15 runs) |
| T3.2 RUNNING pin discipline | per-run RUNNING checks (harness checker) | all 34 (checker enforces) |
| T3.3 ALERT pin discipline | ALERT checks (harness checker) | all 34 |
| T2.1 full load sequence | load sequences embedded in every scenario | all 34 |
| T2.2 malformed COMMIT / T2.3(a) out-of-range | invalid-request directed scenarios | g404 `s4-invalid-requests` |
| T2.3(b) interrupted load / T1.3 reset during LOAD | interrupted-load directed scenario | g404 `s5-interrupted-loads` (RESETMID) |
| T2.4 busy-run | busy-run directed scenario | g404 `s6-busy-run` |
| T1.2 reset during RUN | reset-interruption directed scenario | g401 `g7-reset-interruption` |
| T1.1 cold reset | TB base reset sequence (rst_n held 8 edges at t=0) | all 34 (base sequence) |
| T3.4 physical STOP mid-RUN | **execution-time subtask** (§8) | new scenario `t34-stop-mid-run` |
| T1.4 ena deselection | **execution-time subtask** (§8) | new scenario `t14-ena-deselect` |
| T3.5 SDF / T3.6 watchdog | out of Step 0 scope (netlist-level / optional) | — |
| Protocol breadth (T3.1 inputs) | per-protocol 16-byte + all-256 directed sets | g401 (10), g402 (8), g403 (10) scenarios |

## 6. Clock / period convention (disclosed)

- **Spec**: 49.9950005 ns (20 MHz − 100 ppm corner; the GLS nominal, G6.05 draft §2.3).
- **Realization**: `timescale 1ns/1ps` (all four frozen generators); the staged generators get
  the single-line clock patch `reg clk=0;` + `always begin #24998 clk=1; #24997 clk=0; end`
  → rising-edge period **49995 ps = 49.995 ns**, i.e. the nearest 1 ps-grid period to spec
  (**−0.0005 ps = −0.01 ppm**). Patch is recorded with pre/post sha in
  `staged-gen-patches.json`; frozen generators are untouched.
- **Why this suffices**: terminal tick counts are integer DUT-clock-edge counts and are
  period-invariant by construction (the draft §2.3 acknowledges the G4 harness's 50 ns
  convention on exactly this basis). Any ns-sensitive behavior would surface as an
  unexplained delta → FAIL → investigation.
- **Invariance cross-check**: `--period 50ns` re-runs the matrix with the original 50 ns clock
  (separate work dir `runs/step0-d07v2-<date>-50ns-crosscheck/`); the two tick tables must be
  identical (control for ns-coupling bugs in the harness).
- **Toolchain quirk (known)**: the stock chipsim iverilog wrapper prints harmless
  "Unable to get version … ivlpp -V" noise to stderr; preflight takes the version line from
  stdout (rc 0).

## 7. Delta protocol

`step0-run.sh` compares every D07-v2 WAITEND row (aligned by run order + name) against
`b17-reference.json` field-by-field (`wt, running, done, fault, ticks, tx, rx, reason`) →
`delta-vs-b17.json`. **Every non-empty delta must be attributed to a named D07-v2 change** —
the allowed attribution set (from the G6.01 delta): (a) LEN fix (`d_len+5'd1`, host),
(b) DISCOVER clock-field fix (host), (c) `framed_stop`/new-fault paths (core),
(d) invalidate/`revoke_execution` (record_fetch), (e) STOP run_ticks edge counting (core).
Unattributed delta = **FAIL of Step 0** (the `attribution` fields in the delta JSON start
empty; the executing worker fills or fails). Structural mismatch (different run count/names)
= FAIL.

## 8. Execution-time subtasks (harness additions, drafted here, unverified until compile)

Two T items have no frozen scenario and need small additions to the **staged** generator copy
(never the frozen files). Drafts below; first compile is at execution time (disclosed).

**T1.4 `t14-ena-deselect`** (g404 harness): load `uart-tx` to READY (copy the s3
`run_uart_tx` segment head), then:
```
"items" tail: [
  {"op": "wait_running"},
  {"op": "ena_deselect", "edges": 2},
  {"op": "wait_terminal", ...EMPTY after reselect...}
]
```
gen handler (modeled on `reset_mid`):
```python
elif op == "ena_deselect":
    n = int(it.get("edges", 2))
    A("  ena=0; repeat(%d) @(negedge clk); ena=1;  // T1.4 ena deselect" % n)
```
Expected (draft T1.4): immediate OE/uo masking while ena=0; H_READY stays 0 after re-1;
no resume without reset+discovery/load. Checker additions at execution time.

**T3.4 `t34-stop-mid-run`** (g404 harness, ≥2 cases per the draft spec: `uart-tx`,
`i2c-w100`): start the run, then:
```
"items" tail: [
  {"op": "wait_running"},
  {"op": "stop_mid_run", "edges": 2},
  {"op": "frame", ...STATUS...}, {"op": "wait_terminal", ...STOPPED 0x07...}
]
```
gen handler:
```python
elif op == "stop_mid_run":
    n = int(it.get("edges", 2))
    A("  hstop=1; repeat(%d) @(negedge clk); hstop=0;  // T3.4 physical STOP mid-RUN" % n)
```
Expected (draft T3.4): OEs clear while STOP high; STOPPED(0x07) with the interrupted tick
count (D07-v2 edge semantics — delta vs B17 24/24 pattern must be attributed to (e)).
Scenario JSONs are authored at execution time against the exact frozen item vocabulary
(reference: `s3-full-baseline.json` segment structure); their shas are appended to the receipt.

## 9. Execution (post-acceptance, under the G6 grant)

```
bash step0-run.sh --go "<acceptance reference>"            # main run (49.995 ns)
bash step0-run.sh --go "<acceptance reference>" --period 50ns   # invariance cross-check
```
Outputs in `runs/step0-d07v2-<date>/`: staged trees, `terminals-d07v2.json`,
`delta-vs-b17.json`, `staged-gen-patches.json`, `receipt-<date>.json`. Exit 0 only if all
scenarios PASS; failed scenarios are retained (failed-results rule). Walltime estimate:
B17-era corpus ran in low minutes per scenario class (s3 ≈ 1–2 min); expect ≪ 1 h total.
Afterwards: fill attributions (or FAIL), commit the `runs/` evidence (force-add precedent),
paired records, and the Step 0 closure note for the GLS plan.

## 10. Offline qualification performed at prep time (2026-12-12, no simulation)

- `bash -n` clean; no-`--go` invocation exits 3 with usage (verified).
- `--dry-run` against the live repo: pins verified (7 DUT + all harness files), staging OK
  (4 trees, DUT swap 6/6 sha-verified, `out/` excluded, 4.2 MB), clock patch applied to all
  four staged generators with unique single-occurrence match and pre/post sha record; no
  iverilog/vvp invoked. Test work dir removed after inspection.
- Two prep bugs found and fixed before this dry-run: (1) pins.json tb/scenario keys lacked
  their directory prefix (verification pointed at the harness root); (2) regenerated pins
  dropped the `manifest_sha256` key the verifier reads. Both fixed; re-verified.
- `b17-reference.json` sanity: 34 scenarios / 145 runs; g404 s3 = 15 rows matching the draft
  expected table exactly (incl. the designed fault).

## 11. Boundaries

- **No execution**: this package does not run iverilog/vvp; it stages, verifies, and computes
  nothing simulator-side. (The `--dry-run` mode also never invokes the toolchain beyond the
  version probe.)
- **Frozen evidence untouched**: all G4 `evidence/` directories and `candidates/` are read-only
  here; staging copies into `runs/` (gitignored; force-add precedent if the run is kept).
- **Gate state unchanged**: G5.07 owner acceptance pending; B17 frozen `57c21a7` unchanged;
  D07-v2 remains uninstalled (install/launch/collect pipeline separate and `--go`-gated).
- This package does not itself pass or gate anything; it is pre-gate preparation under the
  12-03 audit allowance.
